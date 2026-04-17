from __future__ import annotations

import os
import importlib.util
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

# Let `backend/.env` override any host-provided environment vars.
# This avoids surprises where platforms export a generic `DEBUG` variable (e.g. "release").
load_dotenv(BASE_DIR / '.env', override=True)


def env_bool(name: str, default: bool) -> bool:
  raw = os.getenv(name)
  if raw is None:
    return default
  raw = raw.strip().lower()
  if raw in ('1', 'true', 'yes', 'on'):
    return True
  if raw in ('0', 'false', 'no', 'off'):
    return False
  return default


SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-change-me')
ON_RENDER = bool(os.getenv('RENDER_EXTERNAL_URL', '').strip()) or env_bool('RENDER', False)


def _csv_list(value: str) -> list[str]:
  return [v.strip() for v in value.split(',') if v.strip()]


def _add_unique(items: list[str], value: str | None) -> None:
  if not value:
    return
  if value in items:
    return
  items.append(value)


DEBUG = env_bool('DEBUG', False if ON_RENDER else True)

raw_hosts = os.getenv('ALLOWED_HOSTS', '').strip()
if raw_hosts:
  ALLOWED_HOSTS = _csv_list(raw_hosts)
elif DEBUG:
  ALLOWED_HOSTS = ['*']
else:
  # Production-safe defaults for Render.
  ALLOWED_HOSTS = [
    'xedom-todo.onrender.com',
    '.onrender.com',
    'localhost',
    '127.0.0.1',
  ]

  # If Render provides the external URL, allow that host too (covers renamed services / custom domains).
  render_external_url = os.getenv('RENDER_EXTERNAL_URL', '').strip()
  if render_external_url:
    parsed = urlparse(render_external_url)
    _add_unique(ALLOWED_HOSTS, parsed.hostname)

# CSRF: required for Django admin POSTs (login, forms) when DEBUG=0 over HTTPS.
raw_csrf_trusted = os.getenv('CSRF_TRUSTED_ORIGINS', '').strip()
if raw_csrf_trusted:
  CSRF_TRUSTED_ORIGINS = _csv_list(raw_csrf_trusted)
elif ON_RENDER:
  CSRF_TRUSTED_ORIGINS = [
    'https://xedom-todo.onrender.com',
    'https://*.onrender.com',
  ]
  render_external_url = os.getenv('RENDER_EXTERNAL_URL', '').strip()
  parsed = urlparse(render_external_url) if render_external_url else None
  if parsed and parsed.hostname:
    _add_unique(CSRF_TRUSTED_ORIGINS, f'https://{parsed.hostname}')

# Render runs behind a proxy (TLS termination).
if ON_RENDER:
  SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
  USE_X_FORWARDED_HOST = True
  SECURE_SSL_REDIRECT = env_bool('SECURE_SSL_REDIRECT', True)

if not DEBUG:
  SESSION_COOKIE_SECURE = env_bool('SESSION_COOKIE_SECURE', True)
  CSRF_COOKIE_SECURE = env_bool('CSRF_COOKIE_SECURE', True)

def has_module(name: str) -> bool:
  return importlib.util.find_spec(name) is not None


USE_WHITENOISE = env_bool('USE_WHITENOISE', ON_RENDER or not DEBUG)
if USE_WHITENOISE and not has_module('whitenoise'):
  raise ImproperlyConfigured("WhiteNoise is enabled but not installed. Install `whitenoise` and redeploy.")


