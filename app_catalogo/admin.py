from django.contrib import admin
from .models import Categoria, Producto, Servicio
@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin): list_display = ("nombre", "activa"); prepopulated_fields = {"slug": ("nombre",)}
@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ("nombre", "categoria", "precio", "stock", "estado_stock", "activo")
    list_filter = ("categoria", "activo", "destacado"); search_fields = ("nombre", "descripcion"); prepopulated_fields = {"slug": ("nombre",)}
@admin.register(Servicio)
class ServicioAdmin(admin.ModelAdmin): list_display = ("nombre", "precio", "duracion_minutos", "activo"); prepopulated_fields = {"slug": ("nombre",)}
