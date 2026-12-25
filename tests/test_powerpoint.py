import pytest

pytest.importorskip("pptx")
pytest.importorskip("PIL")

import powerpoint  # noqa: E402


def test_vinetas_une_lineas_partidas():
    texto = """
    • Primera idea
      que sigue aquí.
    • Segunda idea
    """
    assert powerpoint.vinetas(texto) == ["Primera idea que sigue aquí.", "Segunda idea"]


def test_texto_sin_vinetas_es_un_solo_item():
    assert powerpoint.vinetas("Una línea\notra línea") == ["Una línea otra línea"]


def test_lecturas_corresponden_a_imagenes_existentes():
    assert set(powerpoint.LECTURAS) <= set(powerpoint.IMAGES)


def test_rgb_acepta_numeral():
    assert str(powerpoint.rgb("#0F2B46")) == "0F2B46"


def test_genera_el_informe_completo(tmp_path):
    from pptx import Presentation

    salida = powerpoint.generar(tmp_path)
    assert (tmp_path / "Informe_Morosidad.pptx").exists()
    assert len(Presentation(salida).slides) == 13
    # Generar dos veces no debe acumular diapositivas
    powerpoint.generar(tmp_path)
    assert len(Presentation(salida).slides) == 13
