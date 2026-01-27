from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    # Frontend bu adrese bağlanacak: ws://127.0.0.1:8000/ws/radar/
    re_path(r'ws/radar/$', consumers.RadarConsumer.as_asgi()),
]