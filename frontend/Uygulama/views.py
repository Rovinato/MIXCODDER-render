from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import JsonResponse,HttpResponse
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
# GÜNCELLEME: timezone'u import ediyoruz
from datetime import datetime, timezone
from collections import defaultdict
import requests, json
import pandas as pd 

# =========================
# Güvenli mesaj helper'ları (DB yokken patlamasın)
# =========================
def safe_message(request, level: str, text: str):
    """
    messages.* çağrılarını DB/Session ayarsızlığında bile sessizce yut.
    level: 'info' | 'success' | 'error' | 'warning'
    """
    try:
        fn = {
            "info": messages.info,
            "success": messages.success,
            "error": messages.error,
            "warning": messages.warning,
        }.get(level, messages.info)
        fn(request, text)
    except Exception:
        # settings.DATABASES yoksa / cookie storage ayarsızsa buraya düşer
        pass

def clear_messages(request):
    """Login öncesi ekranda eski mesaj kalmasın; DB yoksa sessiz geç."""
    try:
        storage = messages.get_messages(request)
        for _ in storage:
            pass
        storage.used = True
    except Exception:
        pass


# =========================
# API AYARLARI
# =========================
API_BASE_URL = "http://localhost:5103/api/"  # ASP.NET Core

def _get_token(request) -> str | None:
    """Session veya cookie’den token al."""
    return (
        request.session.get("auth_token")
        or request.COOKIES.get("auth_token")
        or request.headers.get("X-Auth-Token")
    )

def api_istegi_yap(request, endpoint, method='get', data=None, params=None, *, notify=True):
    """
    Tüm backend çağrıları için ortak helper.
    Varsa Authorization: Bearer <token> header’ını ekler.
    """
    url = f"{API_BASE_URL}{endpoint.lstrip('/')}"
    headers = {"accept": "application/json"}
    token = _get_token(request)
    if token:
        headers["Authorization"] = f"Bearer {token}"

    try:
        if method.lower() == 'get':
            r = requests.get(url, headers=headers, params=params, timeout=8)
        elif method.lower() == 'post':
            r = requests.post(url, headers=headers, json=data, timeout=8)
        else:
            raise ValueError("Desteklenmeyen method")
        r.raise_for_status()
        return r.json() if r.content else {}
    except requests.exceptions.HTTPError:
        print(f"[API HTTP] {r.status_code} {url} -> {r.text}")
        if notify:
            if r.status_code == 401:
                safe_message(request, "error", "Oturumunuz sona ermiş. Lütfen tekrar giriş yapın.")
            else:
                safe_message(request, "error", f"API Hatası ({r.status_code})")
        return {}
    except requests.exceptions.RequestException as err:
        print(f"[API BAĞLANTI] {url} -> {err}")
        if notify:
            safe_message(request, "error", "API sunucusuna bağlanılamadı.")
        return {}


# =========================
# Yardımcılar
# =========================
def num(x, default=0):
    try:
        n = float(x)
        return n if n == n else default  # NaN kontrol
    except Exception:
        return default

def tr_lira(n):
    try:
        return f"{n:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except Exception:
        return "0,00"

# GÜNCELLENMİŞ FONKSİYON: offset-naive ve offset-aware tarih hatasını çözer.
def _normalize_date(s):
    """
    Tarih string'ini timezone-aware bir datetime objesine dönüştürür.
    Eğer gelen tarihte timezone yoksa, varsayılan olarak UTC kabul eder.
    """
    if not s:
        return None
    try:
        dt = datetime.fromisoformat(str(s).replace("Z", "+00:00"))
        if dt.tzinfo is None:
            return dt.replace(tzinfo=timezone.utc)
        return dt
    except (ValueError, TypeError):
        return None


