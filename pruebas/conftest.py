import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from app_catalogo.models import Categoria, Producto, Servicio
from app_usuarios.models import Perfil, Mascota

@pytest.fixture
def user(db):
    User=get_user_model(); u=User.objects.create_user(username="cliente",password="Seguro12345!",email="cliente@example.test",first_name="Ana",last_name="Pérez")
    Perfil.objects.create(usuario=u,telefono="3001234567",direccion="Calle 1",barrio="San Fernando")
    group,_=Group.objects.get_or_create(name="Cliente"); u.groups.add(group)
    return u

@pytest.fixture
def admin_user(db): return get_user_model().objects.create_superuser(username="admin",password="Seguro12345!",email="admin@example.test")

@pytest.fixture
def product(db):
    category=Categoria.objects.create(nombre="Alimentos",slug="alimentos")
    return Producto.objects.create(nombre="Concentrado",slug="concentrado",descripcion="Alimento completo",precio="25000.00",stock=8,categoria=category)

@pytest.fixture
def service(db): return Servicio.objects.create(nombre="Peluquería",slug="peluqueria",descripcion="Baño y corte",precio="50000.00",duracion_minutos=60)

@pytest.fixture
def pet(db,user): return Mascota.objects.create(propietario=user,nombre="Luna",especie="perro",edad=3)
