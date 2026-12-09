"""Versiones de los insumos públicos consultados el 9 de diciembre de 2026."""

import hashlib
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen


AMDA = "https://planestadistico.cali.gov.co/amda/index.php"
DANE = "https://www.dane.gov.co/files/operaciones/IPVN"
ESTRATOS = (
    "https://datos.cali.gov.co/dataset/89db273a-dcd0-459c-b995-621dbf1f94c9/"
    "resource/88f7450b-59d7-42f5-aaa3-010dbca9976b/download/"
    "estratificaci_n_socioecon_mica_urbana_por_comunas_en_cali_a_o_2015.csv"
)

# Año, trimestre, página física y número de tabla en el boletín de ese trimestre.
BOLETINES = [
    (2025, "I", 9, 3, "7c94e2edb9524d21c2be9aa05dc3e5aef1ba81cecc9e9403c4fb40e8a1b28d4e"),
    (2025, "II", 13, 4, "165ef0193120f462f79a1a0216674599f458aacd434e57c06013b8bd776d297b"),
    (2025, "III", 13, 4, "eb2f3c7b0c310ddf1ed8569c1129b2c7194391d2e559d9eb9c116f001675b537"),
    (2025, "IV", 11, 4, "0ae425cc545748de9ce2a4de302a0ec43a98e7234e5ea894aa1bb0f8db04de91"),
    (2026, "I", 10, 3, "fd97ca592f9983e4c7996f9e3f826f0035a714a559b77c93356231c915a68b4a"),
    (2026, "II", 13, 4, "a67d2d218233334f122225901eccc00ca8357922e7b05eb5ea1b6f5198a825ec"),
    (2026, "III", 13, 4, "da922b7e071cb77aab61360bf81dff00a2453b7d1272e043bcdcf7c5cd6d9cf7"),
]

ARCHIVOS = {
    "sisben_mayo_2026.xml": (
        f"{AMDA}/metadata/export/132/ddi",
        "5ae43226fb0a59b9f93c234d2d46a5e2c1d9cf5d816bc45fb3bb1dbce6190f5e",
    ),
    "diccionario_sisben_2026.xlsx": (
        f"{AMDA}/catalog/132/download/1910",
        "5796573a2a26de3ba1db3bc932b4c3a853aec41c21be3b154cdcdf760f6ad6f7",
    ),
    "estratos_2015.csv": (
        ESTRATOS, "95aafdabc1c32407d8273ad181e0500ef72c58c9ce41731ee179a3eb3c26941a",
    ),
}
for anio, trimestre, _, _, huella in BOLETINES:
    nombre = f"bol-IPVN-{trimestre}trim{anio}.pdf"
    ARCHIVOS[nombre] = (f"{DANE}/{nombre}", huella)

# Las bases de julio de 2014 y de 2015 comparten un DDI, con distintos fileDscr.
DDI_HISTORICOS = {
    46: ("sisben_2015.xml", "b1494bbe6368cec35ce962647d3af963020e48d196e2d6280bea9824ab75ca79"),
    49: ("sisben_2016.xml", "f83b62090d06bcf0226ed04bd95a942b7b6a0e602442625271a4cbe376469c30"),
    75: ("sisben_2017.xml", "2eed503feb40b6e1b307984677665356e86bdec9b60924bb324e2ac58af54e5f"),
    110: ("sisben_2019.xml", "b89630ef65e8aeebe438fd8952ec26863fed679736cf8723341868e798d6c56b"),
    122: ("sisben_2024.xml", "7cf24e0e49b3eb309d3462a40ada2dca5af7b51fc356e173a26575b092052d8c"),
}
for catalogo, (nombre, huella) in DDI_HISTORICOS.items():
    ARCHIVOS[nombre] = (f"{AMDA}/metadata/export/{catalogo}/ddi", huella)


def preparar_archivos(cache: Path, nombres=ARCHIVOS):
    """Reutiliza copias verificadas y sólo guarda descargas completas."""
    cache.mkdir(parents=True, exist_ok=True)
    for nombre in nombres:
        url, esperada = ARCHIVOS[nombre]
        ruta = cache / nombre
        if ruta.exists():
            contenido = ruta.read_bytes()
        else:
            with urlopen(url, timeout=45) as respuesta:
                contenido = respuesta.read()
        if hashlib.sha256(contenido).hexdigest() != esperada:
            raise ValueError(f"SHA-256 inesperada para {nombre}. Revise la versión de {url}")
        if not ruta.exists():
            with NamedTemporaryFile(dir=cache, delete=False) as temporal:
                temporal.write(contenido)
            Path(temporal.name).replace(ruta)
