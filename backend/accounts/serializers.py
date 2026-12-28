"""
Checks and saves the data sent by the account forms.

Every error has a short code (for example "email_taken") next to its English
message. The app uses the code to show the message in the user's language.
"""

import re

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.utils import timezone
from rest_framework import serializers
from rest_framework.fields import get_error_detail

User = get_user_model()


def check_full_name(value):
    if len(value.strip()) < 2:
        raise serializers.ValidationError("Please enter your full name.", code="name_too_short")
    return value.strip()


# Pakistani mobile numbers: 03XXXXXXXXX, +923XXXXXXXXX or 00923XXXXXXXXX.
# Spaces and dashes are allowed. Saved as +923XXXXXXXXX.
PHONE_PATTERN = re.compile(r"^(?:\+92|0092|0)(3\d{9})$")


def normalise_phone(value):
    value = (value or "").strip()
    if not value:
        return ""
    digits = re.sub(r"[\s\-()]", "", value)
    match = PHONE_PATTERN.match(digits)
    if not match:
        raise serializers.ValidationError(
            "Enter a Pakistani mobile number, for example 0300 1234567.", code="invalid_phone"
        )
    return "+92" + match.group(1)


class RegisterSerializer(serializers.Serializer):
    """AS-01: name, email, password and acceptance of the privacy notice."""

    full_name = serializers.CharField(max_length=150, trim_whitespace=True)
    email = serializers.EmailField(max_length=254)
    password = serializers.CharField(write_only=True, trim_whitespace=False)
    accept_privacy = serializers.BooleanField()
    # The language the user was using on the registration page (AS-05).
    preferred_language = serializers.ChoiceField(choices=User.Language.choices, required=False)

    def validate_full_name(self, value):
        return check_full_name(value)

    def validate_email(self, value):
        email = value.strip().lower()
        # An account that was never verified does not block the address: registering
        # again replaces it (for example after a typo or a lost email).
        if User.objects.filter(email__iexact=email).exclude(is_email_verified=False, role="user").exists():
            raise serializers.ValidationError(
                "An account with this email already exists. Please sign in instead.", code="email_taken"
            )
        return email

    def validate_accept_privacy(self, value):
        if value is not True:
            raise serializers.ValidationError(
                "You must accept the privacy notice to register.", code="privacy_required"
            )
        return value

    def validate(self, attrs):
        # Check the password rules, including "not too similar to your name or email".
        candidate = User(email=attrs.get("email", ""), full_name=attrs.get("full_name", ""))
        try:
            validate_password(attrs["password"], user=candidate)
        except DjangoValidationError as exc:
            raise serializers.ValidationError({"password": get_error_detail(exc)})
        return attrs

    def create(self, validated_data):
        User.objects.filter(
            email__iexact=validated_data["email"], is_email_verified=False, role="user"
        ).delete()
        return User.objects.create_user(
            email=validated_data["email"],
            password=validated_data["password"],
            full_name=validated_data["full_name"],
            privacy_accepted_at=timezone.now(),
            privacy_notice_version=settings.PRIVACY_NOTICE_VERSION,
            preferred_language=validated_data.get("preferred_language", User.Language.ENGLISH),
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
            "preferred_language", "is_email_verified", "date_joined", "must_change_password",
            "training_consent", "training_consent_updated_at", "notification_sound",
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


class ProfileSerializer(serializers.ModelSerializer):
    """AS-05: the details a user can change on the Profile page."""

    class Meta:
        model = User
        fields = [
            "id", "email", "full_name", "phone", "role",
            "preferred_language", "is_email_verified", "date_joined",
            "training_consent", "training_consent_updated_at", "notification_sound",
        ]
        read_only_fields = [
            "id", "email", "role", "is_email_verified", "date_joined", "training_consent_updated_at",
        ]

    def update(self, instance, validated_data):
        # ET-10: remember when the consent choice last changed.
        consent = validated_data.get("training_consent")
        if consent is not None and consent != instance.training_consent:
            instance.training_consent_updated_at = timezone.now()
        return super().update(instance, validated_data)

    def validate_full_name(self, value):
        return check_full_name(value)

    def validate_phone(self, value):
        return normalise_phone(value)


class ChangePasswordSerializer(serializers.Serializer):
    """AS-05: change the password while signed in."""

    current_password = serializers.CharField(trim_whitespace=False, max_length=128)
    new_password = serializers.CharField(trim_whitespace=False, max_length=128)

    def validate_current_password(self, value):
        if not self.context["user"].check_password(value):
            raise serializers.ValidationError(
                "Your current password is not correct.", code="wrong_current_password"
            )
        return value

    def validate(self, attrs):
        user = self.context["user"]
        if attrs["current_password"] == attrs["new_password"]:
            raise serializers.ValidationError({"new_password": [serializers.ErrorDetail(
                "The new password must be different from your current password.", code="same_password"
            )]})
        try:
            validate_password(attrs["new_password"], user=user)
        except DjangoValidationError as exc:
            raise serializers.ValidationError({"new_password": get_error_detail(exc)})
        return attrs


class DeleteAccountSerializer(serializers.Serializer):
    """AS-10: the user's password, to confirm that they really want to delete the account."""

    password = serializers.CharField(trim_whitespace=False, max_length=128)

    def validate_password(self, value):
        if not self.context["request"].user.check_password(value):
            raise serializers.ValidationError("Your password is not correct.", code="wrong_password")
        return value
