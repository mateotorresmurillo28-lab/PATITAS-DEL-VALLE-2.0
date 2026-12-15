import django.core.validators
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(name="Categoria", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("nombre", models.CharField(max_length=80, unique=True)), ("slug", models.SlugField(unique=True)), ("descripcion", models.TextField(blank=True)), ("activa", models.BooleanField(default=True))]),
        migrations.CreateModel(name="Servicio", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("nombre", models.CharField(max_length=100)), ("slug", models.SlugField(unique=True)), ("descripcion", models.TextField()), ("precio", models.DecimalField(decimal_places=2, max_digits=10, validators=[django.core.validators.MinValueValidator(0)])), ("duracion_minutos", models.PositiveSmallIntegerField(default=60)), ("imagen", models.ImageField(blank=True, upload_to="servicios/")), ("activo", models.BooleanField(default=True))]),
        migrations.CreateModel(name="Producto", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("nombre", models.CharField(max_length=140)), ("slug", models.SlugField(unique=True)), ("descripcion", models.TextField()), ("precio", models.DecimalField(decimal_places=2, max_digits=10, validators=[django.core.validators.MinValueValidator(0.01)])), ("stock", models.PositiveIntegerField(default=0)), ("imagen", models.ImageField(blank=True, upload_to="productos/")), ("activo", models.BooleanField(default=True)), ("destacado", models.BooleanField(default=False)), ("creado", models.DateTimeField(auto_now_add=True)), ("categoria", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="productos", to="app_catalogo.categoria"))]),
    ]
