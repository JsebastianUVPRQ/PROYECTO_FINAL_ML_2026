import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import pandas as pd
import pyreadstat

from vivienda.auditoria import VARIABLES
from vivienda.sisben import agregar, main


class AgregacionTest(unittest.TestCase):
    def test_universos_geograficos_y_denominadores(self):
        # comuna, clase, corregimiento, alcantarillado, piso, personas, cuartos, acueducto
        datos = pd.DataFrame([
            (1, 1, 0, 2, 5, 4, 2, 1),
            (1, 1, 0, 1, 2, 3, 1, 2),
            (1, 1, 0, 9, None, 3, 0, 1),
            (2, 1, 0, None, 3, None, 1, 2),
            (99, 2, 51, 2, 5, 4, 1, 2),
            (99, 3, 99, 2, 5, 4, 1, 2),
            (1, 3, 51, 2, 5, 4, 1, 2),
            (None, 1, 0, 1, 2, 3, 1, 2),
        ], columns=VARIABLES)
        matriz, balance = agregar(datos, {"num_personas_hogar": 18, "num_cuartos_dormir": 13})
        self.assertEqual(balance, {"urbano": 4, "rural": 2, "ubicacion_faltante": 1, "ubicacion_ambigua": 1})
        self.assertEqual(list(matriz.index), list(range(1, 23)))
        comuna = matriz.loc[1]
        self.assertEqual(comuna.n_sin_alcantarillado, 1)
        self.assertEqual(comuna.validos_sin_alcantarillado, 2)
        self.assertEqual(comuna.excluidos_sin_alcantarillado, 1)
        self.assertAlmostEqual(comuna.fraccion_excluida_sin_alcantarillado, 1 / 3)
        self.assertEqual(comuna.pct_piso_tierra_arena, 50)
        self.assertEqual(comuna.excluidos_ocupacion, 1)
        self.assertEqual(comuna.mediana_personas_doc_por_cuarto, 2.5)
        self.assertEqual(comuna.p25_personas_doc_por_cuarto, 2.25)
        self.assertEqual(comuna.p75_personas_doc_por_cuarto, 2.75)
        self.assertTrue(comuna.comparable_tres_dimensiones)
        self.assertTrue(pd.isna(matriz.loc[2, "pct_sin_alcantarillado"]))
        self.assertFalse(matriz.loc[2, "comparable_tres_dimensiones"])
        self.assertEqual(matriz.loc[3, "registros_urbanos"], 0)
        self.assertTrue(pd.isna(matriz.loc[3, "mediana_personas_doc_por_cuarto"]))

    @patch("vivienda.sisben.preparar_archivos")
    def test_lectura_sav_y_rechazo_de_otro_corte(self, _preparar_archivos):
        datos = pd.DataFrame([(1, 1, 0, 2, 5, 4, 2, 1)], columns=VARIABLES)
        diccionario = [
            {"variable": nombre, "max_observado": maximo, "registros_corte": 1}
            for nombre, maximo in [("num_personas_hogar", 18), ("num_cuartos_dormir", 13)]
        ]
        frecuencias = [{"variable": "tip_mat_pisos", "codigo": 5, "registros": 1}]
        with TemporaryDirectory() as carpeta:
            base = Path(carpeta)
            sav = base / "prueba.sav"
            salida = base / "agregados"
            pyreadstat.write_sav(datos, sav)
            with patch("vivienda.sisben.auditar_diccionario", return_value=(diccionario, frecuencias)):
                main([str(sav), "--salida", str(salida)])
                matriz = pd.read_csv(salida / "matriz_comunal.csv").set_index("comuna")
                self.assertEqual(matriz.loc[1, "mediana_personas_doc_por_cuarto"], 2)
                self.assertEqual(len(matriz), 22)
                self.assertEqual(json.loads((salida / "fuente.json").read_text())["registros"], 1)
                datos.loc[0, "tip_mat_pisos"] = 2
                pyreadstat.write_sav(datos, sav)
                with self.assertRaisesRegex(ValueError, "frecuencias"):
                    main([str(sav), "--salida", str(base / "otro_corte")])
                self.assertFalse((base / "otro_corte").exists())

    @patch("vivienda.sisben.preparar_archivos")
    def test_csv_ajeno_se_rechaza_antes_de_agregar(self, _preparar_archivos):
        with TemporaryDirectory() as carpeta:
            base = Path(carpeta)
            archivo = base / "otra_version.csv"
            archivo.write_text("cod_comuna\n1\n", encoding="utf-8")
            with patch("vivienda.sisben.auditar_diccionario", return_value=([], [])):
                with self.assertRaisesRegex(ValueError, "versión auditada"):
                    main([str(archivo), "--salida", str(base / "salida")])
            self.assertFalse((base / "salida").exists())


if __name__ == "__main__":
    unittest.main()
