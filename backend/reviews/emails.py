from django.conf import settings
from django.core.mail import send_mail


def send_review_done_email(case):
    """ER-05: tells the user that an expert has reviewed their scan."""
    user = case.scan.owner
    link = f"{settings.FRONTEND_URL}/scans/{case.scan_id}"
    subject = "An expert has reviewed your leaf scan"
    message = (
        f"Hello {user.full_name},\n\n"
        "An agriculture expert has reviewed the leaf scan you asked about.\n"
        "You can see the expert's result next to the AI result here:\n\n"
        f"{link}\n\n"
        "LeafGuard AI\n"
        "Healthy Crops. Prosperous Farmers."
    )
    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [user.email])
