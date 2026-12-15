from django.contrib import admin
from django.urls import include, path
from django.conf import settings
from django.conf.urls.static import static
from app_catalogo.views import inicio
from app_catalogo.admin_views import dashboard

admin.site.site_header = "Patitas del Valle · Administración"
admin.site.site_title = "Administración Patitas"
admin.site.index_title = "Gestión de la tienda y los servicios"

urlpatterns = [path("admin/", admin.site.urls), path("gestion/", dashboard, name="dashboard"), path("", inicio, name="inicio"), path("usuarios/", include("app_usuarios.urls")), path("catalogo/", include("app_catalogo.urls")), path("pedidos/", include("app_pedidos.urls")), path("agenda/", include("app_agenda.urls"))]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

handler403 = "app_catalogo.views.error_403"
handler404 = "app_catalogo.views.error_404"
handler500 = "app_catalogo.views.error_500"
