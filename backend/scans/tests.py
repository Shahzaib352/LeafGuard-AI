"""Tests for leaf scans (DD-01, DD-02, DD-03, FM-03)."""

import datetime
import shutil
import tempfile
from decimal import Decimal
from io import BytesIO
from unittest import mock

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from PIL import Image
from rest_framework.test import APIClient
from rest_framework.throttling import UserRateThrottle

from farms.models import Crop, Farm, Field

from . import images
from .models import Scan

User = get_user_model()
PASSWORD = "Harvest@2026"
TEMP_MEDIA = tempfile.mkdtemp(prefix="leafguard-test-media-")


def photo(fmt="JPEG", size=(400, 300), name=None, mode="RGB", exif_gps=False):
    buffer = BytesIO()
    image = Image.new(mode, size, (60, 140, 60) if mode == "RGB" else (60, 140, 60, 128))
    kwargs = {}
    if exif_gps:
        exif = Image.Exif()
        exif[0x8825] = {2: (31.0, 31.0, 12.0)}  # GPS latitude
        exif[0x0112] = 6  # orientation: turned 90 degrees
        kwargs["exif"] = exif
    image.save(buffer, format=fmt, **kwargs)
    ext = {"JPEG": "jpg", "PNG": "png", "GIF": "gif", "WEBP": "webp"}[fmt]
    content_type = {"JPEG": "image/jpeg", "PNG": "image/png", "GIF": "image/gif", "WEBP": "image/webp"}[fmt]
    return SimpleUploadedFile(name or f"leaf.{ext}", buffer.getvalue(), content_type=content_type)


def make_account(email, role=User.Role.USER):
    return User.objects.create_user(email=email, password=PASSWORD, full_name="Test Person", role=role, is_email_verified=True)


@override_settings(MEDIA_ROOT=TEMP_MEDIA)
class ScanTestBase(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEMP_MEDIA, ignore_errors=True)

    def setUp(self):
        cache.clear()  # upload limits are counted in the cache
        self.user = make_account("farmer@example.com")
        self.client = APIClient()
        self.client.force_authenticate(self.user)
        self.wheat = Crop.objects.get(code="wheat")
        self.rice = Crop.objects.get(code="rice")
        self.farm = Farm.objects.create(owner=self.user, name="Home Farm")
        self.field = Field.objects.create(farm=self.farm, name="North", crop=self.rice, area_value=Decimal("2"),
                                          planting_date=datetime.date(2026, 7, 1))

    def send(self, **data):
        data.setdefault("image", photo())
        return self.client.post("/api/scans/", data, format="multipart")


