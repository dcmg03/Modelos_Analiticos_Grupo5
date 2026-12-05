# Bitácora de decisiones

Qué se decidió en cada paso del proyecto y por qué. Sirve para preparar la sustentación.

---

## Decisiones generales

### Se rehace todo desde las bases originales
Este curso no reutiliza la base que se trabajó en *Estadística para Analítica de Datos*. Se parte de la encuesta del MinTIC y del IPM del DANE, y cada paso se revisa de nuevo.

### Clasificación con las 5 clases originales
El objetivo de clasificación es el **nivel de afectación con sus 5 clases**, tal como viene en la encuesta: Sin afectación TIC, Bajo, Moderado, Alto y Crítico. No se agrupa en 2 clases, como se hizo en Estadística.
- Métricas previstas: accuracy, F1-macro, precisión y recall por clase, matriz de confusión 5×5 y kappa ponderado.
- La comparación con Estadística (modelo binario) se hará de forma descriptiva.
- **Pendiente:** el criterio de aceptación de la hipótesis de clasificación.

### Agrupamiento: "¿qué tipos de daño hubo?"
Se agrupan las entidades según **qué se les dañó**, no según cuánto.
- **Variables que forman los grupos:** conectividad, energía, estado de los sistemas, estado de la infraestructura, servicios caídos, sistemas afectados e infraestructura afectada.
- **`personal_afectado`:** queda como un interruptor (con / sin) para comparar cómo cambian los grupos.
- **Variables que se usan después para describir los grupos**, sin formarlos: departamento, tipo de entidad, IPM, nivel de afectación e índice de vulnerabilidad.
- **Variables que no entran:**
  - Sede de contingencia, porque pregunta si la entidad **necesita** activar una sede de emergencia en gov.co, no qué se dañó. (Corregido el 1-dic: antes se había descrito como "preparación".)
  - Riesgo de continuidad, porque es una consecuencia del daño.
  - Zonas incomunicadas, porque habla del territorio y no de la entidad.
- El modelo solo asigna un número de grupo. Los nombres de los grupos los pone el equipo.

### Regresión con dos variables objetivo
1. **Índice de vulnerabilidad (0 a 5):** qué tan **frágil** era la entidad antes del sismo.
2. **Porcentaje de servicios afectados entre los revisados (0 a 100):** **cuánto se dañó** la entidad. (Cambiado el 1-dic; antes era el conteo de 0 a 7.) Es la opción A entre las candidatas; se descartaron el daño total y el índice de desconocimiento.

**Regla contra la fuga de información:** las preguntas con las que se calcula cada objetivo **no pueden** entrar como variables de su modelo.
- En el índice de vulnerabilidad quedan fuera energía, fibra, póliza, contingencia y personal suficiente.
- En los servicios caídos quedan fuera las 7 preguntas de "estado actual de…".

### Variables transformadas (lo pide el docente)
Se mostrará **la misma regresión con y sin transformaciones** y se comparará el R² con validación cruzada repetida:
- Logaritmo en los conteos, que tienen valores muy altos en pocas entidades.
- IPM por rangos (bajo / medio / alto).
- Categorías ordenadas convertidas a escala (por ejemplo, conectividad de 0 a 3), sin incluir las que forman cada objetivo.
- Interacciones (por ejemplo, IPM × tipo de entidad).
- También se probarán modelos no lineales (árbol, random forest, Poisson).

### Hipótesis nuevas
- **H4:** los servicios caídos se explican más por la conectividad y la energía que por la pobreza del municipio.
- **H5:** transformar las variables mejora el modelo de regresión frente a no transformarlas.
- **H6:** las entidades sin personal TIC son las que más respondieron "No se ha podido determinar". Sirve para ver si quienes respondieron conocían realmente su situación.

### Variables nuevas que se crearán (paso 6)
Son 6:
- `n_servicios_afectados`, `n_sistemas_afectados` y `n_infra_afectada`.
- `indice_vulnerabilidad`.
- `tipo_entidad_g`, que agrupa el tipo de entidad de 7 a 4 categorías.
- `energia_g`, con 2 categorías.

El `ipm` llega al cruzar con el DANE. No se crea `alto_critico` (versión de 2 clases), ni una columna de partición al inicio.

### Cómo se evaluarán los modelos
- División al azar en **70/30 u 80/20** (pendiente), estratificada por las 5 clases y con semilla fija.
- **Validación cruzada repetida**: se divide muchas veces al azar y se mira el promedio y el rango. Sirve para elegir el mejor modelo.
- La imputación de vacíos se hace **después de dividir**, para no filtrar información de la prueba.

---

## Paso 2 · Entidades sintéticas (`MA_00`)

**Por qué:** con 409 entidades los modelos aprenden poco. Se agregan 600 entidades ficticias, solo para el ejercicio académico.

**Cómo se integran:**
- Se agregan **a la encuesta sin limpiar**, como filas nuevas, y desde ahí se tratan como reales.
- La base del IPM no se toca, porque es por municipio. Cada sintética queda en un municipio real.

