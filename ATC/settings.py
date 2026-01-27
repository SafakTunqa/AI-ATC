import os
from pathlib import Path
from dotenv import load_dotenv

# .env dosyasını yükle
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

# ==========================================
# 🛡️ GÜVENLİK AYARLARI (PRODUCTION READY)
# ==========================================

# 1. SECRET_KEY: Asla fallback kullanma. Yoksa hata verip sistemi durdur.
SECRET_KEY = os.getenv('SECRET_KEY')
if not SECRET_KEY:
    raise ValueError("❌ HATA: SECRET_KEY .env dosyasında bulunamadı! Sistem başlatılamaz.")

# 2. DEBUG: Sadece .env içinde "True" yazıyorsa True olsun. Varsayılan False (Güvenli).
DEBUG = os.getenv('DEBUG', 'False') == 'True'

# 3. ALLOWED_HOSTS: .env'den gelen string'i listeye çevir.
ALLOWED_HOSTS = [host.strip() for host in os.getenv('ALLOWED_HOSTS', '127.0.0.1,localhost').split(',')]

# .env dosyasından Redis adresini al, yoksa varsayılanı kullan
REDIS_URL = os.getenv('REDIS_URL', 'redis://127.0.0.1:6379/0')

def get_redis_db(url, db_num):
    """
    Verilen Redis URL'inin sonundaki DB numarasını değiştirir.
    Örn: .../0 -> .../1
    """
    if '/' in url:
        base = url.rsplit('/', 1)[0] # Son slash'ten öncesini al
        return f"{base}/{db_num}"
    return f"{url}/{db_num}"

# ==========================================

# 1. UYGULAMALAR (INSTALLED_APPS)
# Sıralama Önemli: 'daphne' en üstte olmalı!
INSTALLED_APPS = [
    'daphne',                  # <-- EN ÜSTE EKLE (ASGI Sunucusu)
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # Üçüncü Parti Paketler
    'channels',                # <-- Websockets için
    'django_celery_beat',      # <-- Periyodik görevler için

    # Bizim Uygulamamız
    'core',                    # <-- Oluşturduğumuz app
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'ATC.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],  # <-- Templates klasörünü tanıtıyoruz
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

# 2. WSGI ve ASGI AYARLARI
WSGI_APPLICATION = 'ATC.wsgi.application'
ASGI_APPLICATION = 'ATC.asgi.application'  # <-- BUNU EKLEMEK ŞART

# Veritabanı (Şimdilik SQLite kalsın, sonra PostGIS'e geçeriz)
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# YENİSİ:
CHANNEL_LAYERS = {
    "default": {
        "BACKEND": "channels_redis.core.RedisChannelLayer",
        "CONFIG": {
            "hosts": [get_redis_db(REDIS_URL, 0)], 
        },
    },
}

# 4. CELERY AYARLARI (ARKA PLAN İŞLERİ İÇİN)
CELERY_BROKER_URL = get_redis_db(REDIS_URL, 2)
CELERY_RESULT_BACKEND = get_redis_db(REDIS_URL, 2)
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_TIMEZONE = 'Europe/Istanbul'

# Dil ve Saat Ayarları
LANGUAGE_CODE = 'tr-tr'
TIME_ZONE = 'Europe/Istanbul'
USE_I18N = True
USE_TZ = True

# Statik Dosyalar
STATIC_URL = 'static/'
STATICFILES_DIRS = [
    BASE_DIR / "static",
]

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# YENİSİ:
CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": get_redis_db(REDIS_URL, 1), 
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
        }
    }
}