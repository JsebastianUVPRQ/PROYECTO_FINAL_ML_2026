"""Agregación por registro del SAV local del catálogo 132, corte de mayo de 2026."""

import argparse
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd
import pyreadstat

from .auditoria import COMUNAS, VARIABLES, auditar_diccionario, escribir_csv
from .fuentes import preparar_archivos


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


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sav", type=Path, help="Archivo SAV extraído localmente del corte de mayo de 2026")
    parser.add_argument("--cache", type=Path, default=Path("datos/local/fuentes_publicas"))
    parser.add_argument("--salida", type=Path, default=Path("resultados/sisben"))
    args = parser.parse_args(argv)
    preparar_archivos(args.cache, ("sisben_mayo_2026.xml", "diccionario_sisben_2026.xlsx"))
    diccionario, frecuencias = auditar_diccionario(args.cache)
    datos, _ = pyreadstat.read_sav(args.sav, usecols=list(VARIABLES), apply_value_formats=False)
    faltan = set(VARIABLES) - set(datos)
    if faltan or len(datos) != diccionario[0]["registros_corte"]:
        raise ValueError(f"El esquema o el total de filas difiere del DDI. Variables ausentes: {sorted(faltan)}")
    # El DDI publica frecuencias de archivo completo, antes de excluir zonas rurales.
    for variable, grupo in pd.DataFrame(frecuencias).groupby("variable"):
        observado = datos[variable].value_counts().to_dict()
        esperado = dict(zip(grupo.codigo, grupo.registros))
        if observado != esperado:
            raise ValueError(f"Las frecuencias de {variable} difieren del corte documentado")
    limites = {d["variable"]: float(d["max_observado"]) for d in diccionario}
    matriz, balance = agregar(datos, limites)
    with args.sav.open("rb") as fuente:
        huella = hashlib.file_digest(fuente, "sha256").hexdigest()
    args.salida.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.salida) as carpeta:
        temporal = Path(carpeta)
        matriz.to_csv(temporal / "matriz_comunal.csv", float_format="%.6f", lineterminator="\n")
        escribir_csv(temporal / "balance_territorial.csv", [
            {"ubicacion": grupo, "registros": n} for grupo, n in balance.items()
        ])
        ficha = {"catalogo": 132, "corte": "2026-05", "unidad": "registro del SAV",
                 "sha256_sav": huella, "registros": len(datos)}
        (temporal / "fuente.json").write_text(json.dumps(ficha, indent=2) + "\n", encoding="utf-8")
        for archivo in temporal.iterdir():
            archivo.replace(args.salida / archivo.name)
    print(f"{balance['urbano']} registros urbanos. Matriz de 22 comunas en {args.salida}.")


if __name__ == "__main__":
    main()