**Técnica: CART secuencial (synthpop).** Las respuestas se fabrican pregunta por pregunta, siguiendo el orden del formulario. Para cada pregunta, un árbol de decisión aprende de las respuestas anteriores, y cada sintética toma la respuesta de una entidad real que respondió parecido.
- Se eligió porque es la que usan las oficinas de estadística con encuestas, y en comparaciones recientes fue la de mejor desempeño.
- Se descartaron:
  - El remuestreo, porque produce copias exactas.
  - Las redes neuronales (CTGAN, TVAE), porque necesitan muchos más datos.
  - Llenar con la mediana, porque eso es imputar, no generar.

**Decisiones del equipo:**
- **Texto libre:** se copia de una entidad real con la misma respuesta en la pregunta de la que depende.
- **Risaralda:** se respeta su proporción real (41,6 %), incluido el bloque de respuestas repetidas. La limpieza tendrá que detectarlo, como en la vida real.
- **Protección:** se descartan las sintéticas que copian exactamente a una entidad real única, y los nombres no se repiten dentro de un mismo municipio.

**Control de calidad** (antes de mezclar; no es la evaluación del modelo):
- **Proporciones:** la diferencia promedio entre reales y sintéticas es de 0,03, donde 0 significa idénticas.
- **Entrenar con sintéticas y probar con reales:** se repitió 10 veces, probando siempre con un 30 % de entidades reales que nunca se usó para fabricar.

| Entrenado con | F1-macro |
|---|---|
| Solo reales | 0,564 |
| Solo sintéticas | 0,566 |
| Reales + sintéticas | 0,571 |

→ Las sintéticas capturan los patrones reales sin inflar los resultados.

**Riesgo a declarar:** una sintética se parece a las entidades reales de las que salió. Al dividir al azar, puede quedar una real en prueba y su "hija" en entrenamiento. Por eso, al final se revisarán los resultados **solo con las entidades reales** de la prueba, usando `data/control/lista_oculta_sinteticos.csv`.

---

## Paso 3 · Reconocimiento (`MA_01`)

Se revisó la encuesta ampliada (1.009 × 61) sin cambiar nada. Problemas encontrados:

| # | Problema | Qué se encontró |
|---|---|---|
| 1 | Columnas sin información | `correo`, `nombre`, `autoriza_datos` e `incidentes_ciber` tienen un solo valor o están vacías |
| 2 | Datos del formulario | `id` y horas guardadas como texto. La duración va de 0 minutos a 87 horas |
| 3 | Entidades que respondieron dos veces | 7 entidades en 14 filas, con el nombre escrito distinto |
| 4 | Bloque con respuestas idénticas | 197 filas, todas de Risaralda, todas "Crítico" |
| 5 | Vacíos disfrazados | "No se ha podido determinar" y similares en 24 de 29 preguntas, hasta el 63 %. En Risaralda son el 61 %; en los demás departamentos, alrededor del 17 % |
| 6 | Vacíos reales | Casi todos en texto libre condicional (es normal). En preguntas cerradas, máximo 5 filas |
| 7 | Preguntas de varias opciones | La misma combinación escrita en distinto orden |
| 8 | Escritura inconsistente | "Si." sin tilde, dobles espacios, categorías con texto largo |
| 9 | Nombres de entidades | Mezcla de mayúsculas, tipo título y sin tildes |
| 10 | Nombres de columnas | Son las preguntas completas |
| 11 | Objetivo desbalanceado | Crítico 38,6 % frente a 12,8 % de Alto y de Sin afectación |

---

## Paso 4 · Limpieza (`MA_02`)

Sigue la sección 2 del notebook trabajado en clase ("limpieza antes de separar el dataset"), adaptada a la encuesta. Solo se hace lo que **no aprende de los datos**. La imputación va después de dividir.

| Qué se hizo | Por qué | Resultado |
|---|---|---|
| Renombrar las columnas con nombres cortos | Las preguntas completas son ilegibles en el código | 61 nombres cortos (`references/`) |
| Normalizar textos: espacios, "Si." → "Sí.", "No sabe." → "No se ha podido determinar.", nivel de afectación acortado, opciones de varias respuestas ordenadas | Para que lo que es igual se reconozca como igual antes de buscar duplicados | Ej.: `sistemas_afectados` pasa de 92 a 78 combinaciones |
| Duplicados exactos | Celda del notebook de clase | 0 |
| Entidades que respondieron dos veces | Nombre normalizado + municipio. Las respuestas difieren, así que se conserva **la más reciente** | 7 entidades: 1.009 → **1.002 filas** |
| Eliminar `correo`, `nombre`, `autoriza_datos` e `incidentes_ciber` | Una sola clase o vacías | −4 columnas |
| Eliminar las 17 columnas de texto libre | No entran a los modelos. Siguen guardadas en la encuesta ampliada | −17 columnas |
| Horas → `fecha_respuesta` y `duracion_min` | Para describir el llenado. **No son variables del modelo** | |
| "No se ha podido determinar" | **Se deja como una categoría más** (decisión del equipo). Es la base de la H6 | Se conserva; llega al 63 % en algunas preguntas |
| Varias opciones → una columna sí/no por opción | Para que el modelo use cada opción por separado | 5 preguntas → 45 columnas |
| Marcar el bloque repetido: `bloque_repetido` y `grupo_patron` | No se borra. Al dividir, cada plantilla queda junta (división por grupos) y se reportan resultados con y sin el bloque. **No son variables del modelo** | **221 filas, 31 plantillas**, todas de Risaralda y todas "Crítico" |
| Pasar a tipo categoría | Celda del notebook de clase. Ahorra memoria | 98 % menos memoria por columna |

