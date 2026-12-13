"""Checks and saves the data sent by the registration and verification forms."""

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.utils import timezone
from rest_framework import serializers

User = get_user_model()


class RegisterSerializer(serializers.Serializer):
    """AS-01: name, email, password and acceptance of the privacy notice."""

    full_name = serializers.CharField(max_length=150, trim_whitespace=True)
    email = serializers.EmailField(max_length=254)
    password = serializers.CharField(write_only=True, trim_whitespace=False)
    accept_privacy = serializers.BooleanField()

    def validate_full_name(self, value):
        if len(value) < 2:
            raise serializers.ValidationError("Please enter your full name.")
        return value

    def validate_email(self, value):
        email = value.strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise serializers.ValidationError(
                "An account with this email already exists. Please sign in instead."
            )
        return email

    def validate_accept_privacy(self, value):
        if value is not True:
            raise serializers.ValidationError("You must accept the privacy notice to register.")
        return value

    def validate(self, attrs):
        # Check the password rules, including "not too similar to your name or email".
        candidate = User(email=attrs.get("email", ""), full_name=attrs.get("full_name", ""))
        try:
            validate_password(attrs["password"], user=candidate)
        except DjangoValidationError as exc:
            raise serializers.ValidationError({"password": list(exc.messages)})
        return attrs

    def create(self, validated_data):
        return User.objects.create_user(
            email=validated_data["email"],
            password=validated_data["password"],
            full_name=validated_data["full_name"],
            privacy_accepted_at=timezone.now(),
            privacy_notice_version=settings.PRIVACY_NOTICE_VERSION,
        )


class VerifyEmailSerializer(serializers.Serializer):
    token = serializers.CharField(max_length=500)


class ResendVerificationSerializer(serializers.Serializer):
    email = serializers.EmailField(max_length=254)


class LoginSerializer(serializers.Serializer):
    """AS-03: email and password."""

    email = serializers.EmailField(max_length=254)
    password = serializers.CharField(trim_whitespace=False, max_length=128)


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()


class UserSerializer(serializers.ModelSerializer):
    """The signed-in user's details, as the app needs them."""

    class Meta:
        model = User
        fields = [
            "id", "email", "full_name", "phone", "role",
            "preferred_language", "is_email_verified", "date_joined",
        ]
        read_only_fields = fields


class PasswordResetRequestSerializer(serializers.Serializer):
    """AS-04: the email to send the reset link to."""

    email = serializers.EmailField(max_length=254)


class PasswordResetLinkSerializer(serializers.Serializer):
    """AS-04: the two parts of the reset link."""

    uid = serializers.CharField(max_length=64)
    token = serializers.CharField(max_length=128)


class PasswordResetConfirmSerializer(PasswordResetLinkSerializer):
    """AS-04: the reset link plus the new password."""

    new_password = serializers.CharField(trim_whitespace=False, max_length=128)
