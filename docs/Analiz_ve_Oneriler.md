# MIXCODDER Proje Analizi ve Öneriler

## Findings (Tespitler)

- **[.NET hedef sürüm uyumsuzluğu]**
  - Dosya: `backend/MixcodderAPI/MixcodderAPI.csproj`
  - Proje `net10.0` hedefliyor; paketler çoğunlukla 9.x ve bir RC: `EF Core 9.0.9`, `JwtBearer 9.0.9`, `NSwag.AspNetCore 14.6.1`, `Microsoft.AspNetCore.OpenApi 10.0.0-rc`.
  - `backend/MIXCODDER.sln` Visual Studio 17.5.x gösteriyor; bu sürüm .NET 10 SDK ile uyumlu olmayabilir.
  - Sonuç: Restore/build hatası ihtimali yüksek.

- **[Sert kodlanmış JWT yedek anahtar]**
  - Dosya: `backend/MixcodderAPI/Program.cs` (satır ~57)
  - `appsettings.json`/ortam değişkeni yoksa fallback gizli anahtar kullanılıyor.
  - Sonuç: Prod’da yanlışlıkla zayıf/varsayılan anahtar ile çalışma riski.

- **[Django Channels yapılandırması minimal]**
  - Dosyalar: `frontend/MIXCODDER/asgi.py`, `frontend/Uygulama/routing.py`, `frontend/Uygulama/consumers.py`, `frontend/MIXCODDER/settings.py`
  - `CHANNEL_LAYERS` tanımlı değil; basit tüketici çalışsa da grup/uzantılarda sorun çıkabilir.
  - Sonuç: İleride websocket/grup özellikleri eklenince beklenmedik runtime hataları.

- **[Gelecek tarihlere sabitlenmiş Python bağımlılıkları]**
  - Dosya: `frontend/requirements.txt`
  - Örnekler: `Django==5.2.7`, `certifi==2025.10.5`, `pytz==2025.2`
  - Sonuç: Bu sürümler ortamınızda veya aynalarda olmayabilir; `pip install` kırılabilir.

- **[Sanal ortamın repoya dahil edilmesi]**
  - Klasör: `frontend/Sanal/`
  - İçinde `Lib/site-packages` takip ediliyor.
  - Sonuç: Repo şişer, ortam/kod ayrımı kaybolur, platformlar arası sorun.

- **[Veritabanı dosyalarının repoda tutulması]**
  - Dosyalar: `backend/MixcodderAPI/MixcodderAPI.db`, `frontend/db.sqlite3`
  - Sonuç: Çevreler arası veri tutarsızlığı, gereksiz commit gürültüsü. Demo için tolere edilebilir; üretimde önerilmez.

## Neden Sorun?

- **[.NET uyumsuzluk]** SDK/TFM/paketler hizalı değilse restore/build hataları oluşur.
- **[JWT güvenliği]** Varsayılan anahtar sızarsa tüm token güvenliği çöker.
- **[Channels katmanı]** Kanal katmanı yoksa grup yayınları ve bazı uzantılar çalışmaz; runtime hataları doğabilir.
- **[Python pinleri]** Var olmayan/sunulmamış sürümlere pinlemek kurulumu kırar.
- **[Repo hijyeni]** Sanal ortam ve DB’ler VCS’de olunca büyüme ve state drift olur.

## Önerilen Düzeltmeler

- **[Backend TFM/paketleri hizalama]**
  - Seçenek A: `TargetFramework` → `net9.0` (mevcut 9.x paketlerle uyumlu).
  - Seçenek B: .NET 10 SDK kur + tüm paketleri .NET 10 uyumlu sürümlere yükselt.

- **[JWT fallback’ı kaldır]**
  - `Program.cs` içinde hardcoded yedek anahtarı kaldır.
  - Anahtarı yalnızca `appsettings.json`/`appsettings.Development.json` veya ortam değişkeninden (`Jwt:Key`) al.
  - Üretimde gizli anahtarları User Secrets/CI secret veya güvenli ortam değişkeninde yönet.

- **[Channels için bellek içi katman (dev)]**
  - `frontend/MIXCODDER/settings.py` içine ekle:
    ```python
    CHANNEL_LAYERS = {
        "default": {"BACKEND": "channels.layers.InMemoryChannelLayer"}
    }
    ```
  - Üretimde Redis backend ile değiştir.

- **[Python bağımlılıklarını rasyonelleştir]**
  - Katı pinler yerine aralık kullan: `Django>=5.0,<5.3`, `channels>=4.0,<4.4`, `pandas>=2.2,<2.4`.
  - Sadece gerçekten gerekli paketleri sabitle.

- **[Repo temizliği]**
  - `.gitignore` içine `frontend/Sanal/` ve opsiyonel `*.sqlite3` ekle.
  - VCS’den mevcut sanal ortam dosyalarını ve test DB’leri kaldırmayı değerlendir.

## Orta Vadeli İyileştirmeler

- **[Gözlemlenebilirlik]** Backend’de Serilog, health checks, (opsiyonel) OpenTelemetry.
- **[Doğrulama/Hata yönetimi]** Global exception handling + problem details; model doğrulama.
- **[Kimlik doğrulama akışı]** Refresh token, kısıtlı CORS (`WithOrigins`), güvenli token saklama stratejisi.
- **[CI/CD]** GitHub Actions ile backend ve frontend build/test.
- **[Seed/Ortama göre davranış]** `DbInitializer.Seed` yalnızca Development’ta çalışsın.

## Özellik Geliştirmeleri

- **[API sürümleme ve sözleşme]** Versiyonlu endpoint’ler; NSwag’dan tip-güvenli client üretimi.
- **[Channels gelişmiş kullanım]** Grup/oda yayını, presence; üretimde Redis channel layer.
- **[Rol ve Yetkilendirme]** Policy-based auth; frontend’de claim’lere dayalı görünürlük.
- **[Veri katmanı iyileştirmeleri]** Soft delete, optimistic concurrency, audit alanları.
- **[Ön uç deneyimi]** Modern UI bileşenleri, bildirimler, form doğrulama.

## Doğrulama Adımları (Onayla Çalıştırayım)

- **.NET**: `dotnet --info`, `dotnet restore && dotnet build` (klasör: `backend/`).
- **Django**: venv kurulum, `pip install -r requirements.txt`, `manage.py check` (klasör: `frontend/`).

