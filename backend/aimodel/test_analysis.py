"""Tests for Sprint 3: the model on uploaded scans (DD-04, DD-05, DD-06, DD-07, ET-03, ET-04,
ET-05, ET-06) and the confidence threshold (AP-06).

The rule tests use a fake model so they run everywhere. RealModelTests run the real
vision.onnx and are skipped where ONNX Runtime is not installed (Python 3.15 laptops).
"""

import io
import shutil
import tempfile
import unittest
from unittest import mock

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from PIL import Image, ImageDraw
from rest_framework.test import APIClient

from audit.models import AuditLog
from farms.models import Crop, Disease
from scans.models import Scan

from . import inference
from .models import AISettings, ModelRelease

User = get_user_model()
TEMP_MEDIA = tempfile.mkdtemp(prefix="leafguard-test-ai-")


def photo(color=(40, 140, 50), size=(400, 300)):
    image = Image.new("RGB", size, color)
    draw = ImageDraw.Draw(image)
    for x in range(0, size[0], 20):  # some detail, so it is not "blurry"
        draw.line([(x, 0), (x, size[1])], fill=(10, 60, 20), width=3)
    buffer = io.BytesIO()
    image.save(buffer, "JPEG")
    return SimpleUploadedFile("leaf.jpg", buffer.getvalue(), content_type="image/jpeg")


class FakeModel:
    label = "Vision 1.0"
    crops = {"wheat", "rice", "maize", "mango"}

    def __init__(self, predictions):
        self.predictions = predictions

    def predict(self, image):
        return self.predictions


@override_settings(MEDIA_ROOT=TEMP_MEDIA)
class AnalysisTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEMP_MEDIA, ignore_errors=True)

    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user(email="u@test.com", password="x", full_name="User", is_email_verified=True)
        self.client = APIClient()
        self.client.force_authenticate(self.user)
        ModelRelease.objects.filter(name="Vision").update(status="active")
        self.wheat = Crop.objects.get(code="wheat")

    def upload(self, predictions, crop=None, quality=None):
        data = {"image": photo(), "source": "upload"}
        if crop:
            data["crop"] = crop.id
        with mock.patch("aimodel.analysis.get_model", return_value=FakeModel(predictions)), \
                mock.patch("aimodel.analysis.check_quality", return_value=quality):
            reply = self.client.post("/api/scans/", data, format="multipart")
        self.assertEqual(reply.status_code, 201, reply.content)
        return reply.json()

    def test_disease_and_confidence(self):
        scan = self.upload([("wheat_yellow_rust", 0.93), ("wheat_brown_rust", 0.04), ("wheat_healthy", 0.02)], crop=self.wheat)
        self.assertEqual(scan["status"], "analysed")
        self.assertEqual(scan["disease_detail"]["code"], "yellow_rust")
        self.assertEqual(scan["confidence"], "0.9300")
        self.assertEqual(scan["model_version"], "Vision 1.0")

    def test_healthy_leaf(self):
        scan = self.upload([("rice_healthy", 0.88), ("rice_brown_spot", 0.1)])
        self.assertEqual((scan["status"], scan["is_healthy"], scan["disease"]), ("analysed", True, None))

    def test_septoria_maps_to_its_disease(self):
        scan = self.upload([("wheat_septoria", 0.9)])
        self.assertEqual(scan["disease_detail"]["code"], "septoria_leaf_blotch")

    def test_crop_filled_in_automatically(self):
        scan = self.upload([("mango_anthracnose", 0.95)])
        self.assertEqual(scan["crop_detail"]["code"], "mango")
        self.assertTrue(scan["crop_auto"])

    def test_crop_mismatch_is_flagged(self):
        scan = self.upload([("mango_anthracnose", 0.95)], crop=self.wheat)
        self.assertTrue(scan["crop_mismatch"])
        self.assertEqual(scan["predicted_crop_detail"]["code"], "mango")
        self.assertEqual(scan["crop_detail"]["code"], "wheat")

    def test_not_a_leaf(self):
        scan = self.upload([("not_leaf", 0.86), ("rice_healthy", 0.02)])
        self.assertEqual(scan["status"], "not_leaf")
        self.assertIsNone(scan["disease"])

    def test_poor_quality_photo(self):
        scan = self.upload([("wheat_healthy", 0.9)], quality="too_dark")
        self.assertEqual((scan["status"], scan["quality_issue"]), ("poor_quality", "too_dark"))
        self.assertIsNone(scan["confidence"])

    def test_not_a_leaf_beats_too_bright(self):
        scan = self.upload([("not_leaf", 0.86)], quality="too_bright")
        self.assertEqual(scan["status"], "not_leaf")

    def test_blurry_leaf_photo(self):
        scan = self.upload([("wheat_healthy", 0.9)], quality="too_blurry")
        self.assertEqual((scan["status"], scan["quality_issue"]), ("poor_quality", "too_blurry"))

    def test_unsupported_crop(self):
        scan = self.upload([("wheat_healthy", 0.9)], crop=Crop.objects.get(code="cotton"))
        self.assertEqual(scan["status"], "unsupported")

    def test_hidden_disease_is_not_shown(self):
        Disease.objects.filter(code="yellow_rust").update(is_active=False)
        scan = self.upload([("wheat_yellow_rust", 0.9)])
        self.assertEqual(scan["status"], "unsupported")

    def test_low_confidence_is_uncertain(self):
        scan = self.upload([("rice_leaf_blast", 0.55), ("rice_brown_spot", 0.40)])
        self.assertEqual(scan["status"], "uncertain")

    def test_threshold_from_admin_setting(self):
        AISettings.objects.update_or_create(pk=1, defaults={"confidence_threshold": "0.50"})
        scan = self.upload([("rice_leaf_blast", 0.55), ("rice_brown_spot", 0.40)])
        self.assertEqual(scan["status"], "analysed")

    def test_top_three_alternatives(self):
        scan = self.upload([("rice_leaf_blast", 0.6), ("not_leaf", 0.2), ("rice_brown_spot", 0.15), ("rice_healthy", 0.05)])
        top = scan["top_predictions"]
        self.assertEqual([t["disease"] for t in top], ["leaf_blast", "brown_spot", "healthy"])
        self.assertEqual(top[1]["disease_en"], "Brown spot")
        self.assertEqual(top[2]["disease_ur"], "صحت مند")

    def test_no_released_model_keeps_waiting(self):
        ModelRelease.objects.update(status="upcoming")
        scan = self.upload([("wheat_healthy", 0.9)])
        self.assertEqual(scan["status"], "pending")

    def test_model_error_does_not_break_upload(self):
        broken = FakeModel([])
        broken.predict = mock.Mock(side_effect=RuntimeError("boom"))
        with mock.patch("aimodel.analysis.get_model", return_value=broken), \
                mock.patch("aimodel.analysis.check_quality", return_value=None):
            reply = self.client.post("/api/scans/", {"image": photo(), "source": "upload"}, format="multipart")
        self.assertEqual((reply.status_code, reply.json()["status"]), (201, "pending"))

    def test_results_cannot_be_set_by_user(self):
        scan = self.upload([("not_leaf", 0.9)])
        self.client.patch(f"/api/scans/{scan['id']}/", {"status": "analysed", "is_healthy": True}, format="json")
        self.assertEqual(Scan.objects.get(pk=scan["id"]).status, "not_leaf")


