# AI-ATC: Artificial Intelligence Air Traffic Control System

![Project Banner](https://via.placeholder.com/1000x300?text=AI-ATC+System)

[Türkçe](#türkçe) | [English](#english)

---

<a name="türkçe"></a>
## 🇹🇷 Türkçe: Yapay Zeka Tabanlı Hava Trafik Kontrol Sistemi

**AI-ATC**, İstanbul Havalimanı çevresindeki hava trafiğini gerçek zamanlı olarak izleyen, analiz eden ve yöneten gelişmiş bir web tabanlı sistemdir. Django, Celery, Redis ve WebSockets teknolojilerini kullanarak anlık veri akışı ve yapay zeka destekli analizler sunar.

### 🚀 Özellikler

*   **Gerçek Zamanlı İzleme**: OpenSky Network API veya simülasyon verileri ile uçakları harita üzerinde (Leaflet.js) canlı takip edin.
*   **Yapay Zeka Analizi**: Uçakların hareketlerini analiz ederek (iniş, kalkış, bekleme) durumlarını tahmin eder ve anormallikleri tespit eder.
*   **Yüksek Performans**: Redis ve Django Channels ile düşük gecikmeli veri iletimi.
*   **Arka Plan İşlemleri**: Celery ile periyodik veri çekme ve ağır analiz işlemleri.
*   **Güvenli Mimari**: Çevresel değişkenler (.env) ile hassas veri yönetimi.

### 🛠️ Kurulum

Projeyi yerel makinenizde çalıştırmak için aşağıdaki adımları izleyin.

#### Gereksinimler
*   Python 3.10+
*   Redis Server (Proje içinde `bin/redis/` altında veya sistem geneli)

#### 1. Projeyi Klonlayın
```bash
git clone https://github.com/KULLANICI_ADI/AI-ATC.git
cd AI-ATC
```

#### 2. Sanal Ortamı Oluşturun ve Aktif Edin
```powershell
# Windows
python -m venv .venv
.\.venv\Scripts\activate
```

#### 3. Bağımlılıkları Yükleyin
```bash
pip install -r requirements.txt
```

#### 4. Çevresel Değişkenleri Ayarlayın (.env)
Ana dizinde bir `.env` dosyası oluşturun ve aşağıdaki ayarları ekleyin:
```ini
SECRET_KEY=gizli-anahtariniz-buraya(Django)
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
REDIS_URL=redis://127.0.0.1:6379
OPENAI_API_KEY=OPENAIKEY sk-********
OPENSKY_USERNAME=kullanici_adi
OPENSKY_PASSWORD=sifre
```

#### 5. Veritabanı ve Yönetici Hesabı Oluşturma
Veritabanı tablolarını oluşturun ve sisteme giriş yapmak için bir kullanıcı tanımlayın:
```powershell
python manage.py migrate
python manage.py createsuperuser
```

#### 6. Sistemi Başlatın
Kolay yönetim için **PowerShell** betiğini kullanabilirsiniz:
```powershell
.\start.ps1
```
Menüden **8** numaralı seçeneği ("TAM SİSTEMİ BAŞLAT") seçerek Redis, Celery ve Django sunucusunu tek seferde çalıştırabilirsiniz.

### 📂 Proje Yapısı ve Önemli Notlar

> [!NOTE]
> **Windows Kullanıcıları İçin Önemli Not (bin/ klasörü):**
> Proje geliştirme ortamında kullanılan `bin/` klasörü (içinde Redis sunucusu bulunur) ve `celerybeat-schedule` gibi dosyalar gereksiz boyut artışını önlemek ve mecra bağımlılığını azaltmak için **Git deposuna dahil edilmemiştir (.gitignore).**
>
> `start.ps1` betiğinin sorunsuz çalışması için:
> *   Redis'i [Windows için Redis](https://github.com/microsoftarchive/redis/releases) adresinden indirip proje ana dizininde `bin/redis/` klasörüne ayıklayın.
> *   Veya Redis'i sisteminize kurun ve `settings.py` içindeki Redis ayarlarını buna göre düzenleyin.

*   `ATC/`: Django proje ayarları (settings, urls).
*   `core/`: Ana uygulama mantığı (modeller, görünümler, websocket consumer'ları).
*   `templates/`: HTML arayüz dosyaları.
*   `static/`: CSS, JavaScript ve görsel dosyalar.
*   `bin/`: **(GİT'TE YOK)** Yerel Redis sunucusu gibi yardımcı araçlar.
*   `celerybeat-schedule`: **(GİT'TE YOK)** Celery zamanlayıcı veritabanı (otomatik oluşur).

---

<a name="english"></a>
## 🇬🇧 English: AI-Powered Air Traffic Control System

**AI-ATC** is an advanced web-based system that monitors, analyzes, and manages air traffic around Istanbul Airport in real-time. It leverages Django, Celery, Redis, and WebSockets to provide instantaneous data streaming and AI-powered analysis.

### 🚀 Features

*   **Real-Time Monitoring**: Live tracking of aircraft on a map (Leaflet.js) using OpenSky Network API or simulation data.
*   **AI Analysis**: Predicts aircraft status (landing, takeoff, holding) and detects anomalies by analyzing movement patterns.
*   **High Performance**: Low-latency data transmission using Redis and Django Channels.
*   **Background Processing**: Periodic data fetching and heavy analysis tasks handled by Celery.
*   **Secure Architecture**: Sensitive data management via environment variables (.env).

### 🛠️ Installation

Follow these steps to run the project on your local machine.

#### Prerequisites
*   Python 3.10+
*   Redis Server (Located in `bin/redis/` or system-wide)

#### 1. Clone the Project
```bash
git clone https://github.com/YOUR_USERNAME/AI-ATC.git
cd AI-ATC
```

#### 2. Create and Activate Virtual Environment
```powershell
# Windows
python -m venv .venv
.\.venv\Scripts\activate
```

#### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

#### 4. Configure Environment Variables (.env)
Create a `.env` file in the root directory and add the following settings:
```ini
SECRET_KEY=your-secret-key-here(Django)
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
REDIS_URL=redis://127.0.0.1:6379
OPENAI_API_KEY=OPENAIKEY sk-********
OPENSKY_USERNAME=username
OPENSKY_PASSWORD=password
```

#### 5. Setup Database & Create Admin User
Run database migrations and create a user account to log in:
```powershell
python manage.py migrate
python manage.py createsuperuser
```

#### 6. Start the System
You can use the **PowerShell** script for easy management:
```powershell
.\start.ps1
```
Select option **8** ("START FULL SYSTEM") from the menu to run Redis, Celery, and the Django server all at once.

---

### 📂 Project Structure & Important Notes

> [!NOTE]
> **Important Note for Windows Users (bin/ folder):**
> The `bin/` folder (containing the Redis server) and files like `celerybeat-schedule` are **excluded from the Git repository (.gitignore)** to prevent unnecessary bloat and enforce environment independence.
>
> For the `start.ps1` script to work seamlessly:
> *   Download [Redis for Windows](https://github.com/microsoftarchive/redis/releases) and extract it to `bin/redis/` in the project root.
> *   OR install Redis globally on your system and adjust `settings.py` accordingly.

*   `ATC/`: Main Django project configuration (settings, urls).
*   `core/`: Main application logic (models, views, websocket consumers).
*   `templates/`: HTML templates.
*   `static/`: CSS, JavaScript, and image files.
*   `bin/`: **(EXCLUDED)** Helper binaries (e.g., local Redis server).
*   `celerybeat-schedule`: **(EXCLUDED)** Celery scheduler database (auto-generated).

### 🤝 Contributing

Pull requests are welcome. For major changes, please open an issue first to discuss what you would like to change.

### 📄 License

[MIT](https://choosealicense.com/licenses/mit/)
