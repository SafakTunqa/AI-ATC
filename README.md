# AI-ATC

<details>
<summary><strong>Türkçe oku</strong></summary>

AI-ATC, OpenSky Network’ten aldığı uçuş verilerini canlı bir haritada gösterir. Bir uçak seçtiğinizde çevredeki trafiği de hesaba katarak Türkçe bir telsiz yanıtı üretir ve seslendirir. Bu yanıtlar yalnızca simülasyon amaçlıdır.

## Nasıl çalışır?

1. **Canlı harita.** Celery Beat, uçuş verilerini güncelleyen görevi düzenli olarak tetikler. Görev, konumları Redis’te saklar. Django Channels, güncellemeleri WebSocket üzerinden Leaflet haritasına iletir.
2. **Yakındaki trafik.** Bir telsiz yanıtı istendiğinde Celery görevi, [seçilen uçağa 15 deniz milinden daha yakın uçakları bulur](https://github.com/SafakTunqa/AI-ATC/blob/main/core/tasks.py#L156-L186).
3. **Sesli yanıt.** GPT-5 nano, uçuş bilgilerini ve yakındaki trafiği kullanarak kısa bir Türkçe yanıt yazar. Uygulama [bu yanıtı TTS-1 ile seslendirir](https://github.com/SafakTunqa/AI-ATC/blob/main/core/services/ai_engine.py#L97-L151) ve metinle birlikte tarayıcıya gönderir.

## Windows’ta yerel kurulum

PowerShell, Git, Python 3.10 veya üzeri ve Redis gerekir. Canlı uçuşlar için OpenSky Network OAuth istemci bilgilerinizi, telsiz simülasyonu için OpenAI API anahtarınızı hazırlayın. OpenAI API kullanımı ücretli olabilir.

### 1. Projeyi klonlayın ve bağımlılıkları yükleyin

```powershell
git clone https://github.com/SafakTunqa/AI-ATC.git
Set-Location AI-ATC
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 2. Ortam değişkenlerini ayarlayın

Django için yerel bir gizli anahtar üretin.

```powershell
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(48))"
```

`manage.py` ile aynı klasörde `.env` dosyası oluşturun. Komutun çıktısını `SECRET_KEY` alanına, OpenSky ve OpenAI bilgilerinizi diğer üç boş alana yazın. Bu dosyayı Git’e eklemeyin.

```dotenv
SECRET_KEY=
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
REDIS_URL=redis://127.0.0.1:6379/0
OPENSKY_CLIENT_ID=
OPENSKY_CLIENT_SECRET=
OPENAI_API_KEY=
```

### 3. Redis’i başlatın

Redis zaten `127.0.0.1:6379` adresinde çalışıyorsa bu adımı geçin. Başlatma betiği, `bin/redis/redis-server.exe` dosyasını bulursa Redis’i kendisi başlatır. Bu dosya depoya dahil değildir. Docker kullanıyorsanız Redis’i ayrı bir kapsayıcıda başlatabilirsiniz.

```powershell
docker run --rm -d --name ai-atc-redis -p 127.0.0.1:6379:6379 redis:7-alpine
```

Kapsayıcıyı durdurmak için `docker stop ai-atc-redis` komutunu çalıştırın.

### 4. Veritabanını hazırlayın ve uygulamayı açın

```powershell
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
.\start.ps1
```

Menüden **8 · TAM SİSTEMİ BAŞLAT** seçeneğini seçin. Betik Celery worker, Celery Beat ve Django geliştirme sunucusunu başlatır. [http://127.0.0.1:8000/](http://127.0.0.1:8000/) adresinde oluşturduğunuz hesapla oturum açın.

Harita açıldığı hâlde uçaklar görünmüyorsa Celery worker ve Beat pencerelerini kontrol edin. `Error: No Token` mesajı OpenSky erişim belirtecinin alınamadığını gösterir. Harita çalışıyor ancak telsiz yanıtı gelmiyorsa `OPENAI_API_KEY` değerini ve API erişiminizi kontrol edin.

## Katkı ve lisans

Katkılarınızı pull request ile gönderebilirsiniz. Büyük değişiklikleri önce bir issue açarak tartışalım.

[MIT](https://choosealicense.com/licenses/mit/)

---

</details>

AI-ATC plots live aircraft positions from the OpenSky Network on an interactive map. Select a flight to hear a simulated radio reply in Turkish based on the aircraft’s telemetry and nearby traffic. The replies are for simulation only.

## How it works

1. **Live map.** Celery Beat schedules a task that fetches aircraft positions and caches them in Redis. Django Channels streams updates to the Leaflet map over WebSockets.
2. **Nearby traffic.** When you request a radio reply, a Celery task [finds aircraft less than 15 nautical miles from the selected flight](https://github.com/SafakTunqa/AI-ATC/blob/main/core/tasks.py#L156-L186).
3. **Spoken reply.** GPT-5 nano uses the flight data and surrounding traffic to write a short reply in Turkish. The app [synthesizes speech with TTS-1](https://github.com/SafakTunqa/AI-ATC/blob/main/core/services/ai_engine.py#L97-L151) and sends the text and audio to the browser.

## Local setup on Windows

Use PowerShell with Git, Python 3.10 or later, and Redis. Live tracking requires OpenSky Network OAuth client credentials. Radio simulation requires an OpenAI API key and may incur API charges.

### 1. Clone the repository and install dependencies

```powershell
git clone https://github.com/SafakTunqa/AI-ATC.git
Set-Location AI-ATC
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 2. Configure the environment

Generate a local secret key for Django.

```powershell
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(48))"
```

Create a `.env` file next to `manage.py`. Paste the generated value into `SECRET_KEY` and fill the other three empty fields with your OpenSky and OpenAI credentials. Keep this file out of Git.

```dotenv
SECRET_KEY=
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
REDIS_URL=redis://127.0.0.1:6379/0
OPENSKY_CLIENT_ID=
OPENSKY_CLIENT_SECRET=
OPENAI_API_KEY=
```

### 3. Start Redis

Skip this step if Redis is already running on `127.0.0.1:6379`. The launcher can start Redis if it finds `bin/redis/redis-server.exe`. The repository excludes this binary. If you use Docker, you can run Redis in a local container instead.

```powershell
docker run --rm -d --name ai-atc-redis -p 127.0.0.1:6379:6379 redis:7-alpine
```

To stop the container, run `docker stop ai-atc-redis`.

### 4. Set up the database and launch the app

```powershell
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
.\start.ps1
```

Choose **8 · TAM SİSTEMİ BAŞLAT** in the launcher. It starts a Celery worker, Celery Beat, and the Django development server. Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) and sign in with the account you just created.

If the map loads without aircraft, check the Celery worker and Beat windows. `Error: No Token` means the worker could not obtain an OpenSky access token. If tracking works but you get no radio reply, check `OPENAI_API_KEY` and your API access.

## Contributing and license

Pull requests are welcome. For major changes, please open an issue first to discuss your proposal.

[MIT](https://choosealicense.com/licenses/mit/)
