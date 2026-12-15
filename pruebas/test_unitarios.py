import pytest
from decimal import Decimal
from app_catalogo.models import Producto, Categoria, Servicio
from app_pedidos.models import Pedido, DetallePedido
from app_usuarios.models import Perfil, Mascota

@pytest.mark.parametrize("stock,expected",[(0,"agotado"),(4,"bajo"),(5,"disponible")])
def test_estado_stock(stock,product,expected):
    product.stock=stock
    assert product.estado_stock==expected

def test_producto_string(product): assert str(product)=="Concentrado"
def test_categoria_string(product): assert str(product.categoria)=="Alimentos"
def test_servicio_string(service): assert str(service)=="Peluquería"
def test_perfil_string(user): assert str(user.perfil)=="Ana Pérez"
def test_mascota_string(pet,user): assert str(pet)==f"Luna ({user})"

@pytest.mark.django_db
def test_subtotal_del_detalle(user,product):
    order=Pedido.objects.create(cliente=user,metodo_pago="contraentrega",direccion_entrega="Calle 1")
    line=DetallePedido.objects.create(pedido=order,producto=product,nombre_producto=product.nombre,precio_unitario="25000.00",cantidad=2)
    assert line.subtotal==Decimal("50000.00")

def test_precio_servicio(service): assert str(service.precio)=="50000.00"
