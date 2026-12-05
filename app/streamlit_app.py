"""Aplicación del Grupo 5 · Modelos Analíticos (UPTC).

Una idea por pantalla, para quien no es estadístico. El detalle técnico está en los
notebooks (MA_00 a MA_10) y en docs/BITACORA.md.

Cómo correrla (desde la carpeta raíz del repositorio):
    pip install -r requirements.txt
    streamlit run app/streamlit_app.py
"""
import sys
from pathlib import Path

import altair as alt
import joblib
import numpy as np
import pandas as pd
import streamlit as st

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from src import preparacion as prep  # noqa: E402

st.set_page_config(page_title="Daño digital tras el terremoto", layout="wide")

st.markdown("""
<style>
#MainMenu, footer, header [data-testid="stToolbar"], [data-testid="stDecoration"] {visibility: hidden; height: 0;}
.block-container {padding-top: 2.2rem; max-width: 1100px;}
h1, h2, h3 {font-weight: 600; letter-spacing: -0.01em;}
h1 {font-size: 2.1rem; border-bottom: 1px solid #d8d2c2; padding-bottom: .5rem;}
[data-testid="stSidebar"] {border-right: 1px solid #d8d2c2;}
[data-testid="stSidebar"] h1 {font-size: 1.15rem; border: 0; line-height: 1.3;}
[data-testid="stMetric"] {background: transparent; border-left: 3px solid #7a5c12; padding: .1rem 0 .1rem .8rem;}
[data-testid="stMetricValue"] {font-size: 2rem;}
[data-testid="stMetricLabel"] p {font-size: .85rem; color: #5d574a;}
div[data-testid="stExpander"] {border: 1px solid #d8d2c2; border-radius: 2px; background: transparent;}
.stButton > button {border-radius: 2px;}
.nota {border-left: 3px solid #7a5c12; padding: .4rem 0 .4rem 1rem; margin: 1rem 0; font-size: 1.05rem;}
.pie {color: #6b6455; font-size: .85rem;}
</style>
""", unsafe_allow_html=True)

NIVELES = ["Sin afectación TIC", "Bajo", "Moderado", "Alto", "Crítico"]
COLORES = ["#dcd6c7", "#c4b78f", "#a08b55", "#6e5a2e", "#2b2315"]
GRUPOS = {
    1: ("No pudieron evaluar casi nada",
        "Sin conectividad y sin poder revisar sus sistemas ni su infraestructura. Casi todas son del bloque de respuestas "
        "repetidas de Risaralda. **No es un tipo de daño: es falta de información.**"),
    2: ("Daño leve o parcial",
        "Casi no tienen servicios afectados y una tercera parte quedó sin afectación TIC."),
    3: ("Servicios afectados con energía inestable",
        "Varios servicios caídos (en promedio 5 de 7), con energía inestable en 6 de cada 10."),
    4: ("Sistemas de información afectados",
        "Varios sistemas afectados (en promedio 4,6), con energía inestable en 6 de cada 10."),
    5: ("Infraestructura física afectada",
        "Mucha infraestructura dañada (en promedio 5,6 elementos); 6 de cada 10 con daño parcial o pérdida total."),
}


# ---------------------------------------------------------------- datos y modelos
@st.cache_data
def cargar_base():
    b = pd.read_csv(RAIZ / "data" / "processed" / "base_modelos.csv")
    g = pd.read_csv(RAIZ / "reports" / "agrupamiento_asignacion.csv")
    return b.merge(g, on="id", how="left")


@st.cache_resource
def cargar_modelo(objetivo):
    nombre = {"clasificacion": "clasificacion_ganador", "indice": "regresion_indice_ganador",
              "servicios": "regresion_servicios_ganador"}[objetivo]
    return joblib.load(RAIZ / "models" / f"{nombre}.joblib")


