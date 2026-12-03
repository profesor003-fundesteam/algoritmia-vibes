"""
PanaQuake Analytics
Visualización de datos sísmicos de Panamá.
"""

from pathlib import Path

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

if __package__:
    from .analisis import cargar_datos
    from .estilo import (
        configurar_estilo,
        COLORES,
        CATEGORIAS,
        PRINCIPAL,
        SECUNDARIO,
        ACENTO,
        FONDO,
        PAPEL,
        PERGAMINO,
        TEXTO,
        BORDE,
        MAPA_CORRELACION,
    )
else:
    from analisis import cargar_datos
    from estilo import (
        configurar_estilo,
        COLORES,
        CATEGORIAS,
        PRINCIPAL,
        SECUNDARIO,
        ACENTO,
        FONDO,
        PAPEL,
        PERGAMINO,
        TEXTO,
        BORDE,
        MAPA_CORRELACION,
    )


# ============================================================
# CONFIGURACIÓN GENERAL
# ============================================================  

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "data" / "sismos_limpio.csv"
RESULTADOS = RAIZ / "resultados"
GRAFICAS = RAIZ / "graficas"

MESES = [
    "Ene", "Feb", "Mar", "Abr",
    "May", "Jun", "Jul", "Ago",
    "Sep", "Oct", "Nov", "Dic",
]


def preparar_eje(ax, figsize=(10, 5)):
    """Crea una figura o reutiliza un eje existente."""

    if ax is None:
        fig, ax = plt.subplots(figsize=figsize)
    else:
        fig = ax.figure

    return fig, ax


# ============================================================
# 1. FRECUENCIA ANUAL
# ============================================================

def grafica_frecuencia_anual(datos, ax=None):

    fig, ax = preparar_eje(ax, (12, 5))

    anios = range(
        int(datos["ano"].min()),
        int(datos["ano"].max()) + 1
    )

    frecuencia = (
        datos.groupby("ano")
        .size()
        .reindex(anios, fill_value=0)
    )

    ax.plot(
        frecuencia.index,
        frecuencia.values,
        color=SECUNDARIO,
        linewidth=2,
        marker="o",
        markersize=3,
    )

    ax.fill_between(
        frecuencia.index,
        frecuencia.values,
        color=SECUNDARIO,
        alpha=0.12,
    )

    ano_maximo = frecuencia.idxmax()
    cantidad_maxima = frecuencia.max()

    ax.scatter(
        ano_maximo,
        cantidad_maxima,
        color=ACENTO,
        s=45,
        zorder=5,
    )

    ax.annotate(
        f"{ano_maximo}: {cantidad_maxima}",
        (ano_maximo, cantidad_maxima),
        xytext=(0, 12),
        textcoords="offset points",
        ha="center",
        fontweight="bold",
    )

    ax.set_title("Frecuencia histórica de sismos")
    ax.set_xlabel("Año")
    ax.set_ylabel("Cantidad de registros")
    ax.set_ylim(0, cantidad_maxima * 1.25)

    return fig


# ============================================================
# 2. DISTRIBUCIÓN DE MAGNITUDES
# ============================================================

def grafica_distribucion_magnitudes(datos, ax=None):

    fig, ax = preparar_eje(ax)

    bins = np.arange(2.5, 8.01, 0.1)

    grupos = [
        datos.loc[
            datos["categoria_magnitud"] == categoria,
            "mag"
        ]
        for categoria in CATEGORIAS
    ]

    ax.hist(
        grupos,
        bins=bins,
        stacked=True,
        color=[COLORES[c] for c in CATEGORIAS],
        label=CATEGORIAS,
        edgecolor=PAPEL,
        linewidth=0.4,
    )

    promedio = datos["mag"].mean()

    ax.axvline(
        promedio,
        color=PRINCIPAL,
        linestyle="--",
        linewidth=1.8,
        label=f"Promedio: {promedio:.2f}",
    )

    ax.set_title("Distribución de magnitudes")
    ax.set_xlabel("Magnitud")
    ax.set_ylabel("Frecuencia")
    ax.legend(fontsize=8)

    return fig


# ============================================================
# 3. FRECUENCIA MENSUAL
# ============================================================

