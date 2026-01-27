import os
from celery import Celery

# Django ayarlarını Celery'e tanıtıyoruz
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ATC.settings')

app = Celery('ATC')

# Ayarları settings.py'dan (CELERY_ ile başlayanlar) al
app.config_from_object('django.conf:settings', namespace='CELERY')

# Tüm app'lerdeki tasks.py dosyalarını otomatik bul
app.autodiscover_tasks()

# ATC/celery.py dosyasının en altı:

app.conf.beat_schedule = {
    'radar-guncelle': { # İsmini değiştirebilirsin
        'task': 'core.tasks.update_radar',
        'schedule': 5.0, # <-- GÜVENLİ OLAN 10.0, ÜYELİĞİN VARSA 5.0 YAPABİLİRSİN
    },
}