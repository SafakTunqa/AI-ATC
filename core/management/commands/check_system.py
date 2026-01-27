from django.core.management.base import BaseCommand
from django.conf import settings
import os
import redis
import requests
import sys

class Command(BaseCommand):
    help = 'Sistemin (Redis, API, Env) sağlık durumunu kontrol eder.'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.WARNING('\n🕵️  SİSTEM SAĞLIK TARAMASI BAŞLATILIYOR...'))

        # Kontrolleri sırayla çalıştır
        env_ok = self.check_env_vars()
        redis_ok = self.check_redis()
        api_ok = self.check_opensky_auth()

        self.stdout.write(self.style.SUCCESS('\n--- SONUÇ RAPORU ---'))
        
        if env_ok and redis_ok and api_ok:
            self.stdout.write(self.style.SUCCESS('✅ SİSTEM TAMAMEN SAĞLIKLI! PROJE ÇALIŞMAYA HAZIR. 🚀'))
        else:
            self.stdout.write(self.style.ERROR('❌ BAZI SORUNLAR VAR. LÜTFEN YUKARIDAKİ HATALARI GİDERİN.'))

    # --- YARDIMCI FONKSİYONLAR ---

    def print_status(self, step, status, message):
        """Çıktıları Django stiliyle renklendirir"""
        if status == "OK":
            self.stdout.write(f"[{step}] " + self.style.SUCCESS(f"✅ BAŞARILI: {message}"))
        elif status == "FAIL":
            self.stdout.write(f"[{step}] " + self.style.ERROR(f"❌ HATA: {message}"))
        elif status == "WARN":
            self.stdout.write(f"[{step}] " + self.style.WARNING(f"⚠️ UYARI: {message}"))

    def check_env_vars(self):
        self.stdout.write(self.style.MIGRATE_HEADING('\n--- 1. ORTAM DEĞİŞKENLERİ KONTROLÜ ---'))
        required_vars = ['OPENSKY_CLIENT_ID', 'OPENSKY_CLIENT_SECRET', 'SECRET_KEY']
        missing = []

        for var in required_vars:
            if not os.getenv(var):
                missing.append(var)

        if missing:
            self.print_status("ENV", "FAIL", f"Eksik değişkenler: {', '.join(missing)}")
            self.stdout.write("İpucu: .env dosyanızı kontrol edin.")
            return False
        else:
            self.print_status("ENV", "OK", ".env dosyası ve değişkenler mevcut.")
            return True

    def check_redis(self):
        self.stdout.write(self.style.MIGRATE_HEADING('\n--- 2. REDIS BAĞLANTI KONTROLÜ ---'))
        try:
            # Django settings'den Redis portunu okumaya çalışabiliriz ama standart 6379 varsayalım
            r = redis.Redis(host='127.0.0.1', port=6379, db=0, socket_timeout=3)
            r.ping()
            self.print_status("REDIS", "OK", "Redis sunucusu çalışıyor ve yanıt veriyor.")
            return True
        except redis.ConnectionError:
            self.print_status("REDIS", "FAIL", "Redis'e bağlanılamadı!")
            self.stdout.write("İpucu: Docker'da veya yerelde Redis'in çalıştığından emin olun.")
            return False

    def check_opensky_auth(self):
        self.stdout.write(self.style.MIGRATE_HEADING('\n--- 3. OPENSKY API (OAuth2) KONTROLÜ ---'))
        
        client_id = os.getenv('OPENSKY_CLIENT_ID')
        client_secret = os.getenv('OPENSKY_CLIENT_SECRET')
        token_url = "https://auth.opensky-network.org/auth/realms/opensky-network/protocol/openid-connect/token"

        if not client_id or not client_secret:
            self.print_status("API", "FAIL", "Client ID veya Secret eksik, test yapılamıyor.")
            return False

        try:
            payload = {
                'grant_type': 'client_credentials',
                'client_id': client_id,
                'client_secret': client_secret
            }
            
            self.stdout.write(f"📡 OpenSky sunucusuna bağlanılıyor... (Client ID: {client_id[:5]}***)")
            response = requests.post(token_url, data=payload, timeout=10)
            
            if response.status_code == 200:
                self.print_status("API", "OK", "Token başarıyla alındı! Kimlik doğrulama sistemi sağlam.")
                return True
            elif response.status_code == 401:
                self.print_status("API", "FAIL", "401 Yetkisiz Giriş (Client ID veya Secret yanlış).")
                return False
            else:
                self.print_status("API", "FAIL", f"Sunucu Hatası: {response.status_code}")
                return False

        except Exception as e:
            self.print_status("API", "FAIL", f"Bağlantı hatası: {str(e)}")
            return False