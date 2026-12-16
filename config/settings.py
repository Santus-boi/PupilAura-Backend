
"""
Django settings for PupilAura.
"""

from pathlib import Path
import os

import dj_database_url
from dotenv import load_dotenv


# ============================================================
# BASE CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

SECRET_KEY = os.getenv("SECRET_KEY")

DEBUG = os.getenv("DEBUG", "False").lower() == "true"

ALLOWED_HOSTS = ["*"]

CSRF_TRUSTED_ORIGINS = [
    "http://localhost:8000",
    "https://*.onrender.com",
    "https://*.trycloudflare.com",
]

SECURE_PROXY_SSL_HEADER = (
    "HTTP_X_FORWARDED_PROTO",
    "https",
)


# ============================================================
# CLOUDINARY CONFIGURATION
# ============================================================

CLOUDINARY_STORAGE = {
    "CLOUD_NAME": os.getenv("CLOUDINARY_CLOUD_NAME"),
    "API_KEY": os.getenv("CLOUDINARY_API_KEY"),
    "API_SECRET": os.getenv("CLOUDINARY_API_SECRET"),
    "SECURE": True,
}


# ============================================================
# INSTALLED APPLICATIONS
# ============================================================

INSTALLED_APPS = [
    "daphne",
    "channels",

    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sites",

    "cloudinary_storage",
    "cloudinary",

    "accounts",
    "learning",
    "enrollments",
    "assessments",
    "student",
    "tech",
    "exam_prep",
    "admin_dashboard",
    "payments",
    "ai_services",
    "play_learn",
    "community",
    "nursery.apps.NurseryConfig",

    "allauth",
    "allauth.account",
    "allauth.socialaccount",

    "allauth.socialaccount.providers.google",
    "allauth.socialaccount.providers.facebook",
    "allauth.socialaccount.providers.apple",
]


# ============================================================
# MIDDLEWARE
# ============================================================

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",

    "allauth.account.middleware.AccountMiddleware",

"accounts.middleware.RequireEmailVerificationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]


# ============================================================
# URL CONFIGURATION
# ============================================================

ROOT_URLCONF = "config.urls"


# ============================================================
# TEMPLATES
# ============================================================

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [
            BASE_DIR / "templates",
        ],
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


# ============================================================
# WSGI AND ASGI
# ============================================================

WSGI_APPLICATION = "config.wsgi.application"

ASGI_APPLICATION = "config.asgi.application"


# ============================================================
# DATABASE
# ============================================================


DATABASES = {
    "default": dj_database_url.config(
        default=os.getenv(
            "DATABASE_URL",
            "postgres://user:pass@localhost:5432/dbname",
        ),
        conn_max_age=600,
        conn_health_checks=True,
    ),
}

# Secondary database for safe migration to Neon
if os.getenv("NEON_DATABASE_URL"):
    DATABASES["neon"] = dj_database_url.parse(
        os.getenv("NEON_DATABASE_URL"),
        conn_max_age=0,
        ssl_require=True,
    )

# ============================================================
# PASSWORD VALIDATION
# ============================================================

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "UserAttributeSimilarityValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "MinimumLengthValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "CommonPasswordValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "NumericPasswordValidator"
        ),
    },
]


# ============================================================
# INTERNATIONALIZATION
# ============================================================

LANGUAGE_CODE = "en-us"

TIME_ZONE = "UTC"

USE_I18N = True

USE_TZ = True


# ============================================================
# STATIC FILES
# ============================================================

STATIC_URL = "static/"

STATICFILES_DIRS = [
    BASE_DIR / "static",
]

STATIC_ROOT = BASE_DIR / "staticfiles"


# ============================================================
# MEDIA FILES
# ============================================================

MEDIA_URL = "/media/"

MEDIA_ROOT = BASE_DIR / "media"


# ============================================================
# STORAGE CONFIGURATION
# ============================================================

STORAGES = {
    "default": {
        "BACKEND": "config.storage.CloudinaryMediaRouter",
    },

    "staticfiles": {
        "BACKEND": (
            "whitenoise.storage."
            "CompressedManifestStaticFilesStorage"
        ),
    },
}


# ============================================================
# EMAIL CONFIGURATION — BREVO SMTP
# ============================================================

EMAIL_BACKEND = "accounts.email_backend.BrevoEmailBackend"

EMAIL_HOST = os.getenv(
    "EMAIL_HOST",
    "smtp-relay.brevo.com",
)

EMAIL_PORT = int(os.getenv("EMAIL_PORT", "587"))

EMAIL_USE_TLS = (
    os.getenv("EMAIL_USE_TLS", "True").lower() == "true"
)

EMAIL_HOST_USER = os.getenv("EMAIL_HOST_USER", "")

EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD", "")

DEFAULT_FROM_EMAIL = os.getenv(
    "DEFAULT_FROM_EMAIL",
    "PupilAura <no-reply@pupilaura.com>",
)


# ============================================================
# TERMII SMS CONFIGURATION
# ============================================================

TERMII_API_KEY = os.getenv("TERMII_API_KEY", "")

TERMII_SENDER_ID = os.getenv("TERMII_SENDER_ID", "")

