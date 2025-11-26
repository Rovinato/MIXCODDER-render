# stok_yonetim_sistemi/tests.py

from django.test import TestCase, Client
from django.urls import reverse
from unittest.mock import patch, MagicMock
from datetime import datetime
import pytz


from .views import _normalize_date, num

class HelperFunctionsTest(TestCase):
    def test_num_function(self):
        """
        'num' fonksiyonunun string ve None değerleri doğru bir şekilde
        sayıya çevirdiğini test eder.
        """
        self.assertEqual(num("123.45"), 123.45)
        self.assertEqual(num("10"), 10)
        self.assertEqual(num(None), 0)
        self.assertEqual(num("abc"), 0)
        self.assertEqual(num(""), 0)

    def test_normalize_date_function(self):
        """
        '_normalize_date' fonksiyonunun farklı formatlardaki tarih string'lerini
        doğru bir şekilde datetime objesine çevirdiğini test eder.
        """
        utc_tz = pytz.UTC
        # Farklı formatlarda test tarihleri
        date_str_zulu = "2025-10-15T10:30:00.123Z"
        date_str_offset = "2025-10-15T13:30:00+03:00"
        date_str_no_ms = "2025-10-15T10:30:00Z"

        expected_datetime = datetime(2025, 10, 15, 10, 30, 0, tzinfo=utc_tz)

        # datetime objeleri saniye seviyesinde karşılaştırılıyor
        self.assertEqual(
            _normalize_date(date_str_zulu).replace(microsecond=0),
            expected_datetime
        )
        self.assertEqual(
            _normalize_date(date_str_offset).replace(microsecond=0),
            expected_datetime
        )
        self.assertEqual(
            _normalize_date(date_str_no_ms).replace(microsecond=0),
            expected_datetime
        )
        # Geçersiz formatta None dönmeli
        self.assertIsNone(_normalize_date("gecersiz-tarih"))
        self.assertIsNone(_normalize_date(None))


# ===================================================================
# 2. VIEW'LARIN (SAYFALARIN) TESTLERİ
# ===================================================================
# Bu testler, sayfaların davranışlarını ve API ile etkileşimlerini test eder.

