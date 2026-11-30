"""Casos de uso de Administración. Toda escritura de comprobantes pasa por acá."""
from decimal import Decimal

from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from maestros.models import Subrubro

from .models import Comprobante, ComprobanteImpuesto, ComprobanteItem, EstadoComprobante, Sentido, TipoImpuesto
from .reglas import ItemRegla, calcular_totales, validar_comprobante

MENSAJE_DUPLICADO = "Ese comprobante ya está cargado y vigente para este tercero (mismo tipo, punto de venta y número)."


@transaction.atomic
def registrar_comprobante(datos: dict, usuario) -> Comprobante:
    """`datos` viene validado en forma por ComprobanteAltaSerializer (con instancias de modelos)."""
    tercero = datos["tercero"]
    sentido = datos["sentido"]
    items_in = datos["items"]
    percepciones_in = datos.get("percepciones", [])

    if sentido == Sentido.VENTA:
        # En ventas el ingreso no se clasifica por rubro de costo.
        for it in items_in:
            it["rubro"] = None
            it["subrubro"] = None

    items_regla = [
        ItemRegla(
            neto=it["neto"],
            alicuota_iva=it["alicuota_iva"],
            rubro_id=it["rubro"].id if it.get("rubro") else None,
            subrubro_id=it["subrubro"].id if it.get("subrubro") else None,
            subrubro_rubro_id=it["subrubro"].rubro_id if it.get("subrubro") else None,
            centro_activo=it["centro_costo"].activo,
        )
        for it in items_in
    ]
    totales = calcular_totales(
        items_regla,
        percepciones=[p["monto"] for p in percepciones_in],
        no_gravado=datos.get("no_gravado") or 0,
        exento=datos.get("exento") or 0,
    )
    rubros_con_subrubro = set(Subrubro.objects.filter(activo=True).values_list("rubro_id", flat=True).distinct())
    errores = validar_comprobante(
        sentido=sentido,
        tipo=datos["tipo"],
        tercero_condicion_iva=tercero.condicion_iva,
        tercero_es_cliente=tercero.es_cliente,
        tercero_es_proveedor=tercero.es_proveedor,
        tercero_activo=tercero.activo,
        items=items_regla,
        rubros_con_subrubro=rubros_con_subrubro,
        totales=totales,
        total_control=datos.get("total_control"),
    )
    if Comprobante.objects.filter(
        sentido=sentido, tercero=tercero, tipo=datos["tipo"], punto_venta=datos["punto_venta"],
        numero=datos["numero"], estado=EstadoComprobante.VIGENTE,
    ).exists():
        errores.setdefault("numero", []).append(MENSAJE_DUPLICADO)
    if errores:
        raise ValidationError(errores)

    try:
        with transaction.atomic():
            comprobante = Comprobante.objects.create(
                sentido=sentido,
                tipo=datos["tipo"],
                punto_venta=datos["punto_venta"],
                numero=datos["numero"],
                fecha=datos["fecha"],
                fecha_vencimiento=datos.get("fecha_vencimiento"),
                tercero=tercero,
                neto_gravado=totales.neto_gravado,
                no_gravado=totales.no_gravado,
                exento=totales.exento,
                iva=totales.iva,
                percepciones=totales.percepciones,
                total=totales.total,
                total_control=datos.get("total_control"),
                comprobante_asociado=datos.get("comprobante_asociado"),
                observaciones=datos.get("observaciones", ""),
                creado_por=usuario if getattr(usuario, "is_authenticated", False) else None,
            )
    except IntegrityError:
        # Carrera: otro usuario cargó el mismo comprobante entre la verificación y el alta.
        raise ValidationError({"numero": [MENSAJE_DUPLICADO]})

    ComprobanteItem.objects.bulk_create([
        ComprobanteItem(
            comprobante=comprobante,
            orden=n,
            descripcion=it.get("descripcion", ""),
            centro_costo=it["centro_costo"],
            rubro=it.get("rubro"),
            subrubro=it.get("subrubro"),
            neto=it["neto"],
            alicuota_iva=it["alicuota_iva"],
            iva=totales.iva_por_item[n],
        )
        for n, it in enumerate(items_in)
    ])
    impuestos = [
        ComprobanteImpuesto(comprobante=comprobante, tipo=TipoImpuesto.IVA, alicuota=alicuota,
                            base=valores["base"], monto=valores["monto"])
        for alicuota, valores in totales.iva_por_alicuota.items()
        if alicuota > Decimal("0")
    ]
    impuestos += [
        ComprobanteImpuesto(comprobante=comprobante, tipo=p["tipo"], monto=p["monto"],
                            jurisdiccion=p.get("jurisdiccion", ""))
        for p in percepciones_in
    ]
    ComprobanteImpuesto.objects.bulk_create(impuestos)
    return comprobante


@transaction.atomic
def anular_comprobante(comprobante: Comprobante, motivo: str, usuario) -> Comprobante:
    motivo = (motivo or "").strip()
    if comprobante.estado == EstadoComprobante.ANULADO:
        raise ValidationError({"estado": ["El comprobante ya está anulado."]})
    if not motivo:
        raise ValidationError({"motivo": ["Indicá el motivo de la anulación."]})
    comprobante.estado = EstadoComprobante.ANULADO
    comprobante.motivo_anulacion = motivo
    comprobante.anulado_por = usuario
    comprobante.anulado_en = timezone.now()
    comprobante.save(update_fields=["estado", "motivo_anulacion", "anulado_por", "anulado_en", "modificado"])
    return comprobante
