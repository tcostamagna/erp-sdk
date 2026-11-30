"""Comprobantes de compra y venta con imputación por ítem a centro de costo y rubro.

Reglas de diseño:
- Una sola cabecera para compras y ventas (campo `sentido`).
- Importes siempre en positivo; el signo lo da el tipo (las notas de crédito restan).
- Los comprobantes no se editan ni se borran: se anulan con motivo y se vuelven a cargar.
"""
from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Q
from simple_history.models import HistoricalRecords

from core.models import Auditable
from maestros.models import CentroCosto, Rubro, Subrubro, Tercero


class Sentido(models.TextChoices):
    COMPRA = "C", "Compra"
    VENTA = "V", "Venta"


class TipoComprobante(models.IntegerChoices):
    """Códigos del padrón de ARCA (WSFEv1), para emitir sin traducir después."""

    FACTURA_A = 1, "Factura A"
    NOTA_DEBITO_A = 2, "Nota de débito A"
    NOTA_CREDITO_A = 3, "Nota de crédito A"
    FACTURA_B = 6, "Factura B"
    NOTA_DEBITO_B = 7, "Nota de débito B"
    NOTA_CREDITO_B = 8, "Nota de crédito B"
    FACTURA_C = 11, "Factura C"
    NOTA_DEBITO_C = 12, "Nota de débito C"
    NOTA_CREDITO_C = 13, "Nota de crédito C"


LETRA_POR_TIPO = {1: "A", 2: "A", 3: "A", 6: "B", 7: "B", 8: "B", 11: "C", 12: "C", 13: "C"}
TIPOS_NOTA_CREDITO = {3, 8, 13}


class EstadoComprobante(models.TextChoices):
    VIGENTE = "VIGENTE", "Vigente"
    ANULADO = "ANULADO", "Anulado"


def _importe(**kwargs):
    return models.DecimalField(max_digits=16, decimal_places=2, **kwargs)


class Comprobante(Auditable):
    sentido = models.CharField(max_length=1, choices=Sentido.choices)
    tipo = models.PositiveSmallIntegerField(choices=TipoComprobante.choices)
    punto_venta = models.PositiveIntegerField(validators=[MinValueValidator(1), MaxValueValidator(99999)])
    numero = models.PositiveIntegerField(validators=[MinValueValidator(1), MaxValueValidator(99999999)])
    fecha = models.DateField(db_index=True)
    fecha_vencimiento = models.DateField(null=True, blank=True)
    tercero = models.ForeignKey(Tercero, on_delete=models.PROTECT, related_name="comprobantes")

    # Totales calculados por el servicio a partir de ítems e impuestos.
    neto_gravado = _importe(default=0)
    no_gravado = _importe(default=0)
    exento = _importe(default=0)
    iva = _importe(default=0)
    percepciones = _importe(default=0)
    total = _importe(default=0)
    total_control = _importe(null=True, blank=True, help_text="Total impreso en el comprobante, para control.")

    estado = models.CharField(max_length=8, choices=EstadoComprobante.choices, default=EstadoComprobante.VIGENTE)
    motivo_anulacion = models.TextField(blank=True)
    anulado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True, related_name="+")
    anulado_en = models.DateTimeField(null=True, blank=True)

    # Ventas: datos de ARCA (se completan cuando exista el subsistema de emisión).
    cae = models.CharField(max_length=14, blank=True)
    cae_vencimiento = models.DateField(null=True, blank=True)

    comprobante_asociado = models.ForeignKey("self", on_delete=models.PROTECT, null=True, blank=True,
                                             related_name="asociados", help_text="Para NC/ND: comprobante de origen.")
    observaciones = models.TextField(blank=True)
    creado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, related_name="+")

    history = HistoricalRecords()

    class Meta:
        ordering = ["-fecha", "-id"]
        constraints = [
            # Un mismo comprobante del mismo tercero no puede estar vigente dos veces.
            models.UniqueConstraint(
                fields=["sentido", "tercero", "tipo", "punto_venta", "numero"],
                condition=Q(estado="VIGENTE"),
                name="comprobante_unico_vigente",
            ),
        ]
        permissions = [("anular_comprobante", "Puede anular comprobantes")]

    def __str__(self):
        return f"{self.get_tipo_display()} {self.numero_formateado}"

    @property
    def letra(self) -> str:
        return LETRA_POR_TIPO[self.tipo]

    @property
    def signo(self) -> int:
        return -1 if self.tipo in TIPOS_NOTA_CREDITO else 1

    @property
    def numero_formateado(self) -> str:
        return f"{self.punto_venta:05d}-{self.numero:08d}"


class ComprobanteItem(models.Model):
    comprobante = models.ForeignKey(Comprobante, on_delete=models.CASCADE, related_name="items")
    orden = models.PositiveSmallIntegerField(default=0)
    descripcion = models.CharField(max_length=255, blank=True)
    centro_costo = models.ForeignKey(CentroCosto, on_delete=models.PROTECT, related_name="items_comprobante")
    rubro = models.ForeignKey(Rubro, on_delete=models.PROTECT, null=True, blank=True, related_name="+")
    subrubro = models.ForeignKey(Subrubro, on_delete=models.PROTECT, null=True, blank=True, related_name="+")
    neto = _importe()
    alicuota_iva = models.DecimalField(max_digits=5, decimal_places=2)
    iva = _importe(default=0)

    class Meta:
        ordering = ["orden", "id"]

    def __str__(self):
        return f"{self.comprobante} · {self.centro_costo} · {self.neto}"


class TipoImpuesto(models.TextChoices):
    IVA = "IVA", "IVA"
    PERCEPCION_IVA = "PERC_IVA", "Percepción IVA"
    PERCEPCION_IIBB = "PERC_IIBB", "Percepción IIBB"
    OTRO = "OTRO", "Otro tributo"


class ComprobanteImpuesto(models.Model):
    """Una fila por impuesto: IVA por alícuota (lo genera el servicio) y percepciones (carga manual)."""

    comprobante = models.ForeignKey(Comprobante, on_delete=models.CASCADE, related_name="impuestos")
    tipo = models.CharField(max_length=10, choices=TipoImpuesto.choices)
    alicuota = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    base = _importe(null=True, blank=True)
    monto = _importe()
    jurisdiccion = models.CharField(max_length=60, blank=True, help_text="Para percepciones de IIBB.")

    class Meta:
        ordering = ["tipo", "alicuota"]