def grafica_frecuencia_mensual(datos, ax=None):

    fig, ax = preparar_eje(ax)

    frecuencia = (
        datos.groupby("mes")
        .size()
        .reindex(range(1, 13), fill_value=0)
    )

    colores = [
        ACENTO if valor == frecuencia.max()
        else SECUNDARIO
        for valor in frecuencia
    ]

    barras = ax.bar(
        MESES,
        frecuencia.values,
        color=colores,
        width=0.7,
    )

    ax.bar_label(
        barras,
        padding=3,
        fontsize=8,
    )

    ax.set_title("Distribución de registros por mes")
    ax.set_xlabel("Mes")
    ax.set_ylabel("Cantidad de registros")
    ax.margins(y=0.15)

    return fig


# ============================================================
# 4. TOP 10 ZONAS
# ============================================================

def grafica_top_zonas(datos, ax=None):

    fig, ax = preparar_eje(ax, (11, 6))

    zonas = (
        datos.groupby("zona")
        .size()
        .nlargest(10)
        .sort_values()
    )

    colores = [
        ACENTO if valor == zonas.max()
        else SECUNDARIO
        for valor in zonas
    ]

    barras = ax.barh(
        zonas.index,
        zonas.values,
        color=colores,
    )

    ax.bar_label(
        barras,
        padding=4,
        fontsize=9,
    )

    ax.set_title("Top 10 zonas con más registros sísmicos")
    ax.set_xlabel("Cantidad de registros")
    ax.set_ylabel("Zona de referencia")
    ax.margins(x=0.18)

    return fig


# ============================================================
# 5. PROFUNDIDAD VS MAGNITUD
# ============================================================

def grafica_profundidad_magnitud(datos, ax=None):

    fig, ax = preparar_eje(ax)

    for categoria in CATEGORIAS:

        grupo = datos[
            datos["categoria_magnitud"] == categoria
        ]

        ax.scatter(
            grupo["depth"],
            grupo["mag"],
            color=COLORES[categoria],
            alpha=0.55,
            s=22,
            label=categoria,
            edgecolors="none",
        )

    if (
        len(datos) > 1
        and datos["depth"].nunique() > 1
    ):
        pendiente, intercepto = np.polyfit(
            datos["depth"],
            datos["mag"],
            1,
        )

        x = np.linspace(
            datos["depth"].min(),
            datos["depth"].max(),
            100,
        )

        ax.plot(
            x,
            pendiente * x + intercepto,
            color=PRINCIPAL,
            linestyle="--",
            linewidth=2,
            label="Tendencia lineal",
        )

    correlacion = datos["depth"].corr(datos["mag"])

    ax.text(
        0.97,
        0.96,
        f"Pearson: {correlacion:.4f}",
        transform=ax.transAxes,
        ha="right",
        va="top",
        bbox={
            "facecolor": PAPEL,
            "edgecolor": BORDE,
            "boxstyle": "square,pad=0.4",
        },
    )

    ax.set_title("Relación entre profundidad y magnitud")
    ax.set_xlabel("Profundidad (km)")
    ax.set_ylabel("Magnitud")
    ax.legend(fontsize=8, loc="lower right")

    return fig


# ============================================================
# 6. DISTRIBUCIÓN GEOGRÁFICA
# ============================================================

def grafica_mapa_sismos(datos, ax=None):

    fig, ax = preparar_eje(ax, (12, 6))

    for categoria in CATEGORIAS:

        grupo = datos[
            datos["categoria_magnitud"] == categoria
        ]

        ax.scatter(
            grupo["longitude"],
            grupo["latitude"],
            s=grupo["mag"] ** 2 * 1.8,
            c=COLORES[categoria],
            alpha=0.65,
            label=categoria,
            edgecolors=PAPEL,
            linewidth=0.3,
        )

    ax.set_title("Distribución geográfica de sismos")
    ax.set_xlabel("Longitud (°)")
    ax.set_ylabel("Latitud (°)")
    ax.set_aspect("equal", adjustable="box")
    ax.set_facecolor("#E4E8DC")
    ax.grid(True, linestyle=":", linewidth=0.8, alpha=0.7)
    ax.legend(fontsize=8)

    return fig


# ============================================================
# 7. MATRIZ DE CORRELACIÓN
# ============================================================