# =========================
# AUTH: JS'ten token yazdırmak istersen
# =========================
@require_POST
@csrf_exempt
def auth_set_token(request):
    """
    (Opsiyonel) Frontend JS login akışında, token’ı
    Django session’a yazmak için kullanılabilir.
    """
    try:
        data = json.loads(request.body or "{}")
    except Exception:
        data = {}

    token = data.get("token")
    if not token:
        return JsonResponse({"ok": False, "error": "token missing"}, status=400)

    request.session["auth_token"] = token
    request.session["username"] = (
        data.get("kullaniciAdi") or data.get("username") or data.get("email") or ""
    )
    request.session["email"] = data.get("email") or ""
    return JsonResponse({"ok": True})


# =========================
# GİRİŞ / ÇIKIŞ
# =========================
def giris(request):
    clear_messages(request)
    if request.method == "POST":
        email = (request.POST.get("username") or "").strip()
        password = request.POST.get("password") or ""
        if not email or not password:
            safe_message(request, "error", "E-posta ve şifre zorunludur.")
            return render(request, "giris.html")

        try:
            r = requests.post(
                f"{API_BASE_URL}Auth/login",
                json={"Email": email, "Password": password},
                headers={"accept": "application/json", "Content-Type": "application/json"},
                timeout=8
            )
            if r.status_code != 200:
                print(f"[Auth/login] {r.status_code} {r.text}")
                safe_message(request, "error", "Giriş başarısız. Bilgilerinizi kontrol edin.")
                return render(request, "giris.html")

            data = r.json()
            token = data.get("token")
            if not token:
                safe_message(request, "error", "Giriş başarısız. Sunucu yanıtı geçersiz.")
                return render(request, "giris.html")

            request.session["auth_token"] = token
            request.session["username"] = data.get("kullaniciAdi") or data.get("email") or email
            request.session["email"] = data.get("email") or email
            resp = redirect("ana_sayfa")
            resp.set_cookie("auth_token", token, samesite="Lax", max_age=60 * 60 * 12)
            safe_message(request, "success", f"Hoş geldin, {request.session.get('username','')}!")
            return resp
        except requests.RequestException as e:
            print(f"[Auth/login] bağlantı hatası: {e}")
            safe_message(request, "error", "API sunucusuna bağlanılamadı.")
            return render(request, "giris.html")
    return render(request, "giris.html")


def cikis(request):
    for k in list(request.session.keys()):
        del request.session[k]
    response = redirect("giris")
    response.delete_cookie("auth_token")
    safe_message(request, "success", "Başarıyla çıkış yaptınız.")
    return response


# =========================
# SAYFALAR
# =========================
def ana_sayfa(request):
    token = _get_token(request)
    if not token:
        safe_message(request, "error", "Bu sayfayı görüntülemek için lütfen giriş yapın.")
        return redirect("giris")

    # 1) Önce hazır özet endpoint’ini dene (A yolu)
    ozet = api_istegi_yap(request, "Istatistik/ozet", notify=False) or {}
    toplam_urun   = num(ozet.get("toplamUrun"))
    aylik_ciro    = num(ozet.get("toplamSatisCirosu"))
    toplam_maliyet= num(ozet.get("toplamMaliyet"))
    stok_hareket  = num(ozet.get("stokHareketleri"))

    # 2) Eğer özet endpoint’inden sağlıklı veri gelmediyse eskisi gibi hesapla (fallback)
    if not toplam_urun and not aylik_ciro and not stok_hareket:
        parcalar   = api_istegi_yap(request, "Parca",   notify=True) or []
        musteriler = api_istegi_yap(request, "Musteri", notify=True) or []
        satislar   = api_istegi_yap(request, "Satis",   notify=True) or []

        toplam_urun = len(parcalar) if isinstance(parcalar, list) else 0
        stok_hareket = sum(num(p.get("stokAdedi")) for p in parcalar)  # eskide "toplam_satis_sayisi" diye gösteriyordun
        toplam_musteri = len(musteriler) if isinstance(musteriler, list) else 0

        now = datetime.now()
        aylik_ciro = 0.0
        for s in satislar if isinstance(satislar, list) else []:
            t = _normalize_date(s.get("tarih") or s.get("olusturmaTarihi"))
            if t and t.year == now.year and t.month == now.month:
                adet  = num(s.get("adet"), 1)
                birim = num(s.get("birimFiyat") or s.get("fiyat"))
                aylik_ciro += num(s.get("toplamFiyat"), adet * birim)
    else:
        # Özetten geldiyse müşteriyi ayrıca çekmek istersen burada çekebilirsin (opsiyonel)
        musteriler = api_istegi_yap(request, "Musteri", notify=False) or []
        toplam_musteri = len(musteriler) if isinstance(musteriler, list) else 0

    context = {
        "auth_token_for_js": token,
        # kartlar:
        "toplam_urun_sayisi": int(toplam_urun or 0),
        "toplam_satis_sayisi": int(stok_hareket or 0),     # istersen adını "stokHareketleri" diye de gösterebilirsin
        "aylik_satis_geliri":  float(aylik_ciro or 0.0),
        "toplam_kullanici_sayisi": int(toplam_musteri or 0),
        # (opsiyonel) maliyet de göstereceksen template’e kart ekleyebilirsin:
        "toplam_maliyet": float(toplam_maliyet or 0.0),
    }
    return render(request, "ana_sayfa.html", context)


