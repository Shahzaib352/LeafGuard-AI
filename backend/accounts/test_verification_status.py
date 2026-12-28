"""Tests: the "Check your email" screen notices a verification made on another device,
and a failing mail server does not break registration."""

import smtplib
from unittest import mock

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase
from rest_framework.test import APIClient

User = get_user_model()
DATA = {
    "full_name": "Ali Raza", "email": "ali@test.com", "password": "Harvest@2026",
    "confirm_password": "Harvest@2026", "accept_privacy": True,
}


class VerificationStatusTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()

    def register(self):
        reply = self.client.post("/api/auth/register/", DATA, format="json")
        self.assertEqual(reply.status_code, 201, reply.content)
        return reply.json()

    def status(self, token):
        return self.client.get("/api/auth/verification-status/", {"token": token})

    def test_status_changes_when_verified_elsewhere(self):
        token = self.register()["pending_token"]
        self.assertEqual(self.status(token).json(), {"verified": False})
        User.objects.filter(email="ali@test.com").update(is_email_verified=True)
        self.assertEqual(self.status(token).json(), {"verified": True})

    def test_bad_token_refused_and_reveals_nothing(self):
        reply = self.status("made-up")
        self.assertEqual(reply.status_code, 400)
        self.assertNotIn("email", reply.json())

    def test_token_contains_no_email(self):
        token = self.register()["pending_token"]
        self.assertNotIn("ali", token.lower())

    def test_registration_survives_mail_server_failure(self):
        with mock.patch("accounts.views.send_verification_email", side_effect=smtplib.SMTPServerDisconnected("down")), \
                mock.patch("accounts.views.time.sleep"):
            data = self.register()
        self.assertFalse(data["email_sent"])
        self.assertTrue(User.objects.filter(email="ali@test.com").exists())

    def test_email_is_retried_after_a_temporary_refusal(self):
        calls = []

        def flaky(user):
            calls.append(1)
            if len(calls) < 3:
                raise smtplib.SMTPServerDisconnected("Connection unexpectedly closed")

        with mock.patch("accounts.views.send_verification_email", side_effect=flaky), mock.patch("accounts.views.time.sleep"):
            data = self.register()
        self.assertTrue(data["email_sent"])
        self.assertEqual(len(calls), 3)

    def test_registration_reports_email_sent(self):
        self.assertTrue(self.register()["email_sent"])

    def test_resend_and_reset_survive_mail_server_failure(self):
        self.register()
        with mock.patch("accounts.views.send_verification_email", side_effect=OSError("down")), \
                mock.patch("accounts.views.time.sleep"):
            self.assertEqual(self.client.post("/api/auth/resend-verification/", {"email": "ali@test.com"}, format="json").status_code, 200)
        User.objects.filter(email="ali@test.com").update(is_email_verified=True)
        with mock.patch("accounts.views.send_password_reset_email", side_effect=smtplib.SMTPException("down")), \
                mock.patch("accounts.views.time.sleep"):
            self.assertEqual(self.client.post("/api/auth/password-reset/", {"email": "ali@test.com"}, format="json").status_code, 200)
