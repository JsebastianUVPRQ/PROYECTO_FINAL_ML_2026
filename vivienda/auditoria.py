import csv
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

from openpyxl import load_workbook


COMUNAS = range(1, 23)
VARIABLES = (
    "cod_comuna", "cod_clase", "cod_corregimiento", "ind_tiene_alcantarillado",
    "tip_mat_pisos", "num_personas_hogar", "num_cuartos_dormir", "ind_tiene_acueducto",
)


def escribir_csv(ruta, filas):
    with ruta.open("w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(filas[0]), lineterminator="\n")
        escritor.writeheader()
        escritor.writerows(filas)


def auditar_diccionario(cache: Path):
    """Une la definición y el dominio del XLSX con los marginales del DDI."""
    raiz = ET.parse(cache / "sisben_mayo_2026.xml")
    ns = {"": "http://www.icpsr.umich.edu/DDI"}
    archivo = raiz.find("./fileDscr/fileTxt", ns)
    registros = int(archivo.findtext("dimensns/caseQnty", namespaces=ns))
    variables = {v.attrib["name"]: v for v in raiz.findall("./dataDscr/var", ns)}
    libro = load_workbook(cache / "diccionario_sisben_2026.xlsx", read_only=True, data_only=True)
    try:
        celdas = {
            fila[2]: (n, fila[4], fila[7])
            for n, fila in enumerate(libro["DD"].values, 1) if fila[2] in VARIABLES
        }
    finally:
        libro.close()
    diccionario, frecuencias = [], []
    for nombre in VARIABLES:
        var = variables[nombre]
        fila, descripcion, dominio = celdas[nombre]
        resumen = {s.attrib["type"]: s.text.strip() for s in var.findall("sumStat", ns)}
        validos, invalidos = int(resumen["vald"]), int(resumen["invd"])
        if validos + invalidos != registros:
            raise ValueError(f"Los registros del DDI no cuadran para {nombre}")
        diccionario.append({
            "variable": nombre, "id_ddi": var.attrib["ID"], "fila_hoja_DD": fila,
            "descripcion": descripcion.strip(), "dominio_documentado": str(dominio).replace("\n", " | "),
            "registros_corte": registros, "validos_ddi": validos, "invalidos_ddi": invalidos,
            "min_observado": resumen["min"], "max_observado": resumen["max"],
        })
        categorias = var.findall("catgry", ns)
        suma = 0
        for categoria in categorias:
            codigo = int(float(categoria.findtext("catValu", namespaces=ns)))
            frecuencia = int(categoria.findtext("catStat[@type='freq']", namespaces=ns))
            suma += frecuencia
            frecuencias.append({
                "variable": nombre, "codigo": codigo, "registros": frecuencia,
                "registros_validos_variable": validos, "corte": "2026-05",
            })
        if categorias and suma != validos:
            raise ValueError(f"Frecuencias incompletas en el DDI para {nombre}")
    return diccionario, frecuencias


def auditar_estratos(ruta: Path):
    """Contrasta las dos sumas del cuadro sin imputar sus discrepancias."""
    columnas = [f"Estrato {e}" for e in range(1, 7)]
    with ruta.open(encoding="utf-8-sig", newline="") as archivo:
        lector = csv.DictReader(archivo)
        lector.fieldnames = [c.strip() for c in lector.fieldnames]
        filas = list(lector)
    esperadas = [str(c) for c in COMUNAS] + ["Otros", "Total"]
    if Counter(f["Comuna"] for f in filas) != Counter(esperadas):
        raise ValueError("Se esperaba una fila por comuna, más Otros y Total")
    valores = {
        fila["Comuna"]: {c: int(fila[c]) for c in [*columnas, "Total"]} for fila in filas
    }
    if any(n < 0 for fila in valores.values() for n in fila.values()):
        raise ValueError("Conteo negativo en el cuadro distrital")
    cobertura = []
    for comuna in COMUNAS:
        fila = valores[str(comuna)]
        clasificados = sum(fila[c] for c in columnas)
        bajos = fila["Estrato 1"] + fila["Estrato 2"]
        consistente = clasificados == fila["Total"] and clasificados > 0
        cobertura.append({
            "comuna": comuna, "corte_estrato": 2015, "lados_estratos_1_y_2": bajos,
            "lados_total_publicado": fila["Total"], "lados_suma_seis_estratos": clasificados,
            "pct_lados_estratos_1_y_2": round(100 * bajos / clasificados, 4) if consistente else None,
            "estado_estrato": "consistente" if consistente else "revisar denominador",
            "cobertura_sisben_en_ddi_2026_05": "sin desglose por comuna",
        })
    controles = []
    for columna in [*columnas, "Total"]:
        comunas = sum(valores[str(c)][columna] for c in COMUNAS)
        otros = valores["Otros"][columna]
        publicado = valores["Total"][columna]
        controles.append({
            "columna": columna, "suma_22_comunas": comunas, "otros": otros,
            "total_publicado": publicado, "diferencia_detalle_menos_total": comunas + otros - publicado,
        })
    return cobertura, controles
