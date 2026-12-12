"""
Django settings for misitio project.
"""

from pathlib import Path
import os
from dotenv import load_dotenv
import dj_database_url

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

# Seguridad básica
SECRET_KEY = os.getenv('SECRET_KEY', 'clave-local-insegura-cambiar-en-nube')
DEBUG = os.getenv('DEBUG', 'False') == 'True'

# En Cloud Run puedes restringirlo luego a ['.run.app', 'tudominio.com']
ALLOWED_HOSTS = os.getenv('ALLOWED_HOSTS', '*').split(',')

# Obligatorio en Django 4+ / 6+ detrás del proxy HTTPS de Cloud Run para evitar error 403 en /admin/
CSRF_TRUSTED_ORIGINS = [
    'https://*.run.app',
]

X_FRAME_OPTIONS = 'SAMEORIGIN'

SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

SITE_ID = 1

# Application definition
INSTALLED_APPS = [
    'django.contrib.sites',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.sitemaps',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Almacenamiento en la nube para imágenes, debajo de staticfiles
    'cloudinary_storage',
    'cloudinary',

    'django_ckeditor_5',
    'blog.apps.BlogConfig',
    'taggit',
    'django_check_seo',
    'django.contrib.postgres',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',  # Sirve CSS y JS en Cloud Run
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'misitio.urls'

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
                'blog.context_processors.posts_footer',
            ],
        },
    },
]

WSGI_APPLICATION = 'misitio.wsgi.application'

# Database: usa PostgreSQL (Neon/Supabase) si existe DATABASE_URL, si no usa tu SQLite local
DATABASES = {
    'default': dj_database_url.config(
        default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}",
        conn_max_age=600,
    )
}

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# Internationalization
LANGUAGE_CODE = 'es-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# Static files & Media (WhiteNoise + Cloudinary)
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

CLOUDINARY_STORAGE = {
    'CLOUD_NAME': os.getenv('CLOUDINARY_CLOUD_NAME'),
    'API_KEY': os.getenv('CLOUDINARY_API_KEY'),
    'API_SECRET': os.getenv('CLOUDINARY_API_SECRET'),
}

# Si estás en producción (con CLOUDINARY_CLOUD_NAME configurado), usa Cloudinary; si no, local


STORAGES = {
    "default": {
        "BACKEND": "blog.storage.OptimizedImageStorage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedStaticFilesStorage",
    },
}


# Email (Django 6.1 MAILERS)
MAILERS = {
    'default': {
        'BACKEND': 'django.core.mail.backends.console.EmailBackend',
    },
}

# CKEDITOR *******
CKEDITOR_UPLOAD_PATH = 'uploads/'
CKEDITOR_5_UPLOAD_PATH = "uploads/blog/"

# Usa Cloudinary en producción para que las imágenes del editor no se borren
if os.getenv('CLOUDINARY_CLOUD_NAME'):
    CKEDITOR_5_FILE_STORAGE = "blog.storage.OptimizedImageStorage"
else:
    CKEDITOR_5_FILE_STORAGE = "blog.storage.OptimizedImageStorage"


# Requerido por django-ckeditor-5 (estaba cortado al final de tu archivo)
CKEDITOR_5_FILE_UPLOAD_PERMISSION = "staff"

customColorPalette = [
    {'color': 'hsl(4, 90%, 58%)', 'label': 'Red'},
    {'color': 'hsl(340, 82%, 52%)', 'label': 'Pink'},
    {'color': 'hsl(291, 64%, 42%)', 'label': 'Purple'},
    {'color': 'hsl(262, 52%, 47%)', 'label': 'Deep Purple'},
    {'color': 'hsl(231, 48%, 48%)', 'label': 'Indigo'},
    {'color': 'hsl(207, 90%, 54%)', 'label': 'Blue'},
]

CKEDITOR_5_CONFIGS = {
    'default': {
        'toolbar': {
            'items': [
                'heading', '|', 'bold', 'italic', 'link', 'codeBlock', 'insertTable',
                'imageUpload', '|', 'undo', 'redo', 'bulletedList', 'numberedList',
                'blockQuote',
            ],
            'language': 'es',
            'image': {
                'toolbar': [
                    'imageTextAlternative', '|',
                    'imageStyle:alignLeft',
                    'imageStyle:alignRight',
                    'imageStyle:alignCenter',
                    'imageStyle:side', '|',
                    'resizeImage'
                ],
                'resizeUnit': '%',
                'resizeOptions': [
                    {'name': 'resizeImage:original', 'value': None, 'label': 'Original'},
                    {'name': 'resizeImage:25', 'value': '25', 'label': '25%'},
                    {'name': 'resizeImage:50', 'value': '50', 'label': '50%'},
                    {'name': 'resizeImage:75', 'value': '75', 'label': '75%'}
                ]
            },
        }
    },
    'extends': {
        'blockToolbar': [
            'paragraph', 'heading1', 'heading2', 'heading3', '|',
            'bulletedList', 'numberedList', '|', 'blockQuote',
        ],
        'toolbar': {
            'items': [
                'heading', '|', 'outdent', 'indent', '|', 'bold', 'italic', 'link', 'underline', 'strikethrough',
                'code', 'subscript', 'superscript', 'highlight', '|', 'codeBlock', 'sourceEditing', 'insertImage',
                'bulletedList', 'numberedList', 'todoList', '|', 'blockQuote', '|',
                'fontSize', 'fontFamily', 'fontColor', 'fontBackgroundColor', 'mediaEmbed', 'removeFormat',
                'insertTable',
            ],
            'shouldNotGroupWhenFull': 'true'
            },
        'fontSize': {
            'options': [
                10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 22, 24, 26, 28, 32, 36, 42, 48
            ],
            'supportAllValues': True  # Permite conservar cualquier tamaño exacto en px si editas el HTML
        },
        'alignment': {
            'options': ['left', 'center', 'right', 'justify']
        },

        'image': {
            'toolbar': [
                'imageTextAlternative', '|', 'imageStyle:alignLeft',
                'imageStyle:alignRight', 'imageStyle:alignCenter', 'imageStyle:side', '|'
            ],
            'styles': ['full', 'side', 'alignLeft', 'alignRight', 'alignCenter']
        },
        'table': {
            'contentToolbar': [
                'tableColumn', 'tableRow', 'mergeTableCells',
                'tableProperties', 'tableCellProperties'
            ],
            'tableProperties': {'borderColors': customColorPalette, 'backgroundColors': customColorPalette},
            'tableCellProperties': {'borderColors': customColorPalette, 'backgroundColors': customColorPalette}
        },
        'heading': {
            'options': [
                {'model': 'paragraph', 'title': 'Paragraph', 'class': 'ck-heading_paragraph'},
                {'model': 'heading1', 'view': 'h1', 'title': 'Heading 1', 'class': 'ck-heading_heading1'},
                {'model': 'heading2', 'view': 'h2', 'title': 'Heading 2', 'class': 'ck-heading_heading2'},
                {'model': 'heading3', 'view': 'h3', 'title': 'Heading 3', 'class': 'ck-heading_heading3'}
            ]
        }
    },
    'list': {
        'properties': {
            'styles': 'true',
            'startIndex': 'true',
            'reversed': 'true',
        }
    }
}
