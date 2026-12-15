from django.contrib import admin
from .models import Perfil, Mascota
admin.site.register(Perfil)
@admin.register(Mascota)
class MascotaAdmin(admin.ModelAdmin):
    list_display = ("nombre", "propietario", "especie", "edad")
    search_fields = ("nombre", "propietario__username")
