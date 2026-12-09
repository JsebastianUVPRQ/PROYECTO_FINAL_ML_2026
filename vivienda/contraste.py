"""Contrasta los perfiles con la estratificación predial y el déficit publicado."""

import argparse
import json
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
from matplotlib import patheffects
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.collections import PatchCollection
from matplotlib.colors import Normalize
from matplotlib.figure import Figure
from matplotlib.path import Path as Contorno
from matplotlib.patches import PathPatch

from .auditoria import COMUNAS
from .perfiles import INDICADORES
from .idesc import INSUMOS


def predecir_por_estrato(tabla):
    filas = []
    for col in INDICADORES:
        comparables = tabla[["pct_predios_1_y_2", col]].dropna()
        for comuna, fila in comparables.iterrows():
            otras = comparables.drop(comuna)
            x = otras.pct_predios_1_y_2
            if x.nunique() < 2:
                raise ValueError("Se necesitan dos proporciones distintas en cada ajuste")
            pendiente, intercepto = np.polyfit(x, otras[col], 1)
            estimado = pendiente * fila.pct_predios_1_y_2 + intercepto
            promedio = otras[col].mean()
            filas.append({"indicador": col, "comuna": comuna, "observado": fila[col],
                          "prediccion_estrato": estimado, "prediccion_media": promedio,
                          "error_abs_estrato": abs(estimado - fila[col]),
                          "error_abs_media": abs(promedio - fila[col])})
    detalle = pd.DataFrame(filas)
    errores = detalle.groupby("indicador").agg(
        n_comunas=("comuna", "size"), mae_estrato=("error_abs_estrato", "mean"), mae_media=("error_abs_media", "mean"))
    return detalle, errores.reset_index()


def pares_mas_cercanos(tabla):
    completos = tabla[["pct_predios_1_y_2", *INDICADORES]].dropna()
    pares = []
    for a, b in combinations(completos.index, 2):
        dif = (completos.loc[a] - completos.loc[b]).abs()
        pares.append({"comuna_a": a, "comuna_b": b, "distancia_estrato_pp": dif.iloc[0],
                      **{f"diferencia_{col}": dif[col] for col in INDICADORES}})
    return pd.DataFrame(pares).sort_values(["distancia_estrato_pp", "comuna_a", "comuna_b"]).head(5)


def contribuciones(datos):
    urbanos = datos.loc[[str(c) for c in COMUNAS]].copy()
    total = urbanos.sum()
    if not (total + datos.loc["expansion"]).eq(datos.loc["cabecera"]).all():
        raise ValueError("Los subtotales del boletín no cuadran en la cabecera")
    if not (datos.loc["cabecera"] + datos.loc["rural"]).eq(datos.loc["distrito"]).all():
        raise ValueError("La cabecera y la zona rural difieren del total distrital")
    for tipo, denominador in total.items():
        urbanos[f"total_22_{tipo}"] = denominador
        urbanos[f"contribucion_{tipo}_pct"] = 100 * urbanos[tipo] / denominador
    return urbanos.rename_axis("comuna").reset_index()


def dibujar_mapas(mapa, tabla, destino):
    if set(mapa) != set(COMUNAS) or set(tabla.index) != set(mapa) or not tabla.index.is_unique:
        raise ValueError("Los polígonos y los indicadores deben coincidir uno a uno en las 22 comunas")
    fig = Figure(figsize=(9.2, 5.1), dpi=150)
    FigureCanvasAgg(fig)
    ejes = fig.subplots(1, 2)
    fig.subplots_adjust(left=.04, right=.98, top=.87, bottom=.16, wspace=.05)
    for ax, col, titulo, color in zip(ejes, ["pct_predios_1_y_2", "pct_sin_alcantarillado"],
                                      ["Predios en estratos 1 y 2", "Registros sin alcantarillado"], ["viridis", "cividis"]):
        formas, valores = [], []
        for codigo, poligonos in sorted(mapa.items()):
            for poligono in poligonos:
                anillos = [Contorno(np.array(anillo), closed=True) for anillo in poligono]
                formas.append(PathPatch(Contorno.make_compound_path(*anillos)))
                valores.append(tabla.at[codigo, col])
        escala = Normalize(vmin=0, vmax=100 if col == "pct_predios_1_y_2" else np.ceil(tabla[col].max()))
        capa = PatchCollection(formas, cmap=color, norm=escala, linewidth=.45, edgecolor="white")
        capa.cmap = capa.cmap.with_extremes(bad="#c5c5c5")
        capa.set_array(np.ma.masked_invalid(valores))
        ax.add_collection(capa)
        for codigo in (10, 14, 19, 21, 22):
            borde = np.asarray(max(mapa[codigo], key=lambda p: len(p[0]))[0])
            poligono = Contorno(borde)
            centro = (borde.min(axis=0) + borde.max(axis=0)) / 2
            xx, yy = np.meshgrid(*[np.linspace(borde[:, i].min(), borde[:, i].max(), 21) for i in (0, 1)])
            dentro = np.column_stack((xx.ravel(), yy.ravel()))
            dentro = dentro[poligono.contains_points(dentro)]
            punto = dentro[np.linalg.norm(dentro - centro, axis=1).argmin()]
            ax.text(*punto, str(codigo), ha="center", va="center", fontsize=8, weight="bold",
                    path_effects=[patheffects.withStroke(linewidth=2, foreground="white")])
        ax.autoscale_view()
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(titulo, fontsize=12)
        fig.colorbar(capa, ax=ax, shrink=.70, label="Porcentaje")
    fig.text(.055, .06, "Cali urbano · DAP, catálogo 132 (CSV 1909, 2026) e IDESC (consulta 09/12/2026).", size=9)
    fig.savefig(destino)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vivienda", type=Path, default=Path("resultados/vivienda/matriz_comunal.csv"))
    parser.add_argument("--salida", type=Path, default=Path("resultados/vivienda/contraste"))
    args = parser.parse_args()
    vivienda = pd.read_csv(args.vivienda, index_col="comuna")
    estrato = pd.read_csv(INSUMOS / "estrato_predial.csv", index_col="comuna")
    tabla = vivienda.join(estrato, how="outer", validate="one_to_one")
    if set(vivienda.index) != set(estrato.index) or set(tabla.index) != set(COMUNAS):
        raise ValueError("Los códigos territoriales de las dos fuentes difieren")
    predicciones, errores = predecir_por_estrato(tabla)
    deficit = pd.read_csv(INSUMOS / "deficit_noviembre_2024.csv", index_col="territorio")
    geometria = json.loads((INSUMOS / "limites_comunas.json").read_bytes())
    if geometria["epsg"] != 6249:
        raise ValueError("Los límites deben estar en EPSG:6249")
    mapa = {int(c): p for c, p in geometria["multipoligonos"].items()}
    args.salida.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.salida) as carpeta:
        tmp = Path(carpeta)
        for nombre, filas in [("predicciones", predicciones), ("errores", errores),
                              ("pares", pares_mas_cercanos(tabla)), ("contribuciones_deficit", contribuciones(deficit))]:
            filas.to_csv(tmp / f"{nombre}.csv", index=False, float_format="%.8f", lineterminator="\n")
        dibujar_mapas(mapa, tabla, tmp / "mapas.png")
        for ruta in tmp.iterdir():
            ruta.replace(args.salida / ruta.name)
    print(errores.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