@st.cache_data
def fila_tipica(objetivo):
    """Fila con la respuesta más común (categorías) o la mediana (números) del entrenamiento."""
    X_tr = prep.cargar_conjuntos(objetivo)[0]
    fila = {}
    for c in X_tr.columns:
        s = X_tr[c]
        fila[c] = s.median() if pd.api.types.is_numeric_dtype(s) else s.mode().iloc[0]
    return pd.DataFrame([fila])


base = cargar_base()

# ---------------------------------------------------------------- menú
st.sidebar.title("Daño digital tras el terremoto")
st.sidebar.caption("Grupo 5 · Modelos Analíticos · UPTC · Semestre II 2026")
pagina = st.sidebar.radio("¿Qué quiere ver?", [
    "1. Inicio", "2. Cómo lo hicimos", "3. ¿Cómo quedaron las entidades?", "4. Tipos de daño",
    "5. Simulador", "6. ¿Qué descubrimos?"], label_visibility="collapsed")
st.sidebar.divider()
st.sidebar.caption("Datos: encuesta del MinTIC (2026) e IPM del DANE (2018). "
                   "Incluye 600 entidades sintéticas con fines académicos.")

# ---------------------------------------------------------------- 1. Inicio
# Guía por hipótesis (pantalla 6). Los números salen de MA_07 a MA_11.
N = None
HIP = {
    "H1": dict(pregunta="¿La pobreza explica la vulnerabilidad previa?", veredicto="No se cumplió",
               cifras=[("Mejor R²", "0,247"), ("Lineal (base)", "0,244"), ("R² perdido al quitar el IPM", "0,001")],
               medida="R² (50 simulacros)", figura="reg_06_importancia.png",
               modelos=[("Referencia", "Siempre el promedio", "-0,007", 0.0),
                        ("Regresión lineal (Ridge)", "Base a vencer; solo IPM, departamento y tipo de entidad", "0,244", 0.244),
                        ("Regresión de Poisson", "Igual, pero hecha para conteos de 0 a 5", "0,247", 0.247),
                        ("Árbol de decisión", "Preguntas en cadena, profundidad 2 a 5", "0,212", 0.212),
                        ("Random Forest", "200 árboles que se promedian", "0,224", 0.224)],
               regla="Había que superar a la lineal por +0,05 de R² y en 8 de 10 repeticiones. Ninguno lo logró.",
               decir="Pesa el tipo de entidad (0,16) y el departamento (0,13). El IPM casi no aporta.",
               ojo="Con las 67 variables el Random Forest sí gana (0,319 contra 0,284), pero esa es otra pregunta."),
    "H2": dict(pregunta="¿Se puede predecir el nivel de afectación (5 niveles)?", veredicto="Se cumplió",
               cifras=[("Simulacros", "0,712"), ("Examen final", "0,661"), ("Solo reales", "0,571")],
               medida="F1-macro (50 simulacros)", figura="clf_03_importancia.png",
               modelos=[("Referencia", "Siempre la clase más común", "0,111", 0.111),
                        ("Regresión logística", "Variables transformadas, freno C = 0,1", "0,655", 0.655),
                        ("Árbol de decisión", "Profundidad 8", "0,612", 0.612),
                        ("Random Forest", "200 árboles, profundidad 10, 30 % de variables por árbol", "0,712", 0.712)],
               regla="Meta: F1-macro de 0,55 o más (0,50 sin el bloque de Risaralda). Costo: el Random Forest entrena en 0,55 s y pesa 4,7 MB; la logística, 0,07 s y 27 KB.",
               decir="Pesa el riesgo de continuidad que declara la entidad, luego sistemas de información y energía.",
               ojo="Crítico se acierta (0,93); Moderado (0,38) y Bajo (0,30) son los difíciles. Con solo reales la nota baja de 0,66 a 0,57."),
    "H3": dict(pregunta="¿Las entidades forman grupos según el tipo de daño?", veredicto="Con reservas",
               cifras=[("Silueta", "0,278"), ("Sin el bloque", "0,13"), ("Estabilidad (ARI)", "0,79 a 0,96")],
               medida="Silueta", figura="agr_03_grupos_perfil.png",
               modelos=[("K-means, 5 grupos", "8 variables de estado, estandarizadas", "0,278", 0.278),
                        ("Ward (jerárquico)", "Comparación; coincide con K-means en 0,75", "0,248", 0.248),
                        ("K-means sin «personal afectado»", "Prueba de la variable más pesada", "0,255", 0.255)],
               regla="Se escogió el menor número de grupos (de 3 a 8) cuya silueta quedaba a menos de 0,01 de la mejor.",
               decir="Cinco tipos: sin evaluar, leve, servicios y energía, sistemas, infraestructura.",
               ojo="El grupo 1 es falta de información (96 % del bloque de Risaralda) y los otros cuatro se solapan."),
    "H4": dict(pregunta="¿Conectividad y energía pesan más que la pobreza en los servicios afectados?", veredicto="Se cumplió, efecto débil",
               cifras=[("R² simulacros", "0,477"), ("R² examen", "0,426"), ("Pérdida sin conectividad", "0,007")],
               medida="R² (50 simulacros)", figura="reg_06_importancia.png",
               modelos=[("Referencia", "Siempre el promedio", "-0,020", 0.0),
                        ("Regresión lineal (Ridge)", "Freno alpha = 100", "0,448", 0.448),
                        ("Árbol de decisión", "Profundidad 3", "0,281", 0.281),
                        ("Random Forest", "El usado para medir qué pesa, quitando una variable a la vez", "0,477", 0.477)],
               regla="Se quita una variable y se mira cuánto R² se pierde. Quitar el IPM pierde 0,001; quitar la conectividad, 0,007.",
               decir="Lo que más pesa es si el personal quedó afectado y el estado de la conectividad.",
               ojo="Son diferencias de milésimas: la dirección es firme, la magnitud es pequeña."),
    "H5": dict(pregunta="¿Transformar las variables mejora la regresión?", veredicto="No se cumplió",
               cifras=[("Mejor mejora", "+0,005"), ("Umbral", "+0,05"), ("Repeticiones ganadas", "8 de 10")],
               medida="R² original → transformada", figura="reg_06_importancia.png",
               modelos=[("Regresión lineal (Ridge)", "Con variables transformadas", "0,448 → 0,444", N),
                        ("Árbol de decisión", "Con variables transformadas", "0,281 → 0,278", N),
                        ("Random Forest", "Con variables transformadas (el mejor caso)", "0,477 → 0,482", N)],
               regla="Se aceptaba si el R² subía 0,05, ganaba en 8 de 10 repeticiones y se mantenía sin el bloque. Las tres a la vez.",
               decir="Transformar no ayudó: la mejor mejora fue 0,005.",
               ojo="Los árboles ya aprovechan el orden de las respuestas y la lineal ya tenía columnas de 0 y 1."),
    "H6": dict(pregunta="¿Sin personal TIC hay más respuestas «no se sabe»?", veredicto="Se cumplió",
               cifras=[("Sin personal TIC", "73,1 %"), ("Insuficiente o parcial", "15,4 %"), ("Suficiente", "11,5 %")],
               medida="Resultado", figura="h6_01_personal_no_se_sabe.png",
               modelos=[("Kruskal-Wallis", "Compara los tres grupos de personal TIC", "p < 0,001", N),
                        ("Mann-Whitney", "Compara los grupos de a dos", "p < 0,001", N),
                        ("Delta de Cliff", "Tamaño del efecto", "0,76 con todas; 0,39 sin el bloque", N)],
               regla="No es un modelo de predicción sino una prueba estadística, repetida en cuatro versiones de los datos.",
               decir="Las entidades sin personal TIC no saben decir cómo quedaron.",
               ojo="Van juntos, pero no se midió la causa. Sin el bloque de Risaralda la brecha baja (23 % contra 15 %) y se mantiene."),
}

