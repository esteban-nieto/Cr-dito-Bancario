from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from PIL import Image
import os

import estilo_marca as marca

IMAGE_DIR = "PowerBIimage"
OUTPUT_DIR = "PowerBI"
LOGO = os.path.join("assets", "simbolo.png")

IMAGES = {
    "Distribución de Morosidad": "distribucion_objetivo.png",
    "Comparación AUC de Modelos": "plot_auc_comparativa.png",
    "Curvas ROC Comparativas": "roc_comparativa.png",
    "Matriz de Confusión del Mejor Modelo": "matriz_confusion_mejor_modelo.png",
    "Importancia de Variables": "importancia_variables_top10.png",
}

ANCHO, ALTO = Inches(13.333), Inches(7.5)
MARGEN = Inches(0.6)

prs = Presentation()
prs.slide_width = ANCHO
prs.slide_height = ALTO
BLANK = prs.slide_layouts[6]


def rgb(hex_color):
    return RGBColor.from_string(hex_color.lstrip("#"))


def rect(slide, x, y, w, h, fill, line=None, shape=MSO_SHAPE.RECTANGLE):
    s = slide.shapes.add_shape(shape, x, y, w, h)
    s.fill.solid()
    s.fill.fore_color.rgb = rgb(fill)
    if line:
        s.line.color.rgb = rgb(line)
        s.line.width = Pt(1)
    else:
        s.line.fill.background()
    # Sin el estilo del tema la forma no hereda sombra ni relleno de acento
    estilo = s._element.find(qn("p:style"))
    if estilo is not None:
        s._element.remove(estilo)
    return s


def texto(slide, x, y, w, h, runs, size=18, font=marca.FUENTE_TEXTO, bold=False,
          align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    """runs: lista de párrafos; cada párrafo es una lista de (texto, color)."""
    box = slide.shapes.add_textbox(x, y, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = 0
    for i, parrafo in enumerate(runs):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        for contenido, color in parrafo:
            r = p.add_run()
            r.text = contenido
            r.font.name = font
            r.font.size = Pt(size)
            r.font.bold = bold
            r.font.color.rgb = rgb(color)
    return tf


def marco(title):
    """Diapositiva de contenido: fondo niebla, título con acento oro y pie con la marca."""
    slide = prs.slides.add_slide(BLANK)
    rect(slide, 0, 0, ANCHO, ALTO, marca.NIEBLA)
    rect(slide, MARGEN, Inches(0.55), Inches(0.09), Inches(0.55), marca.ORO)
    texto(slide, MARGEN + Inches(0.25), Inches(0.45), ANCHO - 2 * MARGEN, Inches(0.8),
          [[(title, marca.TINTA)]], size=30, font=marca.FUENTE_TITULOS, bold=True, anchor=MSO_ANCHOR.MIDDLE)

    pie_y = ALTO - Inches(0.6)
    rect(slide, MARGEN, pie_y - Inches(0.12), ANCHO - 2 * MARGEN, Pt(1), marca.BORDE)
    if os.path.exists(LOGO):
        slide.shapes.add_picture(LOGO, MARGEN, pie_y, height=Inches(0.32))
    texto(slide, MARGEN + Inches(0.42), pie_y, Inches(4), Inches(0.32),
          [[("Morosidad ", marca.TINTA), ("Bancaria", "#956C17")]],
          size=12, font=marca.FUENTE_TITULOS, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    numero = len(prs.slides)
    texto(slide, ANCHO - MARGEN - Inches(3), pie_y, Inches(3), Inches(0.32),
          [[(f"Informe de morosidad · {numero}", marca.GRAFITO)]],
          size=11, align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)
    return slide


def tarjeta(slide):
    x, y = MARGEN, Inches(1.45)
    w, h = ANCHO - 2 * MARGEN, ALTO - y - Inches(0.95)
    card = rect(slide, x, y, w, h, marca.BLANCO, line=marca.BORDE, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    card.adjustments[0] = 0.03
    return x, y, w, h


def add_title_slide(title, subtitle):
    slide = prs.slides.add_slide(BLANK)
    rect(slide, 0, 0, ANCHO, ALTO, marca.TINTA)
    rect(slide, 0, ALTO - Inches(0.18), ANCHO, Inches(0.18), marca.ORO)

    x = Inches(0.9)
    if os.path.exists(LOGO):
        slide.shapes.add_picture(LOGO, x, Inches(0.9), height=Inches(1.1))
    texto(slide, x + Inches(1.35), Inches(0.9), Inches(6), Inches(1.1),
          [[("Morosidad", marca.BLANCO)], [("Bancaria", marca.ORO_CLARO)]],
          size=26, font=marca.FUENTE_TITULOS, bold=True, anchor=MSO_ANCHOR.MIDDLE)

    texto(slide, x, Inches(3.0), Inches(11), Inches(1.6),
          [[(title, marca.BLANCO)]], size=44, font=marca.FUENTE_TITULOS, bold=True, anchor=MSO_ANCHOR.BOTTOM)
    rect(slide, x, Inches(4.8), Inches(1.4), Inches(0.08), marca.ORO_CLARO)
    texto(slide, x, Inches(5.05), Inches(11), Inches(0.6),
          [[(subtitle, marca.TINTA_SUAVE)]], size=20)
    texto(slide, x, Inches(6.35), Inches(11), Inches(0.5),
          [[("Ver la mora antes de que llegue.", marca.ORO_CLARO)]], size=14, font=marca.FUENTE_TITULOS)


def add_text_slide(title, content):
    slide = marco(title)
    x, y, w, h = tarjeta(slide)

    parrafos, actual = [], []
    for linea in content.strip().splitlines():
        linea = linea.strip()
        if linea.startswith("•"):
            if actual:
                parrafos.append([(" ".join(actual), marca.TINTA)])
                actual = []
            parrafos.append([("■  ", marca.ORO), (linea.lstrip("• ").strip(), marca.TINTA)])
        elif linea:
            actual.append(linea)
    if actual:
        parrafos.append([(" ".join(actual), marca.TINTA)])

    tf = texto(slide, x + Inches(0.5), y + Inches(0.45), w - Inches(1), h - Inches(0.9),
               parrafos, size=22)
    for p in tf.paragraphs:
        p.space_after = Pt(14)
        p.line_spacing = 1.15


def add_image_slide(title, image_path):
    if not os.path.exists(image_path):
        print(f"Aviso: no se encontró {image_path}, se omite la diapositiva")
        return
    slide = marco(title)
    x, y, w, h = tarjeta(slide)

    pad = Inches(0.3)
    max_w, max_h = w - 2 * pad, h - 2 * pad
    with Image.open(image_path) as im:
        iw, ih = im.size
    escala = min(max_w / iw, max_h / ih)
    pw, ph = int(iw * escala), int(ih * escala)
    slide.shapes.add_picture(image_path, x + (w - pw) // 2, y + (h - ph) // 2, width=pw, height=ph)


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
