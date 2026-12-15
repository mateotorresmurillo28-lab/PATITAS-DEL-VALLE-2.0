from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

from .models import Mascota, Perfil, RegistroPendiente, phone_validator

User = get_user_model()


class RegistroForm(UserCreationForm):
    first_name = forms.CharField(label="Nombres", max_length=150)
    last_name = forms.CharField(label="Apellidos", max_length=150)
    email = forms.EmailField(label="Correo electrónico")
    confirm_email = forms.EmailField(label="Confirmar correo electrónico")
    telefono = forms.CharField(label="Teléfono", max_length=20, validators=[phone_validator])
    direccion = forms.CharField(label="Dirección", max_length=180)
    barrio = forms.CharField(label="Barrio", max_length=100)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "first_name", "last_name", "email", "confirm_email", "telefono", "direccion", "barrio")

    def clean(self):
        data = super().clean()
        text_fields = ("username", "first_name", "last_name", "email", "confirm_email", "telefono", "direccion", "barrio")
        for field in text_fields:
            value = data.get(field)
            if value is not None:
                value = value.strip()
                if not value:
                    self.add_error(field, "Este campo es obligatorio y no puede contener solo espacios.")
                else:
                    data[field] = value
                    self.cleaned_data[field] = value

        email = data.get("email", "")
        confirm_email = data.get("confirm_email", "")
        if email and confirm_email and email != confirm_email:
            self.add_error("confirm_email", "Los correos electrónicos no coinciden.")
        if email and User.objects.filter(email__iexact=email).exists():
            self.add_error("email", "Este correo ya está registrado.")
        if email and RegistroPendiente.objects.filter(email__iexact=email).exists():
            self.add_error("email", "Ya hay una verificación pendiente para este correo. Usa la pantalla de verificación o espera a que venza.")
        username = data.get("username", "")
        if username and RegistroPendiente.objects.filter(username__iexact=username).exists():
            self.add_error("username", "Ya hay una verificación pendiente para este nombre de usuario.")
        return data

    def clean_password1(self):
        password = self.cleaned_data.get("password1", "")
        if password and not password.strip():
            raise forms.ValidationError("La contraseña no puede contener solo espacios.")
        return password


class CodigoVerificacionForm(forms.Form):
    codigo = forms.RegexField(
        regex=r"^\d{6}$",
        label="Código de verificación",
        max_length=6,
        error_messages={"invalid": "Ingresa el código de 6 dígitos enviado a tu correo."},
        widget=forms.TextInput(attrs={"inputmode": "numeric", "autocomplete": "one-time-code", "maxlength": "6"}),
    )


class PerfilForm(forms.ModelForm):
    class Meta:
        model = Perfil
        fields = ("telefono", "direccion", "barrio")


class MascotaForm(forms.ModelForm):
    class Meta:
        model = Mascota
        fields = ("nombre", "especie", "raza", "edad", "notas")