if pagina.startswith("1"):
    st.title("¿Qué se dañó, y a quién ayudar primero?")
    st.write("El 10 de agosto de 2026 un terremoto de magnitud 7,4 afectó a entidades públicas de cinco departamentos. "
             "El MinTIC les preguntó cómo quedaron. Con esas respuestas construimos modelos para entender **qué se dañó** "
             "y **qué tan frágiles eran**.")
    c1, c2, c3 = st.columns(3)
    c1.metric("Entidades analizadas", f"{len(base):,}".replace(",", "."))
    c2.metric("Departamentos", base.departamento.nunique())
    c3.metric("Hipótesis aceptadas (de 6)", "4", help="H2, H3 (con reservas), H4 (efecto débil) y H6")
    st.markdown('<div class="nota"><b>Lo más importante que encontramos.</b> La fragilidad digital depende del '
                'tipo de entidad y del departamento, no de qué tan pobre sea el municipio. Y las entidades sin '
                'personal técnico son las que menos saben cómo quedaron.</div>', unsafe_allow_html=True)
    st.markdown('<p class="pie">Use el menú de la izquierda. Cada pantalla muestra una sola idea.</p>', unsafe_allow_html=True)

# ---------------------------------------------------------------- 2. Cómo lo hicimos
elif pagina.startswith("2"):
    st.header("Cómo lo hicimos")
    a, b, c, d = st.tabs(["1 · Los datos", "2 · Cómo evaluamos", "3 · Los modelos", "4 · Revisiones y costo"])
    with a:
        c1, c2, c3 = st.columns(3)
        c1.metric("Respuestas de la encuesta", "409")
        c2.metric("Entidades sintéticas", "600")
        c3.metric("Total analizado", "1.002", help="Tras la limpieza y el cruce con el IPM del DANE")
        st.write("Sumamos 600 entidades ficticias, solo para el ejercicio académico. Además, **319 entidades de Risaralda "
                 "respondieron casi igual**: las marcamos y mostramos todo también sin ellas.")
    with b:
        c1, c2, c3 = st.columns(3)
        c1.metric("Para aprender", "801")
        c2.metric("Examen final", "201")
        c3.metric("Simulacros", "50")
        st.write("Escogemos el modelo con 50 simulacros dentro de las 801 y el examen final se presenta **una sola vez**. "
                 "Las copias del bloque nunca quedan a los dos lados.")
    with c:
        st.dataframe(pd.DataFrame([
            ("Nivel de afectación (5 niveles)", "Clasificación", "Random Forest", "H2"),
            ("Vulnerabilidad previa y % de servicios afectados", "Regresión", "Random Forest, Ridge, Poisson", "H1, H4, H5"),
            ("Tipos de daño", "Agrupamiento", "K-means (5 grupos)", "H3"),
            ("Personal TIC y respuestas «no se sabe»", "Prueba estadística", "Kruskal-Wallis", "H6")],
            columns=["Pregunta", "Tarea", "Modelo", "Hipótesis"]), hide_index=True, width="stretch")
    with d:
        st.write("Cuatro revisiones que hicimos para comprobar que las decisiones se sostienen (notebook `MA_11`).")
        st.dataframe(pd.DataFrame([
            ("Datos faltantes", "Ninguna columna de modelo pasa de 0,5 % de vacíos. «No se sabe» es una respuesta, no un vacío",
             "Mediana y moda. MICE da el mismo resultado y tarda 1,5 veces más"),
            ("Valores atípicos", "Cerca de 10 % por IQR y menos de 2,5 % por puntaje Z. Son municipios del Chocó y entidades muy golpeadas, no errores",
             "No se tocan. Recortarlos no cambia el resultado (0,712 contra 0,712)"),
            ("Selección de variables", "Con solo 10 variables el acierto cae de 0,71 a 0,47. Las más correlacionadas son huellas del bloque de Risaralda",
             "Se usan todas las preguntas sin fuga y se mide su peso después"),
            ("Costo", "El Random Forest es 8 veces más lento y 170 veces más pesado que la logística, pero acierta 0,057 más",
             "Se mantiene: entrena en medio segundo y pesa 4,7 MB")],
            columns=["Revisión", "Qué encontramos", "Decisión"]), hide_index=True, width="stretch")
        costo = pd.read_csv(RAIZ / "reports" / "costo_modelos.csv")
        costo = costo[costo.objetivo.str.startswith("Nivel")][["modelo", "desempeño (simulacros)", "entrenar (s)", "tamaño (KB)"]]
        costo.columns = ["Modelo de clasificación", "Acierto (F1-macro)", "Entrenar (s)", "Tamaño (KB)"]
        st.dataframe(costo.round({"Entrenar (s)": 2, "Tamaño (KB)": 0}), hide_index=True, width="stretch")

