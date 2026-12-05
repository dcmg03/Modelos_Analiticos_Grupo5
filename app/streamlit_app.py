"""Aplicación del Grupo 5 · Modelos Analíticos (UPTC).

Sigue el orden de la sustentación: una idea por pantalla, con palabras clave. El detalle técnico está
en los notebooks (MA_00 a MA_11) y en docs/BITACORA.md.

Cómo correrla (desde la carpeta raíz del repositorio):
    pip install -r requirements.txt
    streamlit run app/streamlit_app.py
"""
import json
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

FIG = RAIZ / "reports" / "figures"

st.set_page_config(page_title="Daño digital tras el terremoto", layout="wide")

st.markdown("""
<style>
#MainMenu, footer, header [data-testid="stToolbar"], [data-testid="stDecoration"] {visibility: hidden; height: 0;}
.block-container {padding-top: 2.2rem; max-width: 1180px;}
h1, h2, h3 {font-weight: 600; letter-spacing: -0.01em;}
h1 {font-size: 2.1rem; border-bottom: 1px solid #d8d2c2; padding-bottom: .5rem;}
[data-testid="stSidebar"] {border-right: 1px solid #d8d2c2;}
[data-testid="stSidebar"] h1 {font-size: 1.15rem; border: 0; line-height: 1.3;}
[data-testid="stMetric"] {background: transparent; border-left: 3px solid #7a5c12; padding: .1rem 0 .1rem .8rem;}
[data-testid="stMetricValue"] {font-size: 2rem;}
[data-testid="stMetricLabel"] p {font-size: .85rem; color: #5d574a;}
.stButton > button {border-radius: 2px;}
.nota {border-left: 3px solid #7a5c12; padding: .4rem 0 .4rem 1rem; margin: 1rem 0; font-size: 1.05rem;}
.pie {color: #6b6455; font-size: .85rem;}
.etq {font-size: .78rem; letter-spacing: .06em; text-transform: uppercase; color: #6b6455;}
.cab {display: flex; justify-content: space-between; align-items: flex-start; gap: 1.5rem; margin-bottom: .6rem;}
.cab .q {font-size: 1.75rem; font-weight: 600; line-height: 1.2;}
.pill {padding: .25rem .8rem; border-radius: 99px; font-size: .9rem; font-weight: 600; white-space: nowrap; margin-top: .3rem;}
.meta {border: 1px solid #d8d2c2; border-left: 4px solid #7a5c12; background: #f4e7bd55; padding: .7rem 1rem; margin: .4rem 0 1rem;}
.tarj {border: 1px solid #d8d2c2; background: #fff; padding: .9rem 1rem; height: 100%;}
.tarj .t {font-size: .78rem; letter-spacing: .06em; text-transform: uppercase; color: #6b6455; margin-bottom: .35rem;}
.tarj .v {font-size: 1.1rem; font-weight: 600;}
.tarj .s {font-size: .85rem; color: #6b6455; margin-top: .4rem;}
.chip {display: inline-block; border: 1px solid #d8d2c2; background: #fff; padding: .15rem .6rem; border-radius: 3px;
       margin: 0 .35rem .35rem 0; font-size: .88rem;}
.chip.mejor {background: #7a5c12; border-color: #7a5c12; color: #fff;}
.cif {border-left: 3px solid #7a5c12; padding: .35rem .8rem; height: 100%;}
.cif.mejor {background: #f4e7bd;}
.cif .n {font-size: 2rem; line-height: 1.1;}
.cif .l {font-size: .85rem; color: #5d574a;}
.flujo svg .fl {animation: flm 1.1s linear infinite;}
@keyframes flm {to {stroke-dashoffset: -24;}}
</style>
""", unsafe_allow_html=True)

NIVELES = ["Sin afectación TIC", "Bajo", "Moderado", "Alto", "Crítico"]
TONOS = {"ok": ("#dbe9dd", "#1d5a2c"), "no": ("#f3dcd6", "#8a2f1c"), "mid": ("#f4e7bd", "#6b4e08")}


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


