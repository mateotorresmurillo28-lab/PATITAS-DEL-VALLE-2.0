import re
import pytest
from django.urls import reverse
from django.contrib.auth import get_user_model
from app_pedidos.models import Pedido
from app_catalogo.models import Producto
from app_usuarios.models import Perfil, RegistroPendiente

@pytest.mark.django_db
def test_portada_responde(client): assert client.get(reverse("inicio")).status_code==200

@pytest.mark.django_db
def test_registro_crea_cuenta_solo_despues_del_codigo(client,mailoutbox):
    response=client.post(reverse("usuarios:registro"),{"username":"nuevo","first_name":"Ana","last_name":"Paz","email":"ana@example.test","confirm_email":"ana@example.test","telefono":"3001234567","direccion":"Calle 1","barrio":"Centro","password1":"Segura123456!","password2":"Segura123456!"})
    assert response.status_code==302 and response.url==reverse("usuarios:verificar_registro") and len(mailoutbox)==1
    assert not get_user_model().objects.filter(username="nuevo").exists()
    pending=RegistroPendiente.objects.get(username="nuevo")
    code=re.search(r"(?<!\d)\d{6}(?!\d)",mailoutbox[0].body).group()
    verified=client.post(reverse("usuarios:verificar_registro"),{"codigo":code})
    user=get_user_model().objects.get(username="nuevo")
    assert verified.status_code==302 and verified.url==reverse("usuarios:login") and user.is_active
    assert user.check_password("Segura123456!") and user.perfil.correo_verificado
    assert Perfil.objects.filter(usuario=user).exists() and not RegistroPendiente.objects.filter(pk=pending.pk).exists()

@pytest.mark.django_db
def test_carrito_agrega_producto(client,product):
    response=client.post(reverse("pedidos:agregar",args=[product.pk]),{"cantidad":"2"})
    assert response.status_code==302 and client.session["carrito"][str(product.pk)]["cantidad"]==2

@pytest.mark.django_db
def test_compra_actualiza_stock_y_guarda_snapshot(client,user,product):
    client.force_login(user); client.post(reverse("pedidos:agregar",args=[product.pk]),{"cantidad":"2"})
    response=client.post(reverse("pedidos:checkout"),{"direccion_entrega":"Calle 1 #2-3","metodo_pago":"contraentrega","notas":""})
    product.refresh_from_db(); order=Pedido.objects.get(cliente=user)
    assert response.status_code==302 and product.stock==6 and order.detalles.get().nombre_producto==product.nombre

@pytest.mark.django_db
def test_stock_cambiado_impide_checkout(client,user,product):
    client.force_login(user); client.post(reverse("pedidos:agregar",args=[product.pk]),{"cantidad":"8"}); Producto.objects.filter(pk=product.pk).update(stock=2)
    client.post(reverse("pedidos:checkout"),{"direccion_entrega":"Calle 1","metodo_pago":"contraentrega"})
    assert Pedido.objects.filter(cliente=user).count()==0

@pytest.mark.django_db
def test_enlace_ya_no_activa_registros_por_codigo(client):
    from django.utils.http import urlsafe_base64_encode
    from django.utils.encoding import force_bytes
    from app_usuarios.tokens import account_activation_token
    user=get_user_model().objects.create_user(username="inactivo",password="Seguro12345!",email="i@example.test",is_active=False)
    uid=urlsafe_base64_encode(force_bytes(user.pk)); token=account_activation_token.make_token(user)
    response=client.get(reverse("usuarios:activar",kwargs={"uidb64":uid,"token":token})); user.refresh_from_db()
    assert response.status_code==302 and not user.is_active

@pytest.mark.django_db
def test_recuperacion_contrasena_envia_correo(client,user,mailoutbox):
    response=client.post(reverse("usuarios:password_reset"),{"email":user.email})
    assert response.status_code==302 and len(mailoutbox)==1

@pytest.mark.django_db
def test_solicitar_cita_con_mascota_propia(client,user,pet,service):
    from datetime import timedelta
    from django.utils import timezone
    from app_agenda.models import Cita
    slot=timezone.localtime(timezone.now()+timedelta(days=2))
    while slot.weekday()>5: slot+=timedelta(days=1)
    slot=slot.replace(hour=10,minute=0,second=0,microsecond=0)
    client.force_login(user)
    response=client.post(reverse("agenda:mis_citas"),{"servicio":service.pk,"mascota":pet.pk,"inicio":slot.strftime("%Y-%m-%dT%H:%M"),"observaciones":""})
    assert response.status_code==302 and Cita.objects.filter(cliente=user,mascota=pet,servicio=service).exists()
