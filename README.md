<div align="center">

# Afectación digital de las entidades públicas tras el sismo del 10 de agosto de 2026

### Proyecto de Modelos Analíticos · Grupo 5

<br>

**Universidad Pedagógica y Tecnológica de Colombia (UPTC)**<br>
Especialización en Analítica Estratégica de Datos<br>
Curso: Modelos Analíticos

<br>

**Integrantes**<br>
Deisy Carolina Monroy Gutiérrez<br>
Karen Julieth Hernández Chaparro<br>
Edwart Stevens González Ríos

<br>

**Docente**<br>
Johan David Díaz Mendivelso

<br>

Semestre II · 2026

</div>

---

## ¿De qué se trata?

El 10 de agosto de 2026 un sismo de magnitud 7,4, con epicentro en San José del Palmar (Chocó), afectó a Risaralda, Valle del Cauca, Caldas, Chocó y Quindío. El MinTIC encuestó a las entidades públicas de esos departamentos para saber cómo quedaron sus capacidades digitales: energía, internet, sistemas, infraestructura y personal.

El proyecto usa esa encuesta, junto con la pobreza de cada municipio (IPM del DANE), para construir tres modelos:

| Modelo | Pregunta que responde |
|---|---|
| **Clasificación** | ¿En cuál de los 5 niveles de afectación quedó cada entidad? (Sin afectación, Bajo, Moderado, Alto, Crítico) |
| **Regresión** | Dos objetivos: el **índice de vulnerabilidad** (qué tan frágil era la entidad) y el **% de servicios afectados** entre los que pudo revisar (cuánto se dañó). Cada uno con y sin variables transformadas |
| **Agrupamiento** | ¿Qué tipos de daño hubo? (conexión, energía, sistemas, infraestructura), para saber qué ayuda mandar a cada grupo |

---

## ¿Cómo está organizado el repositorio?

La estructura sigue la plantilla **Cookiecutter Data Science** (DrivenData), un estándar para proyectos de analítica: los datos originales nunca se modifican, y cada paso guarda su resultado en una carpeta distinta.

```
Modelos_Analiticos_Grupo5/
│
├── data/                      Datos, ordenados por etapa
│   ├── raw/                   Encuesta original del MinTIC, tal como se descargó. NUNCA se modifica
│   ├── external/              Fuentes de terceros: IPM municipal del DANE (Censo 2018)
│   ├── interim/               Datos intermedios: encuesta ampliada, encuesta limpia y encuesta con IPM
│   ├── processed/             Base final (base_modelos.csv) y división entrenamiento/prueba (particion.csv)
│   └── control/               Lista de las entidades sintéticas. NO se usa en el proceso; solo para la revisión final
│
├── notebooks/                 Un notebook por paso, numerados en orden
├── src/preparacion.py         Receta común de los modelos: variables, pipeline y validación cruzada
├── models/                    Modelos entrenados (clasificación y regresión)
├── reports/figures/           Gráficas para el documento y la sustentación
├── references/                Diccionario de columnas y material de apoyo
├── docs/BITACORA.md           Qué se decidió en cada paso y por qué
├── docs/HIPOTESIS.md          Las 6 hipótesis: qué se espera, cómo se prueba, cuándo se acepta
└── requirements.txt           Librerías de Python necesarias
```

---

## El proceso, paso a paso

| Paso | Qué se hace | Notebook | Estado |
|---|---|---|---|
| 1 | Cargar la encuesta del MinTIC y el IPM del DANE | — | ✅ |
| 2 | Agregar 600 entidades sintéticas a la encuesta sin limpiar | `MA_00_Generacion_Datos_Sinteticos` | ✅ |
| 3 | Reconocimiento: revisar la base sin cambiar nada y listar los problemas | `MA_01_Reconocimiento` | ✅ |
| 4 | Limpieza básica | `MA_02_Limpieza` | ✅ |
| 5 | Cruzar la encuesta con el IPM | `MA_03_Cruce_IPM` | ✅ |
| 6 | Crear las variables nuevas | `MA_04_Variables` | ✅ |
| 7 | Análisis exploratorio a fondo | `MA_05_EDA` | ✅ |
| 8 | Dividir en entrenamiento y prueba (**80/20**, por grupos) + validación cruzada repetida (5 × 10) | `MA_06_Division_y_Pipeline` | ✅ |
| 9 | Receta del pipeline (imputar y escalar dentro de cada pliegue), versión original y transformada | `MA_06_Division_y_Pipeline` | ✅ |
| 10a | Clasificación (5 niveles): H2 aceptada, Random Forest F1-macro 0,661 en la prueba | `MA_07_Clasificacion` | ✅ |
| 10b | Regresión: índice de vulnerabilidad y % de servicios afectados (H1 no aceptada, H4 aceptada con efecto débil, H5 no aceptada) | `MA_08_Regresion` | ✅ |
| 10c | Agrupamiento: tipos de daño (H3 aceptada, poco firme) | `MA_09_Agrupamiento` | ✅ |
| 11 | H6 (aceptada) y revisión final solo con entidades reales | `MA_10_H6_y_Revision_Final` | ✅ |
| 12 | Revisión de calidad: faltantes (regla del docente y MICE), atípicos, selección de variables y costo de los modelos | `MA_11_Calidad_Seleccion_y_Costo` | ✅ |

