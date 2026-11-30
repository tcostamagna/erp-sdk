from rest_framework.permissions import DjangoModelPermissions


class PermisosPorRol(DjangoModelPermissions):
    """Permisos por rol desde el día uno.

    Cada rol es un Group de Django con permisos de modelo. A diferencia del
    DjangoModelPermissions estándar, también exige permiso de *ver* para leer:
    nadie ve datos de un módulo si su rol no lo habilita.
    """

    perms_map = {
        **DjangoModelPermissions.perms_map,
        "GET": ["%(app_label)s.view_%(model_name)s"],
        "HEAD": ["%(app_label)s.view_%(model_name)s"],
        "OPTIONS": [],
    }
