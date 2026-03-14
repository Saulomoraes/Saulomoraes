import json
import unittest
from unittest.mock import patch

from bcb_macro_system import BCBMacroService, _resolver_indicadores


class _FakeResponse:
    def __init__(self, payload: list[dict]):
        self._raw = json.dumps(payload).encode("utf-8")

    def read(self):
        return self._raw

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


class TestBCBMacroService(unittest.TestCase):
    @patch("bcb_macro_system.urlopen")
    def test_buscar_serie_normaliza_dados(self, mock_urlopen):
        mock_urlopen.return_value = _FakeResponse(
            [
                {"data": "01/01/2024", "valor": "10,25"},
                {"data": "01/02/2024", "valor": "11,00"},
            ]
        )

        service = BCBMacroService(timeout=5)
        dados = service.buscar_serie(11, "01/01/2024", "31/12/2024")

        self.assertEqual(
            dados,
            [
                {"data": "2024-01-01", "valor": 10.25},
                {"data": "2024-02-01", "valor": 11.0},
            ],
        )

    def test_resolver_indicadores_rejeita_chave_invalida(self):
        with self.assertRaises(ValueError):
            _resolver_indicadores(["ipca", "inexistente"])


if __name__ == "__main__":
    unittest.main()
