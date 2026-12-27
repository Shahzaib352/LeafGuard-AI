"""Tests for AP-05: the admin manages supported crops and diseases."""

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from audit.models import AuditLog

from .models import Crop, Disease

User = get_user_model()


class CatalogTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            email="admin@test.com", password="Admin@2026", full_name="Admin", role="admin", is_email_verified=True
        )
        self.user = User.objects.create_user(
            email="farmer@test.com", password="Harvest@2026", full_name="Farmer", is_email_verified=True
        )
        self.api = APIClient()
        self.api.force_authenticate(self.admin)
        self.farmer = APIClient()
        self.farmer.force_authenticate(self.user)
        self.wheat = Crop.objects.get(code="wheat")
        self.rust = Disease.objects.get(crop=self.wheat, code="yellow_rust")

    def user_crops(self):
        return {c["code"] for c in self.farmer.get("/api/crops/").json()}

    def user_diseases(self, crop=None):
        url = "/api/diseases/" + (f"?crop={crop.id}" if crop else "")
        return {d["code"] for d in self.farmer.get(url).json()}

    # --- the agreed list is ready
    def test_agreed_diseases_are_loaded(self):
        self.assertEqual(Disease.objects.count(), 15)
        self.assertEqual(self.user_diseases(self.wheat), {"yellow_rust", "brown_rust", "septoria_leaf_blotch", "powdery_mildew"})

    # --- only admins
    def test_users_and_experts_cannot_manage(self):
        expert = User.objects.create_user(email="e@test.com", password="x", full_name="Expert", role="expert")
        for person in (self.user, expert):
            client = APIClient()
            client.force_authenticate(person)
            self.assertEqual(client.get("/api/admin/crops/").status_code, 403)
            self.assertEqual(client.post("/api/admin/diseases/", {}).status_code, 403)
        self.assertEqual(APIClient().get("/api/admin/crops/").status_code, 401)

    # --- add
    def test_add_crop_and_disease(self):
        reply = self.api.post("/api/admin/crops/", {"name_en": "  Citrus ", "name_ur": "کینو"}, format="json")
        self.assertEqual(reply.status_code, 201)
        crop = reply.json()
        self.assertEqual((crop["name_en"], crop["code"], crop["status"]), ("Citrus", "citrus", "active"))
        reply = self.api.post("/api/admin/diseases/", {"crop": crop["id"], "name_en": "Citrus canker", "name_ur": "کینکر"}, format="json")
        self.assertEqual(reply.status_code, 201)
        self.assertIn("citrus", self.user_crops())
        self.assertEqual(self.user_diseases(Crop.objects.get(code="citrus")), {"citrus_canker"})
        self.assertEqual(AuditLog.objects.filter(action__in=["crop_added", "disease_added"]).count(), 2)

    def test_duplicate_names_refused(self):
        reply = self.api.post("/api/admin/crops/", {"name_en": "wheat", "name_ur": "گندم"}, format="json")
        self.assertEqual(reply.json()["error_codes"]["name_en"], ["crop_name_taken"])
        reply = self.api.post("/api/admin/diseases/", {"crop": self.wheat.id, "name_en": "YELLOW RUST (stripe rust)", "name_ur": "زرد"}, format="json")
        self.assertEqual(reply.json()["error_codes"]["name_en"], ["disease_name_taken"])

    def test_same_disease_name_allowed_on_another_crop(self):
        cotton = Crop.objects.get(code="cotton")
        reply = self.api.post("/api/admin/diseases/", {"crop": cotton.id, "name_en": "Powdery mildew", "name_ur": "سفوفی پھپھوندی"}, format="json")
        self.assertEqual(reply.status_code, 201)

    def test_urdu_name_required(self):
        reply = self.api.post("/api/admin/crops/", {"name_en": "Citrus", "name_ur": " "}, format="json")
        self.assertEqual(reply.status_code, 400)

    # --- hide, show, retire
    def test_hidden_disease_not_shown_then_shown_again(self):
        self.api.patch(f"/api/admin/diseases/{self.rust.id}/", {"status": "hidden"}, format="json")
        self.assertNotIn("yellow_rust", self.user_diseases(self.wheat))
        self.api.patch(f"/api/admin/diseases/{self.rust.id}/", {"status": "active"}, format="json")
        self.assertIn("yellow_rust", self.user_diseases(self.wheat))

    def test_retired_is_final_and_not_a_choice(self):
        reply = self.api.patch(f"/api/admin/diseases/{self.rust.id}/", {"status": "retired"}, format="json")
        self.assertEqual(reply.json()["status"], "retired")
        self.assertIsNotNone(reply.json()["retired_at"])
        self.assertNotIn("yellow_rust", self.user_diseases())
        reply = self.api.patch(f"/api/admin/diseases/{self.rust.id}/", {"status": "active"}, format="json")
        self.assertEqual(reply.json()["error_codes"]["status"], ["retired_final"])

    def test_hidden_crop_hides_it_and_its_diseases(self):
        self.api.patch(f"/api/admin/crops/{self.wheat.id}/", {"status": "hidden"}, format="json")
        self.assertNotIn("wheat", self.user_crops())
        self.assertEqual(self.user_diseases(self.wheat), set())

    def test_retired_crop_cannot_be_chosen_for_a_new_field(self):
        from .models import Farm
        farm = Farm.objects.create(owner=self.user, name="Farm")
        self.api.patch(f"/api/admin/crops/{self.wheat.id}/", {"status": "retired"}, format="json")
        reply = self.farmer.post(f"/api/farms/{farm.id}/fields/", {
            "name": "Plot", "crop": self.wheat.id, "area_value": "1", "area_unit": "acre", "planting_date": "2026-11-01",
        }, format="json")
        self.assertEqual(reply.status_code, 400)

    def test_no_disease_for_retired_crop(self):
        self.api.patch(f"/api/admin/crops/{self.wheat.id}/", {"status": "retired"}, format="json")
        reply = self.api.post("/api/admin/diseases/", {"crop": self.wheat.id, "name_en": "New", "name_ur": "نئی"}, format="json")
        self.assertEqual(reply.json()["error_codes"]["crop"], ["crop_retired"])

    def test_disease_crop_cannot_be_changed(self):
        rice = Crop.objects.get(code="rice")
        reply = self.api.patch(f"/api/admin/diseases/{self.rust.id}/", {"crop": rice.id}, format="json")
        self.assertEqual(reply.json()["error_codes"]["crop"], ["crop_locked"])

    def test_nothing_can_be_deleted(self):
        self.assertEqual(self.api.delete(f"/api/admin/crops/{self.wheat.id}/").status_code, 405)
        self.assertEqual(self.api.delete(f"/api/admin/diseases/{self.rust.id}/").status_code, 405)

    # --- audit log
    def test_changes_are_logged_with_old_and_new_values(self):
        self.api.patch(f"/api/admin/diseases/{self.rust.id}/", {"name_ur": "زرد کنگی", "status": "hidden"}, format="json")
        entry = AuditLog.objects.get(action="disease_changed")
        self.assertEqual(entry.actor, self.admin)
        self.assertEqual(entry.details["changes"]["status"], ["active", "hidden"])
        self.assertEqual(entry.details["changes"]["name_ur"][1], "زرد کنگی")

    def test_saving_without_changes_is_not_logged(self):
        self.api.patch(f"/api/admin/crops/{self.wheat.id}/", {"name_en": "Wheat"}, format="json")
        self.assertFalse(AuditLog.objects.filter(action="crop_changed").exists())

    def test_admin_list_shows_counts_and_all_statuses(self):
        self.api.patch(f"/api/admin/crops/{self.wheat.id}/", {"status": "hidden"}, format="json")
        crops = {c["code"]: c for c in self.api.get("/api/admin/crops/").json()}
        self.assertEqual(crops["wheat"]["status"], "hidden")
        self.assertEqual(crops["wheat"]["disease_count"], 4)
        self.assertEqual(len(self.api.get(f"/api/admin/diseases/?crop={self.wheat.id}").json()), 4)
