import json
from channels.generic.websocket import AsyncWebsocketConsumer

class RadarConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        # 1. GÜVENLİK KONTROLÜ (Kimliksiz Girişi Reddet)
        user = self.scope.get('user')
        if not user or not user.is_authenticated:
            print(f"⛔ YETKİSİZ ERİŞİM DENEMESİ: {self.channel_name}")
            await self.close()
            return

        # 2. Kullanıcıyı "radar_group" grubuna ekle
        await self.channel_layer.group_add(
            "radar_group",
            self.channel_name
        )
        await self.accept()
        print(f"📡 İstemci Bağlandı ({user}): {self.channel_name}")

    async def disconnect(self, close_code):
        # 2. Çıkınca gruptan at
        await self.channel_layer.group_discard(
            "radar_group",
            self.channel_name
        )
        print("İstemci Ayrıldı.")

    # --- MEVCUT RADAR HANDLER (Dokunmadık) ---
    async def radar_message(self, event):
        """
        Radar güncelleme task'ından gelen veriyi Frontend'e iletir.
        """
        data = event['data']
        # Radar verisi saf array olarak gider (Eski yapıyı bozmamak için)
        await self.send(text_data=json.dumps(data))

    # --- YENİ EKLENEN AI HANDLER (Tasks.py burayı tetikler) ---
    async def send_ai_response(self, event):
        """
        AI Task'ından gelen cevabı Frontend'e özel bir formatta iletir.
        """
        ai_content = event['message']
        
        # Frontend'in bunu radar verisinden ayırt etmesi için paketliyoruz
        response_data = {
            "type": "ai_response", # Frontend'de 'if type == ai_response' diyeceğiz
            "payload": ai_content  # İçinde text ve audio var
        }
        
        await self.send(text_data=json.dumps(response_data))