def grafica_correlacion(datos, ax=None):

    fig, ax = preparar_eje(ax, (8, 6))

    columnas = [
        "mag",
        "depth",
        "latitude",
        "longitude",
    ]

    matriz = datos[columnas].corr()

    etiquetas = {
        "mag": "Magnitud",
        "depth": "Profundidad",
        "latitude": "Latitud",
        "longitude": "Longitud",
    }

    matriz = matriz.rename(
        index=etiquetas,
        columns=etiquetas,
    )

    sns.heatmap(
        matriz,
        annot=True,
        fmt=".3f",
        cmap=MAPA_CORRELACION,
        center=0,
        vmin=-1,
        vmax=1,
        square=True,
        linewidths=0.7,
        linecolor=PAPEL,
        cbar_kws={"label": "Correlación de Pearson"},
        ax=ax,
    )

    ax.set_title("Matriz de correlación")
    ax.tick_params(axis="x", rotation=25)
    ax.tick_params(axis="y", rotation=0)

    return fig


# ============================================================
# 8. DASHBOARD COMPLETO
# ============================================================

def generar_dashboard(datos):

    fig = plt.figure(
        figsize=(20, 20),
        facecolor=PERGAMINO,
        layout="constrained",
    )

    grid = fig.add_gridspec(4, 2)

    grafica_frecuencia_anual(
        datos, fig.add_subplot(grid[0, :])
    )

    grafica_distribucion_magnitudes(
        datos, fig.add_subplot(grid[1, 0])
    )

    grafica_frecuencia_mensual(
        datos, fig.add_subplot(grid[1, 1])
    )

    grafica_top_zonas(
        datos, fig.add_subplot(grid[2, 0])
    )

    grafica_profundidad_magnitud(
        datos, fig.add_subplot(grid[2, 1])
    )

    grafica_mapa_sismos(
        datos, fig.add_subplot(grid[3, 0])
    )

    grafica_correlacion(
        datos, fig.add_subplot(grid[3, 1])
    )

    fig.suptitle(
        "P A N A Q U A K E   A N A L Y T I C S\n"
        "Atlas histórico de la actividad sísmica de Panamá\n"
        f"{datos['ano'].min()} — {datos['ano'].max()}",
        fontsize=23,
        fontfamily="DejaVu Serif",
        fontweight="bold",
        color=PRINCIPAL,
    )

    fig.get_layout_engine().set(
        h_pad=0.18, w_pad=0.18, hspace=0.06, wspace=0.06
    )

    return fig


# ============================================================
# EXPORTACIÓN DE GRÁFICAS
# ============================================================

FUNCIONES_GRAFICAS = {
    "01_frecuencia_anual": grafica_frecuencia_anual,
    "02_distribucion_magnitudes": grafica_distribucion_magnitudes,
    "03_frecuencia_mensual": grafica_frecuencia_mensual,
    "04_top10_zonas": grafica_top_zonas,
    "05_profundidad_magnitud": grafica_profundidad_magnitud,
    "06_mapa_sismos": grafica_mapa_sismos,
    "07_matriz_correlacion": grafica_correlacion,
    "08_dashboard_completo": generar_dashboard,
}


def exportar_graficas(datos, carpeta=GRAFICAS):

    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)

    for nombre, funcion in FUNCIONES_GRAFICAS.items():

        fig = funcion(datos)

        if nombre != "08_dashboard_completo":
            fig.tight_layout()

        destino = carpeta / f"{nombre}.png"

        fig.savefig(
            destino,
            dpi=200,
            bbox_inches="tight",
            facecolor=PERGAMINO,
            pad_inches=0.35,
        )

        plt.close(fig)

        print(f"[OK] {destino.name}")


# ============================================================
# EJECUCIÓN PRINCIPAL
# ============================================================

def main():

    configurar_estilo()

    datos = cargar_datos(DATOS)

    print("=" * 60)
    print("PANAQUAKE ANALYTICS - VISUALIZACIÓN")
    print("=" * 60)

    print(f"Registros cargados: {len(datos):,}")
    print(f"Magnitud máxima: {datos['mag'].max():.1f}")
    print(f"Magnitud promedio: {datos['mag'].mean():.2f}")
    print("\nGenerando gráficas...\n")

    exportar_graficas(datos)

    print("\nProceso completado correctamente.")
    print(f"Gráficas disponibles en: {GRAFICAS}")


if __name__ == "__main__":
    main()