"""Tests for ET-02: model name and version for users, full details for the admin."""

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from audit.models import AuditLog

from .models import ModelRelease

User = get_user_model()


class ModelReleaseTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(email="a@test.com", password="x", full_name="Admin", role="admin")
        self.user = User.objects.create_user(email="u@test.com", password="x", full_name="User")
        self.api = APIClient()
        self.api.force_authenticate(self.admin)
        self.farmer = APIClient()
        self.farmer.force_authenticate(self.user)
        self.vision = ModelRelease.objects.get(name="Vision", version="1.0")

    def info(self):
        return self.farmer.get("/api/model/").json()

    def test_first_model_is_coming_soon(self):
        self.assertEqual(self.info(), {"current": None, "upcoming": {"name": "Vision", "version": "1.0"}})

    def test_users_see_only_name_and_version(self):
        self.api.patch(f"/api/admin/models/{self.vision.id}/", {"status": "active"}, format="json")
        info = self.info()
        self.assertEqual(info["current"], {"name": "Vision", "version": "1.0"})
        self.assertNotIn("notes", str(info))

    def test_release_retires_the_previous_model(self):
        self.api.patch(f"/api/admin/models/{self.vision.id}/", {"status": "active"}, format="json")
        self.assertEqual(self.info()["upcoming"], {"name": "Pulse", "version": "1.0"})
        pulse = ModelRelease.objects.get(name="Pulse", version="1.0")
        self.api.patch(f"/api/admin/models/{pulse.id}/", {"status": "active"}, format="json")
        self.vision.refresh_from_db()
        self.assertEqual(self.vision.status, "retired")
        self.assertEqual(self.info(), {"current": {"name": "Pulse", "version": "1.0"}, "upcoming": None})

    def test_admin_can_switch_back_to_a_retired_model(self):
        pulse = ModelRelease.objects.get(name="Pulse", version="1.0")
        self.api.patch(f"/api/admin/models/{self.vision.id}/", {"status": "active"}, format="json")
        self.api.patch(f"/api/admin/models/{pulse.id}/", {"status": "active"}, format="json")
        reply = self.api.patch(f"/api/admin/models/{self.vision.id}/", {"status": "active"}, format="json")
        self.assertEqual(reply.status_code, 200, reply.content)
        pulse.refresh_from_db()
        self.assertEqual(pulse.status, "retired")
        self.assertEqual(self.info()["current"], {"name": "Vision", "version": "1.0"})
        self.assertIsNone(reply.json()["retired_at"])

    def test_version_without_model_files_cannot_be_used(self):
        new = self.api.post("/api/admin/models/", {"name": "Vision", "version": "9.0"}, format="json").json()
        self.assertFalse(new["files_ready"])
        reply = self.api.patch(f"/api/admin/models/{new['id']}/", {"status": "active"}, format="json")
        self.assertEqual(reply.json()["error_codes"]["status"], ["model_files_missing"])

    def test_both_shipped_models_have_their_files(self):
        data = self.api.get("/api/admin/models/").json()["releases"]
        ready = {f"{r['name']} {r['version']}": r["files_ready"] for r in data}
        self.assertEqual(ready, {"Vision 1.0": True, "Pulse 1.0": True})

    def test_new_versions_always_start_as_coming_soon(self):
        reply = self.api.post("/api/admin/models/", {"name": "Vision", "version": "2.0", "status": "active"}, format="json")
        self.assertEqual(reply.json()["error_codes"]["status"], ["model_status_not_allowed"])
        reply = self.api.post("/api/admin/models/", {"name": "Vision", "version": "2.0"}, format="json")
        self.assertEqual(reply.json()["status"], "upcoming")

    def test_duplicate_and_invalid_changes_refused(self):
        reply = self.api.post("/api/admin/models/", {"name": "vision", "version": "1.0"}, format="json")
        self.assertEqual(reply.json()["error_codes"]["version"], ["model_version_taken"])
        reply = self.api.patch(f"/api/admin/models/{self.vision.id}/", {"status": "retired"}, format="json")
        self.assertEqual(reply.json()["error_codes"]["status"], ["model_status_not_allowed"])
        self.api.patch(f"/api/admin/models/{self.vision.id}/", {"status": "active"}, format="json")
        reply = self.api.patch(f"/api/admin/models/{self.vision.id}/", {"version": "9.9"}, format="json")
        self.assertEqual(reply.json()["error_codes"]["version"], ["model_locked"])

    def test_admin_sees_notes_and_training_numbers(self):
        data = self.api.get("/api/admin/models/").json()
        notes = {r["name"]: r["notes"] for r in data["releases"]}
        self.assertIn("Sprint 3", notes["Vision"])
        self.assertIn("MobileNetV3", notes["Pulse"])
        self.assertEqual(set(data["training"]), {"consenting_users", "eligible_scans", "all_scans"})

    def test_release_is_written_to_audit_log(self):
        self.api.patch(f"/api/admin/models/{self.vision.id}/", {"status": "active"}, format="json")
        entry = AuditLog.objects.get(action="model_released")
        self.assertEqual(entry.details["model"], "Vision 1.0")

    def test_only_admins_manage_models(self):
        self.assertEqual(self.farmer.get("/api/admin/models/").status_code, 403)
        self.assertEqual(self.farmer.patch(f"/api/admin/models/{self.vision.id}/", {"status": "active"}).status_code, 403)
        self.assertEqual(APIClient().get("/api/model/").status_code, 401)
