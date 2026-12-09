# Condiciones de vivienda y estratificación en las comunas urbanas de Santiago de Cali

**Protocolo de proyecto final · Física · Aprendizaje automático**

Estado de la propuesta al 9 de diciembre de 2026. El informe de curso se redactará en LaTeX cuando se hayan obtenido los resultados.

## Resumen

Dos comunas con igual proporción de viviendas en estratos bajos pueden diferir en suministro de agua, saneamiento o hacinamiento. Este proyecto examinará qué parte de esa diversidad se pierde al describirlas con un solo indicador. La unidad de comparación será la comuna urbana. Se construirá una matriz pequeña de indicadores con denominadores explícitos, se obtendrán sus componentes principales mediante descomposición en valores singulares (SVD) y se evaluará si una agrupación de comunas es estable. Los tabulados distritales de déficit servirán para interpretar los perfiles cuando sus definiciones y cortes lo permitan. Una figura independiente situará el estudio en el contexto de precios de vivienda nueva. El aporte para un curso de Física consiste en formular el problema de medición, justificar una aproximación de bajo rango y cuantificar cuánto cambia la interpretación al modificar los observables.

**Palabras clave:** condiciones habitacionales, estratificación, Cali, SVD, estabilidad, déficit habitacional.

## Pregunta, objetivos e hipótesis

**Pregunta principal.** ¿Qué diferencias en las condiciones de vivienda de las comunas urbanas de Cali conserva una descripción de bajo rango y cuáles se pierden al ordenar las comunas solo por su composición de estratos?

El objetivo general es caracterizar esas diferencias entre las unidades observadas. Los objetivos específicos son construir indicadores comparables, identificar qué variables dominan los primeros componentes, contrastar los perfiles con indicadores de déficit documentados y medir la sensibilidad del resultado a la inclusión de una comuna o de un indicador. Como contexto se describirá la variación trimestral del IPVN para el municipio.

**H1.** Una sola dimensión puede resumir parte de la covariación entre carencias de servicios y materiales. Se contrastará la varianza retenida por uno y dos componentes, junto con el error de reconstrucción por variable. **H2.** Algunas comunas con proporciones similares en estratos 1 y 2 exhibirán diferencias habitacionales. Se examinarán los pares más próximos en dicha proporción y sus indicadores originales. Un gradiente continuo o una tipología inestable también responderían la pregunta.

## Fuentes, escala y viabilidad

