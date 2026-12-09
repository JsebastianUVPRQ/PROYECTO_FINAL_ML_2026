# Condiciones de vivienda y estratificación en las comunas urbanas de Santiago de Cali

**Borrador de proyecto final | Programa de Física | Métodos de Machine Learning en Ciencias Naturales y Exactas**

Protocolo actualizado el 9 de diciembre de 2026. El informe en LaTeX incorpora mediciones de vivienda de 2014 a 2026.

La ejecución de esta propuesta está documentada en el [informe de Vivienda](informe/vivienda.pdf). El [README](README.md) contiene los datos agregados, las decisiones sobre los cortes y los comandos de reproducción.

## Resumen

Dos comunas con igual proporción de lados de manzana en estratos 1 y 2 pueden diferir en saneamiento, materiales de la vivienda o densidad de ocupación. El proyecto examinará qué parte de esa diversidad conserva una descripción de bajo rango y cuánto se pierde al resumir cada comuna por su composición de estratos. Se construirán indicadores a partir del Sisbén IV y de la estratificación distrital. Se estimarán componentes principales mediante descomposición en valores singulares (SVD) y se medirá la sensibilidad de los perfiles a la elección de indicadores y a la influencia de cada comuna. Los tabulados distritales de déficit permitirán contrastar los perfiles cuando coincidan sus definiciones y cortes. La evolución del precio de vivienda nueva se describirá en la escala municipal que publica el DANE. El aporte al curso de Física consiste en definir observables, interpretar el espectro de una matriz de mediciones y cuantificar la pérdida de información de una aproximación.

**Palabras clave:** condiciones habitacionales, estratificación, Cali, SVD, estabilidad, déficit habitacional.

## Introducción y fundamento