**Nota sobre el bloque.** En el reconocimiento eran 197 filas; después de normalizar son **221**. Las 24 de más ya tenían las mismas respuestas, pero escritas en distinto orden. Risaralda tiene 415 entidades: 221 en el bloque y 194 que responden normal.

**Vacíos que quedan:** 93 celdas (0,11 %), en preguntas cerradas. Se imputan en el paso 9, después de dividir.

**Resultado:** `data/interim/encuesta_limpia.csv`, con **1.002 filas × 82 columnas**. Diccionario en `references/diccionario_encuesta_limpia.csv`.

---

## Paso 5 · Cruce con el IPM (`MA_03`)

A cada entidad se le agregó el IPM de su municipio (DANE, Censo 2018). El cruce se hizo por **código del departamento + nombre del municipio normalizado** (sin tildes y en mayúsculas).

| Caso | Qué se hizo | Por qué |
|---|---|---|
| 999 entidades | Cruzaron directo | El nombre coincide con el del DANE |
| Santiago de Cali (13) | Equivalencia con "CALI" | Es el mismo municipio escrito distinto |
| Nuevo Belén de Bajirá (3: 1 real y 2 sintéticas) | Se les asignó el **IPM de Riosucio (70,9)** y se marcan con `ipm_asignado = 1` | El municipio se creó en 2023 **separándolo de Riosucio** (Ordenanza 180 de 2023 de la Asamblea del Chocó, aprobada por referendo el 26-nov-2023). En el censo de 2018 esa población se contó dentro de Riosucio. Se prefirió esto a borrarlas (se perdería una entidad real) o a usar la mediana del Chocó (sería un promedio de otros municipios) |

**IPM mediano por departamento:** Chocó 66,8 · Risaralda 36,5 · Caldas 29,3 · Valle 24,6 · Quindío 19,9.

**Resultado:** `data/interim/encuesta_ipm.csv`, con **1.002 filas × 85 columnas** y ninguna entidad sin IPM. `ipm` sí es variable del modelo; `cod_mpio` e `ipm_asignado` no.

---

## Paso 6 · Variables nuevas (`MA_04`)

Ninguna variable "aprende" de los datos: cada una se calcula entidad por entidad con una regla fija. Por eso se crean antes de dividir.

| Variable | Sale de | Regla | Resultado |
|---|---|---|---|
| `tipo_entidad_g` | Tipo de entidad (7) | IE, Alcaldía, Hospital-ESE y **Otra** (gobernación + institutos + otro) | 631 / 201 / 65 / 105 |
| `energia_g` | *¿Suministro estable de energía?* | Normal / Inestable o sin energía | 755 / 247 |
| `n_sistemas_afectados` (0-8) | *¿Qué sistemas están afectados?* | Opciones marcadas, sin "Otros" | 3 vacíos |
| `n_infra_afectada` (0-13) | *¿Qué infraestructura TIC resultó afectada?* | Opciones marcadas, sin "Otra" | 3 vacíos |
| `n_servicios_afectados` (0-7) | Las 7 *"Estado actual de…"* | "Fuera de servicio" + "Operativo con afectaciones" | 603 en 0, 35 en 7; 2 vacíos |
| `indice_vulnerabilidad` (0-5) | 5 preguntas | 1 punto por fragilidad **confirmada** ("no se ha podido determinar" no suma) | Mayoría en 2 (487); 1 vacío |
| `pct_no_determinado` (0-100) | 26 preguntas de una opción (sin la de personal) | % de respuestas "no se sabe" | Mediana 26,9 %; de 0 a 88,5 % |

**Por qué "servicios afectados" y no "caídos":** si solo se contara "Fuera de servicio", 904 de 1.002 entidades (90 %) quedarían en 0, y el objetivo de regresión casi no tendría variación.

**Componentes del índice** (entidades que suman cada punto):

| Punto | Entidades |
|---|---|
| Energía inestable | 247 |
| Sin fibra | 590 |
| Sin póliza ("No.") | 250 |
| Sin mecanismos de contingencia ("No existen.") | 271 |
| Sin personal TIC suficiente | 629 |

**Corrección (1-dic).** El punto de contingencia sale de `mecanismos_contingencia` (*"¿cuenta con mecanismos de contingencia o recuperación… y pudieron activarse?"*). No sale de `sede_contingencia`, que pregunta si la entidad **requiere** activar una sede de emergencia en gov.co.

**Regla contra la fuga de información:**
- En el modelo del índice no entran `energia_estable`, `energia_g`, `tipo_conexion__*`, `poliza_seguro`, `mecanismos_contingencia` ni `personal_suficiente`.
- En el modelo de servicios afectados no entran las 7 `est_*`.

**Resultado:** `data/processed/base_modelos.csv`, la **base final para los modelos**, con **1.002 filas × 92 columnas** y 102 celdas vacías que se rellenan después de dividir. En `references/diccionario_base_modelos.csv` está el rol de cada columna.

---

## Consejo de agentes · decisiones pendientes (1-dic)