@st.cache_data
def cargar_centros():
    """Centros de los 5 grupos de K-means (variables ya estandarizadas), guardados al terminar MA_09."""
    return json.loads((RAIZ / "models" / "agrupamiento_centros.json").read_text(encoding="utf-8"))


base = cargar_base()


# ---------------------------------------------------------------- piezas de pantalla
def cabecera(etiqueta, pregunta, veredicto, tono):
    fondo, texto = TONOS[tono]
    st.markdown(
        f'<div class="cab"><div><div class="etq">{etiqueta}</div><div class="q">{pregunta}</div></div>'
        f'<div class="pill" style="background:{fondo};color:{texto}">{veredicto}</div></div>', unsafe_allow_html=True)


def meta(texto):
    st.markdown(f'<div class="meta"><div class="etq">Meta, escrita antes de entrenar</div>{texto}</div>',
                unsafe_allow_html=True)


def tarjetas(predice, predice_nota, variables, vars_nota, modelos, mod_nota="★ el de mejor nota", titulo="Qué predice"):
    """Tres tarjetas: qué se predice, con qué variables y con qué modelos (el mejor, resaltado)."""
    c1, c2, c3 = st.columns(3)
    c1.markdown(f'<div class="tarj"><div class="t">{titulo}</div><div class="v">{predice}</div>'
                f'<div class="s">{predice_nota}</div></div>', unsafe_allow_html=True)
    chips_v = "".join(f'<span class="chip">{v}</span>' for v in variables)
    c2.markdown(f'<div class="tarj"><div class="t">Variables</div>{chips_v}<div class="s">{vars_nota}</div></div>',
                unsafe_allow_html=True)
    chips_m = "".join(f'<span class="chip mejor">★ {m[:-1]}</span>' if m.endswith("*") else f'<span class="chip">{m}</span>'
                      for m in modelos)
    c3.markdown(f'<div class="tarj"><div class="t">Modelos</div>{chips_m}<div class="s">{mod_nota}</div></div>',
                unsafe_allow_html=True)


def cifras(lista):
    """Cifras clave. Cada una es (valor, explicación, es_la_del_mejor_modelo)."""
    st.write("")
    cols = st.columns(len(lista))
    for col, (valor, texto, mejor) in zip(cols, lista):
        col.markdown(f'<div class="cif{" mejor" if mejor else ""}"><div class="n">{valor}</div>'
                     f'<div class="l">{"★ " if mejor else ""}{texto}</div></div>', unsafe_allow_html=True)
    st.write("")


# ---------------------------------------------------------------- menú (sigue el orden de la sustentación)
PAGINAS = ["1. Inicio", "2. Los datos", "3. Cómo lo hicimos", "4. Regresión · H1, H4, H5", "5. Clasificación · H2",
           "6. Agrupamiento · H3", "7. Personal técnico · H6", "8. Revisiones y costo",
           "9. Conclusiones y trabajo futuro", "10. Simulador"]
st.sidebar.title("Daño digital tras el terremoto")
st.sidebar.caption("Grupo 5 · Modelos Analíticos · UPTC · Semestre II 2026")
pagina = st.sidebar.radio("¿Qué quiere ver?", PAGINAS, label_visibility="collapsed")
st.sidebar.divider()
st.sidebar.caption("Datos: encuesta del MinTIC (2026) e IPM del DANE (2018). "
                   "Incluye 600 entidades sintéticas con fines académicos.")
num = int(pagina.split(".")[0])

