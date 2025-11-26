from .views import api_istegi_yap # views.py dosyamızdaki API fonksiyonunu import ediyoruz

def initial_notification(request):
    """
    Her sayfa yüklenirken çalışır ve API'den ilk bildirimi çeker.
    """
    # API'den bildirim verisini çekelim.
    # notify=False diyoruz ki, bildirim alınamazsa ekranda hata mesajı çıkmasın.
    data = api_istegi_yap(request, "Notification", notify=False) or {}
    
    message = None
    if isinstance(data, dict):
        message = data.get('message')
    elif isinstance(data, list) and data:
        # API bazen [ {"text": "mesaj"} ] gibi bir liste dönebilir
        message = data[0].get('text') or data[0] if isinstance(data[0], str) else None

    # Bu veriyi tüm şablonların (template) kullanımına açıyoruz.
    return {
        'initial_notification_message': message
    }