"""Auditoría de los archivos personales del Sisbén IV publicados por el AMDA."""

import argparse
import csv
import hashlib
import json
from collections import Counter
from contextlib import contextmanager
from io import TextIOWrapper
from pathlib import Path
from zipfile import ZipFile


COMUNAS = tuple(str(i) for i in range(1, 23))
TRAMOS = ("20-24", "25-44", "45-64", "65+")
INDICADORES = {
    "educacion": TRAMOS[1:],
    "actividad": TRAMOS,
    "internet": ("total",),
    "acueducto": ("total",),
    "edad_65_mas": ("total",),
}
EDADES = {f"{i}-{i + 4}": i for i in range(0, 80, 5)} | {"80 y más": 80}
CAMPOS = (
    "cod_clase", "cod_comuna", "rango_edad", "niv_educativo", "grado_alcanzado",
    "tip_actividad_mes", "ind_tiene_internet", "ind_tiene_acueducto", "grupo",
)
ZONAS = ("urbana_asignable", "rural", "geografia_faltante", "geografia_inconsistente")
MANIFIESTO = Path(__file__).resolve().parents[1] / "fuentes" / "cortes.csv"
EDADES_EXACTAS = {str(i): i for i in range(121)}
COMUNAS_CON_CERO = {c.zfill(2): c for c in COMUNAS}


@contextmanager
def abrir_csv(entrada):
    if entrada.suffix.lower() == ".zip":
        with ZipFile(entrada) as paquete:
            archivos = [f for f in paquete.namelist() if f.lower().endswith(".csv")]
            if len(archivos) != 1:
                raise ValueError("Se esperaba un único CSV en el archivo ZIP.")
            with paquete.open(archivos[0]) as contenido, TextIOWrapper(
                contenido, encoding="utf-8-sig", newline=""
            ) as archivo:
                yield archivo
    else:
        with entrada.open(encoding="utf-8-sig", newline="") as archivo:
            yield archivo


def zona(clase, comuna):
    if not clase or not comuna:
        return "geografia_faltante"
    if clase == "1" and comuna in COMUNAS:
        return "urbana_asignable"
    if clase in ("2", "3") and comuna == "99":
        return "rural"
    return "geografia_inconsistente"


def educacion(nivel, grado):
    if nivel in ("0", "1", "2", "3"):
        return False
    if nivel in ("5", "6", "7"):
        return True
    if nivel == "4":
        if grado in ("11", "12", "13"):
            return True
        if grado == "10":
            return False
    return None


def tramo_analitico(edad):
    if edad >= 65:
        return "65+"
    if edad >= 45:
        return "45-64"
    if edad >= 25:
        return "25-44"
    return "20-24"


def contar(celda, respuesta):
    celda[0] += 1
    if respuesta is not None:
        celda[1] += 1
        celda[2] += int(respuesta)


def escribir_csv(ruta, columnas, filas):
    with ruta.open("w", encoding="utf-8", newline="") as archivo:
        tabla = csv.writer(archivo, lineterminator="\n")
        tabla.writerow(columnas)
        tabla.writerows(filas)


def porcentaje(a, n):
    return round(100 * a / n, 6) if n else ""


