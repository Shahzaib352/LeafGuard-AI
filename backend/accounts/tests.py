from django.conf import settings
from django.contrib.auth import get_user_model
from django.core import mail
from django.core.cache import cache
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from .tokens import make_email_verification_token

User = get_user_model()

STRONG_PASSWORD = "Harvest@2026"


class UserModelTests(TestCase):
    def test_create_user_with_email(self):
        user = User.objects.create_user(
            email="Farmer@Example.com", password="StrongPass123", full_name="Test Farmer"
        )
        self.assertEqual(user.email, "farmer@example.com")
        self.assertTrue(user.check_password("StrongPass123"))
        self.assertEqual(user.role, User.Role.FARMER)
        self.assertEqual(user.preferred_language, User.Language.ENGLISH)
        self.assertFalse(user.is_email_verified)
        self.assertTrue(user.is_active)
        self.assertFalse(user.is_staff)

    def test_create_superuser_is_admin(self):
        admin = User.objects.create_superuser(
            email="admin@example.com", password="StrongPass123", full_name="Admin"
        )
        self.assertTrue(admin.is_staff)
        self.assertTrue(admin.is_superuser)
        self.assertEqual(admin.role, User.Role.ADMIN)

    def test_email_is_required(self):
        with self.assertRaises(ValueError):
            User.objects.create_user(email="", password="StrongPass123", full_name="No Email")


class RegistrationTests(TestCase):
    """AS-01: register with name, email, password and privacy notice."""

    url = "/api/auth/register/"

    def setUp(self):
        cache.clear()  # reset the request limits between tests
        self.client = APIClient()

    def register(self, **changes):
        data = {
            "full_name": "Ali Raza",
            "email": "ali.raza@example.com",
            "password": STRONG_PASSWORD,
            "accept_privacy": True,
        }
        data.update(changes)
        return self.client.post(self.url, data, format="json")

    def test_successful_registration(self):
        response = self.register()
        self.assertEqual(response.status_code, 201)

        user = User.objects.get(email="ali.raza@example.com")
        self.assertEqual(user.full_name, "Ali Raza")
        self.assertTrue(user.check_password(STRONG_PASSWORD))
        self.assertNotEqual(user.password, STRONG_PASSWORD)  # stored only as a hash
        self.assertFalse(user.is_email_verified)
        self.assertIsNotNone(user.privacy_accepted_at)
        self.assertEqual(user.privacy_notice_version, settings.PRIVACY_NOTICE_VERSION)
        self.assertEqual(user.role, User.Role.FARMER)

    def test_email_is_saved_in_lowercase(self):
        self.register(email="Ali.Raza@Example.COM")
        self.assertTrue(User.objects.filter(email="ali.raza@example.com").exists())

    def test_duplicate_email_shows_clear_error(self):
        self.register()
        response = self.register(email="ALI.RAZA@example.com", full_name="Someone Else")
        self.assertEqual(response.status_code, 400)
        self.assertIn("already exists", response.json()["email"][0])
        self.assertEqual(User.objects.count(), 1)

    def test_privacy_notice_must_be_accepted(self):
        response = self.register(accept_privacy=False)
        self.assertEqual(response.status_code, 400)
        self.assertIn("accept_privacy", response.json())
        self.assertFalse(User.objects.exists())

    def test_name_is_required(self):
        response = self.register(full_name="")
        self.assertEqual(response.status_code, 400)
        self.assertIn("full_name", response.json())

    def test_invalid_email_is_rejected(self):
        response = self.register(email="not-an-email")
        self.assertEqual(response.status_code, 400)
        self.assertIn("email", response.json())

    def test_password_rules(self):
        weak_passwords = {
            "Ab@1xyz": "8 characters",        # too short
            "harvest@2026": "capital letter",  # no capital letter
            "HARVEST@2026": "small letter",    # no small letter
            "Harvest@Field": "number",         # no number
            "Harvest2026": "special character",  # no special character
        }
        for password, expected in weak_passwords.items():
            with self.subTest(password=password):
                response = self.register(password=password)
                self.assertEqual(response.status_code, 400)
                messages = " ".join(response.json()["password"])
                self.assertIn(expected, messages)
        self.assertFalse(User.objects.exists())

    def test_verification_email_is_sent(self):
        self.register()
        self.assertEqual(len(mail.outbox), 1)
        message = mail.outbox[0]
        self.assertEqual(message.to, ["ali.raza@example.com"])
        self.assertIn(f"{settings.FRONTEND_URL}/verify-email?token=", message.body)


