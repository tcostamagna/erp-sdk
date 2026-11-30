from django.db import models


class Auditable(models.Model):
    """Fechas de alta y última modificación. El detalle de cada cambio lo guarda simple_history."""

    creado = models.DateTimeField(auto_now_add=True)
    modificado = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
