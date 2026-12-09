"""Mediciones distritales de vivienda en los archivos fechados del AMDA."""

import xml.etree.ElementTree as ET

from .fuentes import AMDA, DDI_HISTORICOS


CORTES = (
    ("2014-07", "III", 46, "F2"), ("2015-07", "III", 46, "F3"),
    ("2016-07", "III", 49, "F5"), ("2017-07", "III", 75, "F7"),
    ("2019-12", "IV", 110, "F1"), ("2024-12", "IV", 122, "F2"),
    ("2026-05", "IV", 132, "F2"),
)
# Indicador, variable en los cuestionarios III y IV, código de carencia.
VARIABLES_HISTORICAS = (
    ("sin_alcantarillado", "ALCANTA", "ind_tiene_alcantarillado", 2),
    ("sin_acueducto", "ACUEDUC", "ind_tiene_acueducto", 2),
    ("piso_tierra_arena", "PISO", "tip_mat_pisos", 5),
)


def serie_distrital(cache, cortes=CORTES):
    ns = {"": "http://www.icpsr.umich.edu/DDI"}
    filas = []
    for corte, instrumento, catalogo, archivo in cortes:
        nombre = "sisben_mayo_2026.xml" if catalogo == 132 else DDI_HISTORICOS[catalogo][0]
        raiz = ET.parse(cache / nombre)
        ficha = raiz.find(f"fileDscr[@ID='{archivo}']/fileTxt", ns)
        total = int(ficha.findtext("dimensns/caseQnty", namespaces=ns))
        for indicador, anterior, actual, carencia in VARIABLES_HISTORICAS:
            variable = anterior if instrumento == "III" else actual
            var = raiz.find(f"dataDscr/var[@files='{archivo}'][@name='{variable}']", ns)
            if var is None:
                raise ValueError(f"Falta {variable} en {corte}")
            frecuencias = {
                int(float(c.findtext("catValu", namespaces=ns))):
                int(c.findtext("catStat[@type='freq']", namespaces=ns))
                for c in var.findall("catgry", ns)
            }
            validos = int(var.findtext("sumStat[@type='vald']", namespaces=ns))
            faltantes = int(var.findtext("sumStat[@type='invd']", namespaces=ns))
            dominio = set(range(1, 7)) if indicador == "piso_tierra_arena" else {1, 2}
            if (set(frecuencias) != dominio or min(frecuencias.values()) < 0 or validos <= 0
                    or sum(frecuencias.values()) != validos or validos + faltantes != total):
                raise ValueError(f"Dominio o denominador inconsistente en {corte} para {variable}")
            casos = frecuencias[carencia]
            filas.append({
                "corte": corte, "instrumento": instrumento, "indicador": indicador,
                "casos": casos, "respuestas_validas": validos, "registros_archivo": total,
                "porcentaje": round(100 * casos / validos, 6),
                "catalogo": catalogo, "archivo_ddi": archivo, "variable_ddi": var.attrib["ID"],
                "url": f"{AMDA}/metadata/export/{catalogo}/ddi",
            })
    return filas
