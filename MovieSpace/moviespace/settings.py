import os
from pathlib import Path

import dj_database_url
from botocore.config import Config
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

# Reads MovieSpace/.env on your computer. On Railway, use the Variables tab.
load_dotenv(BASE_DIR / '.env')


SECRET_KEY = os.environ['SECRET_KEY']

DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'

ALLOWED_HOSTS = ['localhost', '127.0.0.1']
CSRF_TRUSTED_ORIGINS = []

# RAILWAY_PUBLIC_DOMAIN is set by Railway. SITE_DOMAIN is for your own domain.
for domain in (os.getenv('RAILWAY_PUBLIC_DOMAIN'), os.getenv('SITE_DOMAIN')):
    if domain:
        ALLOWED_HOSTS.append(domain)
        CSRF_TRUSTED_ORIGINS.append(f'https://{domain}')

if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True


INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    'main',
    'movies',
    'actors',
    'accounts',
]


MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]


ROOT_URLCONF = 'moviespace.urls'


TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',

        'DIRS': [
            BASE_DIR / 'templates',
        ],

        'APP_DIRS': True,

        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]


WSGI_APPLICATION = 'moviespace.wsgi.application'


# PostgreSQL when DATABASE_URL is set, otherwise the local SQLite file.
DATABASES = {
    'default': dj_database_url.config(
        default=f"sqlite:///{(BASE_DIR / 'db.sqlite3').as_posix()}",
        conn_max_age=600,
    )
}


AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


LANGUAGE_CODE = 'en-us'

TIME_ZONE = 'Asia/Riyadh'

USE_I18N = True

USE_TZ = True


STATIC_URL = '/static/'

STATICFILES_DIRS = [
    BASE_DIR / 'static',
]

STATIC_ROOT = BASE_DIR / 'staticfiles'


MEDIA_URL = '/media/'

MEDIA_ROOT = BASE_DIR / 'media'


STORAGES = {
    'default': {
        'BACKEND': 'django.core.files.storage.FileSystemStorage',
    },
    'staticfiles': {
        'BACKEND': (
            'django.contrib.staticfiles.storage.StaticFilesStorage'
            if DEBUG else
            'whitenoise.storage.CompressedManifestStaticFilesStorage'
        ),
    },
}

# Uploaded images go to Cloudflare R2 when R2_BUCKET_NAME is set.
if os.getenv('R2_BUCKET_NAME'):
    STORAGES['default'] = {
        'BACKEND': 'storages.backends.s3.S3Storage',
        'OPTIONS': {
            'bucket_name': os.environ['R2_BUCKET_NAME'],
            'access_key': os.environ['R2_ACCESS_KEY_ID'],
            'secret_key': os.environ['R2_SECRET_ACCESS_KEY'],
            'endpoint_url': os.getenv('R2_ENDPOINT_URL') or (
                f"https://{os.environ['R2_ACCOUNT_ID']}.r2.cloudflarestorage.com"
            ),
            'region_name': 'auto',
            # Domain only, without https://
            'custom_domain': os.environ['R2_PUBLIC_DOMAIN'],
            # Every avatar is named avatar.png, so never overwrite a file.
            'file_overwrite': False,
            'client_config': Config(
                signature_version='s3v4',
                request_checksum_calculation='when_required',
                response_checksum_validation='when_required',
            ),
        },
    }


DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


LOGIN_URL = 'accounts:login'

LOGIN_REDIRECT_URL = 'main:home'

LOGOUT_REDIRECT_URL = 'main:home'


MESSAGE_STORAGE = 'django.contrib.messages.storage.cookie.CookieStorage'