class UploadTests(ScanTestBase):
    """DD-01 upload and DD-02 camera photos."""

    def test_upload_jpg(self):
        response = self.send()
        self.assertEqual(response.status_code, 201, response.json())
        body = response.json()
        self.assertEqual(body["status"], "pending")
        self.assertEqual(body["source"], "upload")
        self.assertIsNone(body["crop"])
        self.assertIsNone(body["field"])
        self.assertTrue(body["image_url"].startswith("/media/scans/"))
        self.assertTrue(body["image_url"].endswith(".jpg"))
        self.assertEqual((body["image_width"], body["image_height"]), (400, 300))

    def test_upload_png_saved_as_jpg(self):
        response = self.send(image=photo("PNG", mode="RGBA"))
        self.assertEqual(response.status_code, 201, response.json())
        with Image.open(Scan.objects.get().image.path) as saved:
            self.assertEqual(saved.format, "JPEG")

    def test_camera_source(self):
        response = self.send(source="camera")
        self.assertEqual(response.json()["source"], "camera")

    def test_other_formats_refused(self):
        for fmt in ("GIF", "WEBP"):
            response = self.send(image=photo(fmt))
            self.assertEqual(response.status_code, 400)
            self.assertEqual(response.json()["error_codes"]["image"], ["image_wrong_type"])

    def test_fake_image_refused(self):
        fake = SimpleUploadedFile("leaf.jpg", b"this is not a photo", content_type="image/jpeg")
        response = self.send(image=fake)
        self.assertEqual(response.status_code, 400)
        self.assertIn(response.json()["error_codes"]["image"][0], ("invalid_image", "image_invalid"))

    def test_image_required(self):
        response = self.client.post("/api/scans/", {"source": "upload"}, format="multipart")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["error_codes"]["image"], ["required"])

    def test_over_10_mb_refused(self):
        with mock.patch.object(images, "MAX_BYTES", 1000):
            response = self.send()
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["error_codes"]["image"], ["image_too_large"])

    def test_tiny_photo_refused(self):
        response = self.send(image=photo(size=(40, 40)))
        self.assertEqual(response.json()["error_codes"]["image"], ["image_too_small"])

    def test_large_photo_reduced(self):
        response = self.send(image=photo(size=(4000, 3000)))
        self.assertEqual((response.json()["image_width"], response.json()["image_height"]), (2048, 1536))

    def test_hidden_details_removed_and_photo_turned_upright(self):
        response = self.send(image=photo(size=(400, 300), exif_gps=True))
        self.assertEqual(response.status_code, 201, response.json())
        self.assertEqual((response.json()["image_width"], response.json()["image_height"]), (300, 400))
        with Image.open(Scan.objects.get().image.path) as saved:
            self.assertEqual(len(saved.getexif()), 0)

    def test_file_names_are_random(self):
        self.send(image=photo(name="my-farm-chak12.jpg"))
        self.send(image=photo(name="my-farm-chak12.jpg"))
        names = list(Scan.objects.values_list("image", flat=True))
        self.assertNotEqual(names[0], names[1])
        self.assertFalse(any("chak12" in n for n in names))

    def test_unknown_source_refused(self):
        response = self.send(source="drone")
        self.assertEqual(response.json()["error_codes"]["source"], ["invalid_choice"])

    def test_upload_limit(self):
        with mock.patch.object(UserRateThrottle, "THROTTLE_RATES", {"scan_upload": "2/hour"}):
            self.assertEqual(self.send().status_code, 201)
            self.assertEqual(self.send().status_code, 201)
            self.assertEqual(self.send().status_code, 429)
            self.assertEqual(self.client.get("/api/scans/").status_code, 200)