# ---------------------------------------------------------------- 1. Inicio
if num == 1:
    st.caption("SISMO DEL 10 DE AGOSTO DE 2026 · MAGNITUD 7,4 · 5 DEPARTAMENTOS · 1.002 ENTIDADES PÚBLICAS")
    st.title("¿Qué se dañó y a quién ayudar primero?")
    st.write("El 10 de agosto de 2026 un terremoto de magnitud 7,4 afectó a entidades públicas de cinco departamentos. "
             "El MinTIC les preguntó cómo quedaron. Con esas respuestas construimos modelos para entender **qué se dañó** "
             "y **qué tan frágiles eran**.")
    c1, c2, c3 = st.columns(3)
    c1.metric("Entidades analizadas", f"{len(base):,}".replace(",", "."))
    c2.metric("Departamentos", base.departamento.nunique())
    c3.metric("Hipótesis aceptadas (de 6)", "4", help="H2, H3 (poco firme), H4 (efecto débil) y H6")
    st.markdown('<div class="nota"><b>Lo más importante que encontramos.</b> La fragilidad digital depende del '
                'tipo de entidad y del departamento, no de qué tan pobre sea el municipio. Y las entidades sin '
                'personal técnico son las que menos saben cómo quedaron.</div>', unsafe_allow_html=True)
    st.markdown('<p class="pie">Use el menú de la izquierda: sigue el orden de la sustentación.</p>', unsafe_allow_html=True)

# ---------------------------------------------------------------- 2. Los datos
elif num == 2:
    st.header("Los datos")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Respuestas reales", "402")
    c2.metric("Sintéticas", "600")
    c3.metric("Bloque de Risaralda (dentro del total)", "319")
    c4.metric("Total", "1.002")
    st.write("Sumamos 600 entidades ficticias, solo para el ejercicio académico. Aparte, dentro de esas 1.002 hay un "
             "**bloque de 319 entidades de Risaralda que respondieron casi igual**: 133 son reales y 186 son sintéticas. "
             "No son entidades adicionales: ya están contadas en el total. Las marcamos y mostramos todo también sin ellas.")
    st.subheader("Cómo se armaron las 600 entidades sintéticas")
    st.write("Con solo 409 respuestas los modelos aprendían poco, así que agregamos 600 entidades ficticias, "
             "solo para el ejercicio académico.")
    a, b, c = st.columns(3)
    a.markdown('<div class="tarj"><div class="t">Cómo se crearon</div>'
               '<span class="chip">CART secuencial</span><span class="chip">synthpop</span>'
               '<span class="chip">pregunta por pregunta</span></div>', unsafe_allow_html=True)
    b.markdown('<div class="tarj"><div class="t">Qué protecciones usamos</div>'
               '<span class="chip">Sin copias exactas</span><span class="chip">Nombres únicos por municipio</span>'
               '<span class="chip">Municipio real</span><span class="chip">Risaralda 41,6 %</span></div>',
               unsafe_allow_html=True)
    c.markdown('<div class="tarj"><div class="t">Cómo comprobamos que sirven</div>'
               '<b>Respuestas parecidas</b><br>Reales vs. sintéticas → <b>diferencia 0,03</b>'
               '<div class="s">0 = idénticas · 1 = opuestas</div><br>'
               '<b>Enseñan lo mismo</b><br>Entrena con sintéticas → prueba en reales: <b>0,566</b><br>'
               'Entrena con reales → prueba en reales: <b>0,564</b></div>', unsafe_allow_html=True)

# ---------------------------------------------------------------- 3. Cómo lo hicimos
elif num == 3:
    st.header("Cómo lo hicimos")
    svg = (Path(__file__).parent / "flujo.svg").read_text(encoding="utf-8")
    st.image(svg.replace('class="fl"', ''), width="stretch")
    st.caption("Las copias del bloque nunca quedan a los dos lados de la separación. Los modelos siempre se comparan "
               "con un modelo de referencia.")