| Insumo | Uso y comprobación antes del análisis |
|---|---|
| [DAP de Cali, Sisbén IV, catálogo 132](https://planestadistico.cali.gov.co/amda/index.php/catalog/132) | La ficha delimita enero–mayo de 2026. El [diccionario](https://planestadistico.cali.gov.co/amda/index.php/catalog/132/data-dictionary) identifica un archivo de mayo con 1.214.135 registros y 163 variables, descrito como 2025–2026. Se estudiará un único corte. Comprobar unidad de fila, etiquetas, valores faltantes y cobertura de `cod_comuna`. |
| [Planeación Distrital, estratificación de Cali](https://www.cali.gov.co/planeacion/publicaciones/107322/estratificacion-socioeconomica-de-santiago-de-cali/) | Verificar año y unidad del cuadro o capa (predio, vivienda o lado de manzana). Conservar esa unidad en el nombre y en el denominador de la proporción. El estrato asociado al servicio de energía en Sisbén describe otra población. |
| [Observatorio de Vivienda y Hábitat, boletín técnico n.º 1](https://www.cali.gov.co/vivienda/publicaciones/141700/estudios-investigaciones-y-otras-publicaciones/) | La Secretaría de Vivienda lista el boletín de déficit. Antes de transcribir un dato se anotarán cuadro, página, corte, hogares elegibles y tratamiento de comunas y corregimientos. Se contrastarán las definiciones con la [metodología de déficit del DANE](https://www.dane.gov.co/files/investigaciones/deficit-habitacional/deficit-hab-2020-nota-metodologica.pdf). |
| [DANE, IPVN, III trimestre de 2026](https://www.dane.gov.co/files/operaciones/IPVN/bol-IPVN-IIItrim2026.pdf) | La tabla municipal permite distinguir Cali de «Cali AU», que también incluye Jamundí, Palmira y Yumbo. Se usará la serie municipal total desde 2025-I hasta 2026-III, manteniendo el mismo dominio y medida. El boletín expresa la base como IV trimestre de 2020 = 100. |
| [IDESC, división político-administrativa urbana](https://idesc.cali.gov.co/download/mapas_div_administrativas/div_pol_urbana.pdf) | Cotejar códigos y límites de las 22 comunas con la cartografía oficial. El mapa analítico requiere geometría vectorial con versión, sistema de referencia y código verificables. |

**Decisión de viabilidad.** La presencia de `cod_comuna` en el [diccionario de variables](https://planestadistico.cali.gov.co/amda/index.php/metadata/export/132/ddi) hace comprobable la agregación. Primero se tabularán códigos urbanos válidos, rurales, faltantes y ambiguos. Si los microdatos carecen de identificadores de vivienda u hogar utilizables, se emplearán tabulados oficiales con sus denominadores, o se reformularán los indicadores como proporciones de personas registradas expuestas a cada condición tras confirmar la unidad personal. Si tampoco hay suficientes comunas con indicadores comparables, el producto será la auditoría de viabilidad y la descripción disponible. Cada restricción se comunicará antes de ajustar modelos.

## Construcción de los observables

1. Seleccionar un corte por fuente y documentar la correspondencia de códigos. Mantener los corregimientos en el balance de exclusiones. La tabla para el análisis tendrá una fila por comuna y registrará el número de unidades válidas detrás de cada proporción.
2. Para una carencia, calcular $p_c=100\,a_c/n_c$, donde $a_c$ cuenta unidades elegibles que presentan la condición y $n_c$ unidades elegibles con respuesta válida en la comuna $c$. Las ausencias de respuesta se contabilizarán aparte. Si una fila representa una persona, contar una vez por hogar o por vivienda requiere una clave comprobada en el corte. Dos hogares pueden compartir vivienda.
3. Elegir un indicador por dimensión, según disponibilidad. Para servicios se considerará la falta de alcantarillado o acueducto. Para materiales, una categoría de piso con codificación documentada. Para densidad de ocupación, personas del hogar por cuarto usado para dormir, excluyendo respuestas inválidas y denominadores cero. Para estratificación, usar la proporción de unidades clasificadas en estratos 1 y 2. Registrar si alguna variable expresa exposición personal.
4. Distinguir la **incidencia** del déficit en la comuna (hogares con déficit / hogares elegibles de esa comuna) de su **contribución** al total observado (hogares con déficit en la comuna / hogares con déficit en el conjunto). Un conteo alto puede deberse al tamaño. Reservar las etiquetas «déficit cuantitativo» y «déficit cualitativo» para tabulados con metodología documentada. Un indicador aislado de hacinamiento o servicios mide solo ese componente.

## Método y evaluación

Sean $n$ las comunas comparables y $p$ los indicadores. Se centrará cada columna y se dividirá por su desviación estándar entre comunas. La matriz $Z$ será adimensional y cada comuna tendrá el mismo peso. Se excluirán del ajuste columnas constantes y categorías redundantes. Se documentará la cobertura común antes de decidir qué indicadores conservar. Los porcentajes originales acompañarán siempre la interpretación.

Se calculará $Z=U\Sigma V^\mathsf{T}$. Las coordenadas comunales serán $U\Sigma$ y los coeficientes de $V$ indicarán qué variables contribuyen a cada eje. Para rango $k$, la fracción de variación conservada será $\sum_{j\leq k}\sigma_j^2/\sum_j\sigma_j^2$. Se compararán las aproximaciones de rangos 1 y 2 y sus residuos por indicador. Un eje interpretado como carencia habitacional debe poder explicarse volviendo a comunas y porcentajes concretos.

Sobre las coordenadas retenidas se ensayará agrupamiento jerárquico de Ward con distancia euclídea y entre dos y cuatro grupos, cuando el número de filas lo permita. Se reportarán silueta media, tamaños y cambios de pertenencia al retirar por turno una comuna o un indicador. La comparación de particiones se hará sobre las comunas comunes mediante índice de Rand ajustado. Si la clasificación cambia sustancialmente, se discutirán los ejes continuos. Con un máximo de 22 unidades, estas pruebas describen sensibilidad dentro del conjunto observado.

Como contraste externo, si hay tasas de déficit y estratificación territorialmente comparables y de cortes compatibles, representar ambas con un punto por comuna, mostrar sus denominadores y calcular la correlación de Spearman con y sin la comuna más influyente. El indicador de déficit usado para el contraste quedará fuera de los predictores. Un desfase de cortes o de universos se explicará junto al gráfico y limitará la comparación a una lectura contextual cuando corresponda. El IPVN tendrá su propio eje temporal. Un índice que varía entre trimestres carece de variación entre comunas para un mismo trimestre.

## Resultados esperados y límites de interpretación

Se esperan una tabla de cobertura, un gráfico del espectro singular con error por rango, un gráfico de perfiles con sus indicadores originales y una figura de la serie municipal del IPVN. El mapa, si se dispone de geometría compatible, distinguirá los datos ausentes del valor cero. Cada figura indicará unidad, corte, universo y fuente.

El registro del Sisbén describe condiciones entre la población inscrita. Su cobertura territorial, la elección de indicadores y la posible dependencia entre comunas vecinas condicionan los perfiles. Los agregados admiten comparaciones descriptivas. Explicar el acceso económico a una vivienda exigiría información adicional sobre ingresos, oferta, financiación y precios efectivamente pagados por los hogares.

## Del protocolo al informe LaTeX

| Etapa | Evidencia evaluable en la rama |
|---|---|
| 1. Auditar los insumos | Inventario de fuentes con fecha, versión, unidad, condiciones de acceso y criterio de inclusión. Tabla de comunas con cobertura y decisión de viabilidad. |
| 2. Construir la matriz | Diccionario de indicadores con numerador, denominador y unidad. Script que regenere la tabla agregada y contraste sus totales con la fuente. |
| 3. Analizar y discutir | Espectro singular, cargas, residuos, comparación con la referencia por estrato y sensibilidad de los grupos. Explicar al menos una comuna cuyo perfil requiera más de un indicador. |
| 4. Entregar el informe | Fuente `.tex`, bibliografía `.bib` y PDF compilado del proyecto elegido. Un README indicará entorno, versiones, orden de ejecución y comando de compilación probado desde un clon limpio. |

El ejemplo de curso orienta la presentación. La **Introducción** planteará la pregunta y definirá qué mide el estrato. En **Problemas**, el primero desarrollará los perfiles territoriales con metodología, resultados, discusión y conclusión parcial. El segundo describirá el IPVN y su dominio. El **Resumen** se escribirá al final, en pasado, con el hallazgo cuantificado y su principal limitación. La **Conclusión** responderá si el estrato basta para resumir las diferencias observadas. Los **Anexos** recogerán las tablas de control, el fragmento de código que produce una figura y una captura de esa ejecución.

La rama pública documentará el recorrido desde la fuente hasta cada figura. Se conservarán los scripts, versiones, semillas cuando correspondan, tablas agregadas autorizadas y el identificador del commit usado para el informe. Cuando el acceso al insumo requiera aceptar condiciones, el README enlazará la descarga oficial y explicará cómo reproducir el cálculo local. Un lector podrá revisar el resultado con los agregados compartibles. [Condiciones de acceso del AMDA](https://planestadistico.cali.gov.co/amda/index.php/catalog/132/get-microdata).

## Bibliografía metodológica

- DANE (2020). [Nota metodológica del déficit habitacional](https://www.dane.gov.co/files/investigaciones/deficit-habitacional/deficit-hab-2020-nota-metodologica.pdf). Define las poblaciones elegibles y los componentes cuantitativo y cualitativo.
- Jolliffe, I. T. y Cadima, J. (2016). [Principal component analysis: a review and recent developments](https://doi.org/10.1098/rsta.2015.0202). Fundamenta la aproximación de bajo rango y la lectura de los componentes.

## Anexo de revisión del borrador

- Se sustituyó la supuesta asociación precios–déficit por dos preguntas medibles en sus escalas. Se corrigieron el trimestre de referencia y la distinción municipio/área urbana.
- Los valores 159,82 y 167,77 del borrador se omiten hasta identificar su serie y celda en los [anexos históricos del IPVN](https://www.dane.gov.co/index.php/comunicados-y-boletines/construccion-y-vivienda/indice-de-precios-de-vivienda-nueva).
- El inventario de asentamientos y las cifras de déficit citadas en el borrador quedan pendientes de cotejo con una página, fecha y universo de la fuente primaria. La viabilidad del estudio tampoco presupone acceso a una base completa del POT.
