"""Tests for AP-09: the admin reads the audit log."""

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from .models import AuditLog, record

User = get_user_model()
PASSWORD = "Harvest@2026"


class AuditLogTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            email="admin@test.com", password=PASSWORD, full_name="Shahzaib Admin", role="admin", is_email_verified=True
        )
        self.farmer = User.objects.create_user(
            email="farmer@test.com", password=PASSWORD, full_name="Ali Farmer", is_email_verified=True
        )
        self.api = APIClient()
        self.api.force_authenticate(self.admin)

    def entries(self, query=""):
        reply = self.api.get("/api/admin/audit/" + query)
        self.assertEqual(reply.status_code, 200)
        return reply.json()

    def test_successful_sign_in_is_recorded(self):
        APIClient().post("/api/auth/login/", {"email": "farmer@test.com", "password": PASSWORD}, format="json")
        entry = AuditLog.objects.get(action="login")
        self.assertEqual(entry.actor, self.farmer)

    def test_failed_sign_in_is_not_recorded_as_login(self):
        APIClient().post("/api/auth/login/", {"email": "farmer@test.com", "password": "Wrong@1234"}, format="json")
        self.assertFalse(AuditLog.objects.filter(action="login").exists())

    def test_entry_shows_user_action_and_time(self):
        record(self.admin, AuditLog.Action.USER_SUSPENDED, target=self.farmer, reason="Spam")
        entry = self.entries()["results"][0]
        self.assertEqual(entry["actor"], {"email": "admin@test.com", "name": "Shahzaib Admin"})
        self.assertEqual(entry["action"], "user_suspended")
        self.assertEqual(entry["target_email"], "farmer@test.com")
        self.assertTrue(entry["created_at"])

    def test_newest_first_and_paged(self):
        for _ in range(30):
            record(self.admin, AuditLog.Action.LOGIN)
        record(self.admin, AuditLog.Action.CROP_ADDED, details={"crop": "Citrus"})
        data = self.entries()
        self.assertEqual(data["count"], 31)
        self.assertEqual(len(data["results"]), 25)
        self.assertEqual(data["results"][0]["action"], "crop_added")

    def test_search_by_email_name_reason_and_details(self):
        record(self.admin, AuditLog.Action.USER_SUSPENDED, target=self.farmer, reason="Spam uploads")
        record(self.admin, AuditLog.Action.CROP_ADDED, details={"crop": "Citrus"})
        record(self.farmer, AuditLog.Action.LOGIN)
        self.assertEqual(self.entries("?q=farmer@test")["count"], 2)
        self.assertEqual(self.entries("?q=Ali Farmer")["count"], 1)
        self.assertEqual(self.entries("?q=spam")["count"], 1)
        self.assertEqual(self.entries("?q=citrus")["count"], 1)

    def test_filter_by_action(self):
        record(self.admin, AuditLog.Action.LOGIN)
        record(self.admin, AuditLog.Action.CROP_ADDED, details={"crop": "Citrus"})
        self.assertEqual(self.entries("?action=crop_added")["count"], 1)
        self.assertEqual(self.entries("?action=unknown")["count"], 2)

    def test_deleted_account_shows_only_its_number(self):
        AuditLog.objects.create(actor=None, actor_email="", action="account_deleted", details={"user_id": 7})
        self.assertEqual(self.entries()["results"][0]["actor"]["deleted_user_id"], 7)

    def test_log_cannot_be_changed(self):
        entry = record(self.admin, AuditLog.Action.LOGIN)
        self.assertEqual(self.api.post("/api/admin/audit/", {}).status_code, 405)
        self.assertEqual(self.api.patch(f"/api/admin/audit/{entry.id}/", {}).status_code, 404)
        self.assertEqual(self.api.delete("/api/admin/audit/").status_code, 405)

    def test_only_admins_can_read(self):
        expert = User.objects.create_user(email="e@test.com", password=PASSWORD, full_name="Expert", role="expert")
        for person in (self.farmer, expert):
            client = APIClient()
            client.force_authenticate(person)
            self.assertEqual(client.get("/api/admin/audit/").status_code, 403)
        self.assertEqual(APIClient().get("/api/admin/audit/").status_code, 401)