# ---------------------------------------------------------------- 4. Regresión (H1, H4, H5)
elif num == 4:
    REG = {
        "H1": dict(
            pregunta="¿La pobreza explica la vulnerabilidad previa?", veredicto="No se cumplió", tono="no",
            meta="Que algún modelo supere a la regresión lineal básica por al menos +0,05 de R², en 8 de 10 repeticiones.",
            predice="Índice de vulnerabilidad, de 0 a 5", nota_p="",
            variables=["IPM (pobreza)", "Departamento", "Tipo de entidad"],
            vn="No entran las 5 condiciones del índice: son sus piezas.",
            modelos=["Ridge", "Poisson*", "Árbol", "Random Forest"],
            cifras=[("0,247", "Lo que explica el mejor modelo (Poisson, R²)", True),
                    ("0,244", "Lo que explica la regresión lineal (base)", False),
                    ("0,001", "Lo que se pierde al quitar el IPM", False)],
            fig="reg_06_importancia.png"),
        "H4": dict(
            pregunta="¿Conectividad y energía pesan más que la pobreza en los servicios afectados?",
            veredicto="Se cumplió, efecto débil", tono="mid",
            meta="Que quitar la conectividad o la energía haga perder más R² que quitar el IPM.",
            predice="% de servicios afectados, de 0 a 100", nota_p="",
            variables=["69 variables", "Preguntas de la encuesta", "IPM", "Departamento", "Tipo de entidad"],
            vn="No entran los 7 estados de servicio: forman el objetivo.",
            modelos=["Ridge", "Árbol", "Random Forest*"],
            cifras=[("0,477", "Lo que explica el mejor modelo (Random Forest) en las 50 rondas, R²", True),
                    ("0,426", "Lo que explica en el examen final", False),
                    ("0,007", "Lo que se pierde al quitar la conectividad", False)],
            fig="reg_03_h4_eliminacion.png"),
        "H5": dict(
            pregunta="¿Transformar las variables mejora la regresión?", veredicto="No se cumplió", tono="no",
            meta="Que transformar las variables suba el R² al menos +0,05, en 8 de 10 repeticiones y también sin el bloque.",
            predice="Los dos objetivos anteriores", nota_p="",
            variables=["Las de H1 y H4", "Logaritmo en los conteos", "IPM por rangos", "Respuestas en escala"],
            vn="Cada una en versión original y transformada.",
            modelos=["Ridge", "Árbol", "Random Forest*"],
            cifras=[("+0,005", "Mejor mejora lograda (Random Forest)", True),
                    ("+0,05", "Mejora exigida", False),
                    ("8 de 10", "Repeticiones en que debía ganar", False)],
            fig="reg_07_h5_lineas.png"),
    }
    h = st.radio("Hipótesis de regresión", list(REG), horizontal=True, label_visibility="collapsed")
    d = REG[h]
    cabecera(f"Regresión · {h}", d["pregunta"], d["veredicto"], d["tono"])
    meta(d["meta"])
    tarjetas(d["predice"], d["nota_p"], d["variables"], d["vn"], d["modelos"])
    cifras(d["cifras"])
    st.image(str(FIG / d["fig"]))

# ---------------------------------------------------------------- 5. Clasificación (H2)
elif num == 5:
    cabecera("Clasificación · H2", "¿Se puede predecir el nivel de afectación?", "Se cumplió", "ok")
    meta("F1-macro de 0,55 o más (0,50 sin el bloque de Risaralda).")
    tarjetas("Nivel de afectación TIC, en 5 niveles", "De Sin afectación a Crítico",
             ["78 variables", "Preguntas de la encuesta", "IPM", "Departamento", "Tipo de entidad"],
             "No entran id, nombre, municipio ni marcas del bloque", ["Logística", "Árbol", "Random Forest*"])
    cifras([("0,712", "Nota del mejor modelo (Random Forest) al elegirlo, promedio de las 50 rondas (meta 0,55)", True),
            ("0,661", "Nota en el examen final, con 201 entidades nunca vistas", False),
            ("0,571", "Nota del examen, solo con las 82 reales", False)])
    t1, t2, t3 = st.tabs(["Comparación de modelos", "Variación en las 50 rondas", "Qué variables pesan"])
    with t1:
        st.image(str(FIG / "clf_05_barras_modelos.png"))
        st.caption("Nota promedio en los 50 simulacros. La línea corta es cuánto varía (± 1 desviación) y la roja, la meta de 0,55.")
    with t2:
        st.image(str(FIG / "clf_01_comparacion_modelos.png"))
        st.caption("Cada caja resume las 50 notas de un modelo: la raya del medio es la nota típica y el ancho muestra cuánto varía.")
    with t3:
        st.image(str(FIG / "clf_03_importancia.png"))
        st.caption("Qué preguntas de la encuesta pesan más en la predicción.")

