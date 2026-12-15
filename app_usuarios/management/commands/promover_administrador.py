from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand, CommandError

class Command(BaseCommand):
    help = "Da acceso administrativo a una cuenta existente indicada por nombre de usuario."
    def add_arguments(self, parser): parser.add_argument("username")
    def handle(self, *args, **options):
        User=get_user_model()
        try: user=User.objects.get(username=options["username"])
        except User.DoesNotExist: raise CommandError("No existe ese usuario.")
        group=Group.objects.filter(name="Administrador").first()
        if not group: raise CommandError("Ejecuta primero: python manage.py configurar_roles")
        user.groups.add(group); user.is_staff=True; user.save(update_fields=("is_staff",))
        self.stdout.write(self.style.SUCCESS(f"Acceso administrativo habilitado para {user.username}."))
