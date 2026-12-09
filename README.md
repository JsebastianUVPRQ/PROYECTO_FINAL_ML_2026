# Vivienda y estratificación en las comunas de Cali

Esta rama estudia cuánto de la variación en saneamiento, materiales del piso y ocupación de la vivienda puede describirse con pocas dimensiones. La primera entrega audita las fuentes y reproduce la serie municipal del precio de la vivienda nueva. Los objetivos y el método de análisis están en el [protocolo académico](PROYECTO_VIVIENDA.md).

## Primeros resultados

| Medición | Resultado | Alcance |
|---|---|---|
| Alcantarillado | 96.222 de 1.214.135 registros (7,93 %) corresponden a viviendas sin el servicio. | Archivo completo del Sisbén de mayo de 2026, incluidas las zonas rurales. La frecuencia cuenta registros. |
| Material del piso | 20.447 de 1.214.135 registros (1,68 %) corresponden a viviendas con piso de tierra o arena. | El diccionario identifica la categoría con el código 5. |
| Ocupación | 27.396 registros indican cero cuartos usados para dormir. | Estos registros quedan excluidos del cociente de ocupación. La mediana requiere observar conjuntamente las dos variables. |
| Estratificación histórica | 21 de las 22 comunas tienen un denominador internamente consistente en el cuadro de 2015. | En la comuna 1 los estratos suman 1.019 lados y el total publicado es 1.018. Se conservan ambos conteos y se deja vacía la proporción. |
| Precio de la vivienda nueva | En 2026 el IPVN municipal varió +5,17 % en el primer trimestre, −0,78 % en el segundo y +1,89 % en el tercero. | Cada variación compara con el trimestre inmediatamente anterior. |

La [tabla de cobertura](resultados/publicos/cobertura_comunas.csv) conserva las 22 comunas. El [control de estratos](resultados/publicos/control_estratos.csv) incluye los 501 lados de la fila «Otros» en la conciliación distrital. El [diccionario de trabajo](resultados/publicos/diccionario_sisben.csv) y las [frecuencias del archivo](resultados/publicos/frecuencias_sisben.csv) permiten rastrear los resultados del Sisbén. La [serie del IPVN](resultados/publicos/ipvn_cali.csv) identifica el boletín, la página, la tabla y la columna de cada punto.

![Variación trimestral del IPVN en el municipio de Cali](resultados/publicos/ipvn_cali.png)

## Reproducir la entrega pública

