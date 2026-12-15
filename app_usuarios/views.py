import secrets
from datetime import timedelta

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model, login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.hashers import check_password, make_password
from django.contrib.auth.models import Group
from django.core.mail import send_mail
from django.db import IntegrityError, transaction
from django.shortcuts import redirect, render
from django.utils import timezone

from .forms import CodigoVerificacionForm, MascotaForm, PerfilForm, RegistroForm
from .models import Mascota, Perfil, RegistroPendiente

User = get_user_model()
CODE_TTL = timedelta(minutes=10)
RESEND_WAIT = timedelta(seconds=60)
MAX_CODE_ATTEMPTS = 5


def _email_is_configured():
    return all((settings.EMAIL_HOST, settings.EMAIL_HOST_USER, settings.EMAIL_HOST_PASSWORD, settings.DEFAULT_FROM_EMAIL))


def registro(request):
    # Retira solicitudes vencidas para que el correo y usuario puedan volver a registrarse.
    RegistroPendiente.objects.filter(expira__lte=timezone.now()).delete()
    if request.method == "POST":
        form = RegistroForm(request.POST)
        if form.is_valid():
            if not _email_is_configured():
                messages.error(request, "El envío de correo no está configurado. Contacta al administrador e inténtalo más tarde.")
            else:
                data = form.cleaned_data
                now = timezone.now()
                code = f"{secrets.randbelow(1_000_000):06d}"
                pending, _ = RegistroPendiente.objects.update_or_create(
                    email=data["email"],
                    defaults={
                        "username": data["username"], "first_name": data["first_name"],
                        "last_name": data["last_name"], "password_hash": form.save(commit=False).password,
                        "telefono": data["telefono"], "direccion": data["direccion"], "barrio": data["barrio"],
                        "codigo_hash": make_password(code), "creado": now, "expira": now + CODE_TTL,
                        "intentos": 0, "usado": False,
                    },
                )
                try:
                    send_mail(
                        "Tu código de verificación · Patitas del Valle",
                        f"Hola {data['first_name']},\n\nTu código para verificar el correo es: {code}\n\nVence en 10 minutos y solo puede usarse una vez. Si no solicitaste esta cuenta, ignora este mensaje.",
                        settings.DEFAULT_FROM_EMAIL, [data["email"]], fail_silently=False,
                    )
                except Exception:
                    pending.delete()
                    messages.error(request, "No se pudo enviar el correo. Verifica la configuración SMTP o inténtalo más tarde.")
                else:
                    request.session["registro_pendiente_id"] = pending.pk
                    messages.success(request, "Enviamos un código de verificación a tu correo. Vence en 10 minutos.")
                    return redirect("usuarios:verificar_registro")
    else:
        form = RegistroForm()
    return render(request, "usuarios/registro.html", {"form": form})


def verificar_registro(request):
    pending_id = request.session.get("registro_pendiente_id")
    pending = RegistroPendiente.objects.filter(pk=pending_id, usado=False).first() if pending_id else None
    if not pending:
        request.session.pop("registro_pendiente_id", None)
        messages.error(request, "No hay una verificación pendiente. Completa el formulario de registro.")
        return redirect("usuarios:registro")

    if request.method == "POST":
        form = CodigoVerificacionForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                pending = RegistroPendiente.objects.select_for_update().filter(pk=pending.pk).first()
                if pending is None or pending.usado:
                    messages.error(request, "Este código ya fue utilizado. Solicita uno nuevo.")
                elif timezone.now() >= pending.expira:
                    messages.error(request, "El código venció. Puedes solicitar uno nuevo.")
                elif pending.intentos >= MAX_CODE_ATTEMPTS:
                    messages.error(request, "Se alcanzó el máximo de intentos. Solicita un código nuevo.")
                elif not check_password(form.cleaned_data["codigo"], pending.codigo_hash):
                    pending.intentos += 1
                    pending.save(update_fields=["intentos"])
                    messages.error(request, "El código no es correcto. Revisa el correo e inténtalo de nuevo.")
                else:
                    try:
                        with transaction.atomic():
                            user = User(
                                username=pending.username, first_name=pending.first_name,
                                last_name=pending.last_name, email=pending.email,
                                password=pending.password_hash, is_active=True,
                            )
                            user.save(force_insert=True)
                            Perfil.objects.create(
                                usuario=user, telefono=pending.telefono,
                                direccion=pending.direccion, barrio=pending.barrio,
                                correo_verificado=True,
                            )
                            cliente, _ = Group.objects.get_or_create(name="Cliente")
                            user.groups.add(cliente)
                            pending.usado = True
                            pending.save(update_fields=["usado"])
                    except IntegrityError:
                        messages.error(request, "El usuario o correo ya fue registrado. Intenta iniciar sesión.")
                    else:
                        pending.delete()
                        request.session.pop("registro_pendiente_id", None)
                        messages.success(request, "Correo verificado y cuenta creada. Ya puedes iniciar sesión.")
                        return redirect("usuarios:login")
    else:
        form = CodigoVerificacionForm()
    return render(request, "usuarios/verificar_registro.html", {"form": form, "email": pending.email})


