from datetime import timedelta
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

class Cita(models.Model):
    ESTADOS=[("solicitada","Solicitada"),("confirmada","Confirmada"),("completada","Completada"),("cancelada","Cancelada")]
    cliente=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT,related_name="citas")
    mascota=models.ForeignKey("app_usuarios.Mascota",on_delete=models.PROTECT,related_name="citas")
    servicio=models.ForeignKey("app_catalogo.Servicio",on_delete=models.PROTECT,related_name="citas")
    inicio=models.DateTimeField()
    estado=models.CharField(max_length=12,choices=ESTADOS,default="solicitada")
    observaciones=models.TextField(blank=True)
    creada=models.DateTimeField(auto_now_add=True)
    class Meta: ordering=("inicio",)
    def clean(self):
        if self.mascota_id and self.cliente_id and self.mascota.propietario_id != self.cliente_id: raise ValidationError({"mascota":"Debes seleccionar una mascota propia."})
        if not self.inicio: return
        local=timezone.localtime(self.inicio)
        if local.weekday() > 5: raise ValidationError({"inicio":"La atención es de lunes a sábado."})
        if local.hour < 8 or local.hour >= 17 or local.minute not in (0,30) or local.second or local.microsecond: raise ValidationError({"inicio":"Horario permitido: 8:00 a 17:00, en punto o y media."})
        if self._state.adding and self.inicio < timezone.now()+timedelta(hours=1): raise ValidationError({"inicio":"Solicita la cita con al menos una hora de anticipación."})
        duration=self.servicio.duracion_minutos if self.servicio_id else 60
        if local.hour * 60 + local.minute + duration > 17 * 60:
            raise ValidationError({"inicio":"La cita debe terminar antes de las 5:00 p. m."})
        end=self.inicio+timedelta(minutes=duration)
        candidates=Cita.objects.filter(servicio_id=self.servicio_id,estado__in=("solicitada","confirmada"),inicio__lt=end)
        if self.pk: candidates=candidates.exclude(pk=self.pk)
        for existing in candidates.select_related("servicio"):
            existing_end=existing.inicio+timedelta(minutes=existing.servicio.duracion_minutos)
            if existing_end > self.inicio:
                raise ValidationError({"inicio":"Ya hay una reserva activa para este servicio en ese horario."})
    def save(self,*args,**kwargs):
        update_fields=kwargs.get("update_fields")
        if not update_fields or {"inicio","servicio","mascota","cliente"}.intersection(update_fields): self.full_clean()
        return super().save(*args,**kwargs)
    def __str__(self): return f"{self.servicio} · {self.inicio:%d/%m/%Y %H:%M}"
