# Uygulama/routing.py

from django.urls import re_path
from . import consumers

# Bu, ws:// ile başlayan anlık bağlantı adreslerini tanımlar
websocket_urlpatterns = [
    # Eğer tarayıcı 'ws://.../ws/chat/' adresine bağlanmaya çalışırsa,
    # ChatConsumer'ı devreye sok.
    re_path(r'ws/chat/$', consumers.ChatConsumer.as_asgi()),
]