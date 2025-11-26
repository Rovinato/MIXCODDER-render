# frontend/MIXCODDER/urls.py

from django.contrib import admin
from django.urls import path
from Uygulama import views

urlpatterns = [
    path('admin/', admin.site.urls),

    # Sayfa URL'leri (sonlarına '/' eklendi)
    path('ana_sayfa/', views.ana_sayfa, name='ana_sayfa'),
    path('giris/', views.giris, name='giris'),
    path('cikis/', views.cikis, name='cikis'),
    path('istatistik/', views.istatistik, name='istatistik'),
    path('istatistik/detay/', views.istatistik_detay, name='istatistik_detay'),
    path('stok_hareketleri/', views.stok_hareketleri, name='stok_hareketleri'),
    path('urunler/', views.urunler, name='urunler'),
    path('arena/', views.arena, name='arena'),
    path('hakkimizda/', views.hakkimizda, name='hakkimizda'),
    path('destek/', views.destek, name='destek'),
    path('destek2/', views.destek2, name='destek2'),
    path('hareket_kayitlari/', views.hareket_kayitlari, name='hareket_kayitlari'),
    path('stok_hareket_kayitlari_export/',views.stok_hareket_kayitlari_export, name='stok_hareket_kayitlari_export'),
    path('api/Notification', views.get_notification, name='api_get_notification'),
    path('api/ActionLog', views.action_log_api, name='api_action_log'),
    path('api/Chatbot', views.chatbot_api, name='api_chatbot'), # <-- YENİ: Bu satırı ekle
    path("urunler/ekle/", views.urun_ekle, name="urun_ekle"),
    # Token kaydetme URL'i
    path("auth/set-token/", views.auth_set_token, name="auth_set_token"),

    # Kök URL: Kullanıcı siteye ilk girdiğinde giriş sayfasına yönlendirir.
    # Bu satırı en sona eklemek iyi bir pratiktir.
    path('', views.giris, name='root'),
]
