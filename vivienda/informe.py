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
    for modulo in ["vivienda.perfiles", "vivienda.contraste"]:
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
    # Fecha de la consulta IDESC, fijada para compilar el mismo PDF en un clon limpio.
    subprocess.run(["tectonic", "vivienda.tex"], cwd=informe, check=True,
                   env={**os.environ, "SOURCE_DATE_EPOCH": "1796774400"})


if __name__ == "__main__":
    main()
