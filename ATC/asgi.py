import os
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
import core.routing

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ATC.settings')

application = ProtocolTypeRouter({
    # HTTP istekleri (Normal site)
    "http": get_asgi_application(),
    
    # WebSocket istekleri (Canlı Radar)
    "websocket": AuthMiddlewareStack(
        URLRouter(
            core.routing.websocket_urlpatterns
        )
    ),
})