TR_MONTH_NAMES = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran",
                  "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]


def istatistik(request):
    musteriler = api_istegi_yap(request, "Musteri", notify=True) or []
    parcalar   = api_istegi_yap(request, "Parca",   notify=True) or []
    satislar   = api_istegi_yap(request, "Satis",   notify=True) or []

    context = {
        "toplam_musteri_sayisi": len(musteriler),
        "toplam_parca_sayisi": len(parcalar),
        "toplam_satis_geliri": sum(num(s.get("toplamFiyat")) for s in satislar),
        "kritik_stoklar": [p for p in parcalar if num(p.get("stokAdedi")) <= num(p.get("minimumStokSeviyesi", 0))],
    }
    return render(request, "istatistik.html", context)


def istatistik_detay(request):
    satislar = api_istegi_yap(request, "Satis", notify=True) or []
    parcalar = api_istegi_yap(request, "Parca", notify=True) or []
    musteriler = api_istegi_yap(request, "Musteri", notify=False) or []

    if not isinstance(satislar, list):
        satislar = []
    if not isinstance(parcalar, list):
        parcalar = []
    if not isinstance(musteriler, list):
        musteriler = []

    monthly_map = {}
    unknown_total = 0.0
    product_revenue = defaultdict(float)
    category_stock = defaultdict(float)
    category_distribution = defaultdict(int)

    for satis in satislar:
        tutar = num(satis.get("toplamFiyat")
                    or satis.get("toplamFiyatTL")
                    or satis.get("tutar")
                    or satis.get("fiyat"))
        tarih = _normalize_date(satis.get("tarih") or satis.get("olusturmaTarihi"))

        if tarih:
            key = (tarih.year, tarih.month)
            monthly_map[key] = monthly_map.get(key, 0.0) + tutar
        else:
            unknown_total += tutar

        parca_bilgi = satis.get("parca")
        if isinstance(parca_bilgi, dict):
            urun_adi = parca_bilgi.get("ad") or parca_bilgi.get("isim") or parca_bilgi.get("parcaAd")
        else:
            urun_adi = satis.get("parcaAd") or satis.get("urunAd")
        product_revenue[urun_adi or "Bilinmeyen Ürün"] += tutar

    toplam_stok = 0
    for parca in parcalar:
        kategori = None
        kategori_bilgi = parca.get("kategori")
        if isinstance(kategori_bilgi, dict):
            kategori = kategori_bilgi.get("ad") or kategori_bilgi.get("isim")
        elif isinstance(kategori_bilgi, str):
            kategori = kategori_bilgi
        kategori = (kategori or parca.get("kategoriAd") or parca.get("kategoriIsmi") or "Kategori Yok").strip() or "Kategori Yok"

        stok_adedi = num(parca.get("stokAdedi") or parca.get("stok") or parca.get("adet"))
        category_stock[kategori] += stok_adedi
        toplam_stok += stok_adedi
        category_distribution[kategori] += 1

    monthly_sorted = sorted(monthly_map.items(), key=lambda x: x[0])
    monthly_labels = [f"{TR_MONTH_NAMES[m-1]} {y}" for (y, m), _ in monthly_sorted]
    monthly_values = [round(total, 2) for _, total in monthly_sorted]
    if unknown_total:
        monthly_labels.append("Tarihsiz")
        monthly_values.append(round(unknown_total, 2))
    if not monthly_labels:
        monthly_labels = ["Veri Yok"]
        monthly_values = [0]

    stock_sorted = sorted(category_stock.items(), key=lambda x: x[1], reverse=True)
    stock_labels = [label for label, _ in stock_sorted[:8]] or ["Veri Yok"]
    stock_values = [round(value, 2) for _, value in stock_sorted[:8]] or [0]

    product_sorted = sorted(product_revenue.items(), key=lambda x: x[1], reverse=True)
    top_products = product_sorted[:5]
    diger_toplam = sum(v for _, v in product_sorted[5:])
    if diger_toplam:
        top_products.append(("Diğer", diger_toplam))
    product_labels = [label for label, _ in top_products] or ["Veri Yok"]
    product_values = [round(value, 2) for _, value in top_products] or [0]

    category_dist_sorted = sorted(category_distribution.items(), key=lambda x: x[1], reverse=True)
    category_dist_labels = [label for label, _ in category_dist_sorted[:6]] or ["Veri Yok"]
    category_dist_values = [int(value) for _, value in category_dist_sorted[:6]] or [0]

    toplam_ciro = round(sum(monthly_values), 2)
    siparis_sayisi = len(satislar)
    ortalama_siparis = round(toplam_ciro / siparis_sayisi, 2) if siparis_sayisi else 0

    context = {
        "auth_token_for_js": _get_token(request),
        "monthly_sales_labels": monthly_labels,
        "monthly_sales_values": monthly_values,
        "stock_category_labels": stock_labels,
        "stock_category_values": stock_values,
        "product_revenue_labels": product_labels,
        "product_revenue_values": product_values,
        "category_distribution_labels": category_dist_labels,
        "category_distribution_values": category_dist_values,
        "generated_at": datetime.now().strftime("%d.%m.%Y %H:%M"),
        "summary_cards": {
            "toplam_ciro": toplam_ciro,
            "siparis_sayisi": siparis_sayisi,
            "ortalama_siparis": ortalama_siparis,
            "musteri_sayisi": len(musteriler),
            "toplam_stok": int(toplam_stok),
        }
    }
    return render(request, "istatistik_detay.html", context)


