from django.urls import path
from django.contrib.auth.views import LogoutView
from . import views

urlpatterns = [
    # Ana Sayfa (Login Required)
    path('', views.index, name='index'),
    
    # Giriş / Çıkış
    path('login/', views.ATCLoginView.as_view(), name='login'),
    # Logout işlemi sonrası tekrar login sayfasına at
    path('logout/', LogoutView.as_view(next_page='login'), name='logout'),

    # API
    path('api/analyze/', views.analyze_flight, name='analyze_flight'),
]