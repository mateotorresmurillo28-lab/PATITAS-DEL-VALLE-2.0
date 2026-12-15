from datetime import timedelta
import pytest
from django.urls import reverse
from django.utils import timezone
from django.core.exceptions import ValidationError
from app_agenda.models import Cita

def future_weekday_slot(days=3):
    slot=timezone.localtime(timezone.now()+timedelta(days=days))
    while slot.weekday()>5: slot+=timedelta(days=1)
    return slot.replace(hour=10,minute=0,second=0,microsecond=0)

@pytest.mark.django_db
def test_cliente_no_ve_panel(client,user):
    client.force_login(user); assert client.get(reverse("dashboard")).status_code==302

@pytest.mark.django_db
def test_administrador_ve_panel(client,admin_user):
    client.force_login(admin_user); assert client.get(reverse("dashboard")).status_code==200

@pytest.mark.django_db
def test_pedido_privado(client,user,admin_user):
    from app_pedidos.models import Pedido
    order=Pedido.objects.create(cliente=admin_user,metodo_pago="contraentrega",direccion_entrega="Calle 1")
    client.force_login(user); response=client.get(reverse("pedidos:mis_pedidos"))
    assert response.status_code==200 and list(response.context["pedidos"])==[]

@pytest.mark.django_db
def test_mascota_ajena_no_aparece_en_formulario(client,user,admin_user,service):
    from app_usuarios.models import Mascota
    Mascota.objects.create(propietario=admin_user,nombre="Toby",especie="perro",edad=2)
    client.force_login(user); response=client.get(reverse("agenda:mis_citas"))
    assert b"Toby" not in response.content

@pytest.mark.django_db
def test_cita_exige_mascota_propia(user,admin_user,service):
    from app_usuarios.models import Mascota
    other_pet=Mascota.objects.create(propietario=admin_user,nombre="Toby",especie="perro",edad=2)
    slot=future_weekday_slot()
    with pytest.raises(ValidationError): Cita.objects.create(cliente=user,mascota=other_pet,servicio=service,inicio=slot)

@pytest.mark.django_db
def test_citas_solo_dias_lunes_a_sabado(user,pet,service):
    slot=timezone.localtime(timezone.now()+timedelta(days=1))
    while slot.weekday()!=6: slot+=timedelta(days=1)
    slot=slot.replace(hour=10,minute=0,second=0,microsecond=0)
    with pytest.raises(ValidationError): Cita.objects.create(cliente=user,mascota=pet,servicio=service,inicio=slot)

@pytest.mark.django_db
def test_cliente_no_cancela_cita_ajena(client,user,admin_user,service):
    from app_usuarios.models import Mascota
    other_pet=Mascota.objects.create(propietario=admin_user,nombre="Toby",especie="perro",edad=2)
    slot=future_weekday_slot()
    appointment=Cita.objects.create(cliente=admin_user,mascota=other_pet,servicio=service,inicio=slot)
    client.force_login(user); response=client.post(reverse("agenda:cancelar",args=[appointment.pk])); appointment.refresh_from_db()
    assert response.status_code==404 and appointment.estado=="solicitada"

@pytest.mark.django_db
def test_regresion_carrito_no_compra_stock_obsoleto(client,user,product):
    from app_catalogo.models import Producto
    from app_pedidos.models import Pedido
    client.force_login(user); client.post(reverse("pedidos:agregar",args=[product.pk]),{"cantidad":"8"}); Producto.objects.filter(pk=product.pk).update(stock=1)
    client.post(reverse("pedidos:checkout"),{"direccion_entrega":"Calle 1","metodo_pago":"contraentrega"})
    assert not Pedido.objects.filter(cliente=user).exists()