# ---------------------------------------------------------------- 3. Cómo quedaron
elif pagina.startswith("3"):
    st.header("¿Cómo quedaron las entidades?")
    st.write("Elija un grupo de entidades y vea cómo se reparte su nivel de afectación.")
    c1, c2, c3 = st.columns(3)
    dep = c1.selectbox("Departamento", ["Todos"] + sorted(base.departamento.unique()))
    tipo = c2.selectbox("Tipo de entidad", ["Todos"] + sorted(base.tipo_entidad_g.unique()))
    con_bloque = c3.toggle("Incluir las copias del bloque de Risaralda", value=True,
                           help="319 entidades de Risaralda respondieron casi igual. Quitarlas muestra un panorama menos inflado.")
    d = base.copy()
    if dep != "Todos": d = d[d.departamento == dep]
    if tipo != "Todos": d = d[d.tipo_entidad_g == tipo]
    if not con_bloque: d = d[d.bloque_repetido == 0]
    if len(d) == 0:
        st.warning("No hay entidades con esa combinación.")
    else:
        pct = d.nivel_afectacion.value_counts(normalize=True).reindex(NIVELES).fillna(0).mul(100).round(1).reset_index()
        pct.columns = ["Nivel", "% de entidades"]
        graf = alt.Chart(pct).mark_bar().encode(
            x=alt.X("Nivel:N", sort=NIVELES, axis=alt.Axis(labelAngle=0, labelLimit=200, labelFontSize=11)), y=alt.Y("% de entidades:Q"),
            color=alt.Color("Nivel:N", sort=NIVELES, scale=alt.Scale(domain=NIVELES, range=COLORES), legend=None),
            tooltip=["Nivel", "% de entidades"]).properties(height=340)
        st.altair_chart(graf, width="stretch")
        crit = pct.loc[pct.Nivel == "Crítico", "% de entidades"].iloc[0]
        st.metric(f"{len(d)} entidades · en nivel Crítico", f"{crit:.0f} %")
        with st.expander("Ver las entidades"):
            st.dataframe(d[["razon_social", "municipio", "departamento", "tipo_entidad_g", "nivel_afectacion"]]
                         .rename(columns={"razon_social": "Entidad", "municipio": "Municipio", "departamento": "Departamento",
                                          "tipo_entidad_g": "Tipo", "nivel_afectacion": "Nivel"}), hide_index=True)

