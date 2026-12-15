from django.urls import path, reverse_lazy
from django.contrib.auth import views as auth_views
from . import views

app_name = "usuarios"
urlpatterns = [
    path("registro/", views.registro, name="registro"),
    path("registro/verificar/", views.verificar_registro, name="verificar_registro"),
    path("registro/reenviar-codigo/", views.reenviar_codigo, name="reenviar_codigo"),
    path("activar/<uidb64>/<token>/", views.activar, name="activar"),
    path("login/", auth_views.LoginView.as_view(template_name="usuarios/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("password-reset/", auth_views.PasswordResetView.as_view(template_name="usuarios/password_reset.html", email_template_name="usuarios/password_reset_email.txt", success_url=reverse_lazy("usuarios:password_reset_done")), name="password_reset"),
    path("password-reset/done/", auth_views.PasswordResetDoneView.as_view(template_name="usuarios/password_reset_done.html"), name="password_reset_done"),
    path("reset/<uidb64>/<token>/", auth_views.PasswordResetConfirmView.as_view(template_name="usuarios/password_reset_confirm.html", success_url=reverse_lazy("usuarios:password_reset_complete")), name="password_reset_confirm"),
    path("reset/done/", auth_views.PasswordResetCompleteView.as_view(template_name="usuarios/password_reset_complete.html"), name="password_reset_complete"),
    path("perfil/", views.perfil, name="perfil"), path("mascotas/", views.mascotas, name="mascotas"),
]
