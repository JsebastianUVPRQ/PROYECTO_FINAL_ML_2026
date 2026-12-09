# Vivienda y estratificación en las comunas de Cali

La rama `proyecto_vivienda` estudia cómo varían las condiciones habitacionales de Cali entre comunas y entre períodos. Incluye siete observaciones distritales de servicios y pisos entre 2014 y 2026, dos matrices de las 22 comunas y siete trimestres de precios de vivienda nueva. Los objetivos y el método están en el [protocolo de Vivienda](PROYECTO_VIVIENDA.md).

El [informe de Vivienda en PDF](informe/vivienda.pdf) y su [fuente LaTeX](informe/vivienda.tex) reúnen métodos, resultados, bibliografía y anexos de control.

## Vivienda entre 2014 y 2026

Los archivos distritales incluyen zonas urbanas y rurales. El registro sin alcantarillado alcanzó el 4,99 % en julio de 2014 y el 5,42 % en julio de 2017 bajo el instrumento III. Con el instrumento IV, las proporciones fueron 3,56 % en el barrido de diciembre de 2019, 7,60 % en diciembre de 2024 y 7,93 % en mayo de 2026. La cobertura pasó de 664.642 registros en el barrido de 2019 a 1.214.135 en mayo de 2026. Cada porcentaje describe a quienes figuran en ese archivo. La tabla incluye casos, respuestas válidas y la variable de origen para cada medición. [Siete cortes distritales](resultados/publicos/historia_vivienda_distrital.csv)

Para las 22 comunas se aplicaron las mismas reglas de ubicación, servicios, pisos y ocupación a dos archivos. En diciembre de 2024 calificaron 1.132.598 registros urbanos y en la versión 2026 calificaron 1.172.638. En el conjunto urbano, el porcentaje sin alcantarillado fue 5,24 % y 5,58 %, respectivamente. En 12 comunas aumentó y en 10 disminuyó. La comuna 20 registró una diferencia de +1,73 puntos porcentuales y la 19 de −1,16. El PCA se ajustó por separado en cada período, dando igual peso a las comunas. Dos componentes retuvieron el 93,80 % de la variación en 2024 y el 93,67 % en 2026. [Matriz de diciembre de 2024](resultados/vivienda/2024-12/matriz_comunal.csv) · [Diferencias y denominadores por comuna](resultados/vivienda/periodos/diferencias_comunales.csv) · [Varianza por período](resultados/vivienda/periodos/varianza_por_version.csv)

