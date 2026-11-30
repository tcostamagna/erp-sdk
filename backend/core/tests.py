from django.test import SimpleTestCase

from .validadores import cbu_valido, cuit_valido


class CuitTests(SimpleTestCase):
    def test_cuits_validos(self):
        for cuit in ["30712345671", "30-71234567-1", "20-12345678-6", "30500000003"]:
            self.assertTrue(cuit_valido(cuit), cuit)

    def test_cuits_invalidos(self):
        for cuit in ["30712345672", "3071234567", "", None, "abc", "307123456711"]:
            self.assertFalse(cuit_valido(cuit), cuit)


class CbuTests(SimpleTestCase):
    def test_cbu_valido(self):
        self.assertTrue(cbu_valido("0070999000000001234565"))

    def test_cbu_invalido(self):
        self.assertFalse(cbu_valido("0070999000000001234566"))
        self.assertFalse(cbu_valido("123"))
