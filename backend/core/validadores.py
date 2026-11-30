"""Validaciones de identificadores argentinos. Funciones puras, sin base de datos."""
from django.core.exceptions import ValidationError

_PESOS_CUIT = (5, 4, 3, 2, 7, 6, 5, 4, 3, 2)


def solo_digitos(valor) -> str:
    return "".join(c for c in str(valor or "") if c.isdigit())


def cuit_valido(valor) -> bool:
    """CUIT/CUIL de 11 dígitos con dígito verificador (módulo 11)."""
    c = solo_digitos(valor)
    if len(c) != 11:
        return False
    suma = sum(int(c[i]) * _PESOS_CUIT[i] for i in range(10))
    dv = 11 - suma % 11
    if dv == 11:
        dv = 0
    if dv == 10:
        return False
    return dv == int(c[10])


def validar_cuit(valor):
    if not cuit_valido(valor):
        raise ValidationError("CUIT inválido: tienen que ser 11 dígitos con dígito verificador correcto.")


def _dv_cbu(digitos: str, pesos: tuple[int, ...]) -> int:
    suma = sum(int(d) * pesos[i % len(pesos)] for i, d in enumerate(digitos))
    return (10 - suma % 10) % 10


def cbu_valido(valor) -> bool:
    """CBU de 22 dígitos: bloque 1 (banco+sucursal, 8) y bloque 2 (cuenta, 14), cada uno con su verificador."""
    c = solo_digitos(valor)
    if len(c) != 22:
        return False
    return _dv_cbu(c[:7], (7, 1, 3, 9)) == int(c[7]) and _dv_cbu(c[8:21], (3, 9, 7, 1)) == int(c[21])


def validar_cbu(valor):
    if valor and not cbu_valido(valor):
        raise ValidationError("CBU inválido: tienen que ser 22 dígitos con verificadores correctos.")
