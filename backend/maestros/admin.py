from django.contrib import admin
from simple_history.admin import SimpleHistoryAdmin

from .models import CentroCosto, Rubro, Subrubro, Tercero


class SubrubroInline(admin.TabularInline):
    model = Subrubro
    extra = 0


@admin.register(Rubro)
class RubroAdmin(admin.ModelAdmin):
    list_display = ["nombre", "orden", "activo"]
    inlines = [SubrubroInline]


@admin.register(Tercero)
class TerceroAdmin(SimpleHistoryAdmin):
    list_display = ["razon_social", "cuit", "condicion_iva", "es_cliente", "es_proveedor", "activo"]
    list_filter = ["condicion_iva", "es_cliente", "es_proveedor", "activo"]
    search_fields = ["razon_social", "cuit"]


@admin.register(CentroCosto)
class CentroCostoAdmin(SimpleHistoryAdmin):
    list_display = ["codigo", "nombre", "tipo", "cliente", "monto_contrato", "activo"]
    list_filter = ["tipo", "activo"]
    search_fields = ["codigo", "nombre"]