class EmailVerificationTests(TestCase):
    """AS-02: verify email with the link, and get a new link if it expired."""

    verify_url = "/api/auth/verify-email/"
    resend_url = "/api/auth/resend-verification/"

    def setUp(self):
        cache.clear()
        self.client = APIClient()
        self.user = User.objects.create_user(
            email="sana@example.com", password=STRONG_PASSWORD, full_name="Sana Khan"
        )

    def verify(self, token):
        return self.client.post(self.verify_url, {"token": token}, format="json")

    def test_valid_link_verifies_account(self):
        response = self.verify(make_email_verification_token(self.user))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["code"], "verified")
        self.user.refresh_from_db()
        self.assertTrue(self.user.is_email_verified)

    def test_opening_link_again_says_already_verified(self):
        token = make_email_verification_token(self.user)
        self.verify(token)
        response = self.verify(token)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["code"], "already_verified")

    @override_settings(EMAIL_VERIFICATION_MAX_AGE=-1)
    def test_expired_link_is_rejected(self):
        response = self.verify(make_email_verification_token(self.user))
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["code"], "expired")
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_email_verified)

    def test_changed_link_is_rejected(self):
        token = make_email_verification_token(self.user)
        response = self.verify(token[:-3] + "abc")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["code"], "invalid")

    def test_link_stops_working_if_email_changed(self):
        token = make_email_verification_token(self.user)
        self.user.email = "new.address@example.com"
        self.user.save()
        response = self.verify(token)
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["code"], "invalid")

    def test_resend_sends_new_link_to_unverified_user(self):
        response = self.client.post(self.resend_url, {"email": "Sana@Example.com"}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["sana@example.com"])

    def test_resend_gives_same_reply_for_unknown_email(self):
        known = self.client.post(self.resend_url, {"email": "sana@example.com"}, format="json")
        unknown = self.client.post(self.resend_url, {"email": "nobody@example.com"}, format="json")
        self.assertEqual(unknown.status_code, 200)
        self.assertEqual(known.json(), unknown.json())
        self.assertEqual(len(mail.outbox), 1)  # only the real account got an email

    def test_resend_does_nothing_for_verified_user(self):
        self.user.is_email_verified = True
        self.user.save()
        response = self.client.post(self.resend_url, {"email": "sana@example.com"}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(mail.outbox), 0)


