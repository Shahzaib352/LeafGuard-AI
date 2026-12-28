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
        self.assertEqual(user.role, User.Role.USER)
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
        self.assertEqual(user.role, User.Role.USER)

    def test_email_is_saved_in_lowercase(self):
        self.register(email="Ali.Raza@Example.COM")
        self.assertTrue(User.objects.filter(email="ali.raza@example.com").exists())

    def test_duplicate_email_shows_clear_error(self):
        self.register()
        User.objects.update(is_email_verified=True)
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
        self.assertEqual(data["user"]["role"], "user")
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


class PasswordResetTests(TestCase):
    """AS-04: reset a forgotten password with a link sent by email."""

    request_url = "/api/auth/password-reset/"
    check_url = "/api/auth/password-reset/check/"
    confirm_url = "/api/auth/password-reset/confirm/"
    NEW_PASSWORD = "NewHarvest#2027"

    def setUp(self):
        cache.clear()
        self.client = APIClient()
        self.user = User.objects.create_user(
            email="hina@example.com", password=STRONG_PASSWORD, full_name="Hina Malik",
            is_email_verified=True,
        )

    def link_parts(self):
        """Asks for a reset email and reads uid and token from the link in it."""
        import re

        self.client.post(self.request_url, {"email": "hina@example.com"}, format="json")
        match = re.search(r"reset-password\?uid=([^&\s]+)&token=(\S+)", mail.outbox[-1].body)
        return match.group(1), match.group(2)

    def confirm(self, uid, token, password=None):
        return self.client.post(
            self.confirm_url,
            {"uid": uid, "token": token, "new_password": password or self.NEW_PASSWORD},
            format="json",
        )

    def login(self, password):
        return self.client.post(
            "/api/auth/login/", {"email": "hina@example.com", "password": password}, format="json"
        )

    def test_reset_email_is_sent_to_registered_user(self):
        response = self.client.post(self.request_url, {"email": "Hina@Example.com"}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["hina@example.com"])
        self.assertIn(f"{settings.FRONTEND_URL}/reset-password?uid=", mail.outbox[0].body)

    def test_same_reply_for_unknown_email(self):
        known = self.client.post(self.request_url, {"email": "hina@example.com"}, format="json")
        unknown = self.client.post(self.request_url, {"email": "nobody@example.com"}, format="json")
        self.assertEqual(unknown.status_code, 200)
        self.assertEqual(known.json(), unknown.json())
        self.assertEqual(len(mail.outbox), 1)

    def test_no_email_for_suspended_account(self):
        self.user.is_active = False
        self.user.save()
        self.client.post(self.request_url, {"email": "hina@example.com"}, format="json")
        self.assertEqual(len(mail.outbox), 0)

    def test_check_says_link_is_valid(self):
        uid, token = self.link_parts()
        response = self.client.post(self.check_url, {"uid": uid, "token": token}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["code"], "valid")

    def test_new_password_works_and_old_password_stops_working(self):
        uid, token = self.link_parts()
        response = self.confirm(uid, token)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.login(STRONG_PASSWORD).status_code, 401)
        self.assertEqual(self.login(self.NEW_PASSWORD).status_code, 200)

    def test_link_works_only_once(self):
        uid, token = self.link_parts()
        self.confirm(uid, token)
        again = self.confirm(uid, token, password="Another#Pass2028")
        self.assertEqual(again.status_code, 400)
        self.assertEqual(again.json()["code"], "invalid_link")
        check = self.client.post(self.check_url, {"uid": uid, "token": token}, format="json")
        self.assertEqual(check.status_code, 400)

    def test_expired_link_is_rejected(self):
        uid, token = self.link_parts()
        with override_settings(PASSWORD_RESET_TIMEOUT=-1):
            response = self.confirm(uid, token)
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["code"], "invalid_link")
        self.assertEqual(self.login(STRONG_PASSWORD).status_code, 200)  # password unchanged

    def test_changed_or_made_up_link_is_rejected(self):
        uid, token = self.link_parts()
        self.assertEqual(self.confirm(uid, token[:-2] + "zz").status_code, 400)
        self.assertEqual(self.confirm("bm90LWEtdXNlcg", token).status_code, 400)
        self.assertEqual(self.confirm("!!!", token).status_code, 400)

    def test_new_password_must_follow_the_rules(self):
        uid, token = self.link_parts()
        response = self.confirm(uid, token, password="weakpass")
        self.assertEqual(response.status_code, 400)
        messages = " ".join(response.json()["new_password"])
        self.assertIn("capital letter", messages)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(STRONG_PASSWORD))  # password unchanged
        # The link still works after a rejected attempt.
        self.assertEqual(self.confirm(uid, token).status_code, 200)

    def test_reset_signs_out_every_device(self):
        session = self.login(STRONG_PASSWORD).json()
        uid, token = self.link_parts()
        self.confirm(uid, token)

        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {session['access']}")
        self.assertEqual(self.client.get("/api/auth/me/").status_code, 401)
        self.client.credentials()
        renew = self.client.post("/api/auth/token/refresh/", {"refresh": session["refresh"]}, format="json")
        self.assertEqual(renew.status_code, 401)

    def test_new_sign_in_works_after_reset(self):
        uid, token = self.link_parts()
        self.confirm(uid, token)
        access = self.login(self.NEW_PASSWORD).json()["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
        self.assertEqual(self.client.get("/api/auth/me/").status_code, 200)

    def test_reset_clears_sign_in_pause(self):
        for _ in range(5):
            self.login("Wrong@2026")
        self.assertEqual(self.login(STRONG_PASSWORD).status_code, 429)
        uid, token = self.link_parts()
        self.confirm(uid, token)
        self.assertEqual(self.login(self.NEW_PASSWORD).status_code, 200)

    def test_signing_in_cancels_an_unused_link(self):
        # Django's design: a successful sign-in makes older reset links stop working.
        uid, token = self.link_parts()
        self.login(STRONG_PASSWORD)
        self.assertEqual(self.confirm(uid, token).status_code, 400)

    def test_reset_confirms_email_of_unverified_user(self):
        self.user.is_email_verified = False
        self.user.save()
        uid, token = self.link_parts()
        self.confirm(uid, token)
        self.user.refresh_from_db()
        self.assertTrue(self.user.is_email_verified)


class ErrorCodeTests(TestCase):
    """AS-05: error replies carry codes so the app can show them in Urdu."""

    def setUp(self):
        cache.clear()
        self.client = APIClient()

    def test_register_errors_have_codes(self):
        User.objects.create_user(email="taken@example.com", password=STRONG_PASSWORD, full_name="Taken", is_email_verified=True)
        response = self.client.post("/api/auth/register/", {
            "full_name": "A", "email": "taken@example.com", "password": "password", "accept_privacy": False,
        }, format="json")
        codes = response.json()["error_codes"]
        self.assertEqual(codes["full_name"], ["name_too_short"])
        self.assertEqual(codes["email"], ["email_taken"])
        self.assertEqual(codes["accept_privacy"], ["privacy_required"])

    def test_password_rule_codes(self):
        response = self.client.post("/api/auth/register/", {
            "full_name": "Ali Raza", "email": "ali@example.com", "password": "password", "accept_privacy": True,
        }, format="json")
        codes = response.json()["error_codes"]["password"]
        self.assertIn("password_too_common", codes)
        self.assertIn("password_no_upper", codes)

    def test_register_saves_language(self):
        self.client.post("/api/auth/register/", {
            "full_name": "Ali Raza", "email": "ali@example.com", "password": STRONG_PASSWORD,
            "accept_privacy": True, "preferred_language": "ur",
        }, format="json")
        self.assertEqual(User.objects.get(email="ali@example.com").preferred_language, "ur")


class ProfileTests(TestCase):
    """AS-05: change name, phone number, language and password."""

    me_url = "/api/auth/me/"
    password_url = "/api/auth/change-password/"

    def setUp(self):
        cache.clear()
        self.client = APIClient()
        self.user = User.objects.create_user(
            email="zara@example.com", password=STRONG_PASSWORD, full_name="Zara Khan", is_email_verified=True,
        )
        session = self.client.post(
            "/api/auth/login/", {"email": "zara@example.com", "password": STRONG_PASSWORD}, format="json"
        ).json()
        self.refresh = session["refresh"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {session['access']}")

    def patch(self, data):
        return self.client.patch(self.me_url, data, format="json")

    def test_change_name_phone_and_language(self):
        response = self.patch({"full_name": "Zara Ahmed Khan", "phone": "0300 1234567", "preferred_language": "ur"})
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["full_name"], "Zara Ahmed Khan")
        self.assertEqual(data["phone"], "+923001234567")
        self.assertEqual(data["preferred_language"], "ur")
        self.user.refresh_from_db()
        self.assertEqual(self.user.preferred_language, "ur")

    def test_language_comes_back_at_next_login(self):
        self.patch({"preferred_language": "ur"})
        self.client.credentials()
        login = self.client.post(
            "/api/auth/login/", {"email": "zara@example.com", "password": STRONG_PASSWORD}, format="json"
        )
        self.assertEqual(login.json()["user"]["preferred_language"], "ur")

    def test_phone_formats(self):
        for entered in ["+92 300 1234567", "0092-300-1234567", "03001234567"]:
            with self.subTest(entered=entered):
                self.assertEqual(self.patch({"phone": entered}).json()["phone"], "+923001234567")
        self.assertEqual(self.patch({"phone": ""}).json()["phone"], "")

    def test_wrong_phone_is_rejected(self):
        for entered in ["12345", "0421234567", "+44 7700 900123", "0300 12345"]:
            with self.subTest(entered=entered):
                response = self.patch({"phone": entered})
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.json()["error_codes"]["phone"], ["invalid_phone"])

    def test_empty_name_is_rejected(self):
        response = self.patch({"full_name": " "})
        self.assertEqual(response.status_code, 400)

    def test_unknown_language_is_rejected(self):
        self.assertEqual(self.patch({"preferred_language": "fr"}).status_code, 400)

    def test_email_and_role_cannot_be_changed_here(self):
        self.patch({"email": "other@example.com", "role": "admin"})
        self.user.refresh_from_db()
        self.assertEqual(self.user.email, "zara@example.com")
        self.assertEqual(self.user.role, "user")

    def test_profile_needs_login(self):
        self.client.credentials()
        self.assertEqual(self.patch({"full_name": "X Y"}).status_code, 401)

    def change_password(self, current, new):
        return self.client.post(self.password_url, {"current_password": current, "new_password": new}, format="json")

    def test_change_password(self):
        response = self.change_password(STRONG_PASSWORD, "Fresh#Crop2027")
        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("Fresh#Crop2027"))
        # This device keeps working with the new tokens it received.
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.json()['access']}")
        self.assertEqual(self.client.get(self.me_url).status_code, 200)

    def test_change_password_signs_out_other_devices(self):
        self.change_password(STRONG_PASSWORD, "Fresh#Crop2027")
        self.client.credentials()
        renew = self.client.post("/api/auth/token/refresh/", {"refresh": self.refresh}, format="json")
        self.assertEqual(renew.status_code, 401)

    def test_wrong_current_password(self):
        response = self.change_password("Wrong@2026", "Fresh#Crop2027")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["error_codes"]["current_password"], ["wrong_current_password"])
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(STRONG_PASSWORD))

    def test_new_password_rules_and_must_differ(self):
        weak = self.change_password(STRONG_PASSWORD, "weakpass")
        self.assertIn("password_no_upper", weak.json()["error_codes"]["new_password"])
        same = self.change_password(STRONG_PASSWORD, STRONG_PASSWORD)
        self.assertEqual(same.json()["error_codes"]["new_password"], ["same_password"])


