"""
Email verification links (AS-02).

The link contains a signed token holding the user's id and email. The
signature stops anyone from making their own token, and the time stamp
lets us reject links older than EMAIL_VERIFICATION_MAX_AGE (24 hours).
"""

from django.conf import settings
from django.core import signing

SALT = "leafguard.accounts.email-verification"


class TokenExpired(Exception):
    """The link is genuine but too old."""


class TokenInvalid(Exception):
    """The link was changed, copied wrongly or never came from us."""


def make_email_verification_token(user):
    return signing.dumps({"uid": user.pk, "email": user.email}, salt=SALT)


def read_email_verification_token(token):
    """Returns (user id, email) from a token, or raises TokenExpired / TokenInvalid."""
    try:
        data = signing.loads(token, salt=SALT, max_age=settings.EMAIL_VERIFICATION_MAX_AGE)
    except signing.SignatureExpired as exc:
        raise TokenExpired from exc
    except signing.BadSignature as exc:
        raise TokenInvalid from exc
    return data["uid"], data["email"]
