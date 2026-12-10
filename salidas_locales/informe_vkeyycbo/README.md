# Perfiles de las comunas de Cali en el Sisbén IV

Esta rama, `proyecto_sisben`, estudia la educación, la actividad principal y el acceso a servicios de las personas registradas en las 22 comunas urbanas de Cali. Compara los archivos del Sisbén IV de **diciembre de 2024 y mayo de 2026** y permite incorporar más cortes compatibles. La unidad del análisis de componentes principales (PCA) es la comuna. Las fechas identifican el cierre que el catálogo atribuye a cada estudio. Cada archivo representa un corte acumulado del registro. [Protocolo del proyecto](PROYECTO_SISBEN.md)

## Resultados entre diciembre de 2024 y mayo de 2026

El informe de investigación incluye la comparación territorial, el PCA, las particiones de Ward, el análisis de influencia y las fuentes. [Leer el informe en PDF](informe/sisben.pdf) · [Fuente LaTeX](informe/sisben.tex)

| Indicador del conjunto urbano registrado | Dic. 2024 | May. 2026 | Cambio (puntos porcentuales) |
|---|---:|---:|---:|
| Educación media completa o superior, 25+ (aproximación ajustada por edad) | 48,06 % | 54,40 % | +6,34 |
| Trabajar fue la actividad principal del último mes, 20+ (ajustado por edad) | 36,39 % | 35,16 % | −1,23 |
| Personas en hogares con internet | 26,05 % | 25,51 % | −0,54 |
| Personas en viviendas con acueducto | 97,83 % | 97,71 % | −0,12 |
| Personas de 65 años o más entre quienes tienen edad interpretable | 9,31 % | 12,21 % | +2,90 |

Los pesos de edad son los de las respuestas válidas urbanas de diciembre de 2024, específicos de cada indicador y fijos para ambas fechas. En educación, la tasa cruda pasó de 48,06 % (332.423 de 691.629 respuestas válidas) a 52,92 % (413.046 de 780.523). Con la misma distribución de edad, el cambio educativo fue positivo en las 22 comunas, desde +3,62 puntos en la comuna 17 hasta +7,21 en la 1. Para actividad, la diferencia ajustada fue positiva en siete comunas y negativa en quince. La base permite comparar la composición de los registros en dos fechas. Las incorporaciones, las actualizaciones y las salidas pueden contribuir a las diferencias. [Tasas y denominadores](resultados/historico/tasas_por_corte.csv) · [Cambios por comuna e indicador](resultados/historico/cambios_consecutivos.csv)

![Cambio en puntos porcentuales entre los dos cortes en educación, trabajo, internet y acueducto para cada comuna](resultados/historico/cambios_por_comuna.png)

Dos componentes explican el 84,92 % de la varianza del perfil con educación y actividad ajustadas por edad en 2024 y el 85,97 % en 2026. Dentro de cada corte, 19 de 22 comunas en 2024 y 14 de 22 en 2026 conservaron su vecina más cercana al pasar del perfil crudo al ajustado. Los PCA se estiman dentro de cada corte. Para medir cambios temporales se comparan los indicadores en puntos porcentuales. [Resumen del PCA y de la proximidad](resultados/historico/resumen_pca.csv)

## Reproducir el análisis histórico

El mismo comando regenera los perfiles y los agrupamientos en todos los cortes del manifiesto. El PDF incorpora las figuras guardadas en `resultados/historico/`. Para recompilarlo desde la raíz se verificó `tectonic informe/sisben.tex` con Tectonic 0.17.0. Para actualizar también las figuras del informe se puede elegir `--salida resultados/historico` en el comando de análisis.

Desde la raíz, en PowerShell y con Python 3.12, el siguiente comando de análisis lee todos los periodos del manifiesto, los ordena y calcula las diferencias entre cada par de cortes consecutivos.

```powershell
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
.venv/Scripts/python.exe -m scripts.historico fuentes/cortes.csv --referencia 2024-12 --salida salidas_locales/historico
.venv/Scripts/python.exe -m unittest discover -s tests -v
```

