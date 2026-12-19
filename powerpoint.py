from pptx import Presentation
from pptx.util import Inches, Pt
import os

IMAGE_DIR = "PowerBIimage"
OUTPUT_DIR = "PowerBI"

IMAGES = {
    "Distribución de Morosidad": "distribucion_objetivo.png",
    "Comparación AUC de Modelos": "plot_auc_comparativa.png",
    "Curvas ROC Comparativas": "roc_comparativa.png",
    "Matriz de Confusión del Mejor Modelo": "matriz_confusion_mejor_modelo.png",
    "Importancia de Variables": "importancia_variables_top10.png",
}

prs = Presentation()

def add_title_slide(title, subtitle):
    slide_layout = prs.slide_layouts[0]
    slide = prs.slides.add_slide(slide_layout)
    slide.shapes.title.text = title
    slide.placeholders[1].text = subtitle

def add_text_slide(title, content):
    slide_layout = prs.slide_layouts[1]
    slide = prs.slides.add_slide(slide_layout)
    slide.shapes.title.text = title
    slide.placeholders[1].text = content

def add_image_slide(title, image_path):
    if not os.path.exists(image_path):
        print(f"Aviso: no se encontró {image_path}, se omite la diapositiva")
        return
    slide_layout = prs.slide_layouts[5]
    slide = prs.slides.add_slide(slide_layout)
    slide.shapes.title.text = title
    slide.shapes.add_picture(image_path, Inches(1), Inches(1.5), width=Inches(8))

add_title_slide("Informe Analítico - Morosidad Crediticia",
                "Generado automáticamente desde Python")

add_text_slide("Objetivo del Proyecto",
"""
Analizar factores socioeconómicos que explican la morosidad y construir modelos predictivos
para estimar el riesgo de incumplimiento de pago.
""")

for titulo, archivo in IMAGES.items():
    add_image_slide(titulo, os.path.join(IMAGE_DIR, archivo))

add_text_slide("Conclusiones",
"""
• El modelo con mejor desempeño fue Random Forest.
• La variable 'relación deuda/ingresos' es altamente predictiva.
• Los clientes de mayor riesgo se concentran en ingresos bajos y alta antigüedad crediticia.
• La clasificación de riesgo (bajo/medio/alto) permite segmentación inmediata del portafolio.
""")

add_text_slide("Recomendaciones",
"""
• Implementar Random Forest en el proceso de scoring.
• Monitorear clientes con score > 66%.
• Incorporar más variables de comportamiento para mejorar predicción.
• Desarrollar alertas preventivas basadas en el score de riesgo.
""")

os.makedirs(OUTPUT_DIR, exist_ok=True)
salida = os.path.join(OUTPUT_DIR, "Informe_Morosidad.pptx")
prs.save(salida)
print(f"PowerPoint generado exitosamente en {salida}")