Se usó el plugin *agentic-council* con tres perspectivas: **Alchemist** (ciencia de datos), **Skeptic** (riesgos) y **Strategist** (alcance). Antes se midió la evidencia con los datos, y cada agente la revisó por separado. Lo que dependía de los datos lo decidió el consejo; lo que dependía de criterio, el equipo.

| Tema | Decisión | Quién | Evidencia |
|---|---|---|---|
| División entrenamiento/prueba | **80/20**, por grupos (`grupo_patron`) y estratificada por las 5 clases | Consejo (unánime) | 40 divisiones: F1-macro 0,708 (DE 0,034) con 80/20 frente a 0,695 (DE 0,029) con 70/30. La diferencia es menor que la variación entre divisiones, y 80/20 entrena con más datos. Con 80/20 la clase más pequeña tiene unas 25 entidades en prueba. Se reporta junto con la validación cruzada repetida |
| Umbral de la H5 | R² **+0,05**, gana en **8 de cada 10** divisiones, se mantiene **sin el bloque**, y se comparan **las mismas variables** | Valor 0,05: equipo. Reglas: consejo | El error estándar del R² es 0,006-0,007. El consejo detectó que comparar "agregar variables" con "transformarlas" habría sido un error |
| H4 | Confirmada, con redacción ajustada (importancia por eliminación; también sin departamento) | Consejo | Quitar la conectividad o la energía baja el R² entre 0,03 y 0,05; quitar el IPM, cerca de 0. El departamento explica el 55 % del IPM |
| Objetivo 2 de la regresión | **`pct_servicios_afectados`**: % de los servicios revisados que quedó afectado | Equipo | El conteo trataba "no se ha podido determinar" como "no afectado": 686 entidades tienen al menos un servicio así, y 425 tienen 4 o más. Quedan 987 entidades con dato; 13 no revisaron ningún servicio y 2 tienen respuestas vacías |
| Escalas ordinales | 7 preguntas: conectividad, energía, personal afectado, riesgo de continuidad, daños estructurales, estado de la infraestructura y servicio esencial (ver `references/escalas_ordinales.csv`) | Consejo | En todas, el nivel de afectación sube de forma pareja con el orden (revisado sin el bloque) |
| "No se ha podido determinar" en las escalas | **Fuera de la escala**, como indicador aparte ("no sabe"). En la ordinal queda vacía y se imputa dentro de cada pliegue | Consejo | Esas respuestas tienen un nivel alto pero pocos servicios afectados: es falta de información, no un grado de daño |
| Sin escala | `estado_sistemas` (orden ambiguo entre "Aislado", "Parcial" y "En recuperación") y `copias_seguridad` (el nivel no sube de forma pareja). Van en one-hot | Consejo | |

**Limitaciones que se declararán:**
- Las sintéticas "hijas" de una real pueden quedar en entrenamiento mientras su "madre" queda en prueba. Por eso al final se calcula también el resultado solo con reales, usando la lista oculta.
- Las escalas suponen distancias iguales entre niveles.
- El IPM está mezclado con el departamento.

---

## Paso 7 · Análisis exploratorio (`MA_05`)

Es **descriptivo**: no escoge variables. La selección se hará dentro de cada modelo y solo con el entrenamiento. Todo se calculó con y sin el bloque. Las gráficas están en `reports/figures/eda_*.png`.

**Bloque ampliado (1-dic):** el bloque son las copias exactas (221) más las casi copias, que difieren en 3 respuestas o menos (98). En total son **319 entidades**, todas de Risaralda. "Sin bloque" = las otras 683.