En Linux y macOS el ejecutable del entorno es `.venv/bin/python`. El manifiesto vincula cada periodo con sus conteos y su balance de origen. La tabla de partida tiene una fila por comuna, indicador y tramo de edad con sus respuestas válidas y positivas. La fila `urbano` agrupa los conteos de las 22 comunas dentro de una fecha. Cada denominador pertenece a un corte y a un indicador. Los meses intermedios quedan sin observación. Para añadir un corte, se comprueban el diccionario y los códigos, se registra el periodo, el recurso y el formato en el manifiesto, y se ejecuta la auditoría con `--corte AAAA-MM`. Si el productor conserva uno de los dos formatos admitidos, el mismo código puede leer el nuevo archivo. El parámetro `--referencia` mantiene fija la composición etaria elegida incluso al incorporar nuevos años. [Manifiesto](fuentes/cortes.csv) · [Pesos de referencia](resultados/historico/pesos_referencia.csv)

La carpeta de cada periodo en `historico/` contiene sus tasas, figura pareada, espectro, coeficientes, coordenadas, errores de reconstrucción, distancias y vecinas. Los archivos directamente bajo `resultados/` conservan la comparación transversal inicial de 2026 con pesos propios de ese corte. El informe histórico y los valores de esta página utilizan los pesos de 2024.

## Cortes, fuentes y auditoría

Las tablas de respuesta urbana permiten recalcular los límites por educación indeterminada entre elegibles. La menor tasa cruda urbana compatible con los faltantes de 2026 supera en 3,67 puntos la mayor compatible con los de 2024. La auditoría produce también la composición urbana por grupos A–D cuando el campo existe. [Límites de 2024](resultados/2024-12/respuesta_urbana.csv) · [Límites de 2026](resultados/respuesta_urbana.csv) · [Clasificación urbana de 2026](resultados/clasificacion_urbana.csv)