# GÜNCELLENMİŞ FONKSİYON: TypeError hatasını ve None tarihlerini güvenli bir şekilde ele alır.
def stok_hareketleri(request):
    hareketler = []
    
    satislar = api_istegi_yap(request, "Satis", notify=True) or []
    if isinstance(satislar, list):
        for s in satislar:
            hareketler.append({
                "tarih": _normalize_date(s.get("tarih") or s.get("olusturmaTarihi")),
                "urun_adi": (s.get("parca", {}) or {}).get("ad") if isinstance(s.get("parca"), dict) else (s.get("parcaAd") or "-"),
                "adet": int(num(s.get("adet") or s.get("miktar"))),
                "tip": "Cikis",
            })

    parcalar = api_istegi_yap(request, "Parca", notify=True) or []
    if isinstance(parcalar, list):
        for p in parcalar:
            stok = int(num(p.get("stokAdedi") or p.get("stok")))
            if stok <= 0:
                continue
            tarih = _normalize_date(p.get("eklenmeTarihi") or p.get("createdAt") or p.get("olusturmaTarihi"))
            hareketler.append({
                "tarih": tarih,
                "urun_adi": p.get("ad") or p.get("isim") or "-",
                "adet": stok,
                "tip": "Giris",
            })

    hareketler_tarihli = [h for h in hareketler if h.get("tarih")]
    hareketler_tarihsiz = [h for h in hareketler if not h.get("tarih")]
    
    hareketler_tarihli.sort(key=lambda x: x["tarih"], reverse=True)
    
    son_hareketler = (hareketler_tarihli + hareketler_tarihsiz)[:20]

    context = {"hareketler": son_hareketler}
    return render(request, "stok_hareketleri.html", context)


