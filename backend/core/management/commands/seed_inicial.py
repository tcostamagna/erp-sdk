"""Carga inicial idempotente: rubros/subrubros, centros de costo y roles con permisos.

Uso: python manage.py seed_inicial
Se puede correr varias veces: no duplica ni pisa lo que ya existe.
"""
from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand
from django.db import transaction

from maestros.models import CentroCosto, Rubro, Subrubro, TipoCentro

RUBROS = {
    "Materiales": [
        "Hormigón y áridos", "Acero y estructuras metálicas", "Cañerías y accesorios",
        "Cables y conductores", "Tableros y aparatos eléctricos", "Iluminación",
        "Bandejas y canalizaciones", "Equipos electromecánicos", "Ferretería y fijaciones",
        "Soldadura e insumos", "Pinturas y revestimientos", "EPP y seguridad", "Otros materiales",
    ],
    "Subcontratos": [],
    "Mano de obra propia": [],
    "Equipos y alquileres": [],
    "Combustible/Flota": [],
    "Indirectos": [],
}

CENTROS = [
    ("ESANI", "", TipoCentro.OBRA),
    ("ILUMAT", "", TipoCentro.OBRA),
    ("IPMA2", "", TipoCentro.OBRA),
    ("OGHJC", "", TipoCentro.OBRA),
    ("EST", "Estructura central / administración", TipoCentro.ESTRUCTURA),
    ("FLOTA", "Flota vehicular", TipoCentro.FLOTA),
]

MAESTROS = ["tercero", "centrocosto", "rubro", "subrubro"]
ADMINISTRACION = ["comprobante", "comprobanteitem", "comprobanteimpuesto"]


def _p(acciones, modelos):
    return [f"{a}_{m}" for a in acciones for m in modelos]


# Roles tentativos de decisiones-base.md. Ajustar con el equipo.
ROLES = {
    "Dirección": _p(["view"], MAESTROS + ADMINISTRACION),
    "Administración": _p(["view", "add", "change"], MAESTROS + ADMINISTRACION) + ["anular_comprobante"],
    "Compras": _p(["view"], MAESTROS) + _p(["add", "change"], ["tercero"]) + _p(["view"], ["comprobante"]),
    "Jefe de obra": _p(["view"], ["centrocosto", "rubro", "subrubro"]),
    "RRHH": _p(["view"], ["centrocosto"]),
    "Pañol": _p(["view"], ["centrocosto", "rubro", "subrubro"]),
    "Calidad": _p(["view"], ["tercero", "centrocosto"]),
}


class Command(BaseCommand):
    help = "Carga rubros, centros de costo y roles iniciales (idempotente)."

    @transaction.atomic
    def handle(self, *args, **options):
        for orden, (nombre, subrubros) in enumerate(RUBROS.items()):
            rubro, _ = Rubro.objects.get_or_create(nombre=nombre, defaults={"orden": orden})
            for sub_orden, sub in enumerate(subrubros):
                Subrubro.objects.get_or_create(rubro=rubro, nombre=sub, defaults={"orden": sub_orden})
        self.stdout.write(f"Rubros: {Rubro.objects.count()} · Subrubros: {Subrubro.objects.count()}")

        for codigo, nombre, tipo in CENTROS:
            CentroCosto.objects.get_or_create(codigo=codigo, defaults={"nombre": nombre, "tipo": tipo})
        self.stdout.write(f"Centros de costo: {CentroCosto.objects.count()}")

        for rol, codenames in ROLES.items():
            grupo, _ = Group.objects.get_or_create(name=rol)
            permisos = Permission.objects.filter(
                content_type__app_label__in=["maestros", "administracion"], codename__in=codenames,
            )
            faltantes = set(codenames) - set(permisos.values_list("codename", flat=True))
            if faltantes:
                self.stderr.write(f"  {rol}: permisos no encontrados {sorted(faltantes)} (¿faltan migraciones?)")
            grupo.permissions.add(*permisos)
        self.stdout.write(f"Roles: {', '.join(ROLES)}")
        self.stdout.write(self.style.SUCCESS("Carga inicial lista."))