| Cierre del estudio AMDA | Filas del archivo leído | Urbanas con comuna válida | Rurales | Decisión |
|---|---:|---:|---:|---|
| [Dic. 2019, barrido inicial](https://planestadistico.cali.gov.co/amda/index.php/catalog/110/get-microdata) | — | — | — | El acceso requiere cuenta. Queda inventariado para una auditoría de cobertura y comparabilidad del barrido. |
| [Dic. 2024, estudio 122](https://planestadistico.cali.gov.co/amda/index.php/catalog/122) | 1.178.807 | 1.132.598 | 46.209 | Recurso 1836, ZIP con CSV separado por comas. Edad en años y comunas con ceros iniciales. |
| [May. 2026, estudio 132](https://planestadistico.cali.gov.co/amda/index.php/catalog/132) | 1.220.843 | 1.172.638 | 48.205 | Recurso 1909, CSV separado por punto y coma. Edad en quinquenios y categoría final de 80 o más. |

El nombre interno del ZIP de 2024 (`sisben_4_anonimo_2024dic.csv`), las 1.178.807 filas observadas y las 137 variables más una columna de índice concuerdan con el DDI de diciembre de 2024. La descripción breve del recurso menciona 2019 y otra cantidad de registros. En 2024 se aceptaron edades enteras de 0 a 120 años como regla de depuración. Once filas urbanas superan ese límite y solo se excluyen de las medidas que requieren edad. En 2026 el intervalo abierto impide aplicar ese control a edades individuales. El CSV de 2024 carece del campo de grupo A–D. [DDI de 2024](https://planestadistico.cali.gov.co/amda/index.php/metadata/export/122/ddi) · [Acceso al ZIP](https://planestadistico.cali.gov.co/amda/index.php/catalog/122/get-microdata) · [Balance por corte](resultados/historico/cobertura.csv)

Para repetir la auditoría, seleccionar **Obtener microdatos** en cada estudio, consultar las condiciones del productor y guardar los dos recursos en `datos_locales/` con sus nombres originales. El auditor lee directamente el ZIP de 2024. Ambos archivos permanecen en esa carpeta local. [Acceso de 2024](https://planestadistico.cali.gov.co/amda/index.php/catalog/122/get-microdata) · [Acceso de 2026](https://planestadistico.cali.gov.co/amda/index.php/catalog/132/get-microdata)

| Material consultado el 9 de diciembre de 2026 | Uso y versión |
|---|---|
| [Ficha del estudio](https://planestadistico.cali.gov.co/amda/index.php/catalog/132) y [DDI](https://planestadistico.cali.gov.co/amda/index.php/metadata/export/132/ddi) | El DDI identifica el SAV de referencia como versión 1 del 1 de julio de 2026. Su periodo empieza en 2025, mientras que la ficha web sitúa la recolección en enero–mayo de 2026. Ambos fijan el cierre el 31 de mayo de 2026. El análisis trata la base como un corte acumulado. |
| [Diccionario del anonimizado](https://planestadistico.cali.gov.co/amda/index.php/catalog/132/download/1910) y [ficha de caracterización](https://planestadistico.cali.gov.co/amda/index.php/catalog/132/download/1907) | Los recursos 1910 y 1907 sustentan los códigos territoriales, los servicios y las preguntas de educación y actividad. |
| [Archivo de uso estadístico](https://planestadistico.cali.gov.co/amda/index.php/catalog/132/get-microdata) | El recurso 1909 tiene 1.220.843 filas y 124 columnas, frente a las 1.214.135 filas y 163 variables del SAV catalogado. Se usa el cierre del estudio como etiqueta temporal y se calculan los denominadores del CSV entregado. El CSV carece de una clave personal validada para verificar la unicidad individual. La versión se identifica por bytes y SHA-256 en [el balance](resultados/balance.json). |

```powershell
$h24 = (Get-Content -Raw resultados/2024-12/balance.json | ConvertFrom-Json).sha256
$h26 = (Get-Content -Raw resultados/balance.json | ConvertFrom-Json).sha256
.venv/Scripts/python.exe -m scripts.auditar datos_locales/Sisben_anonimizada_2024.zip --corte 2024-12 --sha256 $h24 --salida salidas_locales/auditoria/2024-12
.venv/Scripts/python.exe -m scripts.auditar datos_locales/Sisben_2026_anonimizada.csv --corte 2026-05 --sha256 $h26 --salida salidas_locales/auditoria/2026-05
```

`balance.json` registra filas, columnas, bytes, huella y exclusiones. La auditoría genera además el cruce de clase y comuna, tamaños comunales, rangos de edad observados, combinaciones de nivel y grado entre elegibles, distribución de los grupos A–D cuando existe la variable y conteos por indicador. En `conteos.csv`, si hay $a$ respuestas positivas entre $v$ válidas y $e$ elegibles, los límites por falta de respuesta son $100a/e$ y $100(a+e-v)/e$. Una tasa con denominador cero queda vacía. Los archivos de origen y los desgloses de auditoría se guardan en carpetas locales excluidas de Git. Las condiciones aceptadas prevén citar al productor y remitirle copia electrónica de los informes y publicaciones basados en estos datos. [Condiciones del AMDA](https://planestadistico.cali.gov.co/amda/index.php/catalog/132/get-microdata)

## Reglas de medición

| Indicador | Elegibilidad y regla de cálculo |
|---|---|
| Territorio urbano | `cod_clase=1` y `cod_comuna` entre 1 y 22. Las clases 2 o 3 con comuna 99 se cuentan como rurales. Se contabilizan aparte los campos vacíos y las combinaciones inconsistentes. |
| Educación | Personas de 25 años o más. Es positiva la respuesta de nivel 4 con grado aprobado 11, 12 o 13, o nivel superior 5–7. Los niveles 0–3 y nivel 4 con grado 10 se cuentan como negativos. En nivel 4, un grado 0, ausente o ajeno a 10–13 deja indeterminada la respuesta. Es una aproximación por nivel y grado declarado a la educación media completa. |
| Actividad | Personas de 20 años o más. La actividad principal del último mes se cuenta como trabajo cuando el código es 1. Los códigos 0 y 2–7 son otras respuestas válidas. Los valores restantes quedan fuera del denominador válido. |
| Internet y acueducto | Todas las filas urbanas asignables son elegibles. La respuesta 1 indica acceso y 2 indica ausencia del servicio. Cada indicador usa sus propias respuestas válidas. |
| Edad y grupos Sisbén | La proporción de personas de 65 años o más usa filas con rango de edad interpretable. Los porcentajes por grupo usan filas con clasificación A–D. Estos descriptores quedan fuera del PCA. |

En 2026, el catálogo describe un SAV de 163 variables. La descarga anonimizada ofrece `rango_edad` en intervalos quinquenales y un último intervalo abierto de 80 años o más. El corte de 18 años atraviesa la categoría 15–19. El análisis de actividad empieza a los 20 años y utiliza 20–24, 25–44, 45–64 y 65 o más. Educación utiliza los tres últimos intervalos. El máximo de 242 que aparece para `edad_calculada` en el DDI pertenece al archivo catalogado. La descarga solo permite auditar el intervalo informado. [Diccionario DDI](https://planestadistico.cali.gov.co/amda/index.php/metadata/export/132/ddi)

La ficha distingue el nivel educativo más alto y el último grado o año aprobado en ese nivel (pregunta 70). En el diccionario XLSX, la fila de grado indica 0–6 mientras que la descripción de media incluye los grados 10–13. La regla emplea la pregunta, el nivel y los códigos efectivamente observados. La pregunta 72 sustenta el periodo y las categorías de actividad. [Documentación de 2024](https://planestadistico.cali.gov.co/amda/index.php/catalog/122/related-materials) · [Documentación de 2026](https://planestadistico.cali.gov.co/amda/index.php/catalog/132/related-materials)

## Ajuste por edad y perfiles

Para cada indicador de educación o actividad, el peso de cada tramo es su fracción de las respuestas válidas agrupadas sobre las comunas **en el corte de referencia**. La tasa cruda divide la suma de positivas por la suma de válidas. La tasa ajustada pondera los porcentajes específicos por tramo con esos mismos pesos en todas las comunas y fechas. Si algún tramo carece de denominador, la tasa ajustada de esa comuna queda sin estimar. Internet y acueducto conservan su valor observado.

El PCA usa cuatro porcentajes en las comunas completas en ambos escenarios. Divide por las desviaciones estándar muestrales del escenario crudo, centra cada escenario y calcula su SVD. El eje recibe el signo que hace positivo el coeficiente de mayor magnitud. Las tablas incluyen espectro, coordenadas, coeficientes y error absoluto medio por indicador al retener uno o dos componentes, medido en puntos porcentuales. Los archivos de escalas y comunas identifican las unidades y columnas retenidas.

Las distancias euclídeas se calculan en todos los indicadores retenidos. Se comparan por correlación descriptiva de rangos de Spearman y por el conjunto de vecinas a distancia mínima. Para los empates en vecindad se usa una tolerancia numérica relativa y absoluta de `1e-12`. Cada comuna tiene el mismo peso en el PCA. La inscripción en el Sisbén delimita el alcance de las conclusiones. El ajuste permite comparar edades entre personas registradas.

## Agrupamiento y estabilidad

Se aplicó Ward con distancia euclídea a las coordenadas en los dos primeros componentes. Para cada corte y escenario se compararon dos, tres y cuatro grupos. Se registraron los tamaños y se eligió la mayor silueta media, con prioridad al menor número de grupos en un empate exacto. Un plano de rango inferior a dos o una partición con tantos grupos como comunas queda sin estimar. Las etiquetas tienen sentido dentro de cada partición. [Siluetas y tamaños](resultados/historico/ward_modelos.csv) · [Asignaciones por comuna](resultados/historico/ward_grupos.csv)

En los perfiles ajustados, cuatro grupos obtuvieron la mayor silueta en las dos fechas (0,456 y 0,451). La comuna 5 dejó el conjunto de las comunas 17 y 22 y se incorporó al de las comunas 6, 7, 8, 10, 11, 12 y 16. Las otras 21 conservaron su asignación una vez emparejados los grupos por integrantes. El índice de Rand ajustado (ARI) fue 0,910 entre cortes y 0,369 y 0,322 entre los perfiles crudos y ajustados de cada corte. Un ARI de uno indica coincidencia de los pares de comunas agrupados. [Concordancia entre particiones](resultados/historico/ward_concordancia.csv)

Al retirar una comuna se recalcularon las escalas, el PCA y Ward y se compararon las particiones sobre las comunas restantes. Al retirar un servicio se repitió el procedimiento con los tres indicadores restantes. Los pesos de edad permanecieron fijos. Con cuatro grupos ajustados, el ARI mínimo fue 0,543 al retirar la comuna 22 en 2024 y 0,351 al retirar la comuna 1 en 2026. Si se permitía elegir de nuevo el número de grupos, excluir cualquiera de los servicios favorecía dos grupos en ambos cortes. [Sensibilidad por retiro](resultados/historico/ward_sensibilidad.csv) · [Plano de 2024](resultados/historico/2024-12/plano_pca_ajustado.png) · [Plano de 2026](resultados/historico/2026-05/plano_pca_ajustado.png)

Fuente: Alcaldía de Santiago de Cali: https://planeacion.cali.gov.co/amda/index.php/amda