class LoginTests(TestCase):
    """AS-03: secure login, a general error for wrong details, and role-based access."""

    login_url = "/api/auth/login/"
    me_url = "/api/auth/me/"

    def setUp(self):
        cache.clear()
        self.client = APIClient()
        self.user = User.objects.create_user(
            email="bilal@example.com", password=STRONG_PASSWORD, full_name="Bilal Ahmed",
            is_email_verified=True,
        )

    def login(self, email="bilal@example.com", password=STRONG_PASSWORD):
        return self.client.post(self.login_url, {"email": email, "password": password}, format="json")

    def test_login_with_valid_details(self):
        response = self.login()
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("access", data)
        self.assertIn("refresh", data)
        self.assertEqual(data["user"]["email"], "bilal@example.com")
        self.assertEqual(data["user"]["role"], "farmer")
        self.assertNotIn("password", data["user"])
        self.user.refresh_from_db()
        self.assertIsNotNone(self.user.last_login)

    def test_email_is_not_case_sensitive(self):
        self.assertEqual(self.login(email="Bilal@Example.COM").status_code, 200)

    def test_wrong_password_and_unknown_email_give_same_error(self):
        wrong_password = self.login(password="Wrong@2026")
        unknown_email = self.login(email="nobody@example.com")
        self.assertEqual(wrong_password.status_code, 401)
        self.assertEqual(unknown_email.status_code, 401)
        self.assertEqual(wrong_password.json(), unknown_email.json())
        self.assertEqual(wrong_password.json()["detail"], "Email or password is incorrect.")

    def test_missing_fields_give_same_error(self):
        response = self.client.post(self.login_url, {"email": "bilal@example.com"}, format="json")
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["code"], "invalid_credentials")

    def test_unverified_user_cannot_log_in(self):
        self.user.is_email_verified = False
        self.user.save()
        response = self.login()
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.json()["code"], "email_not_verified")
        self.assertNotIn("access", response.json())

    def test_suspended_user_cannot_log_in(self):
        self.user.is_active = False
        self.user.save()
        response = self.login()
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.json()["code"], "account_suspended")

    def test_suspended_user_with_wrong_password_gets_general_error(self):
        self.user.is_active = False
        self.user.save()
        response = self.login(password="Wrong@2026")
        self.assertEqual(response.json()["code"], "invalid_credentials")

    def test_me_needs_login(self):
        self.assertEqual(self.client.get(self.me_url).status_code, 401)

    def test_me_returns_signed_in_user(self):
        access = self.login().json()["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
        response = self.client.get(self.me_url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["full_name"], "Bilal Ahmed")

    def test_access_stops_when_account_is_suspended(self):
        access = self.login().json()["access"]
        self.user.is_active = False
        self.user.save()
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
        self.assertEqual(self.client.get(self.me_url).status_code, 401)

    def test_refresh_gives_new_access_token(self):
        refresh = self.login().json()["refresh"]
        response = self.client.post("/api/auth/token/refresh/", {"refresh": refresh}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertIn("access", response.json())

    def test_logout_cancels_refresh_token(self):
        refresh = self.login().json()["refresh"]
        response = self.client.post("/api/auth/logout/", {"refresh": refresh}, format="json")
        self.assertEqual(response.status_code, 200)
        again = self.client.post("/api/auth/token/refresh/", {"refresh": refresh}, format="json")
        self.assertEqual(again.status_code, 401)

    def test_public_pages_ignore_an_old_token(self):
        self.client.credentials(HTTP_AUTHORIZATION="Bearer not-a-real-token")
        self.assertEqual(self.client.get("/api/health/").status_code, 200)
        response = self.client.post("/api/auth/resend-verification/", {"email": "x@example.com"}, format="json")
        self.assertEqual(response.status_code, 200)

    def test_five_wrong_passwords_pause_the_account(self):
        for _ in range(5):
            self.assertEqual(self.login(password="Wrong@2026").status_code, 401)
        response = self.login()  # even the right password waits now
        self.assertEqual(response.status_code, 429)
        self.assertEqual(response.json()["code"], "too_many_attempts")

    def test_pause_only_affects_that_account(self):
        User.objects.create_user(
            email="other@example.com", password=STRONG_PASSWORD, full_name="Other", is_email_verified=True
        )
        for _ in range(5):
            self.login(password="Wrong@2026")
        self.assertEqual(self.login(email="other@example.com").status_code, 200)

    def test_successful_login_resets_the_count(self):
        for _ in range(4):
            self.login(password="Wrong@2026")
        self.assertEqual(self.login().status_code, 200)
        for _ in range(4):
            self.login(password="Wrong@2026")
        self.assertEqual(self.login().status_code, 200)

    def test_address_limit_blocks_many_requests(self):
        from unittest import mock

        from rest_framework.throttling import ScopedRateThrottle

        # Use a small limit for the test instead of the real 30 per minute.
        with mock.patch.object(ScopedRateThrottle, "THROTTLE_RATES", {"login": "3/minute"}):
            for _ in range(3):
                self.login(email="nobody@example.com", password="Wrong@2026")
            self.assertEqual(self.login().status_code, 429)


class RolePermissionTests(TestCase):
    def test_admin_role_permission(self):
        from rest_framework.test import APIRequestFactory

        from .permissions import IsAdminRole

        factory = APIRequestFactory()
        farmer = User.objects.create_user(email="f@example.com", password=STRONG_PASSWORD, full_name="Farmer")
        admin = User.objects.create_user(
            email="a@example.com", password=STRONG_PASSWORD, full_name="Admin", role=User.Role.ADMIN
        )
        request = factory.get("/")
        request.user = farmer
        self.assertFalse(IsAdminRole().has_permission(request, None))
        request.user = admin
        self.assertTrue(IsAdminRole().has_permission(request, None))