# ---------------------------------------------------------------- 3. Tipos de daño
elif pagina.startswith("4"):
    st.header("Tipos de daño")
    st.write("Dejamos que el modelo juntara solo a las entidades que se parecen en **qué se les dañó**. Salieron cinco grupos.")
    g = st.radio("Grupo", list(GRUPOS), format_func=lambda k: f"{k}. {GRUPOS[k][0]}", horizontal=False)
    d = base[base.grupo == g]
    st.subheader(GRUPOS[g][0])
    st.markdown(GRUPOS[g][1])
    c1, c2, c3 = st.columns(3)
    c1.metric("Entidades", len(d))
    c2.metric("Sin conectividad", f"{(d.estado_conectividad == 'Sin conectividad.').mean()*100:.0f} %")
    c3.metric("Nivel Crítico", f"{(d.nivel_afectacion == 'Crítico').mean()*100:.0f} %")
    with st.expander("Ejemplos de entidades de este grupo"):
        ej = d[d.bloque_repetido == 0].sample(min(5, int((d.bloque_repetido == 0).sum())), random_state=2026) \
            if (d.bloque_repetido == 0).any() else d.head(5)
        st.dataframe(ej[["razon_social", "municipio", "tipo_entidad_g", "nivel_afectacion"]], hide_index=True)
    st.caption("Reserva: sin el bloque de Risaralda los cuatro tipos de daño (grupos 2 a 5) se mezclan bastante. "
               "Son familias útiles para pensar la ayuda, no categorías perfectas.")

