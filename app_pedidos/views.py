from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from app_catalogo.models import Producto
from .cart import Carrito
from .forms import CheckoutForm
from .models import Pedido, DetallePedido

def carrito(request): return render(request, "pedidos/carrito.html", {"carrito": Carrito(request)})

def agregar(request, producto_id):
    if request.method != "POST": return redirect("catalogo:productos")
    try: Carrito(request).agregar(producto_id, int(request.POST.get("cantidad", 1)))
    except (ValueError, ValidationError, Producto.DoesNotExist) as exc: messages.error(request, str(exc))
    else: messages.success(request, "Producto agregado al carrito.")
    return redirect(request.POST.get("next") or "pedidos:carrito")

def actualizar(request, producto_id):
    if request.method == "POST":
        try: Carrito(request).actualizar(producto_id, int(request.POST.get("cantidad", 0)))
        except (ValueError, ValidationError, Producto.DoesNotExist) as exc: messages.error(request, str(exc))
    return redirect("pedidos:carrito")

def quitar(request, producto_id):
    if request.method == "POST": Carrito(request).quitar(producto_id)
    return redirect("pedidos:carrito")

def vaciar(request):
    if request.method == "POST": Carrito(request).vaciar()
    return redirect("pedidos:carrito")

@login_required
def checkout(request):
    cart=Carrito(request)
    if not cart.items: messages.info(request, "Tu carrito está vacío."); return redirect("pedidos:carrito")
    form=CheckoutForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                lines=cart.lineas()
                # Bloqueo por fila en PostgreSQL; en SQLite atomic conserva la integridad transaccional local.
                locked={str(p.pk):p for p in Producto.objects.select_for_update().filter(pk__in=[x["producto"].pk for x in lines], activo=True)}
                for line in lines:
                    product=locked.get(str(line["producto"].pk))
                    if not product or line["cantidad"] > product.stock: raise ValidationError(f"Stock insuficiente para {line['producto'].nombre}; actualiza el carrito.")
                order=Pedido.objects.create(cliente=request.user, metodo_pago=form.cleaned_data["metodo_pago"], direccion_entrega=form.cleaned_data["direccion_entrega"], notas=form.cleaned_data["notas"])
                total=0
                for line in lines:
                    product=locked[str(line["producto"].pk)]
                    DetallePedido.objects.create(pedido=order, producto=product, nombre_producto=product.nombre, precio_unitario=product.precio, cantidad=line["cantidad"])
                    product.stock -= line["cantidad"]; product.save(update_fields=["stock"])
                    total += product.precio * line["cantidad"]
                order.total=total; order.save(update_fields=["total"])
            cart.vaciar(); messages.success(request, f"Pedido #{order.pk} recibido."); return redirect("pedidos:mis_pedidos")
        except ValidationError as exc: messages.error(request, exc.message)
    return render(request, "pedidos/checkout.html", {"form":form,"carrito":cart})

@login_required
def mis_pedidos(request): return render(request, "pedidos/mis_pedidos.html", {"pedidos":Pedido.objects.filter(cliente=request.user).prefetch_related("detalles")})