class CropAndFieldTests(ScanTestBase):
    """DD-03 crop choice and FM-03 linking a scan to a field."""

    def test_crop_saved(self):
        response = self.send(crop=self.wheat.id)
        self.assertEqual(response.json()["crop_detail"]["code"], "wheat")

    def test_inactive_crop_refused(self):
        Crop.objects.filter(code="mango").update(is_active=False)
        response = self.send(crop=Crop.objects.get(code="mango").id)
        self.assertEqual(response.json()["error_codes"]["crop"], ["does_not_exist"])

    def test_field_crop_used_when_no_crop_chosen(self):
        response = self.send(field=self.field.id)
        body = response.json()
        self.assertEqual(body["field_detail"], {"id": self.field.id, "name": "North", "farm_id": self.farm.id, "farm_name": "Home Farm"})
        self.assertEqual(body["crop_detail"]["code"], "rice")

    def test_chosen_crop_wins_over_field_crop(self):
        response = self.send(field=self.field.id, crop=self.wheat.id)
        self.assertEqual(response.json()["crop_detail"]["code"], "wheat")

    def test_someone_elses_field_refused(self):
        other = make_account("other@example.com")
        other_farm = Farm.objects.create(owner=other, name="Theirs")
        other_field = Field.objects.create(farm=other_farm, name="X", crop=self.wheat, area_value=1, planting_date=datetime.date(2026, 1, 1))
        response = self.send(field=other_field.id)
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["error_codes"]["field"], ["does_not_exist"])

    def test_link_to_field_later(self):
        scan_id = self.send().json()["id"]
        response = self.client.patch(f"/api/scans/{scan_id}/", {"field": self.field.id}, format="json")
        self.assertEqual(response.status_code, 200, response.json())
        self.assertEqual(response.json()["field"], self.field.id)
        self.assertEqual(response.json()["crop_detail"]["code"], "rice")

    def test_linking_later_keeps_chosen_crop(self):
        scan_id = self.send(crop=self.wheat.id).json()["id"]
        response = self.client.patch(f"/api/scans/{scan_id}/", {"field": self.field.id}, format="json")
        self.assertEqual(response.json()["crop_detail"]["code"], "wheat")

    def test_unlink_field(self):
        scan_id = self.send(field=self.field.id).json()["id"]
        response = self.client.patch(f"/api/scans/{scan_id}/", {"field": None}, format="json")
        self.assertIsNone(response.json()["field"])

    def test_photo_and_status_cannot_be_changed(self):
        scan = Scan.objects.get(pk=self.send().json()["id"])
        self.client.patch(f"/api/scans/{scan.id}/", {"status": "done", "source": "camera"}, format="json")
        scan.refresh_from_db()
        self.assertEqual((scan.status, scan.source), ("pending", "upload"))

    def test_deleting_field_keeps_scan_in_general_history(self):
        self.send(field=self.field.id)
        self.field.delete()
        scan = Scan.objects.get()
        self.assertIsNone(scan.field)
        self.assertEqual(scan.crop, self.rice)

    def test_filter_by_field_and_general_history(self):
        self.send(field=self.field.id)
        self.send()
        self.send()
        self.assertEqual(self.client.get(f"/api/scans/?field={self.field.id}").json()["count"], 1)
        self.assertEqual(self.client.get("/api/scans/?field=none").json()["count"], 2)
        self.assertEqual(self.client.get("/api/scans/").json()["count"], 3)

    def test_my_fields_list(self):
        response = self.client.get("/api/fields/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()[0]["farm_name"], "Home Farm")


class HistoryAndPrivacyTests(ScanTestBase):
    def test_history_newest_first_in_pages_of_12(self):
        for _ in range(13):
            self.send()
        first = self.client.get("/api/scans/").json()
        self.assertEqual(first["count"], 13)
        self.assertEqual(len(first["results"]), 12)
        ids = [s["id"] for s in first["results"]]
        self.assertEqual(ids, sorted(ids, reverse=True))

    def test_other_users_scans_hidden(self):
        scan_id = self.send().json()["id"]
        stranger = APIClient()
        stranger.force_authenticate(make_account("other@example.com"))
        self.assertEqual(stranger.get("/api/scans/").json()["count"], 0)
        self.assertEqual(stranger.get(f"/api/scans/{scan_id}/").status_code, 404)
        self.assertEqual(stranger.patch(f"/api/scans/{scan_id}/", {"field": None}, format="json").status_code, 404)
        self.assertEqual(stranger.delete(f"/api/scans/{scan_id}/").status_code, 404)

    def test_delete_removes_photo_file(self):
        scan = Scan.objects.get(pk=self.send().json()["id"])
        path = scan.image.path
        self.assertEqual(self.client.delete(f"/api/scans/{scan.id}/").status_code, 204)
        import os
        self.assertFalse(os.path.exists(path))

    def test_experts_admins_and_guests_refused(self):
        for account in (make_account("expert@example.com", role=User.Role.EXPERT),
                        User.objects.create_superuser(email="admin@example.com", password=PASSWORD, full_name="Admin")):
            client = APIClient()
            client.force_authenticate(account)
            self.assertEqual(client.get("/api/scans/").status_code, 403)
            self.assertEqual(client.post("/api/scans/", {"image": photo()}, format="multipart").status_code, 403)
        self.assertEqual(APIClient().get("/api/scans/").status_code, 401)
