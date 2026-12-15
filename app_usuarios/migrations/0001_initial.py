import django.core.validators
import django.utils.timezone
from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
import app_usuarios.models

class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(name="Mascota", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("nombre", models.CharField(max_length=80)), ("especie", models.CharField(choices=[("perro", "Perro"), ("gato", "Gato"), ("otro", "Otro")], max_length=12)), ("raza", models.CharField(blank=True, max_length=80)), ("edad", models.PositiveSmallIntegerField(validators=[django.core.validators.MinValueValidator(0), django.core.validators.MaxValueValidator(40)])), ("notas", models.TextField(blank=True)), ("propietario", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="mascotas", to=settings.AUTH_USER_MODEL))]),
        migrations.CreateModel(name="Perfil", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("telefono", models.CharField(max_length=20, validators=[app_usuarios.models.phone_validator])), ("direccion", models.CharField(max_length=180)), ("barrio", models.CharField(max_length=100)), ("correo_verificado", models.BooleanField(default=False)), ("token_creado", models.DateTimeField(default=django.utils.timezone.now)), ("usuario", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="perfil", to=settings.AUTH_USER_MODEL))]),
    ]
