from rest_framework import serializers

from core.validadores import cuit_valido, solo_digitos

from .models import CentroCosto, CondicionIVA, Rubro, Subrubro, Tercero, TipoCentro


class SubrubroSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subrubro
        fields = ["id", "nombre"]


class RubroSerializer(serializers.ModelSerializer):
    subrubros = serializers.SerializerMethodField()

    class Meta:
        model = Rubro
        fields = ["id", "nombre", "subrubros"]

    def get_subrubros(self, rubro):
        return SubrubroSerializer(rubro.subrubros.filter(activo=True), many=True).data


class TerceroSerializer(serializers.ModelSerializer):
    # Se declara aparte para aceptar el CUIT con guiones y normalizarlo antes de validar.
    cuit = serializers.CharField(max_length=13)
    condicion_iva_nombre = serializers.CharField(source="get_condicion_iva_display", read_only=True)
    rubro_default_nombre = serializers.CharField(source="rubro_default.nombre", read_only=True, default=None)
    subrubro_default_nombre = serializers.CharField(source="subrubro_default.nombre", read_only=True, default=None)

    class Meta:
        model = Tercero
        fields = [
            "id", "cuit", "razon_social", "condicion_iva", "condicion_iva_nombre",
            "es_cliente", "es_proveedor", "condicion_iibb", "numero_iibb", "provincia",
            "email", "telefono", "cbu", "rubro_default", "rubro_default_nombre",
            "subrubro_default", "subrubro_default_nombre", "activo", "creado", "modificado",
        ]
        read_only_fields = ["creado", "modificado"]

    def validate_cuit(self, valor):
        cuit = solo_digitos(valor)
        if not cuit_valido(cuit):
            raise serializers.ValidationError("CUIT inválido: verificá los 11 dígitos y el dígito verificador.")
        existente = Tercero.objects.filter(cuit=cuit).exclude(pk=getattr(self.instance, "pk", None)).first()
        if existente:
            raise serializers.ValidationError(f"Ese CUIT ya está cargado: {existente.razon_social}.")
        return cuit

    def validate(self, datos):
        def valor(campo):
            return datos.get(campo, getattr(self.instance, campo, None))

        errores = {}
        if not (valor("es_cliente") or valor("es_proveedor")):
            errores["es_cliente"] = "Marcá si es cliente, proveedor o ambos."
        if valor("es_proveedor") and valor("condicion_iva") == CondicionIVA.CONSUMIDOR_FINAL:
            errores["condicion_iva"] = "Un consumidor final no puede ser proveedor con factura."
        rubro, subrubro = valor("rubro_default"), valor("subrubro_default")
        if subrubro and (not rubro or subrubro.rubro_id != rubro.id):
            errores["subrubro_default"] = "El subrubro no pertenece al rubro elegido."
        if errores:
            raise serializers.ValidationError(errores)
        return datos


class CentroCostoSerializer(serializers.ModelSerializer):
    tipo_nombre = serializers.CharField(source="get_tipo_display", read_only=True)
    cliente_nombre = serializers.CharField(source="cliente.razon_social", read_only=True, default=None)

    class Meta:
        model = CentroCosto
        fields = [
            "id", "codigo", "nombre", "tipo", "tipo_nombre", "cliente", "cliente_nombre",
            "monto_contrato", "fecha_inicio", "fecha_fin", "activo", "creado", "modificado",
        ]
        read_only_fields = ["creado", "modificado"]

    def validate_codigo(self, valor):
        codigo = valor.strip().upper()
        if CentroCosto.objects.filter(codigo=codigo).exclude(pk=getattr(self.instance, "pk", None)).exists():
            raise serializers.ValidationError("Ese código ya existe.")
        return codigo

    def validate(self, datos):
        tipo = datos.get("tipo", getattr(self.instance, "tipo", TipoCentro.OBRA))
        cliente = datos.get("cliente", getattr(self.instance, "cliente", None))
        if cliente and tipo != TipoCentro.OBRA:
            raise serializers.ValidationError({"cliente": "Solo las obras tienen cliente."})
        if cliente and not cliente.es_cliente:
            raise serializers.ValidationError({"cliente": "El tercero elegido no está marcado como cliente."})
        inicio = datos.get("fecha_inicio", getattr(self.instance, "fecha_inicio", None))
        fin = datos.get("fecha_fin", getattr(self.instance, "fecha_fin", None))
        if inicio and fin and fin < inicio:
            raise serializers.ValidationError({"fecha_fin": "La fecha de fin es anterior a la de inicio."})
        return datos
