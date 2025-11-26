# Geliştirici Kurulum Rehberi

Bu doküman, repoyu ilk kez çeken ekip arkadaşlarının backend ve frontend’i sorunsuz biçimde ayağa kaldırması, veritabanını oluşturması ve örnek veriyi yüklemesi için gereken adımları içerir.

## Önkoşullar

- .NET SDK (9 veya 10) kurulu
- Python 3.10+ kurulu
- Git
- Django Channels kurulu
- Django Kurulu

## Backend (ASP.NET Core + EF Core)

- **Dizin**: `backend/MixcodderAPI/`
- **Bağlantı dizesi**: `appsettings.json` → `ConnectionStrings:DefaultConnection = Data Source=MixcodderAPI.db`

### Adımlar

```powershell
# 1) Gerekirse EF aracı (opsiyonel)
dotnet tool install --global dotnet-ef

# 2) Migration’ları veritabanına uygula
cd backend/MixcodderAPI
dotnet ef database update

# 3) Uygulamayı başlat (Development’ta seed çalışır)
dotnet run
# Swagger: http://localhost:5103/swagger
```

Notlar:
- Seed işlemi sadece Development ortamında çalışır ve örnek kayıtları ekler.
- Üretimde SQLite yerine SQL Server/PostgreSQL kullanmanız önerilir. Sağlayıcıyı `Program.cs` içinde `UseSqlServer`/`UseNpgsql` olarak değiştirin, bağlantı dizesini `appsettings.Production.json` veya ortam değişkeninden verin.

## Frontend (Django + Channels)

- **Dizin**: `frontend/`

### Adımlar

```powershell
# 1) Sanal ortam ve bağımlılıklar
cd frontend
python -m venv Sanal
.\Sanal\Scripts\activate
pip install -r requirements.txt

# 2) Django migration’larını uygula
.\Sanal\Scripts\python.exe manage.py migrate

# (Opsiyonel) 3) Örnek veri/hesap yükle (fixture veya süper kullanıcı)
# .\Sanal\Scripts\python.exe manage.py loaddata fixtures\seed.json
# .\Sanal\Scripts\python.exe manage.py createsuperuser

# 4) Geliştirme sunucusunu çalıştır
.\Sanal\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

Notlar:
- Geliştirmede `CHANNEL_LAYERS` InMemory olarak ayarlı; Redis gerektirmez.
- Üretimde Redis channel layer kullanımı önerilir (`channels_redis`).

## Sık Karşılaşılan Sorular

- DB dosyasını commit etmeli miyiz?
  - Hayır. Şema değişiklikleri EF Migrations (backend) ve Django migrations (frontend) ile paylaşılır. DB dosyası `.gitignore`’dadır.
- Seed ne zaman çalışır?
  - Sadece Development ortamında. Üretimde seed ayrı script/ops ile yönetilmelidir.
- CORS hataları olursa?
  - Backend’te `Program.cs` içindeki CORS politikasını `WithOrigins(["http://127.0.0.1:8000","http://localhost:8000"])` ile sınırlandırın.

## Hızlı Özet

- Backend: `dotnet ef database update` → `dotnet run`
- Frontend: venv + `pip install -r requirements.txt` → `manage.py migrate` → `runserver`
