"""
Identidad visual Atlas Sísmico.
PanaQuake Analytics.
"""

import matplotlib.pyplot as plt
import seaborn as sns


# Paleta cartográfica

PERGAMINO = "#EFE4CB"
PAPEL = "#F7F0DF"
PRINCIPAL = "#76543A"
SECUNDARIO = "#365F64"
ACENTO = "#A34F3E"
TEXTO = "#302C25"
CUADRICULA = "#C9B99B"
BORDE = "#B5A080"
FONDO = PAPEL


# Categorías de magnitud

COLORES = {
    "Leve": "#748C50",
    "Moderado": "#C9A447",
    "Fuerte": "#C77942",
    "Mayor": "#A34F3E",
}

CATEGORIAS = list(COLORES)


# Paleta para matrices de correlación

MAPA_CORRELACION = sns.diverging_palette(
    220,
    20,
    s=65,
    l=45,
    center="light",
    as_cmap=True,
)


def configurar_estilo():
    """Aplica la identidad visual del atlas sísmico."""

    sns.set_theme(style="whitegrid")

    plt.rcParams.update({

        # Tipografía
        "font.family": "serif",
        "font.serif": ["DejaVu Serif"],
        "font.size": 10,

        # Títulos
        "axes.titlesize": 14,
        "axes.titleweight": "bold",
        "axes.titlecolor": PRINCIPAL,
        "axes.titlepad": 14,

        # Etiquetas
        "axes.labelsize": 11,
        "axes.labelcolor": TEXTO,
        "axes.labelpad": 8,

        # Fondos
        "figure.facecolor": PERGAMINO,
        "axes.facecolor": PAPEL,
        "savefig.facecolor": PERGAMINO,

        # Bordes
        "axes.edgecolor": BORDE,
        "axes.linewidth": 0.8,
        "axes.spines.top": True,
        "axes.spines.right": True,
        "axes.spines.bottom": True,
        "axes.spines.left": True,

        # Cuadrícula
        "grid.color": CUADRICULA,
        "grid.linestyle": "--",
        "grid.linewidth": 0.6,
        "grid.alpha": 0.55,

        # Ejes
        "xtick.color": TEXTO,
        "ytick.color": TEXTO,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,

        # Leyendas
        "legend.facecolor": PAPEL,
        "legend.edgecolor": BORDE,
        "legend.framealpha": 0.95,
        "legend.fontsize": 9,
        "legend.fancybox": False,

        # Texto
        "text.color": TEXTO,

        # Exportación
        "savefig.dpi": 200,
        "savefig.edgecolor": PERGAMINO,
    })