"""Contraste independiente con pandas, eigh y scipy sobre el CSV recibido."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy.spatial.distance import pdist
from scipy.stats import spearmanr

base = Path("salidas_locales")
cols = ["nom_mpio", "cod_clase", "cod_comuna", "rango_edad", "niv_educativo", "grado_alcanzado",
        "tip_actividad_mes", "ind_tiene_internet", "ind_tiene_acueducto", "grupo"]
d = pd.read_csv("datos_locales/Sisben_2026_anonimizada.csv", sep=";", usecols=cols)
summary = json.loads((base / "balance.json").read_text())
assert len(d) == summary["filas"]
print("Municipios y registros", d.nom_mpio.value_counts(dropna=False).to_dict())
print("Clases territoriales", d.cod_clase.value_counts(dropna=False).to_dict())
d = d.loc[d.cod_clase.eq(1) & d.cod_comuna.between(1, 22)].copy()
assert len(d) == summary["balance"]["urbana_asignable"]
age = d.rango_edad.str.extract(r"^(\d+)")[0].astype(float)
tramo = pd.cut(age, [19,24,44,64,200], labels=["20-24","25-44","45-64","65+"])
print("Fechas/edades: bandas observadas", sorted(d.rango_edad.dropna().unique()))
df = pd.read_csv(base/"conteos.csv", dtype={"tramo": str})
rate = pd.read_csv(base/"tasas.csv")
def contrastar(ind, elig, valid, positive, by_age):
    z = pd.DataFrame({"c":d.cod_comuna, "t":tramo if by_age else "total",
                      "n":valid.astype(int), "a":(valid & positive).astype(int)}).loc[elig]
    ag = z.groupby(["c","t"], observed=True).agg(e=("n","size"), n=("n","sum"), a=("a","sum")).sort_index()
    cmp = df.loc[df.indicador.eq(ind)].set_index(["comuna","tramo"]).sort_index()
    np.testing.assert_array_equal(ag.to_numpy(), cmp[["elegibles","validas","positivas"]].to_numpy())
    rc=rate.loc[rate.indicador.eq(ind)].sort_values("comuna")
    pooled = ag.groupby(level=0).sum()
    np.testing.assert_allclose(rc.cruda_pct,100*pooled.a/pooled.n)
    if by_age:
        w = ag.n.groupby(level=1,observed=True).sum()/ag.n.sum()
        adj = (100*ag.a/ag.n).unstack().mul(w,axis=1).sum(axis=1)
        np.testing.assert_allclose(rc.ajustada_pct,adj)

valid_edu = d.niv_educativo.isin([0,1,2,3,5,6,7]) | (d.niv_educativo.eq(4)&d.grado_alcanzado.isin([10,11,12,13]))
positive_edu = d.niv_educativo.isin([5,6,7]) | (d.niv_educativo.eq(4)&d.grado_alcanzado.isin([11,12,13]))
contrastar("educacion", age.ge(25),valid_edu,positive_edu,True)
contrastar("actividad",age.ge(20),d.tip_actividad_mes.between(0,7),d.tip_actividad_mes.eq(1),True)
for name,var in [("internet","ind_tiene_internet"),("acueducto","ind_tiene_acueducto")]:
    contrastar(name,d.cod_comuna.notna(),d[var].isin([1,2]),d[var].eq(1),False)
contrastar("edad_65_mas",d.cod_comuna.notna(),age.notna(),age.ge(65),False)
spec=pd.read_csv(base/"pca_espectro.csv")
ind=["educacion","actividad","internet","acueducto"]
xc=rate.pivot(index="comuna",columns="indicador",values="cruda_pct")[ind]
xa=rate.pivot(index="comuna",columns="indicador",values="ajustada_pct")[ind].fillna(xc)
dist=[]
for label,x in [("crudo",xc),("ajustado",xa)]:
    z=(x-x.mean())/xc.std()
    eig=np.linalg.eigvalsh(z.cov())[::-1]
    np.testing.assert_allclose(spec.loc[spec.escenario.eq(label),"varianza"],eig)
    dist.append(pdist(z))
prox=json.loads((base/"proximidad.json").read_text())
np.testing.assert_allclose(prox["spearman_distancias"],spearmanr(*dist).statistic)
print("Verificados",len(df),"celdas,",len(rate),"tasas, ambos espectros y la concordancia de distancias.")
print("Mínimo de positivas y negativas en las celdas previstas para la figura y el PCA:",
      int(df.positivas.min()), int((df.validas-df.positivas).min()))
