"""Reglas de negocio de comprobantes. Funciones puras: sin base de datos, fáciles de testear.

El servicio (servicios.py) arma los datos, llama a estas funciones y persiste.
"""
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal

ALICUOTAS_IVA = (Decimal("0"), Decimal("10.5"), Decimal("21"), Decimal("27"))
TOLERANCIA_CONTROL = Decimal("1.00")
_CENTAVO = Decimal("0.01")

LETRA_POR_TIPO = {1: "A", 2: "A", 3: "A", 6: "B", 7: "B", 8: "B", 11: "C", 12: "C", 13: "C"}
NOMBRE_CONDICION = {"RI": "Responsable Inscripto", "MT": "Monotributo", "EX": "Exento", "CF": "Consumidor Final"}


def redondear(valor) -> Decimal:
    return Decimal(str(valor)).quantize(_CENTAVO, rounding=ROUND_HALF_UP)


def letra_esperada(sentido: str, condicion_iva: str) -> str | None:
    """Letra que corresponde según quién emite. SDK es Responsable Inscripto.

    Compra (emite el proveedor): RI → A; Monotributo o Exento → C.
    Venta (emite SDK): cliente RI → A; cualquier otro → B.
    """
    if sentido == "C":
        return {"RI": "A", "MT": "C", "EX": "C"}.get(condicion_iva)
    return "A" if condicion_iva == "RI" else "B"


@dataclass
class ItemRegla:
    neto: Decimal
    alicuota_iva: Decimal
    rubro_id: int | None = None
    subrubro_id: int | None = None
    subrubro_rubro_id: int | None = None  # rubro al que pertenece el subrubro elegido
    centro_activo: bool = True


@dataclass
class Totales:
    neto_gravado: Decimal = Decimal("0.00")
    no_gravado: Decimal = Decimal("0.00")
    exento: Decimal = Decimal("0.00")
    iva: Decimal = Decimal("0.00")
    percepciones: Decimal = Decimal("0.00")
    total: Decimal = Decimal("0.00")
    iva_por_alicuota: dict = field(default_factory=dict)  # {alicuota: {"base": x, "monto": y}}
    iva_por_item: list = field(default_factory=list)


def calcular_totales(items: list[ItemRegla], percepciones=(), no_gravado=0, exento=0) -> Totales:
    t = Totales(no_gravado=redondear(no_gravado), exento=redondear(exento))
    for item in items:
        neto = redondear(item.neto)
        alicuota = Decimal(str(item.alicuota_iva))
        iva = redondear(neto * alicuota / 100)
        t.neto_gravado += neto
        t.iva += iva
        t.iva_por_item.append(iva)
        acumulado = t.iva_por_alicuota.setdefault(alicuota, {"base": Decimal("0.00"), "monto": Decimal("0.00")})
        acumulado["base"] += neto
        acumulado["monto"] += iva
    t.percepciones = sum((redondear(p) for p in percepciones), Decimal("0.00"))
    t.total = t.neto_gravado + t.no_gravado + t.exento + t.iva + t.percepciones
    return t


def validar_comprobante(
    *,
    sentido: str,
    tipo: int,
    tercero_condicion_iva: str,
    tercero_es_cliente: bool,
    tercero_es_proveedor: bool,
    tercero_activo: bool,
    items: list[ItemRegla],
    rubros_con_subrubro: set[int],
    totales: Totales,
    total_control=None,
) -> dict[str, list[str]]:
    """Devuelve {campo: [errores]}. Vacío = comprobante válido."""
    errores: dict[str, list[str]] = {}

    def error(campo, mensaje):
        errores.setdefault(campo, []).append(mensaje)

    # Tercero
    if not tercero_activo:
        error("tercero", "El tercero está inactivo.")
    if sentido == "C" and not tercero_es_proveedor:
        error("tercero", "El tercero no está marcado como proveedor.")
    if sentido == "V" and not tercero_es_cliente:
        error("tercero", "El tercero no está marcado como cliente.")
    if sentido == "C" and tercero_condicion_iva == "CF":
        error("tercero", "Un consumidor final no puede ser proveedor con factura.")

    # Letra según condición IVA
    letra = LETRA_POR_TIPO.get(tipo)
    if letra is None:
        error("tipo", "Tipo de comprobante no admitido.")
    esperada = letra_esperada(sentido, tercero_condicion_iva)
    if letra and esperada and letra != esperada:
        quien = "emite" if sentido == "C" else "recibe"
        error("tipo", f"Letra incoherente: un {NOMBRE_CONDICION.get(tercero_condicion_iva, tercero_condicion_iva)} "
                      f"{quien} comprobantes {esperada}, no {letra}.")

    # Ítems
    if not items:
        error("items", "Cargá al menos un ítem.")
    for n, item in enumerate(items, start=1):
        if redondear(item.neto) <= 0:
            error("items", f"Ítem {n}: el neto tiene que ser mayor a cero (el signo lo da el tipo de comprobante).")
        if Decimal(str(item.alicuota_iva)) not in ALICUOTAS_IVA:
            error("items", f"Ítem {n}: alícuota de IVA no válida (0, 10,5, 21 o 27).")
        if letra == "C" and Decimal(str(item.alicuota_iva)) != 0:
            error("items", f"Ítem {n}: un comprobante C no discrimina IVA; la alícuota va en 0.")
        if not item.centro_activo:
            error("items", f"Ítem {n}: el centro de costo está inactivo.")
        if sentido == "C":
            if not item.rubro_id:
                error("items", f"Ítem {n}: falta el rubro de costo.")
            elif item.rubro_id in rubros_con_subrubro and not item.subrubro_id:
                error("items", f"Ítem {n}: el rubro elegido requiere subrubro.")
            if item.subrubro_id and item.subrubro_rubro_id != item.rubro_id:
                error("items", f"Ítem {n}: el subrubro no pertenece al rubro elegido.")

    # Control contra el total impreso
    if total_control is not None and abs(redondear(total_control) - totales.total) > TOLERANCIA_CONTROL:
        error("total_control", f"El total calculado ({totales.total}) no coincide con el del comprobante "
                               f"({redondear(total_control)}); tolerancia $ {TOLERANCIA_CONTROL}.")
    return errores