def stok_hareket_kayitlari_export(request):
    """
    API'den hareket kayıtlarını (ActionLog) çeker ve bir Excel dosyası olarak dışa aktarır.
    (Hatalı/eksik tarih verisine karşı daha dayanıklı hale getirildi.)
    """
    loglar = api_istegi_yap(request, "ActionLog", notify=False) or []

    if not loglar:
        safe_message(request, "warning", "Dışa aktarılacak bir kayıt bulunamadı.")
        return redirect("hareket_kayitlari")

    
    loglar_tarihli = []
    loglar_tarihsiz = []
    for log in loglar:
      
        log['normalized_date'] = _normalize_date(log.get("tarih"))
        if log['normalized_date']:
            loglar_tarihli.append(log)
        else:
            loglar_tarihsiz.append(log)

   
    loglar_tarihli.sort(key=lambda x: x['normalized_date'], reverse=True)

  
    tum_loglar = loglar_tarihli + loglar_tarihsiz

   
    veri_listesi = []
    for log in tum_loglar:
        
        formatli_tarih = log['normalized_date'].strftime('%d.%m.%Y %H:%M:%S') if log.get('normalized_date') else None
        
        veri_listesi.append({
            'Tarih': formatli_tarih,
            'Kullanıcı': log.get('kullaniciEmail', 'Sistem'),
            'Eylem': log.get('eylem', '-'),
            'Detay': log.get('detay', '-')
        })
    
   
    df = pd.DataFrame(veri_listesi)

  
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    )
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    response['Content-Disposition'] = f'attachment; filename="sistem_kayitlari_{timestamp}.xlsx"'

  
    df.to_excel(response, index=False, sheet_name='Hareket Kayıtları')

    return response


def urunler(request):
    parcalar = api_istegi_yap(request, "Parca", notify=True) or []
    q = request.GET.get("q", "").strip().lower()
    if q:
        parcalar = [p for p in parcalar if q in str(p.get("ad","")).lower() or q in str(p.get("marka","")).lower()]
    
    paginator = Paginator(parcalar, 12)
    page_number = request.GET.get("page", 1)
    try:
        page_obj = paginator.page(page_number)
    except (PageNotAnInteger, EmptyPage):
        page_obj = paginator.page(1)
        
    context = {
        "page_obj": page_obj, "parcalar": page_obj.object_list,
        "q": q, "total_count": paginator.count,
        "pages": [{"num": n, "current": n == page_obj.number} for n in paginator.page_range],
    }
    return render(request, "urunler.html", context)


