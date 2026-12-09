"""Compara los perfiles urbanos de vivienda observados en 2024 y 2026."""

from pathlib import Path

import pandas as pd

from .auditoria import COMUNAS
from .perfiles import INDICADORES, componentes


def comparar(matrices):
    muestras = []
    espectros = []
    for version, matriz in matrices.items():
        if not matriz.index.is_unique or set(matriz.index) != set(COMUNAS):
            raise ValueError(f"Se esperaba una fila por comuna en {version}")
        x = matriz.loc[list(COMUNAS), list(INDICADORES)]
        if x.isna().any().any():
            raise ValueError(f"Faltan indicadores en las 22 comunas de {version}")
        singulares = componentes(x)[2]
        proporcion = singulares**2 / (singulares**2).sum()
        espectros.append({"version": version, "comunas": len(x), "registros_urbanos": matriz.registros_urbanos.sum(),
                          "varianza_rango_1_pct": 100 * proporcion[0],
                          "varianza_rango_2_pct": 100 * proporcion[:2].sum()})
        muestra = x.stack().rename(f"valor_{version}").rename_axis(["comuna", "indicador"]).to_frame()
        nombres = {"validos_sin_alcantarillado": "pct_sin_alcantarillado",
                   "validos_piso_tierra_arena": "pct_piso_tierra_arena",
                   "validos_ocupacion": "mediana_personas_doc_por_cuarto"}
        denominadores = matriz[list(nombres)].rename(columns=nombres)
        muestra[f"validos_{version}"] = denominadores.stack()
        muestras.append(muestra)
    tabla = pd.concat(muestras, axis=1)
    tabla["diferencia_2026_menos_2024"] = tabla["valor_csv_2026"] - tabla["valor_dic_2024"]
    return tabla.reset_index(), pd.DataFrame(espectros)


def main():
    base = Path("resultados/vivienda")
    carpetas = {"dic_2024": base / "2024-12", "csv_2026": base}
    matrices = {v: pd.read_csv(ruta / "matriz_comunal.csv", index_col="comuna") for v, ruta in carpetas.items()}
    cambios, espectros = comparar(matrices)
    salida = base / "periodos"
    salida.mkdir(exist_ok=True)
    cambios.to_csv(salida / "diferencias_comunales.csv", index=False, float_format="%.6f", lineterminator="\n")
    espectros.to_csv(salida / "varianza_por_version.csv", index=False, float_format="%.6f", lineterminator="\n")
    print(espectros.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
