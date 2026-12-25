
# ---------------------------------------------------------
# 1. Carga y limpieza de datos
# ---------------------------------------------------------

# Explicación:
# Aquí se importan los archivos originales y se normalizan
# nombres y tipos de las variables. Los nulos no se imputan aquí:
# se imputan en el cuaderno después de separar entrenamiento y prueba.

# Ir al código:
# data loading → funciones de limpieza
# archivo: Funciones.py, función _clean_table
# ruta: ./Funciones.py:37


# ---------------------------------------------------------
# 2. Construcción de la base SQLite
# ---------------------------------------------------------

# Explicación:
# Se toma la información de los excels originales y se genera 
# automáticamente la base de datos data.sqlite con las tablas:
# - train
# - test
# - sample
# - all_data

# Ir al código:
# archivo: Funciones.py, función build_sqlite_from_excels
# ruta: ./Funciones.py:60


# ---------------------------------------------------------
# 3. Análisis Exploratorio (EDA)
# ---------------------------------------------------------

# Incluye histogramas, boxplots y correlaciones generadas en:
# archivo: proyecto_morosidad.ipynb (sección EDA)

# Ruta sugerida:
# ./proyecto_morosidad.ipynb (buscar “Distribución”)

# Gráfico 1: Distribución de morosidad
# proyecto_morosidad.ipynb → celda 4


# ---------------------------------------------------------
# 4. Preprocesamiento del modelo
# ---------------------------------------------------------

# Contiene:
# - Separación entrenamiento/prueba
# - Imputación
# - Estandarización
# - SMOTE (balanceo, solo sobre entrenamiento)
# archivo: proyecto_morosidad.ipynb, celda 8


# ---------------------------------------------------------
# 5. Entrenamiento de Modelos
# ---------------------------------------------------------

# Modelos:
# - Regresión Logística
# - Árbol de Decisión
# - Bosque Aleatorio

# Entrenamiento de todos los modelos:
# archivo: proyecto_morosidad.ipynb, celdas 10 y 11


# ---------------------------------------------------------
# 6. Curvas ROC comparativas
# ---------------------------------------------------------

# Aquí se generan las curvas ROC y se calculan los AUC.
# archivo: proyecto_morosidad.ipynb, celdas 14 y 16


# ---------------------------------------------------------
# 7. Selección del mejor modelo
# ---------------------------------------------------------

# Se escoge el modelo con mayor AUC. En la última corrida el árbol
# de decisión (0,838) y el bosque aleatorio (0,836) quedaron casi empatados.
# archivo: proyecto_morosidad.ipynb, celda 16


# ---------------------------------------------------------
# 8. Generación de tabla para Power BI
# ---------------------------------------------------------

# Aquí se crean:
# - Probabilidades del modelo
# - Predicciones
# - Score de riesgo
# - Clasificación por riesgo, edad e ingreso (Funciones.py)
# tabla: test_modelado
# archivo: proyecto_morosidad.ipynb, celda 11


# ---------------------------------------------------------
# 9. Medidas DAX automáticas
# ---------------------------------------------------------

# Exportadas en:
# ruta: PowerBI/powerbi_medidas_dax.txt


# ---------------------------------------------------------
# 10. Exportación del PPT automático
# ---------------------------------------------------------

# Archivo:
# - Informe_Morosidad.pptx
# Ruta:
# ./PowerBI/Informe_Morosidad.pptx

# Código generador:
# archivo: powerpoint.py
# ruta: ./powerpoint.py:1