def auditar(entrada, salida, huella_esperada=None, estudio=None, *, corte=None, manifiesto=MANIFIESTO):
    if estudio is None and corte is None:
        estudio = 132  # Compatibilidad con la invocación inicial sobre el CSV de 2026.
    with manifiesto.open(encoding="utf-8-sig", newline="") as archivo:
        fuentes = [f for f in csv.DictReader(archivo)
                   if (estudio is None or int(f["estudio_amda"]) == estudio)
                   and (corte is None or f["corte"] == corte)]
    if len(fuentes) != 1:
        raise ValueError("El estudio y el corte deben identificar una sola fila en el manifiesto.")
    fuente = fuentes[0]
    if fuente["formato"] not in ("edad_en_anios", "edad_quinquenal"):
        raise ValueError(f"Formato pendiente de armonización: {fuente['formato']}")
    edad_exacta = fuente["formato"] == "edad_en_anios"
    geografia = Counter()
    zonas = Counter()
    edades = Counter()
    grupos = Counter()
    sin_edad = Counter()
    codigos = Counter()
    urbano = Counter()
    conteos = {(c, i, t): [0, 0, 0] for c in COMUNAS
               for i, tramos in INDICADORES.items() for t in tramos}
    servicios = {"1": True, "2": False}
    actividades = {str(i): i == 1 for i in range(8)}
    with abrir_csv(entrada) as archivo:
        lector = csv.reader(archivo, delimiter="," if edad_exacta else ";", strict=True)
        campos = next(lector, [])
        comunes = tuple("edad_calculada" if edad_exacta and c == "rango_edad" else c for c in CAMPOS[:-1])
        requeridos = {*comunes, "cod_mpio" if edad_exacta else "grupo"}
        if len(set(campos)) != len(campos) or not requeridos.issubset(campos):
            raise ValueError("Se esperaba el CSV del AMDA con columnas únicas. "
                             f"Campos ausentes: {sorted(set(requeridos) - set(campos))}")
        indices = [campos.index(campo) for campo in comunes]
        idx_municipio = campos.index("cod_mpio") if "cod_mpio" in campos else None
        idx_grupo = campos.index("grupo") if "grupo" in campos else None
        for fila in lector:
            if not fila:
                continue
            if len(fila) != len(campos):
                raise ValueError(f"Ancho de fila incorrecto en la línea {lector.line_num}")
            clase, comuna, banda, nivel, grado, actividad, internet, agua = (
                fila[i].strip() for i in indices
            )
            if idx_municipio is not None and fila[idx_municipio].strip() != "76001":
                raise ValueError(f"Municipio distinto de Cali en la línea {lector.line_num}")
            comuna = COMUNAS_CON_CERO.get(comuna, comuna)
            asignacion = zona(clase, comuna)
            geografia[clase, comuna, asignacion] += 1
            zonas[asignacion] += 1
            if asignacion != "urbana_asignable":
                continue
            urbano[comuna] += 1
            if idx_grupo is not None:
                grupo = fila[idx_grupo].strip()
                grupos[comuna, grupo if grupo in ("A", "B", "C", "D") else "sin_clasificar"] += 1
            contar(conteos[comuna, "internet", "total"], servicios.get(internet))
            contar(conteos[comuna, "acueducto", "total"], servicios.get(agua))
            edad = EDADES_EXACTAS.get(banda) if edad_exacta else EDADES.get(banda.replace("–", "-"))
            edades[comuna, banda] += 1
            contar(conteos[comuna, "edad_65_mas", "total"], None if edad is None else edad >= 65)
            if edad is None:
                sin_edad[comuna] += 1
                continue
            if edad >= 20:
                tramo = tramo_analitico(edad)
                contar(conteos[comuna, "actividad", tramo], actividades.get(actividad))
                codigos["actividad_20_mas", actividad, ""] += 1
                if edad >= 25:
                    contar(conteos[comuna, "educacion", tramo], educacion(nivel, grado))
                    codigos["educacion_25_mas", nivel, grado] += 1
    if not zonas.total():
        raise ValueError("El archivo no contiene registros.")

    with entrada.open("rb") as archivo:
        huella = hashlib.file_digest(archivo, "sha256").hexdigest()
    if huella_esperada and huella != huella_esperada.lower():
        raise ValueError("La huella SHA-256 difiere de la versión solicitada.")
    salida.mkdir(parents=True, exist_ok=True)
    balance = {
        "estudio": fuente["identificador"], "catalogo_amda": int(fuente["estudio_amda"]),
        "recurso": int(fuente["recurso"]), "corte": fuente["corte"], "archivo": entrada.name,
        "sha256": huella, "bytes": entrada.stat().st_size, "filas": zonas.total(),
        "columnas": len(campos), "balance": {z: zonas[z] for z in ZONAS},
        "comunas_con_filas": len(urbano), "urbanos_sin_edad_interpretable": sin_edad.total(),
    }
    (salida / "balance.json").write_text(json.dumps(balance, ensure_ascii=False, indent=2) + "\n",
                                         encoding="utf-8", newline="\n")
    escribir_csv(salida / "geografia.csv", ("clase", "comuna", "decision", "filas"),
                 ((*k, v) for k, v in sorted(geografia.items())))
    escribir_csv(salida / "cobertura.csv", ("comuna", "filas_urbanas", "sin_edad_interpretable"),
                 ((c, urbano[c], sin_edad[c]) for c in COMUNAS))
    escribir_csv(salida / "edades.csv", ("comuna", "rango_fuente", "filas"),
                 ((*k, v) for k, v in sorted(edades.items())))
    escribir_csv(salida / "codigos_observados.csv", ("universo", "codigo", "grado", "filas"),
                 ((*k, v) for k, v in sorted(codigos.items())))
    escribir_csv(salida / "grupos.csv", ("comuna", "grupo", "filas", "clasificadas", "porcentaje"),
                 ((c, g, grupos[c, g], urbano[c] - grupos[c, "sin_clasificar"],
                   porcentaje(grupos[c, g], urbano[c] - grupos[c, "sin_clasificar"])
                   if g != "sin_clasificar" else "")
                  for c in COMUNAS if idx_grupo is not None for g in ("A", "B", "C", "D", "sin_clasificar")))
    escribir_csv(salida / "conteos.csv",
                 ("comuna", "indicador", "tramo", "elegibles", "validas", "positivas",
                  "sin_respuesta_interpretable", "porcentaje", "minimo_pct", "maximo_pct"),
                 ((*k, e, v, p, e - v, porcentaje(p, v), porcentaje(p, e), porcentaje(p + e - v, e))
                  for k, (e, v, p) in conteos.items()))
    escribir_csv(salida / "conteos_comunales.csv", ("comuna", "indicador", "tramo", "validas", "positivas"),
                 ((*k, v, p) for k, (_, v, p) in conteos.items()))
    resumen = []
    for indicador, tramos in INDICADORES.items():
        celdas = [conteos[c, indicador, t] for c in COMUNAS for t in tramos]
        e, v, p = map(sum, zip(*celdas))
        resumen.append((balance["corte"], indicador, e, v, p, e-v, porcentaje(p, e), porcentaje(p+e-v, e)))
    escribir_csv(salida / "respuesta_urbana.csv", ("corte", "indicador", "elegibles", "validas",
                 "positivas", "sin_respuesta_interpretable", "minimo_pct", "maximo_pct"), resumen)
    totales_grupo = {g: sum(grupos[c, g] for c in COMUNAS) for g in ("A", "B", "C", "D")}
    clasificadas = sum(totales_grupo.values())
    escribir_csv(salida / "clasificacion_urbana.csv", ("corte", "grupo", "filas", "clasificadas", "pct"),
                 ((balance["corte"], g, n, clasificadas, porcentaje(n, clasificadas))
                  for g, n in totales_grupo.items() if idx_grupo is not None))
    return balance


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entrada", type=Path)
    parser.add_argument("--salida", type=Path, default=Path("salidas_locales"))
    parser.add_argument("--sha256", help="Huella de la versión esperada para validar la descarga.")
    parser.add_argument("--estudio", type=int, help="Número de estudio del catálogo AMDA.")
    parser.add_argument("--corte", help="Periodo del archivo tal como figura en el manifiesto.")
    parser.add_argument("--manifiesto", type=Path, default=MANIFIESTO,
                        help="Inventario con identificadores, periodos y formatos de origen.")
    args = parser.parse_args()
    balance = auditar(args.entrada, args.salida, args.sha256, args.estudio,
                      corte=args.corte, manifiesto=args.manifiesto)
    print(json.dumps(balance, ensure_ascii=False, indent=2))
