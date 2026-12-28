"""
Registration (AS-01) and email verification (AS-02) endpoints.

POST /api/auth/register/             create an account and send the verification email
POST /api/auth/verify-email/         confirm the email using the token from the link
POST /api/auth/resend-verification/  send a new verification link

Login (AS-03):

POST /api/auth/login/                sign in with email and password, get tokens
POST /api/auth/token/refresh/        get a new access token with the refresh token
POST /api/auth/logout/               sign out (cancels the refresh token)
GET  /api/auth/me/                   details of the signed-in user
PATCH /api/auth/me/                  change name, phone or language (AS-05)
POST /api/auth/change-password/      change the password while signed in (AS-05)

Password reset (AS-04):

POST /api/auth/password-reset/          send a reset link by email
POST /api/auth/password-reset/check/    check that a reset link is still valid
POST /api/auth/password-reset/confirm/  set a new password using the link
"""

import io
import logging
import smtplib
import time
import json
import zipfile

from django.db import transaction
from django.http import FileResponse
from django.utils import timezone

from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password
from django.contrib.auth.models import update_last_login
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core.cache import cache
from django.core.exceptions import ValidationError as DjangoValidationError
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle, UserRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken
from rest_framework_simplejwt.tokens import RefreshToken

from audit.models import AuditLog, record
from farms.permissions import IsUserRole
from scans.models import Scan

from .emails import send_password_reset_email, send_verification_email
from .serializers import (
    DeleteAccountSerializer,
    ChangePasswordSerializer,
    LoginSerializer,
    LogoutSerializer,
    PasswordResetConfirmSerializer,
    PasswordResetLinkSerializer,
    PasswordResetRequestSerializer,
    ProfileSerializer,
    RegisterSerializer,
    ResendVerificationSerializer,
    UserSerializer,
    VerifyEmailSerializer,
)
from .tokens import (
    TokenExpired,
    TokenInvalid,
    make_pending_verification_token,
    read_email_verification_token,
    read_pending_verification_token,
)

logger = logging.getLogger(__name__)


def try_to_send(send, user):
    """Sends an email; returns False instead of failing if the mail server refuses.

    Gmail sometimes refuses a sign-in from the server for a moment, so it tries
    up to 3 times, 2 seconds apart.
    """
    for attempt in range(1, 4):
        try:
            send(user)
            return True
        except (smtplib.SMTPException, OSError):
            if attempt == 3:
                logger.exception("Could not send email to user %s", user.pk)
                return False
            logger.warning("Email to user %s failed (attempt %s), trying again", user.pk, attempt)
            time.sleep(2)
    return False

User = get_user_model()


class RegisterView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []  # public page: ignore any login token
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "register"

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        email_sent = try_to_send(send_verification_email, user)
        return Response(
            {
                "detail": "Account created. Please check your email to verify your address.",
                "email": user.email,
                "email_sent": email_sent,
                "pending_token": make_pending_verification_token(user),
            },
            status=status.HTTP_201_CREATED,
        )


