import sqlite3

import numpy as np
import pandas as pd
import pytest

from Funciones import (
    COLUMNAS_ENTRENAMIENTO,
    COLUMNAS_PRUEBA,
    OBJETIVO,
    SIN_DATO,
    _clean_table,
    build_sqlite_from_excels,
    categorizar_edad,
    categorizar_ingreso,
    categorizar_riesgo,
)

ENCABEZADO_KAGGLE = [
    "Unnamed: 0", "SeriousDlqin2yrs", "RevolvingUtilizationOfUnsecuredLines", "age",
    "NumberOfTime30-59DaysPastDueNotWorse", "DebtRatio", "MonthlyIncome",
    "NumberOfOpenCreditLinesAndLoans", "NumberOfTimes90DaysLate", "NumberRealEstateLoansOrLines",
    "NumberOfTime60-89DaysPastDueNotWorse", "NumberOfDependents",
]


def tabla_entrenamiento():
    return pd.DataFrame(
        [
            [1, 1, 0.76, 45, 2, 0.80, 9120.0, 13, 0, 6, 0, 2.0],
            [2, 0, 0.95, 40, 0, 0.12, np.nan, 4, 0, 0, 0, np.nan],
            [3, np.nan, 0.65, 38, 1, 0.08, 3042.0, 2, 1, 0, 0, 0.0],
        ],
        columns=ENCABEZADO_KAGGLE,
    )


def test_renombra_las_doce_columnas_de_entrenamiento():
    df = _clean_table(tabla_entrenamiento())
    assert list(df.columns) == COLUMNAS_ENTRENAMIENTO


def test_no_imputa_ni_inventa_etiquetas():
    df = _clean_table(tabla_entrenamiento())
    assert df["ingreso_mensual"].isna().sum() == 1
    assert df["num_dependientes"].isna().sum() == 1
    assert df[OBJETIVO].isna().sum() == 1
    assert str(df[OBJETIVO].dtype) == "Int64"
    assert df[OBJETIVO].dropna().tolist() == [1, 0]


def test_no_modifica_el_dataframe_original():
    original = tabla_entrenamiento()
    copia = original.copy()
    _clean_table(original)
    pd.testing.assert_frame_equal(original, copia)


def test_renombra_la_tabla_de_prueba_sin_objetivo():
    crudo = pd.DataFrame(
        [[1, 0.88, 43, 0, 0.17, 5700.0, 4, 0, 0, 0, 0.0]],
        columns=ENCABEZADO_KAGGLE[1:],
    )
    df = _clean_table(crudo)
    assert list(df.columns) == COLUMNAS_PRUEBA
    assert OBJETIVO not in df.columns
    assert df.loc[0, "id_cliente"] == 1


def test_separa_una_sola_columna_con_punto_y_coma_y_coma_decimal():
    filas = ["1;1;0,5;45;0;0,25;3000,5;3;0;1;0;2", "2;0;0,1;30;1;0,75;;5;0;0;0;0"]
    df = _clean_table(pd.DataFrame({"datos": filas}))
    assert list(df.columns) == COLUMNAS_ENTRENAMIENTO
    assert df.loc[0, "ingreso_mensual"] == pytest.approx(3000.5)
    assert df.loc[1, "relacion_deuda_ingresos"] == pytest.approx(0.75)
    assert pd.isna(df.loc[1, "ingreso_mensual"])
    assert df["edad"].tolist() == [45, 30]


def test_deja_intactas_tablas_con_otra_forma():
    sample = pd.DataFrame({"Id": [1, 2], "Probability": [0.1, 0.9]})
    df = _clean_table(sample)
    assert list(df.columns) == ["Id", "Probability"]


def test_construye_la_base_solo_con_entrenamiento(tmp_path):
    recursos = tmp_path / "Resources"
    recursos.mkdir()
    tabla_entrenamiento().to_excel(recursos / "cs-training.xlsx", index=False)
    db = tmp_path / "data.sqlite"

    with pytest.warns(UserWarning, match="No se encontraron"):
        build_sqlite_from_excels(resources_dir=recursos, db_path=db)

    with sqlite3.connect(db) as conn:
        tablas = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        train = pd.read_sql("SELECT * FROM train", conn)
        all_data = pd.read_sql("SELECT * FROM all_data", conn)

    assert tablas == {"train", "all_data"}
    assert len(train) == 3
    assert set(train["__source"]) == {"train"}
    assert list(all_data.columns) == COLUMNAS_ENTRENAMIENTO + ["__source"]


def test_sin_archivos_no_crea_tablas(tmp_path):
    db = tmp_path / "data.sqlite"
    with pytest.warns(UserWarning):
        build_sqlite_from_excels(resources_dir=tmp_path / "no_existe", db_path=db)
    with sqlite3.connect(db) as conn:
        assert conn.execute("SELECT count(*) FROM sqlite_master").fetchone()[0] == 0


def test_riesgo_por_tramos_incluye_los_extremos():
    score = pd.Series([0, 33, 33.01, 66, 66.01, 100, np.nan])
    assert categorizar_riesgo(score).tolist() == ["Bajo", "Bajo", "Medio", "Medio", "Alto", "Alto", SIN_DATO]


def test_edad_en_anios():
    edad = pd.Series([18, 25, 26, 40, 41, 60, 61, 99, np.nan])
    esperado = ["Joven", "Joven", "Adulto", "Adulto", "Maduro", "Maduro", "Mayor", "Mayor", SIN_DATO]
    assert categorizar_edad(edad).tolist() == esperado


def test_edad_estandarizada_no_cae_en_las_categorias():
    # Con z-scores casi todo queda en "Joven" o fuera de rango: el error que tenía el cuaderno
    z = pd.Series([-1.2, 0.05, 1.06])
    assert set(categorizar_edad(z)) <= {"Joven", SIN_DATO}


def test_ingreso_en_escala_original():
    ingreso = pd.Series([0, 2000, 2000.5, 5000, 9999, 10001, np.nan])
    esperado = ["Bajo", "Bajo", "Medio", "Medio", "Medio-Alto", "Alto", SIN_DATO]
    assert categorizar_ingreso(ingreso).tolist() == esperado


def test_categorias_devuelven_texto_y_conservan_el_indice():
    ingreso = pd.Series([1500.0, 7000.0], index=[10, 20])
    resultado = categorizar_ingreso(ingreso)
    assert list(resultado.index) == [10, 20]
    assert all(isinstance(v, str) for v in resultado)


def test_base_incluida_usa_los_nombres_esperados():
    from pathlib import Path

    db = Path(__file__).resolve().parent.parent / "data.sqlite"
    if not db.exists():
        pytest.skip("data.sqlite no está en el repositorio")
    with sqlite3.connect(db) as conn:
        columnas = [r[1] for r in conn.execute('PRAGMA table_info("train")')]
    assert columnas == COLUMNAS_ENTRENAMIENTO + ["__source"]
