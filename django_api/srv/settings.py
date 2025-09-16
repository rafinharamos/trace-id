import os
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SECRET_KEY = "dev"
DEBUG = True
ALLOWED_HOSTS = ["*"]

INSTALLED_APPS = [
    "django.contrib.contenttypes",
    "django.contrib.staticfiles",
    "rest_framework",
    "api",
]

MIDDLEWARE = [
    "django.middleware.common.CommonMiddleware",
    "api.trace_middleware.HubleTraceMiddleware",
]

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [],  
    "UNAUTHENTICATED_USER": None,          
    "UNAUTHENTICATED_TOKEN": None,
}


ROOT_URLCONF = "srv.urls"
TEMPLATES = []
WSGI_APPLICATION = "srv.wsgi.application"
STATIC_URL = "/static/"
