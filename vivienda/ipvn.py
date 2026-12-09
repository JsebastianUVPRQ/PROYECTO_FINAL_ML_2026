import re

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter, MultipleLocator
from pypdf import PdfReader

from .fuentes import ARCHIVOS, BOLETINES


def extraer_serie(cache):
    filas = []
    for anio, trimestre, pagina, tabla, _ in BOLETINES:
        archivo = f"bol-IPVN-{trimestre}trim{anio}.pdf"
        texto = PdfReader(cache / archivo).pages[pagina - 1].extract_text()
        continuo = " ".join(texto.split())
        encabezado = rf"Tabla {tabla}\. IPVN\s*[–-]\s*Variaciones trimestrales, por estratos"
        if not (re.search(encabezado, continuo) and "Total municipio" in continuo
                and f"{trimestre} trimestre {anio} /" in continuo):
            raise ValueError(f"La página {pagina} de {archivo} no identifica la tabla esperada")
        numero = r"-?\d+,\d{2}"
        coincidencias = re.findall(rf"^[ \t]*Cali[ \t]+({numero})(?:[ \t]+{numero}){{3}}[ \t]*$", texto, re.M)
        if len(coincidencias) != 1:
            raise ValueError(f"Se esperaba una única fila del municipio de Cali en {archivo}")
        filas.append({
            "trimestre": f"{anio}-{trimestre}", "municipio": "Cali",
            "variacion_trimestral_pct": coincidencias[0].replace(",", "."),
            "pagina": pagina, "tabla": tabla, "columna": "Total municipio", "url": ARCHIVOS[archivo][0],
        })
    return filas


def graficar_serie(serie, ruta):
    valores = [float(f["variacion_trimestral_pct"]) for f in serie]
    periodos = [f["trimestre"] for f in serie]
    fig = Figure(figsize=(8.4, 4.4), dpi=150)
    FigureCanvasAgg(fig)
    ax = fig.subplots()
    fig.subplots_adjust(left=.10, right=.97, top=.80, bottom=.22)
    fig.text(.10, .91, "Precio de la vivienda nueva en Cali", fontsize=17, weight="bold")
    fig.text(.10, .85, "Variación respecto al trimestre anterior (%)", fontsize=10)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#dddddd", linewidth=.7)
    ax.axhline(0, color="#555555", linewidth=1)
    ax.plot(periodos, valores, color="#126467", marker="o", linewidth=2)
    for i, valor in enumerate(valores):
        ax.annotate(f"{valor:.2f}".replace(".", ","), (i, valor),
                    xytext=(0, 8 if valor >= 0 else -14),
                    textcoords="offset points", ha="center", fontsize=9)
    ax.set_ylim(min(0, min(valores)) - 1.3, max(valores) + 1.2)
    ax.yaxis.set_major_locator(MultipleLocator(2))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}"))
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(length=0, pad=7)
    fig.text(.10, .06, "Fuente: DANE, IPVN. Total municipal de Cali, 2025-I a 2026-III.", fontsize=9)
    fig.savefig(ruta)
