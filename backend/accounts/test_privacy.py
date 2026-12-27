"""Tests for AS-10 (export data, delete account) and ET-10 (training consent)."""

import io
import json
import os
import shutil
import tempfile
import zipfile

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from PIL import Image
from rest_framework.test import APIClient

from audit.models import AuditLog
from farms.models import Crop, Farm, Field
from scans.models import Scan

User = get_user_model()
TEMP_MEDIA = tempfile.mkdtemp(prefix="leafguard-test-privacy-")
PASSWORD = "Usman@123_"


def jpeg():
    buffer = io.BytesIO()
    Image.new("RGB", (200, 150), (30, 120, 40)).save(buffer, "JPEG")
    return SimpleUploadedFile("leaf.jpg", buffer.getvalue(), content_type="image/jpeg")


@override_settings(MEDIA_ROOT=TEMP_MEDIA)
class PrivacyTestCase(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEMP_MEDIA, ignore_errors=True)

    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user(
            email="usman@test.com", password=PASSWORD, full_name="Muhammad Usman", is_email_verified=True
        )
        self.other = User.objects.create_user(
            email="other@test.com", password=PASSWORD, full_name="Other User", is_email_verified=True
        )
        self.crop, _ = Crop.objects.get_or_create(code="wheat", defaults={"name_en": "Wheat", "name_ur": "گندم"})
        self.farm = Farm.objects.create(owner=self.user, name="Home Farm")
        self.field = Field.objects.create(
            farm=self.farm, name="North", crop=self.crop, area_value=2, area_unit="acre", planting_date="2026-11-01"
        )
        self.scan = Scan.objects.create(owner=self.user, image=jpeg(), crop=self.crop, field=self.field)
        self.other_scan = Scan.objects.create(owner=self.other, image=jpeg())
        self.client = APIClient()
        self.client.force_authenticate(self.user)


class TrainingConsentTests(PrivacyTestCase):
    """ET-10"""

    def test_consent_is_off_by_default(self):
        reply = self.client.get("/api/auth/me/").json()
        self.assertFalse(reply["training_consent"])
        self.assertIsNone(reply["training_consent_updated_at"])

    def test_turn_consent_on_and_off(self):
        reply = self.client.patch("/api/auth/me/", {"training_consent": True}, format="json")
        self.assertEqual(reply.status_code, 200)
        self.assertTrue(reply.json()["training_consent"])
        first = reply.json()["training_consent_updated_at"]
        self.assertIsNotNone(first)

        reply = self.client.patch("/api/auth/me/", {"training_consent": False}, format="json")
        self.assertFalse(reply.json()["training_consent"])
        self.assertGreaterEqual(reply.json()["training_consent_updated_at"], first)

    def test_saving_other_details_does_not_touch_consent_time(self):
        self.client.patch("/api/auth/me/", {"full_name": "Usman Ali"}, format="json")
        self.user.refresh_from_db()
        self.assertIsNone(self.user.training_consent_updated_at)

    def test_consent_time_cannot_be_set_by_the_user(self):
        self.client.patch("/api/auth/me/", {"training_consent_updated_at": "2020-01-01T00:00:00Z"}, format="json")
        self.user.refresh_from_db()
        self.assertIsNone(self.user.training_consent_updated_at)

    def test_only_consenting_users_photos_are_used_for_training(self):
        self.assertEqual(list(Scan.objects.for_training()), [])
        self.client.patch("/api/auth/me/", {"training_consent": True}, format="json")
        self.assertEqual(list(Scan.objects.for_training()), [self.scan])
        self.client.patch("/api/auth/me/", {"training_consent": False}, format="json")
        self.assertEqual(list(Scan.objects.for_training()), [])

    def test_suspended_users_photos_are_not_used(self):
        self.user.training_consent = True
        self.user.is_active = False
        self.user.save()
        self.assertEqual(list(Scan.objects.for_training()), [])


