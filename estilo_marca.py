"""Colores, fuentes y estilo de gráficos de la marca Morosidad Bancaria."""
from pathlib import Path

TINTA = "#0F2B46"
ORO = "#C08A1E"
AZUL_ACERO = "#1C6E8C"
ORO_CLARO = "#E3B448"
NIEBLA = "#F6F7F9"
BLANCO = "#FFFFFF"
BORDE = "#DDE2E8"
GRAFITO = "#57606A"
TINTA_SUAVE = "#C9D3DE"

# El rojo, el ámbar y el verde se reservan para el nivel de riesgo
RIESGO_ALTO = "#B42318"
RIESGO_MEDIO = "#A15C00"
RIESGO_BAJO = "#1E7B4A"

# Orden de series en gráficos: primero acero, luego tinta y oro
PALETA_GRAFICOS = [AZUL_ACERO, TINTA, ORO, "#6FA8BF", "#5B6F86", ORO_CLARO]

FUENTE_TITULOS = "IBM Plex Serif"
FUENTE_TEXTO = "IBM Plex Sans"

CARPETA_FUENTES = Path(__file__).resolve().parent / "assets" / "fuentes"


def _registrar_fuentes():
    from matplotlib import font_manager

    for ttf in CARPETA_FUENTES.glob("*.ttf"):
        font_manager.fontManager.addfont(str(ttf))


def mapa_secuencial():
    from matplotlib.colors import LinearSegmentedColormap

    return LinearSegmentedColormap.from_list("marca_secuencial", [BLANCO, "#9CC3D3", AZUL_ACERO, TINTA])


def mapa_divergente():
    from matplotlib.colors import LinearSegmentedColormap

    return LinearSegmentedColormap.from_list("marca_divergente", [AZUL_ACERO, BLANCO, ORO])


def degradado(n, claro="#9CC3D3", oscuro=TINTA):
    """n tonos entre acero claro y tinta, del más oscuro al más claro."""
    from matplotlib.colors import LinearSegmentedColormap

    cmap = LinearSegmentedColormap.from_list("marca_degradado", [oscuro, AZUL_ACERO, claro])
    return [cmap(i / max(n - 1, 1)) for i in range(n)]


def aplicar_estilo():
    """Configura matplotlib/seaborn con la paleta y tipografía de la marca."""
    import matplotlib as mpl
    from cycler import cycler

    _registrar_fuentes()
    mpl.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": [FUENTE_TEXTO, "DejaVu Sans"],
        "font.size": 10,
        "axes.titlesize": 13,
        "axes.titleweight": "semibold",
        "axes.titlecolor": TINTA,
        "axes.titlelocation": "left",
        "axes.titlepad": 10,
        "axes.labelcolor": GRAFITO,
        "axes.edgecolor": BORDE,
        "axes.facecolor": BLANCO,
        "axes.grid": True,
        "axes.axisbelow": True,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.prop_cycle": cycler(color=PALETA_GRAFICOS),
        "grid.color": BORDE,
        "grid.linewidth": 0.8,
        "xtick.color": GRAFITO,
        "ytick.color": GRAFITO,
        "text.color": TINTA,
        "legend.frameon": False,
        "figure.facecolor": BLANCO,
        "savefig.facecolor": BLANCO,
        "savefig.dpi": 150,
    })
