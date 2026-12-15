from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand

class Command(BaseCommand):
    help = "Crea los grupos Cliente y Administrador con permisos separados."
    def handle(self, *args, **options):
        cliente, _ = Group.objects.get_or_create(name="Cliente")
        cliente.permissions.clear()
        admin, _ = Group.objects.get_or_create(name="Administrador")
        permissions = Permission.objects.filter(content_type__app_label__in=("auth", "app_usuarios", "app_catalogo", "app_pedidos", "app_agenda"))
        admin.permissions.set(permissions)
        self.stdout.write(self.style.SUCCESS("Roles Cliente y Administrador configurados."))
