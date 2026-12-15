from decimal import Decimal
from django.core.exceptions import ValidationError
from app_catalogo.models import Producto

class Carrito:
    key = "carrito"
    def __init__(self, request):
        self.session = request.session
        self.items = self.session.get(self.key, {})
    def agregar(self, producto, cantidad=1):
        if cantidad < 1: raise ValidationError("La cantidad debe ser positiva.")
        obj = Producto.objects.get(pk=producto) if isinstance(producto, int) else producto
        actual = int(self.items.get(str(obj.pk), {}).get("cantidad", 0))
        if actual + cantidad > obj.stock: raise ValidationError("No hay existencias suficientes.")
        self.items[str(obj.pk)] = {"cantidad": actual + cantidad}
        self.guardar()
    def quitar(self, producto_id): self.items.pop(str(producto_id), None); self.guardar()
    def actualizar(self, producto_id, cantidad):
        if cantidad < 1: raise ValidationError("La cantidad debe ser positiva.")
        obj = Producto.objects.get(pk=producto_id)
        if cantidad > obj.stock: raise ValidationError("No hay existencias suficientes.")
        self.items[str(producto_id)] = {"cantidad": cantidad}; self.guardar()
    def guardar(self): self.session[self.key] = self.items; self.session.modified = True
    def vaciar(self): self.session.pop(self.key, None); self.items = {}; self.session.modified = True
    def lineas(self):
        products = {str(p.pk): p for p in Producto.objects.filter(pk__in=self.items, activo=True)}
        rows=[]
        for pid, data in self.items.items():
            p=products.get(pid)
            if p: rows.append({"producto":p,"cantidad":int(data["cantidad"]),"subtotal":p.precio*int(data["cantidad"])})
        return rows
    @property
    def total(self): return sum((r["subtotal"] for r in self.lineas()), Decimal("0.00"))
    @property
    def cantidad_total(self): return sum(int(v["cantidad"]) for v in self.items.values())
