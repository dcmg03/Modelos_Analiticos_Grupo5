# Hipótesis del proyecto

Referencia rápida. El **criterio de aceptación** es la "nota mínima para aprobar" cada hipótesis, y se fija **antes** de entrenar los modelos. Cada hipótesis dice **qué se espera**, **cómo se prueba** y **cuándo se acepta**. El historial de cómo se decidió cada una está en [`BITACORA.md`](BITACORA.md).

| | Modelo | Hipótesis | Estado |
|---|---|---|---|
| **H1** | Regresión 1 | La pobreza, el departamento y el tipo de entidad explican la **vulnerabilidad digital** | **No aceptada** (2-dic): ningún modelo supera a la lineal base; el IPM casi no aporta |
| **H2** | Clasificación | Con las respuestas de la encuesta se puede predecir el **nivel de afectación (5 clases)** | **Aceptada** (2-dic): F1-macro 0,661 en la prueba y 0,583 sin bloque. **Con solo entidades reales: 0,571 (IC 0,46–0,67) y 0,486 sin bloque → se mantiene con reservas** |
| **H3** | Agrupamiento | Las entidades forman **grupos según el tipo de daño** | **Aceptada con reservas** (2-dic): silueta 0,278, pero 0,13 sin el bloque de Risaralda |
| **H4** | Regresión 2 | El **% de servicios afectados** depende más de la conectividad y la energía que de la pobreza | **Aceptada, con efecto débil** (2-dic) |
| **H5** | Regresión 1 y 2 | Las **variables transformadas** mejoran la regresión | **No aceptada** (2-dic): la mayor mejora fue +0,005 de R² |
| **H6** | Comparación | Las entidades **sin personal TIC** son las que más responden "no se sabe" | **Aceptada** (2-dic): mediana mayor sin personal TIC en las 4 comparaciones; efecto 0,33 sin bloque y solo reales |

---

## H1 · Vulnerabilidad digital y pobreza (regresión)

> **En palabras sencillas:** queremos saber si las entidades de municipios más pobres eran **más frágiles digitalmente antes del sismo**: sin energía estable, sin fibra, sin póliza, sin contingencia o sin personal TIC. No mide cuánto se dañaron, sino **qué tan preparadas estaban**.
>
> **Por qué importa:** si la pobreza predice la fragilidad, el MinTIC puede priorizar la prevención en los municipios más pobres **antes** del próximo desastre. Si no la predice, la fragilidad depende de otras cosas, como el tipo de entidad, y eso también es un hallazgo.


- **Qué se espera:** la vulnerabilidad digital de una entidad (`indice_vulnerabilidad`, de 0 a 5) se explica por la pobreza de su municipio (`ipm`), su departamento y su tipo (`tipo_entidad_g`).
- **Cómo se prueba:** regresión lineal como base, comparada con árbol de decisión, random forest y regresión de Poisson (el índice es un conteo de 0 a 5). Todo con validación cruzada repetida.
- **Cuándo se acepta:** si algún modelo supera claramente a la regresión lineal base (versión A) en R².
- **Cuidado:** las 5 preguntas con las que se calcula el índice no pueden ser variables del modelo.
- **Referencia:** en Estadística la regresión lineal dio un R² de 0,23. Como el índice ahora se calcula con la pregunta de contingencia corregida, la base de comparación se vuelve a calcular en este curso.

## H2 · Nivel de afectación (clasificación)

> **En palabras sencillas:** queremos saber si, con lo que cada entidad contó en la encuesta (cómo quedó su internet, su energía, sus sistemas, su personal), un modelo puede **adivinar qué tan grave fue su afectación** en la escala de 5 niveles.
>
> **Por qué importa:** si el modelo acierta, el MinTIC podría usarlo para **clasificar rápido** a entidades nuevas en una próxima emergencia y atender primero a las más graves. Además, el modelo muestra **qué respuestas pesan más** para que una entidad quede en "Crítico".


- **Qué se espera:** con las respuestas de la encuesta (estado de conectividad, energía, sistemas, infraestructura, personal, etc.) se puede predecir en cuál de los **5 niveles** quedó cada entidad: Sin afectación, Bajo, Moderado, Alto o Crítico.
- **Cómo se prueba:** regresión logística multinomial como base, comparada con árbol, random forest y KNN.
  - División **por grupos** (`grupo_patron`), para que las copias del bloque repetido queden del mismo lado.
  - Métricas: F1-macro, precisión y recall por clase, matriz de confusión 5×5 y kappa ponderado.
  - Resultados **con y sin el bloque repetido**.