# ---------------------------------------------------------------- 6. Agrupamiento (H3)
elif num == 6:
    cabecera("Agrupamiento · H3", "¿Las entidades forman grupos según el tipo de daño?", "Se cumplió, poco firme", "mid")
    meta("Que los grupos queden bien separados entre sí (nota de 0 a 1, mayor a 0,25) y que se repitan casi igual al volver a agrupar.")
    tarjetas("Agrupar las entidades por lo que se les dañó", "No hay respuesta correcta que predecir",
             ["Conectividad", "Energía", "Estado de sistemas", "Estado de infraestructura", "Servicios afectados",
              "Sistemas afectados", "Infraestructura afectada", "Personal afectado"], "Las 1.002 entidades",
             ["K-means (5 grupos)*", "Ward"], titulo="Qué busca")
    cifras([("0,278", "Qué tan separados quedan los 5 grupos de K-means (0 = mezclados, 1 = muy separados)", True),
            ("0,13", "Separación sin el bloque de Risaralda", False),
            ("0,79 a 0,96", "Qué tanto se repiten los grupos al repetir (1 = siempre iguales)", False)])
    st.image(str(FIG / "agr_04_pca_grande.png"))
    st.image(str(FIG / "agr_05_perfil_grande.png"))

# ---------------------------------------------------------------- 7. Personal técnico (H6)
elif num == 7:
    cabecera("Personal técnico · H6", "Sin personal TIC, ¿hay más respuestas «no se sabe»?", "Se cumplió", "ok")
    meta("Que las entidades sin personal TIC tengan más respuestas «no se sabe», con diferencia significativa y que se "
         "mantenga sin el bloque.")
    c1, c2, c3 = st.columns(3)
    c1.markdown('<div class="tarj"><div class="t">Qué compara</div><div class="v">Entidades con y sin personal TIC suficiente</div></div>',
                unsafe_allow_html=True)
    c2.markdown('<div class="tarj"><div class="t">Variables</div><span class="chip">% de «no se ha podido determinar»</span>'
                '<span class="chip">Personal TIC suficiente</span></div>', unsafe_allow_html=True)
    c3.markdown('<div class="tarj"><div class="t">Pruebas</div><span class="chip">Kruskal-Wallis</span>'
                '<span class="chip">Mann-Whitney</span><span class="chip">Cliff delta</span>'
                '<div class="s">Pruebas estadísticas, no un modelo</div></div>', unsafe_allow_html=True)
    st.write("")
    c1, c2 = st.columns(2)
    c1.markdown('<div class="cif mejor"><div class="n">Sí</div><div class="l">Las entidades sin personal TIC responden '
                '«no se sabe» más seguido</div></div>', unsafe_allow_html=True)
    c2.markdown('<div class="cif mejor"><div class="n">Sí</div><div class="l">La diferencia se mantiene sin el bloque de '
                'Risaralda</div></div>', unsafe_allow_html=True)
    st.write("")
    st.image(str(FIG / "h6_01_personal_no_se_sabe.png"))

