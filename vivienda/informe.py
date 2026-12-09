"""Regenera los análisis agregados, el anexo de cobertura y el informe en LaTeX."""

import os
from pathlib import Path
import subprocess
import sys

import pandas as pd


def main():
    raiz = Path(__file__).resolve().parents[1]
    informe = raiz / "informe"
    salidas = []
    for modulo in ["vivienda.perfiles", "vivienda.contraste", "vivienda.periodos"]:
        proceso = subprocess.run([sys.executable, "-m", modulo], cwd=raiz, check=True,
                                 stdout=subprocess.PIPE, encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        salidas.append(f"> python -m {modulo}\n{proceso.stdout.strip()}")
    (informe / "ejecucion.txt").write_bytes(("\n\n".join(salidas) + "\n").encode())
    matriz = pd.read_csv(raiz / "resultados/vivienda/matriz_comunal.csv", index_col="comuna")
    estrato = pd.read_csv(raiz / "datos/territorio/estrato_predial.csv", index_col="comuna")
    anexo = matriz.join(estrato, validate="one_to_one").sort_index()
    filas = []
    for c, fila in anexo.iterrows():
        casos = [fila[k] for k in ["registros_urbanos", "validos_ocupacion", "clasificados"]]
        medidas = [fila[k] for k in ["pct_predios_1_y_2", "pct_sin_alcantarillado",
                                     "pct_piso_tierra_arena", "mediana_personas_doc_por_cuarto"]]
        campos = [str(c), *(f"{n:,.0f}".replace(",", r"\,") for n in casos),
                  *(f"{v:.2f}".replace(".", ",") for v in medidas)]
        filas.append(" & ".join(campos) + r" \\")
    (informe / "cobertura.tex").write_bytes(("\n".join(filas) + "\n").encode())
    historia = pd.read_csv(raiz / "resultados/publicos/historia_vivienda_distrital.csv")
    filas = []
    for (corte, instrumento), grupo in historia.groupby(["corte", "instrumento"], sort=True):
        totales = grupo.registros_archivo.unique()
        if len(totales) != 1 or not grupo.respuestas_validas.eq(totales[0]).all():
            raise ValueError(f"La tabla necesita denominadores por indicador en {corte}")
        pct = grupo.set_index("indicador").porcentaje
        valores = [pct[k] for k in ["sin_alcantarillado", "sin_acueducto", "piso_tierra_arena"]]
        campos = [corte, instrumento, f"{totales[0]:,}".replace(",", r"\,"),
                  *(f"{v:.2f}".replace(".", ",") for v in valores)]
        filas.append(" & ".join(campos) + r" \\")
    (informe / "cortes.tex").write_bytes(("\n".join(filas) + "\n").encode())
    # Fecha de la consulta IDESC, fijada para compilar el mismo PDF en un clon limpio.
    subprocess.run(["tectonic", "vivienda.tex"], cwd=informe, check=True,
                   env={**os.environ, "SOURCE_DATE_EPOCH": "1796774400"})


if __name__ == "__main__":
    main()
