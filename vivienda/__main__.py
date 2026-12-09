import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

from .auditoria import auditar_diccionario, auditar_estratos, escribir_csv
from .fuentes import preparar_archivos
from .ipvn import extraer_serie, graficar_serie
from .historia import serie_distrital


def main():
    parser = argparse.ArgumentParser(description="Regenerar la auditoría pública de vivienda en Cali.")
    parser.add_argument("--cache", type=Path, default=Path("datos/local/fuentes_publicas"))
    parser.add_argument("--salida", type=Path, default=Path("resultados/publicos"))
    args = parser.parse_args()
    preparar_archivos(args.cache)
    diccionario, frecuencias = auditar_diccionario(args.cache)
    cobertura, controles = auditar_estratos(args.cache / "estratos_2015.csv")
    serie = extraer_serie(args.cache)
    args.salida.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.salida) as carpeta:
        temporal = Path(carpeta)
        for nombre, filas in (
            ("diccionario_sisben", diccionario), ("frecuencias_sisben", frecuencias),
            ("cobertura_comunas", cobertura), ("control_estratos", controles), ("ipvn_cali", serie),
            ("historia_vivienda_distrital", serie_distrital(args.cache)),
        ):
            escribir_csv(temporal / f"{nombre}.csv", filas)
        graficar_serie(serie, temporal / "ipvn_cali.png")
        for archivo in temporal.iterdir():
            archivo.replace(args.salida / archivo.name)
    print(f"{len(cobertura)} comunas auditadas y {len(serie)} trimestres del IPVN en {args.salida}")


if __name__ == "__main__":
    main()
