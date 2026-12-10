import csv
import io
import json
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from scripts.auditar import CAMPOS, COMUNAS, INDICADORES, auditar, escribir_csv
from scripts.comparar import calcular, leer_conteos
from scripts.historico import cambios, leer_cortes


class PruebasHistorico(unittest.TestCase):
    def test_zip_de_2024_ceros_iniciales_y_edades_fuera_de_rango(self):
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)
            entrada = carpeta / "2024.zip"
            texto = io.StringIO()
            tabla = csv.writer(texto)
            tabla.writerow(("", *CAMPOS[:2], "edad_calculada", *CAMPOS[3:-1], "cod_mpio"))
            for i, edad in enumerate(("19", "20", "25", "120", "238", "")):
                tabla.writerow((i, "1", "01", edad, "4", "11", "1", "1", "2", "76001"))
            with ZipFile(entrada, "w") as archivo:
                archivo.writestr("carpeta/archivo.csv", texto.getvalue())
            balance = auditar(entrada, carpeta, estudio=122)
            conteos = leer_conteos(carpeta / "conteos_comunales.csv")
            self.assertEqual(balance["urbanos_sin_edad_interpretable"], 2)
            self.assertEqual(balance["recurso"], 1836)
            self.assertEqual(conteos["1", "edad_65_mas", "total"], (4, 1))
            self.assertEqual(conteos["1", "actividad", "20-24"], (1, 1))
            self.assertEqual(conteos["1", "educacion", "25-44"], (1, 1))
            self.assertEqual(conteos["1", "internet", "total"], (6, 6))
            with (carpeta / "grupos.csv").open(encoding="utf-8") as f:
                self.assertEqual(list(csv.DictReader(f)), [])

            manifiesto = carpeta / "fuentes.csv"
            escribir_csv(manifiesto, ("corte", "estudio_amda", "identificador", "recurso", "formato"),
                         [("2021-03", 220, "prueba", 101, "edad_en_anios"),
                          ("2022-09", 220, "prueba", 102, "edad_en_anios")])
            with self.assertRaisesRegex(ValueError, "una sola fila"):
                auditar(entrada, carpeta, estudio=220, manifiesto=manifiesto)
            nuevo = auditar(entrada, carpeta, corte="2022-09", manifiesto=manifiesto)
            self.assertEqual((nuevo["catalogo_amda"], nuevo["corte"], nuevo["recurso"]), (220, "2022-09", 102))

    def test_referencia_fija_con_cambio_de_composicion_y_soporte(self):
        anterior = {(c, i, t): (0, 0) for c in COMUNAS for i, ts in INDICADORES.items() for t in ts}
        actual = anterior.copy()
        for t, a, b in zip(INDICADORES["educacion"], [(60, 48), (20, 8), (20, 8)],
                           [(20, 16), (30, 12), (50, 20)]):
            anterior["1", "educacion", t] = a
            actual["1", "educacion", t] = b
        actual["2", "educacion", "25-44"] = (100, 90)
        serie = {}
        for corte, datos in (("2020-11", anterior), ("2022-04", actual)):
            _, tasas = calcular(datos, anterior, incluir_total=True)
            serie[corte] = {(t.comuna, t.indicador): t for t in tasas}
        t = serie["2022-04"]["1", "educacion"]
        self.assertAlmostEqual(t.cruda_pct, 48)
        self.assertAlmostEqual(t.ajustada_pct, 64)
        self.assertIsNone(serie["2022-04"]["2", "educacion"].ajustada_pct)
        total = serie["2022-04"]["urbano", "educacion"]
        self.assertEqual((total.validas, total.positivas), (200, 138))
        self.assertAlmostEqual(total.cruda_pct, 69)
        self.assertAlmostEqual(total.ajustada_pct, 69)  # 0,6 × (106/120) + 0,4 × 0,4
        filas = {r[2:4]: r for r in cambios(serie, "2020-11", "2022-04")}
        self.assertAlmostEqual(filas["1", "educacion"][6], -16)
        self.assertAlmostEqual(filas["1", "educacion"][9], 0)
        self.assertIsNone(filas["2", "educacion"][9])

    def test_manifiesto_multianual_ordenado_y_rechazo_de_fuente_repetida(self):
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)
            conteos = carpeta / "conteos.csv"
            escribir_csv(conteos, ("comuna", "indicador", "tramo", "validas", "positivas"),
                         ((c, i, t, 0, 0) for c in COMUNAS for i, ts in INDICADORES.items() for t in ts))
            manifiesto = carpeta / "cortes.csv"
            campos = ("corte", "estudio_amda", "conteos", "balance")
            periodos = ["2026-01", "2019-12", "2025-05"]
            for k, corte in enumerate(periodos):
                meta = {"corte": corte, "catalogo_amda": k, "sha256": f"{k:064x}",
                        "filas": 0, "urbanos_sin_edad_interpretable": 0, "balance": {"urbana_asignable": 0}}
                (carpeta / f"{corte}.json").write_text(json.dumps(meta), encoding="utf-8")
            filas = [(p, k, conteos.name, f"{p}.json") for k, p in enumerate(periodos)]
            escribir_csv(manifiesto, campos, filas)
            self.assertEqual(list(leer_cortes(manifiesto)), sorted(periodos))
            repetido = carpeta / filas[-1][-1]
            meta = json.loads(repetido.read_text(encoding="utf-8"))
            meta["sha256"] = "0" * 64
            repetido.write_text(json.dumps(meta), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "corte único"):
                leer_cortes(manifiesto)
