from celery import shared_task
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
import requests
import os
import time
import math
from django.core.cache import cache # Token'ı hafızada tutmak için
from .services.ai_engine import analyze_traffic_situation
from core.constants import AIRPORTS  # <-- YENİ: Havalimanı listesini buradan alıyoruz

# URL ADRESLERİ
API_URL = "https://opensky-network.org/api/states/all"
TOKEN_URL = "https://auth.opensky-network.org/auth/realms/opensky-network/protocol/openid-connect/token"

def get_opensky_token():
    """
    OpenSky'dan OAuth2 Token alır.
    Token'ı cache'e (Redis) kaydeder ki her seferinde tekrar sormasın.
    """
    # 1. Önce hafızaya bak, token var mı?
    token = cache.get('opensky_token')
    if token:
        return token

    # 2. Yoksa .env dosyasından bilgileri al
    client_id = os.getenv('OPENSKY_CLIENT_ID')
    client_secret = os.getenv('OPENSKY_CLIENT_SECRET')

    if not client_id or not client_secret:
        print("❌ HATA: .env dosyasında CLIENT_ID veya SECRET eksik!")
        return None

    # 3. Yeni Token İste
    try:
        payload = {
            'grant_type': 'client_credentials',
            'client_id': client_id,
            'client_secret': client_secret
        }
        response = requests.post(TOKEN_URL, data=payload, timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            token = data.get('access_token')
            expires_in = data.get('expires_in', 3600) # Genelde 1 saattir
            
            # Token'ı hafızaya at (Süresi bitmeden 60 sn önce yenilesin diye azalttık)
            cache.set('opensky_token', token, timeout=expires_in - 60)
            # print("🔑 Yeni OpenSky Token alındı.") # Log kirliliği yapmasın diye kapattım
            return token
        else:
            print(f"❌ Token Alma Hatası: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"🔥 Token Bağlantı Hatası: {str(e)}")
        return None

@shared_task
def update_radar():
    """
    Tanımlı (AIRPORTS) tüm havalimanlarını PARALEL tarar ve veriyi WebSocket'e basar.
    """
    channel_layer = get_channel_layer()
    token = get_opensky_token()
    if not token: return "Error: No Token"

    all_flights = []
    
    # Yardımcı Fonksiyon: Tek bir havalimanını çek ve işle
    def fetch_airport_data(code, data):
        flights = []
        try:
            bbox = data['bbox']
            headers = {'Authorization': f'Bearer {token}'}
            params = {'lamin': bbox[0], 'lomin': bbox[1], 'lamax': bbox[2], 'lomax': bbox[3]}
            
            response = requests.get(API_URL, headers=headers, params=params, timeout=5)
            
            if response.status_code == 200:
                json_data = response.json()
                states = json_data.get('states', [])
                server_time = json_data.get('time', time.time())
                
                if not states: return []

                for s in states:
                    if s[5] is None or s[6] is None: continue
                    
                    # Filtreler
                    if s[8]: continue # On ground
                    if (s[7] or 0) < 50 and (s[9] or 0) < 40: continue # Landing
                    if (server_time - s[4]) > 15: continue # Stale data
                    
                    flights.append({
                        "callsign": s[1].strip() if s[1] else "N/A",
                        "lat": s[6],
                        "lon": s[5],
                        "heading": s[10] or 0,
                        "altitude": int((s[7] or 0) * 3.28084),
                        "speed": int((s[9] or 0) * 1.94384),
                        "vertical_rate": s[11] or 0, # <-- YENİ: Tırmanma/Alçalma hızı (m/s)
                        "icao": s[0],
                        "airport": code
                    })
            elif response.status_code == 401:
                print("⚠️ Token Expired during fetch")
                cache.delete('opensky_token')
            else:
                print(f"❌ API Hatası ({code}): {response.status_code}")
                
        except Exception as e:
            print(f"🔥 Hata ({code}): {str(e)}")
            
        return flights

    # PARALEL ÇALIŞTIRMA (ThreadPool)
    from concurrent.futures import ThreadPoolExecutor
    
    with ThreadPoolExecutor(max_workers=5) as executor:
        # Dictionary item'larını listeye çevirip map'liyoruz
        futures = [executor.submit(fetch_airport_data, code, data) for code, data in AIRPORTS.items()]
        
        for future in futures:
            result = future.result() # Sonuçları bekle
            if result:
                all_flights.extend(result)

    # SONUÇLARI GÖNDER
    if all_flights:
        # A) KULLANICIYA GÖNDER
        async_to_sync(channel_layer.group_send)(
            "radar_group",
            { "type": "radar_message", "data": all_flights }
        )
        # B) CACHE'E KAYDET (AI Kullanabilsin Diye) - 30 saniye sakla
        cache.set("global_traffic", all_flights, timeout=30)
        
        return f"OK: {len(all_flights)} aircraft across {len(AIRPORTS)} airports."
    else:
        return "OK: No aircraft found."

def calculate_distance(lat1, lon1, lat2, lon2):
    """
    İki nokta arasındaki mesafeyi (Deniz Mili - NM) hesaplar (Haversine Formülü).
    """
    R = 3440.065 # Dünya yarıçapı (NM cinsinden)
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat / 2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

# --- AI Task ---
@shared_task
def process_atc_request(callsign, telemetry_info, airport_code="LTFM"): 
    try:
        print(f"🧠 AI İŞLEMİ BAŞLADI: {callsign} ({airport_code})")
        
        # 1. ORTAM BİLGİSİNİ AL (Context Awareness)
        all_traffic = cache.get("global_traffic", [])
        
        # Hedef uçağı bul
        target_plane = next((p for p in all_traffic if p['callsign'] == callsign), None)
        
        nearby_traffic = []
        if target_plane:
            my_lat = target_plane['lat']
            my_lon = target_plane['lon']
            
            # Diğer uçakları tarayıp yakın olanları seç (Örn: 15 mil)
            for plane in all_traffic:
                if plane['callsign'] == callsign: continue # Kendisi hariç
                
                dist = calculate_distance(my_lat, my_lon, plane['lat'], plane['lon'])
                
                # Sadece 15 mil içindekiler ve 3000ft dikey fark olanlar (Kabaca)
                if dist < 15.0:
                    plane['distance_nm'] = dist
                    nearby_traffic.append(plane)
        
        # 2. AI Motorunu Çağır (Context ile birlikte)
        result = analyze_traffic_situation(callsign, telemetry_info, airport_code, nearby_traffic)
        
        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            "radar_group", 
            { "type": "send_ai_response", "message": result }
        )
        return f"AI Success: {callsign}"
    except Exception as e:
        # HATA DURUMUNDA DA FRONTEND'E BİLGİ VER (Yoksa buton takılı kalır)
        error_response = {"text": f"SİSTEM HATASI: {str(e)}", "audio": None}
        
        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            "radar_group", 
            { "type": "send_ai_response", "message": error_response }
        )
        return f"AI Error: {str(e)}"