# ---------------------------------------------------------------- 8. Revisiones y costo
elif num == 8:
    st.header("Revisiones y costo")
    t1, t2 = st.tabs(["Valores atípicos", "Costo de los modelos"])
    with t1:
        st.image(str(FIG / "atip_02_boxplots_grande.png"))
        st.caption("Los atípicos son entidades muy golpeadas, no errores. No se tocan: recortarlos da el mismo resultado (0,712).")
    with t2:
        st.image(str(FIG / "costo_02_modelos_grande.png"))
        st.caption("El Random Forest es 8 veces más lento y 170 veces más pesado que la logística, pero acierta 0,057 más. "
                   "Entrena en medio segundo.")

# ---------------------------------------------------------------- 9. Conclusiones y trabajo futuro
elif num == 9:
    st.header("Conclusiones y trabajo futuro")
    a, b = st.columns(2)
    a.markdown('<div class="tarj"><div class="t">Lo que encontramos</div><ul>'
               '<li>La fragilidad depende del tipo de entidad y del departamento, no de la pobreza.</li>'
               '<li>Con las respuestas de la encuesta se puede anticipar qué entidades quedaron en peor estado, '
               'y así decidir a quién ayudar primero.</li>'
               '<li>Sin personal técnico, las entidades saben menos cómo quedaron.</li></ul></div>', unsafe_allow_html=True)
    b.markdown('<div class="tarj"><div class="t">Trabajo futuro</div><ul>'
               '<li>Repetir H1, H4 y H5 cuando el DANE publique un índice de pobreza municipal actualizado '
               '(el actual es de 2018).</li>'
               '<li>Investigar cómo conseguir más datos reales (nuevas rondas de la encuesta con el MinTIC, otras fuentes y '
               'otros eventos) para probar de nuevo los modelos con datos reales y más generales.</li>'
               '<li>Confirmar el bloque de Risaralda con el MinTIC.</li></ul></div>', unsafe_allow_html=True)

