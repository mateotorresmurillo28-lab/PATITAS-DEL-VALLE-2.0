import django.core.validators
from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL), ("app_catalogo", "0001_initial")]
    operations = [
        migrations.CreateModel(name="Pedido", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("creado", models.DateTimeField(auto_now_add=True)), ("estado", models.CharField(choices=[("pendiente", "Pendiente"), ("confirmado", "Confirmado"), ("preparando", "Preparando"), ("enviado", "Enviado"), ("entregado", "Entregado"), ("cancelado", "Cancelado")], default="pendiente", max_length=16)), ("metodo_pago", models.CharField(choices=[("contraentrega", "Contraentrega"), ("transferencia", "Transferencia")], max_length=20)), ("direccion_entrega", models.CharField(max_length=220)), ("notas", models.TextField(blank=True)), ("total", models.DecimalField(decimal_places=2, default=0, max_digits=12)), ("cliente", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="pedidos", to=settings.AUTH_USER_MODEL))]),
        migrations.CreateModel(name="DetallePedido", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("nombre_producto", models.CharField(max_length=140)), ("precio_unitario", models.DecimalField(decimal_places=2, max_digits=10)), ("cantidad", models.PositiveIntegerField(validators=[django.core.validators.MinValueValidator(1)])), ("pedido", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="detalles", to="app_pedidos.pedido")), ("producto", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="detalles_pedido", to="app_catalogo.producto"))]),
    ]