def arena(request):
    """
    DEĞİŞTİ: Artık simülasyon değil, 'Hızlı Satış' sayfası.
    GET: Formu doldurmak için müşterileri ve parçaları çeker.
    POST: API'ye /api/Satis endpoint'ine gerçek bir satış kaydı gönderir.
    """
    
    # 1. GET kısmı (sayfa yüklemesi) aynı: Müşteri ve parçaları çek
    musteriler = api_istegi_yap(request, "Musteri", notify=True) or []
    parcalar   = api_istegi_yap(request, "Parca",   notify=True) or []
    
    # 2. POST kısmı (form gönderimi) TAMAMEN DEĞİŞTİ
    if request.method == "POST":
        try:
            # Formdan verileri al
            musteri_id = int(request.POST.get("musteri", 0))
            parca_id = int(request.POST.get("parca", 0))
            adet = int(request.POST.get("adet", 0))
            
            # HTML'e eklediğimiz yeni alanları al
            odeme_tipi = request.POST.get("odeme_tipi", "Nakit").strip()
            iskonto = float(request.POST.get("iskonto", 0) or 0)

        except (ValueError, TypeError):
            safe_message(request, "error", "Girdiğiniz değerler geçersiz (örn: adet, iskonto).")
            # Hata durumunda formu tekrar render et
            return render(request, "arena.html", {"musteriler": musteriler, "parcalar": parcalar})

        # Temel doğrulama
        if not (musteri_id > 0 and parca_id > 0 and adet > 0):
            safe_message(request, "error", "Müşteri, Ürün ve Adet (0'dan büyük) seçimi zorunludur.")
            return render(request, "arena.html", {"musteriler": musteriler, "parcalar": parcalar})

        # 3. API'ye gönderilecek JSON Payload'ını hazırla
        # (API modelinle eşleşen alanları kullan)
        satis_payload = {
            "musteriId": musteri_id,
            "parcaId": parca_id,
            "adet": adet,
            # API'niz tarihi otomatik atamıyorsa:
            "tarih": datetime.now(timezone.utc).isoformat(), 
            "odemeTipi": odeme_tipi,
            "iskontoOrani": iskonto
            # Not: API'niz faturaNo, kargoTakipNo vb. zorunlu tutuyorsa
            # buraya o alanları da eklemeniz gerekir.
        }

        # 4. API isteğini 'post' olarak yap
        # notify=False -> Özel başarı/hata mesajı vereceğiz
        api_yaniti = api_istegi_yap(request, "Satis", method='post', data=satis_payload, notify=False)

        if api_yaniti: 
            # api_istegi_yap 2xx yanıtında JSON döndürür, hatada {} döndürür.
            # Dolayısıyla 'if api_yaniti' kontrolü başarıyı yakalar.
            safe_message(request, "success", f"Satış başarıyla kaydedildi! (Adet: {adet})")
            # Başarılı satıştan sonra formu temizlemek için sayfayı yenile (redirect)
            return redirect("arena")
        else:
            # Hata durumu (muhtemelen yetersiz stok veya 400 Bad Request)
            # api_istegi_yap (notify=True olsaydı) otomatik mesaj verirdi, 
            # ama biz kendimiz verelim:
            safe_message(request, "error", "Satış kaydedilemedi! (Yetersiz stok veya API hatası)")
            # Hata durumunda formu tekrar render et
            return render(request, "arena.html", {"musteriler": musteriler, "parcalar": parcalar})

    # 5. GET request (sayfanın ilk açılışı)
    return render(request, "arena.html", {
        "musteriler": musteriler,
        "parcalar": parcalar,
        # 'simulasyon_sonucu' değişkenini kaldırdık,
        # artık Django 'messages' (safe_message) kullanıyoruz.
    })


def hareket_kayitlari(request):
    """
    API'den tüm eylem kayıtlarını (ActionLog) çeker ve sayfaya gönderir.
    """
    token = _get_token(request)
    if not token:
        safe_message(request, "error", "Bu sayfayı görüntülemek için lütfen giriş yapın.")
        return redirect("giris")
        
    # API'den tüm logları çekiyoruz
    loglar = api_istegi_yap(request, "ActionLog", notify=True) or []

    # API'den gelen veriyi tarihe göre sıralamak iyi bir pratiktir (API zaten sıralı göndermiyorsa)
    # Gelen veride 'tarih' alanı olduğu için bu sıralamayı yapabiliriz.
    if loglar:
        loglar.sort(key=lambda x: _normalize_date(x.get("tarih")), reverse=True)

    context = {
        "loglar": loglar
    }
    return render(request, "hareket_kayitlari.html", context)

def chat_page(request):
    return render(request, 'chat.html')

def get_notification(request):
    """
    Bu fonksiyon artık bir aracı (proxy) görevi görüyor.
    Frontend'den gelen isteği alır ve ASP.NET Core API'sine iletir.
    Oradan gelen cevabı da olduğu gibi frontend'e geri gönderir.
    """
    # Projendeki hazır `api_istegi_yap` helper'ını kullanarak
    # gerçek backend'e "Notification" endpoint'i için istek atıyoruz.
    # notify=False, eğer API'ye ulaşılamazsa ekranda hata göstermemesi için.
    notification_data = api_istegi_yap(request, "Notification", notify=False)

    # API'den ne gelirse gelsin (boş bile olsa) JSON olarak geri döndür.
    # `safe=False` parametresi, API'nin liste döndürme ihtimaline karşı eklenmiştir.
    return JsonResponse(notification_data or {}, safe=False)


