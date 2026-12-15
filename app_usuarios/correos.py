import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from django.conf import settings
from django.core.mail import send_mail


class ErrorEnvioCodigo(Exception):
    """El proveedor de correo no confirmó el envío del código."""


def enviar_codigo_verificacion(email, nombre, codigo):
    asunto = "Tu código de verificación · Patitas del Valle"
    cuerpo = (
        f"Hola {nombre},\n\nTu código para verificar el correo es: {codigo}\n\n"
        "Vence en 10 minutos y solo puede usarse una vez. "
        "Si no solicitaste una cuenta, ignora este mensaje."
    )

    if settings.RESEND_API_KEY:
        solicitud = Request(
            "https://api.resend.com/emails",
            data=json.dumps({
                "from": settings.DEFAULT_FROM_EMAIL,
                "to": [email],
                "subject": asunto,
                "text": cuerpo,
            }).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {settings.RESEND_API_KEY}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urlopen(solicitud, timeout=15) as respuesta:
                resultado = json.loads(respuesta.read().decode("utf-8"))
        except HTTPError as error:
            detalle = error.read().decode("utf-8", errors="replace")
            raise ErrorEnvioCodigo(f"Resend devolvió HTTP {error.code}: {detalle}") from error
        except (URLError, TimeoutError, OSError) as error:
            raise ErrorEnvioCodigo("No se pudo conectar con el servicio de correo.") from error
        if not resultado.get("id"):
            raise ErrorEnvioCodigo("El servicio de correo no confirmó el envío.")
        return

    backend_consola = "django.core.mail.backends.console.EmailBackend"
    backend_smtp = "django.core.mail.backends.smtp.EmailBackend"
    if settings.EMAIL_BACKEND == backend_consola:
        raise ErrorEnvioCodigo("El backend de consola no puede verificar cuentas.")
    if settings.EMAIL_BACKEND == backend_smtp and not all((
        settings.EMAIL_HOST, settings.EMAIL_HOST_USER, settings.EMAIL_HOST_PASSWORD,
    )):
        raise ErrorEnvioCodigo("Configura RESEND_API_KEY o las credenciales SMTP.")
    try:
        enviados = send_mail(
            asunto, cuerpo, settings.DEFAULT_FROM_EMAIL, [email], fail_silently=False,
        )
    except Exception as error:
        raise ErrorEnvioCodigo("No se pudo enviar el código por SMTP.") from error
    if enviados != 1:
        raise ErrorEnvioCodigo("El servidor SMTP no confirmó el envío.")
