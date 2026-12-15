from django.urls import path
from . import views
app_name = "pedidos"
urlpatterns = [path("carrito/", views.carrito, name="carrito"), path("agregar/<int:producto_id>/", views.agregar, name="agregar"), path("actualizar/<int:producto_id>/", views.actualizar, name="actualizar"), path("quitar/<int:producto_id>/", views.quitar, name="quitar"), path("vaciar/", views.vaciar, name="vaciar"), path("checkout/", views.checkout, name="checkout"), path("mis-pedidos/", views.mis_pedidos, name="mis_pedidos")]
