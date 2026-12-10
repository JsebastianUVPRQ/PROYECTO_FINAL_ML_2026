"""Compara cortes transversales del Sisbén IV con una única referencia de edad."""

import argparse
import csv
import json
import re
from itertools import pairwise
from pathlib import Path

from scripts.auditar import COMUNAS, escribir_csv
from scripts.agrupamiento import evaluar
from scripts.comparar import Tasa, calcular, graficar, guardar_tasas, leer_conteos
from scripts.perfiles import VARIABLES, analizar


def leer_cortes(manifiesto):
    cortes = {}
    huellas = set()
    with manifiesto.open(encoding="utf-8-sig", newline="") as archivo:
        for fila in csv.DictReader(archivo):
            corte = fila["corte"]
            if not re.fullmatch(r"[0-9]{4}-(?:0[1-9]|1[0-2])", corte) or corte in cortes:
                raise ValueError(f"Periodo inválido o repetido: {corte}")
            balance = json.loads((manifiesto.parent / fila["balance"]).read_text(encoding="utf-8"))
            if (balance["corte"] != corte or str(balance["catalogo_amda"]) != fila["estudio_amda"]
                    or balance["sha256"] in huellas):
                raise ValueError(f"El periodo o el archivo de origen no identifica un corte único: {corte}")
            huellas.add(balance["sha256"])
            conteos = leer_conteos(manifiesto.parent / fila["conteos"])
            urbanas = balance["balance"]["urbana_asignable"]
            if sum(balance["balance"].values()) != balance["filas"]:
                raise ValueError(f"El balance territorial no concuerda con el archivo de {corte}")
            edades_validas = sum(conteos[c, "edad_65_mas", "total"][0] for c in COMUNAS)
            if edades_validas + balance["urbanos_sin_edad_interpretable"] != urbanas:
                raise ValueError(f"Los conteos de edad y el balance urbano difieren en {corte}")
            cortes[corte] = (fila["estudio_amda"], conteos, balance)
    if len(cortes) < 2:
        raise ValueError("La comparación requiere al menos dos cortes distintos.")
    return dict(sorted(cortes.items()))


def diferencia(actual, anterior):
    return None if actual is None or anterior is None else actual - anterior


def cambios(serie, desde, hasta):
    for clave, actual in serie[hasta].items():
        anterior = serie[desde][clave]
        yield (desde, hasta, *clave, anterior.cruda_pct, actual.cruda_pct,
               diferencia(actual.cruda_pct, anterior.cruda_pct),
               anterior.ajustada_pct, actual.ajustada_pct,
               diferencia(actual.ajustada_pct, anterior.ajustada_pct))


def figura_temporal(serie, referencia, ruta):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MaxNLocator

    inicio, fin = min(serie), max(serie)
    fig, ejes = plt.subplots(1, 4, sharey=True, sharex=True, figsize=(10.8, 8))
    fig.subplots_adjust(left=.09, right=.98, top=.83, bottom=.15, wspace=.08)
    fig.suptitle("Cambio entre cortes por comuna", x=.04, y=.975,
                 ha="left", fontsize=19, weight="bold")
    fig.text(.04, .92, f"Registro urbano del Sisbén IV en Cali  |  {fin} menos {inicio}")
    titulos = ("Educación · 25+", "Trabajo · 20+", "Internet", "Acueducto")
    for ax, indicador, titulo in zip(ejes, VARIABLES, titulos):
        ax.axvline(0, color="#536572", lw=1)
        for c in COMUNAS:
            a, b = (serie[periodo][c, indicador] for periodo in (inicio, fin))
            if indicador in ("educacion", "actividad"):
                delta = diferencia(b.ajustada_pct, a.ajustada_pct)
            else:
                delta = diferencia(b.cruda_pct, a.cruda_pct)
            if delta is not None:
                ax.plot([0, delta], [int(c)] * 2, color="#adc0c5", lw=1)
                ax.scatter(delta, int(c), s=23, color="#105a64" if delta >= 0 else "#a24724", zorder=3)
        ax.set_title(titulo, fontsize=12, loc="center")
        ax.xaxis.set_major_locator(MaxNLocator(nbins=5, integer=True))
        ax.grid(axis="x", color="#e5e9e9")
        ax.set_axisbelow(True)
        ax.spines[["top", "left", "right"]].set_visible(False)
        ax.tick_params(length=0)
    ejes[0].set_yticks(range(1, 23))
    ejes[0].set_ylim(22.7, .3)
    ejes[0].set_ylabel("Comuna urbana")
    fig.supxlabel("Diferencia en puntos porcentuales", y=.085, fontsize=11)
    fig.text(.04, .043, f"Educación y trabajo ajustados por edad con pesos de {referencia}. "
             "Internet y acueducto observados.", fontsize=9)
    fig.text(.04, .018, "Fuente: Alcaldía de Santiago de Cali, AMDA. "
             "Cada porcentaje usa los registros con respuesta válida para el indicador.", fontsize=9)
    fig.savefig(ruta, dpi=160, facecolor="white")
    plt.close(fig)


