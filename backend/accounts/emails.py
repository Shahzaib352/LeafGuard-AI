"""Emails sent by the accounts app."""

from django.conf import settings
from django.core.mail import send_mail

from .tokens import make_email_verification_token


def send_verification_email(user):
    """Sends the 'verify your email' message with a link to the React app (AS-02)."""
    token = make_email_verification_token(user)
    link = f"{settings.FRONTEND_URL}/verify-email?token={token}"
    hours = settings.EMAIL_VERIFICATION_MAX_AGE // 3600

    subject = "Verify your email for LeafGuard AI"
    message = (
        f"Hello {user.full_name},\n\n"
        "Thank you for creating a LeafGuard AI account.\n"
        "Please confirm your email address by opening this link:\n\n"
        f"{link}\n\n"
        f"The link works for {hours} hours. If it has expired, you can ask for a new one "
        "on the LeafGuard AI website.\n\n"
        "If you did not create this account, you can ignore this email.\n\n"
        "LeafGuard AI\n"
        "Healthy Crops. Prosperous Farmers."
    )
    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [user.email])

    # While developing, emails are printed in the terminal in an encoded form
    # that breaks long links. Print the link again on one clean line.
    if settings.DEBUG:
        print(f"\n[LeafGuard AI] Verification link for {user.email}:\n{link}\n", flush=True)