| # | Hallazgo | Qué significa para los modelos |
|---|---|---|
| 1 | **El bloque infla "Crítico"**: es el 38 % de las entidades con el bloque y **solo el 10 % sin él**. Sin el bloque, "Crítico" pasa a ser la clase **más pequeña** (71 entidades); las demás van del 18 % al 33 % | Clasificación: usar pesos por clase y F1-macro. En el resultado "sin bloque", el F1 de "Crítico" se apoya en pocas entidades. Hay que decirlo |
| 2 | Sin el bloque, las variables más relacionadas con el nivel son el **riesgo de continuidad** (V = 0,47), la **energía** (0,38), el estado de los sistemas (0,38), los sistemas e infraestructura afectados (ρ = 0,38), los daños estructurales (0,37) y la **conectividad** (0,35) | Buenas candidatas para la clasificación. `SelectKBest` decidirá dentro del modelo |
| 3 | **El % de "no se sabe" se relaciona fuerte con el nivel con el bloque** (ρ = 0,71), pero mucho menos sin él (0,29). Buena parte de esa relación la ponía el bloque | Útil, pero no hay que exagerar su peso. Reportarlo con y sin bloque |
| 4 | **¿Colegio o Risaralda?** Es sobre todo **Risaralda**. Los colegios tienen más "Crítico" que las demás entidades en Caldas (13 % frente a 3 %) y Chocó (12 % frente a 2 %), pero no en Valle (6 % frente a 13 %) ni en Quindío (0 % en ambos). En Risaralda, aun sin el bloque, la diferencia es grande: 54 % frente a 5 % | El departamento y el tipo de entidad se mezclan. No atribuir todo a "ser colegio" |
| 5 | **Casi copias:** 98 entidades de Risaralda (96 colegios, 93 de ellas "Crítico") difieren en 3 respuestas o menos de una plantilla del bloque. Una entidad normal difiere en unas 27. Se sumaron al bloque y a su grupo (`grupo_patron`). Quedan 56 colegios de Risaralda fuera del bloque: siguen siendo muy afectados (54 % "Crítico"), pero ya no son copias | Al dividir por grupos, las casi copias quedan del mismo lado que su plantilla. Se evita que el modelo "se aprenda la respuesta" |
| 6 | **Índice de vulnerabilidad:** ninguna variable candidata tiene una relación fuerte. La mayor es la conectividad (ρ = 0,28 sin bloque); el IPM, 0,11 | Anticipa un **R² bajo** en la regresión 1, como en Estadística (0,23). Sería un hallazgo: la fragilidad no se explica bien con lo que trae la encuesta |
| 7 | **% de servicios afectados (sin bloque):** se relaciona con la infraestructura afectada (ρ = 0,36), los sistemas afectados (0,34), el riesgo de continuidad (0,30), la conectividad (0,27) y la energía (0,26). El IPM no tiene ninguna relación (0,00). El 59 % de las entidades tiene 0 % | La H4 va bien encaminada. Con tantos ceros, conviene probar modelos no lineales (árbol, random forest) |
| 8 | **H4 (primera mirada):** quitar la conectividad hace perder 0,041 de R² y quitar la energía 0,031; quitar el IPM, 0,000. Sin departamento: 0,052, 0,060 y 0,001 | Se confirma la dirección de la H4. La prueba formal se hace con el entrenamiento |
| 9 | **Variables que dicen casi lo mismo** (ρ ≥ 0,6): daños estructurales con riesgo de continuidad (0,74), personal afectado con % de "no se sabe" (0,71), conectividad con riesgo de continuidad (0,68). `energia_estable` y `energia_g` son la misma información | En la regresión lineal no meter juntas las que dicen lo mismo, o usar regularización. Usar **solo una** versión de la energía |
| 10 | **Daños para el agrupamiento:** ninguna pareja supera 0,6. Sin bloque, la más alta es sistemas afectados con infraestructura afectada (0,39). Las opciones de infraestructura se marcan casi independientes | Buena señal para la H3: cada daño aporta algo distinto y pueden salir grupos diferenciados |
| 11 | **H6 (primera mirada):** el % de "no se sabe" es mayor sin personal TIC. Con bloque, la mediana es 73 % frente a 15 % (insuficiente o parcial) y 12 % (suficiente). **Sin bloque se mantiene**: 23 % frente a 15 % y 12 % (Kruskal-Wallis p ≈ 10⁻¹⁶) | La H6 va bien encaminada y no depende del bloque, aunque la diferencia es menor sin él |
| 12 | **Las 7 escalas ordinales funcionan:** en todas, el nivel promedio sube con el código (revisado sin bloque) | Se pueden usar en las variables transformadas (H5) |


---

## Decisión: ampliar el bloque a las casi copias (1-dic)

El análisis exploratorio encontró colegios de Risaralda **casi idénticos** al bloque. Por ejemplo, la *IE Sagrada Familia – Sede Valentín Garcés (Apía)* responde igual que una plantilla en 72 de 73 respuestas. El equipo decidió **ampliar la marca**, y se implementó en `MA_02` (sección 2.7b):
- Se comparan 72 respuestas cerradas, **sin** el nivel de afectación.
- Si una entidad difiere en **3 o menos** de alguna plantilla del bloque, es "casi copia": `tipo_bloque = casi`, `bloque_repetido = 1`, y queda en el mismo `grupo_patron` que la plantilla.
- **Resultado:** 98 casi copias, todas de Risaralda (96 colegios; 93 "Crítico"). El bloque pasa de 221 a **319 entidades**. Una entidad normal difiere de las plantillas en unas 27 respuestas.
- **Por qué:** para que el resultado "sin bloque" quede limpio y para que, al dividir por grupos, las casi copias queden del mismo lado que su plantilla.
- Se volvieron a correr `MA_02` a `MA_05`. La base final ahora tiene la columna `tipo_bloque`.


## Pasos 8 y 9 · División y receta del pipeline (`MA_06`)

**División (una sola vez, para los tres modelos supervisados):**
- 80 % entrenamiento (801) / 20 % prueba (201) con `StratifiedGroupKFold` (5 partes, se toma una), semilla 2026.
- **Por grupos:** las copias del bloque (mismo `grupo_patron`) quedan del mismo lado. Las entidades fuera del bloque son su propio grupo. Resultado: 714 grupos, ninguno partido.
- **Estratificada:** las 5 clases quedan con la misma proporción en los dos lados (Crítico 38,5 % / 38,3 %). El bloque es el 31,8 % en ambos.
- Prueba sin bloque: 137 entidades, de ellas **13 Crítico**. Con ellas se mide la 2.ª condición de la H2; son pocas, así que ese resultado se lee con cuidado.
- Se guardó en `data/processed/particion.csv` (id + particion). El agrupamiento no usa esta división.

