# frontend/MIXCODDER/settings.py

"""
Django settings for MIXCODDER project.
"""

from pathlib import Path
import os
from dotenv import load_dotenv # .env dosyasını okumak için

# .env dosyasını yükle
load_dotenv()

# === Temel Ayarlar ===
BASE_DIR = Path(__file__).resolve().parent.parent
SECRET_KEY = os.getenv('SECRET_KEY', 'varsayilan-guvensiz-bir-key') # .env'den oku
DEBUG = os.getenv('DEBUG', 'True') == 'True' # .env'den oku
ALLOWED_HOSTS = ["127.0.0.1", "localhost","mixcodder-web-production.up.railway.app"]


# === Uygulamalar ===
# Django artık bir API sunucusu olmadığı için rest_framework ve corsheaders kaldırıldı.
INSTALLED_APPS = [
    # Django default uygulamaları
    "django.contrib.humanize",
    "channels",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    # Bizim uygulamamız
    "Uygulama",
]

# === Middleware ===
# corsheaders middleware'i kaldırıldı.
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "MIXCODDER.urls"

# === Templates ===
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "django.template.context_processors.debug",
                'Uygulama.context_processors.initial_notification',
            ],
        },
    },
]

WSGI_APPLICATION = "MIXCODDER.wsgi.application"


# === Veritabanı ===
# Projemiz API'den veri çektiği için kendi veritabanı yok.
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}


# === Parola Doğrulama ===
# Django kendi kullanıcı sistemini yönetmediği için bu ayarlar artık kullanılmıyor.
# İsteğe bağlı olarak bu bölümü silebilir veya yorumda bırakabilirsiniz.
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# === Dil ve Zaman Ayarları ===
LANGUAGE_CODE = "tr-tr"
TIME_ZONE = "Europe/Istanbul"
USE_I18N = True
USE_TZ = True

# === Statik Dosyalar ===
STATIC_URL = "static/"
# Uygulama içindeki static klasörünü Django'ya tanıtıyoruz
STATICFILES_DIRS = [BASE_DIR / "Uygulama" / "static"]

# === Diğer Ayarlar ===
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Giriş/Çıkış sonrası yönlendirme URL'leri
LOGIN_URL = 'giris'
LOGIN_REDIRECT_URL = 'ana_sayfa'
LOGOUT_REDIRECT_URL = 'giris'
ASGI_APPLICATION = 'MIXCODDER.asgi.application' 




# In-memory CHANNEL_LAYERS configuration for development
CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels.layers.InMemoryChannelLayer'
    }
}

DOTNET_API_BASE_URL = "http://localhost:5103/api/"
DOTNET_API_BEARER = os.getenv("DOTNET_API_BEARER", "")  # gerekiyorsa servis token

# (Opsiyonel) AI sağlayıcı kullanacaksan:
USE_LLM = False
LLM_MODEL = "gpt-4o-mini"
LLM_API_KEY = os.getenv("OPENAI_API_KEY", "")


# --- KALDIRILAN AYARLAR ---
# REST_FRAMEWORK, SIMPLE_JWT, CORS_* ve CSRF_TRUSTED_ORIGINS gibi ayarlar
# Django projesi bir API sunucusu olmadığı için tamamen kaldırılmıştır.
# API ile ilgili tek ayar olan API_BASE_URL, views.py içinde yönetilmektedir.

#---- SANAL ORTAM İLE ALAKALI BİLGİLER ----
#sanal ortamı cd frontend ile frontend'e girip kurulması lazım
#python -m venv Sanal sanal ortam kurmak için 
#Sanal\Scripts\activate.ps1 sanal ortama girmek için
#sanal ortam içine girdikten sorna eğer dosyada requirements.txt yoksa pip freeze > requirements.txt text dosyasını çıkar 
#pip install -r requirements.txt ile kütüphaneleri yükle

 