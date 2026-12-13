"""
Registration (AS-01) and email verification (AS-02) endpoints.

POST /api/auth/register/             create an account and send the verification email
POST /api/auth/verify-email/         confirm the email using the token from the link
POST /api/auth/resend-verification/  send a new verification link
"""

from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from .emails import send_verification_email
from .serializers import RegisterSerializer, ResendVerificationSerializer, VerifyEmailSerializer
from .tokens import TokenExpired, TokenInvalid, read_email_verification_token

User = get_user_model()


class RegisterView(APIView):
    permission_classes = [AllowAny]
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
