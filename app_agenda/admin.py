from django.contrib import admin
from .models import Cita
@admin.register(Cita)
class CitaAdmin(admin.ModelAdmin):
    list_display=("inicio","cliente","mascota","servicio","estado"); list_filter=("estado","servicio","inicio"); search_fields=("cliente__username","mascota__nombre")
