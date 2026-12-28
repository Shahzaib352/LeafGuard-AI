"""
Django settings for the LeafGuard AI backend.

Values that change between laptops and the server (secret key, debug mode,
allowed hosts) are read from the .env file in the backend folder.
See .env.example for the list of settings.
"""

import os
from datetime import timedelta
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

# Read settings from backend/.env if the file exists.
load_dotenv(BASE_DIR / ".env")


def env_list(name, default=""):
    """Read a comma-separated setting from .env and return it as a list."""
    value = os.getenv(name, default)
    return [item.strip() for item in value.split(",") if item.strip()]


# --- Core settings ---------------------------------------------------------

DEBUG = os.getenv("DJANGO_DEBUG", "True") == "True"

DEV_SECRET_KEY = "dev-only-insecure-key-do-not-use-on-the-server"
SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", DEV_SECRET_KEY)
if not DEBUG and SECRET_KEY == DEV_SECRET_KEY:
    raise ImproperlyConfigured("Set DJANGO_SECRET_KEY in .env before turning DEBUG off.")

ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1")


# --- Applications ----------------------------------------------------------

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Third-party
    "rest_framework",
    "rest_framework_simplejwt.token_blacklist",
    "corsheaders",
    # LeafGuard AI apps
    "core",
    "accounts",
    "audit",
    "reviews",
    "farms",
    "scans",
    "aimodel",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"


# --- Database --------------------------------------------------------------
# SQLite on laptops during development. PostgreSQL on AWS will be added at
# deployment time.

# SQLite on the laptop; PostgreSQL on the server when DB_NAME is set in .env.
if os.getenv("DB_NAME"):
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": os.getenv("DB_NAME"),
            "USER": os.getenv("DB_USER", ""),
            "PASSWORD": os.getenv("DB_PASSWORD", ""),
            "HOST": os.getenv("DB_HOST", "localhost"),
            "PORT": os.getenv("DB_PORT", "5432"),
            "CONN_MAX_AGE": 60,
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }


# --- Users and passwords ---------------------------------------------------

# Our own user model (accounts.User) that logs in with email instead of a
# username. It must be set before the first migration.
AUTH_USER_MODEL = "accounts.User"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
     "OPTIONS": {"min_length": 8}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
    # LeafGuard AI rule: capital letter, small letter, number and special character.
    {"NAME": "accounts.validators.PasswordComplexityValidator"},
]

# Email verification links stop working after 24 hours (AS-02).
EMAIL_VERIFICATION_MAX_AGE = 30 * 60  # verification links work for 30 minutes
UNVERIFIED_ACCOUNT_MAX_AGE = 24 * 60 * 60  # never-verified accounts are deleted after 24 hours

# Password reset links stop working after 1 hour (AS-04). Each link also
# stops working once it has been used, because the password has changed.
PASSWORD_RESET_TIMEOUT = 60 * 60

# Version of the privacy notice shown on the registration page. Change it
# when the notice text changes, so we know which version each user accepted.
PRIVACY_NOTICE_VERSION = "1.0"


# --- Language and time -----------------------------------------------------

LANGUAGE_CODE = "en"
LANGUAGES = [
    ("en", "English"),
    ("ur", "Urdu"),
]
TIME_ZONE = "Asia/Karachi"
USE_I18N = True
USE_TZ = True


# --- Static files and uploaded images --------------------------------------

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


# --- Email -----------------------------------------------------------------
# During development, emails (verification, password reset) are printed in the
# terminal instead of being sent. Gmail SMTP will be added for the demo.

EMAIL_BACKEND = os.getenv(
    "DJANGO_EMAIL_BACKEND", "django.core.mail.backends.console.EmailBackend"
)
DEFAULT_FROM_EMAIL = os.getenv("DJANGO_DEFAULT_FROM_EMAIL", "LeafGuard AI <no-reply@leafguard.local>")
# On the server: Gmail SMTP with an app password (set in .env).
EMAIL_HOST = os.getenv("EMAIL_HOST", "smtp.gmail.com")
EMAIL_PORT = int(os.getenv("EMAIL_PORT", "587"))
EMAIL_HOST_USER = os.getenv("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_TLS = os.getenv("EMAIL_USE_TLS", "True") == "True"
EMAIL_TIMEOUT = 20


# --- REST API --------------------------------------------------------------

REST_FRAMEWORK = {
    # Adds error codes to error replies so the app can translate them (AS-05).
    "EXCEPTION_HANDLER": "core.exceptions.exception_handler",
    # Users prove who they are with a JWT access token (AS-03).
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ],
    # Every endpoint needs a logged-in user unless it says otherwise, and
    # experts must change their temporary password before using the app.
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
        "accounts.permissions.PasswordChangeNotRequired",
    ],
    # Long lists (for example the admin's user list) come in pages of 20.
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 20,
    # Limits on how often the public forms can be sent from one address,
    # to slow down spam and guessing.
    "DEFAULT_THROTTLE_RATES": {
        "register": "10/hour",
        "verify_email": "30/hour",
        "resend_verification": "5/hour",
        "login": "30/minute",
        "password_reset": "5/hour",
        "password_reset_confirm": "20/hour",
        "change_password": "10/hour",
        "scan_upload": "60/hour",
        "data_export": "10/hour",
        "verification_status": "300/hour",
        "account_delete": "10/hour",
    },
}

# --- Login sessions (AS-03) ------------------------------------------------
# After signing in, the app gets two tokens:
# - an access token, sent with every request, valid for 15 minutes
# - a refresh token, used to get a new access token, valid for 7 days
# Signing out cancels the refresh token.

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=15),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": True,
    "UPDATE_LAST_LOGIN": True,
    "AUTH_HEADER_TYPES": ("Bearer",),
    # Tokens carry a fingerprint of the password. When the password changes
    # (AS-04), every older token stops working, on every device.
    "CHECK_REVOKE_TOKEN": True,
}


# --- Frontend access (CORS) ------------------------------------------------
# Lets the React app call this API when they run on different addresses.

CORS_ALLOWED_ORIGINS = env_list(
    "DJANGO_CORS_ALLOWED_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
)

# Address of the React app, used later in email links (verify, reset).
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")


# --- Production (server) security ---------------------------------------------
# Only applied when DEBUG is off. Nginx handles HTTPS and tells Django about it.

CSRF_TRUSTED_ORIGINS = env_list("DJANGO_CSRF_TRUSTED_ORIGINS", "")
# Behind Nginx, the visitor's address comes from X-Forwarded-For (used by the rate limits).
REST_FRAMEWORK["NUM_PROXIES"] = int(os.getenv("DJANGO_NUM_PROXIES", "0"))
if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    X_FRAME_OPTIONS = "DENY"
    LOGGING = {
        "version": 1,
        "disable_existing_loggers": False,
        "handlers": {"console": {"class": "logging.StreamHandler"}},
        "root": {"handlers": ["console"], "level": "WARNING"},
    }


# Sprint 3: the released AI model (vision.onnx + labels.json).
# Each model version has its own folder: ml/models/<name>-<version>/ (for example pulse-1.0)
# with one .onnx file, labels.json and metrics.json. The admin chooses which one is used.
AI_MODELS_ROOT = os.getenv("AI_MODELS_ROOT", str(BASE_DIR.parent / "ml" / "models"))
