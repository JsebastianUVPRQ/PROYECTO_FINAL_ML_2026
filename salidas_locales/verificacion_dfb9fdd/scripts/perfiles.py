"""PCA por SVD sobre las mismas comunas y escalas en ambos escenarios."""

import argparse
import csv
import json
from pathlib import Path

import numpy as np

from scripts.auditar import COMUNAS, escribir_csv


VARIABLES = ("educacion", "actividad", "internet", "acueducto")


def comparar_distancias(comunas, x, salida):
    """Distancias en todos los indicadores retenidos, con escalas ya aplicadas."""
    diferencias = x[:, None, :, :] - x[None, :, :, :]
    distancias = np.sqrt((diferencias**2).sum(axis=2))
    i, j = np.triu_indices(len(comunas), k=1)
    pares = distancias[i, j]
    escribir_csv(salida / "distancias.csv", ("comuna_1", "comuna_2", "cruda", "ajustada"),
                 zip(comunas[i], comunas[j], pares[:, 0], pares[:, 1]))
    rangos = []
    for columna in pares.T:
        _, indices, frecuencias = np.unique(columna, return_inverse=True, return_counts=True)
        rangos_medios = np.cumsum(frecuencias) - (frecuencias - 1) / 2
        rangos.append(rangos_medios[indices])
    rho = float(np.corrcoef(rangos)[0, 1]) if all(np.ptp(r) > 0 for r in rangos) else None
    distancias[np.diag_indices(len(comunas))] = np.inf
    vecinos = []
    for c, d in zip(comunas, distancias):
        cercanas = np.isclose(d, d.min(axis=0), rtol=1e-12, atol=1e-12)
        a, b = (comunas[mascara] for mascara in cercanas.T)
        vecinos.append((c, "|".join(a), "|".join(b), int(np.array_equal(a, b))))
    escribir_csv(salida / "vecinos.csv", ("comuna", "vecinas_crudas", "vecinas_ajustadas",
                                          "conserva_conjunto"), vecinos)
    resumen = {"pares": len(pares), "spearman_distancias": rho, "comunas": len(comunas),
               "conservan_vecinas": sum(fila[-1] for fila in vecinos)}
    (salida / "proximidad.json").write_text(json.dumps(resumen, indent=2) + "\n", encoding="utf-8", newline="\n")


def matrices(ruta):
    observadas = {}
    with ruta.open(encoding="utf-8-sig", newline="") as f:
        for fila in csv.DictReader(f):
            c, i = fila["comuna"], fila["indicador"]
            if i not in VARIABLES:
                continue
            if c not in COMUNAS or (c, i) in observadas:
                raise ValueError(f"Clave inesperada o duplicada: {(c, i)}")
            cruda = fila["cruda_pct"]
            ajustada = fila["ajustada_pct"] if i in ("educacion", "actividad") else cruda
            observadas[c, i] = [float(x) if x else np.nan for x in (cruda, ajustada)]
    valores = np.array([[observadas.get((c, i), [np.nan, np.nan]) for i in VARIABLES] for c in COMUNAS])
    if np.any((valores < 0) | (valores > 100)):
        raise ValueError("Porcentaje fuera de [0, 100].")
    incluidas = np.isfinite(valores).all(axis=(1, 2))
    if incluidas.sum() < 3:
        raise ValueError("Se necesitan al menos tres comunas completas en ambos escenarios.")
    return np.array(COMUNAS)[incluidas], valores[incluidas]


def analizar(entrada, salida):
    comunas, x = matrices(entrada)
    escalas = x[:, :, 0].std(axis=0, ddof=1)
    # Una columna constante en cualquiera de los escenarios sale de ambos.
    conservar = (np.ptp(x, axis=0) > 0).all(axis=1)
    if not conservar.any():
        raise ValueError("Ningún indicador presenta variación en ambos escenarios.")
    indicadores = np.array(VARIABLES)[conservar]
    espectros, coeficientes, coordenadas, errores = [], [], [], []
    for j, escenario in enumerate(("crudo", "ajustado")):
        matriz = x[:, conservar, j]
        # Centrar nuevamente tras aplicar el centro crudo equivale a restar la media de cada escenario.
        z = (matriz - matriz.mean(axis=0)) / escalas[conservar]
        u, sigma, vt = np.linalg.svd(z, full_matrices=False)
        # Convención reproducible: coeficiente de mayor magnitud positivo.
        signos = np.sign(vt[np.arange(len(sigma)), np.abs(vt).argmax(axis=1)])
        vt *= signos[:, None]
        scores = u * sigma * signos
        varianza = sigma**2 / (len(comunas) - 1)
        for k, s in enumerate(sigma):
            espectros.append((escenario, k + 1, s, varianza[k], 100 * varianza[k] / varianza.sum()))
            coeficientes.extend((escenario, k + 1, i, a) for i, a in zip(indicadores, vt[k]))
            coordenadas.extend((escenario, k + 1, c, a) for c, a in zip(comunas, scores[:, k]))
        for rango in range(1, min(2, len(sigma)) + 1):
            residuo = (z - scores[:, :rango] @ vt[:rango]) * escalas[conservar]
            errores.extend((escenario, rango, i, e)
                           for i, e in zip(indicadores, np.abs(residuo).mean(axis=0)))
    salida.mkdir(parents=True, exist_ok=True)
    comparar_distancias(comunas, x[:, conservar, :] / escalas[None, conservar, None], salida)
    escribir_csv(salida / "pca_comunas.csv", ("comuna", "incluida"), ((c, int(c in comunas)) for c in COMUNAS))
    escribir_csv(salida / "pca_escalas.csv", ("indicador", "media_cruda_pct", "escala_cruda_pp", "incluido"),
                 zip(VARIABLES, x[:, :, 0].mean(axis=0), escalas, conservar.astype(int)))
    escribir_csv(salida / "pca_espectro.csv", ("escenario", "componente", "valor_singular",
                                               "varianza", "varianza_explicada_pct"), espectros)
    escribir_csv(salida / "pca_coeficientes.csv", ("escenario", "componente", "indicador", "coeficiente"), coeficientes)
    escribir_csv(salida / "pca_coordenadas.csv", ("escenario", "componente", "comuna", "coordenada"), coordenadas)
    escribir_csv(salida / "pca_reconstruccion.csv", ("escenario", "rango", "indicador", "error_absoluto_medio_pp"), errores)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tasas", type=Path)
    parser.add_argument("--salida", type=Path, default=Path("salidas_locales"))
    args = parser.parse_args()
    analizar(args.tasas, args.salida)
