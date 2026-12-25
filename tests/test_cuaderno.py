import ast
import json
import re
from pathlib import Path

CUADERNO = Path(__file__).resolve().parent.parent / "proyecto_morosidad.ipynb"
PATRON_CLAVE = re.compile(r"(gsk_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9_-]{20,}|ghp_[A-Za-z0-9]{20,}|github_pat_\w{20,})")


def celdas():
    return json.loads(CUADERNO.read_text(encoding="utf-8"))["cells"]


def test_celdas_de_codigo_son_python_valido():
    for i, celda in enumerate(celdas()):
        if celda["cell_type"] == "code":
            ast.parse("".join(celda["source"]), filename=f"celda {i}")


def test_sin_claves_en_codigo_ni_salidas_de_texto():
    for celda in celdas():
        partes = ["".join(celda["source"])]
        for salida in celda.get("outputs", []):
            partes.append("".join(salida.get("text", "")))
            partes.append("".join(salida.get("data", {}).get("text/plain", "")))
        assert not PATRON_CLAVE.search("\n".join(partes))


def test_categorias_se_calculan_sobre_valores_originales():
    codigo = "\n".join("".join(c["source"]) for c in celdas() if c["cell_type"] == "code")
    assert "df_out = X_prueba.copy()" not in codigo
    assert "categorizar_edad(" in codigo
