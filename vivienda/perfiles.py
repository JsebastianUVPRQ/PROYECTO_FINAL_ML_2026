"""Perfiles de vivienda de Cali a partir de la matriz comunal agregada."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from sklearn.cluster import AgglomerativeClustering
from sklearn.metrics import adjusted_rand_score, silhouette_score


INDICADORES = {
    "pct_sin_alcantarillado": ("Sin alcantarillado", "% de registros"),
    "pct_piso_tierra_arena": ("Piso de tierra o arena", "% de registros"),
    "mediana_personas_doc_por_cuarto": ("Ocupación mediana", "personas con documento / cuarto"),
}
ACUEDUCTO = "pct_sin_acueducto"


def componentes(x):
    media, escala = x.mean(), x.std(ddof=1)
    escala = escala[escala > 0]
    if escala.empty or len(x) < 2:
        raise ValueError("Se necesitan al menos dos comunas y un indicador con variación")
    z = (x[escala.index] - media[escala.index]) / escala
    u, s, vt = np.linalg.svd(z, full_matrices=False)
    # Orientación reproducible: el coeficiente de mayor magnitud queda positivo.
    signos = np.sign(vt[np.arange(len(s)), np.abs(vt).argmax(axis=1)])
    ejes = [f"CP{i + 1}" for i in range(len(s))]
    cargas = pd.DataFrame((vt * signos[:, None]).T, index=escala.index, columns=ejes)
    coordenadas = pd.DataFrame(u * s * signos, index=x.index, columns=ejes)
    return media, escala, s, cargas, coordenadas


def particion(coordenadas, k):
    plano = coordenadas.iloc[:, :2]
    grupo = AgglomerativeClustering(n_clusters=k, linkage="ward").fit_predict(plano)
    return pd.Series(grupo + 1, index=plano.index), silhouette_score(plano, grupo)


def sensibilidad(matriz, x, coordenadas):
    resultados, grupos = [], pd.DataFrame(index=x.index)
    variantes = [("completo", "", x)]
    variantes += [("sin_comuna", str(c), x.drop(c)) for c in x.index]
    variantes += [("sin_indicador", col, x.drop(columns=col)) for col in x]
    alternativa = x.drop(columns="pct_sin_alcantarillado").join(matriz[ACUEDUCTO]).dropna()
    variantes.append(("sustituir_alcantarillado", ACUEDUCTO, alternativa))
    base = {}
    for k in (2, 3, 4):
        if len(x) > k:
            base[k], _ = particion(coordenadas, k)
            grupos[f"ward_{k}"] = base[k]
    for tipo, omitido, datos in variantes:
        if len(datos) < 3 or not datos.nunique().gt(1).any():
            continue
        proyeccion = coordenadas if tipo == "completo" else componentes(datos)[-1]
        for k, referencia in base.items():
            if len(datos) <= k:
                continue
            asignacion, silueta = particion(proyeccion, k)
            resultados.append({
                "variante": tipo, "elemento": omitido, "k": k, "n_comunas": len(datos),
                "silueta": silueta, "ari_sobre_comunas_comunes": adjusted_rand_score(
                    referencia.loc[datos.index], asignacion),
                "tamanos_ascendentes": "|".join(map(str, sorted(asignacion.value_counts()))),
            })
    return pd.DataFrame(resultados), grupos


def figura_perfiles(x, coordenadas, destino):
    x = x.loc[coordenadas.CP1.sort_values(ascending=False).index]
    fig = Figure(figsize=(10, 7.4), dpi=145)
    FigureCanvasAgg(fig)
    ejes = fig.subplots(1, 3, sharey=True)
    fig.subplots_adjust(left=.15, right=.97, top=.84, bottom=.16, wspace=.26)
    fig.text(.06, .94, "Condiciones de vivienda en las comunas de Cali", size=16, weight="bold")
    fig.text(.06, .89, "Registros urbanos, ordenados por el primer componente principal", size=10)
    for ax, (col, (titulo, unidad)) in zip(ejes, INDICADORES.items()):
        ax.scatter(x[col], range(len(x)), s=27, color="#126467", zorder=3)
        ax.set_title(titulo, fontsize=11)
        ax.set_xlabel(unidad, fontsize=9)
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#e3e6e5")
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(length=0, pad=5)
        ax.set_xlim(left=0)
    ejes[0].set_yticks(range(len(x)), [f"Comuna {c}" for c in x.index], fontsize=8)
    ejes[0].invert_yaxis()
    fig.text(.06, .045, "Fuente: DAP de Cali, catálogo 132, CSV 1909 de 2026. Mes de corte sin confirmar.", size=9)
    fig.savefig(destino)


def figura_reconstruccion(espectro, errores, destino):
    fig = Figure(figsize=(10, 3.4), dpi=150)
    FigureCanvasAgg(fig)
    ejes = fig.subplots(1, 4)
    fig.subplots_adjust(left=.07, right=.98, top=.76, bottom=.23, wspace=.62)
    fig.text(.07, .91, "Variación entre comunas y pérdida al reconstruir los indicadores", size=14, weight="bold")
    ejes[0].bar(espectro.componente, espectro.varianza_pct, color="#365988", width=.65)
    ejes[0].set_title("Variación por eje (%)", fontsize=9)
    etiquetas = ["Alcantarillado (pp)", "Piso (pp)", "Ocupación (pers./cuarto)"]
    for ax, col, titulo in zip(ejes[1:], INDICADORES, etiquetas):
        seleccion = errores[errores.indicador == col]
        ax.bar([f"Rango {k}" for k in seleccion.rango], seleccion.error_absoluto_medio, color="#126467", width=.55)
        ax.set_title(titulo, fontsize=9)
    for ax in ejes:
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#e3e6e5")
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(labelsize=8)
    fig.text(.07, .055, "Izquierda: porcentaje de variación. Derecha: error absoluto medio en la escala original. "
             "DAP, CSV 1909 de 2026, 22 comunas.", fontsize=8)
    fig.savefig(destino)


def analizar(matriz, salida):
    if not matriz.index.is_unique or not set(matriz.index).issubset(range(1, 23)):
        raise ValueError("Se requiere una fila por comuna urbana con código entre 1 y 22")
    x = matriz[list(INDICADORES)].dropna().sort_index()
    media, escala, s, cargas, coordenadas = componentes(x)
    varianza = s**2 / (s**2).sum()
    espectro = pd.DataFrame({"componente": cargas.columns, "valor_singular": s,
                             "varianza_pct": 100 * varianza, "acumulada_pct": 100 * varianza.cumsum()})
    errores, residuos = [], []
    for rango in range(1, min(2, len(s)) + 1):
        reconstruida = (coordenadas.iloc[:, :rango] @ cargas.iloc[:, :rango].T) * escala + media[escala.index]
        residual = x[escala.index] - reconstruida
        for col in escala.index:
            errores.append({"rango": rango, "indicador": col, "error_absoluto_medio": residual[col].abs().mean()})
        residuos.append(residual.assign(rango=rango).reset_index())
    estabilidad, grupos = sensibilidad(matriz, x, coordenadas)
    salida.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=salida) as carpeta:
        tmp = Path(carpeta)
        for nombre, tabla in (
            ("espectro", espectro), ("coordenadas", coordenadas.join(grupos).reset_index()),
            ("coeficientes", cargas.rename_axis("indicador").reset_index()),
            ("reconstruccion", pd.DataFrame(errores)), ("residuos", pd.concat(residuos)),
            ("estabilidad_ward", estabilidad),
        ):
            tabla.to_csv(tmp / f"{nombre}.csv", index=False, float_format="%.8f", lineterminator="\n")
        figura_perfiles(x, coordenadas, tmp / "perfiles_comunales.png")
        figura_reconstruccion(espectro, pd.DataFrame(errores), tmp / "espectro_y_error.png")
        for archivo in tmp.iterdir():
            archivo.replace(salida / archivo.name)
    return espectro


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--matriz", type=Path, default=Path("resultados/vivienda/matriz_comunal.csv"))
    parser.add_argument("--salida", type=Path, default=Path("resultados/vivienda/perfiles"))
    args = parser.parse_args()
    matriz = pd.read_csv(args.matriz, index_col="comuna")
    print(analizar(matriz, args.salida).round(3).to_string(index=False))


if __name__ == "__main__":
    main()
