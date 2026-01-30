"""
Django settings for evacuation route backend.

PROTOTYPE 1: Structure only - No deployment configuration.
"""

import os
from pathlib import Path

# Build paths inside the project
BASE_DIR = Path(__file__).resolve().parent.parent

# SECURITY WARNING: Keep secret key secret in production!
SECRET_KEY = 'django-insecure-prototype-1-not-for-production'

# SECURITY WARNING: Don't run with debug turned on in production!
DEBUG = True

ALLOWED_HOSTS = ['*']  # Prototype only

# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # Third-party
    'rest_framework',
    'corsheaders',  # For mobile API access
    
    # Local apps
    'apps.hazards',
    'apps.validation',
    'apps.risk_prediction',
    'apps.routing',
    'apps.mdrrmo',
    'apps.mobile_sync',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'corsheaders.middleware.CorsMiddleware',  # CORS for mobile
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

# Database (PostgreSQL with PostGIS recommended for production)
# Prototype 1: SQLite for simplicity
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# Internationalization
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Asia/Manila'  # Philippines timezone
USE_I18N = True
USE_TZ = True

# Static files
STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

# Media files (for future photo/video uploads)
MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Django REST Framework settings
REST_FRAMEWORK = {
    'DEFAULT_RENDERER_CLASSES': [
        'rest_framework.renderers.JSONRenderer',
    ],
    'DEFAULT_PARSER_CLASSES': [
        'rest_framework.parsers.JSONParser',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.LimitOffsetPagination',
    'PAGE_SIZE': 50,
    'MAX_PAGINATE_BY': 1000,
    
    # Mobile-optimized: Return only essential data
    'COMPACT_JSON': False,
    
    # Future: Add authentication
    # 'DEFAULT_AUTHENTICATION_CLASSES': [
    #     'rest_framework_simplejwt.authentication.JWTAuthentication',
    # ],
}

# CORS settings (allow mobile apps to access API)
CORS_ALLOW_ALL_ORIGINS = True  # Prototype only
CORS_ALLOW_CREDENTIALS = True

# Celery settings (for async ML processing)
CELERY_BROKER_URL = 'redis://localhost:6379/0'
CELERY_RESULT_BACKEND = 'redis://localhost:6379/0'
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'

# ML Model paths
ML_MODELS_DIR = BASE_DIR / 'ml_models'
NAIVE_BAYES_MODEL_PATH = ML_MODELS_DIR / 'naive_bayes' / 'model_v1.0.pkl'
RANDOM_FOREST_MODEL_PATH = ML_MODELS_DIR / 'random_forest' / 'model_v1.0.pkl'

# Mobile sync settings
SYNC_VERSION_INCREMENT_ON_APPROVAL = True
SYNC_BATCH_SIZE = 100

# MDRRMO settings
MDRRMO_AUTO_APPROVE_THRESHOLD = 0.95  # Very high confidence auto-approve
MDRRMO_REVIEW_REQUIRED_THRESHOLD = 0.4  # Below this, auto-reject

# Routing settings
MAX_ROUTE_DISTANCE_KM = 50  # Maximum route calculation distance
DEFAULT_RISK_THRESHOLD = 0.6  # Maximum acceptable risk score
DIJKSTRA_MAX_ITERATIONS = 10000  # Prevent infinite loops

# Logging (for debugging algorithms)
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'INFO',
    },
    'loggers': {
        'apps.validation': {
            'handlers': ['console'],
            'level': 'DEBUG',
            'propagate': False,
        },
        'apps.routing': {
            'handlers': ['console'],
            'level': 'DEBUG',
            'propagate': False,
        },
    },
}