**Validación cruzada repetida (solo dentro del entrenamiento):**
- 5 pliegues × 10 repeticiones = 50 rondas, por grupos. En clasificación, `StratifiedGroupKFold`; en regresión, `GroupKFold(shuffle=True)`. Cada entidad evalúa 10 veces; ningún grupo se parte.
- La prueba se usa una sola vez, al final, con el modelo ya escogido.

**Variables por modelo (`src/preparacion.py`):**
- Fuera siempre: identificación/control, `municipio` (108 categorías, se usa departamento + IPM), `tipo_entidad` (se usa la agrupada), `energia_g` (misma pregunta que `energia_estable`), `n_servicios_afectados` y `n_servicios_evaluados`, y los otros objetivos.
- Índice: sin sus 5 componentes ni ningún tipo de conexión (como se decidió en `MA_04`). Servicios: sin las 7 preguntas de servicios, `servicio_esencial_afectado` y `pct_no_determinado` (cuenta también esas 7 preguntas).
- Resultado: clasificación 78 variables, índice 67, servicios 69.

**Receta del pipeline (igual a la sección 4 del notebook de clase):**
- Numéricas: mediana + `StandardScaler`. Categóricas: más frecuente + `OneHotEncoder`.
- **Versión transformada:** las 7 preguntas ordinales pasan a su escala (0, 1, 2…); "no se ha podido determinar" queda vacío y `SimpleImputer(add_indicator=True)` agrega una columna que lo marca. Mismas variables que la versión original (regla de la H5).
- Comprobación de fuga: el escalador aprendió la media del IPM del entrenamiento (35,40), no la de toda la base (35,28).

## Modelos que se van a comparar (2-dic)

Cada tarea tiene un modelo de referencia ("tonto") que hay que superar. Todos se comparan con la misma validación cruzada repetida (5 × 10, por grupos) de `MA_06`; la prueba se usa una sola vez con el ganador.

| Tarea | Referencia | Modelos | Nota principal |
|---|---|---|---|
| Clasificación (5 niveles) | `DummyClassifier` (clase más frecuente) | Regresión logística multinomial (`class_weight="balanced"`), árbol de decisión, Random Forest (`class_weight="balanced"`) | F1-macro (H2) y kappa ponderado |
| Regresión (índice y % de servicios; versión original y transformada) | `DummyRegressor` (media) | Regresión lineal con regularización (Ridge, por la multicolinealidad del EDA), árbol de decisión, Random Forest | R² y MAE (H1, H4, H5) |
| Agrupamiento (tipos de daño) | — | K-means y jerárquico de Ward (dendrograma para escoger el número de grupos) | Silueta > 0,25 y estabilidad al repetir (H3) |

La regresión lineal y el árbol de decisión son los del notebook de clase.

## Paso 10a · Clasificación (`MA_07`) — H2 aceptada

**Búsqueda de parámetros** (cada combinación por los mismos 50 simulacros, versión transformada, `class_weight="balanced"`):
- Regresión logística: `C = 0,1` (F1-macro 0,655).
- Árbol de decisión: profundidad 8, mínimo 1 por hoja (0,612).
- Random Forest: 200 árboles, profundidad 10, mínimo 1 por hoja, 30 % de las variables por pregunta (0,708).

**Comparación en los 50 simulacros (F1-macro promedio):** Random Forest original 0,712 ± 0,029 · Random Forest transformada 0,708 · logística transformada 0,655 · árbol transformada 0,612 · referencia 0,111. El Random Forest le gana a la logística en 47 de 50 simulacros. Original y transformada quedan prácticamente iguales.

**Examen final (una sola vez, Random Forest original):**
- F1-macro prueba **0,661** (meta ≥ 0,55) · sin bloque **0,583** (meta ≥ 0,50, 137 entidades) → **H2 aceptada**.
- Kappa ponderado 0,880; exactitud 0,721.
- Por clase: Crítico 0,95, Sin afectación 0,78, Alto 0,62, Moderado 0,54, Bajo 0,42.
- Limitación: fuera del bloque encuentra 5 de 13 "Crítico" (recall 0,38; precisión 1,00).

**Variables que más pesan (permutación en la prueba):** riesgo para la continuidad (caída de 0,122), estado de los sistemas de información, energía estable, requiere ColCERT, departamento.

Modelo guardado en `models/clasificacion_ganador.joblib`; simulacros en `reports/clasificacion_simulacros.csv`; figuras `reports/figures/clf_01` a `clf_04`.

## Paso 10b · Regresión (`MA_08`) — H1 no aceptada, H4 aceptada con efecto débil, H5 no aceptada

**Se agregó una tercera versión de variables** en `src/preparacion.py`: `transformada_completa` = escala ordinal + logaritmo en `n_sistemas_afectados` y `n_infra_afectada` + IPM por rangos (3 grupos con cortes aprendidos del entrenamiento). Las interacciones quedaron fuera porque agregan columnas y la regla de la H5 es comparar las mismas variables.