def reenviar_codigo(request):
    if request.method != "POST":
        return redirect("usuarios:verificar_registro")
    pending_id = request.session.get("registro_pendiente_id")
    pending = RegistroPendiente.objects.filter(pk=pending_id, usado=False).first() if pending_id else None
    if not pending:
        messages.error(request, "No hay una verificación pendiente. Completa el formulario de registro.")
        return redirect("usuarios:registro")
    now = timezone.now()
    if now < pending.creado + RESEND_WAIT:
        messages.error(request, "Espera un minuto antes de solicitar otro código.")
        return redirect("usuarios:verificar_registro")
    if not _email_is_configured():
        messages.error(request, "El envío de correo no está configurado. Contacta al administrador.")
        return redirect("usuarios:verificar_registro")

    code = f"{secrets.randbelow(1_000_000):06d}"
    pending.codigo_hash = make_password(code)
    pending.creado = now
    pending.expira = now + CODE_TTL
    pending.intentos = 0
    pending.save(update_fields=["codigo_hash", "creado", "expira", "intentos"])
    try:
        send_mail(
            "Tu nuevo código de verificación · Patitas del Valle",
            f"Hola {pending.first_name},\n\nTu nuevo código es: {code}\n\nVence en 10 minutos y solo puede usarse una vez.",
            settings.DEFAULT_FROM_EMAIL, [pending.email], fail_silently=False,
        )
    except Exception:
        messages.error(request, "No se pudo enviar el código. Inténtalo más tarde.")
    else:
        messages.success(request, "Enviamos un nuevo código a tu correo. El anterior dejó de ser válido.")
    return redirect("usuarios:verificar_registro")


def activar(request, uidb64, token):
    # La activación ahora se realiza exclusivamente introduciendo el código enviado al correo.
    messages.info(request, "Para crear una cuenta nueva debes verificar el código enviado a tu correo.")
    return redirect("usuarios:login")


@login_required
def mascotas(request):
    if request.method == "POST":
        form = MascotaForm(request.POST)
        if form.is_valid():
            mascota = form.save(commit=False)
            mascota.propietario = request.user
            mascota.save()
            messages.success(request, "Mascota registrada.")
            return redirect("usuarios:mascotas")
    else:
        form = MascotaForm()
    return render(request, "usuarios/mascotas.html", {"form": form, "mascotas": request.user.mascotas.all()})


@login_required
def perfil(request):
    profile, _ = Perfil.objects.get_or_create(
        usuario=request.user,
        defaults={"telefono": "0000000000", "direccion": "Pendiente de completar", "barrio": "Pendiente"},
    )
    if request.method == "POST":
        form = PerfilForm(request.POST, instance=profile)
    else:
        form = PerfilForm(instance=profile)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Perfil actualizado.")
        return redirect("usuarios:perfil")
    return render(request, "usuarios/perfil.html", {"form": form})