El ZIP 1836 contiene un CSV cuyo nombre identifica diciembre de 2024. Sus 1.178.807 filas y las frecuencias de carencias concuerdan con el diccionario de diciembre. La descripción de descarga también menciona 2019 y un conteo distinto. La identificación utilizada se apoya en la coincidencia del archivo y el DDI. El CSV 1909 se identifica por año de catálogo y huella. El dato distrital de mayo de 2026 procede del SAV documentado. Los meses intermedios carecen de observación en estas tablas. [Recurso de 2024](https://planestadistico.cali.gov.co/amda/index.php/catalog/122/get-microdata) · [DDI de diciembre](https://planestadistico.cali.gov.co/amda/index.php/metadata/export/122/ddi) · [Diccionario de las variables del instrumento IV](https://planestadistico.cali.gov.co/amda/index.php/catalog/122/download/1797)

## Qué explica la composición predial

En las comunas 14 y 21, el 100 % de los predios de uso habitacional con estrato válido está en estratos 1 y 2. La proporción de registros sin alcantarillado es 0,75 % en la comuna 14 y 6,97 % en la 21. En la comparación dejando fuera una comuna por turno, la recta basada en estrato produjo un error medio de 5,83 puntos porcentuales en alcantarillado, frente a 5,39 al usar la media de las demás comunas. El estrato redujo el error de ocupación de 0,184 a 0,160 personas con documento por cuarto. Son contrastes entre agregados de dos poblaciones con fechas propias. [Resultados por indicador](resultados/vivienda/contraste/errores.csv) · [Predicciones para cada comuna](resultados/vivienda/contraste/predicciones.csv) · [Pares con proporciones semejantes](resultados/vivienda/contraste/pares.csv)

La consulta WFS de la IDESC del 9 de diciembre de 2026 devolvió 610.370 filas de uso principal «Habitacional». Se contó una vez cada número predial nacional. De 588.967 predios únicos, 579.978 tuvieron estrato válido y concordante, 8.984 quedaron sin clase utilizable y cinco tuvieron asignaciones contradictorias. Ante una atipicidad activa se utilizó la clase excepcional publicada. El [agregado predial](datos/territorio/estrato_predial.csv) conserva el balance por comuna y la [ficha de fuentes](datos/territorio/fuentes.json) detalla las consultas y huellas. Los mapas unen una geometría por código comunal en EPSG:6249. [Mapas comparados](resultados/vivienda/contraste/mapas.png) · [Ficha oficial de la IDESC](https://mg-idesc.cali.gov.co/geonetwork/geonetwork/api/records/a350ccce-d204-4515-97e8-dbd91284cb3a)

Los cuadros distritales de noviembre de 2024 registran 22.417 hogares con déficit cuantitativo y 162.447 con déficit cualitativo en las 22 comunas. La tabla de resultados presenta la contribución de cada comuna al total de hogares afectados en el mismo universo. El área de expansión y la zona rural se conservan en los controles. La ficha institucional identifica el boletín. Los conteos se cotejaron en una copia pública del documento porque el enlace de descarga institucional devolvió una página HTML. Las incidencias por comuna y su correlación con estrato quedan sin estimar. [Contribuciones y denominadores](resultados/vivienda/contraste/contribuciones_deficit.csv) · [Ficha y localizadores de los cuadros](datos/territorio/fuentes.json)

## Perfiles comunales de vivienda

El CSV anonimizado del catálogo 2026 contiene 1.220.843 registros. De ellos, 1.172.638 cumplen los criterios urbanos y 48.205 corresponden a zona rural. Las 22 comunas tienen observaciones válidas en las tres dimensiones. Entre los registros urbanos, 65.403 corresponden a viviendas sin alcantarillado y 15.410 a viviendas con piso de tierra o arena. La ocupación se pudo calcular en 1.146.138 registros. Las frecuencias ponderan cada registro una vez. [Matriz con numeradores y denominadores](resultados/vivienda/matriz_comunal.csv) · [Balance territorial](resultados/vivienda/balance_territorial.csv)

Al dar igual peso a cada comuna y estandarizar los tres indicadores, el primer componente conserva el **65,11 %** de la variación y los dos primeros conservan el **93,67 %**. En el primer eje predominan el saneamiento y los pisos. En el segundo, la ocupación tiene un coeficiente de 0,91. Incluir ese eje reduce el error absoluto medio de reconstrucción de la ocupación de 0,125 a 0,011 personas con documento por cuarto. [Espectro](resultados/vivienda/perfiles/espectro.csv) · [Coeficientes](resultados/vivienda/perfiles/coeficientes.csv) · [Errores por indicador](resultados/vivienda/perfiles/reconstruccion.csv)

Las comunas 19 y 22 ilustran lo que aporta la ocupación. En los registros de ambas comunas, el porcentaje sin alcantarillado es semejante (17,00 % y 18,23 %). La mediana de personas con documento por cuarto es 2,0 en la comuna 19 y 1,5 en la 22. La partición de Ward en cuatro grupos alcanza una silueta de 0,56, con un grupo de una sola comuna. Al retirar un indicador, el índice de Rand ajustado de esa partición varía entre 0,33 y 0,67. Por esa sensibilidad se presentan los perfiles en sus unidades originales. [Estabilidad de las particiones](resultados/vivienda/perfiles/estabilidad_ward.csv)

![Saneamiento, pisos y ocupación por comuna](resultados/vivienda/perfiles/perfiles_comunales.png)

## Auditoría del DDI de mayo, estratificación histórica y precios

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

El comando descarga los quince insumos públicos en `datos/local/fuentes_publicas/`, comprueba sus huellas SHA-256 y regenera las tablas y la figura en `resultados/publicos/`. Con esa caché completa puede repetirse sin conexión. Las opciones `--cache` y `--salida` permiten cambiar los directorios. Las versiones de los archivos, sus enlaces y sus huellas están en el [registro de fuentes](vivienda/fuentes.py).

## Fuentes y decisión de viabilidad al 9 de diciembre de 2026

| Insumo y versión | Unidad y acceso | Uso en esta entrega |
|---|---|---|
| [Sisbén IV de Cali, catálogo 132](https://planestadistico.cali.gov.co/amda/index.php/catalog/132), SAV de mayo de 2026, versión 1 del 1 de julio | El DDI describe 1.214.135 registros y 163 variables. El acceso a los microdatos requiere aceptar las [condiciones del AMDA](https://planestadistico.cali.gov.co/amda/index.php/catalog/132/get-microdata). | El [DDI público](https://planestadistico.cali.gov.co/amda/index.php/metadata/export/132/ddi) aporta frecuencias del archivo completo. Para `cod_comuna` publica rango y estadísticos de resumen, sin frecuencias por código. |
| [Diccionario de datos de la base anonimizada](https://planestadistico.cali.gov.co/amda/index.php/catalog/132/download/1910), septiembre de 2026 | Hoja pública `DD`. Una fila describe una variable. | Ocho variables con códigos, preguntas, dominios, extremos observados y referencias de fila. |
| [Planeación Municipal, estratificación urbana por comuna](https://datos.cali.gov.co/dataset/estratificacion-socioeconomica-urbana-por-comunas-en-cali-ano-2015), 2015 | CSV público de lados de manzana por estrato. | Referencia histórica para el control de denominadores. El contraste de 2026 utiliza los predios de la IDESC. |
| [DANE, históricos del IPVN](https://www.dane.gov.co/index.php/comunicados-y-boletines/construccion-y-vivienda/indice-de-precios-de-vivienda-nueva), 2025-I a 2026-III | Boletines públicos. Variación trimestral en porcentaje para Cali, columna «Total municipio». | Serie municipal de siete trimestres con una misma medida y dominio. |
| [IDESC, división político-administrativa urbana](https://idesc.cali.gov.co/download/mapas_div_administrativas/div_pol_urbana.pdf), mapa fechado 7/10/2026 | PDF de referencia y capa WFS de las 22 comunas, Acuerdo 0636 de 2026. | Se comprobó la correspondencia de códigos por comuna. La geometría de diciembre aporta referencia espacial al CSV de mes indeterminado. |
| [Observatorio de Vivienda y Hábitat, boletín técnico n.º 1](https://www.cali.gov.co/vivienda/publicaciones/141700/estudios-investigaciones-y-otras-publicaciones/) | Hogares encuestados en noviembre de 2024. | Conteos y contribuciones de déficit cuantitativo y cualitativo. |

**Versión utilizada para los perfiles.** El AMDA distribuye el recurso 1909 como CSV de 1.220.843 filas y 124 columnas. El DDI describe un SAV de mayo con 1.214.135 filas y 163 variables. Se verificaron el esquema de vivienda, los códigos y la huella del CSV. La comparación de frecuencias registra la diferencia entre versiones. El mes exacto del CSV y una clave que permita contar hogares únicos siguen sin confirmar. La comparación predial utiliza los mismos 22 códigos comunales y conserva el desfase de fechas como limitación. [Ficha del CSV](resultados/vivienda/fuente.json) · [Comparación por categoría](resultados/vivienda/comparacion_csv_ddi.csv) · [Acceso oficial](https://planestadistico.cali.gov.co/amda/index.php/catalog/132/get-microdata)

## Compilar el informe desde un clon de Vivienda

Desde la raíz de `proyecto_vivienda`, con Python 3.12 y Tectonic 0.17 disponible en el PATH, los siguientes comandos regeneran el PCA, los contrastes, las figuras, el anexo y el PDF. Tectonic descarga sus paquetes de LaTeX en la primera compilación. Las tablas agregadas y la figura del IPVN están incluidas en el repositorio.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-perfiles.txt
.\.venv\Scripts\python.exe -m vivienda.informe
```

El resultado queda en [informe/vivienda.pdf](informe/vivienda.pdf). Para regenerar también el IPVN desde los boletines ejecute `python -m vivienda` con el intérprete del entorno. Para reconstruir el cuadro predial y la geometría desde el WFS público ejecute `python -m vivienda.idesc`. Este último verifica las huellas de la versión consultada. Si el servicio cambia, la copia agregada incluida permite reproducir el estudio original.

El informe regenera la comparación temporal desde las dos matrices urbanas y la tabla distrital agregada. Para reproducir únicamente las diferencias y los espectros de 2024 y 2026 ejecute `python -m vivienda.periodos`.

| Resultado en el informe | Entrada utilizada | Código |
|---|---|---|
| Espectro, reconstrucción, Ward y perfiles (figuras 1 y 4) | [Matriz comunal](resultados/vivienda/matriz_comunal.csv) | [perfiles.py](vivienda/perfiles.py) |
| Mapas, pares y predicción con estrato (figura 2) | Matriz comunal, [predios](datos/territorio/estrato_predial.csv) y [límites](datos/territorio/limites_comunas.json) | [idesc.py](vivienda/idesc.py) y [contraste.py](vivienda/contraste.py) |
| Contribuciones al déficit de 2024 | [Totales transcritos](datos/territorio/deficit_noviembre_2024.csv) | [contraste.py](vivienda/contraste.py) |
| Precio de vivienda nueva (figura 3) | [Serie, boletines y celdas](resultados/publicos/ipvn_cali.csv) | [ipvn.py](vivienda/ipvn.py) |

## Reproducir la matriz y los perfiles de Vivienda

Desde un clon de esta rama se puede regenerar el análisis con la matriz agregada incluida.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-perfiles.txt
.\.venv\Scripts\python.exe -m vivienda.perfiles
```

Para reconstruir ambas matrices, coloque el ZIP original del recurso 1836 y el CSV del recurso 1909 en `datos/local/` tras obtenerlos del AMDA. El agregador comprueba sus huellas y lee ocho campos de cada archivo. La matriz de diciembre queda en `resultados/vivienda/2024-12/` y la de 2026 en `resultados/vivienda/`. [Acceso a 2024](https://planestadistico.cali.gov.co/amda/index.php/catalog/122/get-microdata) · [Acceso a 2026](https://planestadistico.cali.gov.co/amda/index.php/catalog/132/get-microdata)

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-sisben.txt -r requirements-perfiles.txt
.\.venv\Scripts\python.exe -m vivienda.sisben datos/local/Sisben_2026_anonimizada.csv
.\.venv\Scripts\python.exe -m vivienda.sisben datos/local/Sisben_anonimizada_2024.zip
.\.venv\Scripts\python.exe -m vivienda.periodos
.\.venv\Scripts\python.exe -m vivienda.perfiles
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

El comando también admite el SAV de mayo descrito en el DDI. Para ese formato conserva la validación exacta de las frecuencias y su directorio original `resultados/sisben/`. El PCA usa la matriz comunal del CSV 1909 por defecto. Ward usa sus dos primeras coordenadas y recalcula la estandarización y la proyección al retirar cada comuna o indicador. Las comparaciones de particiones usan las comunas comunes.

| Observable | Numerador o estadístico | Denominador y unidad |
|---|---|---|
| Sin alcantarillado / sin acueducto | Registros con código 2 en el servicio correspondiente | Registros urbanos de la comuna con respuesta 1 o 2. Porcentaje. El acueducto se reserva para sensibilidad. |
| Piso de tierra o arena | Registros con `tip_mat_pisos = 5` | Registros urbanos de la comuna con código de piso 1 a 6. Porcentaje. |
| Ocupación | Mediana y percentiles 25 y 75 de la razón individual del registro | Personas con documento válido en el hogar divididas por cuartos que el hogar usa para dormir. Se exigen conteos enteros positivos dentro de los límites del corte. Se informa el número de razones válidas. |
| Estratos 1 y 2 | Lados de manzana en estratos 1 y 2, sumados | Total de lados clasificados de la comuna, verificado contra la suma de los seis estratos. Porcentaje. |

Un registro entra en la matriz urbana cuando tiene comuna 1 a 22, clase «cabecera» y corregimiento 0. El balance distingue la zona rural, las ubicaciones con campos ausentes y las combinaciones ambiguas. Cada indicador conserva el conteo válido, el excluido y la fracción excluida sobre los registros urbanos de la comuna. Un denominador cero deja el indicador vacío. La selección para el análisis principal requiere observaciones válidas en saneamiento, pisos y ocupación dentro de la misma comuna.
