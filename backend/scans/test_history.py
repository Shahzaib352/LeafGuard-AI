"""Tests for FM-04 (scan history filters) and FM-05 (field timeline)."""

import datetime
import io
import shutil
import tempfile

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.utils import timezone
from PIL import Image
from rest_framework.test import APIClient

from farms.models import Crop, Disease, Farm, Field

from .models import Scan

User = get_user_model()
TEMP_MEDIA = tempfile.mkdtemp(prefix="leafguard-test-history-")


def jpeg():
    buffer = io.BytesIO()
    Image.new("RGB", (120, 90), (20, 120, 30)).save(buffer, "JPEG")
    return SimpleUploadedFile("leaf.jpg", buffer.getvalue(), content_type="image/jpeg")


@override_settings(MEDIA_ROOT=TEMP_MEDIA)
class HistoryTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEMP_MEDIA, ignore_errors=True)

    def setUp(self):
        self.user = User.objects.create_user(email="u@test.com", password="Harvest@2026", full_name="User", is_email_verified=True)
        self.other = User.objects.create_user(email="o@test.com", password="Harvest@2026", full_name="Other", is_email_verified=True)
        self.wheat = Crop.objects.get(code="wheat")
        self.rice = Crop.objects.get(code="rice")
        self.rust = Disease.objects.get(crop=self.wheat, code="yellow_rust")
        farm = Farm.objects.create(owner=self.user, name="Farm")
        self.north = Field.objects.create(farm=farm, name="North", crop=self.wheat, area_value=1, area_unit="acre", planting_date="2026-11-01")
        self.south = Field.objects.create(farm=farm, name="South", crop=self.rice, area_value=1, area_unit="acre", planting_date="2026-11-01")
        self.client = APIClient()
        self.client.force_authenticate(self.user)
        now = timezone.now()
        self.s1 = self.scan(self.north, self.wheat, now - datetime.timedelta(days=10), disease=self.rust, severity="low", confidence="0.9100")
        self.s2 = self.scan(self.north, self.wheat, now - datetime.timedelta(days=3), disease=self.rust, severity="high", confidence="0.8800")
        self.s3 = self.scan(self.south, self.rice, now)
        self.s4 = self.scan(None, None, now)
        Field_other = Field.objects.create(
            farm=Farm.objects.create(owner=self.other, name="F"), name="X", crop=self.wheat,
            area_value=1, area_unit="acre", planting_date="2026-11-01",
        )
        self.other_field = Field_other
        self.scan(Field_other, self.wheat, now, owner=self.other)

    def scan(self, field, crop, when, owner=None, **result):
        scan = Scan.objects.create(owner=owner or self.user, image=jpeg(), field=field, crop=crop)
        if result:
            result.update(status="analysed", analysed_at=when)
        Scan.objects.filter(pk=scan.pk).update(created_at=when, **result)
        return scan

    def ids(self, query=""):
        reply = self.client.get("/api/scans/" + query)
        self.assertEqual(reply.status_code, 200)
        return [s["id"] for s in reply.json()["results"]]

    # FM-04
    def test_list_shows_disease_and_confidence(self):
        scan = self.client.get(f"/api/scans/{self.s2.id}/").json()
        self.assertEqual(scan["disease_detail"]["code"], "yellow_rust")
        self.assertEqual(scan["confidence"], "0.8800")
        self.assertEqual(scan["severity"], "high")

    def test_filter_by_crop(self):
        self.assertEqual(self.ids(f"?crop={self.rice.id}"), [self.s3.id])

    def test_filter_by_field(self):
        self.assertEqual(sorted(self.ids(f"?field={self.north.id}")), sorted([self.s1.id, self.s2.id]))

    def test_filter_by_disease(self):
        self.assertEqual(sorted(self.ids(f"?disease={self.rust.id}")), sorted([self.s1.id, self.s2.id]))
        self.assertEqual(sorted(self.ids("?disease=none")), sorted([self.s3.id, self.s4.id]))

    def test_filter_by_date(self):
        five_days_ago = (timezone.localdate() - datetime.timedelta(days=5)).isoformat()
        self.assertNotIn(self.s1.id, self.ids(f"?date_from={five_days_ago}"))
        self.assertEqual(self.ids(f"?date_to={five_days_ago}"), [self.s1.id])

    def test_filters_combine(self):
        self.assertEqual(self.ids(f"?crop={self.wheat.id}&status=analysed&field={self.north.id}&disease={self.rust.id}")[0], self.s2.id)

    def test_bad_filter_values_are_ignored(self):
        self.assertEqual(len(self.ids("?date_from=not-a-date&crop=abc&status=nope")), 4)

    def test_results_cannot_be_set_by_the_user(self):
        self.client.patch(f"/api/scans/{self.s3.id}/", {"disease": self.rust.id, "severity": "high", "status": "analysed"}, format="json")
        self.s3.refresh_from_db()
        self.assertIsNone(self.s3.disease)
        self.assertEqual((self.s3.severity, self.s3.status), ("", "pending"))

    # FM-05
    def test_timeline_is_oldest_first_with_severity(self):
        reply = self.client.get(f"/api/fields/{self.north.id}/timeline/")
        self.assertEqual(reply.status_code, 200)
        data = reply.json()
        self.assertEqual(data["field"]["name"], "North")
        self.assertEqual([s["id"] for s in data["scans"]], [self.s1.id, self.s2.id])
        self.assertEqual([s["severity"] for s in data["scans"]], ["low", "high"])

    def test_timeline_of_another_users_field_is_hidden(self):
        self.assertEqual(self.client.get(f"/api/fields/{self.other_field.id}/timeline/").status_code, 404)

    def test_timeline_for_field_without_scans(self):
        farm = self.north.farm
        empty = Field.objects.create(farm=farm, name="Empty", crop=self.wheat, area_value=1, area_unit="acre", planting_date="2026-11-01")
        self.assertEqual(self.client.get(f"/api/fields/{empty.id}/timeline/").json()["scans"], [])
