"""Indicadores de vivienda por registro urbano del catálogo 132 de Cali."""

import argparse
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import pandas as pd
import pyreadstat

from .auditoria import COMUNAS, VARIABLES, auditar_diccionario, escribir_csv
from .fuentes import AMDA, preparar_archivos
from .historia import VARIABLES_HISTORICAS, serie_distrital


CSV_1909_SHA256 = "c5780ba8e4b5b655e267df335e8fbd9b6b8802cc391b15b392642705d11b4754"
ZIP_1836_SHA256 = "678ab3617a87bb2e0f04d797f277142a52aa031ecf1bf02e6c6a9290ed7452e0"
CSV_1836 = "jupiter/sisben_4_anonimo_2024dic.csv"


def agregar(datos, limites):
    comuna, clase, corregimiento = (datos[c] for c in VARIABLES[:3])
    urbana = comuna.isin(COMUNAS) & clase.eq(1) & corregimiento.eq(0)
    rural = comuna.eq(99) & clase.isin([2, 3]) & corregimiento.isin([0, *range(51, 66), 99])
    falta = datos[list(VARIABLES[:3])].isna().any(axis=1)
    balance = {
        "urbano": int(urbana.sum()), "rural": int(rural.sum()), "ubicacion_faltante": int(falta.sum()),
        "ubicacion_ambigua": int((~(urbana | rural | falta)).sum()),
    }
    urbanos = datos.loc[urbana]
    grupos = urbanos.groupby("cod_comuna")
    cobertura = grupos.size().reindex(COMUNAS, fill_value=0)
    matriz = pd.DataFrame({"registros_urbanos": cobertura})
    for variable, nombre, elegibles, carencia in [
        ("ind_tiene_alcantarillado", "sin_alcantarillado", [1, 2], 2),
        ("tip_mat_pisos", "piso_tierra_arena", range(1, 7), 5),
        ("ind_tiene_acueducto", "sin_acueducto", [1, 2], 2),
    ]:
        valores = urbanos[variable]
        validos = valores.isin(elegibles).groupby(urbanos.cod_comuna).sum().reindex(COMUNAS, fill_value=0)
        casos = valores.eq(carencia).groupby(urbanos.cod_comuna).sum().reindex(COMUNAS, fill_value=0)
        matriz[f"n_{nombre}"] = casos
        matriz[f"validos_{nombre}"] = validos
        matriz[f"excluidos_{nombre}"] = cobertura - validos
        matriz[f"fraccion_excluida_{nombre}"] = (cobertura - validos) / cobertura.where(cobertura > 0)
        matriz[f"pct_{nombre}"] = 100 * casos / validos.where(validos > 0)

    personas = urbanos["num_personas_hogar"]
    cuartos = urbanos["num_cuartos_dormir"]
    valida = (personas.between(1, limites["num_personas_hogar"]) & personas.mod(1).eq(0)
              & cuartos.between(1, limites["num_cuartos_dormir"]) & cuartos.mod(1).eq(0))
    razones = (personas[valida] / cuartos[valida]).groupby(urbanos.loc[valida, "cod_comuna"])
    matriz["validos_ocupacion"] = razones.size().reindex(COMUNAS, fill_value=0)
    matriz["excluidos_ocupacion"] = cobertura - matriz["validos_ocupacion"]
    matriz["fraccion_excluida_ocupacion"] = matriz.excluidos_ocupacion / cobertura.where(cobertura > 0)
    for nombre, q in [("p25", .25), ("mediana", .5), ("p75", .75)]:
        matriz[f"{nombre}_personas_doc_por_cuarto"] = razones.quantile(q)
    matriz["comparable_tres_dimensiones"] = (
        (matriz.validos_sin_alcantarillado > 0) & (matriz.validos_piso_tierra_arena > 0)
        & (matriz.validos_ocupacion > 0)
    )
    matriz.index.name = "comuna"
    return matriz, balance


def leer_diciembre_2024(ruta, cache, huella):
    if huella != ZIP_1836_SHA256:
        raise ValueError("El ZIP difiere de la versión auditada del recurso 1836")
    preparar_archivos(cache, ("sisben_2024.xml",))
    with ZipFile(ruta) as comprimido, comprimido.open(CSV_1836) as archivo:
        datos = pd.read_csv(archivo, usecols=list(VARIABLES))
    indicadores = {nombre: (col, codigo) for nombre, _, col, codigo in VARIABLES_HISTORICAS}
    for fila in serie_distrital(cache, cortes=[("2024-12", "IV", 122, "F2")]):
        col, codigo = indicadores[fila["indicador"]]
        if (len(datos) != fila["registros_archivo"] or datos[col].notna().sum() != fila["respuestas_validas"]
                or datos[col].eq(codigo).sum() != fila["casos"]):
            raise ValueError(f"Las frecuencias del ZIP difieren del DDI de diciembre para {col}")
    ficha = {"catalogo": 122, "recurso": 1836, "formato": "CSV", "archivo": CSV_1836,
             "corte": "2024-12", "sha256_zip": huella, "url": f"{AMDA}/catalog/122/get-microdata"}
    return datos, ficha


