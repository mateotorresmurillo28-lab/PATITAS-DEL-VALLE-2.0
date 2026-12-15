from django.urls import path
from . import views
app_name = "catalogo"
urlpatterns = [path("", views.productos, name="productos"), path("servicios/", views.servicios, name="servicios"), path("<slug:slug>/", views.detalle_producto, name="detalle")]
