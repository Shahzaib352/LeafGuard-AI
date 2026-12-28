"""
User model for LeafGuard AI.

Users log in with their email address. The fields here are the ones the
Sprint 1 stories need:
- AS-01: full name, email, password, privacy notice acceptance date and
  the version of the notice that was accepted
- AS-02: email verified or not
- AS-05: phone number and preferred language (English or Urdu)
- AP-02: role and suspend/reactivate (is_active)

Roles:
- user:   anyone who registers (farmer, student, ...). Organisation features
          come from the subscription package, not from the role.
- expert: plant experts who review cases. Only an admin can create them.
- admin:  created only with "python manage.py createsuperuser".
"""

from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone


class UserManager(BaseUserManager):
    """Creates normal users and superusers using email as the login."""

    use_in_migrations = True

    def _create_user(self, email, password, **extra_fields):
        if not email:
            raise ValueError("An email address is required.")
        email = self.normalize_email(email).lower()
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("role", User.Role.ADMIN)
        extra_fields.setdefault("is_email_verified", True)
        if extra_fields.get("is_staff") is not True:
            raise ValueError("A superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("A superuser must have is_superuser=True.")
        return self._create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    class Role(models.TextChoices):
        USER = "user", "User"
        EXPERT = "expert", "Expert"
        ADMIN = "admin", "Administrator"

    class Language(models.TextChoices):
        ENGLISH = "en", "English"
        URDU = "ur", "Urdu"

    email = models.EmailField("email address", unique=True)
    full_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=20, blank=True)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.USER)
    preferred_language = models.CharField(
        max_length=2, choices=Language.choices, default=Language.ENGLISH
    )
    is_email_verified = models.BooleanField(default=False)
    # When the latest verification link was sent. Only that newest link works.
    verification_sent_at = models.DateTimeField(null=True, blank=True)
    privacy_accepted_at = models.DateTimeField(null=True, blank=True)
    privacy_notice_version = models.CharField(max_length=20, blank=True)
    # True for an expert account created by an admin with a temporary password.
    # The expert must choose their own password before using the app.
    must_change_password = models.BooleanField(default=False)

    # is_active = False means the account is suspended and cannot log in.
    is_active = models.BooleanField(default=True)
    # is_staff = True allows access to the Django admin site.
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(default=timezone.now)

    # ET-10: may this user's leaf photos be used to train the model?
    # Separate from the privacy notice, optional, and off unless the user turns it on.
    training_consent = models.BooleanField(default=False)
    notification_sound = models.BooleanField(default=True)  # chime for new notifications (ER-05)
    training_consent_updated_at = models.DateTimeField(null=True, blank=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    EMAIL_FIELD = "email"
    REQUIRED_FIELDS = ["full_name"]

    class Meta:
        ordering = ["-date_joined"]

    def __str__(self):
        return self.email
