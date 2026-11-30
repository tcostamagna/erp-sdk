import django_filters

from .models import Comprobante


class ComprobanteFiltro(django_filters.FilterSet):
    fecha_desde = django_filters.DateFilter(field_name="fecha", lookup_expr="gte")
    fecha_hasta = django_filters.DateFilter(field_name="fecha", lookup_expr="lte")
    centro_costo = django_filters.NumberFilter(field_name="items__centro_costo", distinct=True)
    numero = django_filters.NumberFilter(field_name="numero")

    class Meta:
        model = Comprobante
        fields = ["sentido", "estado", "tipo", "tercero"]
