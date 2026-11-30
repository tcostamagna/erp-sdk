"""Maestros únicos y compartidos: una sola fuente de verdad para todos los módulos.

Los maestros no se borran: se inactivan (trazabilidad ISO 9001). Cada cambio queda
en el historial con usuario y fecha.
"""
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
from simple_history.models import HistoricalRecords

from core.models import Auditable
from core.validadores import solo_digitos, validar_cbu, validar_cuit


class CondicionIVA(models.TextChoices):
    RESPONSABLE_INSCRIPTO = "RI", "Responsable Inscripto"
    MONOTRIBUTO = "MT", "Monotributo"
    EXENTO = "EX", "Exento"
    CONSUMIDOR_FINAL = "CF", "Consumidor Final"


class CondicionIIBB(models.TextChoices):
    LOCAL = "LOCAL", "Contribuyente local"
    CONVENIO_MULTILATERAL = "CM", "Convenio Multilateral"
    EXENTO = "EXENTO", "Exento"
    NO_INSCRIPTO = "NI", "No inscripto"


class Rubro(models.Model):
    """Rubro de costo (Materiales, Subcontratos…). Set fijo e interno, transversal a obras."""

    nombre = models.CharField(max_length=80, unique=True)
    orden = models.PositiveSmallIntegerField(default=0)
    activo = models.BooleanField(default=True)

    class Meta:
        ordering = ["orden", "nombre"]
        verbose_name = "rubro de costo"
        verbose_name_plural = "rubros de costo"

    def __str__(self):
        return self.nombre


class Subrubro(models.Model):
    """Segundo nivel del rubro. Si un rubro tiene subrubros activos, el subrubro es obligatorio al imputar."""

    rubro = models.ForeignKey(Rubro, on_delete=models.PROTECT, related_name="subrubros")
    nombre = models.CharField(max_length=80)
    orden = models.PositiveSmallIntegerField(default=0)
    activo = models.BooleanField(default=True)

    class Meta:
        ordering = ["rubro__orden", "orden", "nombre"]
        constraints = [models.UniqueConstraint(fields=["rubro", "nombre"], name="subrubro_unico_por_rubro")]

    def __str__(self):
        return f"{self.rubro} › {self.nombre}"


class Tercero(Auditable):
    """Clientes y proveedores en una sola tabla: un CUIT, una condición IVA."""

    cuit = models.CharField(max_length=11, unique=True, validators=[validar_cuit])
    razon_social = models.CharField(max_length=200)
    condicion_iva = models.CharField(max_length=2, choices=CondicionIVA.choices)
    es_cliente = models.BooleanField(default=False)
    es_proveedor = models.BooleanField(default=False)
    condicion_iibb = models.CharField(max_length=6, choices=CondicionIIBB.choices, blank=True)
    numero_iibb = models.CharField(max_length=20, blank=True)
    provincia = models.CharField(max_length=60, blank=True)
    email = models.EmailField(blank=True)
    telefono = models.CharField(max_length=40, blank=True)
    cbu = models.CharField(max_length=22, blank=True, validators=[validar_cbu])
    # Clasificación por defecto al cargar facturas de este proveedor (se puede cambiar por ítem).
    rubro_default = models.ForeignKey(Rubro, on_delete=models.PROTECT, null=True, blank=True, related_name="+")
    subrubro_default = models.ForeignKey(Subrubro, on_delete=models.PROTECT, null=True, blank=True, related_name="+")
    activo = models.BooleanField(default=True)

    history = HistoricalRecords()

    class Meta:
        ordering = ["razon_social"]
        constraints = [
            models.CheckConstraint(condition=Q(es_cliente=True) | Q(es_proveedor=True), name="tercero_cliente_o_proveedor"),
        ]

    def __str__(self):
        return f"{self.razon_social} ({self.cuit})"

    def clean(self):
        self.cuit = solo_digitos(self.cuit)
        if not (self.es_cliente or self.es_proveedor):
            raise ValidationError("Marcá si es cliente, proveedor o ambos.")
        if self.es_proveedor and self.condicion_iva == CondicionIVA.CONSUMIDOR_FINAL:
            raise ValidationError({"condicion_iva": "Un consumidor final no puede ser proveedor con factura."})
        if self.subrubro_default_id and self.subrubro_default.rubro_id != self.rubro_default_id:
            raise ValidationError({"subrubro_default": "El subrubro no pertenece al rubro elegido."})

    def save(self, *args, **kwargs):
        self.cuit = solo_digitos(self.cuit)
        self.cbu = solo_digitos(self.cbu)
        super().save(*args, **kwargs)


class TipoCentro(models.TextChoices):
    OBRA = "OBRA", "Obra"
    ESTRUCTURA = "ESTRUCTURA", "Estructura"
    FLOTA = "FLOTA", "Flota"


class CentroCosto(Auditable):
    """Obra = centro de costo. Estructura y Flota son centros no-obra para imputar indirectos."""

    codigo = models.CharField(max_length=12, unique=True)
    nombre = models.CharField(max_length=200, blank=True)
    tipo = models.CharField(max_length=10, choices=TipoCentro.choices, default=TipoCentro.OBRA)
    cliente = models.ForeignKey(
        Tercero, on_delete=models.PROTECT, null=True, blank=True,
        related_name="centros_costo", limit_choices_to={"es_cliente": True},
    )
    monto_contrato = models.DecimalField(max_digits=16, decimal_places=2, null=True, blank=True,
                                         help_text="Monto de contrato neto de IVA, en ARS.")
    fecha_inicio = models.DateField(null=True, blank=True)
    fecha_fin = models.DateField(null=True, blank=True)
    activo = models.BooleanField(default=True)

    history = HistoricalRecords()

    class Meta:
        ordering = ["tipo", "codigo"]
        verbose_name = "centro de costo"
        verbose_name_plural = "centros de costo"

    def __str__(self):
        return self.codigo

    def clean(self):
        if self.cliente_id and self.tipo != TipoCentro.OBRA:
            raise ValidationError({"cliente": "Solo las obras tienen cliente."})
        if self.fecha_inicio and self.fecha_fin and self.fecha_fin < self.fecha_inicio:
            raise ValidationError({"fecha_fin": "La fecha de fin es anterior a la de inicio."})

    def save(self, *args, **kwargs):
        self.codigo = (self.codigo or "").strip().upper()
        super().save(*args, **kwargs)
