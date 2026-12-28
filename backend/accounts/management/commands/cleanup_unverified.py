"""Deletes user accounts that were never verified within 24 hours.

Runs every hour on the server (see deploy/setup.sh). Experts and admins are never deleted.
"""

from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone


class Command(BaseCommand):
    help = "Delete user accounts that were never verified within 24 hours."

    def handle(self, *args, **options):
        cutoff = timezone.now() - timedelta(seconds=settings.UNVERIFIED_ACCOUNT_MAX_AGE)
        old = get_user_model().objects.filter(
            role="user", is_email_verified=False, is_staff=False, is_superuser=False, date_joined__lt=cutoff
        )
        count = old.count()
        old.delete()
        self.stdout.write(f"Deleted {count} unverified account(s).")
