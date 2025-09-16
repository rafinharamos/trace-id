from django.urls import path
from .views import alpha, beta

urlpatterns = [
    path("alpha", alpha),
    path("beta", beta),
]