def action_log_api(request):
    """
    ASP.NET Core API'deki 'ActionLog' listesini aynen JSON döndürür.
    Oturum token'ını api_istegi_yap zaten header'a ekliyor.
    """
    data = api_istegi_yap(request, "ActionLog", notify=False) or []
    return JsonResponse(data, safe=False)

# =========================
# STATİK SAYFALAR
# =========================
def hakkimizda(request):
    return render(request, "hakkimizda.html")

def destek(request):
    return render(request, "destek.html")

def destek2(request):
    return render(request, "destek2.html")


from django.conf import settings

# views.py dosyanın en altına (diğer fonksiyonlardan sonra) ekle

# views.py dosyanın en altına (diğer fonksiyonlardan sonra) ekle

@csrf_exempt
@require_POST
def chatbot_api(request):
    """
    Frontend'deki chatbot widget'ından gelen mesajları alır.
    BİLİNEN (hard-coded) soruları API'den yanıtlar.
    BİLİNMEYEN soruları OpenAI'ye GÖNDERMEZ, standart bir cevap döner.
    (Bu, %100 "offline" çalışan modeldir.)
    """
    
    # 1. Gelen JSON verisini oku
    try:
        data = json.loads(request.body)
        user_message = data.get("message", "").strip()
        
        if not user_message:
            return JsonResponse({"error": "Mesaj boş olamaz."}, status=400)
            
    except json.JSONDecodeError:
        return JsonResponse({"error": "Geçersiz JSON."}, status=400)

    # 2. Özel Komut Kontrolü (Senin "Offline" Mantığın)
    lower_message = user_message.lower()

    # Soru: Stok durumu
    if "stok durumu" in lower_message or "stokları" in lower_message:
        try:
            parcalar = api_istegi_yap(request, "Parca", notify=False) or []
            toplam_stok = sum(num(p.get("stokAdedi") or p.get("stok")) for p in parcalar)
            return JsonResponse({"answer": f"Elbette, depoda şu an toplam {int(toplam_stok)} adet ürün bulunuyor."})
        except Exception as e:
            return JsonResponse({"answer": f"Stok durumunu alırken bir hata oluştu: {e}"})

    # Soru: Son satışlar
    elif "son satışlar" in lower_message:
        try:
            satislar = api_istegi_yap(request, "Satis", notify=False) or []
            if not satislar:
                return JsonResponse({"answer": "Henüz sistemde kayıtlı bir satış hareketi bulunmuyor."})
            
            son_satislar = satislar[-3:]
            cevap = "Sistemdeki son 3 satış hareketi şöyle:\n"
            for s in son_satislar:
                urun_adi = (s.get("parca", {}) or {}).get("ad") or s.get("parcaAd", "-")
                adet = int(num(s.get("adet") or s.get("miktar")))
                cevap += f"\n* {urun_adi} ({adet} adet)"
            return JsonResponse({"answer": cevap})
        except Exception as e:
            return JsonResponse({"answer": f"Satışları alırken bir hata oluştu: {e}"})

    # Soru: Ürün ekleme
    elif "ürün ekle" in lower_message:
        return JsonResponse({"answer": "Yeni bir ürün eklemek için sol menüdeki 'Ürünler' sayfasına gidebilir ve oradaki 'Yeni Ürün Ekle' butonunu kullanabilirsiniz. (Bu özellik yakında eklenecektir.)"})

    # Soru: Son kullanıcı özeti
    elif "son kullanıcı" in lower_message or "son giren" in lower_message:
        try:
            loglar = api_istegi_yap(request, "ActionLog", notify=False) or []
            if not loglar:
                 return JsonResponse({"answer": "Sistemde henüz bir hareket kaydı bulunamadı."})
            
            loglar.sort(key=lambda x: _normalize_date(x.get("tarih")), reverse=True)
            son_log = loglar[0]
            kullanici = son_log.get('kullaniciEmail', 'Bilinmiyor')
            eylem = son_log.get('eylem', '-')
            return JsonResponse({"answer": f"Sisteme en son giren kullanıcı: {kullanici}. (Yaptığı son işlem: {eylem})"})
        except Exception as e:
            return JsonResponse({"answer": f"Hareket kayıtlarını alırken bir hata oluştu: {e}"})

    # 3. YENİ: FALLBACK (Varsayılan Cevap)
    # Eğer yukarıdaki 'elif' bloklarından hiçbirine girmezse,
    # OpenAI'ye gitmek yerine bu cevabı ver:
    else:
        return JsonResponse({
            "answer": "Üzgünüm, bu soruyu anlayamadım. Size aşağıdaki konularda yardımcı olabilirim:\n\n* Stok durumu\n* Son satışlar\n* Ürün ekleme\n* Son kullanıcı özeti"
        })
    



