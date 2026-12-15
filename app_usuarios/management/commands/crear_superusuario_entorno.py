import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Crea de forma idempotente el administrador definido en variables de entorno."

    def handle(self, *args, **options):
        username = os.environ.get("DJANGO_SUPERUSER_USERNAME", "").strip()
        email = os.environ.get("DJANGO_SUPERUSER_EMAIL", "").strip()
        password = os.environ.get("DJANGO_SUPERUSER_PASSWORD", "")

        if not username or not password:
            self.stdout.write("No se definieron las variables del superusuario; se omite su creación.")
            return

        User = get_user_model()
        existing = User.objects.filter(username__iexact=username).first()
        if existing:
            if not existing.is_superuser:
                raise CommandError(
                    "El nombre de usuario de administración ya pertenece a una cuenta normal. "
                    "Define otro DJANGO_SUPERUSER_USERNAME."
                )
            self.stdout.write(self.style.SUCCESS("El superusuario configurado ya existe."))
            return

        User.objects.create_superuser(username=username, email=email, password=password)
        self.stdout.write(self.style.SUCCESS("Superusuario creado desde las variables de entorno."))
