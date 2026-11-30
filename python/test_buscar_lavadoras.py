#!/usr/bin/env python3
"""Pruebas unitarias sin red: python3 -m unittest discover -s python -v"""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import buscar_lavadoras as bl  # noqa: E402


class TestBuscador(unittest.TestCase):
    def test_normalizar_precio(self):
        casos = {
            "1.299,00 €": 1299.0,
            "1299.00 EUR": 1299.0,
            "299,90": 299.90,
            "1,299.00": 1299.0,
            "449": 449.0,
            "gratis": None,
            None: None,
        }
        for texto, esperado in casos.items():
            with self.subTest(texto=texto):
                self.assertEqual(bl.normalizar_precio(texto), esperado)

    def test_extraer_datos(self):
        self.assertEqual(bl.extraer_kg("Lavadora 9 kg 1400 rpm"), 9.0)
        self.assertIsNone(bl.extraer_kg("Lavadora 25 kg industrial"))
        self.assertEqual(bl.extraer_clase("Clase A+++ eficiencia"), "A")
        self.assertIsNone(bl.extraer_clase("Lavadora rápida"))

    def test_json_ld(self):
        html = """
        <html><body><script type="application/ld+json">
        {"@type":"ItemList","itemListElement":[
          {"@type":"Product","name":"Lavadora 8 kg Clase A","url":"https://tienda.es/a",
           "brand":{"name":"Bosch"},"offers":{"price":"429,00","priceCurrency":"EUR"}},
          {"@type":"Product","name":"Lavadora 10 kg","url":"https://tienda.es/b",
           "offers":{"price":"599.00","priceCurrency":"EUR"}}
        ]}
        </script></body></html>
        """
        tienda = next(t for t in bl.TIENDAS if t.id == "carrefour")
        resultados = bl.resultados_jsonld(html, tienda)
        self.assertEqual(len(resultados), 2)
        self.assertEqual(resultados[0].precio, 429.0)
        self.assertEqual(resultados[0].kg, 8.0)
        self.assertEqual(resultados[0].marca, "Bosch")
        self.assertEqual(resultados[1].fuente, "json-ld")

    def test_fallback_texto(self):
        html = '<a href="/p/lavadora-bosch-9kg">Lavadora Bosch 9 kg 1400 rpm</a> <span>449,00 €</span>'
        tienda = next(t for t in bl.TIENDAS if t.id == "carrefour")
        resultados = bl.resultados_texto(html, tienda)
        self.assertEqual(len(resultados), 1)
        self.assertEqual(resultados[0].precio, 449.0)
        self.assertTrue(resultados[0].url.startswith("https://www.carrefour.es/"))

    def test_filtros_y_deduplicacion(self):
        resultados = bl.resultados_demo()
        baratos = bl.filtrar_y_ordenar(resultados, max_precio=300, min_kg=8)
        self.assertTrue(baratos)
        self.assertTrue(all(r.precio <= 300 and r.kg >= 8 for r in baratos))
        self.assertEqual([r.precio for r in baratos], sorted(r.precio for r in baratos))
        duplicados = [resultados[0], resultados[0], resultados[1]]
        self.assertEqual(len(bl.filtrar_y_ordenar(duplicados)), 2)

    def test_demo_y_cli(self):
        self.assertEqual(len(bl.resultados_demo()), len(bl.DEMO))
        with tempfile.TemporaryDirectory() as temporal:
            destino = Path(temporal) / "ofertas"
            codigo = bl.main(["--demo", "--json", "--csv", "--salida", str(destino)])
            self.assertEqual(codigo, 0)
            datos = json.loads(Path(str(destino) + ".json").read_text(encoding="utf-8"))
            self.assertEqual(len(datos), len(bl.DEMO))
            self.assertTrue(Path(str(destino) + ".csv").exists())

    def test_listar_tiendas(self):
        with tempfile.TemporaryDirectory() as temporal:
            self.assertEqual(bl.main(["--listar-tiendas"]), 0)
            self.assertTrue(any("carrefour" in t.id for t in bl.TIENDAS))
            self.assertEqual(bl.main(["--tiendas", "no-existe", "--demo"]), 2)


if __name__ == "__main__":
    unittest.main()
