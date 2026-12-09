from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as ET

from vivienda.historia import CORTES, VARIABLES_HISTORICAS, serie_distrital


class HistoriaTest(unittest.TestCase):
    def test_dos_cortes_en_el_mismo_diccionario(self):
        raiz = ET.Element("codeBook", xmlns="http://www.icpsr.umich.edu/DDI")
        variables = ET.SubElement(raiz, "dataDscr")
        for archivo, total in [("F2", 10), ("F3", 20)]:
            ficha = ET.SubElement(raiz, "fileDscr", ID=archivo)
            dimension = ET.SubElement(ET.SubElement(ficha, "fileTxt"), "dimensns")
            ET.SubElement(dimension, "caseQnty").text = str(total)
            for indicador, nombre, _, carencia in VARIABLES_HISTORICAS:
                var = ET.SubElement(variables, "var", files=archivo, name=nombre, ID=archivo + nombre)
                ET.SubElement(var, "sumStat", type="vald").text = str(total - 1)
                ET.SubElement(var, "sumStat", type="invd").text = "1"
                codigos = range(1, 7) if indicador == "piso_tierra_arena" else (1, 2)
                for c in codigos:
                    categoria = ET.SubElement(var, "catgry")
                    ET.SubElement(categoria, "catValu").text = str(c)
                    frecuencia = total - len(codigos) if c == carencia else 1
                    ET.SubElement(categoria, "catStat", type="freq").text = str(frecuencia)
        with TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / "sisben_2015.xml"
            ET.ElementTree(raiz).write(ruta)
            filas = serie_distrital(ruta.parent, CORTES[:2])
            self.assertEqual([fila["respuestas_validas"] for fila in filas], [9] * 3 + [19] * 3)
            self.assertAlmostEqual(filas[3]["porcentaje"], 100 * 18 / 19, places=5)
            categoria.find("catStat").text = "99"
            ET.ElementTree(raiz).write(ruta)
            with self.assertRaisesRegex(ValueError, "denominador"):
                serie_distrital(ruta.parent, CORTES[:2])
