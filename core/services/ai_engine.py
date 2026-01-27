import os
import json
import base64
import requests
from dotenv import load_dotenv
from core.constants import AIRPORTS # <-- YENİ: Havalimanı veritabanını aldık

load_dotenv()

API_KEY = os.getenv("OPENAI_API_KEY")

def analyze_traffic_situation(callsign, telemetry, airport_code="LTFM", nearby_traffic=[]): # <-- YENİ PARAMETRE
    """
    AI-ATC Motoru: Uçağın verilerini, çevresindeki trafiği ve bulunduğu havalimanını analiz eder.
    """
    if not API_KEY:
        return {"text": "HATA: API Key yok.", "audio": None}

    # --- 0. GÜVENLİK VE SANITIZATION ---
    # Basit bir temizlik: Sadece harf, rakam ve tire izin ver.
    safe_callsign = "".join(c for c in callsign if c.isalnum() or c in "-_").upper()
    if not safe_callsign: safe_callsign = "BILINMEYEN"

    # --- 1. DİNAMİK HAVALİMANI BİLGİSİ ---
    airport_info = AIRPORTS.get(airport_code, AIRPORTS["LTFM"])
    airport_name = airport_info['name']
    tower_coords = airport_info['tower']
    tower_location_str = f"{tower_coords[0]} Kuzey, {tower_coords[1]} Doğu"

    # --- 1.5 UÇUŞ FAZI TESPİTİ (YENİ) ---
    # Telemetri artık bir sözlük (dictionary) olarak geliyor
    speed = telemetry.get('speed', 0) if isinstance(telemetry, dict) else 0
    altitude = telemetry.get('altitude', 0) if isinstance(telemetry, dict) else 0
    vertical_rate = telemetry.get('vertical_rate', 0) if isinstance(telemetry, dict) else 0 # m/s cinsinden olabilir, kontrol et
    heading = telemetry.get('heading', 0) if isinstance(telemetry, dict) else 0

    # Vertical Rate m/s geliyor olabilir, fpm'e çevirelim (yaklaşık 1 m/s = 196 fpm)
    # Eğer OpenSky m/s veriyorsa:
    v_rate_fpm = vertical_rate * 196.85 

    flight_phase = "SEYİR (CRUISE)" # Varsayılan
    phase_instruction = "Rotasına devam etsin, trafik bilgisi ver."

    if altitude < 200 and speed < 50:
        flight_phase = "YER (GROUND/TAXI)"
        phase_instruction = "Uçak yerde veya takside. Pist başına taksi izni ver veya beklemesini söyle."
    elif v_rate_fpm > 500 and altitude < 5000:
        flight_phase = "KALKIŞ / TIRMANMA (TAKEOFF/CLIMB)"
        phase_instruction = "Uçak tırmanıyor. 'Departure' frekansına yönlendir veya tırmanışa devam ettir."
    elif v_rate_fpm < -500 and altitude < 8000:
        flight_phase = "ALÇALMA (DESCENT)"
        phase_instruction = "Uçak alçalıyor. İniş sırasına al veya alçalma serbest de."
    elif altitude < 2500 and v_rate_fpm < -100:
        flight_phase = "SON YAKLAŞMA (FINAL APPROACH)"
        phase_instruction = "Uçak son yaklaşmada! Eğer pist müsaitse 'Rüzgar ... İniş Serbest' (Cleared to land) de. Değilse 'Pas Geç' (Go around) de."

    # --- 2. TRAFİK ÖZETİ HAZIRLA ---
    nearby_str = "Hava sahası temiz."
    if nearby_traffic:
        traffic_lines = []
        for t in nearby_traffic:
            # Kendisi hariç diğerleri
            if t['callsign'] == safe_callsign: continue
            dist_desc = f"{t['distance_nm']:.1f} mil ötede"
            traffic_lines.append(f"- {t['callsign']} (İrtifa: {t['altitude']}ft, Hız: {t['speed']}kts, Konum: {dist_desc})")
        
        if traffic_lines:
            nearby_str = "\n".join(traffic_lines)

    # --- 3. DETAYLI PROMPT HAZIRLIĞI ---
    full_prompt = (
        f"Sen {airport_name} Kule Kontrolörüsün. "
        f"Görevin: Pilotlara anlık, hayati, güvenli ve profesyonel talimat vermek.\n\n"
        
        f"MEVCUT DURUM RAPORU:\n"
        f"---------------------\n"
        f"📍 SENİN KONUMUN (Kule): {tower_location_str}\n"
        f"✈️ HEDEF UÇAK: {safe_callsign}\n"
        f"📊 TELEMETRİ: Hız: {speed}kts, İrtifa: {altitude}ft, Varyo: {int(v_rate_fpm)}fpm, Baş: {heading}\n"
        f"🛑 TESPİT EDİLEN UÇUŞ FAZI: {flight_phase}\n"
        f"⚠️ ÇEVREDEKİ DİĞER TRAFİKLER (Menzil İçindekiler):\n{nearby_str}\n"
        f"---------------------\n\n"
        
        f"🧠 ÖZEL TALİMATLAR ({flight_phase}):\n"
        f"BU FAZ İÇİN YAPMAN GEREKEN: {phase_instruction}\n\n"

        f"🧠 GENEL KURALLAR:\n"
        f"1. AYIRMA (SEPARATION): Trafik varsa yönlendir.\n"
        f"2. KISA VE NET OL: Telsiz disiplinine uy.\n"
        f"3. TÜRKÇE KONUŞ: Askeri ve havacılık terimleri kullan.\n"
        
        f"📢 KONUŞMA FORMATI:\n"
        f"- Çağrı Adı ile başla (Örn: '{safe_callsign}, ...')\n"
        f"- SADECE PİLOTA SÖYLEYECEĞİN CÜMLEYİ YAZ. Yorum yapma."
    )

    # --- 4. İSTEK GÖNDERME (SAF REQUEST) ---
    # Kullanıcı isteği üzerine 'gpt-5-nano' kullanılıyor.
    # UYARI: Sıcaklık ve Token parametreleri bu modelde çalışmıyor (User feedback)
    payload = {
        "model": "gpt-5-nano", 
        "messages": [
            {
                "role": "user", 
                "content": full_prompt
            }
        ]
    }
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {API_KEY}"
    }

    text_response = ""

    try:
        response = requests.post("https://api.openai.com/v1/chat/completions", headers=headers, json=payload, timeout=60)
        
        if response.status_code == 200:
            data = response.json()
            text_response = data['choices'][0]['message']['content']
        else:
            try:
                err = response.json()
                text_response = f"KULE HATASI: {err.get('error', {}).get('message')}"
            except:
                text_response = f"KULE HATASI: Kod {response.status_code}"

    except Exception as e:
        text_response = f"SİSTEM HATASI: {str(e)}"

    # --- 5. SES ÜRETİMİ (TTS) ---
    audio_base64 = None
    if "HATA" not in text_response:
        try:
            tts_payload = {
                "model": "tts-1",
                "voice": "onyx", 
                "input": text_response
            }
            tts_res = requests.post("https://api.openai.com/v1/audio/speech", headers=headers, json=tts_payload, timeout=30)
            
            if tts_res.status_code == 200:
                audio_base64 = base64.b64encode(tts_res.content).decode('utf-8')
        except:
            pass 
            
    return {
        "text": text_response,
        "audio": audio_base64
    }