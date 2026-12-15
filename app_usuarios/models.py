from django.conf import settings
from django.core.validators import RegexValidator, MinValueValidator, MaxValueValidator
from django.db import models
from django.utils import timezone

phone_validator = RegexValidator(r"^\+?[0-9 ()-]{7,20}$", "Ingrese un teléfono válido.")

class Perfil(models.Model):
    usuario = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="perfil")
    telefono = models.CharField(max_length=20, validators=[phone_validator])
    direccion = models.CharField(max_length=180)
    barrio = models.CharField(max_length=100)
    correo_verificado = models.BooleanField(default=False)
    token_creado = models.DateTimeField(default=timezone.now)
    def __str__(self): return self.usuario.get_full_name() or self.usuario.username

class RegistroPendiente(models.Model):
    username = models.CharField(max_length=150, unique=True)
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    password_hash = models.CharField(max_length=128)
    telefono = models.CharField(max_length=20, validators=[phone_validator])
    direccion = models.CharField(max_length=180)
    barrio = models.CharField(max_length=100)
    codigo_hash = models.CharField(max_length=128)
    creado = models.DateTimeField(default=timezone.now)
    expira = models.DateTimeField()
    intentos = models.PositiveSmallIntegerField(default=0)
    usado = models.BooleanField(default=False)

    def __str__(self): return f"Verificación pendiente para {self.email}"

class Mascota(models.Model):
    ESPECIES = [("perro", "Perro"), ("gato", "Gato"), ("otro", "Otro")]
    propietario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="mascotas")
    nombre = models.CharField(max_length=80)
    especie = models.CharField(max_length=12, choices=ESPECIES)
    raza = models.CharField(max_length=80, blank=True)
    edad = models.PositiveSmallIntegerField(validators=[MinValueValidator(0), MaxValueValidator(40)])
    notas = models.TextField(blank=True)
    def __str__(self): return f"{self.nombre} ({self.propietario})"