class VerifyEmailView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []  # public page: ignore any login token
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "verify_email"

    def post(self, request):
        serializer = VerifyEmailSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            user_id, email, sent = read_email_verification_token(serializer.validated_data["token"])
        except TokenExpired:
            return Response(
                {"code": "expired", "detail": "This verification link has expired. Please request a new one."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        except TokenInvalid:
            return Response(
                {"code": "invalid", "detail": "This verification link is not valid."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = User.objects.filter(pk=user_id, email__iexact=email).first()
        if user is None:
            return Response(
                {"code": "invalid", "detail": "This verification link is not valid."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not user.is_email_verified and (
            sent is None or user.verification_sent_at is None
            or abs(user.verification_sent_at.timestamp() - sent) > 0.001
        ):
            return Response(
                {"code": "replaced", "detail": "A newer verification link was sent. Please use the latest email."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if user.is_email_verified:
            return Response({"code": "already_verified", "detail": "Your email is already verified."})

        user.is_email_verified = True
        user.save(update_fields=["is_email_verified"])
        return Response({"code": "verified", "detail": "Your email has been verified."})


class ResendVerificationView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []  # public page: ignore any login token
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "resend_verification"

    def post(self, request):
        serializer = ResendVerificationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = User.objects.filter(
            email__iexact=serializer.validated_data["email"], is_active=True
        ).first()
        if user is not None and not user.is_email_verified:
            try_to_send(send_verification_email, user)

        # Same reply in every case, so the form cannot be used to find out
        # which emails have accounts.
        return Response({
            "detail": "If this email belongs to an account that is not verified yet, "
                      "a new verification link has been sent."
        })


class VerificationStatusView(APIView):
    """GET /api/auth/verification-status/?token=... - {"verified": true/false}.

    Used by the "Check your email" screen to move on by itself when the link
    was opened on another device. The token comes from the registration reply.
    """

    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "verification_status"

    def get(self, request):
        try:
            user_id = read_pending_verification_token(request.query_params.get("token", ""))
        except (TokenExpired, TokenInvalid):
            return Response({"code": "invalid_token", "detail": "This link is not valid."}, status=400)
        verified = User.objects.filter(pk=user_id, is_email_verified=True).exists()
        return Response({"verified": verified})


# After this many wrong passwords for one account, sign-in for that account
# is paused for LOGIN_LOCK_SECONDS. A successful sign-in resets the count.
MAX_FAILED_LOGINS = 5
LOGIN_LOCK_SECONDS = 5 * 60


def _failed_logins_key(email):
    return f"accounts:failed-logins:{email}"


class LoginView(APIView):
    """AS-03: sign in with email and password."""

    permission_classes = [AllowAny]
    authentication_classes = []
    # A loose limit per internet address against automated attacks. Many
    # mobile users can share one address, so the strict limit is per account.
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"

    # Run the password check even when the email is unknown, so both cases
    # take about the same time and cannot be told apart.
    _dummy_password_hash = None

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if not serializer.is_valid():
            return self._wrong_credentials()

        email = serializer.validated_data["email"].strip().lower()
        password = serializer.validated_data["password"]

        if cache.get(_failed_logins_key(email), 0) >= MAX_FAILED_LOGINS:
            return Response(
                {"code": "too_many_attempts",
                 "detail": "Too many wrong attempts for this account. Please wait 5 minutes and try again."},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )

        user = User.objects.filter(email__iexact=email).first()

        if user is None:
            if LoginView._dummy_password_hash is None:
                LoginView._dummy_password_hash = make_password("leafguard-dummy-password")
            User(password=LoginView._dummy_password_hash).check_password(password)
            self._record_failure(email)
            return self._wrong_credentials()

        if not user.check_password(password):
            self._record_failure(email)
            return self._wrong_credentials()

        cache.delete(_failed_logins_key(email))

        if not user.is_active:
            return Response(
                {"code": "account_suspended",
                 "detail": "Your account has been suspended. Please contact the LeafGuard AI team."},
                status=status.HTTP_403_FORBIDDEN,
            )

        if not user.is_email_verified:
            return Response(
                {"code": "email_not_verified",
                 "detail": "Please verify your email address before signing in.",
                 "email": user.email},
                status=status.HTTP_403_FORBIDDEN,
            )

        refresh = RefreshToken.for_user(user)
        update_last_login(None, user)
        record(user, AuditLog.Action.LOGIN)  # AP-09
        return Response({
            "access": str(refresh.access_token),
            "refresh": str(refresh),
            "user": UserSerializer(user).data,
        })

    @staticmethod
    def _record_failure(email):
        key = _failed_logins_key(email)
        cache.add(key, 0, LOGIN_LOCK_SECONDS)
        try:
            cache.incr(key)
        except ValueError:  # the entry expired between the two lines
            cache.set(key, 1, LOGIN_LOCK_SECONDS)

    @staticmethod
    def _wrong_credentials():
        # The same message for a wrong email and a wrong password (AS-03).
        return Response(
            {"code": "invalid_credentials", "detail": "Email or password is incorrect."},
            status=status.HTTP_401_UNAUTHORIZED,
        )


class LogoutView(APIView):
    """AS-03: sign out by cancelling the refresh token."""

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            RefreshToken(serializer.validated_data["refresh"]).blacklist()
        except TokenError:
            pass  # already expired or cancelled: the user is signed out either way
        return Response({"detail": "You have been signed out."})


class MeView(APIView):
    """AS-03: details of the signed-in user. AS-05: change name, phone and language."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)

    def patch(self, request):
        serializer = ProfileSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(UserSerializer(request.user).data)


class ChangePasswordRateThrottle(UserRateThrottle):
    scope = "change_password"


class ChangePasswordView(APIView):
    """
    AS-05: change the password while signed in.

    Other devices are signed out. This device gets new tokens, so the user
    stays signed in here.
    """

    permission_classes = [IsAuthenticated]
    throttle_classes = [ChangePasswordRateThrottle]

    def post(self, request):
        user = request.user
        serializer = ChangePasswordSerializer(data=request.data, context={"user": user})
        serializer.is_valid(raise_exception=True)

        user.set_password(serializer.validated_data["new_password"])
        # An expert who had a temporary password can now use the app.
        user.must_change_password = False
        user.save(update_fields=["password", "must_change_password"])

        for outstanding in OutstandingToken.objects.filter(user=user):
            BlacklistedToken.objects.get_or_create(token=outstanding)

        refresh = RefreshToken.for_user(user)
        return Response({
            "code": "password_changed",
            "detail": "Your password has been changed. Other devices have been signed out.",
            "access": str(refresh.access_token),
            "refresh": str(refresh),
        })


INVALID_RESET_LINK = {
    "code": "invalid_link",
    "detail": "This reset link has expired or has already been used. Please ask for a new one.",
}


def _user_from_reset_link(uid, token):
    """Returns the user if the reset link is genuine, not expired and not used yet."""
    try:
        user_id = force_str(urlsafe_base64_decode(uid))
        user = User.objects.get(pk=user_id, is_active=True)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        return None
    if not default_token_generator.check_token(user, token):
        return None
    return user


class PasswordResetRequestView(APIView):
    """AS-04: send a password reset link."""

    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "password_reset"

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = User.objects.filter(
            email__iexact=serializer.validated_data["email"], is_active=True
        ).first()
        if user is not None:
            try_to_send(send_password_reset_email, user)

        # Same reply in every case, so nobody can find out which emails have accounts.
        return Response({
            "detail": "If this email is registered, we have sent a link to reset your password. "
                      "It works for 1 hour."
        })


class PasswordResetCheckView(APIView):
    """AS-04: tells the reset page whether the link can still be used."""

    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "password_reset_confirm"

    def post(self, request):
        serializer = PasswordResetLinkSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        if _user_from_reset_link(data["uid"], data["token"]) is None:
            return Response(INVALID_RESET_LINK, status=status.HTTP_400_BAD_REQUEST)
        return Response({"code": "valid"})


class PasswordResetConfirmView(APIView):
    """AS-04: set a new password. The old password and all sign-ins stop working."""

    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "password_reset_confirm"

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        user = _user_from_reset_link(data["uid"], data["token"])
        if user is None:
            return Response(INVALID_RESET_LINK, status=status.HTTP_400_BAD_REQUEST)

        try:
            validate_password(data["new_password"], user=user)
        except DjangoValidationError as exc:
            return Response(
                {"new_password": list(exc.messages),
                 "error_codes": {"new_password": [e.code for e in exc.error_list]}},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user.set_password(data["new_password"])
        # Opening a link sent to the email proves the user owns that address.
        user.is_email_verified = True
        user.save(update_fields=["password", "is_email_verified"])

        # Sign the account out everywhere: cancel every saved refresh token.
        # (Access tokens stop working too, because the password has changed.)
        for outstanding in OutstandingToken.objects.filter(user=user):
            BlacklistedToken.objects.get_or_create(token=outstanding)

        # Clear any sign-in pause from earlier wrong passwords.
        cache.delete(_failed_logins_key(user.email))

        return Response({"detail": "Your password has been changed. Please sign in with your new password."})


# --- AS-10: export my data, delete my account --------------------------------


class DataExportThrottle(UserRateThrottle):
    scope = "data_export"


class AccountDeleteThrottle(UserRateThrottle):
    scope = "account_delete"


def _review(scan):
    case = getattr(scan, "review", None)
    if not case:
        return None
    return {
        "status": case.status,
        "your_note": case.farmer_note,
        "decision": case.decision,
        "disease": case.disease.name_en if case.disease else ("Healthy" if case.is_healthy else None),
        "reason": case.reason,
        "reviewed_at": _iso(case.reviewed_at),
    }


def _iso(value):
    return value.isoformat() if value else None


def _export_data(user):
    """Everything LeafGuard stores about the user, without the password."""
    farms = []
    for farm in user.farms.prefetch_related("fields__crop").order_by("id"):
        farms.append({
            "id": farm.id,
            "name": farm.name,
            "area_or_village": farm.area_or_village,
            "created_at": _iso(farm.created_at),
            "fields": [
                {
                    "id": field.id,
                    "name": field.name,
                    "crop": field.crop.name_en,
                    "area": str(field.area_value),
                    "area_unit": field.area_unit,
                    "area_acres": str(field.area_acres),
                    "planting_date": _iso(field.planting_date),
                    "village": field.village,
                    "latitude": str(field.latitude) if field.latitude is not None else None,
                    "longitude": str(field.longitude) if field.longitude is not None else None,
                    "created_at": _iso(field.created_at),
                }
                for field in farm.fields.all().order_by("id")
            ],
        })
    scans = [
        {
            "id": scan.id,
            "image_file": f"images/scan-{scan.id}.jpg",
            "source": scan.source,
            "crop": scan.crop.name_en if scan.crop else None,
            "field_id": scan.field_id,
            "status": scan.status,
            "disease": scan.disease.name_en if scan.disease else ("Healthy" if scan.is_healthy else None),
            "confidence": float(scan.confidence) if scan.confidence is not None else None,
            "expert_review": _review(scan),
            "created_at": _iso(scan.created_at),
        }
        for scan in user.scans.select_related("crop", "disease", "review", "review__disease").order_by("id")
    ]
    return {
        "exported_at": _iso(timezone.now()),
        "account": {
            "email": user.email,
            "full_name": user.full_name,
            "phone": user.phone,
            "role": user.role,
            "preferred_language": user.preferred_language,
            "email_verified": user.is_email_verified,
            "date_joined": _iso(user.date_joined),
            "privacy_notice_accepted_at": _iso(user.privacy_accepted_at),
            "privacy_notice_version": user.privacy_notice_version,
            "training_consent": user.training_consent,
            "training_consent_updated_at": _iso(user.training_consent_updated_at),
        },
        "farms": farms,
        "scans": scans,
    }


class ExportDataView(APIView):
    """GET /api/auth/me/export/ - a ZIP file with data.json and the user's leaf photos."""

    permission_classes = [IsAuthenticated]
    throttle_classes = [DataExportThrottle]

    def get(self, request):
        user = request.user
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("data.json", json.dumps(_export_data(user), ensure_ascii=False, indent=2))
            for scan in user.scans.order_by("id"):
                try:
                    with scan.image.open("rb") as image:
                        archive.writestr(f"images/scan-{scan.id}.jpg", image.read())
                except (FileNotFoundError, ValueError, OSError):
                    pass  # a missing photo file should not stop the export
        buffer.seek(0)
        filename = f"leafguard-data-{timezone.localdate():%Y-%m-%d}.zip"
        return FileResponse(buffer, as_attachment=True, filename=filename, content_type="application/zip")


class DeleteAccountView(APIView):
    """POST /api/auth/me/delete/ - deletes the account after the password is confirmed.

    Farms, fields and scans are deleted with the account, and so are the photo files.
    Experts and admins cannot delete themselves here; the admin manages those accounts.
    """

    permission_classes = [IsAuthenticated, IsUserRole]
    throttle_classes = [AccountDeleteThrottle]

    def post(self, request):
        serializer = DeleteAccountSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        user = request.user

        photos = [scan.image.name for scan in user.scans.all() if scan.image]
        counts = {"farms": user.farms.count(), "scans": len(photos)}
        user_id = user.id

        with transaction.atomic():
            # The log keeps no personal details, only the account number and counts.
            AuditLog.objects.create(
                actor=None,
                actor_email="",
                action=AuditLog.Action.ACCOUNT_DELETED,
                details={"user_id": user_id, **counts},
            )
            user.delete()

        storage = Scan._meta.get_field("image").storage
        for name in photos:
            try:
                storage.delete(name)
            except OSError:
                pass
        return Response(status=status.HTTP_204_NO_CONTENT)
