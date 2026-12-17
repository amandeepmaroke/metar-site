from django.urls import path
from . import views

urlpatterns = [
    path("", views.metar_view, name="metar_home"),
    path("<str:airport>/", views.metar_view, name="metar"),
]
