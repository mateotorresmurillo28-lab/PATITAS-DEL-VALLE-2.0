from django.contrib import admin
from .models import Pedido, DetallePedido
class DetalleInline(admin.TabularInline):
    model=DetallePedido; extra=0; readonly_fields=("nombre_producto","precio_unitario","cantidad"); can_delete=False
    def has_add_permission(self, request, obj=None): return False
@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display=("id","cliente","creado","total","metodo_pago","estado"); list_filter=("estado","metodo_pago","creado"); search_fields=("cliente__username","cliente__email"); inlines=(DetalleInline,)