def urun_ekle(request):
    """
    YENİ: Ürün Ekleme Formu.
    GET: Boş formu gösterir.
    POST: Formdaki veriyi API'ye /api/Parca olarak gönderir.
    """
    if request.method == 'POST':
        # 1. Formdan verileri al
        data = request.POST
        
        try:
            # 2. API'ye gönderilecek JSON payload'unu oluştur
            #    (API modeline tam uyumlu)
            payload = {
                "ad": data.get('ad'),
                "kategori": data.get('kategori'),
                "marka": data.get('marka'),
                "stokAdedi": int(num(data.get('stokAdedi'), 0)),
                "fiyat": float(num(data.get('fiyat'), 0.0)),
                "garantiSuresi": int(num(data.get('garantiSuresi'), 0)),
                "durum": data.get('durum', 'Yeni'), # Varsayılan 'Yeni'
                "rafKodu": data.get('rafKodu'),
                
                # API otomatik atamıyorsa, şu anki UTC tarihini biz ekleyelim
                "eklenmeTarihi": datetime.now(timezone.utc).isoformat(), 
                
                "oemKodu": data.get('oemKodu'),
                "modelUyumlulugu": data.get('modelUyumlulugu'),
                "uretimUlkesi": data.get('uretimUlkesi'),
                "minimumStokSeviyesi": int(num(data.get('minimumStokSeviyesi'), 0)),
                "alisFiyati": float(num(data.get('alisFiyati'), 0.0)),
                "barkodNo": data.get('barkodNo'),
                
                # Bu alanlar yeni kayıtta boş/null olmalı
                "satislar": [], 
                "parcaTedarikciler": [] 
            }

            # 3. API'ye 'post' isteği at
            # (notify=False diyoruz ki başarı mesajını biz yönetelim)
            response = api_istegi_yap(request, 'Parca', method='post', data=payload, notify=False)
            
            if response: 
                # Başarılı (API 2xx döndürdü ve bir yanıt verdi)
                safe_message(request, 'success', f"Ürün '{payload['ad']}' başarıyla eklendi.")
                return redirect('urunler') # Kayıttan sonra Ürünler listesine yönlendir
            else:
                # Başarısız (api_istegi_yap {} döndürdü)
                safe_message(request, 'error', 'Ürün eklenemedi. API hatası veya geçersiz veri.')
                # Hata durumunda, formu doldurduğu verilerle geri render et
                return render(request, 'urun_ekle.html', {'form_data': data})
                
        except Exception as e:
            # Beklenmedik hata (örn: int'e çevirme hatası)
            safe_message(request, 'error', f'Form işlenirken bir hata oluştu: {e}')
            return render(request, 'urun_ekle.html', {'form_data': data})

    # GET request'i ise (sayfayı ilk kez açıyorsa) boş formu göster
    return render(request, 'urun_ekle.html')    
