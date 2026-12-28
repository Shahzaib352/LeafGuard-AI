"""Emails sent by the accounts app."""

from django.conf import settings
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode

from .tokens import make_email_verification_token


def send_verification_email(user):
    """Sends the 'verify your email' message with a link to the React app (AS-02)."""
    token = make_email_verification_token(user)
    link = f"{settings.FRONTEND_URL}/verify-email?token={token}"
    minutes = settings.EMAIL_VERIFICATION_MAX_AGE // 60

    subject = "Verify your email for LeafGuard AI"
    message = (
        f"Hello {user.full_name},\n\n"
        "Thank you for creating a LeafGuard AI account.\n"
        "Please confirm your email address by opening this link:\n\n"
        f"{link}\n\n"
        f"The link works for {minutes} minutes, and only the newest link you received works. "
        "If it has expired, you can ask for a new one on the LeafGuard AI website.\n\n"
        "If you did not create this account, you can ignore this email.\n\n"
        "LeafGuard AI\n"
        "Healthy Crops. Prosperous Farmers."
    )
    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [user.email])

    # While developing, emails are printed in the terminal in an encoded form
    # that breaks long links. Print the link again on one clean line.
    if settings.DEBUG:
        print(f"\n[LeafGuard AI] Verification link for {user.email}:\n{link}\n", flush=True)


def send_password_reset_email(user):
    """Sends the 'reset your password' message with a one-time link (AS-04)."""
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)
    link = f"{settings.FRONTEND_URL}/reset-password?uid={uid}&token={token}"
    minutes = settings.PASSWORD_RESET_TIMEOUT // 60

    subject = "Reset your LeafGuard AI password"
    message = (
        f"Hello {user.full_name},\n\n"
        "We received a request to reset the password for your LeafGuard AI account.\n"
        "To choose a new password, open this link:\n\n"
        f"{link}\n\n"
        f"The link works for {minutes} minutes and can be used only once.\n\n"
        "If you did not ask to reset your password, you can ignore this email. "
        "Your password will not change.\n\n"
        "LeafGuard AI\n"
        "Healthy Crops. Prosperous Farmers."
    )
    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [user.email])

    if settings.DEBUG:
        print(f"\n[LeafGuard AI] Password reset link for {user.email}:\n{link}\n", flush=True)
