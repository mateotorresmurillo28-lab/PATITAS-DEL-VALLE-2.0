from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.utils import timezone
from datetime import timedelta
from django.utils.text import slugify
from app_catalogo.models import Categoria, Producto, Servicio
from app_usuarios.models import Perfil, Mascota
from app_pedidos.models import Pedido, DetallePedido
from app_agenda.models import Cita

class Command(BaseCommand):
    help="Carga categorías, productos y servicios ficticios de demostración."
    def handle(self,*args,**options):
        categories={name:Categoria.objects.get_or_create(nombre=name,defaults={"slug":slugify(name)})[0] for name in ("Alimentos","Accesorios","Juguetes","Higiene","Salud","Camas y descanso")}
        examples=[("Alimento natural para perro","Alimentos",68000,12), ("Arnés paseo seguro","Accesorios",42000,7), ("Pelota resistente","Juguetes",18000,3), ("Shampoo piel sensible","Higiene",32000,9)]
        for name,category,price,stock in examples:
            slug=slugify(name)
            Producto.objects.get_or_create(slug=slug,defaults={"nombre":name,"descripcion":"Producto de demostración para el bienestar de tu mascota.","precio":price,"stock":stock,"categoria":categories[category],"destacado":True})
        for name,price,minutes in (("Peluquería",55000,60),("Consulta veterinaria",75000,30),("Paseo",25000,60)):
            Servicio.objects.get_or_create(slug=slugify(name),defaults={"nombre":name,"descripcion":"Servicio de ejemplo brindado con cuidado y atención.","precio":price,"duracion_minutos":minutes})
        User=get_user_model()
        demo,created=User.objects.get_or_create(username="cliente_demo",defaults={"first_name":"Cliente","last_name":"Demostración","email":"cliente-demo@example.test","is_active":False})
        if created: demo.set_unusable_password(); demo.save(update_fields=("password",))
        customer_group,_=Group.objects.get_or_create(name="Cliente")
        demo.groups.add(customer_group)
        Perfil.objects.get_or_create(usuario=demo,defaults={"telefono":"3000000000","direccion":"Dirección ficticia 123","barrio":"Barrio Demo"})
        pet,_=Mascota.objects.get_or_create(propietario=demo,nombre="Luna Demo",defaults={"especie":"perro","raza":"Criolla","edad":3})
        product=Producto.objects.get(slug=slugify("Pelota resistente"))
        order,created=Pedido.objects.get_or_create(cliente=demo,estado="cancelado",direccion_entrega="Dirección ficticia 123",defaults={"metodo_pago":"contraentrega","total":product.precio})
        if created: DetallePedido.objects.create(pedido=order,producto=product,nombre_producto=product.nombre,precio_unitario=product.precio,cantidad=1)
        service=Servicio.objects.get(slug=slugify("Peluquería"))
        if not Cita.objects.filter(cliente=demo,servicio=service).exists():
            slot=timezone.localtime(timezone.now()+timedelta(days=1)).replace(hour=10,minute=0,second=0,microsecond=0)
            for _ in range(21):
                if slot.weekday()<6:
                    try: Cita.objects.create(cliente=demo,mascota=pet,servicio=service,inicio=slot,observaciones="Cita ficticia de demostración."); break
                    except ValidationError: pass
                slot+=timedelta(days=1)
        self.stdout.write(self.style.SUCCESS("Datos ficticios cargados. cliente_demo está inactivo y tiene contraseña inutilizable; administra la muestra desde el panel."))
