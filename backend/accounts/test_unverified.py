"""Tests: 30-minute verification links, only the newest link works,
re-registering replaces a never-verified account, and the 24-hour clean-up."""

import datetime
import re

from django.contrib.auth import get_user_model
from django.core import mail
from django.core.cache import cache
from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

User = get_user_model()
DATA = {"full_name": "Ali Raza", "email": "ali@test.com", "password": "Harvest@2026",
        "confirm_password": "Harvest@2026", "accept_privacy": True}


def last_token():
    return re.search(r"token=([^\s]+)", mail.outbox[-1].body).group(1)


class UnverifiedTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()

    def register(self, **extra):
        return self.client.post("/api/auth/register/", {**DATA, **extra}, format="json")

    def verify(self, token):
        return self.client.post("/api/auth/verify-email/", {"token": token}, format="json")

    def test_email_says_30_minutes(self):
        self.register()
        self.assertIn("30 minutes", mail.outbox[-1].body)

    def test_link_expires_after_30_minutes(self):
        self.register()
        token = last_token()
        with self.settings(EMAIL_VERIFICATION_MAX_AGE=-1):
            self.assertEqual(self.verify(token).json()["code"], "expired")

    def test_only_the_newest_link_works(self):
        self.register()
        first = last_token()
        self.client.post("/api/auth/resend-verification/", {"email": "ali@test.com"}, format="json")
        second = last_token()
        self.assertEqual(self.verify(first).json()["code"], "replaced")
        self.assertEqual(self.verify(second).json()["code"], "verified")

    def test_registering_again_replaces_unverified_account(self):
        self.register()
        reply = self.register(full_name="Ali Raza Khan")
        self.assertEqual(reply.status_code, 201)
        self.assertEqual(User.objects.filter(email="ali@test.com").count(), 1)
        self.assertEqual(User.objects.get(email="ali@test.com").full_name, "Ali Raza Khan")

    def test_verified_account_cannot_be_replaced(self):
        self.register()
        self.verify(last_token())
        reply = self.register(full_name="Someone Else")
        self.assertEqual(reply.json()["error_codes"]["email"], ["email_taken"])

    def test_cleanup_deletes_only_old_unverified_users(self):
        old = timezone.now() - datetime.timedelta(hours=25)
        User.objects.create_user(email="old@test.com", password="x", full_name="Old", date_joined=old)
        User.objects.create_user(email="new@test.com", password="x", full_name="New")
        User.objects.create_user(email="ok@test.com", password="x", full_name="Ok", date_joined=old, is_email_verified=True)
        User.objects.create_user(email="ex@test.com", password="x", full_name="Ex", date_joined=old, role="expert")
        call_command("cleanup_unverified", stdout=open("/dev/null", "w"))
        self.assertEqual(
            set(User.objects.values_list("email", flat=True)), {"new@test.com", "ok@test.com", "ex@test.com"}
        )