def procesar(manifiesto, referencia, salida):
    cortes = leer_cortes(manifiesto)
    if referencia not in cortes:
        raise ValueError(f"El corte de referencia {referencia} debe estar en el manifiesto.")
    serie = {}
    cobertura = []
    perfiles = []
    for corte, (estudio, conteos, balance) in cortes.items():
        carpeta = salida / corte
        carpeta.mkdir(parents=True, exist_ok=True)
        pesos, tasas = calcular(conteos, cortes[referencia][1], incluir_total=True)
        if corte == referencia:
            escribir_csv(salida / "pesos_referencia.csv",
                         ("referencia", "indicador", "tramo", "validas_tramo", "validas_total", "peso"),
                         ((referencia, *p) for p in pesos))
        comunales = [t for t in tasas if t.comuna != "urbano"]
        guardar_tasas(carpeta, comunales)
        graficar(comunales, carpeta / "tasas_por_comuna.png", corte, estudio, referencia)
        analizar(carpeta / "tasas.csv", carpeta)
        proximidad = json.loads((carpeta / "proximidad.json").read_text(encoding="utf-8"))
        with (carpeta / "pca_espectro.csv").open(encoding="utf-8", newline="") as archivo:
            espectro = list(csv.DictReader(archivo))
        for escenario in ("crudo", "ajustado"):
            varianzas = [float(r["varianza_explicada_pct"]) for r in espectro if r["escenario"] == escenario]
            perfiles.append((corte, escenario, varianzas[0], sum(varianzas[:2]), proximidad["comunas"],
                             proximidad["pares"], proximidad["spearman_distancias"], proximidad["conservan_vecinas"]))
        serie[corte] = {(t.comuna, t.indicador): t for t in tasas}
        cobertura.append((corte, estudio, balance["filas"], balance["balance"]["urbana_asignable"],
                          balance["balance"]["rural"], balance["comunas_con_filas"],
                          balance["urbanos_sin_edad_interpretable"]))
    escribir_csv(salida / "cobertura.csv", ("corte", "estudio_amda", "filas_archivo", "urbanas_asignables",
                 "rurales", "comunas", "urbanas_sin_edad"), cobertura)
    escribir_csv(salida / "tasas_por_corte.csv", ("corte", "referencia_edad", *Tasa._fields),
                 ((corte, referencia, *t) for corte, tasas in serie.items() for t in tasas.values()))
    escribir_csv(salida / "cambios_consecutivos.csv", ("desde", "hasta", "comuna", "indicador",
                 "cruda_inicial_pct", "cruda_final_pct", "cambio_crudo_pp", "ajustada_inicial_pct",
                 "ajustada_final_pct", "cambio_ajustado_pp"),
                 (fila for a, b in pairwise(cortes) for fila in cambios(serie, a, b)))
    escribir_csv(salida / "resumen_pca.csv", ("corte", "escenario", "varianza_pc1_pct", "varianza_pc1_pc2_pct",
                 "comunas", "pares", "spearman_crudo_ajustado", "conservan_vecinas"), perfiles)
    figura_temporal(serie, referencia, salida / "cambios_por_comuna.png")
    evaluar(cortes, salida)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifiesto", type=Path)
    parser.add_argument("--referencia", required=True, help="Corte que fija los pesos por edad (AAAA-MM).")
    parser.add_argument("--salida", type=Path, default=Path("salidas_locales/historico"))
    args = parser.parse_args()
    procesar(args.manifiesto, args.referencia, args.salida)
