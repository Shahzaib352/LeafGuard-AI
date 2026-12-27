"""Tests for DD-09 (description and symptoms), AA-01 (advice with sources) and AA-10 (chemical safety)."""

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from .models import Disease, DiseaseAdvice

User = get_user_model()


class KnowledgeTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="u@test.com", password="x", full_name="User")
        self.client = APIClient()
        self.client.force_authenticate(self.user)
        self.blight = Disease.objects.get(crop__code="rice", code="bacterial_leaf_blight")
        self.rust = Disease.objects.get(crop__code="wheat", code="yellow_rust")

    def page(self, disease):
        reply = self.client.get(f"/api/diseases/{disease.id}/")
        self.assertEqual(reply.status_code, 200)
        return reply.json()

    def test_every_disease_has_full_content_in_both_languages(self):
        for disease in Disease.objects.all():
            data = self.page(disease)
            with self.subTest(disease=disease.code):
                self.assertTrue(data["description_en"] and data["description_ur"])
                self.assertGreaterEqual(len(data["symptoms_en"]), 3)
                self.assertEqual(len(data["symptoms_en"]), len(data["symptoms_ur"]))
                self.assertTrue(data["treatment"] and data["prevention"])

    def test_each_piece_of_advice_lists_its_source(self):
        for advice in self.page(self.rust)["treatment"] + self.page(self.rust)["prevention"]:
            self.assertTrue(advice["source"]["url"].startswith("https://"))
            self.assertTrue(advice["text_ur"])
        self.assertTrue(self.page(self.rust)["sources"])

    def test_no_doses_or_product_names_in_advice(self):
        for advice in DiseaseAdvice.objects.all():
            for word in ("ml", "g/l", "kg/ha", "per acre", "%", "litre"):
                self.assertNotIn(f" {word} ", f" {advice.text_en.lower()} ")

    def test_chemical_advice_is_marked_and_points_to_local_guidance(self):
        self.assertTrue(self.page(self.rust)["has_chemical_advice"])
        for advice in DiseaseAdvice.objects.filter(mentions_chemical=True):
            self.assertRegex(advice.text_en.lower(), r"local agriculture (department|expert)|advised locally|recommended")

    def test_disease_without_chemical_advice(self):
        self.assertFalse(self.page(self.blight)["has_chemical_advice"])

    def test_hidden_disease_page_is_not_shown(self):
        self.rust.is_active = False
        self.rust.save()
        self.assertEqual(self.client.get(f"/api/diseases/{self.rust.id}/").status_code, 404)

    def test_sign_in_required(self):
        self.assertEqual(APIClient().get(f"/api/diseases/{self.rust.id}/").status_code, 401)
