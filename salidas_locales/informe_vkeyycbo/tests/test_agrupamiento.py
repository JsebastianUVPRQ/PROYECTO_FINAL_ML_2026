import unittest

import numpy as np
from sklearn.metrics import silhouette_score

from scripts.agrupamiento import Particion, concordancia, exclusiones, mejor, particiones


class PruebasWard(unittest.TestCase):
    def test_tres_pares_separados_y_plano_equivalente(self):
        # Centros en un triángulo con tres pares muy cercanos tras escalar.
        xy = np.array([[0., 0.], [.1, .1], [10., 0.], [10.1, .1], [3., 10.], [3.1, 10.1]])
        comunas = np.array(list("123456"))
        x = np.stack([xy, xy], axis=-1)
        modelos = particiones(comunas, x, 1)
        esperado = [1, 1, 2, 2, 3, 3]
        self.assertEqual(mejor(modelos), 3)
        self.assertEqual(list(modelos[3].grupos.values()), esperado)
        self.assertAlmostEqual(modelos[3].silueta, silhouette_score(xy / xy.std(axis=0, ddof=1), esperado))
        self.assertEqual(set(modelos), {2, 3, 4})

    def test_rango_insuficiente_y_retiros(self):
        comunas = np.array(list("12345"))
        x = np.arange(5.)[:, None, None] * np.ones((1, 4, 2))
        self.assertEqual(particiones(comunas, x, 0), {})
        casos = list(exclusiones(comunas, x))
        self.assertEqual(len(casos), 7)
        for tipo, retiro, c, matriz in casos:
            if tipo == "comuna":
                self.assertNotIn(retiro, c)
                self.assertEqual(matriz.shape, (4, 4, 2))
            else:
                self.assertEqual(matriz.shape, (5, 3, 2))
        self.assertIsNone(mejor({}))

    def test_acuerdo_usa_claves_comunes_y_admite_otras_etiquetas(self):
        a = Particion({"3": 1, "7": 2, "2": 1, "1": 2}, .5)
        b = Particion({"2": 2, "1": 1, "3": 2, "4": 1}, .5)
        self.assertEqual(concordancia(a, b), (3, 1.0))
        self.assertEqual(mejor({4: b, 2: a}), 2)
