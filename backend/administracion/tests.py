from decimal import Decimal as D

from django.contrib.auth.models import Group, User
from django.core.management import call_command
from django.test import SimpleTestCase, TestCase
from rest_framework.test import APIClient

from maestros.models import CentroCosto, Rubro, Subrubro, Tercero

from .reglas import ItemRegla, Totales, calcular_totales, letra_esperada, validar_comprobante


class LetraTests(SimpleTestCase):
    def test_compras(self):
        self.assertEqual(letra_esperada("C", "RI"), "A")
        self.assertEqual(letra_esperada("C", "MT"), "C")
        self.assertEqual(letra_esperada("C", "EX"), "C")

    def test_ventas(self):
        self.assertEqual(letra_esperada("V", "RI"), "A")
        self.assertEqual(letra_esperada("V", "MT"), "B")
        self.assertEqual(letra_esperada("V", "CF"), "B")


class TotalesTests(SimpleTestCase):
    def test_multialicuota_y_percepciones(self):
        t = calcular_totales(
            [ItemRegla(D("1000"), D("21")), ItemRegla(D("500"), D("10.5")), ItemRegla(D("200"), D("21"))],
            percepciones=[D("30")], no_gravado=D("15"),
        )
        self.assertEqual(t.neto_gravado, D("1700.00"))
        self.assertEqual(t.iva, D("304.50"))  # 210 + 52,50 + 42
        self.assertEqual(t.iva_por_alicuota[D("21")]["base"], D("1200.00"))
        self.assertEqual(t.total, D("2049.50"))

    def test_redondeo_por_item(self):
        t = calcular_totales([ItemRegla(D("10.05"), D("10.5"))])
        self.assertEqual(t.iva, D("1.06"))  # 1,05525 → 1,06


def _validar(**cambios):
    base = dict(
        sentido="C", tipo=1, tercero_condicion_iva="RI", tercero_es_cliente=False,
        tercero_es_proveedor=True, tercero_activo=True,
        items=[ItemRegla(D("100"), D("21"), rubro_id=2)], rubros_con_subrubro={1},
        totales=Totales(total=D("121.00")), total_control=None,
    )
    base.update(cambios)
    return validar_comprobante(**base)


class ReglasTests(SimpleTestCase):
    def test_valido(self):
        self.assertEqual(_validar(), {})

    def test_letra_incoherente(self):
        self.assertIn("tipo", _validar(tipo=6))  # Factura B de un RI

    def test_c_no_discrimina_iva(self):
        errores = _validar(tipo=11, tercero_condicion_iva="MT")
        self.assertIn("items", errores)

    def test_materiales_exige_subrubro(self):
        self.assertIn("items", _validar(items=[ItemRegla(D("100"), D("21"), rubro_id=1)]))

    def test_subrubro_de_otro_rubro(self):
        item = ItemRegla(D("100"), D("21"), rubro_id=1, subrubro_id=9, subrubro_rubro_id=2)
        self.assertIn("items", _validar(items=[item]))

    def test_compra_sin_rubro(self):
        self.assertIn("items", _validar(items=[ItemRegla(D("100"), D("21"))]))

    def test_total_control(self):
        self.assertEqual(_validar(total_control=D("121.80")), {})
        self.assertIn("total_control", _validar(total_control=D("125")))

    def test_tercero_sin_rol(self):
        self.assertIn("tercero", _validar(tercero_es_proveedor=False))


class ComprobanteApiTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_inicial", verbosity=0)
        cls.usuario = User.objects.create_user("admin1", password="clave-segura-123")
        cls.usuario.groups.add(Group.objects.get(name="Administración"))
        cls.proveedor = Tercero.objects.create(cuit="30712345671", razon_social="Hierros SA",
                                               condicion_iva="RI", es_proveedor=True)
        cls.esani = CentroCosto.objects.get(codigo="ESANI")
        cls.materiales = Rubro.objects.get(nombre="Materiales")
        cls.cables = Subrubro.objects.get(nombre="Cables y conductores")

    def setUp(self):
        self.api = APIClient()
        self.api.force_authenticate(self.usuario)

    def _alta(self, **cambios):
        datos = {
            "sentido": "C", "tipo": 1, "punto_venta": 3, "numero": 1234, "fecha": "2026-11-30",
            "tercero": self.proveedor.id, "total_control": "1210.00",
            "items": [{"centro_costo": self.esani.id, "rubro": self.materiales.id,
                       "subrubro": self.cables.id, "neto": "1000.00", "alicuota_iva": "21"}],
        }
        datos.update(cambios)
        return self.api.post("/api/administracion/comprobantes", datos, format="json")

    def test_alta_duplicado_y_anulacion(self):
        r = self._alta()
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual(r.data["total"], "1210.00")
        self.assertEqual(len(r.data["impuestos"]), 1)

        r2 = self._alta()
        self.assertEqual(r2.status_code, 400)
        self.assertIn("numero", r2.data)

        r3 = self.api.post(f"/api/administracion/comprobantes/{r.data['id']}/anular", {"motivo": "Carga con error"}, format="json")
        self.assertEqual(r3.status_code, 200, r3.data)
        self.assertEqual(r3.data["estado"], "ANULADO")

        self.assertEqual(self._alta().status_code, 201)  # anulado el original, se puede recargar

    def test_sin_permiso(self):
        jefe = User.objects.create_user("jefe1", password="clave-segura-123")
        jefe.groups.add(Group.objects.get(name="Jefe de obra"))
        self.api.force_authenticate(jefe)
        self.assertEqual(self.api.get("/api/administracion/comprobantes").status_code, 403)
        self.assertEqual(self._alta().status_code, 403)
