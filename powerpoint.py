from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from PIL import Image
import math
import os

import estilo_marca as marca

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGE_DIR = os.path.join(BASE_DIR, "PowerBIimage")
OUTPUT_DIR = os.path.join(BASE_DIR, "PowerBI")
LOGO = os.path.join(BASE_DIR, "assets", "simbolo.png")

IMAGES = {
    "Distribución de Morosidad": "distribucion_objetivo.png",
    "Comparación AUC de Modelos": "plot_auc_comparativa.png",
    "Curvas ROC Comparativas": "roc_comparativa.png",
    "Matriz de Confusión del Mejor Modelo": "matriz_confusion_mejor_modelo.png",
    "Importancia de Variables": "importancia_variables_top10.png",
}

# Cifras tomadas de las salidas de proyecto_morosidad.ipynb
LECTURAS = {
    "Distribución de Morosidad": {
        "cifra": "6,7 %",
        "pie": "de los 150.000 clientes entró en mora en dos años (10.026 casos).",
        "puntos": [
            "El 93,3 % de la base está al día: las clases están muy desbalanceadas.",
            "Por eso el entrenamiento se balanceó con SMOTE antes de modelar.",
        ],
        "fuente": "Base de entrenamiento · 150.000 clientes",
    },
    "Comparación AUC de Modelos": {
        "cifra": "0,838",
        "pie": "AUC-ROC del árbol de decisión, el valor más alto de los tres modelos.",
        "puntos": [
            "El bosque aleatorio queda a 0,002 de distancia (0,836).",
            "La regresión logística llega a 0,801.",
        ],
        "fuente": "Conjunto de prueba · 45.000 clientes",
    },
    "Curvas ROC Comparativas": {
        "cifra": "0,84",
        "pie": "AUC redondeado del árbol y del bosque; la logística marca 0,80.",
        "puntos": [
            "Las curvas del árbol y del bosque casi se superponen.",
            "Los tres modelos quedan muy por encima de la diagonal del azar.",
        ],
        "fuente": "Conjunto de prueba · 45.000 clientes",
    },
    "Matriz de Confusión del Mejor Modelo": {
        "cifra": "943",
        "pie": "morosos detectados por el árbol de decisión de 3.008 en la prueba (31,4 %).",
        "puntos": [
            "2.065 morosos pasaron como clientes al día.",
            "1.159 clientes al día quedaron marcados como riesgo.",
            "La exactitud es 92,8 %, pesada por la clase mayoritaria.",
        ],
        "fuente": "Árbol de decisión · conjunto de prueba",
    },
    "Importancia de Variables": {
        "cifra": "24,5 %",
        "pie": "del peso del modelo recae en las veces con mora de 30 a 59 días.",
        "puntos": [
            "Las tres variables de mora previa suman 52,4 %.",
            "El uso de líneas de crédito no garantizadas aporta 13,9 %.",
            "El ingreso mensual pesa 4,1 %.",
        ],
        "fuente": "Bosque aleatorio · importancia de variables",
    },
}

SECCIONES = [
    ("01", "Contexto y datos", ["Objetivo del Proyecto", "Distribución de Morosidad"]),
    ("02", "Desempeño de los modelos", ["Comparación AUC de Modelos", "Curvas ROC Comparativas",
                                        "Matriz de Confusión del Mejor Modelo"]),
    ("03", "Hallazgos y acciones", ["Importancia de Variables", "Conclusiones", "Recomendaciones"]),
]

ANCHO, ALTO = Inches(13.333), Inches(7.5)
MARGEN = Inches(0.7)
COLUMNAS, CANAL = 12, Inches(0.25)
COL = (ANCHO - 2 * MARGEN - CANAL * (COLUMNAS - 1)) / COLUMNAS



def nueva_presentacion():
    p = Presentation()
    p.slide_width = ANCHO
    p.slide_height = ALTO
    return p


prs = nueva_presentacion()
seccion_actual = {"num": "", "nombre": ""}


