from pathlib import Path

import dj_database_url
from decouple import config
from django.core.exceptions import ImproperlyConfigured


# --------------------------------------------------
# Environment and basic settings
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

ENVIRONMENT = config("ENVIRONMENT", default="development").strip().lower()
IS_PRODUCTION = ENVIRONMENT == "production"

SECRET_KEY = config("SECRET_KEY")
DEBUG = config("DEBUG", default=False, cast=bool)

if IS_PRODUCTION and DEBUG:
    raise ImproperlyConfigured("DEBUG must be False in production.")


def csv_setting(name, default=""):
    """Read a comma-separated environment variable as a clean list."""
    return [item.strip() for item in config(name, default=default).split(",") if item.strip()]


# Vercel provides VERCEL_URL for the current deployment (without https://).
ALLOWED_HOSTS = csv_setting(
    "ALLOWED_HOSTS",
    default="127.0.0.1,localhost",
)

vercel_url = config("VERCEL_URL", default="").strip()
if vercel_url:
    ALLOWED_HOSTS.append(vercel_url)

# Vercel's documented Django setup uses this suffix for Vercel deployments.
if IS_PRODUCTION and ".vercel.app" not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append(".vercel.app")

# Remove duplicates while preserving order.
ALLOWED_HOSTS = list(dict.fromkeys(ALLOWED_HOSTS))


# --------------------------------------------------
# Applications
# --------------------------------------------------

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "inventory",
    "drf_spectacular",
    "corsheaders",
]


# --------------------------------------------------
# Middleware
# --------------------------------------------------

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    # CORS middleware must run before middleware that can return a response.
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]


# --------------------------------------------------
# URLs and templates
# --------------------------------------------------

ROOT_URLCONF = "booknest.urls"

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

WSGI_APPLICATION = "booknest.wsgi.application"


# --------------------------------------------------
# PostgreSQL database
# --------------------------------------------------

DATABASE_URL = config("DATABASE_URL", default="").strip()

if DATABASE_URL:
    # Vercel/Neon commonly provide one PostgreSQL connection URL.
    database_config = dj_database_url.parse(
        DATABASE_URL,
        conn_max_age=0,
        conn_health_checks=True,
    )

    database_config.setdefault("OPTIONS", {})
    if IS_PRODUCTION:
        database_config["OPTIONS"]["sslmode"] = "require"
    else:
        database_config["OPTIONS"].setdefault("sslmode", "prefer")

    # Safe for transaction-pooler URLs such as Neon pooled connections.
    database_config["DISABLE_SERVER_SIDE_CURSORS"] = True
    DATABASES = {"default": database_config}
else:
    # Backward-compatible local setup using the existing DB_* variables.
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": config("DB_NAME"),
            "USER": config("DB_USER"),
            "PASSWORD": config("DB_PASSWORD"),
            "HOST": config("DB_HOST"),
            "PORT": config("DB_PORT", default=5432, cast=int),
            "OPTIONS": {
                "sslmode": config(
                    "DB_SSLMODE",
                    default="require" if IS_PRODUCTION else "prefer",
                ),
            },
            "CONN_MAX_AGE": 0,
            "CONN_HEALTH_CHECKS": True,
            "DISABLE_SERVER_SIDE_CURSORS": True,
        }
    }


# --------------------------------------------------
# Password validation
# --------------------------------------------------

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


# --------------------------------------------------
# Internationalization
# --------------------------------------------------

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True


# --------------------------------------------------
# Static files
# --------------------------------------------------

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

# Vercel collects static files during the build and serves them through its CDN.
# Use plain storage locally; use a hashed manifest in production after collectstatic.
STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": (
            "django.contrib.staticfiles.storage.ManifestStaticFilesStorage"
            if IS_PRODUCTION
            else "django.contrib.staticfiles.storage.StaticFilesStorage"
        ),
    },
}


# --------------------------------------------------
# Django REST Framework
# --------------------------------------------------

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ],
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    # Activates the named throttle rates on views that define throttle_scope.
    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.ScopedRateThrottle",
    ],
    "DEFAULT_THROTTLE_RATES": {
        "auth": "20/hour",
        "password_reset": "5/hour",
        "password_reset_verify": "20/hour",
        "password_reset_confirm": "10/hour",
    },
}


# --------------------------------------------------
# Swagger / OpenAPI documentation
# --------------------------------------------------

SPECTACULAR_SETTINGS = {
    "TITLE": "BookNest API",
    "DESCRIPTION": (
        "Bookstore API for books, categories, users, "
        "orders, and inventory management."
    ),
    "VERSION": "1.0.0",
}


# --------------------------------------------------
# Frontend, CORS, and CSRF
# --------------------------------------------------

FRONTEND_URL = config(
    "FRONTEND_URL",
    default="http://localhost:3000",
).strip().rstrip("/")

CORS_ALLOWED_ORIGINS = [
    origin.rstrip("/")
    for origin in csv_setting(
        "CORS_ALLOWED_ORIGINS",
        default=(
            "http://localhost:3000,"
            "http://127.0.0.1:3000,"
            "http://localhost:5173,"
            "http://127.0.0.1:5173"
        ),
    )
]

CORS_ALLOW_ALL_ORIGINS = False
# BookNest uses JWT Authorization headers; cross-site cookies are not enabled.
CORS_ALLOW_CREDENTIALS = False

CSRF_TRUSTED_ORIGINS = csv_setting("CSRF_TRUSTED_ORIGINS", default="")


# --------------------------------------------------
# Email
# --------------------------------------------------

# Use Django's built-in SMTP backend for both local testing and Vercel.
# For Gmail, EMAIL_HOST_PASSWORD must be a Google App Password, not the
# account's normal password.
EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = config("EMAIL_HOST", default="smtp.gmail.com")
EMAIL_PORT = config("EMAIL_PORT", cast=int, default=587)
EMAIL_USE_TLS = config("EMAIL_USE_TLS", cast=bool, default=True)
EMAIL_USE_SSL = config("EMAIL_USE_SSL", cast=bool, default=False)
EMAIL_HOST_USER = config("EMAIL_HOST_USER", default="").strip()
EMAIL_HOST_PASSWORD = config("EMAIL_HOST_PASSWORD", default="")
DEFAULT_FROM_EMAIL = config(
    "DEFAULT_FROM_EMAIL",
    default=EMAIL_HOST_USER or "webmaster@localhost",
)
EMAIL_TIMEOUT = config("EMAIL_TIMEOUT", cast=int, default=20)

if EMAIL_USE_TLS and EMAIL_USE_SSL:
    raise ImproperlyConfigured(
        "Set only one of EMAIL_USE_TLS or EMAIL_USE_SSL to True."
    )


# Used by the password-reset flow.
PASSWORD_RESET_TIMEOUT = 15 * 60


# --------------------------------------------------
# Production security
# --------------------------------------------------

if IS_PRODUCTION:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_SSL_REDIRECT = True

    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True

    SECURE_HSTS_SECONDS = 3600
    SECURE_HSTS_INCLUDE_SUBDOMAINS = False
    SECURE_CONTENT_TYPE_NOSNIFF = True
    SECURE_REFERRER_POLICY = "same-origin"
    X_FRAME_OPTIONS = "DENY"


DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
