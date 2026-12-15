from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from decimal import Decimal

class Pedido(models.Model):
    ESTADOS = [("pendiente", "Pendiente"), ("confirmado", "Confirmado"), ("preparando", "Preparando"), ("enviado", "Enviado"), ("entregado", "Entregado"), ("cancelado", "Cancelado")]
    PAGOS = [("contraentrega", "Contraentrega"), ("transferencia", "Transferencia")]
    cliente = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="pedidos")
    creado = models.DateTimeField(auto_now_add=True)
    estado = models.CharField(max_length=16, choices=ESTADOS, default="pendiente")
    metodo_pago = models.CharField(max_length=20, choices=PAGOS)
    direccion_entrega = models.CharField(max_length=220)
    notas = models.TextField(blank=True)
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    def __str__(self): return f"Pedido #{self.pk} · {self.cliente}"

class DetallePedido(models.Model):
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name="detalles")
    producto = models.ForeignKey("app_catalogo.Producto", on_delete=models.PROTECT, related_name="detalles_pedido")
    nombre_producto = models.CharField(max_length=140)
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    cantidad = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    @property
    def subtotal(self): return Decimal(self.precio_unitario) * self.cantidad