**Objetivo 1 · índice de vulnerabilidad** (67 variables; búsqueda de parámetros con 50 simulacros): Random Forest transformada_completa R² 0,319 (original 0,317) · Ridge 0,284 (alpha 30) · Poisson 0,263 · árbol 0,186 · referencia −0,007.
- **H1** (solo ipm + departamento + tipo): Ridge 0,244 · Poisson 0,247 · Random Forest 0,224 · árbol 0,212. Ninguno supera a la lineal por +0,05 → **no se acepta**. Como la H1 no definía "claramente", se usó la regla de la H5 (+0,05 y 8 de 10 repeticiones). Importancia por eliminación: quitar IPM pierde 0,001; tipo de entidad 0,159; departamento 0,131.

**Objetivo 2 · % de servicios afectados** (69 variables): Random Forest transformada_completa R² 0,482 (original 0,477) · Ridge 0,448 (alpha 100) · árbol 0,281 · referencia −0,020.
- **H4** (Random Forest, 50 simulacros): con departamento, quitar conectividad pierde 0,0032, energía −0,0006, IPM −0,0061; sin departamento, 0,0068 / 0,0047 / 0,0010. El criterio ("conectividad o energía > IPM") se cumple, pero con diferencias muy pequeñas → **se acepta con efecto débil**.

**H5:** mayor diferencia entre la versión transformada y la original: +0,005 (servicios, Random Forest, transformada_completa; 8 de 10 repeticiones). En los demás casos entre −0,023 y +0,004. No se llega a +0,05 en ningún modelo de ningún objetivo → **no se acepta**.

**Examen final (una vez, Random Forest transformada_completa en ambos):**
- Índice: R² 0,258 · sin bloque 0,262 · MAE 0,60 (referencia 0,65).
- Servicios: R² 0,426 · sin bloque 0,332 (136 entidades) · MAE 15,1 puntos (referencia 24,5).

**Lo que más pesa (permutación en la prueba):** índice → tipo de entidad (0,199), departamento (0,059), % de "no se sabe" (0,042). Servicios → personal afectado (0,069), conectividad (0,034), departamento (0,032).

Modelos en `models/regresion_*_ganador.joblib`; simulacros en `reports/regresion_simulacros.csv`; figuras `reports/figures/reg_01` a `reg_06`.

## Paso 10c · Agrupamiento (`MA_09`) — H3 aceptada con reservas

**Datos:** las 1.002 entidades (agrupar no usa entrenamiento y prueba). Variables: `estado_conectividad`, `energia_g`, `estado_sistemas`, `estado_infra`, `n_servicios_afectados`, `n_sistemas_afectados`, `n_infra_afectada`, más `personal_afectado` como interruptor. "No se ha podido determinar" y "Pendiente de evaluación" se dejaron como categoría propia (son la respuesta del 50 %).

**Número de grupos (regla fijada antes de mirar):** entre 3 y 8, el menor cuya silueta de K-means queda a menos de 0,01 de la mejor → **5 grupos** con y sin `personal_afectado`.

**Resultados:** silueta K-means 0,278 (Ward 0,248) con `personal_afectado`; 0,255 (Ward 0,186) sin ella. Estabilidad (5 grupos, con interruptor): ARI 0,79 entre 30 semillas y 0,96 con submuestras del 80 %. K-means vs Ward: ARI 0,75.

**Grupos:** 1 (373) no pudo evaluar nada — es el bloque de Risaralda (96 % Risaralda, 86 % copias, 92 % Crítico); 2 (368) daño leve; 3 (107) servicios afectados + energía inestable; 4 (68) sistemas de información afectados; 5 (86) infraestructura física afectada.

**Reserva:** sin el bloque (683 entidades) la silueta cae a 0,13 (0,22–0,23 con 3 o 4 grupos). Los cuatro tipos de daño se solapan; el 0,278 depende del grupo 1. El IPM mediano de los grupos 2 a 5 está entre 27 y 32: los grupos no se explican por pobreza.

Salidas: `reports/agrupamiento_asignacion.csv`, `reports/figures/agr_01` a `agr_03`.

## Paso 11 · H6 y revisión final con entidades reales (`MA_10`)

**H6 aceptada.** Mediana de `pct_no_determinado` sin personal TIC contra insuficiente/parcial y suficiente: todas 73,1 / 15,4 / 11,5; sin bloque 23,1 / 15,4 / 11,5; solo reales 73,1 / 11,5 / 7,7; reales sin bloque 19,2 / 11,5 / 7,7. p < 0,001 en las cuatro (Kruskal-Wallis y Mann-Whitney). Tamaño del efecto (delta de Cliff) 0,76 con todas y 0,33–0,39 sin bloque: el bloque exagera la relación, pero sin él sigue.

**Revisión final** (lista oculta `data/control`, usada por primera vez): 402 reales, 600 sintéticas; la prueba tiene 82 reales (59 sin bloque).
- Clasificación F1-macro con solo reales: 0,571 (IC 95 % 0,46–0,67); sin bloque 0,486 (59); kappa 0,816; por clase Crítico 0,93, Sin afectación 0,67, Alto 0,59, Moderado 0,38, Bajo 0,30. Reentrenado solo con reales 0,505; referencia 0,105. → H2 se mantiene con reservas (meta 0,55 y 0,50).
- Índice R² 0,326 (IC 0,15–0,45); reentrenado 0,288. Servicios R² 0,427 (IC 0,18–0,57), MAE 14,7 (ref. 24,0); reentrenado 0,357.
- Agrupamiento: silueta solo reales 0,285 (todas 0,278); sin bloque 0,123; reagrupando solo reales k=3/4/5: 0,282/0,281/0,285. Las sintéticas se reparten parecido en los 5 grupos.
- Conclusión: las sintéticas no inflaron la prueba de regresión ni el agrupamiento; en clasificación el resultado baja con solo reales pero sigue sobre la meta de la H2 por poco.

