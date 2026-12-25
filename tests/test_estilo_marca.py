import pytest

import estilo_marca as marca


def test_fuentes_de_la_marca_estan_en_assets():
    nombres = {p.name for p in marca.CARPETA_FUENTES.glob("*.ttf")}
    assert {"IBMPlexSans-Regular.ttf", "IBMPlexSerif-Bold.ttf"} <= nombres


def test_degradado_devuelve_n_tonos():
    pytest.importorskip("matplotlib")
    assert len(marca.degradado(1)) == 1
    assert len(marca.degradado(5)) == 5
