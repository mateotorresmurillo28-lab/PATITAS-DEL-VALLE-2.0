from django import forms
from .models import Cita
class CitaForm(forms.ModelForm):
    class Meta:
        model=Cita
        fields=("servicio","mascota","inicio","observaciones")
        widgets={"inicio":forms.DateTimeInput(attrs={"type":"datetime-local"}),"observaciones":forms.Textarea(attrs={"rows":3})}
