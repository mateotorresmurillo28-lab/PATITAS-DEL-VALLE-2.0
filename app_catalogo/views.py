from django.db.models import Q
from django.shortcuts import get_object_or_404, render
from .models import Categoria, Producto, Servicio

def inicio(request):
    return render(request, "inicio.html", {"productos": Producto.objects.filter(activo=True, destacado=True)[:4], "categorias": Categoria.objects.filter(activa=True)[:6], "servicios": Servicio.objects.filter(activo=True)[:3]})

def productos(request):
    qs = Producto.objects.filter(activo=True).select_related("categoria")
    q = request.GET.get("q", "").strip()
    categoria = request.GET.get("categoria", "")
    if q: qs = qs.filter(Q(nombre__icontains=q) | Q(descripcion__icontains=q))
    if categoria: qs = qs.filter(categoria__slug=categoria)
    return render(request, "catalogo/productos.html", {"productos": qs, "categorias": Categoria.objects.filter(activa=True), "q": q, "categoria_actual": categoria})

def detalle_producto(request, slug): return render(request, "catalogo/detalle.html", {"producto": get_object_or_404(Producto, slug=slug, activo=True)})
def servicios(request): return render(request, "catalogo/servicios.html", {"servicios": Servicio.objects.filter(activo=True)})
def error_403(request, exception=None): return render(request, "errors/403.html", status=403)
def error_404(request, exception=None): return render(request, "errors/404.html", status=404)
def error_500(request): return render(request, "errors/500.html", status=500)
