from rest_framework import viewsets

from .models import CentroCosto, Rubro, Tercero
from .serializers import CentroCostoSerializer, RubroSerializer, TerceroSerializer

# Sin DELETE: los maestros se inactivan con PATCH {"activo": false}.
SIN_BORRADO = ["get", "post", "put", "patch", "head", "options"]


class TerceroViewSet(viewsets.ModelViewSet):
    queryset = Tercero.objects.select_related("rubro_default", "subrubro_default")
    serializer_class = TerceroSerializer
    http_method_names = SIN_BORRADO
    filterset_fields = ["es_cliente", "es_proveedor", "activo", "condicion_iva"]
    search_fields = ["razon_social", "cuit"]
    ordering_fields = ["razon_social", "creado"]


class CentroCostoViewSet(viewsets.ModelViewSet):
    queryset = CentroCosto.objects.select_related("cliente")
    serializer_class = CentroCostoSerializer
    http_method_names = SIN_BORRADO
    filterset_fields = ["tipo", "activo", "cliente"]
    search_fields = ["codigo", "nombre"]
    ordering_fields = ["codigo", "tipo", "creado"]


class RubroViewSet(viewsets.ReadOnlyModelViewSet):
    """Catálogo de rubros y subrubros. Se edita desde el back-office (Django admin)."""

    queryset = Rubro.objects.filter(activo=True).prefetch_related("subrubros")
    serializer_class = RubroSerializer
    pagination_class = None
