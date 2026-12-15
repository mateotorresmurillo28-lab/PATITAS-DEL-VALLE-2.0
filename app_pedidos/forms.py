from django import forms
from .models import Pedido
class CheckoutForm(forms.Form):
    direccion_entrega = forms.CharField(max_length=220)
    metodo_pago = forms.ChoiceField(choices=Pedido.PAGOS)
    notas = forms.CharField(required=False, widget=forms.Textarea)
    def clean_direccion_entrega(self):
        value=self.cleaned_data["direccion_entrega"].strip()
        if not value: raise forms.ValidationError("La dirección es obligatoria.")
        return value
