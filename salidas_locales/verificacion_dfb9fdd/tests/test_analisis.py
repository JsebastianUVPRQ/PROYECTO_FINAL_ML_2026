import csv
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np

from scripts.auditar import CAMPOS, COMUNAS, INDICADORES, auditar
from scripts.comparar import calcular, leer_conteos
from scripts.perfiles import VARIABLES, analizar, comparar_distancias


class PruebasAnalisis(unittest.TestCase):
    def test_universos_y_codigos(self):
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)
            entrada = carpeta / "entrada.csv"
            with entrada.open("w", newline="", encoding="utf-8-sig") as f:
                tabla = csv.writer(f, delimiter=";")
                tabla.writerow(CAMPOS)
                tabla.writerows([
                    ("1", "1", "15–19", "4", "11", "1", "1", "2", "A"),
                    ("1", "1", "20–24", "4", "11", "0", "1", "2", "B"),
                    ("1", "1", "25–29", "4", "11", "1", "2", "1", "B"),
                    ("1", "1", "35–39", "4", "99", "9", "", "1", "D"),
                    ("1", "1", "80 y más", "4", "10", "2", "1", "1", "C"),
                    ("1", "1", "", "6", "1", "1", "2", "1", ""),
                    ("2", "99", "65–69", "6", "2", "1", "1", "1", "A"),
                    ("1", "99", "25–29", "4", "11", "1", "2", "1", "C"),
                    ("", "1", "25–29", "4", "11", "1", "2", "1", "B"),
                ])
            balance = auditar(entrada, carpeta)
            self.assertEqual(balance["filas"], 9)
            self.assertEqual(list(balance["balance"].values()), [6, 1, 1, 1])
            self.assertEqual(balance["urbanos_sin_edad_interpretable"], 1)
            conteos = leer_conteos(carpeta / "conteos.csv")
            self.assertEqual(conteos["1", "actividad", "20-24"], (1, 0))
            self.assertEqual(conteos["1", "educacion", "25-44"], (1, 1))
            self.assertEqual(conteos["1", "educacion", "65+"], (1, 0))
            self.assertEqual(conteos["1", "internet", "total"], (5, 3))
            self.assertEqual(conteos["1", "edad_65_mas", "total"], (5, 1))
            with (carpeta / "conteos.csv").open(encoding="utf-8") as f:
                celda = next(r for r in csv.DictReader(f)
                             if (r["comuna"], r["indicador"], r["tramo"]) == ("1", "educacion", "25-44"))
            self.assertEqual((float(celda["minimo_pct"]), float(celda["maximo_pct"])), (50, 100))

    def test_pesos_comunes_y_celdas_vacias(self):
        conteos = {(c, i, t): (0, 0) for c in COMUNAS for i, ts in INDICADORES.items() for t in ts}
        for c, valores in [("1", [(60, 48), (20, 8), (20, 8)]),
                           ("2", [(40, 32), (30, 12), (30, 12)])]:
            for t, valor in zip(INDICADORES["educacion"], valores):
                conteos[c, "educacion", t] = valor
        pesos, tasas = calcular(conteos)
        self.assertEqual([r[-1] for r in pesos if r[0] == "educacion"], [.5, .25, .25])
        par = [r for r in tasas if r[1] == "educacion"]
        self.assertEqual([r[4] for r in par[:2]], [64, 56])
        for r in par[:2]:
            self.assertAlmostEqual(r[5], 60)
        conteos["1", "educacion", "65+"] = (0, 0)
        _, tasas = calcular(conteos)
        fila = next(r for r in tasas if r[:2] == ("1", "educacion"))
        self.assertIsNotNone(fila[4])
        self.assertIsNone(fila[5])

    def test_pca_unidades_comunes_y_reconstruccion(self):
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)
            entrada = carpeta / "tasas.csv"
            with entrada.open("w", newline="", encoding="utf-8") as f:
                tabla = csv.writer(f)
                tabla.writerow(("comuna", "indicador", "cruda_pct", "ajustada_pct"))
                for c in range(1, 6):
                    for j, i in enumerate(VARIABLES):
                        valor = c * (j + 1) if i != "internet" else 3
                        ajustada = "" if c == 5 and i == "actividad" else valor + 1
                        tabla.writerow((c, i, valor, ajustada))
            analizar(entrada, carpeta)
            def filas(nombre):
                with (carpeta / nombre).open(encoding="utf-8") as f:
                    return list(csv.DictReader(f))
            comunas = filas("pca_comunas.csv")
            self.assertEqual([r["comuna"] for r in comunas if r["incluida"] == "1"], ["1", "2", "3", "4"])
            self.assertEqual(filas("pca_escalas.csv")[2]["incluido"], "0")
            for r in filas("pca_reconstruccion.csv"):
                self.assertLess(float(r["error_absoluto_medio_pp"]), 1e-12)
            np.testing.assert_allclose([float(r["varianza_explicada_pct"]) for r in filas("pca_espectro.csv")
                                        if r["componente"] == "1"], [100, 100])

    def test_distancias_con_empate(self):
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)
            x = np.array([[[0., 0.]], [[1., 1.]], [[2., 3.]]])
            comparar_distancias(np.array(["1", "2", "3"]), x, carpeta)
            with (carpeta / "vecinos.csv").open(encoding="utf-8") as f:
                vecinos = list(csv.DictReader(f))
            self.assertEqual(vecinos[1]["vecinas_crudas"], "1|3")
            self.assertEqual(vecinos[1]["vecinas_ajustadas"], "1")
            resumen = json.loads((carpeta / "proximidad.json").read_text())
            self.assertEqual(resumen["conservan_vecinas"], 2)
            self.assertAlmostEqual(resumen["spearman_distancias"], 3**0.5 / 2)
