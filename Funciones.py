import sqlite3
import warnings
from pathlib import Path

import pandas as pd

OBJETIVO = "morosidad_en_2_años"

COLUMNAS_PREDICTORAS = [
    "uso_lineas_credito_no_garantizado",
    "edad",
    "veces_30_59_dias_mora",
    "relacion_deuda_ingresos",
    "ingreso_mensual",
    "num_lineas_credito_abiertas",
    "veces_90_dias_mora",
    "num_prestamos_hipotecarios",
    "veces_60_89_dias_mora",
    "num_dependientes",
]

COLUMNAS_ENTRENAMIENTO = ["id_cliente", OBJETIVO, *COLUMNAS_PREDICTORAS]

# cs-test viene sin la columna objetivo: el id quedó bajo el encabezado SeriousDlqin2yrs
COLUMNAS_PRUEBA = ["id_cliente", *COLUMNAS_PREDICTORAS]

SIN_DATO = "Sin dato"


def _read_excel_smart(path):
    path = Path(path)
    if path.suffix.lower() == ".xlsx":
        return pd.read_excel(path, engine="openpyxl")
    return pd.read_excel(path, engine="xlrd")


def _clean_table(df):
    """Normaliza nombres y tipos. No imputa: los nulos se tratan después del split."""
    df = df.copy()

    if df.shape[1] == 1:
        df = df.iloc[:, 0].astype(str).str.split(";", expand=True)

    if df.shape[1] == len(COLUMNAS_ENTRENAMIENTO):
        df.columns = COLUMNAS_ENTRENAMIENTO
    elif df.shape[1] == len(COLUMNAS_PRUEBA):
        df.columns = COLUMNAS_PRUEBA

    for col in COLUMNAS_ENTRENAMIENTO:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col].astype(str).str.replace(",", ".", regex=False), errors="coerce")

    # Sin etiqueta no se inventa un 0: queda como nulo
    if OBJETIVO in df.columns:
        df[OBJETIVO] = df[OBJETIVO].astype("Int64")

    return df


def build_sqlite_from_excels(resources_dir="Resources", db_path="data.sqlite"):
    resources = Path(resources_dir)
    files = {
        "train": resources / "cs-training.xlsx",
        "test": resources / "cs-test.xls",
        "sample": resources / "sampleEntry.xls",
    }

    faltantes = [str(p) for p in files.values() if not p.exists()]
    if faltantes:
        warnings.warn(f"No se encontraron: {', '.join(faltantes)}", stacklevel=2)

    conn = sqlite3.connect(db_path)
    try:
        tables = {}
        for name, path in files.items():
            if path.exists():
                df = _clean_table(_read_excel_smart(path))
                df["__source"] = name
                df.to_sql(name, conn, if_exists="replace", index=False)
                tables[name] = df
        # sample solo trae Id y Probability, no comparte columnas con train y test
        clientes = [tables[n] for n in ("train", "test") if n in tables]
        if clientes:
            all_df = pd.concat(clientes, ignore_index=True, sort=False)
            all_df.to_sql("all_data", conn, if_exists="replace", index=False)
    finally:
        conn.close()
    return db_path


def _con_sin_dato(categorias):
    return categorias.cat.add_categories(SIN_DATO).fillna(SIN_DATO).astype(str)


def categorizar_riesgo(score_pct):
    """score_pct en escala 0-100."""
    return _con_sin_dato(pd.cut(score_pct, bins=[-1, 33, 66, 100], labels=["Bajo", "Medio", "Alto"]))


def categorizar_edad(edad):
    """Espera la edad en años, no estandarizada."""
    return _con_sin_dato(pd.cut(edad, bins=[0, 25, 40, 60, 120], labels=["Joven", "Adulto", "Maduro", "Mayor"]))


def categorizar_ingreso(ingreso):
    """Espera el ingreso mensual en su escala original."""
    return _con_sin_dato(pd.cut(ingreso, bins=[-1, 2000, 5000, 10000, 1e12],
                                labels=["Bajo", "Medio", "Medio-Alto", "Alto"]))
