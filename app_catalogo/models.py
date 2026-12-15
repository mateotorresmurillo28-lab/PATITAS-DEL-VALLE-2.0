from django.core.validators import MinValueValidator
from django.db import models

class Categoria(models.Model):
    nombre = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(unique=True)
    descripcion = models.TextField(blank=True)
    activa = models.BooleanField(default=True)
    def __str__(self): return self.nombre

class Producto(models.Model):
    nombre = models.CharField(max_length=140)
    slug = models.SlugField(unique=True)
    descripcion = models.TextField()
    precio = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0.01)])
    stock = models.PositiveIntegerField(default=0)
    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT, related_name="productos")
    imagen = models.ImageField(upload_to="productos/", blank=True)
    activo = models.BooleanField(default=True)
    destacado = models.BooleanField(default=False)
    creado = models.DateTimeField(auto_now_add=True)
    @property
    def estado_stock(self): return "agotado" if self.stock == 0 else "bajo" if self.stock < 5 else "disponible"
    def __str__(self): return self.nombre

class Servicio(models.Model):
    nombre = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    descripcion = models.TextField()
    precio = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    duracion_minutos = models.PositiveSmallIntegerField(default=60)
    imagen = models.ImageField(upload_to="servicios/", blank=True)
    activo = models.BooleanField(default=True)
    def __str__(self): return self.nombre
