from django.contrib.auth.decorators import user_passes_test
from django.db.models import Sum
from django.shortcuts import render
from django.contrib.auth import get_user_model
from app_catalogo.models import Producto, Servicio
from app_pedidos.models import Pedido
from app_agenda.models import Cita
from .permisos import es_administrador

@user_passes_test(es_administrador, login_url="usuarios:login")
def dashboard(request):
    User=get_user_model()
    return render(request,"admin_panel/dashboard.html",{
        "usuarios":User.objects.count(),"clientes":User.objects.filter(is_staff=False).count(),"productos":Producto.objects.count(),"servicios":Servicio.objects.count(),"pedidos":Pedido.objects.count(),
        "pendientes":Pedido.objects.filter(estado="pendiente").count(),"citas_pendientes":Cita.objects.filter(estado="solicitada").count(),"agotados":Producto.objects.filter(stock=0).count(),"stock_bajo":Producto.objects.filter(stock__gt=0,stock__lt=5).count(),
        "ventas":Pedido.objects.filter(estado__in=("confirmado","preparando","enviado","entregado")).aggregate(total=Sum("total"))["total"] or 0,
        "pedidos_recientes":Pedido.objects.select_related("cliente").order_by("-creado")[:8],"citas_recientes":Cita.objects.select_related("cliente","mascota","servicio").order_by("-creada")[:8],
    })
