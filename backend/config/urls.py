from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "SDK Ingeniería · ERP (back-office)"
admin.site.site_title = "ERP SDK"

# Las rutas de la API van SIN barra final: Next.js la quita al reenviar /api/*.
urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/", include("core.urls")),
    path("api/maestros/", include("maestros.urls")),
    path("api/administracion/", include("administracion.urls")),
]
