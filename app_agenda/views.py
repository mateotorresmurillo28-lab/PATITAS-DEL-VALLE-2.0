from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from app_usuarios.models import Mascota
from app_catalogo.models import Servicio
from .forms import CitaForm
from .models import Cita

@login_required
def mis_citas(request):
    form=CitaForm(request.POST or None)
    form.fields["mascota"].queryset=Mascota.objects.filter(propietario=request.user)
    form.fields["servicio"].queryset=Servicio.objects.filter(activo=True)
    if request.method=="POST" and form.is_valid():
        cita=form.save(commit=False); cita.cliente=request.user
        try:
            with transaction.atomic():
                cita.servicio=Servicio.objects.select_for_update().get(pk=cita.servicio_id)
                cita.save()
        except ValidationError as exc: form.add_error(None,exc)
        else: messages.success(request,"Cita solicitada."); return redirect("agenda:mis_citas")
    return render(request,"agenda/mis_citas.html",{"form":form,"citas":Cita.objects.filter(cliente=request.user).select_related("mascota","servicio")})

@login_required
def cancelar(request, cita_id):
    cita=get_object_or_404(Cita,pk=cita_id,cliente=request.user)
    if request.method=="POST" and cita.estado in ("solicitada","confirmada") and cita.inicio>timezone.now():
        cita.estado="cancelada"; cita.save(update_fields=("estado",)); messages.success(request,"Cita cancelada.")
    return redirect("agenda:mis_citas")
