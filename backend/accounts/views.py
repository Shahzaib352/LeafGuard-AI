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
"""

from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password
from django.contrib.auth.models import update_last_login
from django.core.cache import cache
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from .emails import send_verification_email
from .serializers import (
    LoginSerializer,
    LogoutSerializer,
    RegisterSerializer,
    ResendVerificationSerializer,
    UserSerializer,
    VerifyEmailSerializer,
)
from .tokens import TokenExpired, TokenInvalid, read_email_verification_token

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
        send_verification_email(user)
        return Response(
            {
                "detail": "Account created. Please check your email to verify your address.",
                "email": user.email,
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
            user_id, email = read_email_verification_token(serializer.validated_data["token"])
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
            send_verification_email(user)

        # Same reply in every case, so the form cannot be used to find out
        # which emails have accounts.
        return Response({
            "detail": "If this email belongs to an account that is not verified yet, "
                      "a new verification link has been sent."
        })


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
    """AS-03: details of the signed-in user."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)