class RoleMigrationTests(TestCase):
    def test_new_accounts_are_users(self):
        user = User.objects.create_user(email="new@example.com", password=STRONG_PASSWORD, full_name="New Person")
        self.assertEqual(user.role, "user")
        self.assertEqual([c[0] for c in User.Role.choices], ["user", "expert", "admin"])


class AdminManagementTests(TestCase):
    """AP-02 and expert accounts: only admins can manage users and experts."""

    def setUp(self):
        cache.clear()
        self.client = APIClient()
        self.admin = User.objects.create_superuser(
            email="shahzaib@example.com", password=STRONG_PASSWORD, full_name="Shahzaib Jawaid"
        )
        self.ali = User.objects.create_user(
            email="ali@example.com", password=STRONG_PASSWORD, full_name="Ali Raza", is_email_verified=True
        )
        self.sara = User.objects.create_user(
            email="sara@example.com", password=STRONG_PASSWORD, full_name="Sara Malik", is_email_verified=True
        )
        self.sign_in_as(self.admin)

    def sign_in_as(self, user, password=STRONG_PASSWORD):
        self.client.credentials()
        data = self.client.post(
            "/api/auth/login/", {"email": user.email, "password": password}, format="json"
        ).json()
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {data['access']}")
        return data

    def create_expert(self, **changes):
        data = {"full_name": "Dr Hamza", "email": "hamza.expert@example.com", "phone": "0301 2345678",
                "temporary_password": "Temp#Pass2026"}
        data.update(changes)
        return self.client.post("/api/admin/experts/", data, format="json")

    # --- access ---

    def test_users_and_experts_cannot_use_admin_pages(self):
        self.sign_in_as(self.ali)
        for url in ["/api/admin/stats/", "/api/admin/users/"]:
            self.assertEqual(self.client.get(url).status_code, 403)
        self.assertEqual(self.create_expert().status_code, 403)
        self.client.credentials()
        self.assertEqual(self.client.get("/api/admin/users/").status_code, 401)

    def test_nobody_can_make_themselves_admin_or_expert(self):
        self.sign_in_as(self.ali)
        self.client.patch("/api/auth/me/", {"role": "admin"}, format="json")
        self.client.patch("/api/auth/me/", {"role": "expert"}, format="json")
        self.ali.refresh_from_db()
        self.assertEqual(self.ali.role, "user")

    # --- AP-02: search and filters ---

    def test_list_hides_admins(self):
        emails = [u["email"] for u in self.client.get("/api/admin/users/").json()["results"]]
        self.assertIn("ali@example.com", emails)
        self.assertNotIn("shahzaib@example.com", emails)

    def test_search_by_name_or_email(self):
        by_name = self.client.get("/api/admin/users/?search=sara").json()["results"]
        by_email = self.client.get("/api/admin/users/?search=ALI@EXAMPLE").json()["results"]
        self.assertEqual([u["email"] for u in by_name], ["sara@example.com"])
        self.assertEqual([u["email"] for u in by_email], ["ali@example.com"])

    def test_filter_by_role_and_status(self):
        self.create_expert()
        self.client.post(f"/api/admin/users/{self.sara.pk}/suspend/", {}, format="json")
        experts = self.client.get("/api/admin/users/?role=expert").json()["results"]
        suspended = self.client.get("/api/admin/users/?status=suspended").json()["results"]
        self.assertEqual([u["email"] for u in experts], ["hamza.expert@example.com"])
        self.assertEqual([u["email"] for u in suspended], ["sara@example.com"])

    def test_stats(self):
        self.create_expert()
        self.client.post(f"/api/admin/users/{self.ali.pk}/suspend/", {}, format="json")
        self.assertEqual(self.client.get("/api/admin/stats/").json(), {"users": 2, "experts": 1, "suspended": 1})

    # --- AP-02: suspend and reactivate ---

    def test_suspend_blocks_sign_in_and_signs_out_everywhere(self):
        session = self.client.post(
            "/api/auth/login/", {"email": "ali@example.com", "password": STRONG_PASSWORD}, format="json"
        ).json()
        response = self.client.post(
            f"/api/admin/users/{self.ali.pk}/suspend/", {"reason": "Spam uploads"}, format="json"
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json()["is_active"])

        self.client.credentials()
        login = self.client.post(
            "/api/auth/login/", {"email": "ali@example.com", "password": STRONG_PASSWORD}, format="json"
        )
        self.assertEqual(login.json()["code"], "account_suspended")
        renew = self.client.post("/api/auth/token/refresh/", {"refresh": session["refresh"]}, format="json")
        self.assertEqual(renew.status_code, 401)

    def test_suspend_and_reactivate_are_recorded_in_audit_log(self):
        from audit.models import AuditLog

        self.client.post(f"/api/admin/users/{self.ali.pk}/suspend/", {"reason": "Spam uploads"}, format="json")
        self.client.post(f"/api/admin/users/{self.ali.pk}/reactivate/", {}, format="json")
        entries = list(AuditLog.objects.exclude(action="login").order_by("created_at").values_list("action", "actor_email", "target_email", "reason"))
        self.assertEqual(entries, [
            ("user_suspended", "shahzaib@example.com", "ali@example.com", "Spam uploads"),
            ("user_reactivated", "shahzaib@example.com", "ali@example.com", ""),
        ])
        self.client.credentials()
        login = self.client.post(
            "/api/auth/login/", {"email": "ali@example.com", "password": STRONG_PASSWORD}, format="json"
        )
        self.assertEqual(login.status_code, 200)

    def test_admin_accounts_cannot_be_suspended_here(self):
        other_admin = User.objects.create_superuser(email="admin2@example.com", password=STRONG_PASSWORD, full_name="Admin Two")
        for target in [self.admin, other_admin]:
            response = self.client.post(f"/api/admin/users/{target.pk}/suspend/", {}, format="json")
            self.assertEqual(response.status_code, 404)

    def test_any_admin_can_manage(self):
        other_admin = User.objects.create_superuser(email="admin2@example.com", password=STRONG_PASSWORD, full_name="Admin Two")
        self.sign_in_as(other_admin)
        self.assertEqual(self.client.get("/api/admin/users/").status_code, 200)

    # --- Expert accounts ---

    def test_create_expert(self):
        response = self.create_expert()
        self.assertEqual(response.status_code, 201)
        expert = User.objects.get(email="hamza.expert@example.com")
        self.assertEqual(expert.role, "expert")
        self.assertTrue(expert.is_email_verified)
        self.assertTrue(expert.must_change_password)
        self.assertEqual(expert.phone, "+923012345678")
        self.assertNotIn("Temp#Pass2026", str(response.json()))

    def test_expert_checks(self):
        taken = self.create_expert(email="ali@example.com")
        self.assertEqual(taken.json()["error_codes"]["email"], ["email_taken"])
        weak = self.create_expert(temporary_password="weak")
        self.assertIn("password_no_upper", weak.json()["error_codes"]["temporary_password"])
        phone = self.create_expert(phone="123")
        self.assertEqual(phone.json()["error_codes"]["phone"], ["invalid_phone"])

    def test_expert_must_change_temporary_password_first(self):
        self.create_expert()
        expert = User.objects.get(email="hamza.expert@example.com")
        data = self.sign_in_as(expert, "Temp#Pass2026")
        self.assertTrue(data["user"]["must_change_password"])
        self.assertEqual(data["user"]["role"], "expert")
        # A page protected by the default rule waits until the password is changed.
        from rest_framework.test import APIRequestFactory

        from .permissions import PasswordChangeNotRequired

        request = APIRequestFactory().get("/")
        request.user = expert
        self.assertFalse(PasswordChangeNotRequired().has_permission(request, None))
        # Who-am-I still works, and changing the password clears the rule.
        self.assertEqual(self.client.get("/api/auth/me/").status_code, 200)
        changed = self.client.post(
            "/api/auth/change-password/",
            {"current_password": "Temp#Pass2026", "new_password": "Expert#Own2027"},
            format="json",
        )
        self.assertEqual(changed.status_code, 200)
        expert.refresh_from_db()
        self.assertFalse(expert.must_change_password)
        request.user = expert
        self.assertTrue(PasswordChangeNotRequired().has_permission(request, None))

    def test_admin_edits_expert_but_not_password(self):
        self.create_expert()
        expert = User.objects.get(email="hamza.expert@example.com")
        response = self.client.patch(
            f"/api/admin/experts/{expert.pk}/",
            {"full_name": "Dr Hamza Ali", "email": "Hamza.Ali@Example.com", "password": "Hacked#2026"},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        expert.refresh_from_db()
        self.assertEqual(expert.full_name, "Dr Hamza Ali")
        self.assertEqual(expert.email, "hamza.ali@example.com")
        self.assertTrue(expert.check_password("Temp#Pass2026"))
        from audit.models import AuditLog

        entry = AuditLog.objects.get(action="expert_updated")
        self.assertEqual(entry.details["changes"]["full_name"], ["Dr Hamza", "Dr Hamza Ali"])

    def test_only_experts_can_be_edited_or_deleted_here(self):
        self.assertEqual(self.client.patch(f"/api/admin/experts/{self.ali.pk}/", {"full_name": "X Y"}, format="json").status_code, 404)
        self.assertEqual(self.client.delete(f"/api/admin/experts/{self.ali.pk}/").status_code, 404)
        self.assertEqual(self.client.delete(f"/api/admin/experts/{self.admin.pk}/").status_code, 404)

    def test_delete_expert(self):
        from audit.models import AuditLog

        self.create_expert()
        expert = User.objects.get(email="hamza.expert@example.com")
        response = self.client.delete(f"/api/admin/experts/{expert.pk}/", {"reason": "Left the project"}, format="json")
        self.assertEqual(response.status_code, 204)
        self.assertFalse(User.objects.filter(email="hamza.expert@example.com").exists())
        entry = AuditLog.objects.get(action="expert_deleted")
        self.assertEqual(entry.target_email, "hamza.expert@example.com")
        self.assertIsNone(entry.target)
        self.assertEqual(entry.reason, "Left the project")

    def test_suspend_expert(self):
        self.create_expert()
        expert = User.objects.get(email="hamza.expert@example.com")
        self.assertEqual(self.client.post(f"/api/admin/users/{expert.pk}/suspend/", {}, format="json").status_code, 200)
        expert.refresh_from_db()
        self.assertFalse(expert.is_active)
