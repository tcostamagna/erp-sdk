from rest_framework import serializers

from maestros.models import CentroCosto, Rubro, Subrubro, Tercero

from .models import Comprobante, ComprobanteImpuesto, ComprobanteItem, Sentido, TipoComprobante, TipoImpuesto
from .servicios import registrar_comprobante


class ComprobanteItemSerializer(serializers.ModelSerializer):
    centro_costo_codigo = serializers.CharField(source="centro_costo.codigo", read_only=True)
    rubro_nombre = serializers.CharField(source="rubro.nombre", read_only=True, default=None)
    subrubro_nombre = serializers.CharField(source="subrubro.nombre", read_only=True, default=None)

    class Meta:
        model = ComprobanteItem
        fields = [
            "id", "descripcion", "centro_costo", "centro_costo_codigo", "rubro", "rubro_nombre",
            "subrubro", "subrubro_nombre", "neto", "alicuota_iva", "iva",
        ]
        read_only_fields = ["iva"]


class ComprobanteImpuestoSerializer(serializers.ModelSerializer):
    tipo_nombre = serializers.CharField(source="get_tipo_display", read_only=True)

    class Meta:
        model = ComprobanteImpuesto
        fields = ["id", "tipo", "tipo_nombre", "alicuota", "base", "monto", "jurisdiccion"]


class ComprobanteSerializer(serializers.ModelSerializer):
    """Lectura."""

    tipo_nombre = serializers.CharField(source="get_tipo_display", read_only=True)
    sentido_nombre = serializers.CharField(source="get_sentido_display", read_only=True)
    estado_nombre = serializers.CharField(source="get_estado_display", read_only=True)
    tercero_razon_social = serializers.CharField(source="tercero.razon_social", read_only=True)
    tercero_cuit = serializers.CharField(source="tercero.cuit", read_only=True)
    letra = serializers.CharField(read_only=True)
    signo = serializers.IntegerField(read_only=True)
    numero_formateado = serializers.CharField(read_only=True)
    items = ComprobanteItemSerializer(many=True, read_only=True)
    impuestos = ComprobanteImpuestoSerializer(many=True, read_only=True)

    class Meta:
        model = Comprobante
        fields = [
            "id", "sentido", "sentido_nombre", "tipo", "tipo_nombre", "letra", "signo",
            "punto_venta", "numero", "numero_formateado", "fecha", "fecha_vencimiento",
            "tercero", "tercero_razon_social", "tercero_cuit",
            "neto_gravado", "no_gravado", "exento", "iva", "percepciones", "total", "total_control",
            "estado", "estado_nombre", "motivo_anulacion", "anulado_en",
            "cae", "cae_vencimiento", "comprobante_asociado", "observaciones",
            "items", "impuestos", "creado", "modificado",
        ]


class ItemAltaSerializer(serializers.Serializer):
    descripcion = serializers.CharField(max_length=255, required=False, allow_blank=True, default="")
    centro_costo = serializers.PrimaryKeyRelatedField(queryset=CentroCosto.objects.all())
    rubro = serializers.PrimaryKeyRelatedField(queryset=Rubro.objects.all(), required=False, allow_null=True, default=None)
    subrubro = serializers.PrimaryKeyRelatedField(queryset=Subrubro.objects.all(), required=False, allow_null=True, default=None)
    neto = serializers.DecimalField(max_digits=16, decimal_places=2)
    alicuota_iva = serializers.DecimalField(max_digits=5, decimal_places=2)


class PercepcionAltaSerializer(serializers.Serializer):
    tipo = serializers.ChoiceField(choices=[TipoImpuesto.PERCEPCION_IVA, TipoImpuesto.PERCEPCION_IIBB, TipoImpuesto.OTRO])
    monto = serializers.DecimalField(max_digits=16, decimal_places=2, min_value=0)
    jurisdiccion = serializers.CharField(max_length=60, required=False, allow_blank=True, default="")


class ComprobanteAltaSerializer(serializers.Serializer):
    """Alta. Valida la forma; las reglas de negocio viven en reglas.py / servicios.py."""

    sentido = serializers.ChoiceField(choices=Sentido.choices)
    tipo = serializers.ChoiceField(choices=TipoComprobante.choices)
    punto_venta = serializers.IntegerField(min_value=1, max_value=99999)
    numero = serializers.IntegerField(min_value=1, max_value=99999999)
    fecha = serializers.DateField()
    fecha_vencimiento = serializers.DateField(required=False, allow_null=True)
    tercero = serializers.PrimaryKeyRelatedField(queryset=Tercero.objects.all())
    no_gravado = serializers.DecimalField(max_digits=16, decimal_places=2, min_value=0, required=False, default=0)
    exento = serializers.DecimalField(max_digits=16, decimal_places=2, min_value=0, required=False, default=0)
    total_control = serializers.DecimalField(max_digits=16, decimal_places=2, required=False, allow_null=True)
    comprobante_asociado = serializers.PrimaryKeyRelatedField(queryset=Comprobante.objects.all(), required=False, allow_null=True)
    observaciones = serializers.CharField(required=False, allow_blank=True, default="")
    items = ItemAltaSerializer(many=True)
    percepciones = PercepcionAltaSerializer(many=True, required=False, default=list)

    def create(self, validated_data):
        return registrar_comprobante(validated_data, self.context["request"].user)


class AnulacionSerializer(serializers.Serializer):
    motivo = serializers.CharField(allow_blank=True)
