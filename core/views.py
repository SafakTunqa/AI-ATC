from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import reverse_lazy
from django.views.decorators.csrf import ensure_csrf_cookie
import json
from .tasks import process_atc_request 

# --- GİRİŞ / ÇIKIŞ İŞLEMLERİ ---
class ATCLoginView(LoginView):
    template_name = 'login.html'
    redirect_authenticated_user = True
    
    def get_success_url(self):
        return reverse_lazy('index')

# --- ANA SAYFA (Koruma Altında) ---
@login_required(login_url='/login/')
@ensure_csrf_cookie 
def index(request):
    """
    Sadece giriş yapmış personel görebilir.
    """
    return render(request, 'index.html', {
        'user': request.user
    })

# --- API (Koruma Altında) ---
@login_required(login_url='/login/') # Eğer giriş yapmamışsa 302 Login'e atar
def analyze_flight(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            
            # 1. Çağrı Adını Al
            callsign = data.get('callsign', 'Bilinmeyen')
            
            # 2. Telemetri Bilgisini Hazırla (Artık Sözlük Gönderiyoruz)
            telemetry_info = data # Tüm veriyi gönder (hız, irtifa, vertical_rate, heading)
            
            # 3. HAVALİMANI KODUNU AL
            airport_code = data.get('airport', 'LTFM')

            # 4. Celery Görevini Başlat
            process_atc_request.delay(callsign, telemetry_info, airport_code)
            
            return JsonResponse({
                'success': True, 
                'status': 'queued',
                'message': f'İstek alındı. Havalimanı: {airport_code}' 
            })
            
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    
    return JsonResponse({'success': False, 'error': 'Sadece POST isteği atılabilir.'})