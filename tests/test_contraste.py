import unittest

import numpy as np
import pandas as pd

from vivienda.auditoria import COMUNAS
from vivienda.contraste import predecir_por_estrato
from vivienda.idesc import resumir_predios
from vivienda.perfiles import INDICADORES


class ContrasteViviendaTest(unittest.TestCase):
    def test_recuento_predial_con_geometrias_repetidas_y_atipicas(self):
        filas = [
            {"FID": str(c), "estnpn": f"{c:030d}", "estidcomuna": str(c), "estidestra": "2",
             "estaties": "", "estestrati": "", "esttipestr": "Urbano"} for c in COMUNAS
        ]
        filas += [dict(filas[0], FID="23"), dict(filas[1], FID="24", estidestra="4")]
        filas[2].update(estaties="Activo", estestrati="5: Medio-alto")
        filas[3].update(estaties="Inactivo", estestrati="5: Medio-alto")
        filas[4].update(estaties="Activo", estestrati="")
        resumen = resumir_predios(pd.DataFrame(filas))
        self.assertEqual(resumen.loc[1, "filas_wfs"], 2)
        self.assertEqual(resumen.loc[1, "predios_unicos"], 1)
        self.assertEqual(resumen.loc[2, "conflicto"], 1)
        self.assertTrue(pd.isna(resumen.loc[2, "pct_predios_1_y_2"]))
        self.assertEqual(resumen.loc[3, "estrato_5"], 1)
        self.assertEqual(resumen.loc[4, "estrato_2"], 1)
        self.assertEqual(resumen.loc[5, "sin_clase"], 1)

    def test_la_comuna_omitida_no_interviene_en_su_prediccion(self):
        tabla = pd.DataFrame({"pct_predios_1_y_2": [0., 10., 20., 30.]}, index=[1, 2, 3, 4])
        for col in INDICADORES:
            tabla[col] = 2 * tabla.pct_predios_1_y_2
        col = next(iter(INDICADORES))
        tabla.loc[4, col] = 1000
        predicciones, _ = predecir_por_estrato(tabla)
        pliegue = predicciones.set_index(["indicador", "comuna"]).loc[(col, 4)]
        np.testing.assert_allclose([pliegue.prediccion_estrato, pliegue.prediccion_media], [60, 20])
