<h1 align="center">Morosidad Bancaria</h1>
<p align="center"><strong>Modelo de riesgo de crédito en Python con tablero en Power BI</strong></p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/pandas-150458?style=flat-square&logo=pandas&logoColor=white" alt="pandas">
  <img src="https://img.shields.io/badge/scikit--learn-F7931E?style=flat-square&logo=scikitlearn&logoColor=white" alt="scikit-learn">
  <img src="https://img.shields.io/badge/Jupyter-F37626?style=flat-square&logo=jupyter&logoColor=white" alt="Jupyter">
  <img src="https://img.shields.io/badge/Power%20BI-F2C811?style=flat-square&logo=powerbi&logoColor=black" alt="Power BI">
</p>

Este repositorio contiene el **proyecto completo de análisis de morosidad crediticia**, desarrollado en Python, Power BI y herramientas de IA.  
Su objetivo es **predecir la probabilidad de que un cliente incurra en mora** mediante el uso de modelos supervisados, y generar automáticamente reportes visuales e informes ejecutivos.

---

## Estructura del proyecto

| Carpeta / Archivo | Descripción |
|--------------------|-------------|
| **proyecto_morosidad.ipynb** | Cuaderno principal de análisis y modelamiento en Python. Incluye limpieza de datos, balanceo con SMOTE, entrenamiento de modelos (Regresión Logística, Árbol de Decisión, Bosque Aleatorio) y evaluación con métricas AUC-ROC, F1 y precisión. |
| **Funciones.py** | Funciones auxiliares: lectura de los Excel, normalización de nombres y tipos, creación de las tablas `train`, `test` y `sample` en SQLite y categorías de riesgo, edad e ingreso para Power BI. |
| **prompt.py** | Archivo que utiliza la **API de OpenAI o Groq** para generar automáticamente análisis de texto y descripciones basadas en los resultados. Permite crear reportes automáticos y resúmenes ejecutivos en texto plano o integrarlos con PowerPoint. |
| **morosidad.pbix** | Archivo de **Power BI** con las visualizaciones del proyecto: distribución de morosos, ingresos promedio, dispersión edad-ingreso y ranking de variables más influyentes. |
| **powerpoint.py** | Script que genera automáticamente un **PowerPoint con los resultados y gráficos**, a partir de las imágenes de `PowerBIimage/` y las cifras del cuaderno (`python powerpoint.py`). |
| **PowerBIimage/** | Imágenes que usa `powerpoint.py` para el informe. El cuaderno guarda las suyas en `PowerBI/`; si lo vuelves a ejecutar, copia ahí las nuevas para actualizar el informe. |
| **estilo_marca.py** | Paleta, tipografía (IBM Plex Serif e IBM Plex Sans) y estilo de matplotlib de la marca. Lo usan el cuaderno y `powerpoint.py`. |
| **assets/** | Símbolo de la marca y fuentes IBM Plex en TTF (licencia OFL). Para que el PowerPoint se vea con la tipografía correcta, instala las fuentes de `assets/fuentes/`. |
| **comentarios.py** | Documenta brevemente las secciones del cuadernillo e indica en qué función o celda está cada análisis. |
| **tests/** | Pruebas con pytest de las funciones de limpieza, categorías, prompt e informe. |

---


Descripción general del proyecto

El proyecto **“Análisis de Morosidad Bancaria”** busca determinar los factores socioeconómicos y financieros que influyen en la probabilidad de que un cliente entre en mora.  
Se realiza mediante las siguientes etapas:

1. **Preprocesamiento:** separación entrenamiento/prueba, imputación de nulos, estandarización y balanceo con SMOTE, todo ajustado solo con el conjunto de entrenamiento.  
2. **Modelamiento:** comparación entre modelos supervisados (`Regresión Logística`, `Árbol de Decisión`, `Bosque Aleatorio`).  
3. **Evaluación:** métricas de rendimiento (Precisión, Recall, F1-score y AUC-ROC).  
4. **Visualización:** análisis de resultados en Power BI.  
5. **Automatización:** generación automática de reportes con IA (prompt.py + powerpoint.py).  

---

## Requisitos

Python 3.11 o superior con `pandas`, `numpy`, `openpyxl`, `xlrd`, `scikit-learn`, `imbalanced-learn`, `matplotlib`, `seaborn`, `joblib`, `python-pptx`, `Pillow`, `openai` y `python-dotenv`.

## Cómo usar la API (Groq / OpenAI)

1. Crea un archivo `.env` en la raíz del proyecto (ya está en `.gitignore`) con tu clave:
   ```bash
   GROQ_API_KEY="tu_clave_aqui"
   ```
2. Ejecuta `python prompt.py`. Envía a la API solo los nombres de las columnas y el conteo de morosos y no morosos, nunca filas de clientes. El resultado se guarda en `PowerBI/insight_openai.txt`.

## Pruebas

```bash
pip install -r requirements-dev.txt
pytest
```

## Contacto

**Esteban Nieto** · [GitHub](https://github.com/esteban-nieto) · [LinkedIn](https://www.linkedin.com/in/esteban-nieto-84853234a)
