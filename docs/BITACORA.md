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
  - Sede de contingencia, porque es preparación y no daño.
  - Riesgo de continuidad, porque es una consecuencia del daño.
  - Zonas incomunicadas, porque habla del territorio y no de la entidad.
- El modelo solo asigna un número de grupo. Los nombres de los grupos los pone el equipo.

### Regresión con dos variables objetivo
1. **Índice de vulnerabilidad (0 a 5):** qué tan **frágil** era la entidad antes del sismo.
2. **Servicios caídos (0 a 7):** **cuánto se dañó** la entidad. Es la opción A entre las candidatas; se descartaron el daño total y el índice de desconocimiento.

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
- `n_servicios_caidos`, `n_sistemas_afectados` y `n_infra_afectada`.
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

## Paso 4 · Limpieza (en preparación)

**Plantilla:** se usa la estructura del notebook trabajado en clase (secciones 0 a 5). Se adapta a la encuesta y se le agregan los pasos que le faltan.

**Entidades repetidas (7 parejas).** Primero se **normaliza todo** el texto: nombres sin tildes ni mayúsculas, espacios y respuestas unificadas. Después se buscan los duplicados por nombre + municipio.
- Las respuestas de cada pareja no son iguales: cambian entre 4 y 24 preguntas. Por ejemplo, Atrato pasó de Moderado a Alto seis días después.
- Por eso hay que escoger una. **Propuesta:** conservar la respuesta más reciente (por confirmar).

**Pendiente:**
- Qué hacer con el bloque de Risaralda.
- Cómo tratar los vacíos disfrazados ("No se ha podido determinar"). Recomendación: dejarlos como categoría propia, sin borrar filas.