class ExportDataTests(PrivacyTestCase):
    """AS-10: export"""

    def export(self):
        reply = self.client.get("/api/auth/me/export/")
        self.assertEqual(reply.status_code, 200)
        self.assertEqual(reply["Content-Type"], "application/zip")
        self.assertIn("attachment;", reply["Content-Disposition"])
        return zipfile.ZipFile(io.BytesIO(b"".join(reply.streaming_content)))

    def test_export_contains_account_farms_fields_scans_and_photos(self):
        archive = self.export()
        data = json.loads(archive.read("data.json"))
        self.assertEqual(data["account"]["email"], "usman@test.com")
        self.assertEqual(data["farms"][0]["name"], "Home Farm")
        self.assertEqual(data["farms"][0]["fields"][0]["crop"], "Wheat")
        self.assertEqual(len(data["scans"]), 1)
        self.assertIn(f"images/scan-{self.scan.id}.jpg", archive.namelist())

    def test_export_has_no_password_and_no_other_users_data(self):
        archive = self.export()
        text = archive.read("data.json").decode()
        self.assertNotIn("password\"", text)
        self.assertNotIn(self.user.password, text)
        self.assertNotIn("other@test.com", text)
        self.assertNotIn(f"images/scan-{self.other_scan.id}.jpg", archive.namelist())

    def test_export_still_works_if_a_photo_file_is_missing(self):
        os.remove(self.scan.image.path)
        archive = self.export()
        self.assertEqual(archive.namelist(), ["data.json"])

    def test_export_needs_sign_in(self):
        self.assertEqual(APIClient().get("/api/auth/me/export/").status_code, 401)


class DeleteAccountTests(PrivacyTestCase):
    """AS-10: delete"""

    def test_wrong_password_deletes_nothing(self):
        reply = self.client.post("/api/auth/me/delete/", {"password": "Wrong@123"}, format="json")
        self.assertEqual(reply.status_code, 400)
        self.assertEqual(reply.json()["error_codes"]["password"], ["wrong_password"])
        self.assertTrue(User.objects.filter(pk=self.user.pk).exists())
        self.assertTrue(os.path.exists(self.scan.image.path))

    def test_missing_password_deletes_nothing(self):
        reply = self.client.post("/api/auth/me/delete/", {}, format="json")
        self.assertEqual(reply.status_code, 400)
        self.assertTrue(User.objects.filter(pk=self.user.pk).exists())

    def test_correct_password_deletes_account_data_and_photos(self):
        photo_path = self.scan.image.path
        other_path = self.other_scan.image.path
        user_id = self.user.id
        reply = self.client.post("/api/auth/me/delete/", {"password": PASSWORD}, format="json")
        self.assertEqual(reply.status_code, 204)
        self.assertFalse(User.objects.filter(pk=user_id).exists())
        self.assertFalse(Farm.objects.filter(owner_id=user_id).exists())
        self.assertFalse(Field.objects.filter(farm_id=self.farm.id).exists())
        self.assertFalse(Scan.objects.filter(owner_id=user_id).exists())
        self.assertFalse(os.path.exists(photo_path))
        # Other users are not affected.
        self.assertTrue(os.path.exists(other_path))
        self.assertTrue(User.objects.filter(email="other@test.com").exists())

    def test_deletion_is_logged_without_personal_details(self):
        user_id = self.user.id
        self.client.post("/api/auth/me/delete/", {"password": PASSWORD}, format="json")
        entry = AuditLog.objects.get(action=AuditLog.Action.ACCOUNT_DELETED)
        self.assertEqual(entry.details, {"user_id": user_id, "farms": 1, "scans": 1})
        self.assertEqual(entry.actor_email, "")
        self.assertNotIn("usman", json.dumps(entry.details))

    def test_deleted_user_cannot_sign_in(self):
        self.client.post("/api/auth/me/delete/", {"password": PASSWORD}, format="json")
        reply = APIClient().post("/api/auth/login/", {"email": "usman@test.com", "password": PASSWORD}, format="json")
        self.assertEqual(reply.status_code, 401)  # same reply as a wrong password

    def test_experts_and_admins_cannot_delete_themselves_here(self):
        for role in ("expert", "admin"):
            person = User.objects.create_user(
                email=f"{role}@test.com", password=PASSWORD, full_name=role.title(), role=role, is_email_verified=True
            )
            client = APIClient()
            client.force_authenticate(person)
            reply = client.post("/api/auth/me/delete/", {"password": PASSWORD}, format="json")
            self.assertEqual(reply.status_code, 403)
            self.assertTrue(User.objects.filter(pk=person.pk).exists())

    def test_delete_needs_sign_in(self):
        self.assertEqual(APIClient().post("/api/auth/me/delete/", {"password": PASSWORD}).status_code, 401)
