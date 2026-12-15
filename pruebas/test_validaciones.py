import pytest
from django.core.exceptions import ValidationError
from app_catalogo.models import Producto, Categoria
from app_usuarios.forms import RegistroForm
from app_pedidos.cart import Carrito
from django.test import RequestFactory
from django.contrib.sessions.middleware import SessionMiddleware

pytestmark = pytest.mark.django_db

@pytest.mark.parametrize("email",["bad","sin-arroba.test","@ejemplo.com"],ids=["sin-arroba","sin-dominio","sin-usuario"])
def test_email_invalido_rechazado(email):
    form=RegistroForm(data={"username":"nuevo","first_name":"Ana","last_name":"Paz","email":email,"telefono":"3001234567","direccion":"Calle 1","barrio":"Centro","password1":"Segura123456!","password2":"Segura123456!"})
    assert not form.is_valid()

def test_campos_solo_espacios_rechazados():
    form=RegistroForm(data={"username":"   ","first_name":"Ana","last_name":"Paz","email":"a@example.test","telefono":"3001234567","direccion":"Calle 1","barrio":"Centro","password1":"Segura123456!","password2":"Segura123456!"})
    assert not form.is_valid()

def test_claves_distintas_rechazadas():
    form=RegistroForm(data={"username":"nuevo","first_name":"Ana","last_name":"Paz","email":"a@example.test","telefono":"3001234567","direccion":"Calle 1","barrio":"Centro","password1":"Segura123456!","password2":"OtraSegura123!"})
    assert not form.is_valid()

def test_correo_duplicado_rechazado(user):
    form=RegistroForm(data={"username":"otro","first_name":"Ana","last_name":"Paz","email":user.email,"telefono":"3001234567","direccion":"Calle 1","barrio":"Centro","password1":"Segura123456!","password2":"Segura123456!"})
    assert not form.is_valid() and "email" in form.errors

def test_precio_producto_debe_ser_positivo(db):
    category=Categoria.objects.create(nombre="Juguetes",slug="juguetes")
    product=Producto(nombre="Pelota",slug="pelota",descripcion="",precio="0",categoria=category)
    with pytest.raises(ValidationError): product.full_clean()

def test_usuario_guarda_contrasena_con_hash(user): assert user.check_password("Seguro12345!")

@pytest.mark.parametrize("quantity",[0,-1],ids=["cero","negativo"])
def test_carrito_rechaza_cantidad_no_positiva(product,quantity):
    request=RequestFactory().get("/"); SessionMiddleware(lambda r:None).process_request(request); request.session.save()
    with pytest.raises(ValidationError): Carrito(request).agregar(product.pk,quantity)
