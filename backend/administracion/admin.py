from django.contrib import admin
from simple_history.admin import SimpleHistoryAdmin

from .models import Comprobante, ComprobanteImpuesto, ComprobanteItem


class ItemInline(admin.TabularInline):
    model = ComprobanteItem
    extra = 0
    can_delete = False


class ImpuestoInline(admin.TabularInline):
    model = ComprobanteImpuesto
    extra = 0
    can_delete = False


@admin.register(Comprobante)
class ComprobanteAdmin(SimpleHistoryAdmin):
    """Solo consulta: las altas y anulaciones pasan por la API para que se apliquen las reglas."""

    list_display = ["fecha", "sentido", "tipo", "numero_formateado", "tercero", "total", "estado"]
    list_filter = ["sentido", "estado", "tipo"]
    search_fields = ["tercero__razon_social", "tercero__cuit", "numero"]
    inlines = [ItemInline, ImpuestoInline]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