def col_x(n):
    return int(MARGEN + (n - 1) * (COL + CANAL))


def col_w(n):
    return int(n * COL + (n - 1) * CANAL)


def rgb(hex_color):
    return RGBColor.from_string(hex_color.lstrip("#"))


def sin_estilo(shape):
    # Sin el estilo del tema la forma no hereda sombra ni relleno de acento
    estilo = shape._element.find(qn("p:style"))
    if estilo is not None:
        shape._element.remove(estilo)


def rect(slide, x, y, w, h, fill, shape=MSO_SHAPE.RECTANGLE):
    s = slide.shapes.add_shape(shape, int(x), int(y), int(w), int(h))
    s.fill.solid()
    s.fill.fore_color.rgb = rgb(fill)
    s.line.fill.background()
    sin_estilo(s)
    return s


def regla(slide, x, y, w, color=marca.ORO, grosor=0.75):
    return rect(slide, x, y, w, Pt(grosor), color)


def texto(slide, x, y, w, h, parrafos, size=16, font=marca.FUENTE_TEXTO, bold=False,
          align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, interlineado=None, espacio=0, tracking=0):
    """parrafos: lista de párrafos; cada párrafo es una lista de (texto, color)."""
    box = slide.shapes.add_textbox(int(x), int(y), int(w), int(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, parrafo in enumerate(parrafos):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if interlineado:
            p.line_spacing = interlineado
        if espacio:
            p.space_after = Pt(espacio)
        for contenido, color in parrafo:
            r = p.add_run()
            r.text = contenido
            r.font.name = font
            r.font.size = Pt(size)
            r.font.bold = bold
            r.font.color.rgb = rgb(color)
            if tracking:
                r._r.get_or_add_rPr().set("spc", str(int(tracking * 100)))
    return tf


def volanta(slide, x, y, w, contenido, color=marca.ORO):
    texto(slide, x, y, w, Inches(0.3), [[(contenido.upper(), color)]], size=11, bold=True, tracking=2)


def cabecera(slide, titulo):
    regla(slide, MARGEN, Inches(0.5), ANCHO - 2 * MARGEN, marca.TINTA, 1.25)
    volanta(slide, MARGEN, Inches(0.68), Inches(8),
            f"{seccion_actual['num']} · {seccion_actual['nombre']}")
    texto(slide, MARGEN, Inches(0.98), col_w(9), Inches(0.75), [[(titulo, marca.TINTA)]],
          size=32, font=marca.FUENTE_TITULOS, bold=True)


def pie(slide):
    y = ALTO - Inches(0.55)
    regla(slide, MARGEN, y - Inches(0.12), ANCHO - 2 * MARGEN, marca.BORDE)
    texto(slide, MARGEN, y, Inches(5), Inches(0.3),
          [[("Morosidad Bancaria", marca.TINTA), ("   ·   Informe de morosidad", marca.GRAFITO)]],
          size=10, anchor=MSO_ANCHOR.MIDDLE)
    texto(slide, ANCHO - MARGEN - Inches(1), y, Inches(1), Inches(0.3),
          [[(f"{len(prs.slides):02d}", marca.TINTA)]],
          size=12, font=marca.FUENTE_TITULOS, bold=True, align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)


def diapositiva(fondo=marca.BLANCO):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    rect(slide, 0, 0, ANCHO, ALTO, fondo)
    return slide


def punto_en_arco(cx, cy, r, grados):
    rad = math.radians(grados)
    return int(cx + r * math.cos(rad)), int(cy + r * math.sin(rad))


def velocimetro(slide, cx, cy, r, aguja=226):
    """Indicador de riesgo: tres arcos (bajo, medio, alto) con aguja y marcas."""
    # Los ángulos de OOXML van en sentido horario desde las 3 en punto, en 60.000 avos de grado
    tramos = [(181, 239, marca.RIESGO_BAJO), (241, 299, marca.RIESGO_MEDIO), (301, 359, marca.RIESGO_ALTO)]
    for inicio, fin, color in tramos:
        arco = rect(slide, cx - r, cy - r, 2 * r, 2 * r, color, MSO_SHAPE.BLOCK_ARC)
        arco.adjustments[0] = inicio * 0.6
        arco.adjustments[1] = fin * 0.6
        arco.adjustments[2] = 0.11

    for grados in range(180, 361, 10):
        mayor = grados % 30 == 0
        x1, y1 = punto_en_arco(cx, cy, r * 0.74, grados)
        x2, y2 = punto_en_arco(cx, cy, r * (0.61 if mayor else 0.67), grados)
        tick = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, x1, y1, x2, y2)
        tick.line.color.rgb = rgb(marca.TINTA if mayor else marca.TINTA_SUAVE)
        tick.line.width = Pt(1.5 if mayor else 1)

    etiquetas = [(203, "■ Bajo", marca.RIESGO_BAJO), (270, "▲ Medio", marca.RIESGO_MEDIO),
                 (337, "● Alto", marca.RIESGO_ALTO)]
    for grados, palabra, color in etiquetas:
        x, y = punto_en_arco(cx, cy, r * (1.14 if grados == 270 else 1.3), grados)
        texto(slide, x - Inches(0.7), y - Inches(0.17), Inches(1.4), Inches(0.34), [[(palabra, color)]],
              size=13, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    punta = punto_en_arco(cx, cy, r * 0.8, aguja)
    base_a = punto_en_arco(cx, cy, r * 0.06, aguja + 90)
    base_b = punto_en_arco(cx, cy, r * 0.06, aguja - 90)
    trazo = slide.shapes.build_freeform(*base_a)
    trazo.add_line_segments([punta, base_b], close=True)
    aguja_shape = trazo.convert_to_shape()
    aguja_shape.fill.solid()
    aguja_shape.fill.fore_color.rgb = rgb(marca.TINTA)
    aguja_shape.line.fill.background()
    sin_estilo(aguja_shape)

    eje = int(r * 0.11)
    rect(slide, cx - eje, cy - eje, 2 * eje, 2 * eje, marca.TINTA, MSO_SHAPE.OVAL)
    centro = int(r * 0.04)
    rect(slide, cx - centro, cy - centro, 2 * centro, 2 * centro, marca.ORO_CLARO, MSO_SHAPE.OVAL)


def add_title_slide(title, subtitle):
    slide = diapositiva(marca.NIEBLA)
    panel = Inches(7.7)
    rect(slide, 0, 0, panel, ALTO, marca.TINTA)
    rect(slide, panel, 0, Inches(0.06), ALTO, marca.ORO)

    x = Inches(0.8)
    if os.path.exists(LOGO):
        slide.shapes.add_picture(LOGO, x, Inches(0.75), height=Inches(0.7))
    texto(slide, x + Inches(0.9), Inches(0.75), Inches(4), Inches(0.7),
          [[("Morosidad ", marca.BLANCO), ("Bancaria", marca.ORO_CLARO)]],
          size=18, font=marca.FUENTE_TITULOS, bold=True, anchor=MSO_ANCHOR.MIDDLE)

    volanta(slide, x, Inches(2.35), Inches(6), "Informe de riesgo de crédito", marca.ORO_CLARO)
    texto(slide, x, Inches(2.7), Inches(6.3), Inches(2.4), [[(title, marca.BLANCO)]],
          size=46, font=marca.FUENTE_TITULOS, bold=True, interlineado=1.0)
    regla(slide, x, Inches(5.25), Inches(1.2), marca.ORO_CLARO, 3)
    texto(slide, x, Inches(5.45), Inches(6.3), Inches(0.5), [[(subtitle, marca.TINTA_SUAVE)]], size=18)
    texto(slide, x, ALTO - Inches(0.95), Inches(6.3), Inches(0.4),
          [[("Ver la mora antes de que llegue.", marca.ORO_CLARO)]], size=14, font=marca.FUENTE_TITULOS)

    cx, cy, r = panel + (ANCHO - panel) // 2, Inches(3.55), Inches(1.95)
    velocimetro(slide, cx, cy, r)
    texto(slide, panel + Inches(0.6), cy + Inches(0.45), ANCHO - panel - Inches(1.2), Inches(0.9),
          [[("6,7 %", marca.TINTA)]], size=54, font=marca.FUENTE_TITULOS, bold=True,
          align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    regla(slide, cx - Inches(0.4), cy + Inches(1.45), Inches(0.8), marca.ORO, 1.5)
    texto(slide, panel + Inches(0.8), cy + Inches(1.6), ANCHO - panel - Inches(1.6), Inches(0.7),
          [[("de 150.000 clientes entró en mora en un plazo de dos años", marca.GRAFITO)]],
          size=14, align=PP_ALIGN.CENTER)


def add_section_slide(numero, nombre, contenidos):
    seccion_actual.update(num=numero, nombre=nombre)
    slide = diapositiva()
    rect(slide, 0, 0, Inches(0.22), ALTO, marca.TINTA)
    texto(slide, col_x(1), Inches(0.9), col_w(6), Inches(4.6), [[(numero, marca.ORO)]],
          size=230, font=marca.FUENTE_TITULOS, bold=True, interlineado=0.9)

    x, w = col_x(7), col_w(6)
    volanta(slide, x, Inches(2.0), w, f"Sección {numero}", marca.GRAFITO)
    texto(slide, x, Inches(2.35), w, Inches(1.5), [[(nombre, marca.TINTA)]],
          size=40, font=marca.FUENTE_TITULOS, bold=True, interlineado=1.0)
    y = Inches(3.95)
    regla(slide, x, y, w, marca.ORO, 1.5)
    primera = len(prs.slides) + 1
    for i, titulo in enumerate(contenidos):
        fila = y + Inches(0.2) + i * Inches(0.5)
        texto(slide, x, fila, w - Inches(0.8), Inches(0.4), [[(titulo, marca.TINTA)]], size=16)
        texto(slide, x + w - Inches(0.8), fila, Inches(0.8), Inches(0.4),
              [[(f"{primera + i:02d}", marca.GRAFITO)]], size=14, font=marca.FUENTE_TITULOS,
              align=PP_ALIGN.RIGHT)
        regla(slide, x, fila + Inches(0.42), w, marca.BORDE)
    pie(slide)


def vinetas(content):
    items, actual = [], []
    for linea in content.strip().splitlines():
        linea = linea.strip()
        if linea.startswith("•"):
            if actual:
                items.append(" ".join(actual))
            actual = [linea.lstrip("• ").strip()]
        elif linea:
            actual.append(linea)
    if actual:
        items.append(" ".join(actual))
    return items


def add_objective_slide(title, content):
    slide = diapositiva()
    cabecera(slide, title)
    y = Inches(2.3)
    rect(slide, col_x(1), y, Inches(0.07), Inches(2.6), marca.ORO)
    texto(slide, col_x(1) + Inches(0.4), y - Inches(0.05), col_w(7) - Inches(0.4), Inches(3.2),
          [[(" ".join(vinetas(content)), marca.TINTA)]], size=28, font=marca.FUENTE_TITULOS,
          interlineado=1.2)

    cifras = [("150.000", "clientes en la base de entrenamiento"),
              ("3", "modelos supervisados comparados"),
              ("45.000", "clientes reservados para la prueba (30 %)")]
    x, w = col_x(9), col_w(4)
    for i, (cifra, rotulo) in enumerate(cifras):
        fila = Inches(2.1) + i * Inches(1.45)
        regla(slide, x, fila, w, marca.TINTA if i == 0 else marca.BORDE, 1.25 if i == 0 else 0.75)
        texto(slide, x, fila + Inches(0.12), w, Inches(0.7), [[(cifra, marca.TINTA)]],
              size=40, font=marca.FUENTE_TITULOS, bold=True)
        texto(slide, x, fila + Inches(0.85), w, Inches(0.4), [[(rotulo, marca.GRAFITO)]], size=13)
    pie(slide)


def add_text_slide(title, content):
    """Hallazgos en cuadrícula editorial de 2 x 2 con numerales."""
    slide = diapositiva()
    regla(slide, MARGEN, Inches(0.5), ANCHO - 2 * MARGEN, marca.TINTA, 1.25)
    volanta(slide, MARGEN, Inches(0.68), col_w(4), f"{seccion_actual['num']} · {seccion_actual['nombre']}")
    texto(slide, MARGEN, Inches(1.1), col_w(4) - Inches(0.2), Inches(2), [[(title, marca.TINTA)]],
          size=34, font=marca.FUENTE_TITULOS, bold=True, interlineado=1.0)
    regla(slide, MARGEN, Inches(1.85), Inches(0.9), marca.ORO, 3)

    x0, ancho = col_x(5), col_w(4)
    for i, item in enumerate(vinetas(content)):
        x = x0 + (i % 2) * (ancho + CANAL)
        y = Inches(1.1) + (i // 2) * Inches(2.7)
        regla(slide, x, y, ancho, marca.ORO, 1.5)
        texto(slide, x, y + Inches(0.15), ancho, Inches(0.7), [[(f"{i + 1:02d}", marca.ORO)]],
              size=34, font=marca.FUENTE_TITULOS, bold=True)
        texto(slide, x, y + Inches(0.95), ancho, Inches(1.6), [[(item, marca.TINTA)]],
              size=18, interlineado=1.2)
    pie(slide)


def add_actions_slide(title, content):
    """Recomendaciones como hoja de ruta: cuatro pasos sobre una línea dorada."""
    slide = diapositiva(marca.NIEBLA)
    cabecera(slide, title)
    ancho = col_w(3)
    linea_y = Inches(2.75)
    regla(slide, MARGEN, linea_y, ANCHO - 2 * MARGEN, marca.ORO, 1.5)
    d = Inches(0.24)
    for i, item in enumerate(vinetas(content)):
        x = col_x(1 + 3 * i)
        rect(slide, x, linea_y - d // 2, d, d, marca.TINTA, MSO_SHAPE.OVAL)
        volanta(slide, x, Inches(2.15), ancho, f"Paso {i + 1}", marca.GRAFITO)
        texto(slide, x, Inches(3.1), ancho - Inches(0.2), Inches(0.9), [[(f"{i + 1:02d}", marca.TINTA)]],
              size=54, font=marca.FUENTE_TITULOS, bold=True)
        texto(slide, x, Inches(4.25), ancho - Inches(0.2), Inches(1.8), [[(item, marca.TINTA)]],
              size=18, interlineado=1.2)
    pie(slide)


def add_image_slide(title, image_path):
    if not os.path.exists(image_path):
        print(f"Aviso: no se encontró {image_path}, se omite la diapositiva")
        return
    slide = diapositiva()
    cabecera(slide, title)
    lectura = LECTURAS.get(title)

    x, y = col_x(1), Inches(2.0)
    w = col_w(8) if lectura else ANCHO - 2 * MARGEN
    h = ALTO - y - Inches(1.2)
    with Image.open(image_path) as im:
        iw, ih = im.size
    escala = min(w / iw, h / ih)
    pw, ph = int(iw * escala), int(ih * escala)
    slide.shapes.add_picture(image_path, x + (w - pw) // 2, y + (h - ph) // 2, width=pw, height=ph)

    if not lectura:
        pie(slide)
        return

    texto(slide, x, ALTO - Inches(1.05), w, Inches(0.3),
          [[(f"Fuente: {lectura['fuente']}", marca.GRAFITO)]], size=10)

    px = col_x(9) - CANAL // 2
    rect(slide, px, Inches(1.85), ANCHO - px, ALTO - Inches(1.85) - Inches(0.8), marca.NIEBLA)
    sx, sw = col_x(9) + Inches(0.25), col_w(4) - Inches(0.25)
    volanta(slide, sx, Inches(2.15), sw, "Lo que muestra")
    texto(slide, sx, Inches(2.5), sw, Inches(0.9), [[(lectura["cifra"], marca.TINTA)]],
          size=48, font=marca.FUENTE_TITULOS, bold=True)
    texto(slide, sx, Inches(3.4), sw, Inches(0.9), [[(lectura["pie"], marca.GRAFITO)]],
          size=13, interlineado=1.15)
    fila = Inches(4.35)
    for punto in lectura["puntos"]:
        regla(slide, sx, fila, sw, marca.ORO)
        texto(slide, sx, fila + Inches(0.1), sw, Inches(0.6), [[(punto, marca.TINTA)]],
              size=13, interlineado=1.15)
        fila += Inches(0.68)
    pie(slide)


def add_back_cover():
    slide = diapositiva(marca.TINTA)
    lado = Inches(1.1)
    if os.path.exists(LOGO):
        slide.shapes.add_picture(LOGO, (ANCHO - lado) // 2, Inches(2.1), height=lado)
    texto(slide, 0, Inches(3.45), ANCHO, Inches(0.6),
          [[("Morosidad ", marca.BLANCO), ("Bancaria", marca.ORO_CLARO)]],
          size=28, font=marca.FUENTE_TITULOS, bold=True, align=PP_ALIGN.CENTER)
    regla(slide, (ANCHO - Inches(1)) // 2, Inches(4.3), Inches(1), marca.ORO_CLARO, 2)
    texto(slide, 0, Inches(4.5), ANCHO, Inches(0.5),
          [[("Ver la mora antes de que llegue.", marca.TINTA_SUAVE)]], size=18,
          font=marca.FUENTE_TITULOS, align=PP_ALIGN.CENTER)


def seccion(indice):
    add_section_slide(*SECCIONES[indice])


def generar(output_dir=OUTPUT_DIR):
    global prs
    prs = nueva_presentacion()
    seccion_actual.update(num="", nombre="")

    add_title_slide("Informe Analítico - Morosidad Crediticia",
                    "Generado automáticamente desde Python")

    seccion(0)
    add_objective_slide("Objetivo del Proyecto",
    """
    Analizar factores socioeconómicos que explican la morosidad y construir modelos predictivos
    para estimar el riesgo de incumplimiento de pago.
    """)
    add_image_slide("Distribución de Morosidad", os.path.join(IMAGE_DIR, IMAGES["Distribución de Morosidad"]))

    seccion(1)
    for titulo in ["Comparación AUC de Modelos", "Curvas ROC Comparativas", "Matriz de Confusión del Mejor Modelo"]:
        add_image_slide(titulo, os.path.join(IMAGE_DIR, IMAGES[titulo]))

    seccion(2)
    add_image_slide("Importancia de Variables", os.path.join(IMAGE_DIR, IMAGES["Importancia de Variables"]))

    add_text_slide("Conclusiones",
    """
    • El árbol de decisión y el bosque aleatorio empatan en AUC (0,838 y 0,836).
    • La mora previa pesa más: sus tres variables suman el 52,4 % de la importancia.
    • Deuda/ingresos e ingreso mensual pesan poco en el modelo (4,3 % y 4,1 %).
    • La clasificación de riesgo (bajo/medio/alto) permite segmentación inmediata del portafolio.
    """)

    add_actions_slide("Recomendaciones",
    """
    • Implementar Random Forest en el proceso de scoring.
    • Monitorear clientes con score > 66%.
    • Incorporar más variables de comportamiento para mejorar predicción.
    • Desarrollar alertas preventivas basadas en el score de riesgo.
    """)

    add_back_cover()

    os.makedirs(output_dir, exist_ok=True)
    salida = os.path.join(output_dir, "Informe_Morosidad.pptx")
    prs.save(salida)
    return salida


if __name__ == "__main__":
    salida = generar()
    print(f"PowerPoint generado exitosamente en {salida}")
