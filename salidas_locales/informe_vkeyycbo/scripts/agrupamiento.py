"""Ward sobre el plano principal y sensibilidad de las particiones comunales."""

from dataclasses import dataclass
from itertools import pairwise

import numpy as np
from scipy.cluster.hierarchy import cut_tree, linkage
from sklearn.metrics import adjusted_rand_score, silhouette_score

from scripts.auditar import escribir_csv
from scripts.perfiles import VARIABLES, descomponer, escalas_comunes, matrices


ESCENARIOS = ("crudo", "ajustado")
OPCIONES = (2, 3, 4)


@dataclass
class Particion:
    grupos: dict
    silueta: float


def particiones(comunas, x, escenario):
    """Recalcula escalas y plano con las filas y columnas de esta ejecución."""
    if len(comunas) < 3:
        return {}
    escalas, conservar = escalas_comunes(x)
    if conservar.sum() < 2:
        return {}
    z, sigma, _, scores = descomponer(x[:, conservar, escenario], escalas[conservar])
    if sigma[1] <= np.finfo(float).eps * max(z.shape) * sigma[0]:
        return {}
    plano = scores[:, :2]
    arbol = linkage(plano, method="ward", metric="euclidean")
    opciones = [k for k in OPCIONES if k < len(comunas)]
    cortes = cut_tree(arbol, n_clusters=opciones)
    modelos = {}
    for k, etiquetas in zip(opciones, cortes.T):
        # Numerar por orden de primera aparición en la lista de comunas.
        ids = {g: i for i, g in enumerate(dict.fromkeys(etiquetas), 1)}
        grupos = {c: ids[g] for c, g in zip(comunas, etiquetas)}
        modelos[k] = Particion(grupos, float(silhouette_score(plano, etiquetas)))
    return modelos


def mejor(modelos):
    return max(modelos, key=lambda k: (modelos[k].silueta, -k), default=None)


def concordancia(a, b):
    comunas = sorted(a.grupos.keys() & b.grupos.keys(), key=int)
    if len(comunas) < 2:
        return len(comunas), None
    return len(comunas), adjusted_rand_score([a.grupos[c] for c in comunas], [b.grupos[c] for c in comunas])


def contrastar(modelos_a, modelos_b):
    for k in OPCIONES:
        if k in modelos_a and k in modelos_b:
            yield ("k_fijo", k, k, *concordancia(modelos_a[k], modelos_b[k]))
    ka, kb = mejor(modelos_a), mejor(modelos_b)
    if ka is not None and kb is not None:
        yield ("maxima_silueta", ka, kb, *concordancia(modelos_a[ka], modelos_b[kb]))


def exclusiones(comunas, x):
    for c in comunas:
        conservar = comunas != c
        yield "comuna", c, comunas[conservar], x[conservar]
    for servicio in ("internet", "acueducto"):
        conservar = np.array(VARIABLES) != servicio
        yield "indicador", servicio, comunas, x[:, conservar, :]


def evaluar(cortes, salida):
    serie = {}
    candidatos, asignaciones, sensibilidad, acuerdos = [], [], [], []
    for corte in cortes:
        comunas, x = matrices(salida / corte / "tasas.csv")
        serie[corte] = {}
        for j, escenario in enumerate(ESCENARIOS):
            todos = particiones(comunas, x, j)
            serie[corte][escenario] = todos
            elegido = mejor(todos)
            for k in OPCIONES:
                if k not in todos:
                    candidatos.append((corte, escenario, k, len(comunas), None, "", 0, "no_estimable"))
                    continue
                p = todos[k]
                tamanos = np.bincount(list(p.grupos.values()))[1:]
                candidatos.append((corte, escenario, k, len(comunas), p.silueta,
                                   "|".join(map(str, tamanos)), int(k == elegido), "estimado"))
                asignaciones.extend((corte, escenario, k, c, g) for c, g in p.grupos.items())
            for tipo, retiro, unidades, valores in exclusiones(comunas, x):
                reducidos = particiones(unidades, valores, j)
                for k, original in todos.items():
                    n, ari = concordancia(original, reducidos[k]) if k in reducidos else (len(unidades), None)
                    sensibilidad.append((corte, escenario, tipo, retiro, k, n, ari,
                                         mejor(reducidos), int(k == elegido)))
        for fila in contrastar(serie[corte]["crudo"], serie[corte]["ajustado"]):
            acuerdos.append((corte, "crudo", corte, "ajustado", *fila))
        figura_plano(corte, salida / corte, serie[corte]["ajustado"])
    for a, b in pairwise(cortes):
        for escenario in ESCENARIOS:
            for fila in contrastar(serie[a][escenario], serie[b][escenario]):
                acuerdos.append((a, escenario, b, escenario, *fila))
    escribir_csv(salida / "ward_modelos.csv", ("corte", "escenario", "k", "comunas", "silueta",
                 "tamanos_por_grupo", "seleccionado", "estado"), candidatos)
    escribir_csv(salida / "ward_grupos.csv", ("corte", "escenario", "k", "comuna", "grupo"), asignaciones)
    escribir_csv(salida / "ward_sensibilidad.csv", ("corte", "escenario", "tipo_retiro", "retiro", "k",
                 "comunas_comunes", "ari_k_fijo", "k_maxima_silueta_tras_retiro", "seleccionado_original"), sensibilidad)
    escribir_csv(salida / "ward_concordancia.csv", ("corte_a", "escenario_a", "corte_b", "escenario_b",
                 "criterio", "k_a", "k_b", "comunas_comunes", "ari"), acuerdos)


