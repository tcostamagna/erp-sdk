from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import BasePermission
from rest_framework.response import Response

from .filtros import ComprobanteFiltro
from .models import Comprobante
from .serializers import AnulacionSerializer, ComprobanteAltaSerializer, ComprobanteSerializer
from .servicios import anular_comprobante


class PuedeAnular(BasePermission):
    message = "Tu rol no permite anular comprobantes."

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated
                    and request.user.has_perm("administracion.anular_comprobante"))


class ComprobanteViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, mixins.CreateModelMixin,
                         viewsets.GenericViewSet):
    """Alta, consulta y anulación. No hay edición ni borrado: se anula y se vuelve a cargar."""

    queryset = (
        Comprobante.objects.select_related("tercero")
        .prefetch_related("items__centro_costo", "items__rubro", "items__subrubro", "impuestos")
    )
    filterset_class = ComprobanteFiltro
    search_fields = ["tercero__razon_social", "tercero__cuit"]
    ordering_fields = ["fecha", "total", "creado"]

    def get_serializer_class(self):
        return ComprobanteAltaSerializer if self.action == "create" else ComprobanteSerializer

    def create(self, request, *args, **kwargs):
        alta = ComprobanteAltaSerializer(data=request.data, context=self.get_serializer_context())
        alta.is_valid(raise_exception=True)
        comprobante = alta.save()
        return Response(ComprobanteSerializer(comprobante).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], permission_classes=[PuedeAnular])
    def anular(self, request, pk=None):
        datos = AnulacionSerializer(data=request.data)
        datos.is_valid(raise_exception=True)
        comprobante = anular_comprobante(self.get_object(), datos.validated_data["motivo"], request.user)
        return Response(ComprobanteSerializer(comprobante).data)
