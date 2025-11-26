# Uygulama/consumers.py

import json
from channels.generic.websocket import AsyncWebsocketConsumer

class ChatConsumer(AsyncWebsocketConsumer):
    # Bir kullanıcı sohbete bağlandığında bu fonksiyon çalışır
    async def connect(self):
        await self.accept() # Bağlantı isteğini kabul et

    # Bir kullanıcı sohbetten ayrıldığında bu fonksiyon çalışır
    async def disconnect(self, close_code):
        pass # Şimdilik bir şey yapmaya gerek yok

    # Kullanıcıdan bir mesaj geldiğinde bu fonksiyon çalışır
    async def receive(self, text_data):
        # Gelen mesajı al
        text_data_json = json.loads(text_data)
        message = text_data_json['message']

        # Şimdilik basit bir cevap oluştur
        response_message = f"Yapay zeka dedi ki: '{message}' kelimesini anladım."

        # Cevabı aynı kullanıcıya geri gönder
        await self.send(text_data=json.dumps({
            'message': response_message
        }))