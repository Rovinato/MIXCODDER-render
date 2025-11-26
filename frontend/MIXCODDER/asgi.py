import os
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
import Uygulama.routing # DİKKAT: Buraya kendi uygulama adını yaz

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'MIXCODDER.settings')

application = ProtocolTypeRouter({
    # Normal sayfa istekleri (HTTP) için Django'nun standart view'larını kullan
    "http": get_asgi_application(),

    # Anlık sohbet istekleri (WebSocket) geldiğinde ise bizim belirlediğimiz rotaları kullan
    "websocket": URLRouter(
        Uygulama.routing.websocket_urlpatterns
    ),
})