def parse_database_url(url: str):
  parsed = urlparse(url)
  if parsed.scheme not in ('postgres', 'postgresql'):
    raise ValueError('Only postgres DATABASE_URL is supported')
  qs = parse_qs(parsed.query)
  options = {}
  # Don't force sslmode by default; local Postgres commonly runs without SSL.
  # For hosted Postgres (Neon/Render/etc.), include `?sslmode=require` in DATABASE_URL.
  sslmode = (qs.get('sslmode') or [None])[0]
  if sslmode:
    options['sslmode'] = sslmode
  name = unquote(parsed.path.lstrip('/'))
  if not name:
    raise ValueError('DATABASE_URL is missing a database name (path). Example: postgresql://USER:PASSWORD@HOST:5432/DBNAME')
  if not parsed.hostname:
    raise ValueError('DATABASE_URL is missing a host. Example: postgresql://USER:PASSWORD@HOST:5432/DBNAME')
  if not parsed.username:
    raise ValueError('DATABASE_URL is missing a username. Example: postgresql://USER:PASSWORD@HOST:5432/DBNAME')
  return {
    'ENGINE': 'django.db.backends.postgresql',
    'NAME': name,
    'USER': unquote(parsed.username or ''),
    'PASSWORD': unquote(parsed.password or ''),
    'HOST': parsed.hostname or '',
    'PORT': str(parsed.port or 5432),
    'OPTIONS': options,
    'CONN_MAX_AGE': 600,
  }


DATABASE_URL = os.getenv('DATABASE_URL', '').strip()
if DATABASE_URL:
  DATABASES = {'default': parse_database_url(DATABASE_URL)}
else:
  DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': BASE_DIR / 'db.sqlite3'}}


INSTALLED_APPS = [
  'django.contrib.admin',
  'django.contrib.auth',
  'django.contrib.contenttypes',
  'django.contrib.sessions',
  'django.contrib.messages',
  'django.contrib.staticfiles',
  'corsheaders',
  'rest_framework',
  'api',
]

MIDDLEWARE = [
  'corsheaders.middleware.CorsMiddleware',
  'django.middleware.security.SecurityMiddleware',
  'django.contrib.sessions.middleware.SessionMiddleware',
  'django.middleware.common.CommonMiddleware',
  'django.middleware.csrf.CsrfViewMiddleware',
  'django.contrib.auth.middleware.AuthenticationMiddleware',
  'django.contrib.messages.middleware.MessageMiddleware',
  'django.middleware.clickjacking.XFrameOptionsMiddleware',
]
if USE_WHITENOISE:
  # Must be directly after SecurityMiddleware.
  MIDDLEWARE.insert(2, 'whitenoise.middleware.WhiteNoiseMiddleware')

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
  {
    'BACKEND': 'django.template.backends.django.DjangoTemplates',
    'DIRS': [],
    'APP_DIRS': True,
    'OPTIONS': {
      'context_processors': [
        'django.template.context_processors.request',
        'django.contrib.auth.context_processors.auth',
        'django.contrib.messages.context_processors.messages',
      ],
    },
  }
]

WSGI_APPLICATION = 'config.wsgi.application'


AUTH_PASSWORD_VALIDATORS = [
  {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
  {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
  {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
  {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]


LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True


# Must be absolute so admin assets resolve correctly (e.g. `/static/admin/...`).
STATIC_URL = '/static/'
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
if USE_WHITENOISE and not DEBUG:
  STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'


REST_FRAMEWORK = {
  'DEFAULT_AUTHENTICATION_CLASSES': (
    'rest_framework_simplejwt.authentication.JWTAuthentication',
  ),
  'DEFAULT_PERMISSION_CLASSES': ('rest_framework.permissions.IsAuthenticated',),
}

# CORS (mostly relevant for Expo Web / browser clients)
# - In DEBUG: allow all.
# - In production: configure either `CORS_ALLOW_ALL_ORIGINS=1` or `CORS_ALLOWED_ORIGINS` (comma-separated).
CORS_ALLOW_ALL_ORIGINS = DEBUG or env_bool('CORS_ALLOW_ALL_ORIGINS', False)
if not CORS_ALLOW_ALL_ORIGINS:
  raw_allowed = os.getenv('CORS_ALLOWED_ORIGINS', '').strip()
  if raw_allowed:
    CORS_ALLOWED_ORIGINS = [o.strip() for o in raw_allowed.split(',') if o.strip()]
