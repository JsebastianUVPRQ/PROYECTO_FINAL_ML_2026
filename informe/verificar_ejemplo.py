"""Recalcula la educación ajustada de la comuna 1 desde los agregados."""
import csv
from fractions import Fraction
from math import isclose
from pathlib import Path


def leer(ruta):
    with ruta.open(encoding="utf-8-sig", newline="") as archivo:
        return list(csv.DictReader(archivo))


def verificar():
    raiz = Path(__file__).resolve().parents[1]
    fuentes = raiz / "fuentes"
    historico = raiz / "resultados" / "historico"
    referencia = "2024-12"
    cortes = {}
    for fuente in leer(fuentes / "cortes.csv"):
        filas = leer(fuentes / fuente["conteos"])
        cortes[fuente["corte"]] = [r for r in filas if r["indicador"] == "educacion"]

    validas_ref = {}
    for r in cortes[referencia]:
        g = r["tramo"]
        validas_ref[g] = validas_ref.get(g, 0) + int(r["validas"])
    total_ref = sum(validas_ref.values())
    pesos = {g: Fraction(n, total_ref) for g, n in validas_ref.items()}
    publicadas = leer(historico / "tasas_por_corte.csv")
    for corte in sorted(cortes):
        filas = [r for r in cortes[corte] if r["comuna"] == "1"]
        por_edad = {r["tramo"]: Fraction(int(r["positivas"]), int(r["validas"]))
                    for r in filas}
        cruda = 100 * Fraction(sum(int(r["positivas"]) for r in filas),
                               sum(int(r["validas"]) for r in filas))
        ajustada = 100 * sum(pesos[g] * por_edad[g] for g in pesos)
        fila = next(r for r in publicadas if r["corte"] == corte
                    and r["comuna"] == "1" and r["indicador"] == "educacion"
                    and r["referencia_edad"] == referencia)
        for valor, campo in [(cruda, "cruda_pct"), (ajustada, "ajustada_pct")]:
            if not isclose(float(valor), float(fila[campo]), rel_tol=0, abs_tol=1e-10):
                raise ValueError(f"{corte}: discrepancia en {campo}")
        print(f"{corte}  cruda={float(cruda):.4f}  ajustada={float(ajustada):.4f}")


if __name__ == "__main__":
    verificar()