TERMII_BASE_URL = os.getenv(
    "TERMII_BASE_URL",
    "https://api.ng.termii.com",
)


# ============================================================
# AUTHENTICATION BACKENDS
# ============================================================

AUTHENTICATION_BACKENDS = [
    "accounts.backends.EmailUsernamePhoneBackend",
    "django.contrib.auth.backends.ModelBackend",
]


# ============================================================
# CHANNELS
# ============================================================

CHANNEL_LAYERS = {
    "default": {
        "BACKEND": "channels.layers.InMemoryChannelLayer",
    },
}


# ============================================================
# CUSTOM USER MODEL
# ============================================================

AUTH_USER_MODEL = "accounts.User"


# ============================================================
# AI CONFIGURATION
# ============================================================

AI_PROVIDER = os.getenv("AI_PROVIDER", "openai")

AI_API_KEY = os.getenv("AI_API_KEY", "")

AI_MODEL = os.getenv("AI_MODEL", "gpt-4o-mini")

AI_TIMEOUT_SECONDS = int(
    os.getenv("AI_TIMEOUT_SECONDS", "45")
)

AI_MAX_RETRIES = int(
    os.getenv("AI_MAX_RETRIES", "2")
)

AI_COST_PER_1K_PROMPT_TOKENS = float(
    os.getenv("AI_COST_PROMPT", "0.00015")
)

AI_COST_PER_1K_COMPLETION_TOKENS = float(
    os.getenv("AI_COST_COMPLETION", "0.0006")
)

AI_MONTHLY_BUDGET_PER_ADMIN = float(
    os.getenv("AI_MONTHLY_BUDGET", "5.0")
)


# ============================================================
# PAYMENT CONFIGURATION
# ============================================================

PAYSTACK_PUBLIC_KEY = os.getenv(
    "PAYSTACK_PUBLIC_KEY",
    "",
)

PAYSTACK_SECRET_KEY = os.getenv(
    "PAYSTACK_SECRET_KEY",
    "",
)

STRIPE_PUBLIC_KEY = os.getenv(
    "STRIPE_PUBLIC_KEY",
    "",
)

STRIPE_SECRET_KEY = os.getenv(
    "STRIPE_SECRET_KEY",
    "",
)

STRIPE_WEBHOOK_SECRET = os.getenv(
    "STRIPE_WEBHOOK_SECRET",
    "",
)

PAYMENT_SUCCESS_URL = "payments:success"

PAYMENT_CANCEL_URL = "payments:cancel"

PAYMENT_DEFAULT_CURRENCY = "NGN"

PAYMENT_DEFAULT_DURATION_DAYS = 90


# ============================================================
# AUTHENTICATION REDIRECTS
# ============================================================

LOGIN_URL = "accounts:user_login"

LOGIN_REDIRECT_URL = "student_dashboard"


# ============================================================
# SITE CONFIGURATION
# ============================================================

SITE_URL = os.getenv(
    "SITE_URL",
    "http://localhost:8000",
)

SITE_ID = 1


# ============================================================
# DJANGO ALLAUTH CONFIGURATION
# ============================================================

ACCOUNT_ADAPTER = "allauth.account.adapter.DefaultAccountAdapter"

SOCIALACCOUNT_ADAPTER = (
    "accounts.adapters.PupilAuraSocialAccountAdapter"
)

# Email is the login method for Allauth.
ACCOUNT_LOGIN_METHODS = {"email"}

# Username is required by the custom User model.
ACCOUNT_SIGNUP_FIELDS = [
    "username*",
    "email*",
    "password1*",
    "password2*",
]

ACCOUNT_UNIQUE_EMAIL = True

ACCOUNT_EMAIL_VERIFICATION = "mandatory"

SOCIALACCOUNT_AUTO_SIGNUP = True

SOCIALACCOUNT_EMAIL_VERIFICATION = "mandatory"

SOCIALACCOUNT_LOGIN_ON_GET = False


# ============================================================
# GOOGLE, FACEBOOK AND APPLE CONFIGURATION
# ============================================================

SOCIALACCOUNT_PROVIDERS = {
    "google": {
        "APP": {
            "client_id": os.getenv("GOOGLE_CLIENT_ID", ""),
            "secret": os.getenv("GOOGLE_CLIENT_SECRET", ""),
            "key": "",
        },
        "SCOPE": [
            "profile",
            "email",
        ],
        "AUTH_PARAMS": {
            "prompt": "select_account",
        },
    },

    "facebook": {
        "APP": {
            "client_id": os.getenv("FACEBOOK_CLIENT_ID", ""),
            "secret": os.getenv("FACEBOOK_CLIENT_SECRET", ""),
            "key": "",
        },
        "METHOD": "oauth2",
        "SCOPE": [
            "email",
            "public_profile",
        ],
        "FIELDS": [
            "id",
            "email",
            "name",
        ],
    },

    "apple": {
        "APP": {
            "client_id": os.getenv("APPLE_CLIENT_ID", ""),
            "secret": os.getenv("APPLE_CLIENT_SECRET", ""),
            "key": "",
        },
    },
}


# ============================================================
# DEFAULT MODEL PRIMARY KEY
# ============================================================

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
