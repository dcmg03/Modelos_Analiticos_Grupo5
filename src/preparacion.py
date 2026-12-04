"""
Receta de preparación compartida por los modelos (paso 9).

Aquí NO se entrena ningún modelo. Solo se define:
  1. Qué columnas entran a cada modelo (y cuáles se excluyen y por qué).
  2. Cómo se preparan (imputar, escalar, codificar), en tres versiones:
       - "original":     todas las preguntas de selección como categorías (one-hot).
       - "transformada": las 7 preguntas con escala natural pasan a números 0, 1, 2...
                         y la respuesta "no se sabe" queda como un indicador aparte.
       - "transformada_completa": lo anterior + logaritmo en los conteos
                         (n_sistemas_afectados, n_infra_afectada) + IPM por rangos (bajo/medio/alto,
                         con los cortes aprendidos del entrenamiento). Se usa en la regresión (H5).
     Todas usan LAS MISMAS variables; solo cambia la forma de codificarlas (regla de la H5).
  3. La validación cruzada repetida por grupos que usarán MA_07, MA_08 y MA_09.

Todo lo que "aprende" algo de los datos (medianas, medias, categorías) vive dentro del
pipeline, así que se ajusta solo con los datos de entrenamiento de cada pliegue.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import StratifiedGroupKFold, GroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, KBinsDiscretizer, OneHotEncoder, StandardScaler

RAIZ = Path(__file__).resolve().parents[1]
SEMILLA = 2026

# ---------------------------------------------------------------------------
# 1. Objetivos y columnas que nunca entran a un modelo
# ---------------------------------------------------------------------------
OBJETIVOS = {
    "clasificacion": "nivel_afectacion",
    "indice": "indice_vulnerabilidad",
    "servicios": "pct_servicios_afectados",
}

# Identificación o control: sirven para ubicar la fila, no para predecir.
NO_MODELO = [
    "id", "razon_social", "cod_mpio", "ipm_asignado", "fecha_respuesta", "duracion_min",
    "bloque_repetido", "grupo_patron", "tipo_bloque",
    # Se reemplazan por una versión más útil:
    "municipio",        # 108 municipios con pocas entidades cada uno; el territorio entra con departamento + IPM
    "tipo_entidad",     # se usa la agrupada tipo_entidad_g (4 grupos)
    "energia_g",        # es la misma pregunta que energia_estable, agrupada; se deja la original
    # Descriptivas del objetivo 2 (son las piezas con que se calcula el porcentaje):
    "n_servicios_afectados", "n_servicios_evaluados",
]

# Lo que cada modelo NO puede ver porque contiene la respuesta (fuga).
EXCLUIR_POR_OBJETIVO = {
    "clasificacion": [],
    # Los 5 componentes con que se suma el índice. Se quitan TODOS los tipos de conexión
    # (no solo la fibra), porque marcar "solo satelital" ya delata que no hay fibra:
    "indice": ["energia_estable", "poliza_seguro", "mecanismos_contingencia", "personal_suficiente",
               "tipo_conexion__fibra_optica", "tipo_conexion__internet_movil_3g_4g_o_5g",
               "tipo_conexion__microondas", "tipo_conexion__no_sabe", "tipo_conexion__otro",
               "tipo_conexion__radioenlace", "tipo_conexion__satelital"],
    # Las 7 preguntas con que se calcula el porcentaje, la pregunta que dice lo mismo
    # y el % de "no se sabe" (que cuenta, entre otras, esas mismas 7 preguntas):
    "servicios": ["est_sistemas_info", "est_correo", "est_pagina_web", "est_nube",
                  "est_servidores", "est_pqrsdf", "est_financieros",
                  "servicio_esencial_afectado", "pct_no_determinado"],
}

# ---------------------------------------------------------------------------
# 2. Escalas para la versión transformada (references/escalas_ordinales.csv)
# ---------------------------------------------------------------------------
_escalas = pd.read_csv(RAIZ / "references" / "escalas_ordinales.csv", dtype=str)
ESCALAS = {}
for pregunta, filas in _escalas.groupby("pregunta", sort=False):
    ESCALAS[pregunta] = {r: (np.nan if c == "desconocido" else float(c))
                         for r, c in zip(filas["respuesta"], filas["codigo"])}


def a_escala(X):
    """Cambia cada respuesta por su número en la escala. 'No se sabe' queda vacío (NaN)
    para que el imputador lo marque con su propio indicador. No aprende nada de los datos."""
    X = pd.DataFrame(X).copy()
    for col in X.columns:
        X[col] = X[col].map(ESCALAS[col]).astype(float)
    return X


# ---------------------------------------------------------------------------
# 3. Qué columnas entran a cada modelo
# ---------------------------------------------------------------------------
CONTEOS = ["n_sistemas_afectados", "n_infra_afectada"]


def columnas_modelo(base, objetivo, quitar=(), solo=None):
    """Devuelve (numericas, categoricas) para el objetivo indicado.
    quitar: columnas que se sacan además (importancia por eliminación, H4).
    solo:   si se da, únicamente esas columnas (modelo de la H1: ipm + departamento + tipo)."""
    fuera = set(NO_MODELO) | set(OBJETIVOS.values()) | set(EXCLUIR_POR_OBJETIVO[objetivo]) | set(quitar)
    usadas = [c for c in base.columns if c not in fuera]
    if solo is not None:
        usadas = [c for c in usadas if c in solo]
    numericas = [c for c in usadas if pd.api.types.is_numeric_dtype(base[c])]
    categoricas = [c for c in usadas if c not in numericas]
    return numericas, categoricas


def crear_preprocesador(base, objetivo, version="original", quitar=(), solo=None):
    """Arma el ColumnTransformer igual que en el notebook de clase (sección 4).

    version="original":     ordinales -> one-hot, como cualquier categoría.
    version="transformada": ordinales -> número 0,1,2... + indicador de "no se sabe".
    """
    numericas, categoricas = columnas_modelo(base, objetivo, quitar, solo)

    rama_numerica = Pipeline([
        ("imputar", SimpleImputer(strategy="median")),
        ("escalar", StandardScaler()),
    ])
    rama_categorica = Pipeline([
        ("imputar", SimpleImputer(strategy="most_frequent")),
        ("codificar", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
    ])

    if version == "original":
        ramas = [("num", rama_numerica, numericas),
                 ("cat", rama_categorica, categoricas)]
    elif version in ("transformada", "transformada_completa"):
        ordinales = [c for c in categoricas if c in ESCALAS]
        resto = [c for c in categoricas if c not in ESCALAS]
        rama_ordinal = Pipeline([
            ("a_numero", FunctionTransformer(a_escala, feature_names_out="one-to-one")),
            ("imputar", SimpleImputer(strategy="median", add_indicator=True)),
            ("escalar", StandardScaler()),
        ])
        ramas = [("num", rama_numerica, numericas),
                 ("ord", rama_ordinal, ordinales),
                 ("cat", rama_categorica, resto)]
        if version == "transformada_completa":
            conteos = [c for c in numericas if c in CONTEOS]
            ipm = [c for c in numericas if c == "ipm"]
            resto_num = [c for c in numericas if c not in CONTEOS and c != "ipm"]
            rama_log = Pipeline([
                ("imputar", SimpleImputer(strategy="median")),
                ("logaritmo", FunctionTransformer(np.log1p, feature_names_out="one-to-one")),
                ("escalar", StandardScaler()),
            ])
            rama_rangos = Pipeline([
                ("imputar", SimpleImputer(strategy="median")),
                ("rangos", KBinsDiscretizer(n_bins=3, strategy="quantile", encode="onehot-dense",
                                            quantile_method="averaged_inverted_cdf")),
            ])
            ramas = [("num", rama_numerica, resto_num), ("log", rama_log, conteos),
                     ("ipm_rangos", rama_rangos, ipm)] + ramas[1:]
    else:
        raise ValueError("version debe ser 'original', 'transformada' o 'transformada_completa'")

    return ColumnTransformer(ramas)


class RecortarAtipicos(BaseEstimator, TransformerMixin):
    """Prueba de sensibilidad de MA_11 (NO es parte de los modelos finales).

    Aprende, solo con el entrenamiento, los límites del criterio IQR de cada columna
    (Q1 - k*IQR y Q3 + k*IQR) y recorta los valores que se pasen de esos límites.
    Solo se aplica a las columnas continuas o de conteo que se le indiquen; las
    columnas 0/1 no se tocan (con ellas el IQR sería 0 y recortaría todos los 1)."""

    def __init__(self, columnas, k=1.5):
        self.columnas = columnas
        self.k = k

    def fit(self, X, y=None):
        q1 = X[self.columnas].quantile(0.25)
        q3 = X[self.columnas].quantile(0.75)
        iqr = q3 - q1
        self.inferior_ = q1 - self.k * iqr
        self.superior_ = q3 + self.k * iqr
        return self

    def transform(self, X):
        X = X.copy()
        for c in self.columnas:
            X[c] = X[c].clip(self.inferior_[c], self.superior_[c])
        return X


# ---------------------------------------------------------------------------
# 4. Datos de cada modelo y validación cruzada repetida
# ---------------------------------------------------------------------------
def grupos(base):
    """Grupo de cada fila: las copias del bloque comparten grupo_patron;
    las demás entidades son un grupo de una sola fila (su propio id)."""
    return base["grupo_patron"].fillna(-base["id"]).astype(int)


def cargar_conjuntos(objetivo):
    """Lee la base y la división guardada en MA_06. Devuelve X_train, X_test, y_train, y_test,
    g_train (grupos) y la base de entrenamiento completa (para saber qué filas son del bloque)."""
    base = pd.read_csv(RAIZ / "data" / "processed" / "base_modelos.csv")
    particion = pd.read_csv(RAIZ / "data" / "processed" / "particion.csv")
    base = base.merge(particion, on="id", validate="one_to_one")
    y_col = OBJETIVOS[objetivo]
    base = base.dropna(subset=[y_col]).reset_index(drop=True)   # sin objetivo no se puede aprender
    tr = base[base["particion"] == "entrenamiento"].reset_index(drop=True)
    te = base[base["particion"] == "prueba"].reset_index(drop=True)
    X_cols = [c for c in base.columns if c not in (y_col, "particion")]
    return (tr[X_cols], te[X_cols], tr[y_col], te[y_col], grupos(tr), tr)


def cv_repetida(X, y, g, objetivo, n_pliegues=5, n_repeticiones=10):
    """Lista de (indices_entrena, indices_valida) para 5 pliegues x 10 repeticiones.
    En cada repetición se barajan los grupos con otra semilla. Las copias de un mismo
    grupo nunca quedan a los dos lados. En clasificación, cada pliegue conserva la
    proporción de las 5 clases."""
    pliegues = []
    for r in range(n_repeticiones):
        if objetivo == "clasificacion":
            cv = StratifiedGroupKFold(n_splits=n_pliegues, shuffle=True, random_state=SEMILLA + r)
            pliegues += list(cv.split(X, y, g))
        else:
            cv = GroupKFold(n_splits=n_pliegues, shuffle=True, random_state=SEMILLA + r)
            pliegues += list(cv.split(X, y, g))
    return pliegues