- **Cuándo se acepta** (fijado el 1-dic, antes de entrenar): se deben cumplir **las dos** condiciones.
  1. El mejor modelo alcanza un **F1-macro de al menos 0,55** en la prueba.
  2. **Sin el bloque repetido** se mantiene en **al menos 0,50**. Así se comprueba que no acierta solo porque se aprendió las respuestas copiadas.
  - Referencias: adivinar al azar entre 5 niveles da un F1-macro de alrededor de 0,20. Un random forest solo con las respuestas cerradas dio alrededor de 0,56 en datos reales (control de calidad de `MA_00`).
  - *Qué es el F1-macro:* mide qué tan bien acierta el modelo en **cada uno** de los 5 niveles y saca el promedio. Así no lo engaña la clase más grande (Crítico).
- **Comparación con Estadística:** allá el modelo era de 2 clases (F1 de 0,90 en la prueba y de 0,53 fuera de Risaralda). La comparación es descriptiva.

## H3 · Tipos de daño (agrupamiento)

> **En palabras sencillas:** no todas las entidades se dañaron igual. A unas se les cayó el internet, a otras la luz y a otras los equipos. Queremos saber si existen **"familias" de entidades con el mismo tipo de daño**. El modelo las agrupa solo, sin que le digamos cuáles buscar, y nosotros les ponemos nombre.
>
> **Por qué importa:** cada familia necesita **una ayuda distinta**: técnicos de redes, plantas eléctricas o reposición de equipos. Así la ayuda se envía según lo que realmente se dañó.


- **Qué se espera:** las entidades forman **al menos 3 grupos** según **qué se les dañó**: conexión, energía, sistemas o infraestructura. Así se sabría qué tipo de ayuda enviar a cada grupo.
- **Variables que forman los grupos:** `estado_conectividad`, `energia_g`, `estado_sistemas`, `estado_infra`, `n_servicios_afectados`, `n_sistemas_afectados` y `n_infra_afectada`. `personal_afectado` entra como **interruptor**: se prueba con y sin ella.
- **Cómo se prueba:** K-means o K-prototypes y agrupamiento jerárquico. El número de grupos se elige con el método del codo y la silueta. Después cada grupo se describe por departamento, tipo de entidad, IPM, nivel de afectación e índice de vulnerabilidad.
- **Cuándo se acepta:** si salen al menos 3 grupos que se puedan interpretar y la **silueta es mayor que 0,25**.

## H4 · Servicios afectados (regresión)

> **En palabras sencillas:** queremos saber **qué explica que una entidad tuviera más servicios afectados** (correo, página web, sistemas, etc.). La sospecha es que pesa más **cómo quedaron su internet y su energía** que lo pobre que sea su municipio.
>
> **Por qué importa:** si se confirma, la forma más rápida de restablecer los servicios es **recuperar primero la conectividad y la energía**, sin importar el municipio. Complementa la H1: la H1 mira la fragilidad de antes, y la H4 el daño de después.


- **Qué se espera** (redacción ajustada el 1-dic): controlando por departamento y tipo de entidad, **quitar la conectividad o la energía hace perder más R² que quitar el IPM** al explicar el **porcentaje de servicios afectados entre los que la entidad pudo revisar** (`pct_servicios_afectados`).
- **Cómo se prueba:** "importancia por eliminación". Se entrena el modelo completo y luego se quita una variable a la vez (IPM, conectividad, energía), midiendo cuánto baja el R² con validación cruzada repetida. Se reporta también **sin el departamento**, porque el departamento explica el 55 % del IPM y puede "taparlo".
- **Cuándo se acepta:** si la pérdida de R² al quitar la conectividad **o** la energía es mayor que la pérdida al quitar el IPM.
- **Evidencia preliminar** (con el conteo, antes del cambio de objetivo): quitar la conectividad o la energía baja el R² entre 0,03 y 0,05, y quitar el IPM no cambia nada.
- **Cuidado:**
  - Las 7 preguntas *"Estado actual de…"* y los conteos de servicios no pueden ser variables de este modelo.
  - Las entidades "sin conectividad" muchas veces **no pudieron revisar** sus servicios. Por eso el objetivo es el % entre los revisados y no el conteo.

## H5 · Variables transformadas (regresión)

