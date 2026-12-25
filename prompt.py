import os
import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data.sqlite"
SALIDA = BASE_DIR / "PowerBI" / "insight_openai.txt"
MODELO = "openai/gpt-oss-120b"


def leer_resumen(db_path=DB_PATH):
    if not Path(db_path).exists():
        raise FileNotFoundError(f"No existe {db_path}. Ejecuta primero el cuaderno para crear la base.")
    with closing(sqlite3.connect(db_path)) as conn:
        columnas = list(pd.read_sql("SELECT * FROM train LIMIT 0", conn).columns)
        distribucion = pd.read_sql(
            'SELECT "morosidad_en_2_años" AS clase, COUNT(*) AS clientes FROM train GROUP BY 1 ORDER BY 1', conn
        )
    return columnas, distribucion


def construir_prompt(columnas, distribucion):
    total = int(distribucion["clientes"].sum())
    lineas = [
        f"- clase {row.clase}: {int(row.clientes)} clientes ({row.clientes / total:.1%})"
        for row in distribucion.itertuples()
    ] if total else ["- sin registros"]
    return f"""
Analiza la base de datos de morosidad crediticia con las siguientes variables:
{', '.join(columnas)}.

Distribución de la variable objetivo morosidad_en_2_años (1 = entró en mora):
{chr(10).join(lineas)}

1. Resume la distribución de morosos vs no morosos.
2. Identifica las variables que parecen más influyentes.
3. Sugiere tres tipos de visualizaciones útiles para Power BI.
4. Propón un resumen ejecutivo de los hallazgos.
"""


def main():
    from dotenv import load_dotenv
    from openai import OpenAI

    load_dotenv(BASE_DIR / ".env")
    api_key = os.environ.get("GROQ_API_KEY") or os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise SystemExit("Falta GROQ_API_KEY en el archivo .env")

    client = OpenAI(base_url="https://api.groq.com/openai/v1", api_key=api_key)
    columnas, distribucion = leer_resumen()
    response = client.responses.create(model=MODELO, input=construir_prompt(columnas, distribucion))

    SALIDA.parent.mkdir(exist_ok=True)
    SALIDA.write_text(response.output_text, encoding="utf-8")
    print(f"Análisis automático completado y guardado en {SALIDA.relative_to(BASE_DIR)}")


if __name__ == "__main__":
    main()