La estratificación urbana de Cali clasifica lados de manzana y contempla viviendas atípicas. Por ello, el porcentaje de lados clasificados en un estrato describe la composición del entorno construido. Convertirlo a porcentaje de hogares requeriría contar cuántos hogares ocupan cada unidad. El déficit habitacional responde a otra pregunta. Su componente cuantitativo identifica hogares que requieren vivienda adicional de acuerdo con reglas sobre estructura, cohabitación y ocupación. El cualitativo recoge condiciones susceptibles de mejoramiento, entre ellas materiales y servicios, con criterios que dependen del ámbito geográfico. Estas diferencias de medición condicionan la lectura de cualquier mapa. [Estratificación de Santiago de Cali](https://www.cali.gov.co/planeacion/publicaciones/107322/estratificacion-socioeconomica-de-santiago-de-cali/) · [Metodología del déficit habitacional, DANE](https://www.dane.gov.co/files/investigaciones/deficit-habitacional/deficit-hab-2020-nota-metodologica.pdf).

El problema de aprendizaje consiste en representar cada comuna mediante pocas coordenadas que conserven diferencias observables en las condiciones de vivienda. Un primer eje podría recoger covariación entre servicios y materiales. Un segundo podría distinguir comunas con saneamiento semejante y distinta densidad de ocupación. Ambas interpretaciones deberán justificarse con los coeficientes del modelo y con mediciones en sus unidades originales. El territorio determina la resolución del análisis. Dos comunas próximas en el espacio de componentes pueden estar geográficamente alejadas.

## Pregunta, objetivos e hipótesis

**Pregunta principal.** ¿Qué diferencias en las condiciones de vivienda de las comunas urbanas de Cali conserva una descripción de bajo rango y cuáles se pierden al ordenar las comunas solo por su composición de estratos?

**Objetivo general.** Caracterizar las diferencias habitacionales entre comunas y evaluar la información que aporta una representación multivariada frente a una descripción por estratos.

| Objetivo específico | Evidencia que permitirá evaluarlo |
|---|---|
| Medir servicios, materiales y ocupación con una población de referencia explícita. | Matriz comunal con numeradores, denominadores, unidades y fracción de datos ausentes. |
| Examinar cómo difieren los indicadores entre períodos. | Frecuencias distritales en siete cortes fechados y diferencias por comuna entre diciembre de 2024 y el archivo de 2026. |
| Determinar qué dimensiones quedan representadas por uno y por dos componentes. | Espectro singular, coeficientes, errores de reconstrucción y dos perfiles interpretados en su escala original. |
| Establecer dónde resulta insuficiente la composición por estratos. | Contraste de indicadores para comunas con proporciones de estrato similares y error de una regresión descriptiva de referencia. |
| Examinar la relación con el déficit documentado y la estabilidad de eventuales grupos. | Tabla de incidencias o contribuciones según el denominador disponible, y sensibilidad por exclusión. |

**Pregunta de contexto.** ¿Cómo varió trimestralmente el precio de la vivienda nueva del municipio de Cali entre 2025-I y 2026-III? Se utilizará el total municipal del Índice de Precios de la Vivienda Nueva (IPVN). Esta pregunta concierne al mercado de vivienda nueva en el periodo observado.

**H1.** Una sola dimensión puede resumir parte de la covariación entre carencias de servicios y materiales. Se contrastará la varianza retenida por uno y dos componentes, junto con el error de reconstrucción por variable. **H2.** Algunas comunas con proporciones similares en estratos 1 y 2 exhibirán diferencias habitacionales. Se examinarán los pares más próximos en dicha proporción y sus indicadores originales. Un gradiente continuo o una tipología inestable también responderían la pregunta.

## Fuentes, escala y viabilidad

| Insumo | Uso y comprobación antes del análisis |
|---|---|
| DAP de Cali, archivos históricos del registro | Calcular por corte los porcentajes distritales de registros sin alcantarillado, sin acueducto y con piso de tierra o arena. Julio de 2014–2017 corresponde al instrumento III. Diciembre de 2019, diciembre de 2024 y mayo de 2026 corresponden al IV. [Metadatos y frecuencias por período](resultados/publicos/historia_vivienda_distrital.csv) |
| DAP de Cali, archivos agregables por comuna | Reconstruir tres indicadores comunales en diciembre de 2024 (recurso 1836) y en la versión 2026 (recurso 1909, mes sin verificar). Estos archivos permiten contrastar la cobertura y repetir el PCA por período. [Catálogo 122](https://planestadistico.cali.gov.co/amda/index.php/catalog/122) · [Catálogo 132](https://planestadistico.cali.gov.co/amda/index.php/catalog/132) |
| [Planeación Distrital, estratificación de Cali](https://www.cali.gov.co/planeacion/publicaciones/107322/estratificacion-socioeconomica-de-santiago-de-cali/) | Verificar año y unidad del cuadro o capa (predio, vivienda o lado de manzana). Conservar esa unidad en el nombre y en el denominador de la proporción. El estrato asociado al servicio de energía en Sisbén describe otra población. |
| [Observatorio de Vivienda y Hábitat, boletín técnico n.º 1](https://www.cali.gov.co/vivienda/publicaciones/141700/estudios-investigaciones-y-otras-publicaciones/) | La Secretaría de Vivienda lista el boletín de déficit. Antes de transcribir un dato se anotarán cuadro, página, corte, hogares elegibles y tratamiento de comunas y corregimientos. Se contrastarán las definiciones con la [metodología de déficit del DANE](https://www.dane.gov.co/files/investigaciones/deficit-habitacional/deficit-hab-2020-nota-metodologica.pdf). |
| [DANE, IPVN, III trimestre de 2026](https://www.dane.gov.co/files/operaciones/IPVN/bol-IPVN-IIItrim2026.pdf) | La tabla municipal permite distinguir Cali de «Cali AU», que también incluye Jamundí, Palmira y Yumbo. Se usará la serie municipal total desde 2025-I hasta 2026-III, manteniendo el mismo dominio y medida. El boletín expresa la base como IV trimestre de 2020 = 100. |
| [IDESC, división político-administrativa urbana](https://idesc.cali.gov.co/download/mapas_div_administrativas/div_pol_urbana.pdf) | Cotejar códigos y límites de las 22 comunas con la cartografía oficial. El mapa analítico requiere geometría vectorial con versión, sistema de referencia y código verificables. |

**Decisión de viabilidad.** La presencia de `cod_comuna` en el [diccionario de variables](https://planestadistico.cali.gov.co/amda/index.php/metadata/export/132/ddi) hace comprobable la agregación. Primero se tabularán códigos urbanos válidos, rurales, faltantes y ambiguos. Si los microdatos carecen de identificadores de vivienda u hogar utilizables, se emplearán tabulados oficiales con sus denominadores, o se reformularán los indicadores como proporciones de personas registradas expuestas a cada condición tras confirmar la unidad personal. Si tampoco hay suficientes comunas con indicadores comparables, el producto será la auditoría de viabilidad y la descripción disponible. Cada restricción se comunicará antes de ajustar modelos.

## Construcción de los observables

1. Incluir los períodos con fecha y definición verificables para cada indicador. Conservar la precisión temporal de cada archivo, la versión del instrumento y la correspondencia de códigos. Las matrices urbanas tendrán una fila por comuna y versión, con denominadores propios. Mantener los corregimientos en el balance geográfico.
2. Para una carencia, calcular $p_c=100\,a_c/n_c$, donde $a_c$ cuenta unidades elegibles que presentan la condición y $n_c$ unidades elegibles con respuesta válida en la comuna $c$. Las ausencias de respuesta se contabilizarán aparte. Si una fila representa una persona, contar una vez por hogar o por vivienda requiere una clave comprobada en el corte. Dos hogares pueden compartir vivienda.
3. Elegir un indicador por dimensión, según disponibilidad. Para servicios se considerará la falta de alcantarillado o acueducto. Para materiales, una categoría de piso con codificación documentada. Para densidad de ocupación, personas del hogar por cuarto usado para dormir, excluyendo respuestas inválidas y denominadores cero. Para estratificación, usar la proporción de unidades clasificadas en estratos 1 y 2. Registrar si alguna variable expresa exposición personal.
4. Distinguir la **incidencia** del déficit en la comuna (hogares con déficit / hogares elegibles de esa comuna) de su **contribución** al total observado (hogares con déficit en la comuna / hogares con déficit en el conjunto). Un conteo alto puede deberse al tamaño. Reservar las etiquetas «déficit cuantitativo» y «déficit cualitativo» para tabulados con metodología documentada. Un indicador aislado de hacinamiento o servicios mide solo ese componente.

La matriz principal reunirá tres dimensiones habitacionales si la auditoría permite medirlas bajo un mismo universo. El indicador de saneamiento será la falta de alcantarillado. El de materiales será la fracción con piso de tierra o arena, previa lectura de las etiquetas oficiales. Para la ocupación se calculará la mediana comunal de personas por cuarto destinado a dormir, informando el número de razones válidas y la dispersión intercuartílica. En la variante personal, cada residente aportará la razón de su hogar y la mediana se interpretará como experiencia del residente registrado. La fracción sin acueducto se reservará para una comprobación de sensibilidad. La proporción en estratos 1 y 2 se calculará en el tabulado distrital usando la unidad que este documente. Se mantendrá como referencia externa al cálculo de componentes. [Diccionario del Sisbén IV](https://planestadistico.cali.gov.co/amda/index.php/catalog/132/data-dictionary) · [Catálogo distrital de estratificación](https://planestadistico.cali.gov.co/amda/index.php/catalog/61).

Para cada archivo se conservará su huella y se anotará el período al que corresponden las mediciones. La comparación usará las comunas con las tres dimensiones observadas en ambas versiones. Se cotejarán los totales con el mismo universo publicado. Los cambios entre archivos describen sucesivas poblaciones registradas. Los intervalos sin mediciones quedarán vacíos y el cambio de instrumento se indicará en las comparaciones históricas. El déficit y los precios conservarán sus propios períodos y unidades.

## Método y evaluación

Sean $n$ las comunas comparables y $p$ los indicadores. Se centrará cada columna y se dividirá por su desviación estándar entre comunas. La matriz $Z$ será adimensional y cada comuna tendrá el mismo peso. Se excluirán del ajuste columnas constantes y categorías redundantes. Se documentará la cobertura común antes de decidir qué indicadores conservar. Los porcentajes originales acompañarán siempre la interpretación.

Se calculará $Z=U\Sigma V^\mathsf{T}$. Las coordenadas comunales serán $U\Sigma$ y los coeficientes de $V$ indicarán qué variables contribuyen a cada eje. Para rango $k$, la fracción de variación conservada será $\sum_{j\leq k}\sigma_j^2/\sum_j\sigma_j^2$. Se compararán las aproximaciones de rangos 1 y 2 y sus residuos por indicador. Un eje interpretado como carencia habitacional debe poder explicarse volviendo a comunas y porcentajes concretos.

Sobre las coordenadas retenidas se ensayará agrupamiento jerárquico de Ward con distancia euclídea y entre dos y cuatro grupos, cuando el número de filas lo permita. Se reportarán silueta media, tamaños y cambios de pertenencia al retirar por turno una comuna o un indicador. La comparación de particiones se hará sobre las comunas comunes mediante índice de Rand ajustado. Si la clasificación cambia sustancialmente, se discutirán los ejes continuos. Con un máximo de 22 unidades, estas pruebas describen sensibilidad dentro del conjunto observado.

**Recuperación de las unidades originales.** Para cada rango se reconstruirá la matriz desde los componentes, se invertirá la estandarización y se calculará el error absoluto medio por indicador. Un error de cuatro puntos porcentuales en saneamiento y uno de 0,4 personas por cuarto expresan pérdidas en magnitudes distintas. Estos valores ilustran las unidades de interpretación. El informe sustituirá el ejemplo por los errores observados. Cuando dos valores singulares sean cercanos se interpretará el plano que generan, porque una perturbación pequeña puede rotar sus ejes.

**Referencia basada en el estrato.** Para cada indicador habitacional se ajustará una recta de mínimos cuadrados con la proporción en estratos 1 y 2 como único predictor. Se excluirá sucesivamente cada comuna, se ajustará la recta en las restantes y se predecirá el valor de la unidad omitida. La referencia más simple asignará a esa misma comuna la media de las restantes. Se compararán los errores absolutos medios de ambos procedimientos en las mismas unidades y filas. El cálculo mide cuánto aporta el estrato al describir las comunas disponibles. El error de reconstrucción del PCA utiliza información habitacional de cada fila y se interpretará por separado. Cuando falte el tabulado de estratificación o no sea comparable, se conservará el análisis de condiciones de vivienda y se declarará pendiente el contraste por estrato.

Como contraste externo, si hay tasas de déficit y estratificación territorialmente comparables y de cortes compatibles, representar ambas con un punto por comuna, mostrar sus denominadores y calcular la correlación de Spearman con y sin la comuna más influyente. El indicador de déficit usado para el contraste quedará fuera de los predictores. Un desfase de cortes o de universos se explicará junto al gráfico y limitará la comparación a una lectura contextual cuando corresponda. El IPVN tendrá su propio eje temporal. Un índice que varía entre trimestres carece de variación entre comunas para un mismo trimestre.

## Resultados esperados y límites de interpretación

Se esperan una tabla de cobertura, un gráfico del espectro singular con error por rango, un gráfico de perfiles con sus indicadores originales y una figura de la serie municipal del IPVN. El mapa, si se dispone de geometría compatible, distinguirá los datos ausentes del valor cero. Cada figura indicará unidad, corte, universo y fuente.

El registro del Sisbén describe condiciones entre la población inscrita. Su cobertura territorial, la elección de indicadores y la posible dependencia entre comunas vecinas condicionan los perfiles. Los agregados admiten comparaciones descriptivas. Explicar el acceso económico a una vivienda exigiría información adicional sobre ingresos, oferta, financiación y precios efectivamente pagados por los hogares.

El contexto de precios se representará con una sola medida para los siete trimestres. Se extraerá la **variación frente al trimestre anterior**, en porcentaje, de la tabla de principales municipios, columna «Total municipio», conservando el boletín y la celda de origen. Por ejemplo, la tabla 4 registra **1,89 %** para Cali en 2026-III frente a 2026-II. «Cali AU» comprende además Jamundí, Palmira y Yumbo. Los siete puntos municipales servirán para describir la trayectoria del mercado observado. El dato de cada trimestre se mantendrá en su escala de publicación. [Boletín técnico del IPVN, tabla 4 y ficha metodológica](https://www.dane.gov.co/files/operaciones/IPVN/bol-IPVN-IIItrim2026.pdf).

La discusión distinguirá tres resultados posibles. Si un eje reconstruye bien todos los indicadores y los residuos carecen de un patrón territorial claro, se podrá defender una síntesis unidimensional para este corte. Si el error se concentra, por ejemplo, en la ocupación, se mostrarán las comunas afectadas y la mejora al introducir un segundo eje. Si la interpretación cambia al excluir pocas observaciones, el resultado central será identificar qué comunas o mediciones sostienen esa interpretación. La incertidumbre de cobertura se documentará incluso si el ajuste numérico resulta estable.

## Del protocolo al informe LaTeX

| Etapa | Evidencia evaluable en la rama |
|---|---|
| 1. Auditar los insumos | Inventario de fuentes con fecha, versión, unidad, condiciones de acceso y criterio de inclusión. Tabla de comunas con cobertura y decisión de viabilidad. |
| 2. Construir la matriz | Diccionario de indicadores con numerador, denominador y unidad. Script que regenere la tabla agregada y contraste sus totales con la fuente. |
| 3. Analizar y discutir | Espectro singular, cargas, residuos, comparación con la referencia por estrato y sensibilidad de los grupos. Explicar al menos una comuna cuyo perfil requiera más de un indicador. |
| 4. Entregar el informe | Fuente LaTeX, bibliografía y PDF del estudio de vivienda en la rama `proyecto_vivienda`. Un README indicará entorno, versiones, orden de ejecución y comando de compilación probado desde un clon limpio. |

El ejemplo de curso orienta la presentación. La **Introducción** planteará la pregunta y definirá qué mide el estrato. En **Problemas**, el primero desarrollará los perfiles territoriales con metodología, resultados, discusión y conclusión parcial. El segundo describirá el IPVN y su dominio. El **Resumen** se escribirá al final, en pasado, con el hallazgo cuantificado y su principal limitación. La **Conclusión** responderá si el estrato basta para resumir las diferencias observadas. Los **Anexos** recogerán las tablas de control, el fragmento de código que produce una figura y una captura de esa ejecución.

La rama pública documentará el recorrido desde la fuente hasta cada figura. Cada resultado referenciará el script, la tabla de entrada y el commit del informe. El diccionario registrará el identificador del insumo, la fecha de consulta, la huella SHA-256 del archivo utilizado y las exclusiones. El cruce cartográfico comprobará la unicidad del código antes y después de unir indicadores y polígonos. La prueba de reproducción consistirá en regenerar la figura de perfiles desde la tabla comunal publicable y verificar que coincidan el número de comunas y las coordenadas del informe dentro de la precisión publicada. Cuando un insumo requiera aceptar condiciones, el README enlazará el acceso oficial. [Condiciones de acceso del AMDA](https://planestadistico.cali.gov.co/amda/index.php/catalog/132/get-microdata).

## Bibliografía metodológica

- DANE (2020). [Nota metodológica del déficit habitacional](https://www.dane.gov.co/files/investigaciones/deficit-habitacional/deficit-hab-2020-nota-metodologica.pdf). Define las poblaciones elegibles y los componentes cuantitativo y cualitativo.
- Jolliffe, I. T. y Cadima, J. (2016). [Principal component analysis: a review and recent developments](https://doi.org/10.1098/rsta.2015.0202). Fundamenta la aproximación de bajo rango y la lectura de los componentes.
- Ward, J. H. (1963). Formación jerárquica de grupos mediante un criterio de mínima varianza. [Artículo original](https://doi.org/10.1080/01621459.1963.10500845).
- Rousseeuw, P. J. (1987). Evaluación de la cohesión y separación de grupos mediante siluetas. [Artículo original](https://doi.org/10.1016/0377-0427%2887%2990125-7).
- Hubert, L. y Arabie, P. (1985). Comparación de particiones con ajuste por coincidencias esperadas al azar. [Artículo original](https://doi.org/10.1007/BF01908075).

## Anexo de revisión del borrador

- Se sustituyó la supuesta asociación precios–déficit por dos preguntas medibles en sus escalas. Se corrigieron el trimestre de referencia y la distinción municipio/área urbana.
- Los valores 159,82 y 167,77 del borrador se omiten hasta identificar su serie y celda en los [anexos históricos del IPVN](https://www.dane.gov.co/index.php/comunicados-y-boletines/construccion-y-vivienda/indice-de-precios-de-vivienda-nueva).
- El inventario de asentamientos y las cifras de déficit citadas en el borrador quedan pendientes de cotejo con una página, fecha y universo de la fuente primaria. La viabilidad del estudio tampoco presupone acceso a una base completa del POT.