Desde la raíz del repositorio en PowerShell, con Python 3.12.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m vivienda
```

El comando descarga los diez insumos públicos en `datos/local/fuentes_publicas/`, comprueba sus huellas SHA-256 y regenera las tablas y la figura en `resultados/publicos/`. Con esa caché completa puede repetirse sin conexión. Las opciones `--cache` y `--salida` permiten cambiar los directorios. Las versiones de los archivos, sus enlaces y sus huellas están en el [registro de fuentes](vivienda/fuentes.py).

## Fuentes y decisión de viabilidad al 9 de diciembre de 2026

| Insumo y versión | Unidad y acceso | Uso en esta entrega |
|---|---|---|
| [Sisbén IV de Cali, catálogo 132](https://planestadistico.cali.gov.co/amda/index.php/catalog/132), SAV de mayo de 2026, versión 1 del 1 de julio | El DDI describe 1.214.135 registros y 163 variables. El acceso a los microdatos requiere aceptar las [condiciones del AMDA](https://planestadistico.cali.gov.co/amda/index.php/catalog/132/get-microdata). | El [DDI público](https://planestadistico.cali.gov.co/amda/index.php/metadata/export/132/ddi) aporta frecuencias del archivo completo. Para `cod_comuna` publica rango y estadísticos de resumen, sin frecuencias por código. |
| [Diccionario de datos de la base anonimizada](https://planestadistico.cali.gov.co/amda/index.php/catalog/132/download/1910), septiembre de 2026 | Hoja pública `DD`. Una fila describe una variable. | Ocho variables con códigos, preguntas, dominios, extremos observados y referencias de fila. |
| [Planeación Municipal, estratificación urbana por comuna](https://datos.cali.gov.co/dataset/estratificacion-socioeconomica-urbana-por-comunas-en-cali-ano-2015), 2015 | CSV público de lados de manzana por estrato. | Referencia histórica. El desfase de once años con el Sisbén obliga a verificar un corte territorial compatible antes de la regresión por estrato. |
| [DANE, históricos del IPVN](https://www.dane.gov.co/index.php/comunicados-y-boletines/construccion-y-vivienda/indice-de-precios-de-vivienda-nueva), 2025-I a 2026-III | Boletines públicos. Variación trimestral en porcentaje para Cali, columna «Total municipio». | Serie municipal de siete trimestres con una misma medida y dominio. |
| [IDESC, división político-administrativa urbana](https://idesc.cali.gov.co/download/mapas_div_administrativas/div_pol_urbana.pdf), mapa fechado 7/10/2026 | PDF público de referencia, escala 1:25.000. | Identifica las comunas 01 a 22. Queda por verificar una capa vectorial con versión y límites compatibles con el corte. |
| [Observatorio de Vivienda y Hábitat, boletín técnico n.º 1](https://www.cali.gov.co/vivienda/publicaciones/141700/estudios-investigaciones-y-otras-publicaciones/) | La Secretaría lista el boletín sobre déficit habitacional. | Pendiente de cotejar el cuadro, el año de referencia y la población elegible. El contraste de déficit requiere esos datos. |

**Decisión.** Las fuentes abiertas revisadas permiten describir el archivo del Sisbén en su conjunto. Para estimar perfiles habitacionales y ajustar el PCA se necesitan observaciones conjuntas por comuna o tabulados oficiales equivalentes. La cobertura del Sisbén por comuna sigue pendiente. También debe verificarse la unidad de fila para interpretar las mediciones como exposición personal o identificar inequívocamente los hogares para ponderarlos una vez por hogar.

## Construir la matriz con el SAV oficial

Con una copia autorizada de `Sisben_2026_Mayo_anonimo2.sav` en `datos/local/`, el siguiente comando verifica el DDI y el diccionario, lee ocho columnas del SAV y escribe resultados agregados.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-sisben.txt
.\.venv\Scripts\python.exe -m vivienda.sisben datos/local/Sisben_2026_Mayo_anonimo2.sav
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

El agregador contrasta el número de registros y las frecuencias de las categorías disponibles con el DDI. Produce `matriz_comunal.csv`, `balance_territorial.csv` y `fuente.json` en `resultados/sisben/`. Este último registra la huella del SAV. Las pruebas utilizan registros sintéticos y cubren la lectura de un SAV, el rechazo de un corte discrepante, respuestas inválidas, comunas sin observaciones, cuartos iguales a cero y ubicaciones contradictorias.

| Observable | Numerador o estadístico | Denominador y unidad |
|---|---|---|
| Sin alcantarillado / sin acueducto | Registros con código 2 en el servicio correspondiente | Registros urbanos de la comuna con respuesta 1 o 2. Porcentaje. El acueducto se reserva para sensibilidad. |
| Piso de tierra o arena | Registros con `tip_mat_pisos = 5` | Registros urbanos de la comuna con código de piso 1 a 6. Porcentaje. |
| Ocupación | Mediana y percentiles 25 y 75 de la razón individual del registro | Personas con documento válido en el hogar divididas por cuartos que el hogar usa para dormir. Se exigen conteos enteros positivos dentro de los límites del corte. Se informa el número de razones válidas. |
| Estratos 1 y 2 | Lados de manzana en estratos 1 y 2, sumados | Total de lados clasificados de la comuna, verificado contra la suma de los seis estratos. Porcentaje. |

Un registro entra en la matriz urbana cuando tiene comuna 1 a 22, clase «cabecera» y corregimiento 0. El balance distingue la zona rural, las ubicaciones con campos ausentes y las combinaciones ambiguas. Cada indicador conserva el conteo válido, el excluido y la fracción excluida sobre los registros urbanos de la comuna. Un denominador cero deja el indicador vacío. La selección para el análisis principal requiere observaciones válidas en saneamiento, pisos y ocupación dentro de la misma comuna.
