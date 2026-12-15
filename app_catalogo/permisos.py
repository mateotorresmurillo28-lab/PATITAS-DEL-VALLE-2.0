from django.contrib.auth.decorators import user_passes_test
def es_administrador(user): return user.is_authenticated and (user.is_superuser or user.groups.filter(name="Administrador").exists())
administrador_requerido=user_passes_test(es_administrador,login_url="usuarios:login")