# ---------------------------------------------------------------- 4. Simulador
elif pagina.startswith("5"):
    st.header("Simulador")
    st.write("Cuente cómo quedó una entidad y el modelo estima su nivel de afectación. "
             "Las demás preguntas de la encuesta se rellenan con la respuesta más común.")
    c1, c2 = st.columns(2)
    with c1:
        dep = st.selectbox("Departamento", sorted(base.departamento.unique()))
        mun = st.selectbox("Municipio", sorted(base[base.departamento == dep].municipio.unique()))
        tipo = st.selectbox("Tipo de entidad", sorted(base.tipo_entidad_g.unique()))
        cont = st.selectbox("¿Hay riesgo para la continuidad de la operación?",
                            ["No.", "Sí, existe riesgo, pero la operación continúa.", "Sí, afecta actualmente la operación.",
                             "No se ha podido determinar."])
        conect = st.selectbox("Estado de la conectividad",
                              ["Normal.", "Degradada o inestable.", "Disponible únicamente mediante mecanismos alternativos.",
                               "Sin conectividad."])
    with c2:
        energia = st.selectbox("¿La energía es estable?", ["Sí, normal.", "Sí, pero intermitente.", "No."])
        sist = st.selectbox("Estado de los sistemas de información",
                            ["Operativo.", "Operativo con afectaciones.", "Fuera de servicio.",
                             "No aplica o no se ha podido determinar."])
        pers = st.selectbox("¿Quedó afectado el personal?", ["No.", "Parcialmente.", "Sí."])
        colcert = st.selectbox("¿Pide apoyo del ColCERT?", ["No.", "En evaluación.", "Sí."])
    ipm = float(base[(base.departamento == dep) & (base.municipio == mun)].ipm.mean())
    dato = {"departamento": dep, "tipo_entidad_g": tipo, "riesgo_continuidad": cont, "estado_conectividad": conect,
            "energia_estable": energia, "est_sistemas_info": sist, "personal_afectado": pers, "requiere_colcert": colcert,
            "ipm": ipm}

    def predecir(obj):
        X = fila_tipica(obj).copy()
        for k, v in dato.items():
            if k in X.columns and not (obj == "indice" and k == "energia_estable"):
                X.loc[0, k] = v
        return X

    if st.button("Estimar", type="primary"):
        mod = cargar_modelo("clasificacion")
        p = mod.predict_proba(predecir("clasificacion"))[0]
        probs = pd.Series(p, index=mod.classes_).reindex(NIVELES)
        nivel = probs.idxmax()
        st.markdown(f'<div class="nota">Nivel estimado: <b>{nivel}</b></div>', unsafe_allow_html=True)
        st.caption(f"Seguridad del modelo en esa respuesta: {probs.max()*100:.0f} %")
        df = probs.mul(100).round(1).reset_index(); df.columns = ["Nivel", "Probabilidad (%)"]
        st.altair_chart(alt.Chart(df).mark_bar().encode(
            x=alt.X("Nivel:N", sort=NIVELES, axis=alt.Axis(labelAngle=0, labelLimit=200, labelFontSize=11)), y="Probabilidad (%):Q",
            color=alt.Color("Nivel:N", scale=alt.Scale(domain=NIVELES, range=COLORES), legend=None)).properties(height=260),
            width="stretch")
        r1, r2 = st.columns(2)
        serv = float(np.clip(cargar_modelo("servicios").predict(predecir("servicios"))[0], 0, 100))
        ind = float(np.clip(cargar_modelo("indice").predict(predecir("indice"))[0], 0, 5))
        r1.metric("% de servicios afectados (estimado)", f"{serv:.0f} %")
        r2.metric("Índice de vulnerabilidad previo (0 a 5)", f"{ind:.1f}")
        with st.expander("¿Qué tan confiable es esto?"):
            st.write("Es un ejercicio de 'qué pasaría si', no un diagnóstico. En el examen final, con entidades que el modelo "
                     "nunca había visto, el nivel de afectación tuvo un F1-macro de 0,66 (0,57 con solo entidades reales). "
                     "Acierta casi siempre 'Crítico' y se confunde más entre 'Bajo' y 'Moderado'. El índice de vulnerabilidad "
                     "se predice poco (R² de 0,26) y los servicios afectados algo mejor (R² de 0,43).")