Figura `reports/figures/h6_01_personal_no_se_sabe.png`.

## Paso 12 · Revisión de calidad, selección de variables y costo (`MA_11`)

Se pidió en clase justificar cuatro decisiones. No se cambió ningún modelo final; las pruebas usan las 801 entidades de entrenamiento y los mismos 50 simulacros.

**Faltantes.** Regla del docente: menos de 20 % media o mediana, 20 a 40 % MICE, más de 40 % evaluar eliminar. Ninguna columna que entra a un modelo pasa de 0,5 % de vacíos (35 columnas con algún vacío, máximo 1,5 % en `pct_servicios_afectados`, que es objetivo). La única con más de 40 % es `tipo_bloque` (68 %), que es una marca de control y no entra a modelos. "No se sabe" y "Pendiente" son respuestas, no vacíos, y se conservan como categoría (base de la H6). `estado_infra` (51 % "Pendiente") se probó con y sin: F1-macro 0,712 contra 0,711. MICE contra mediana: 0,712 contra 0,712 y 1,5 veces más lento. **Se mantiene la mediana.**

**Atípicos.** IQR marca 10,6 % en `ipm`, 10,7 % en `n_sistemas_afectados`, 12,7 % en `n_infra_afectada` y 0 % en `pct_no_determinado`; con puntaje Z, de 0 a 2,3 %. Los IPM altos son 15 municipios del Chocó; los conteos altos son entidades muy golpeadas (solo 13 % en Crítico). `duracion_min` tiene valores imposibles (2 con más de 24 horas, 3 con 0 minutos) pero no entra a ningún modelo. Recortar con IQR: logística 0,655 a 0,656; Random Forest 0,712 a 0,712. **No se tratan.**

**Selección de variables.** `SelectKBest` empeora: Random Forest de clasificación 0,472 con 10 variables, 0,540 con 20, 0,640 con 40, 0,699 con 80 y 0,712 con las 159; servicios afectados R² 0,296 con 10, 0,344 con 20, 0,403 con 40 y 0,470 con las 126. La regla de correlación de 0,35 deja 10 variables, casi todas huellas del bloque de Risaralda; fuera del bloque, ninguna llega a 0,35. **Se mantienen todas las preguntas sin fuga y la importancia por permutación.**

**Costo** (clasificación): logística 0,07 s, 27 KB, F1-macro 0,655; árbol 0,04 s, 39 KB, 0,612; Random Forest 0,55 s, 4.679 KB, 0,712. El Random Forest es 8,4 veces más lento y 170 veces más pesado que la logística y rinde 0,057 más (gana en 47 de 50 rondas). Servicios afectados: Ridge 0,03 s, 20 KB, R² 0,448; Random Forest 0,31 s, 2.542 KB, 0,482. **Se mantiene el Random Forest; con límites de cómputo, la logística o Ridge.**

Salidas: `reports/atipicos_resumen.csv`, `reports/costo_modelos.csv`, `reports/seleccion_variables_*.csv`, figuras `atip_01` y `costo_01`. En `src/preparacion.py` se agregó `RecortarAtipicos`, usado solo en esta prueba de sensibilidad.

## Paso 13 · Rediseño de la aplicación para la sustentación (5-dic)

La aplicación se rehízo para seguir el orden de la sustentación (10 pantallas) y con el mínimo de texto: palabras clave, tarjetas (qué predice, variables, modelos con el mejor resaltado), la meta escrita antes de entrenar y el veredicto arriba a la derecha. El resultado y el significado de cada cifra se explican de viva voz, no en pantalla.

- **Veredicto de la H3:** pasa de «con reservas» a «se cumplió, poco firme» (silueta 0,278 contra 0,13 sin el bloque de Risaralda). La regla no cambió.
- **H5:** nueva figura `reg_07_h5_lineas.png` (Random Forest, original contra transformada, 10 repeticiones), generada en `MA_08` desde `reports/regresion_simulacros.csv`. La anterior repetía la forma de la H1.
- **Simulador:** tres modos (regresión, clasificación y agrupamiento). Muestra el IPM del municipio elegido. Con las demás respuestas fijas, mover el municipio dentro del mismo departamento cambia poco la estimación (Risaralda, de Dosquebradas con 13,7 a Pueblo Rico con 70,5: índice de 1,38 a 1,51); cambiar el departamento o el estado de la entidad la cambia más. Los centros de K-means se guardan en `models/agrupamiento_centros.json`.
- **Conclusiones y trabajo futuro:** el trabajo futuro queda en tres pasos: repetir H1, H4 y H5 con un IPM municipal actualizado (el actual es de 2018), investigar cómo conseguir más datos reales y confirmar el bloque de Risaralda con el MinTIC.
- Figuras nuevas para la aplicación: `agr_04_pca_grande`, `agr_05_perfil_grande`, `atip_02_boxplots_grande`, `costo_02_modelos_grande`.