def guardar_matriz(datos, limites, ficha, salida, conciliacion=()):
    matriz, balance = agregar(datos, limites)
    if sum(balance.values()) != len(datos) or matriz.registros_urbanos.sum() != balance["urbano"]:
        raise ValueError("El balance geográfico difiere del número de registros")
    salida.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=salida) as carpeta:
        temporal = Path(carpeta)
        matriz.to_csv(temporal / "matriz_comunal.csv", float_format="%.6f", lineterminator="\n")
        escribir_csv(temporal / "balance_territorial.csv", [
            {"ubicacion": grupo, "registros": n} for grupo, n in balance.items()
        ])
        if conciliacion:
            escribir_csv(temporal / "comparacion_csv_ddi.csv", conciliacion)
        ficha.update({"unidad": "registro del " + ficha["formato"], "registros": len(datos)})
        (temporal / "fuente.json").write_text(json.dumps(ficha, indent=2) + "\n", encoding="utf-8")
        for archivo in temporal.iterdir():
            archivo.replace(salida / archivo.name)
    print(f"{balance['urbano']} registros urbanos. Matriz de 22 comunas en {salida}.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archivo", type=Path, help="ZIP de 2024 (1836), CSV de 2026 (1909) o SAV de mayo de 2026")
    parser.add_argument("--cache", type=Path, default=Path("datos/local/fuentes_publicas"))
    parser.add_argument("--salida", type=Path)
    args = parser.parse_args(argv)
    with args.archivo.open("rb") as fuente:
        huella = hashlib.file_digest(fuente, "sha256").hexdigest()
    if args.archivo.suffix.lower() == ".zip":
        datos, ficha = leer_diciembre_2024(args.archivo, args.cache, huella)
        limites = datos[["num_personas_hogar", "num_cuartos_dormir"]].max().to_dict()
        guardar_matriz(datos, limites, ficha, args.salida or Path("resultados/vivienda/2024-12"))
        return
    preparar_archivos(args.cache, ("sisben_mayo_2026.xml", "diccionario_sisben_2026.xlsx"))
    diccionario, frecuencias = auditar_diccionario(args.cache)
    es_csv = args.archivo.suffix.lower() == ".csv"
    if es_csv:
        if huella != CSV_1909_SHA256:
            raise ValueError("El CSV difiere de la versión auditada del recurso 1909")
        datos = pd.read_csv(args.archivo, sep=";", encoding="utf-8-sig", usecols=list(VARIABLES))
        total = 1_220_843
        ficha = {"recurso": 1909, "archivo": "Sisben_2026_anonimizada.csv", "formato": "CSV",
                 "anio_catalogo": 2026, "corte": None, "consulta": "2026-12-09", "sha256": huella,
                 "columnas_archivo": len(pd.read_csv(args.archivo, sep=";", nrows=0).columns)}
    else:
        datos, _ = pyreadstat.read_sav(args.archivo, usecols=list(VARIABLES), apply_value_formats=False)
        total = diccionario[0]["registros_corte"]
        ficha = {"formato": "SAV", "corte": "2026-05", "sha256_sav": huella}
    faltan = set(VARIABLES) - set(datos)
    if faltan or len(datos) != total:
        raise ValueError(f"El esquema o el total de filas difiere de la fuente. Variables ausentes: {sorted(faltan)}")
    conciliacion = []
    for variable, grupo in pd.DataFrame(frecuencias).groupby("variable"):
        observado = datos[variable].value_counts().to_dict()
        esperado = dict(zip(grupo.codigo, grupo.registros))
        if not es_csv and observado != esperado:
            raise ValueError(f"Las frecuencias de {variable} difieren del corte documentado")
        for codigo in sorted(observado.keys() | esperado.keys()):
            publicado = esperado.get(codigo, 0)
            leido = observado.get(codigo, 0)
            conciliacion.append({"variable": variable, "codigo": codigo, "suma_csv": leido,
                                 "suma_ddi_mayo": publicado, "diferencia": leido - publicado})
    limites = {d["variable"]: float(d["max_observado"]) for d in diccionario}
    if es_csv:
        # Los máximos del SAV describen otra versión del archivo.
        limites = datos[["num_personas_hogar", "num_cuartos_dormir"]].max().to_dict()
    ficha["catalogo"] = 132
    salida = args.salida or Path("resultados/vivienda" if es_csv else "resultados/sisben")
    guardar_matriz(datos, limites, ficha, salida, conciliacion if es_csv else ())


if __name__ == "__main__":
    main()
