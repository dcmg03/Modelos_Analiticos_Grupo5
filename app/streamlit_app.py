"""Aplicación del Grupo 5 · Modelos Analíticos (UPTC).

Es la copia fiel del diseño aprobado ("Diseño corporativo · Daño digital tras el terremoto"): mismos colores,
tipografía, tarjetas, iconos, flujo y gráficas. Sigue el orden de la sustentación, una idea por pantalla.
El detalle técnico está en los notebooks (MA_00 a MA_11) y en docs/BITACORA.md.

Cómo correrla (desde la carpeta raíz del repositorio):
    pip install -r requirements.txt
    streamlit run app/streamlit_app.py
"""
import base64
import json
import re
import sys
from functools import lru_cache
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import streamlit as st
import streamlit.components.v1 as componentes

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from src import preparacion as prep  # noqa: E402

FIG = RAIZ / "reports" / "figures"
HTML = Path(__file__).parent / "html"

st.set_page_config(page_title="Daño digital tras el terremoto", layout="wide")

# ---------------------------------------------------------------- estilo (copiado del diseño)
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Source+Serif+4:wght@500;600&family=Inter:wght@400;500;600&display=swap');
:root{--cr:#faf8f3;--cr2:#f0ece1;--bor:#d8d2c2;--tx:#23201a;--gr:#6b6455;--oc:#7a5c12;}
html, body, .stApp, [data-testid="stAppViewContainer"] {background:#faf8f3; color:#23201a;
  font-family:'Source Serif 4',Georgia,serif;}
#MainMenu, footer, header[data-testid="stHeader"], [data-testid="stDecoration"], [data-testid="stToolbar"]
  {display:none !important; visibility:hidden; height:0;}
.block-container {padding:36px 48px 60px !important; max-width:1160px !important;}
[data-testid="stSidebar"] {background:#f0ece1; border-right:1px solid #d8d2c2; width:290px !important; min-width:290px !important;}
[data-testid="stSidebarHeader"], [data-testid="stSidebarCollapseButton"] {display:none;}
[data-testid="stSidebarUserContent"] {padding:28px 20px 20px !important;}
[data-testid="stSidebar"] .block-container, [data-testid="stSidebarContent"] {padding-top:0 !important;}
/* menú lateral: radio que se ve como la lista de botones del diseño */
[data-testid="stSidebar"] [data-testid="stRadioGroup"] {gap:2px !important; display:flex; flex-direction:column;}
[data-testid="stSidebar"] [role="radiogroup"] label {width:100%; border-radius:3px; padding:9px 12px; cursor:pointer;
  font-family:Inter,system-ui,sans-serif; font-size:15.5px; color:#4a4638; background:transparent; margin:0;}
[data-testid="stSidebar"] [data-testid="stRadioOption"] > div > div:first-child {display:none;}
[data-testid="stSidebar"] [data-testid="stRadioOption"] {margin:0 !important; min-height:0;}
[data-testid="stSidebar"] [data-testid="stRadioOption"] > div {margin:0 !important; gap:0;}
[data-testid="stSidebar"] [role="radiogroup"] label p {font-size:15.5px; font-family:Inter,system-ui,sans-serif; margin:0;}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {background:#e2dac4; color:#23201a; font-weight:600;}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p {font-weight:600; color:#23201a;}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {background:#e8e1cd;}
/* pestañas: subrayado dorado como en el diseño */
[data-baseweb="tab-list"] {gap:22px; border-bottom:1px solid #d8d2c2; background:transparent;}
[data-baseweb="tab"] {background:none !important; padding:8px 0 !important; height:auto; font-family:'Source Serif 4',Georgia,serif;}
[data-baseweb="tab"] p {font-size:15px !important; color:#23201a; font-family:'Source Serif 4',Georgia,serif;}
[data-baseweb="tab"][aria-selected="true"] p {color:#7a5c12;}
[data-baseweb="tab-highlight"] {background:#7a5c12 !important; height:2px;}
[data-baseweb="tab-border"] {display:none;}
/* radio horizontal (H1 · H4 · H5 y modos del simulador) */
.stRadio [role="radiogroup"][aria-orientation="horizontal"], .stRadio > div[role="radiogroup"] {gap:22px;}
section.main .stRadio label p, [data-testid="stMain"] .stRadio label p {font-family:Inter,sans-serif; font-size:16px;}
/* fichas (chips) de opciones del simulador */
[data-testid="stButtonGroup"] [role="radiogroup"] {flex-wrap:wrap !important; overflow:visible !important; gap:8px !important;}
[data-testid="stButtonGroup"] button[data-variant="pills"] {border:1px solid #d8d2c2 !important; background:#fff !important;
  border-radius:3px !important; padding:6px 12px !important; min-height:0 !important; height:auto !important;}
[data-testid="stButtonGroup"] button[data-variant="pills"] p {font-family:Inter,sans-serif !important; font-size:14px !important;
  color:#23201a !important; text-transform:none !important; letter-spacing:0 !important; text-align:left;}
[data-testid="stButtonGroup"] button[data-variant="pills"][data-selected="true"] {background:#7a5c12 !important; border-color:#7a5c12 !important;}
[data-testid="stButtonGroup"] button[data-variant="pills"][data-selected="true"] p {color:#fff !important;}
[data-testid="stWidgetLabel"] {display:none;}
[data-testid="stSliderTickBar"] {display:none;}
[data-testid="stSliderThumbValue"] p {font-family:'Source Serif 4',Georgia,serif; font-size:16px; color:#23201a; text-transform:none; letter-spacing:0;}
[data-testid="stSlider"] [data-testid="stSliderThumbValue"] {color:#23201a;}
/* animación del flujo y tarjetas del diseño */
.fl{stroke-dasharray:7 5;animation:flm 1.1s linear infinite}@keyframes flm{to{stroke-dashoffset:-24}}
.hc{transition:transform .18s ease,box-shadow .18s ease}.hc:hover{transform:translateY(-4px);box-shadow:0 8px 20px rgba(35,32,26,.14)}
[data-testid="stElementContainer"] {margin:0;}
[data-testid="stVerticalBlock"] {gap:.4rem;}
</style>
""", unsafe_allow_html=True)

NIVELES = ["Sin afectación TIC", "Bajo", "Moderado", "Alto", "Crítico"]
TONOS = {"ok": "background:#dbe9dd;color:#1d5a2c;padding:5px 14px;border-radius:99px",
         "no": "background:#f3dcd6;color:#7a2a18;padding:5px 14px;border-radius:99px",
         "mid": "background:#f4e7bd;color:#6b4e08;padding:5px 14px;border-radius:99px"}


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


@lru_cache(maxsize=None)
def img64(nombre):
    return base64.b64encode((FIG / nombre).read_bytes()).decode()


# ---------------------------------------------------------------- piezas (el HTML y los estilos son los del diseño)
ETQ = ("font-family:Inter,sans-serif;font-size:12.5px;letter-spacing:.06em;text-transform:uppercase;"
       "color:#6b6455;margin-bottom:{mb}px")
CHIP = ("border:1px solid #d8d2c2;background:#f5f2ea;border-radius:99px;padding:4px 12px;font-size:14px;"
        "font-family:Inter,sans-serif;{extra}")
NOTA = "font-family:Inter,sans-serif;font-size:12.5px;color:#6b6455;margin-top:10px"
TARJ = "background:#fff;border:1px solid #d8d2c2;border-top:3px solid #7a5c12;padding:14px 18px"


def _svg_a_img(m):
    """st.html filtra las etiquetas <svg>; se muestran como imagen (mismo dibujo, mismo ajuste)."""
    svg = m.group(0)
    abre = re.match(r"<svg([^>]*)>", svg).group(1)
    attr = lambda n: (re.search(rf'\b{n}="([^"]*)"', abre) or [None, None])[1]
    vb = [float(v) for v in attr("viewBox").split()]
    estilo = attr("style") or ""
    alto = attr("height")
    limpio = re.sub(r'\s(width|height|style|role|aria-hidden)="[^"]*"', "", abre)
    limpio = re.sub(r"\sxmlns=\"[^\"]*\"", "", limpio)
    solo = (f'<svg xmlns="http://www.w3.org/2000/svg"{limpio} width="{vb[2]:g}" height="{vb[3]:g}">'
            + svg[svg.index(">") + 1:])
    uri = "data:image/svg+xml;base64," + base64.b64encode(solo.encode()).decode()
    if "position:absolute" in estilo:  # decoración de fondo: cubre la caja y se ancla a la derecha (xMaxYMid slice)
        css = "position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:right center"
    elif alto and alto.isdigit():  # icono de altura fija (xMidYMid meet)
        css = f"width:100%;height:{alto}px;object-fit:contain;{estilo}"
    else:
        css = f"width:100%;height:auto;{estilo}"
    return f'<img src="{uri}" alt="" style="{css}">'


def html(x):
    x = re.sub(r"<svg\b.*?</svg>", _svg_a_img, x, flags=re.S)
    st.html(f'<div style="font-family:\'Source Serif 4\',Georgia,serif;color:#23201a">{x}</div>')


def html_completo(x, alto):
    """Para el flujo: se dibuja en un marco propio, con sus tipografías y su animación, igual que en el diseño."""
    componentes.html(
        "<link rel='stylesheet' href='https://fonts.googleapis.com/css2?family=Source+Serif+4:wght@500;600"
        "&family=Inter:wght@400;500;600&display=swap'><style>body{margin:0;background:#faf8f3;color:#23201a;"
        "font-family:'Source Serif 4',Georgia,serif}.fl{stroke-dasharray:7 5;animation:flm 1.1s linear infinite}"
        "@keyframes flm{to{stroke-dashoffset:-24}}</style>" + x, height=alto, scrolling=False)


def cabecera(etiqueta, pregunta, veredicto, tono):
    html(f'<div style="display:flex;justify-content:space-between;align-items:flex-start;gap:20px;flex-wrap:wrap;'
         f'margin-bottom:18px"><div style="flex:1 1 420px;min-width:0"><div style="font-family:Inter,sans-serif;'
         f'font-size:13px;letter-spacing:.08em;text-transform:uppercase;color:#7a5c12;font-weight:600">{etiqueta}</div>'
         f'<div style="font-size:28px;line-height:1.25;margin-top:4px">{pregunta}</div></div>'
         f'<b style="{TONOS[tono]};font-family:Inter,sans-serif;font-size:15px;white-space:nowrap">{veredicto}</b></div>')


def meta(texto):
    html('<div style="display:flex;flex-wrap:wrap;border:1px solid #d8d2c2;background:#fff;margin:0 0 20px;'
         'max-width:1000px"><div style="flex:1 1 100%;padding:14px 20px;border-left:5px solid #7a5c12">'
         f'<div style="{ETQ.format(mb=4)}">Meta, escrita antes de entrenar</div>'
         f'<div style="font-size:19px;line-height:1.35">{texto}</div></div></div>')


def tarjetas(predice, predice_nota, variables, vars_nota, modelos, mod_nota="★ el de mejor nota", titulo="Qué predice"):
    """Tres tarjetas: qué se predice, con qué variables y con qué modelos (el mejor, resaltado)."""
    mejor = "background:#7a5c12;border-color:#7a5c12;color:#fff"
    chips_v = "".join(f'<span style="{CHIP.format(extra="")}">{v}</span>' for v in variables)
    chips_m = "".join(f'<span style="{CHIP.format(extra=mejor)}">★ {m[:-1]}</span>' if m.endswith("*")
                      else f'<span style="{CHIP.format(extra="")}">{m}</span>' for m in modelos)
    nota_p = f'<div style="{NOTA}">{predice_nota}</div>' if predice_nota else ""
    html('<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px;margin:0 0 20px;'
         'max-width:1000px">'
         f'<div style="{TARJ}"><div style="{ETQ.format(mb=10)}">{titulo}</div>'
         f'<div style="font-size:17px;line-height:1.4">{predice}</div>{nota_p}</div>'
         f'<div style="{TARJ}"><div style="{ETQ.format(mb=10)}">Variables</div>'
         f'<div style="display:flex;flex-wrap:wrap;gap:8px">{chips_v}</div><div style="{NOTA}">{vars_nota}</div></div>'
         f'<div style="{TARJ}"><div style="{ETQ.format(mb=10)}">Modelos</div>'
         f'<div style="display:flex;flex-wrap:wrap;gap:8px">{chips_m}</div><div style="{NOTA}">{mod_nota}</div></div></div>')


def cifras(lista):
    """Cifras clave. Cada una es (valor, explicación, es_la_del_mejor_modelo)."""
    items = "".join(
        f'<div style="border-left:3px solid #7a5c12;padding:6px 10px 6px 14px;{"background:#f4e7bd" if m else ""}">'
        f'<div style="font-size:32px;line-height:1.1">{v}</div>'
        f'<div style="font-size:14px;color:#5d574a;font-family:Inter,sans-serif;margin-top:2px">'
        f'{"★ " if m else ""}{t}</div></div>' for v, t, m in lista)
    html('<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:20px;margin-bottom:22px;'
         f'max-width:1000px">{items}</div>')


def figura(nombre, alt, maxh=None, extra=""):
    alto = f"max-height:{maxh}px;" if maxh else ""
    html(f'<div style="background:#fff;border:1px solid #d8d2c2;padding:14px;text-align:center;{extra}">'
         f'<img src="data:image/png;base64,{img64(nombre)}" alt="{alt}" style="max-width:100%;{alto}height:auto"></div>')


def pie(texto):
    html(f'<p style="margin:12px 0 0;font-size:15px;color:#5d574a;font-family:Inter,sans-serif;max-width:820px">{texto}</p>')


def titulo(texto, mb=16):
    html(f'<h2 style="margin:0 0 {mb}px;font-size:32px;font-weight:600">{texto}</h2>')


def barra(pct, resaltar=True):
    color = "#7a5c12" if resaltar else "#c9bf9f"
    pct = max(1, min(100, pct))
    return f'<div style="background:#ece6d4;border-radius:2px"><div style="height:10px;border-radius:2px;width:{pct:.1f}%;background:{color}"></div></div>'


def etiqueta(texto, mt=18):
    html(f'<div style="margin-top:{mt}px;font-family:Inter,sans-serif;font-size:13px;letter-spacing:.06em;'
         f'text-transform:uppercase;color:#6b6455">{texto}</div>')


def fichas(rotulo, opciones, clave, defecto=None):
    """Fichas (chips) de una sola opción, como en el diseño. Siempre hay una elegida."""
    opciones = list(opciones)
    defecto = defecto if defecto in opciones else opciones[0]
    st.session_state.setdefault(clave, defecto)
    etiqueta(rotulo, 10)
    elegida = st.pills(rotulo, opciones, selection_mode="single", key=clave, label_visibility="collapsed")
    if elegida is None:
        st.session_state[clave] = defecto
        return defecto
    return elegida


# ---------------------------------------------------------------- menú lateral (orden de la sustentación)
PAGINAS = ["1. Inicio", "2. Los datos", "3. Cómo lo hicimos", "4. Regresión · H1, H4, H5", "5. Clasificación · H2",
           "6. Agrupamiento · H3", "7. Personal técnico · H6", "8. Revisiones y costo",
           "9. Conclusiones y trabajo futuro", "10. Simulador"]
with st.sidebar:
    st.markdown('<div style="font-family:\'Source Serif 4\',Georgia,serif;font-size:19px;font-weight:600;line-height:1.3">'
                'Daño digital tras el terremoto</div>'
                '<div style="font-family:\'Source Serif 4\',Georgia,serif;font-size:13px;color:#6b6455;margin:6px 0 20px">'
                'Grupo 5 · Modelos Analíticos · UPTC · Semestre II 2026</div>', unsafe_allow_html=True)
    pagina = st.radio("¿Qué quiere ver?", PAGINAS, label_visibility="collapsed")
    st.markdown('<div style="border-top:1px solid #d8d2c2;margin:20px 0 12px"></div>'
                '<div style="font-size:12.5px;color:#6b6455;line-height:1.5;font-family:Inter,system-ui,sans-serif">'
                'Datos: encuesta del MinTIC (2026) e IPM del DANE (2018). Incluye 600 entidades sintéticas con fines '
                'académicos.</div>', unsafe_allow_html=True)
num = int(pagina.split(".")[0])

# ---------------------------------------------------------------- 1-3. Inicio, datos y método (HTML del diseño, tal cual)
if num == 1:
    html((HTML / "inicio.html").read_text(encoding="utf-8"))
elif num == 2:
    html((HTML / "datos.html").read_text(encoding="utf-8"))
elif num == 3:
    html_completo((HTML / "flujo.html").read_text(encoding="utf-8"), 470)

# ---------------------------------------------------------------- 4. Regresión (H1, H4, H5)
elif num == 4:
    REG = {
        "H1": dict(
            pregunta="¿La pobreza explica la vulnerabilidad previa?", veredicto="No se cumplió", tono="no",
            meta="Que algún modelo supere a la regresión lineal básica por al menos +0,05 de R², en 8 de 10 repeticiones.",
            predice="Índice de vulnerabilidad, de 0 a 5",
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
            predice="% de servicios afectados, de 0 a 100",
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
            predice="Los dos objetivos anteriores",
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
    tarjetas(d["predice"], "", d["variables"], d["vn"], d["modelos"])
    cifras(d["cifras"])
    figura(d["fig"], "Gráfica de la hipótesis", maxh=400)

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
        figura("clf_05_barras_modelos.png", "Barras con la nota promedio de cada modelo", maxh=420)
        pie("Nota promedio en los 50 simulacros. La línea corta es cuánto varía (± 1 desviación) y la roja, la meta de 0,55.")
    with t2:
        figura("clf_01_comparacion_modelos.png", "Cajas con la nota de cada modelo en los 50 simulacros", maxh=420)
        pie("Cada caja resume las 50 notas de un modelo: la raya del medio es la nota típica y el ancho muestra cuánto varía.")
    with t3:
        figura("clf_03_importancia.png", "Importancia de las variables", maxh=420)
        pie("Qué preguntas de la encuesta pesan más en la predicción.")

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
    figura("agr_04_pca_grande.png", "Las entidades en un plano, coloreadas por grupo", maxh=520, extra="margin-bottom:36px")
    figura("agr_05_perfil_grande.png", "Perfil de cada grupo")

# ---------------------------------------------------------------- 7. Personal técnico (H6)
elif num == 7:
    cabecera("Personal técnico · H6", "Sin personal TIC, ¿hay más respuestas «no se sabe»?", "Se cumplió", "ok")
    meta("Que las entidades sin personal TIC tengan más respuestas «no se sabe», con diferencia significativa y que se "
         "mantenga sin el bloque.")
    html('<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px;margin:0 0 20px;max-width:1000px">'
         f'<div style="{TARJ}"><div style="{ETQ.format(mb=10)}">Qué compara</div>'
         '<div style="font-size:17px;line-height:1.4">Entidades con y sin personal TIC suficiente</div></div>'
         f'<div style="{TARJ}"><div style="{ETQ.format(mb=10)}">Variables</div><div style="display:flex;flex-wrap:wrap;gap:8px">'
         f'<span style="{CHIP.format(extra="")}">% de «no se ha podido determinar»</span>'
         f'<span style="{CHIP.format(extra="")}">Personal TIC suficiente</span></div></div>'
         f'<div style="{TARJ}"><div style="{ETQ.format(mb=10)}">Pruebas</div><div style="display:flex;flex-wrap:wrap;gap:8px">'
         f'<span style="{CHIP.format(extra="")}">Kruskal-Wallis</span><span style="{CHIP.format(extra="")}">Mann-Whitney</span>'
         f'<span style="{CHIP.format(extra="")}">Cliff delta</span></div>'
         f'<div style="{NOTA}">Pruebas estadísticas, no un modelo</div></div></div>')
    cifras([("Sí", "Las entidades sin personal TIC responden «no se sabe» más seguido", False),
            ("Sí", "La diferencia se mantiene sin el bloque de Risaralda", False)])
    figura("h6_01_personal_no_se_sabe.png", "Personal afectado y respuestas no se sabe", maxh=400)

# ---------------------------------------------------------------- 8. Revisiones y costo
elif num == 8:
    titulo("Revisiones y costo", 14)
    t1, t2 = st.tabs(["Valores atípicos", "Costo de los modelos"])
    with t1:
        figura("atip_02_boxplots_grande.png", "Valores atípicos")
        pie("Los atípicos son entidades muy golpeadas, no errores. No se tocan: recortarlos da el mismo resultado (0,712).")
    with t2:
        figura("costo_02_modelos_grande.png", "Costo de los modelos")
        pie("El Random Forest es 8 veces más lento y 170 veces más pesado que la logística, pero acierta 0,057 más. "
            "Entrena en medio segundo.")

# ---------------------------------------------------------------- 9. Conclusiones y trabajo futuro
elif num == 9:
    html((HTML / "conclusiones.html").read_text(encoding="utf-8"))

# ---------------------------------------------------------------- 10. Simulador
else:
    titulo("Simulador", 14)
    coma = lambda v, n=1: f"{float(v):.{n}f}".replace(".", ",")
    modo = st.radio("Modelo", ["Regresión", "Clasificación", "Agrupamiento"], horizontal=True, label_visibility="collapsed")
    izq, der = st.columns([1.15, 1], gap="large")

    def panel(contenido):
        with der:
            html('<div style="background:#fff;border:1px solid #d8d2c2;border-top:3px solid #7a5c12;padding:22px 26px">'
                 f'{contenido}</div>')

    if modo in ("Regresión", "Clasificación"):
        with izq:
            deps = sorted(base.departamento.unique())
            dep = fichas("Departamento", deps, "s_dep", deps[0])
            tipos = sorted(base.tipo_entidad_g.unique())
            tipo = fichas("Tipo de entidad", tipos, "s_tipo", tipos[0])
            cont = fichas("Riesgo de continuidad", ["No.", "Sí, existe riesgo, pero la operación continúa.",
                                                    "Sí, afecta actualmente la operación.", "No se ha podido determinar."],
                          "s_cont")
            conect = fichas("Conectividad", ["Normal.", "Degradada o inestable.",
                                             "Disponible únicamente mediante mecanismos alternativos.", "Sin conectividad."],
                            "s_conect")
            energia = fichas("Energía estable", ["Sí, normal.", "Sí, pero intermitente.", "No."], "s_energia")
            sist = fichas("Sistemas de información", ["Operativo.", "Operativo con afectaciones.", "Fuera de servicio.",
                                                      "No aplica o no se ha podido determinar."], "s_sist")
            pers = fichas("Personal afectado", ["No.", "Parcialmente.", "Sí."], "s_pers")
            colcert = fichas("Requiere COLCERT", ["No.", "En evaluación.", "Sí."], "s_colcert")
            etiqueta("Municipio")
            muns = sorted(base[base.departamento == dep].municipio.unique())
            if st.session_state.get("s_mun") not in muns:
                st.session_state["s_mun"] = muns[0]
            mun = st.select_slider("Municipio", options=muns, key="s_mun", label_visibility="collapsed")
            ipm = float(base[(base.departamento == dep) & (base.municipio == mun)].ipm.mean())
            etiqueta("Pobreza del municipio (IPM)")
            html(f'<div style="display:flex;align-items:baseline;gap:10px;margin-top:4px"><span style="font-size:34px;line-height:1.1">'
                 f'{coma(ipm)} %</span><span style="font-family:Inter,sans-serif;font-size:13px;color:#6b6455">'
                 f'promedio de la muestra: {coma(base.ipm.mean())} %</span></div><div style="margin-top:6px">{barra(ipm)}</div>')
        dato = {"departamento": dep, "tipo_entidad_g": tipo, "riesgo_continuidad": cont, "estado_conectividad": conect,
                "energia_estable": energia, "est_sistemas_info": sist, "personal_afectado": pers,
                "requiere_colcert": colcert, "ipm": ipm}

        def fila(obj):
            X = fila_tipica(obj).copy()
            for k, v in dato.items():
                if k in X.columns and not (obj == "indice" and k == "energia_estable"):
                    X.loc[0, k] = v
            return X

        ROT = 'font-family:Inter,sans-serif;font-size:14px;color:#5d574a'
        if modo == "Regresión":
            ind = float(np.clip(cargar_modelo("indice").predict(fila("indice"))[0], 0, 5))
            serv = float(np.clip(cargar_modelo("servicios").predict(fila("servicios"))[0], 0, 100))
            panel(f'<div style="{ROT}">Índice de vulnerabilidad (0 a 5)</div>'
                  f'<div style="font-size:44px;line-height:1.1;margin:4px 0 8px">{coma(ind, 2)}</div>'
                  f'<div style="margin-bottom:26px">{barra(ind / 5 * 100)}</div>'
                  f'<div style="{ROT}">Servicios afectados</div>'
                  f'<div style="font-size:44px;line-height:1.1;margin:4px 0 8px">{serv:.0f} %</div>{barra(serv)}')
        else:
            mod = cargar_modelo("clasificacion")
            p = pd.Series(mod.predict_proba(fila("clasificacion"))[0], index=mod.classes_).reindex(NIVELES) * 100
            filas = "".join(
                f'<div style="margin-bottom:12px"><div style="display:flex;justify-content:space-between;'
                f'font-family:Inter,sans-serif;font-size:14px;margin-bottom:4px"><span>{n}</span><span>{coma(v)} %</span></div>'
                f'{barra(v, v == p.max())}</div>' for n, v in p.items())
            panel(f'<div style="{ROT}">Nivel de afectación más probable</div>'
                  f'<div style="font-size:38px;line-height:1.15;margin:4px 0 18px">{p.idxmax()}</div>{filas}')
    else:
        K = cargar_centros()
        etiquetas = ["Conectividad", "Energía", "Estado de los sistemas", "Estado de la infraestructura", "Personal afectado"]
        defectos = ["Normal.", "Normal", "Sin determinar", "Sin determinar", "No."]
        nombres_num = ["Servicios afectados", "Sistemas afectados", "Infraestructura afectada"]
        valores = {}
        nums = []
        with izq:
            for i, c in enumerate(K["cat"]):
                valores[c] = fichas(etiquetas[i], K["cats"][i], f"k_{c}", defectos[i])
            for i, c in enumerate(K["NUM"]):
                lo, hi = K["rangos"][c]
                nums.append(fichas(nombres_num[i], list(range(int(lo), int(min(hi, 10)) + 1)), f"k_{c}", 0))
        x = [(nums[i] - K["mean"][i]) / K["scale"][i] for i in range(len(nums))]
        for i, c in enumerate(K["cat"]):
            x += [1.0 if valores[c] == o else 0.0 for o in K["cats"][i]]
        d = np.array([np.sqrt(np.sum((np.array(ce) - np.array(x)) ** 2)) for ce in K["centros"]])
        g = int(d.argmin())
        filas = "".join(
            f'<div style="margin-bottom:12px"><div style="display:flex;justify-content:space-between;'
            f'font-family:Inter,sans-serif;font-size:14px;margin-bottom:4px"><span>Grupo {i + 1} ({K["tam"][i]})</span>'
            f'<span>distancia {coma(v, 2)}</span></div>{barra(100 * (1 - (v - d.min()) / (d.max() or 1)), i == g)}</div>'
            for i, v in enumerate(d))
        panel('<div style="font-family:Inter,sans-serif;font-size:14px;color:#5d574a">Grupo asignado</div>'
              f'<div style="font-size:44px;line-height:1.1;margin:4px 0 18px">Grupo {g + 1}</div>{filas}')
