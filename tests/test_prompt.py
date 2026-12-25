import sqlite3

import pandas as pd
import pytest

from prompt import construir_prompt, leer_resumen


def test_prompt_incluye_columnas_y_distribucion():
    distribucion = pd.DataFrame({"clase": [0, 1], "clientes": [90, 10]})
    texto = construir_prompt(["edad", "ingreso_mensual"], distribucion)
    assert "edad, ingreso_mensual" in texto
    assert "clase 0: 90 clientes (90.0%)" in texto
    assert "clase 1: 10 clientes (10.0%)" in texto


def test_prompt_sin_registros_no_divide_por_cero():
    texto = construir_prompt(["edad"], pd.DataFrame({"clase": [], "clientes": []}))
    assert "sin registros" in texto


def test_leer_resumen_desde_sqlite(tmp_path):
    db = tmp_path / "data.sqlite"
    with sqlite3.connect(db) as conn:
        pd.DataFrame({"morosidad_en_2_años": [0, 0, 1], "edad": [30, 40, 50]}).to_sql("train", conn, index=False)
    columnas, distribucion = leer_resumen(db)
    assert columnas == ["morosidad_en_2_años", "edad"]
    assert distribucion["clientes"].tolist() == [2, 1]


def test_leer_resumen_sin_base(tmp_path):
    with pytest.raises(FileNotFoundError):
        leer_resumen(tmp_path / "falta.sqlite")