class ViewsTestCase(TestCase):
    def setUp(self):
        """Her testten önce bir Client (sanal tarayıcı) oluşturulur."""
        self.client = Client()

  
    def test_login_post_with_empty_credentials(self):
        """
        Giriş formunun boş bilgilerle gönderildiğinde API'ye istek atmadan
        hata mesajı verdiğini test eder. (views.py'daki if bloğunu hedefler)
        """
      
        response = self.client.post(reverse('giris'), {'username': '', 'password': ''})

  
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'giris.html')

        self.assertContains(response, "Kullanıcı adı ve şifre boş bırakılamaz")
    def test_login_page_loads(self):
        """Giriş sayfasının başarılı bir şekilde açıldığını test eder."""
        response = self.client.get(reverse('giris'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'giris.html')

    @patch('Uygulama.views.api_istegi_yap')
    def test_successful_login(self, mock_api_istegi):
        """
        Başarılı giriş denemesinde ana sayfaya yönlendirme yapıldığını
        ve session'a token'ın kaydedildiğini test eder.
        """
        # API'den başarılı yanıt geliyormuş gibi yap (mock'la)
        mock_api_istegi.return_value = {
            "token": "sahte-jwt-token",
            "message": "Giriş Başarılı"
        }

        response = self.client.post(reverse('giris'), {'username': 'test', 'password': '123'})

        # 1. Ana sayfaya yönlendirildi mi? (Status 302)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('ana_sayfa'))

        # 2. Session'a token kaydedildi mi?
        self.assertEqual(self.client.session.get('auth_token'), 'sahte-jwt-token')

    @patch('Uygulama.views.api_istegi_yap')
    def test_unsuccessful_login(self, mock_api_istegi):
        """
        Başarısız giriş denemesinde hata mesajı gösterildiğini ve
        giriş sayfasında kalındığını test eder.
        """
        # API'den None (hata) yanıtı geliyormuş gibi yap
        mock_api_istegi.return_value = None

        response = self.client.post(reverse('giris'), {'username': 'yanlis', 'password': 'sifre'})

        # 1. Giriş sayfasında kaldı mı? (Status 200)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'giris.html')

        # 2. Ekranda hata mesajı var mı?
        self.assertContains(response, "Kullanıcı adı veya şifre hatalı")

    def test_logout_clears_session_and_redirects(self):
        """
        Çıkış yapıldığında session'ın temizlendiğini ve giriş sayfasına
        yönlendirildiğini test eder.
        """
        # Önce sahte bir session oluşturalım
        session = self.client.session
        session['auth_token'] = 'eski-token'
        session.save()

        response = self.client.get(reverse('cikis'))

        # 1. Giriş sayfasına yönlendirildi mi?
        self.assertRedirects(response, reverse('giris'))

        # 2. Session temizlendi mi?
        self.assertIsNone(self.client.session.get('auth_token'))

    def test_protected_page_redirects_if_not_logged_in(self):
        """
        Giriş yapmamış bir kullanıcının korumalı bir sayfaya erişmeye
        çalıştığında giriş sayfasına yönlendirildiğini test eder.
        """
        response = self.client.get(reverse('ana_sayfa'))
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('giris'))

    # --- Sayfa İçerik Testleri (API Mocking ile) ---

    @patch('Uygulama.views.api_istegi_yap')
    def test_ana_sayfa_loads_with_data(self, mock_api_istegi):
        """
        Ana sayfanın, API'den gelen verilerle doğru istatistikleri
        hesaplayıp gösterdiğini test eder.
        """
        # Önce sahte bir giriş yapalım ki sayfaya erişebilelim
        session = self.client.session
        session['auth_token'] = 'test-token'
        session.save()

        # API'den sahte veri dönecek şekilde mock'u ayarlayalım
        mock_api_istegi.side_effect = [
            [{'fiyat': 100}, {'fiyat': 200}], # Parcalar
            [{}, {}, {}],                      # Musteriler
            [{'adet': 2, 'parca': {'fiyat': 50}}, {'adet': 1, 'parca': {'fiyat': 100}}] # Satislar
        ]

        response = self.client.get(reverse('ana_sayfa'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'ana_sayfa.html')

        # Context'teki veriler doğru hesaplanmış mı?
        self.assertEqual(response.context['toplam_urun_sayisi'], 2)
        self.assertEqual(response.context['toplam_musteri_sayisi'], 3)
        self.assertEqual(response.context['toplam_satis_adedi'], 3) # 2 + 1
        self.assertEqual(response.context['toplam_satis_geliri'], 200) # (2*50) + (1*100)

    @patch('Uygulama.views.api_istegi_yap')
    def test_hareket_kayitlari_loads_with_data(self, mock_api_istegi):
        """
        Hareket Kayıtları sayfasının API'den gelen verileri listelediğini test eder.
        """
        session = self.client.session
        session['auth_token'] = 'test-token'
        session.save()

        # Sahte log verisi
        mock_logs = [
            {'eylem': 'Müşteri silindi', 'detay': 'ID: 5'},
            {'eylem': 'Müşteri eklendi', 'detay': 'Ad: Test Müşteri'}
        ]
        mock_api_istegi.return_value = mock_logs

        response = self.client.get(reverse('hareket_kayitlari'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'hareket_kayitlari.html')

        # Ekranda sahte verinin detayı görünüyor mu?
        self.assertContains(response, 'Müşteri silindi')
        self.assertContains(response, 'Ad: Test Müşteri')

    @patch('Uygulama.views.api_istegi_yap')
    def test_page_loads_gracefully_when_api_returns_none(self, mock_api_istegi):
        """
        API'den veri gelmediğinde (None döndüğünde) sayfanın çökmeden,
        boş bir şekilde açıldığını test eder.
        """
        session = self.client.session
        session['auth_token'] = 'test-token'
        session.save()

        # API'den None dönsün
        mock_api_istegi.return_value = None

        # Test edilecek sayfalar
        urls_to_test = ['ana_sayfa', 'urunler', 'stok_hareketleri', 'hareket_kayitlari']

        for url_name in urls_to_test:
            with self.subTest(page=url_name):
                response = self.client.get(reverse(url_name))
                # Sayfa çökmemeli, başarılı açılmalı
                self.assertEqual(response.status_code, 200)
                # Genellikle bu durumlarda ekranda bir "kayıt yok" mesajı olur
                self.assertContains(response, 'bulunamadı', msg_prefix=f"{url_name} sayfası boş veri mesajı içermiyor")


    

    @patch('Uygulama.views.api_istegi_yap')
    def test_export_hareket_kayitlari_excel_download(self, mock_api_istegi):
        """
        'export_hareket_kayitlari_excel' view'ının, API'den gelen verilerle
        başarılı bir şekilde bir Excel dosyası oluşturduğunu test eder.
        """
       
        session = self.client.session
        session['auth_token'] = 'test-token'
        session.save()

        
        mock_logs = [
            {'tarih': '2025-10-15T10:30:00Z', 'kullaniciEmail': 'test@user.com', 'eylem': 'Giriş', 'detay': 'Başarılı'},
            {'tarih': '2025-10-14T11:00:00Z', 'kullaniciEmail': 'admin@user.com', 'eylem': 'Silme', 'detay': 'ID: 5'}
        ]
        mock_api_istegi.return_value = mock_logs

        # 3. Excel export URL'sine istek at
        response = self.client.get(reverse('export_hareket_kayitlari_excel'))

        # 4. Kontroller (Assertions)
        self.assertEqual(response.status_code, 200)
        # Yanıtın bir Excel dosyası olduğunu doğrula
        self.assertEqual(response['Content-Type'], 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        # Yanıtın bir "ek dosya" (attachment) olduğunu, yani indirme olduğunu doğrula
        self.assertIn('attachment; filename=', response['Content-Disposition'])

    @patch('Uygulama.views.api_istegi_yap')
    def test_export_stok_hareketleri_excel_download(self, mock_api_istegi):
        """
        'export_stok_hareketleri_excel' view'ının, API'den gelen satış ve parça
        verileriyle başarılı bir şekilde bir Excel dosyası oluşturduğunu test eder.
        """
        # 1. Giriş yap
        session = self.client.session
        session['auth_token'] = 'test-token'
        session.save()

        # 2. API'den sahte satış (çıkış) ve parça (giriş) verileri dönsün
        #    side_effect, her `api_istegi_yap` çağrısında sıradaki değeri döndürür.
        mock_satislar = [{'tarih': '2025-10-15T12:00:00Z', 'parcaAd': 'Fren Diski', 'adet': 2}]
        mock_parcalar = [{'eklenmeTarihi': '2025-10-14T09:00:00Z', 'ad': 'Hava Filtresi', 'stokAdedi': 10}]
        mock_api_istegi.side_effect = [mock_satislar, mock_parcalar]

        # 3. Stok Excel export URL'sine istek at
        response = self.client.get(reverse('export_stok_hareketleri_excel'))

        # 4. Kontroller
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        self.assertIn('attachment; filename=', response['Content-Disposition']) 

    @patch('Uygulama.views.api_istegi_yap')
    def test_export_hareket_kayitlari_redirects_if_no_data(self, mock_api_istegi):
        """
        Excel export'un, API'den veri gelmediğinde ana sayfaya
        yönlendirme yaptığını test eder. (if not loglar: bloğunu hedefler)
        """
        # 1. Giriş yap
        session = self.client.session
        session['auth_token'] = 'test-token'
        session.save()

        # 2. API'den bu sefer boş liste dönsün
        mock_api_istegi.return_value = []

        # 3. URL'ye istek at
        response = self.client.get(reverse('export_hareket_kayitlari_excel'))

        # 4. Yönlendirmeyi kontrol et
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('hareket_kayitlari'))

    # tests.py dosyasının içindeki ViewsTestCase sınıfına bu yeni testi ekle

    @patch('Uygulama.views.api_istegi_yap')
    def test_istatistik_view_loads_with_data(self, mock_api_istegi):
        """
        'istatistik' view'ının, API'den gelen verilerle aylık satışları
        ve en çok satan ürünleri doğru hesapladığını test eder.
        """
        # 1. Giriş yap
        session = self.client.session
        session['auth_token'] = 'test-token'
        session.save()

        # 2. API için sahte veri oluştur. Farklı aylarda satışlar olsun.
        #    Not: Tarihler UTC formatında olmalı.
        mock_satislar = [
            # Bu ayki satışlar (Ekim 2025)
            {'tarih': '2025-10-15T10:00:00Z', 'adet': 2, 'parcaId': 1, 'parca': {'ad': 'Fren Balatası', 'fiyat': 300}},
            {'tarih': '2025-10-10T11:00:00Z', 'adet': 1, 'parcaId': 2, 'parca': {'ad': 'Hava Filtresi', 'fiyat': 150}},
            # Geçen ayki satış (Eylül 2025)
            {'tarih': '2025-09-20T15:00:00Z', 'adet': 3, 'parcaId': 1, 'parca': {'ad': 'Fren Balatası', 'fiyat': 280}},
        ]
        # `istatistik` view'ı sadece satışları istediği için tek bir mock yeterli.
        mock_api_istegi.return_value = mock_satislar

        # 3. İstatistik sayfasına istek at
        response = self.client.get(reverse('istatistik'))

        # 4. Kontroller
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'istatistik.html')

        # Context'teki veriler doğru mu?
        context = response.context

        # Aylık satış verisi doğru hesaplanmış mı?
        # Bizim sahte verimizde 2 tane bu ay, 1 tane geçen ay satışı var.
        self.assertIn('aylik_satislar_json', context)
        # Bu ayın (Ekim) toplam geliri: (2*300) + (1*150) = 750
        # Geçen ayın (Eylül) toplam geliri: 3 * 280 = 840
        self.assertIn('"October": 750', context['aylik_satislar_json'])
        self.assertIn('"September": 840', context['aylik_satislar_json'])


        # En çok satılan ürünler doğru hesaplanmış mı?
        # Fren Balatası toplamda 2 + 3 = 5 adet satılmış.
        self.assertIn('en_cok_satilan_urunler', context)
        en_cok_satilanlar = context['en_cok_satilan_urunler']
        self.assertEqual(len(en_cok_satilanlar), 2) # Toplamda 2 farklı ürün var
        self.assertEqual(en_cok_satilanlar[0]['ad'], 'Fren Balatası')
        self.assertEqual(en_cok_satilanlar[0]['toplam_adet'], 5)         

    @patch('Uygulama.views.api_istegi_yap')
    def test_arena_view_loads_with_data(self, mock_api_istegi):
        """
        'arena' view'ının, API'den gelen en az iki ürünle başarılı bir
        şekilde rastgele karşılaştırma verisi oluşturduğunu test eder.
        """
        # 1. Giriş yap
        session = self.client.session
        session['auth_token'] = 'test-token'
        session.save()

        # 2. API'den sahte Parca (ürün) listesi dönsün
        mock_parcalar = [
            {'ad': 'Bosch Fren Diski Seti', 'fiyat': 1850.50, 'stokAdedi': 45, 'marka': 'Bosch'},
            {'ad': 'Mann Hava Filtresi', 'fiyat': 350.00, 'stokAdedi': 120, 'marka': 'Mann'},
            {'ad': 'Castrol 5W-30 Motor Yağı', 'fiyat': 850.75, 'stokAdedi': 80, 'marka': 'Castrol'},
        ]
        mock_api_istegi.return_value = mock_parcalar

        # 3. Arena sayfasına istek at
        response = self.client.get(reverse('arena'))

        # 4. Kontroller
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'arena.html')

        # Context'e 'urun1' ve 'urun2' verilerinin gönderildiğini kontrol et
        self.assertIn('urun1', response.context)
        self.assertIn('urun2', response.context)

        # Seçilen ürünlerin mock listemizden geldiğini doğrula
        urun1_ad = response.context['urun1']['ad']
        urun2_ad = response.context['urun2']['ad']
        parca_adlari = [p['ad'] for p in mock_parcalar]
        
        self.assertIn(urun1_ad, parca_adlari)
        self.assertIn(urun2_ad, parca_adlari)
        
        # Ekranda "VS" yazısının olduğundan emin olalım :)
        self.assertContains(response, "VS")    