El detalle de cada decisión está en **[`docs/BITACORA.md`](docs/BITACORA.md)** y las hipótesis, en **[`docs/HIPOTESIS.md`](docs/HIPOTESIS.md)**.

---

## Los datos

| Archivo | Carpeta | Qué es |
|---|---|---|
| `Resultados_encuesta_entidades_Terremoto_20261022.csv` | `data/raw/` | Encuesta del MinTIC: 409 entidades × 61 preguntas. [datos.gov.co](https://www.datos.gov.co/Ciencia-Tecnolog-a-e-Innovaci-n/Resultados-encuesta-entidades-Terremoto/v3tn-7h59/about_data), licencia CC BY-SA 4.0 |
| `anexo-censal-pobreza-municipal-2018.xlsx` | `data/external/` | IPM municipal del DANE, Censo 2018 (hoja `4_IPM Mpio dominios`) |
| `Resultados_encuesta_entidades_Terremoto_ampliada.csv` (+ `.xlsx`) | `data/interim/` | Encuesta con 1.009 entidades: 409 reales + 600 sintéticas. El `.xlsx` es para explorarla en Excel |
| `encuesta_limpia.csv` | `data/interim/` | Encuesta después de la limpieza: 1.002 entidades × 82 columnas |
| `encuesta_ipm.csv` | `data/interim/` | Encuesta limpia + IPM del municipio: 1.002 entidades × 85 columnas |
| `base_modelos.csv` | `data/processed/` | **Base final para los modelos**: 1.002 entidades × 95 columnas, con las variables nuevas |
| `lista_oculta_sinteticos.csv` | `data/control/` | Los 600 ID sintéticos (417 a 1016) |
| `diccionario_columnas_encuesta.csv` | `references/` | Las 61 columnas con su código (P0 a P60), nombre corto, tipo de pregunta y pregunta original |
| `escalas_ordinales.csv` | `references/` | Escalas aprobadas para convertir respuestas ordenadas en números (variables transformadas) |
| `diccionario_base_modelos.csv` | `references/` | Las 94 columnas de la base final con su rol: objetivo, variable o no variable |
| `diccionario_encuesta_limpia.csv` | `references/` | Las 82 columnas de la encuesta limpia, con su tipo y cuáles no son variables del modelo |

**Sobre las entidades sintéticas.** Son entidades ficticias, creadas solo para el ejercicio académico, y se tratan como reales en todo el proceso. Se generaron con la técnica CART secuencial (*synthpop*). El control de calidad está en el notebook `MA_00`: las sintéticas reproducen los patrones reales sin inflar los resultados.

---

## Cómo ejecutar

1. Instalar las librerías: `pip install -r requirements.txt`
2. Abrir los notebooks de la carpeta `notebooks/` **en orden**. Cada notebook encuentra solo la carpeta `data/`.
3. `MA_00` vuelve a generar la encuesta ampliada (tarda unos minutos por el control de calidad). Si no se quiere regenerar, se puede abrir directamente `MA_01`.

---

## Referencias

- MinTIC (2026). *Resultados encuesta entidades Terremoto* [conjunto de datos]. datos.gov.co.
- DANE (2020). *Medida de pobreza multidimensional municipal de fuente censal 2018*.
- Nowok, B., Raab, G. M. y Dibben, C. (2016). synthpop: Bespoke creation of synthetic data in R. *Journal of Statistical Software, 74*(11). https://doi.org/10.18637/jss.v074.i11
- DrivenData. *Cookiecutter Data Science*. https://cookiecutter-data-science.drivendata.org/

---

## La aplicación (Streamlit)

Una aplicación pensada para quien no es estadístico: una idea por pantalla, con el detalle técnico en los notebooks.

| Pantalla | Qué muestra |
|---|---|
| 1. Inicio | Qué se hizo y el hallazgo principal |
| 2. Los datos | Reales y sintéticas, el bloque de Risaralda, cómo se armaron las sintéticas y cómo se comprobó que sirven |
| 3. Cómo lo hicimos | Flujo: separar 80/20, elegir con 50 simulacros, examen una sola vez, revisiones |
| 4. Regresión · H1, H4, H5 | Meta, variables, modelos (el mejor, resaltado), cifras y gráfica de cada hipótesis |
| 5. Clasificación · H2 | Lo mismo para el nivel de afectación, con tres gráficas |
| 6. Agrupamiento · H3 | Los 5 grupos de `MA_09`: plano de las entidades y perfil de cada grupo |
| 7. Personal técnico · H6 | Pruebas estadísticas (no es un modelo) sobre las respuestas «no se sabe» |
| 8. Revisiones y costo | Valores atípicos y costo de los modelos (`MA_11`) |
| 9. Conclusiones y trabajo futuro | Lo que se encontró y lo que sigue |
| 10. Simulador | Regresión, clasificación y agrupamiento sobre una entidad hipotética; muestra el IPM del municipio elegido (usa `models/`) |

```bash
pip install -r requirements.txt
streamlit run app/streamlit_app.py
```