# ---------------------------------------------------------------- 10. Simulador
else:
    st.header("Simulador")
    coma = lambda v, n=1: f"{float(v):.{n}f}".replace(".", ",")
    modo = st.radio("Modelo", ["Regresión", "Clasificación", "Agrupamiento"], horizontal=True, label_visibility="collapsed")
    izq, der = st.columns([1.1, 1])

    if modo in ("Regresión", "Clasificación"):
        with izq:
            dep = st.selectbox("Departamento", sorted(base.departamento.unique()))
            muns = sorted(base[base.departamento == dep].municipio.unique())
            mun = st.selectbox("Municipio", muns)
            ipm = float(base[(base.departamento == dep) & (base.municipio == mun)].ipm.mean())
            st.markdown(f'<div class="etq">Pobreza del municipio (IPM)</div>'
                        f'<div style="font-size:2rem">{coma(ipm)} % '
                        f'<span class="pie">promedio de la muestra: {coma(base.ipm.mean())} %</span></div>',
                        unsafe_allow_html=True)
            st.progress(min(ipm, 100) / 100)
            tipo = st.selectbox("Tipo de entidad", sorted(base.tipo_entidad_g.unique()))
            cont = st.selectbox("Riesgo de continuidad",
                                ["No.", "Sí, existe riesgo, pero la operación continúa.", "Sí, afecta actualmente la operación.",
                                 "No se ha podido determinar."])
            conect = st.selectbox("Conectividad", ["Normal.", "Degradada o inestable.",
                                                   "Disponible únicamente mediante mecanismos alternativos.", "Sin conectividad."])
            energia = st.selectbox("Energía estable", ["Sí, normal.", "Sí, pero intermitente.", "No."])
            sist = st.selectbox("Sistemas de información", ["Operativo.", "Operativo con afectaciones.", "Fuera de servicio.",
                                                            "No aplica o no se ha podido determinar."])
            pers = st.selectbox("Personal afectado", ["No.", "Parcialmente.", "Sí."])
            colcert = st.selectbox("Requiere COLCERT", ["No.", "En evaluación.", "Sí."])
        dato = {"departamento": dep, "tipo_entidad_g": tipo, "riesgo_continuidad": cont, "estado_conectividad": conect,
                "energia_estable": energia, "est_sistemas_info": sist, "personal_afectado": pers,
                "requiere_colcert": colcert, "ipm": ipm}

        def fila(obj):
            X = fila_tipica(obj).copy()
            for k, v in dato.items():
                if k in X.columns and not (obj == "indice" and k == "energia_estable"):
                    X.loc[0, k] = v
            return X

        with der:
            if modo == "Regresión":
                ind = float(np.clip(cargar_modelo("indice").predict(fila("indice"))[0], 0, 5))
                serv = float(np.clip(cargar_modelo("servicios").predict(fila("servicios"))[0], 0, 100))
                st.markdown('<div class="etq">Índice de vulnerabilidad (0 a 5)</div>', unsafe_allow_html=True)
                st.markdown(f'<div style="font-size:2.8rem;line-height:1.1">{coma(ind, 2)}</div>', unsafe_allow_html=True)
                st.progress(ind / 5)
                st.markdown('<div class="etq" style="margin-top:1.4rem">Servicios afectados</div>', unsafe_allow_html=True)
                st.markdown(f'<div style="font-size:2.8rem;line-height:1.1">{serv:.0f} %</div>', unsafe_allow_html=True)
                st.progress(serv / 100)
            else:
                mod = cargar_modelo("clasificacion")
                p = pd.Series(mod.predict_proba(fila("clasificacion"))[0], index=mod.classes_).reindex(NIVELES) * 100
                st.markdown('<div class="etq">Nivel de afectación más probable</div>', unsafe_allow_html=True)
                st.markdown(f'<div style="font-size:2.4rem;line-height:1.15;margin-bottom:.8rem">{p.idxmax()}</div>',
                            unsafe_allow_html=True)
                for nivel, valor in p.items():
                    st.markdown(f'<div style="display:flex;justify-content:space-between"><span>{nivel}</span>'
                                f'<span>{coma(valor)} %</span></div>', unsafe_allow_html=True)
                    st.progress(float(valor) / 100)
    else:
        K = cargar_centros()
        etiquetas = ["Conectividad", "Energía", "Estado de los sistemas", "Estado de la infraestructura", "Personal afectado"]
        defectos = ["Normal.", "Normal", "Sin determinar", "Sin determinar", "No."]
        nombres_num = ["Servicios afectados", "Sistemas afectados", "Infraestructura afectada"]
        valores = {}
        with izq:
            for i, c in enumerate(K["cat"]):
                opciones = K["cats"][i]
                idx = opciones.index(defectos[i]) if defectos[i] in opciones else 0
                valores[c] = st.selectbox(etiquetas[i], opciones, index=idx)
            nums = []
            for i, c in enumerate(K["NUM"]):
                lo, hi = K["rangos"][c]
                nums.append(st.select_slider(nombres_num[i], options=list(range(int(lo), int(min(hi, 10)) + 1)), value=0))
        x = [(nums[i] - K["mean"][i]) / K["scale"][i] for i in range(len(nums))]
        for i, c in enumerate(K["cat"]):
            x += [1.0 if valores[c] == o else 0.0 for o in K["cats"][i]]
        d = np.array([np.sqrt(np.sum((np.array(ce) - np.array(x)) ** 2)) for ce in K["centros"]])
        g = int(d.argmin())
        with der:
            st.markdown('<div class="etq">Grupo asignado</div>', unsafe_allow_html=True)
            st.markdown(f'<div style="font-size:2.8rem;line-height:1.1;margin-bottom:.8rem">Grupo {g + 1}</div>',
                        unsafe_allow_html=True)
            for i, v in enumerate(d):
                st.markdown(f'<div style="display:flex;justify-content:space-between"><span>Grupo {i + 1} ({K["tam"][i]})</span>'
                            f'<span>distancia {coma(v, 2)}</span></div>', unsafe_allow_html=True)
                st.progress(float(1 - (v - d.min()) / (d.max() or 1)))
