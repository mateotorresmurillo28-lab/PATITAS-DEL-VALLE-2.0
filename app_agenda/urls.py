from django.urls import path
from . import views
app_name="agenda"
urlpatterns=[path("",views.mis_citas,name="mis_citas"),path("<int:cita_id>/cancelar/",views.cancelar,name="cancelar")]
