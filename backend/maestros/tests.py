from django.contrib.auth.models import Group, User
from django.core.management import call_command
from django.test import TestCase
from rest_framework.test import APIClient

from .models import Tercero


class TerceroApiTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_inicial", verbosity=0)
        cls.usuario = User.objects.create_user("admin1", password="clave-segura-123")
        cls.usuario.groups.add(Group.objects.get(name="Administración"))

    def setUp(self):
        self.api = APIClient()
        self.api.force_authenticate(self.usuario)

    def test_alta_normaliza_cuit_y_rechaza_duplicado(self):
        datos = {"cuit": "30-71234567-1", "razon_social": "Hierros SA", "condicion_iva": "RI", "es_proveedor": True}
        r = self.api.post("/api/maestros/terceros", datos, format="json")
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual(r.data["cuit"], "30712345671")
        self.assertEqual(self.api.post("/api/maestros/terceros", datos, format="json").status_code, 400)

    def test_cuit_invalido_y_sin_rol(self):
        r = self.api.post("/api/maestros/terceros",
                          {"cuit": "30712345672", "razon_social": "X", "condicion_iva": "RI"}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("cuit", r.data)

    def test_no_se_borra(self):
        t = Tercero.objects.create(cuit="20123456786", razon_social="Juan", condicion_iva="MT", es_proveedor=True)
        self.assertEqual(self.api.delete(f"/api/maestros/terceros/{t.id}").status_code, 405)
        r = self.api.patch(f"/api/maestros/terceros/{t.id}", {"activo": False}, format="json")
        self.assertEqual(r.status_code, 200)
        self.assertFalse(r.data["activo"])

    def test_centro_codigo_en_mayusculas(self):
        r = self.api.post("/api/maestros/centros-costo", {"codigo": "nueva1", "tipo": "OBRA"}, format="json")
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual(r.data["codigo"], "NUEVA1")
