# Educación, actividad y condiciones de vida en las comunas de Cali según el registro del Sisbén IV

**Borrador de proyecto final | Programa de Física | Métodos de Machine Learning en Ciencias Naturales y Exactas**

Desarrollo al 9 de diciembre de 2026 en la rama `proyecto_sisben`. El estudio compara las comunas urbanas de Santiago de Cali en los cortes disponibles del Sisbén IV. El producto final de curso será un informe en LaTeX sustentado en los resultados del análisis.

**Seguimiento de la ejecución.** Se auditaron los cortes de diciembre de 2024 y mayo de 2026, se construyeron perfiles en las 22 comunas y se evaluó su sensibilidad. Las particiones ajustadas de cuatro grupos alcanzaron una concordancia temporal de 0,910 según el índice de Rand ajustado. La exclusión de servicios cambió el número de grupos preferido en los dos cortes. El informe reúne los resultados, las limitaciones y un anexo de reproducción. [Informe en PDF](informe/sisben.pdf) · [Código y tablas](README.md)

## Resumen

¿Presentan las comunas con estructuras de edad parecidas las mismas combinaciones de escolaridad, actividad y acceso a servicios entre sus residentes registrados? Se construyeron indicadores por comuna y por corte del Sisbén IV. Diciembre de 2024 y mayo de 2026 permiten un primer contraste temporal. Se describen las diferencias en puntos porcentuales y la estructura de cada corte mediante análisis de componentes principales (PCA) por descomposición en valores singulares (SVD). Se contrastarán los perfiles con y sin ajuste por edad y se examinará si los grupos sugeridos por los datos resisten la exclusión de una comuna. El aporte al curso de Física consiste en interpretar el espectro de una matriz de observaciones, decidir cuántas dimensiones conservar y comprobar qué conclusiones dependen de cómo se midió la población.

**Palabras clave:** Sisbén IV, Cali, heterogeneidad territorial, estructura etaria, PCA, registro administrativo.

## Introducción y fundamento