class ThresholdSettingTests(TestCase):
    """AP-06"""

    def setUp(self):
        self.admin = User.objects.create_user(email="a@test.com", password="x", full_name="Admin", role="admin")
        self.api = APIClient()
        self.api.force_authenticate(self.admin)

    def test_default_is_70_percent_with_table(self):
        data = self.api.get("/api/admin/ai-settings/").json()
        self.assertEqual(data["confidence_threshold"], "0.70")
        self.assertTrue(data["threshold_table"])

    def test_change_is_saved_and_logged(self):
        data = self.api.patch("/api/admin/ai-settings/", {"confidence_threshold": "0.80"}, format="json").json()
        self.assertEqual(data["confidence_threshold"], "0.80")
        self.assertEqual(AuditLog.objects.get(action="ai_settings_changed").details["changes"]["confidence_threshold"], ["0.70", "0.80"])

    def test_out_of_range_refused(self):
        for value in ("0.10", "0.99"):
            self.assertEqual(self.api.patch("/api/admin/ai-settings/", {"confidence_threshold": value}, format="json").status_code, 400)

    def test_only_admins(self):
        user = User.objects.create_user(email="u@test.com", password="x", full_name="User")
        client = APIClient()
        client.force_authenticate(user)
        self.assertEqual(client.get("/api/admin/ai-settings/").status_code, 403)


@unittest.skipIf(inference.ort is None, "ONNX Runtime is not installed on this Python version")
class RealModelTests(TestCase):
    """The real models (Vision 1.0 and Pulse 1.0) and the quality check."""

    def test_models_load_and_predict(self):
        for name in ("Vision", "Pulse"):
            release = ModelRelease.objects.get(name=name, version="1.0")
            model = inference.get_model(release)
            self.assertIsNotNone(model, name)
            self.assertEqual(model.label, f"{name} 1.0")
            self.assertEqual(len(model.classes), 20)
            result = model.predict(Image.open(photo()))
            self.assertAlmostEqual(sum(p for _, p in result), 1.0, places=4)

    def test_active_release_decides_which_model_is_used(self):
        self.assertIsNone(inference.get_model())  # nothing released yet
        ModelRelease.objects.filter(name="Pulse").update(status="active")
        self.assertEqual(inference.get_model().label, "Pulse 1.0")

    def test_quality_check(self):
        from .quality import check_quality
        self.assertEqual(check_quality(Image.new("RGB", (100, 100))), "too_small")
        self.assertEqual(check_quality(Image.new("RGB", (400, 400), (5, 5, 5))), "too_dark")
        self.assertEqual(check_quality(Image.new("RGB", (400, 400), (120, 120, 120))), "too_blurry")
        self.assertIsNone(check_quality(Image.open(photo())))