# ---------------------------------------------------------------- 5. Qué descubrimos
else:
    st.header("¿Qué descubrimos?")
    st.write("Antes de entrenar escribimos seis hipótesis y cómo íbamos a decidir si se cumplían. Este fue el resultado.")
    tabla = pd.DataFrame([
        ("H1", "La pobreza, el departamento y el tipo de entidad explican la vulnerabilidad", "No se cumplió", "El IPM casi no aporta; pesa el tipo de entidad"),
        ("H2", "Se puede predecir el nivel de afectación (5 niveles)", "Se cumplió", "F1-macro 0,66 (0,57 con solo reales)"),
        ("H3", "Las entidades forman grupos según el tipo de daño", "Con reservas", "Silueta 0,28; sin el bloque, 0,13"),
        ("H4", "La conectividad y la energía pesan más que la pobreza en los servicios afectados", "Se cumplió, efecto débil", "Diferencias pequeñas"),
        ("H5", "Transformar las variables mejora la regresión", "No se cumplió", "La mejor mejora fue +0,005"),
        ("H6", "Sin personal TIC, más respuestas 'no se sabe'", "Se cumplió", "Se mantiene sin el bloque de Risaralda")],
        columns=["", "Hipótesis", "¿Se cumplió?", "En una frase"])
    st.dataframe(tabla.drop(columns=["En una frase"]), hide_index=True, width="stretch")
    st.subheader("Explorar una hipótesis")
    h = st.radio("Hipótesis", list(HIP), horizontal=True, label_visibility="collapsed")
    d = HIP[h]
    st.markdown(f"**{h} · {d['pregunta']}**  \n:gray[Veredicto:] **{d['veredicto']}**")
    cols = st.columns(len(d["cifras"]))
    for col, (nombre, valor) in zip(cols, d["cifras"]):
        col.metric(nombre, valor)
    t1, t2, t3 = st.tabs(["Modelos usados", "Gráfica", "Qué decir y ojo con esto"])
    with t1:
        filas = pd.DataFrame(d["modelos"], columns=["Modelo", "Cómo se usó", d["medida"], "_barra"])
        if filas["_barra"].notna().any():
            st.dataframe(filas.drop(columns=[d["medida"]]).rename(columns={"_barra": d["medida"]}), hide_index=True, width="stretch",
                         column_config={d["medida"]: st.column_config.ProgressColumn(d["medida"], min_value=0.0, max_value=1.0, format="%.3f")})
        else:
            st.dataframe(filas.drop(columns=["_barra"]), hide_index=True, width="stretch")
        st.caption(d["regla"])
    with t2:
        st.image(str(RAIZ / "reports" / "figures" / d["figura"]))
    with t3:
        st.markdown(f"**Decir:** {d['decir']}")
        st.markdown(f"**Ojo:** {d['ojo']}")
    with st.expander("Para tener en cuenta"):
        st.write("- 319 de las 1.002 entidades son un bloque de respuestas casi idénticas de Risaralda; por eso se reporta todo también 'sin bloque'.\n"
                 "- 600 entidades son sintéticas (con fines académicos). Con solo entidades reales los resultados se mantienen, "
                 "y la clasificación baja de 0,66 a 0,57.\n- Los hallazgos son asociaciones, no causas.")
