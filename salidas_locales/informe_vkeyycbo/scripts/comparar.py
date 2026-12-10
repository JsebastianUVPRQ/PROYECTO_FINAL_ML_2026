"""Tasas crudas y estandarización directa a partir de conteos por comuna."""

import argparse
import csv
from pathlib import Path
from typing import NamedTuple

from scripts.auditar import COMUNAS, INDICADORES, escribir_csv


class Tasa(NamedTuple):
    comuna: str
    indicador: str
    validas: int
    positivas: int
    cruda_pct: float | None
    ajustada_pct: float | None
    diferencia_pp: float | None


def leer_conteos(ruta):
    conteos = {}
    with ruta.open(encoding="utf-8-sig", newline="") as archivo:
        for fila in csv.DictReader(archivo):
            c, i, t = (fila[k] for k in ("comuna", "indicador", "tramo"))
            if c not in COMUNAS or t not in INDICADORES.get(i, ()):
                raise ValueError(f"Clave desconocida: {(c, i, t)}")
            n, a = int(fila["validas"]), int(fila["positivas"])
            if not 0 <= a <= n or (c, i, t) in conteos:
                raise ValueError(f"Conteos inválidos o clave duplicada: {(c, i, t)}")
            conteos[c, i, t] = (n, a)
    esperadas = {(c, i, t) for c in COMUNAS for i, tramos in INDICADORES.items() for t in tramos}
    if conteos.keys() != esperadas:
        raise ValueError(f"Faltan {len(esperadas - conteos.keys())} celdas. "
                         "Una celda observada vacía debe indicar cero respuestas.")
    return conteos


def calcular(conteos, referencia=None, incluir_total=False):
    if referencia is None:
        referencia = conteos
    pesos = []
    tasas = []
    for indicador, tramos in INDICADORES.items():
        n_tramo = {t: sum(referencia[c, indicador, t][0] for c in COMUNAS) for t in tramos}
        total = sum(n_tramo.values())
        ajustar = len(tramos) > 1
        if ajustar:
            for t in tramos:
                pesos.append((indicador, t, n_tramo[t], total, n_tramo[t] / total if total else None))
        celdas = {c: [conteos[c, indicador, t] for t in tramos] for c in COMUNAS}
        if incluir_total:
            celdas["urbano"] = [
                (sum(conteos[c, indicador, t][0] for c in COMUNAS),
                 sum(conteos[c, indicador, t][1] for c in COMUNAS)) for t in tramos
            ]
        for c, por_tramo in celdas.items():
            n = sum(validas for validas, _ in por_tramo)
            a = sum(positivas for _, positivas in por_tramo)
            cruda = 100 * a / n if n else None
            ajustada = None
            if ajustar and all(n_tramo.values()) and all(validas for validas, _ in por_tramo):
                ajustada = 100 * sum(n_tramo[t] / total * positivas / validas
                                     for t, (validas, positivas) in zip(tramos, por_tramo))
            delta = ajustada - cruda if ajustada is not None else None
            tasas.append(Tasa(c, indicador, n, a, cruda, ajustada, delta))
    return pesos, tasas


def graficar(tasas, ruta, corte=None, estudio=None, referencia=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.ticker import MaxNLocator

    plt.rcParams.update({"font.size": 10, "font.family": "DejaVu Sans"})
    fig, ejes = plt.subplots(1, 2, figsize=(9.3, 8), sharey=True)
    fig.subplots_adjust(left=.11, right=.97, top=.83, bottom=.19, wspace=.20)
    fig.suptitle("¿Cuánto cambian los porcentajes al igualar las edades?",
                 x=.06, y=.965, ha="left", size=17, weight="bold")
    subtitulo = "Personas registradas en el Sisbén IV · Comunas urbanas de Cali"
    fig.text(.06, .916, subtitulo + (f" · {corte}" if corte else ""),
             color="#39485a")
    colores = ("#455870", "#ac4018")
    titulos = {"educacion": "Grado 11 en media o más¹ · 25+",
               "actividad": "Trabajó como actividad principal · 20+"}
    for ax, (indicador, titulo) in zip(ejes, titulos.items()):
        for c, i, _, _, cruda, ajustada, _ in tasas:
            if i != indicador or cruda is None:
                continue
            y = int(c)
            if ajustada is not None:
                ax.plot([cruda, ajustada], [y, y], color="#94a3af", linewidth=1.6)
                ax.scatter(ajustada, y, marker="D", s=23, color=colores[1], zorder=3)
            ax.scatter(cruda, y, marker="o", s=34, facecolors="none", edgecolors=colores[0],
                       zorder=4, linewidths=1.2)
        ax.set_title(titulo, fontsize=11, loc="left", weight="bold")
        ax.set_xlabel("Personas con respuesta válida (%)")
        ax.xaxis.set_major_locator(MaxNLocator(7, steps=[1, 2, 2.5, 5, 10]))
        ax.grid(axis="x", color="#e1e6ea")
        ax.set_axisbelow(True)
        ax.spines[["right", "top", "left"]].set_visible(False)
        ax.tick_params(axis="y", length=0)
    ejes[0].set_yticks(range(1, 23), [f"{i:02d}" for i in range(1, 23)])
    ejes[0].set_ylim(22.7, .3)
    ejes[0].set_ylabel("Comuna")
    marcas = [Line2D([], [], ls="", marker="o", mfc="none", mec=colores[0], label="Cruda"),
              Line2D([], [], ls="", marker="D", color=colores[1], label="Ajustada por edad")]
    fig.legend(handles=marcas, loc="lower left", bbox_to_anchor=(.05, .075), ncol=2, frameon=False)
    fig.text(.06, .062, "¹ Grados 11–13 aprobados en media o nivel superior alcanzado. "
             "Actividad referida al último mes.", size=9)
    fuente = "Fuente: Alcaldía de Santiago de Cali, AMDA"
    if estudio:
        fuente += f", estudio {estudio}"
    pesos = f"Pesos del corte {referencia}" if referencia else "Pesos del corte analizado"
    fig.text(.06, .032, f"{fuente}. {pesos} por indicador.", size=9)
    fig.savefig(ruta, dpi=180, facecolor="white")
    plt.close(fig)


def guardar_tasas(salida, tasas):
    escribir_csv(salida / "tasas.csv", Tasa._fields, tasas)


def comparar(entrada, salida, corte=None, estudio=None):
    pesos, tasas = calcular(leer_conteos(entrada))
    salida.mkdir(parents=True, exist_ok=True)
    escribir_csv(salida / "pesos.csv", ("indicador", "tramo", "validas_tramo", "validas_total", "peso"), pesos)
    guardar_tasas(salida, tasas)
    graficar(tasas, salida / "tasas_por_comuna.png", corte, estudio)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("conteos", type=Path)
    parser.add_argument("--salida", type=Path, default=Path("salidas_locales"))
    parser.add_argument("--corte", help="Periodo del archivo para rotular la figura.")
    parser.add_argument("--estudio", help="Número del estudio AMDA para rotular la fuente.")
    args = parser.parse_args()
    comparar(args.conteos, args.salida, args.corte, args.estudio)
