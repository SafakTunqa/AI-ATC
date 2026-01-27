# PowerShell Django Yönetim Betiği
# Bu betik, temel Django komutlarını kolayca çalıştırmak için bir menü sunar.

# Sanal ortamdaki Python ve Pip yollarını tanımla
$python = ".\.venv\Scripts\python.exe"
$pip = ".\.venv\Scripts\pip.exe"

# Redis Sunucusu Yolu (Proje içindeki bin/redis klasörü)
$redisExe = ".\bin\redis\redis-server.exe"

# Gerekli dosyaların varlığını kontrol et
if (-not (Test-Path $python)) {
    Write-Host "HATA: Sanal ortam bulunamadı! '.\.venv\Scripts\python.exe' dosyası mevcut değil." -ForegroundColor Red
    Write-Host "Lütfen 'python -m venv .venv' komutuyla sanal ortamı oluşturduğunuzdan emin olun." -ForegroundColor Yellow
    Pause
    exit
}

if (-not (Test-Path "manage.py")) {
    Write-Host "HATA: 'manage.py' dosyası bu dizinde bulunamadı." -ForegroundColor Red
    Write-Host "Lütfen betiği projenin ana dizininden çalıştırdığınızdan emin olun." -ForegroundColor Yellow
    Pause
    exit
}

# Kullanıcıya seçenekleri sunan döngü
while ($true) {
    Clear-Host
    Write-Host "----------- AI-ATC DJANGO YÖNETİM PANELİ -----------" -ForegroundColor Green
    Write-Host ""
    Write-Host "8. >> TAM SİSTEMİ BAŞLAT (Redis + Celery + Django) << (ÖNERİLEN)" -ForegroundColor Cyan
    Write-Host "----------------------------------------------------"
    Write-Host "1. Sadece Django Sunucusunu Başlat (runserver)"
    Write-Host "2. Veritabanı Değişikliklerini Uygula (migrate)"
    Write-Host "3. Model Değişikliklerini Algıla (makemigrations)"
    Write-Host "4. Proje Bağımlılıklarını Kur (pip install -r requirements.txt)"
    Write-Host "5. Proje Bağımlılıklarını Dondur (pip freeze > requirements.txt)"
    Write-Host "6. Django Shell'i Başlat"
    Write-Host "7. Yeni Uygulama Oluştur (startapp)"
    Write-Host "q. Çıkış"
    Write-Host ""
    
    $secim = Read-Host "Lütfen bir işlem seçin [1-8, q]"

    switch ($secim) {
        "1" {
            Write-Host "Sadece Geliştirme sunucusu başlatılıyor... (Redis/Celery Yok)" -ForegroundColor Cyan
            & $python manage.py runserver
            Pause 
        }
        "2" {
            Write-Host "Veritabanı migration'ları uygulanıyor..." -ForegroundColor Cyan
            & $python manage.py migrate
            Pause
        }
        "3" {
            Write-Host "Model değişiklikleri için migration dosyaları oluşturuluyor..." -ForegroundColor Cyan
            & $python manage.py makemigrations
            Pause
        }
        "4" {
            if (Test-Path "requirements.txt") {
                Write-Host "'requirements.txt' dosyasından bağımlılıklar yükleniyor..." -ForegroundColor Cyan
                & $pip install -r requirements.txt
            }
            else {
                Write-Host "HATA: 'requirements.txt' dosyası bulunamadı." -ForegroundColor Red
            }
            Pause
        }
        "5" {
            Write-Host "Mevcut bağımlılıklar 'requirements.txt' dosyasına yazılıyor..." -ForegroundColor Cyan
            & $pip freeze > requirements.txt
            Write-Host "'requirements.txt' dosyası oluşturuldu/güncellendi." -ForegroundColor Green
            Pause
        }
        "6" {
            Write-Host "Django Shell başlatılıyor..." -ForegroundColor Cyan
            & $python manage.py shell
            Pause
        }
        "7" {
            $appName = Read-Host "Oluşturulacak uygulamanın adını girin"
            if ($appName) {
                Write-Host "'$appName' adında yeni bir uygulama oluşturuluyor..." -ForegroundColor Cyan
                & $python manage.py startapp $appName
                Write-Host "'$appName' uygulaması başarıyla oluşturuldu." -ForegroundColor Green
            }
            else {
                Write-Host "Uygulama adı girilmedi, işlem iptal edildi." -ForegroundColor Yellow
            }
            Pause
        }
        "8" {
            Write-Host ">>> SİSTEM BAŞLATILIYOR <<<" -ForegroundColor Green
            
            # 1. REDIS
            if (Test-Path $redisExe) {
                Write-Host "[1/4] Redis başlatılıyor..." -ForegroundColor Cyan
                Start-Process -FilePath $redisExe -WindowStyle Minimized
            } else {
                Write-Host "UYARI: Redis bulunamadı, atlanıyor (Manuel başlatmanız gerekebilir)." -ForegroundColor Yellow
            }

            # 2. CELERY WORKER (İşçi)
            Write-Host "[2/4] Celery Worker başlatılıyor (SOLO MOD)..." -ForegroundColor Cyan
            # DÜZELTME: --pool=gevent yerine --pool=solo kullanıyoruz (Windows/Channels uyumu için)
            $workerCmd = "/k title ATC_WORKER & call .venv\Scripts\activate & celery -A ATC worker --pool=solo --loglevel=info"
            Start-Process -FilePath "cmd.exe" -ArgumentList $workerCmd

            # 3. CELERY BEAT (Zamanlayıcı)
            Write-Host "[3/4] Celery Beat (Zamanlayıcı) başlatılıyor..." -ForegroundColor Cyan
            $beatCmd = "/k title ATC_BEAT & call .venv\Scripts\activate & celery -A ATC beat --loglevel=info"
            Start-Process -FilePath "cmd.exe" -ArgumentList $beatCmd

            # 4. DJANGO
            Write-Host "[4/4] Django başlatılıyor..." -ForegroundColor Cyan
            Write-Host "Sistemi kapatmak için pencereleri manuel kapatın." -ForegroundColor Yellow
            & $python manage.py runserver
            Pause
        }
        "q" {
            Write-Host "Çıkılıyor..."
            return 
        }
        default {
            Write-Host "Geçersiz seçim, lütfen tekrar deneyin." -ForegroundColor Yellow
            Pause
        }
    }
}