Una proporción comunal resume observaciones de muchas personas bajo una regla de selección. En un registro administrativo influyen al menos tres elementos en la comparación entre territorios. El primero es la frecuencia de la característica de interés dentro de cada grupo de edad. El segundo es el peso de esos grupos en cada comuna. El tercero es el conjunto de habitantes que ingresaron al registro y tienen información válida. Una estandarización directa permite estudiar el segundo elemento bajo una población de referencia común. El tercero exige documentar cobertura y límites de interpretación. [Descripción del registro municipal](https://planestadistico.cali.gov.co/amda/index.php/catalog/132) · [Fundamento de la estandarización directa por edad](https://seer.cancer.gov/seerstat/tutorials/aarates/definition.html).

La conexión con la formación en Física está en cómo se construye la matriz observada y cómo se interpreta su espectro. Cambiar los pesos demográficos modifica algunas columnas, las distancias entre filas y, potencialmente, las direcciones de mayor varianza. Se compararán dos representaciones de las mismas comunas bajo dos reglas de medición explícitas. Ello permite distinguir cuánto cambia una conclusión por la forma de agregar observaciones y cuánto se conserva al cambiar esa decisión.

## Problema, objetivos e hipótesis

La composición por edades cambia la lectura de un porcentaje. Por ejemplo, dos comunas con la misma fracción de adultos en actividad laboral dentro de cada tramo de edad pueden presentar porcentajes totales distintos si una concentra más adultos mayores. Ese efecto puede modificar tanto la distancia entre comunas como su posición en el primer componente. Una segunda dificultad es la selección de quienes figuran en el registro. Toda comparación tendrá por población de referencia a las personas registradas y elegibles para el indicador.

**Pregunta principal.** ¿Qué dimensiones resumen las diferencias de educación, actividad y condiciones de vida entre las poblaciones registradas de las comunas y cuáles se conservan al ajustar su composición por edad?

**Objetivo general.** Caracterizar los perfiles socioeconómicos de la población registrada en las comunas urbanas y establecer qué diferencias persisten al comparar estructuras etarias equivalentes.

| Objetivo específico | Evidencia que permitirá evaluarlo |
|---|---|
| Delimitar la población incluida por territorio, edad y respuesta. | Balance de registros desde el archivo publicado hasta el denominador de cada indicador. |
| Cuantificar el efecto de la composición por edad sobre educación y actividad. | Tasas por tramo, pesos comunes y desplazamiento en puntos porcentuales para cada comuna. |
| Comparar educación, actividad y servicios a través del tiempo. | Diferencias por comuna y entre los conjuntos urbanos registrados en cada corte, con una referencia etaria fija. |
| Identificar las dimensiones que resumen educación, actividad y acceso a servicios. | Espectros singulares, coeficientes y errores de reconstrucción para uno y dos componentes. |
| Evaluar si la proximidad entre comunas se conserva al ajustar por edad. | Comparación de distancias, vecinos y estabilidad de las particiones sobre las mismas unidades. |

La distribución de grupos Sisbén A–D se describirá como información administrativa complementaria. Una lectura contextual del dato de pobreza monetaria situará la población estudiada dentro de una discusión más amplia sobre condiciones de vida en Cali.

**H1.** Educación, actividad y acceso a servicios pueden definir más de un eje relevante. Se examinará qué indicadores quedan mal reconstruidos con una sola dimensión y cuánto mejora la reconstrucción al añadir la segunda. **H2.** Parte de la variación entre comunas en educación y actividad puede explicarse aritméticamente por su composición etaria. Se compararán tasas crudas y estandarizadas de las mismas comunas. La persistencia o desaparición de diferencias será un resultado interpretable.

## Fuentes y poblaciones de referencia

| Fuente | Qué aporta al proyecto |
|---|---|
| [DAP de Cali, estudio de 2024](https://planestadistico.cali.gov.co/amda/index.php/catalog/122) y [DDI](https://planestadistico.cali.gov.co/amda/index.php/metadata/export/122/ddi) | El archivo de diciembre de 2024 contiene 1.178.807 registros personales. La edad en años cumplidos se recodifica en los mismos tramos que el archivo de 2026. |
| [DAP de Cali, ficha del estudio Sisbén IV de 2026](https://planestadistico.cali.gov.co/amda/index.php/catalog/132) y [diccionario del archivo](https://planestadistico.cali.gov.co/amda/index.php/catalog/132/data-dictionary) | La ficha consigna el periodo de referencia del 1 de enero al 31 de mayo de 2026. El diccionario describe el archivo `Sisben_2026_Mayo_anonimo2.sav` como 2025–2026, con 1.214.135 registros y 163 variables. El CSV de distribución contiene 1.220.843 filas, 124 columnas y 1.172.638 registros urbanos asignables. Los denominadores se calculan sobre el CSV identificado por su huella. |
| [DAP, diccionario de variables en formato DDI](https://planestadistico.cali.gov.co/amda/index.php/metadata/export/132/ddi) y [material de documentación](https://planestadistico.cali.gov.co/amda/index.php/catalog/132/related-materials) | Identifican campos de comuna, clase geográfica, edad, educación, actividad, servicios y clasificación. El cuestionario y el diccionario servirán para traducir códigos, saltos y universos a reglas observables. |
| [Planeación Distrital de Cali, clasificación del Sisbén IV](https://www.cali.gov.co/planeacion/publicaciones/142070/clasificacion-sisben/) | Los grupos A, B, C y D y sus subgrupos clasifican administrativamente a los hogares. Se describirá la distribución entre personas registradas o entre hogares únicos según el denominador disponible. |
| [DANE, resultados de pobreza monetaria 2025](https://www.dane.gov.co/files/operaciones/PM/cp-PM-2025.pdf#page=5) y [ficha metodológica](https://microdatos.dane.gov.co/index.php/catalog/908) | En el gráfico de 23 ciudades, Cali registra 23,6 % en 2024 y 19,7 % en 2025. Se citarán el dominio rotulado, el año y la unidad (personas). Una cifra de ciudad compartida por todas las comunas no permite estimar su asociación territorial con los perfiles. |
| [IDESC, división urbana de Cali](https://idesc.cali.gov.co/download/mapas_div_administrativas/div_pol_urbana.pdf) | Referencia oficial para validar los códigos de las 22 comunas y rotular mapas. Para elaborar la figura se verificará también la versión de los polígonos disponibles. |

## Viabilidad e indicadores

El balance por corte distingue la población urbana con comuna válida, los registros rurales y las geografías inconsistentes o faltantes. Las distribuciones por edad y las respuestas no interpretables se auditan antes de construir cada denominador. El barrido de 2019 figura en el inventario de fuentes. Su incorporación requiere acceso al archivo y evaluación de su cobertura territorial. [Cobertura observada](resultados/historico/cobertura.csv) · [Catálogo del barrido de 2019](https://planestadistico.cali.gov.co/amda/index.php/catalog/110)

| Dimensión | Observable propuesto y denominador |
|---|---|
| Educación | Porcentaje de personas registradas de 25 años o más que completaron la educación media o alcanzaron un nivel superior. Se comprobará la correspondencia entre `niv_educativo` y `grado_alcanzado`. El denominador comprenderá las personas de esa edad con respuesta interpretable. |
| Actividad | Porcentaje de personas registradas de 20 años o más cuya actividad principal del mes fue trabajar, según `tip_actividad_mes`. Denominador: personas de esas edades con respuesta válida. El nombre del indicador conservará la pregunta y el periodo del registro. |
| Condiciones de vida | Porcentaje de personas registradas que residen en hogares con conexión a internet (`ind_tiene_internet`) y porcentaje que reside en viviendas con acueducto (`ind_tiene_acueducto`). Cada porcentaje usará personas con información válida para el servicio respectivo. |
| Demografía y clasificación | Porcentaje de personas registradas de 65 años o más y distribución de personas por grupos A–D con clasificación válida. Se utilizarán para describir la población y leer los perfiles. Mantener los grupos fuera del PCA evita que la interpretación reproduzca por construcción una clasificación relacionada con los insumos. |

Una fila personal puede repetir la vivienda y el hogar. Un porcentaje de personas expuestas pondera más a los hogares grandes, propiedad que forma parte de su definición. Para añadir estadísticas de hogares o viviendas se exigirá una clave anónima validada para ese nivel o un tabulado oficial. Se distinguirán la respuesta «no», la información ausente y el salto del cuestionario. Los importes de ingreso solo podrán complementar la discusión si se conocen periodo, unidad y cobertura.

Se verificará que `edad_calculada` corresponde a la edad a la fecha de la encuesta. Para educación se fijará en el diccionario si el umbral identificado corresponde a básica secundaria completa o a educación media completa. El indicador preferente será **media completa o superior** entre personas de 25 años o más. Si el cuestionario solo distingue nivel alcanzado, se utilizará la definición observada y se recalcularán todos los territorios con esa regla. Para actividad, la proporción de adultos cuya actividad principal fue trabajar mide la respuesta a esa pregunta durante el último mes. Una tasa oficial de ocupación exige aplicar las definiciones y universos de la encuesta laboral correspondiente. [Cuestionario y diccionario de la operación](https://planestadistico.cali.gov.co/amda/index.php/catalog/132/related-materials).

Cada tabla de agregados tendrá una fila por comuna, indicador y tramo de edad cuando corresponda. Llevará el número de personas elegibles, el número con respuesta interpretable, el numerador y el porcentaje. Los totales comunales se obtendrán sumando conteos de los tramos antes de calcular proporciones. La media aritmética de los porcentajes comunales se rotulará como media de comunas. La proporción conjunta de personas se calculará con el cociente de las sumas. Ambas cantidades dan pesos distintos al tamaño de las comunas.

## Método, sensibilidad y criterios de interpretación

Para cada indicador $j$ de la comuna $c$, la proporción observada será $p_{cj}=a_{cj}/n_{cj}$, con numerador y denominador publicados junto al porcentaje. Para educación y actividad se repetirá el cálculo dentro de tramos de edad con soporte común. Para actividad se utilizan 20–24, 25–44, 45–64 y 65 o más. Para educación se emplearán los tres tramos a partir de los 25 años. La tasa estandarizada será

$$
p_{cj}^{\mathrm{est}}=\sum_g w_{gj}\,p_{cgj},
\qquad \sum_g w_{gj}=1.
$$

Los pesos $w_{gj}$ se calculan en el corte de diciembre de 2024 a partir de las respuestas válidas para ese indicador, agrupadas sobre las 22 comunas. Se aplican los mismos pesos a todas las comunas y cortes. Las diferencias temporales se expresan como la tasa del corte posterior menos la del anterior en puntos porcentuales. Una celda sin denominador impide estimar su tasa. Se combinarán tramos contiguos de manera uniforme si tiene sentido sustantivo o se declarará la comparación no estimable. Se mostrará en puntos porcentuales cuánto cambia cada indicador al estandarizarlo.

Un ejemplo aritmético permite anticipar la lectura de la figura. Supóngase que en dos comunas hipotéticas la proporción que declaró trabajar es 80 % en un tramo y 40 % en otro. Si el primer tramo representa el 60 % de los adultos en una comuna y el 40 % en la otra, las proporciones crudas serán 64 % y 56 %. Al asignar un peso de 50 % a cada tramo, ambas pasan a 60 %. En los datos reales podrán cambiar tanto los pesos como las tasas dentro de cada tramo. Se reportarán el signo y la magnitud de cada cambio, la mediana de los cambios absolutos y las comunas cuya posición relativa cambie.

Se construirá una matriz de comunas por indicadores. La matriz principal contendrá las proporciones crudas de educación, actividad y servicios. En una segunda matriz se sustituirán únicamente las dos primeras por sus versiones ajustadas. Se mantendrán el conjunto de comunas y las definiciones de servicios. Para comparar ambos escenarios se usarán los centros y escalas del escenario crudo, volviendo a centrar antes del PCA. Una columna sin variación se documentará y excluirá en ambos escenarios.

En la matriz centrada $Z=U\Sigma V^\mathsf{T}$, $\sigma_k^2/(n-1)$ mide la varianza sobre el eje $k$, con $n$ comunas. Se mostrarán la fracción de varianza explicada, los coeficientes de cada observable y las coordenadas comunales. Para interpretar un eje se volverá a dos comunas con coordenadas contrastantes y se leerán sus porcentajes con denominador. La comparación entre escenarios usará distancias entre pares y vecinos más próximos, que son insensibles a una inversión de signo de los ejes.

Se aplicó Ward a los dos primeros componentes de cada corte y escenario. Se compararon dos, tres y cuatro grupos mediante la silueta media y los tamaños observados. Para medir influencia se repitieron las escalas, el PCA y Ward al retirar por turno una comuna, internet o acueducto. Se mantuvieron fijos los pesos de edad. El índice de Rand ajustado compara los pares de unidades compartidas a igual número de grupos. También se registró el número de grupos que maximiza la silueta tras cada retiro. Las 22 comunas son las unidades de observación del agrupamiento. [Resultados de sensibilidad](resultados/historico/ward_sensibilidad.csv)

**Criterios de comparación.** Para cada rango se reconstruirán las columnas y se expresará su error absoluto medio en puntos porcentuales. Para cada par de comunas se calculará la distancia euclídea en los cuatro indicadores con escalas comunes. La concordancia de las distancias crudas y ajustadas se resumirá mediante la correlación de rangos de Spearman. Se informará también cuántas comunas conservan su vecino más próximo, indicando los empates. Los pares comparten comunas y sus distancias son dependientes. La correlación se interpretará descriptivamente. Las coordenadas en dos componentes se usarán para visualizar si su aproximación retiene las relaciones encontradas en las cuatro dimensiones.

**Sensibilidad a respuestas faltantes.** Para un indicador binario con $a$ respuestas positivas, $m$ faltantes dentro del universo elegible y $N$ personas elegibles, el intervalo $[a/N,(a+m)/N]$ describe los extremos compatibles con esas respuestas faltantes. Se mostrarán los límites para las comparaciones más afectadas. Las personas excluidas por un salto válido de cuestionario se contabilizan fuera de $N$. El intervalo evalúa la incertidumbre por falta de respuesta entre los inscritos y la auditoría territorial dará cuenta por separado de quienes carecen de código comunal.

## Productos esperados y discusión

El estudio producirá una tabla de cobertura, una figura pareada de tasas crudas y ajustadas, un gráfico de componentes con sus coeficientes y una tabla de estabilidad. En las figuras se indicarán el universo, el periodo, la unidad, la fuente y el tratamiento de ausencias. Un mapa comunal complementará la lectura si la geometría puede verificarse. Los resultados pueden mostrar un gradiente, agrupaciones reproducibles o una estructura demasiado sensible para resumirla en grupos.

El Sisbén se utiliza para focalización. La inscripción y la actualización de registros pueden variar según el territorio. El ajuste por edad aborda solo la composición por edades de las personas registradas. La encuesta de pobreza monetaria del DANE responde a otra pregunta mediante ingresos y líneas de pobreza. Esta diferencia de población y método delimita lo que el artículo podrá afirmar sobre la desigualdad territorial.

Si las tasas cambian al ajustar por edad, pero la mayoría de las comunas conserva sus vecinas, las magnitudes serán sensibles a la composición y la organización multivariada resultará más estable. Si aparecen intercambios frecuentes de vecinas, se volverá a los porcentajes de educación y actividad para identificar qué dimensión produce el cambio. Si los dos primeros ejes tienen varianzas similares, se interpretará conjuntamente el plano que definen. Un perfil continuo o la ausencia de agrupaciones reproducibles constituirán resultados del estudio. La discusión considerará que una comuna reúne barrios heterogéneos y que la proximidad geográfica puede producir semejanzas entre comunas contiguas.

## Plan de trabajo e informe de curso

| Etapa | Producto que podrá revisar el profesor |
|---|---|
| 1. Auditar acceso y calidad | Inventario con fecha, versión, unidad, condiciones de acceso y cobertura. Balance de filas, comunas válidas, exclusiones y decisión de viabilidad. |
| 2. Construir indicadores | Diccionario con códigos, universos y denominadores. Tabla por comuna y por edad que permita recalcular una tasa cruda y su versión ajustada. |
| 3. Contrastar los perfiles | Scripts que regeneren las figuras desde los agregados compartibles. Espectro singular, coeficientes interpretados, diferencias entre escenarios y análisis de influencia. |
| 4. Redactar y reproducir | Fuente LaTeX, bibliografía, PDF compilado y README del estudio del Sisbén en la rama `proyecto_sisben`. Registrar versiones, orden de ejecución, semillas cuando correspondan, comando de compilación probado y commit de la entrega. |

En la **Introducción** se planteará el efecto de composición y se definirá la población. Siguiendo el ejemplo del curso, el primer bloque de **Problemas** desarrollará la medición y el ajuste por edad. El segundo desarrollará la reducción de dimensión y su sensibilidad. Cada bloque integrará metodología, resultados, discusión y conclusión parcial. El **Resumen** se redactará en pasado al terminar los cálculos. La **Conclusión** identificará qué diferencias persisten y con qué alcance. Los **Anexos** incluirán pesos de estandarización, tablas de control, código de una figura y captura de su ejecución.

La rama pública permitirá que un lector reproduzca una figura y compile el PDF desde un clon limpio. El README detallará dónde obtener los datos bajo las condiciones del productor y cómo ejecutar el análisis a partir de agregados autorizados. Las publicaciones mostrarán agregados con resolución compatible con la confidencialidad. Se documentará la supresión o agrupación de celdas pequeñas antes de compartir tablas. Las condiciones del catálogo reservan la redistribución de los materiales a los casos con consentimiento escrito. [Condiciones de acceso del AMDA](https://planestadistico.cali.gov.co/amda/index.php/catalog/132/get-microdata).

La prueba de reproducción del artículo consistirá en reconstruir una tasa cruda y otra ajustada a partir de conteos agregados publicables, y en regenerar la figura comparativa con los mismos pesos, exclusiones y redondeo. Si se requieren agrupaciones por confidencialidad, se publicará una comparación reproducible con esa misma resolución. La rama conservará el diccionario de códigos, la procedencia y huella SHA-256 de la versión de entrada, las decisiones de limpieza y la referencia al commit que genera cada tabla del informe.

## Bibliografía metodológica

- DAP de Cali. [Ficha, cuestionario y documentación del estudio de mayo de 2026](https://planestadistico.cali.gov.co/amda/index.php/catalog/132/related-materials). Sustentan la construcción y la interpretación de los indicadores.
- DANE. [Medición de Pobreza Monetaria y Desigualdad 2025](https://microdatos.dane.gov.co/index.php/catalog/908). Describe cobertura, unidad y método de la referencia de ciudad.
- Jolliffe, I. T. y Cadima, J. (2016). [Principal component analysis: a review and recent developments](https://doi.org/10.1098/rsta.2015.0202). Fundamenta la reducción de dimensión y su interpretación.
- National Cancer Institute, programa SEER. Descripción de la estandarización directa y del papel de la población de referencia. [Cálculo de tasas ajustadas por edad](https://seer.cancer.gov/seerstat/tutorials/aarates/definition.html).
- Ward, J. H. (1963). Criterio de mínima varianza para construir grupos jerárquicos. [Artículo original](https://doi.org/10.1080/01621459.1963.10500845).
- Rousseeuw, P. J. (1987). Diagnóstico de cohesión y separación por siluetas. [Artículo original](https://doi.org/10.1016/0377-0427%2887%2990125-7).
- Hubert, L. y Arabie, P. (1985). Comparación de particiones ajustada por azar. [Artículo original](https://doi.org/10.1007/BF01908075).

## Anexo de revisión del borrador

- Se sustituyó la asociación propuesta con la tasa de pobreza de ciudad por una pregunta comprobable sobre heterogeneidad y composición etaria. La muestra municipal atribuida al DANE en el borrador no es necesaria para este diseño.
- Se contrastaron los catálogos con la estructura, la cobertura y las respuestas observadas de los archivos de 2024 y 2026. La auditoría conserva la huella de cada descarga y el balance territorial.
- Los resultados describen dos poblaciones registradas en fechas distintas. Los cambios individuales o la movilidad entre grupos requerirían seguimiento longitudinal. El umbral de actividad pasó de los 18 años propuestos inicialmente a 20 porque el intervalo de 15 a 19 años del archivo de 2026 impide identificar a quienes ya cumplieron 18.