def figura_plano(corte, carpeta, modelos):
    import csv
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    def ajustadas(archivo):
        with (carpeta / archivo).open(encoding="utf-8", newline="") as f:
            return [r for r in csv.DictReader(f) if r["escenario"] == "ajustado"]

    k = mejor(modelos)
    ruta = carpeta / "plano_pca_ajustado.png"
    if k is None:
        # Una actualización de los datos puede dejar un plano anterior sin soporte.
        ruta.unlink(missing_ok=True)
        return
    grupos = modelos[k].grupos
    coords = {(r["comuna"], int(r["componente"])): float(r["coordenada"])
              for r in ajustadas("pca_coordenadas.csv")}
    cargas = {(r["indicador"], int(r["componente"])): float(r["coeficiente"])
              for r in ajustadas("pca_coeficientes.csv")}
    var = [float(r["varianza_explicada_pct"]) for r in ajustadas("pca_espectro.csv")]
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(9.2, 4.7), gridspec_kw={"width_ratios": [1.2, 1]})
    fig.subplots_adjust(left=.09, right=.97, top=.80, bottom=.23, wspace=.42)
    fig.suptitle(f"Perfiles comunales del Sisbén IV · {corte}", x=.04, ha="left", weight="bold")
    colores = ("#006e67", "#ae4c24", "#52478f", "#82620e")
    for grupo in range(1, k + 1):
        miembros = [c for c in grupos if grupos[c] == grupo]
        ax.scatter([coords[c, 1] for c in miembros], [coords[c, 2] for c in miembros],
                   c=colores[grupo-1], s=32, label=f"G{grupo} ({len(miembros)})")
    extremos = {f(grupos, key=lambda c: coords[c, eje]) for eje in (1, 2) for f in (min, max)}
    izquierda = min(grupos, key=lambda c: coords[c, 1])
    for c in sorted(extremos, key=int):
        ax.annotate(c, (coords[c, 1], coords[c, 2]), xytext=(-5 if c == izquierda else 4, 3),
                    ha="right" if c == izquierda else "left", textcoords="offset points", fontsize=8)
    ax.margins(.16)
    ax.set_aspect("equal", adjustable="datalim")
    ax.set_xlabel(f"CP1 ({var[0]:.1f} %)")
    ax.set_ylabel(f"CP2 ({var[1]:.1f} %)")
    ax.set_title("Comunas en el plano ajustado", loc="left", fontsize=11)
    ax.legend(loc="upper center", bbox_to_anchor=(.5, -.2), ncol=2 if k == 4 else k,
              fontsize=8, frameon=False)
    nombres = {"educacion": "Educación", "actividad": "Trabajo", "internet": "Internet", "acueducto": "Acueducto"}
    variables = [v for v in VARIABLES if (v, 1) in cargas]
    posiciones = np.arange(len(variables))
    for eje, color in ((1, "#385878"), (2, "#bc813a")):
        bx.barh(posiciones + (eje-1.5)*.32, [cargas[v, eje] for v in variables], height=.27,
                color=color, label=f"CP{eje}")
    bx.set_yticks(posiciones, [nombres[v] for v in variables])
    bx.invert_yaxis()
    bx.axvline(0, color="0.4", lw=.6)
    bx.set_xlim(-1, 1)
    bx.set_xlabel("Coeficiente")
    bx.set_title("Peso de cada indicador en los ejes", loc="left", fontsize=11)
    bx.legend(loc="upper center", bbox_to_anchor=(.5, -.2), ncol=2, frameon=False, fontsize=8)
    for panel in (ax, bx):
        panel.spines[["right", "top"]].set_visible(False)
    fig.text(.04, -.025, "Fuente: Alcaldía de Santiago de Cali, AMDA. "
             "Los números de la leyenda indican cuántas comunas integran cada grupo.", fontsize=8)
    fig.savefig(ruta, dpi=160, facecolor="white", bbox_inches="tight")
    plt.close(fig)
