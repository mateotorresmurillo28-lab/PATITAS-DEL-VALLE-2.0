from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL), ("app_catalogo", "0001_initial"), ("app_usuarios", "0001_initial")]
    operations = [
        migrations.CreateModel(name="Cita", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("inicio", models.DateTimeField()), ("estado", models.CharField(choices=[("solicitada", "Solicitada"), ("confirmada", "Confirmada"), ("completada", "Completada"), ("cancelada", "Cancelada")], default="solicitada", max_length=12)), ("observaciones", models.TextField(blank=True)), ("creada", models.DateTimeField(auto_now_add=True)), ("cliente", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="citas", to=settings.AUTH_USER_MODEL)), ("mascota", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="citas", to="app_usuarios.mascota")), ("servicio", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="citas", to="app_catalogo.servicio"))], options={"ordering": ("inicio",)}),
    ]
