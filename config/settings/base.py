import os
from pathlib import Path

from config.environ import env

BASE_DIR = (
    Path(__file__).resolve().parent.parent.parent
)  # Build paths inside the project like this: BASE_DIR / 'subdir'.

DEBUG = env("DEBUG")  # SECURITY WARNING: don't run with debug turned on in production!


SECRET_KEY = env(
    "SECRET_KEY"
)  # SECURITY WARNING: keep the secret key used in production secret!

DEFAULT_DJANGO_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
]  # Default django apps

THIRD_PARTY_APPS = ["corsheaders", "django_vite", "jadaun"]  # PyPI installed packages

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]  # Default django middlewares

ROOT_URLCONF = "config.urls"  # represents project's url config

AUTH_USER_MODEL = "core.User"
LOGIN_URL = "/login/"
LOGIN_REDIRECT_URL = "/exams/"
LOGOUT_REDIRECT_URL = "/login/"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "modules.web.context.nav",
            ],
        },
    },
]  # Template configuration

WSGI_APPLICATION = "config.wsgi.application"

DATABASES = {"default": env.db()}  # Database configuration

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]  # Password validation

# Internationalization
LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Kolkata"
USE_I18N = True
USE_TZ = False

STATIC_URL = "static/"  # Static files (CSS, JavaScript, Images)
STATIC_ROOT = BASE_DIR / "staticfiles"

# Frontend (client/): `npm run build` writes client/dist, which Django then serves as static files.
VITE_DIST = BASE_DIR / "client" / "dist"
STATICFILES_DIRS = [VITE_DIST] if VITE_DIST.exists() else []
DJANGO_VITE = {
    "default": {
        # True: pages load assets from the live Vite server (`npm run dev`) with hot reload (set VITE_DEV=True).
        # False (default): pages load the files built by `npm run build` or `npm run watch`.
        "dev_mode": env.bool("VITE_DEV", default=False),
        "manifest_path": VITE_DIST / ".vite" / "manifest.json",
    }
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"  # Default primary key field type

# Configuring media settings
MEDIA_ROOT = os.path.join(BASE_DIR, "media")
MEDIA_URL = "/media/"

DEFAULT_APPS_DIR = "modules"
