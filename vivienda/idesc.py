"""Reconstruye los agregados prediales y los límites comunales de la IDESC."""

import argparse
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlencode
from urllib.request import urlopen

import pandas as pd

from .auditoria import COMUNAS


WFS = "https://ws-idesc.cali.gov.co/geoserver/dapm/ows"
INSUMOS = Path("datos/territorio")
FILTRO = "estusoprin='Habitacional' AND estidcomuna IN (" + ",".join(f"'{c:02}'" for c in COMUNAS) + ")"
CONSULTA = {
    "predios.csv": {
        "typeNames": "dapm:pdt_est_estrato_urbano_expansion", "CQL_FILTER": FILTRO,
        "outputFormat": "csv", "count": 700000, "sortBy": "estidpredi",
        "propertyName": "estidpredi,estnpn,estidcomuna,estidestra,esttipestr,estestrati,estaties,estfecpub",
    },
    "comunas.json": {
        "typeNames": "dapm:pdt_dpa_comunas", "srsName": "EPSG:6249", "outputFormat": "application/json",
    },
}


def resumir_predios(df):
    if df.FID.duplicated().any() or not df.estnpn.str.fullmatch(r"[0-9]{30}").all():
        raise ValueError("Identificador de elemento repetido o número predial inválido")
    if not df.estaties.isin(["", "Activo", "Inactivo"]).all():
        raise ValueError("Estado de atipicidad desconocido")
    # La excepción activa tiene su propio estrato. Ausencia de etiqueta = sin clasificar.
    estrato = df.estidestra.where(df.estaties.ne("Activo"), df.estestrati.str.extract(r"^([1-6]):", expand=False))
    estrato = estrato.where(df.esttipestr.eq("Urbano") & estrato.isin(list("123456")), "sin_clase")
    grupos = df.assign(clase=estrato).groupby("estnpn")
    if (grupos.estidcomuna.nunique() != 1).any():
        raise ValueError("Un número predial aparece en más de una comuna")
    # Si distintas geometrías del mismo predio discrepan se excluye el predio completo.
    predios = pd.DataFrame({"comuna": grupos.estidcomuna.first().astype(int),
                            "clase": grupos.clase.first().where(grupos.clase.nunique().eq(1), "conflicto")})
    tabla = pd.crosstab(predios.comuna, predios.clase).reindex(columns=[*list("123456"), "sin_clase", "conflicto"], fill_value=0)
    if set(tabla.index) != set(COMUNAS):
        raise ValueError("La cobertura predial debe contener exactamente las 22 comunas")
    tabla["predios_unicos"] = tabla.sum(axis=1)
    tabla["clasificados"] = tabla[list("123456")].sum(axis=1)
    tabla["predios_1_y_2"] = tabla["1"] + tabla["2"]
    tabla["pct_predios_1_y_2"] = 100 * tabla.predios_1_y_2 / tabla.clasificados.where(tabla.clasificados > 0)
    tabla["filas_wfs"] = df.groupby(df.estidcomuna.astype(int)).size()
    return tabla.rename(columns={s: f"estrato_{s}" for s in "123456"}).sort_index()


def limites_comunales(capa):
    crs = capa["crs"]["properties"]["name"]
    if crs != "urn:ogc:def:crs:EPSG::6249":
        raise ValueError(f"Sistema de referencia inesperado: {crs}")
    limites = {}
    for elemento in capa["features"]:
        codigo = int(elemento["properties"]["comcodigo"])
        geometria = elemento["geometry"]
        if codigo in limites or geometria["type"] != "MultiPolygon":
            raise ValueError("Se esperaba una geometría multipoligonal única por comuna")
        limites[codigo] = [[[[round(x, 1), round(y, 1)] for x, y in anillo]
                            for anillo in poligono] for poligono in geometria["coordinates"]]
    if set(limites) != set(COMUNAS):
        raise ValueError("Faltan códigos comunales en la cartografía")
    return {"epsg": 6249, "unidad": "m", "multipoligonos": dict(sorted(limites.items()))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=Path("datos/local/idesc"))
    args = parser.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    for nombre, parametros in CONSULTA.items():
        local = args.cache / nombre
        if not local.exists():
            consulta = {"service": "WFS", "version": "2.0.0", "request": "GetFeature", **parametros}
            with urlopen(f"{WFS}?{urlencode(consulta)}", timeout=120) as respuesta:
                contenido = respuesta.read()
            with TemporaryDirectory(dir=args.cache) as tmp:
                descargado = Path(tmp) / nombre
                descargado.write_bytes(contenido)
                descargado.replace(local)
    df = pd.read_csv(args.cache / "predios.csv", dtype=str, keep_default_na=False)
    # El servicio puede variar el orden de filas o la fecha de respuesta sin cambiar los datos.
    canonical = df.sort_values("FID").to_csv(index=False, lineterminator="\n").encode()
    limites = limites_comunales(json.loads((args.cache / "comunas.json").read_bytes()))
    geo = (json.dumps(limites, separators=(",", ":")) + "\n").encode()
    ficha = json.loads((INSUMOS / "fuentes.json").read_text(encoding="utf-8"))
    for datos, clave in [(canonical, "sha256_csv_ordenado"), (geo, "sha256_limites")]:
        if hashlib.sha256(datos).hexdigest() != ficha[clave]:
            raise ValueError("La IDESC entregó otra versión. Se requiere revisar el corte antes de actualizarlo.")
    tabla = resumir_predios(df)
    tabla.to_csv(INSUMOS / "estrato_predial.csv", float_format="%.8f", lineterminator="\n")
    (INSUMOS / "limites_comunas.json").write_bytes(geo)
    print(f"{len(df)} filas WFS, {tabla.predios_unicos.sum()} números prediales y {len(tabla)} comunas.")


if __name__ == "__main__":
    main()