> **En palabras sencillas:** a veces un dato funciona mejor si se presenta de otra forma. Por ejemplo, el IPM en "bajo / medio / alto" en lugar del número exacto, o un conteo "encogido" con logaritmo. Queremos comprobar si **presentar así los datos ayuda a que las regresiones expliquen mejor**.
>
> **Por qué importa:** es lo que pide el docente, y permite mostrar con números **si vale la pena transformar** o si los datos sin transformar ya funcionan igual.


- **Qué se espera:** transformar las variables mejora las dos regresiones frente a usarlas sin transformar.
- **Transformaciones:**
  - Logaritmo en los conteos.
  - IPM por rangos (bajo / medio / alto).
  - Categorías ordenadas convertidas a escala (por aprobar en el análisis exploratorio).
  - Interacciones (por ejemplo, IPM × tipo de entidad).
- **Cómo se prueba:** la misma regresión **con y sin** transformaciones, con **las mismas variables de origen**. Solo cambia la forma de presentarlas (por ejemplo, one-hot frente a escala ordinal, número frente a rangos). Se usa validación cruzada repetida (5 × 10) con las mismas divisiones para las dos versiones.
- **Cuándo se acepta** (fijado el 1-dic): se deben cumplir **las tres** condiciones, para cada objetivo por separado.
  1. El R² promedio sube **al menos 0,05** (decisión del equipo: solo mejoras grandes).
  2. La versión transformada gana en **al menos 8 de cada 10** divisiones de la validación cruzada.
  3. La mejora **se mantiene sin el bloque repetido**.
- **Cuidado:** si la versión transformada tiene **más variables** que la versión sin transformar, la mejora puede venir de la información extra y no de la transformación. Por eso se comparan las mismas variables. (En la evidencia preliminar, agregar variables subía el R² entre 0,04 y 0,16; eso **no** cuenta para la H5.)
- **Escalas ordinales aprobadas:** ver [`references/escalas_ordinales.csv`](../references/escalas_ordinales.csv).

## H6 · Personal TIC y "no se sabe"

> **En palabras sencillas:** muchas preguntas de la encuesta son técnicas, como *"¿cuál es el estado de sus servidores?"* o *"¿las copias de seguridad sirven?"*. Para responderlas, alguien tiene que revisar los equipos y saber qué está mirando. Si la entidad **no tiene personal TIC**, quien llena la encuesta (un funcionario administrativo, un rector) no puede evaluarlo, y lo honesto es responder **"No se ha podido determinar"**. La hipótesis dice que **sin personal técnico, la entidad no puede diagnosticar su propia situación**.
>
> **Ojo:** "no se sabe" **no es una respuesta incorrecta**. Es una respuesta sincera que revela **falta de capacidad para diagnosticar**.
>
> **Por qué importa:**
> 1. Para el MinTIC: a esas entidades no basta con enviarles equipos. Primero necesitan **una visita técnica de diagnóstico**, porque ni siquiera saben qué se les dañó.
> 2. Para el proyecto: sus respuestas son **menos confiables**, y eso puede explicar por qué a los modelos les cuesta acertar con ellas.
>
> **Para la sustentación:** que dos cosas vayan juntas no prueba que una cause la otra. El bloque de Risaralda podría crear la relación, porque son respuestas llenadas en masa. Por eso se prueba **con y sin el bloque**: si la relación se mantiene sin él, la hipótesis queda más firme.


- **Qué se espera:** las entidades **sin personal TIC** tienen un mayor porcentaje de respuestas "No se ha podido determinar" (`pct_no_determinado`). Es decir, no saben cómo quedaron porque no tienen quién lo revise.
- **Cómo se prueba:** comparar `pct_no_determinado` según `personal_suficiente`, con una prueba no paramétrica (Kruskal-Wallis o Mann-Whitney) y gráficas de caja. Con y sin el bloque repetido.
- **Cuándo se acepta:** si las entidades sin personal TIC tienen una mediana mayor y la diferencia es significativa (p < 0,05).
- **Cuidado:** la pregunta de personal no entra en el cálculo del porcentaje.

---

## Pendientes

- [x] Criterio de aceptación de la H2 (F1-macro ≥ 0,55; sin bloque ≥ 0,50)
- [x] Umbral de la H5: R² + 0,05, 8 de cada 10 divisiones y sin bloque
- [x] H4 y H5 confirmadas (consejo de agentes, 1-dic)
- [x] Escalas ordinales: 7 preguntas (consejo de agentes, 1-dic)
