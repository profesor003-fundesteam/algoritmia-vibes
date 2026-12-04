from pathlib import Path
from io import BytesIO

import streamlit as st
import matplotlib.pyplot as plt
import pydeck as pdk

from src.analisis import cargar_datos
from src import visualizacion as v
from src.visualizacion import configurar_estilo
from matplotlib.colors import to_rgba


ROOT = Path(__file__).resolve().parent
GRAFICAS = ROOT / "graficas"

st.set_page_config(
    page_title="PanaQuake Analytics",
    layout="wide",
    page_icon=None,
)

st.markdown(
    "<style>"
    + (ROOT / "assets/atlas.css").read_text(encoding="utf-8")
    + "</style>",
    unsafe_allow_html=True,
)


ARCHIVOS_GRAFICAS = {
    "grafica_frecuencia_anual": "01_frecuencia_anual.png",
    "grafica_distribucion_magnitudes": "02_distribucion_magnitudes.png",
    "grafica_frecuencia_mensual": "03_frecuencia_mensual.png",
    "grafica_top_zonas": "04_top10_zonas.png",
    "grafica_profundidad_magnitud": "05_profundidad_magnitud.png",
    "grafica_mapa_sismos": "06_mapa_sismos.png",
    "grafica_correlacion": "07_matriz_correlacion.png",
    "generar_dashboard": "08_dashboard_completo.png",
}


@st.cache_data
def datos_catalogo():
    return cargar_datos(ROOT / "data/sismos_limpio.csv")


@st.cache_data(max_entries=64, show_spinner=False)
def imagen_grafica(nombre, datos):

    configurar_estilo()

    funcion = getattr(v, nombre)
    fig = funcion(datos)

    try:

        if nombre != "generar_dashboard":
            fig.tight_layout()

        buffer = BytesIO()

        fig.savefig(
            buffer,
            format="png",
            dpi=200,
            bbox_inches="tight",
            facecolor="white",
            pad_inches=0.15,
        )

        return buffer.getvalue()

    finally:
        plt.close(fig)


def figura(funcion, datos, original=False):

    nombre = funcion.__name__

    with st.container(
        border=True,
        key=f"grafica_{nombre}",
    ):

        archivo = GRAFICAS / ARCHIVOS_GRAFICAS[nombre]

        if original and archivo.exists():

            st.image(
                str(archivo),
                width="stretch",
            )

        else:

            st.image(
                imagen_grafica(nombre, datos),
                width="stretch",
            )


def indicadores(datos):

    a, b, c, d = st.columns(4)

    a.metric(
        "Registros",
        f"{len(datos):,}",
    )

    b.metric(
        "Magnitud máxima",
        f"{datos.mag.max():.1f}",
    )

    c.metric(
        "Magnitud media",
        f"{datos.mag.mean():.2f}",
    )

    d.metric(
        "Profundidad media",
        f"{datos.depth.mean():.2f} km",
    )


def mapa_geografico(datos):

    puntos = datos.dropna(
        subset=["latitude", "longitude"]
    ).copy()

    if puntos.empty:

        st.info("No hay coordenadas disponibles.")
        return

    puntos["color"] = (
        puntos["categoria_magnitud"]
        .astype(object)
        .map(
            lambda categoria: [
                round(valor * 255)
                for valor in to_rgba(
                    v.COLORES.get(categoria, "tab:blue"),
                    alpha=0.75,
                )
            ]
        )
    )

    puntos["fecha"] = puntos["time"].astype(str)

    puntos["radio"] = (
        puntos["mag"].astype(float) * 1.5
    )

    capa = pdk.Layer(
        "ScatterplotLayer",
        data=puntos[
            [
                "latitude",
                "longitude",
                "mag",
                "depth",
                "zona",
                "categoria_magnitud",
                "color",
                "fecha",
                "radio",
            ]
        ],
        get_position="[longitude, latitude]",
        get_fill_color="color",
        get_radius="radio",
        radius_units="pixels",
        radius_min_pixels=3,
        radius_max_pixels=13,
        pickable=True,
        stroked=True,
        get_line_color=[247, 240, 223, 210],
        line_width_min_pixels=0.5,
    )

    vista = pdk.ViewState(
        latitude=8.5,
        longitude=-80.0,
        zoom=6,
        pitch=0,
    )

    mapa = pdk.Deck(
        layers=[capa],
        initial_view_state=vista,
        map_provider="carto",
        map_style=(
            "https://basemaps.cartocdn.com/gl/"
            "positron-gl-style/style.json"
        ),
        tooltip={
            "text": (
                "{zona}\n"
                "Fecha: {fecha}\n"
                "Magnitud: {mag}\n"
                "Profundidad: {depth} km\n"
                "Categoría: {categoria_magnitud}\n"
                "Latitud: {latitude}\n"
                "Longitud: {longitude}"
            )
        },
    )

    with st.container(border=True):

        st.pydeck_chart(
            mapa,
            height=620,
            width="stretch",
        )

    columnas = st.columns(len(v.CATEGORIAS))

    for columna, categoria in zip(
        columnas,
        v.CATEGORIAS,
    ):

        columna.markdown(
            f"""
            <span style="
                display:inline-block;
                width:12px;
                height:12px;
                background:{v.COLORES[categoria]};
                margin-right:6px;
            "></span>
            {categoria}
            """,
            unsafe_allow_html=True,
        )

    st.caption(
        "Epicentros según las coordenadas del catálogo USGS "
        "- Mapa base CARTO / OpenStreetMap. "
        "El mapa base requiere conexión a Internet."
    )


datos = datos_catalogo()


PAGINAS = [
    "Catálogo sísmico",
    "Panorama histórico",
    "Análisis estadístico",
    "Cartografía sísmica",
    "Asistente",
]


if "pagina_atlas" not in st.session_state:

    st.session_state.pagina_atlas = PAGINAS[0]


with st.sidebar:

    st.title("Menu", anchor=False)

    for opcion in PAGINAS:

        st.button(
            opcion,
            key="nav_" + opcion,
            width="stretch",
            type=(
                "primary"
                if st.session_state.pagina_atlas == opcion
                else "secondary"
            ),
            on_click=lambda valor=opcion: (
                st.session_state.update(
                    pagina_atlas=valor
                )
            ),
        )


pagina = st.session_state.pagina_atlas


st.title(
    "PanaQuake Analytics",
    anchor=False,
)

st.caption(
    f"Actividad sísmica histórica de Panamá - "
    f"{datos.ano.min()} - {datos.ano.max()}"
)


if pagina == "Panorama histórico":

    st.header(
        "Panorama histórico",
        anchor=False,
    )

    indicadores(datos)

    figura(
        v.grafica_frecuencia_anual,
        datos,
        original=True,
    )

    a, b = st.columns(2)

    with a:

        figura(
            v.grafica_distribucion_magnitudes,
            datos,
            original=True,
        )

    with b:

        figura(
            v.grafica_top_zonas,
            datos,
            original=True,
        )

    archivo = GRAFICAS / "08_dashboard_completo.png"

    if archivo.exists():

        st.download_button(
            "Descargar dashboard (PNG)",
            archivo.read_bytes(),
            file_name=archivo.name,
            mime="image/png",
        )


elif pagina in (
    "Análisis estadístico",
    "Cartografía sísmica",
    "Catálogo sísmico",
):

    st.header(
        pagina,
        anchor=False,
    )

    with st.container(
        border=True,
        key="panel_filtros",
    ):

        a, b = st.columns(2)

        with a:

            anios = st.slider(
                "Periodo",
                int(datos.ano.min()),
                int(datos.ano.max()),
                (
                    int(datos.ano.min()),
                    int(datos.ano.max()),
                ),
            )

        with b:

            categorias = st.multiselect(
                "Categorías de magnitud",
                v.CATEGORIAS,
                default=v.CATEGORIAS,
            )

        c, e = st.columns(2)

        with c:

            magnitudes = st.slider(
                "Magnitud",
                float(datos.mag.min()),
                float(datos.mag.max()),
                (
                    float(datos.mag.min()),
                    float(datos.mag.max()),
                ),
                step=0.1,
            )

        with e:

            zona = st.selectbox(
                "Zona",
                ["Todas"]
                + sorted(
                    datos.zona.dropna().unique().tolist()
                ),
            )

    d = datos[
        datos.ano.between(*anios)
        & datos.categoria_magnitud.isin(categorias)
        & datos.mag.between(*magnitudes)
    ]

    if zona != "Todas":

        d = d[d.zona == zona]

    sin_filtros = len(d) == len(datos)

    if d.empty:

        st.info(
            "No hay registros para los filtros seleccionados."
        )

    else:

        indicadores(d)

        if pagina == "Análisis estadístico":

            figura(
                v.grafica_frecuencia_anual,
                d,
                original=sin_filtros,
            )

            a, b = st.columns(2)

            with a:

                figura(
                    v.grafica_distribucion_magnitudes,
                    d,
                    original=sin_filtros,
                )

            with b:

                figura(
                    v.grafica_frecuencia_mensual,
                    d,
                    original=sin_filtros,
                )

            c, e = st.columns(2)

            with c:

                figura(
                    v.grafica_top_zonas,
                    d,
                    original=sin_filtros,
                )

            with e:

                figura(
                    v.grafica_profundidad_magnitud,
                    d,
                    original=sin_filtros,
                )

            f, g = st.columns(2)

            with f:

                figura(
                    v.grafica_mapa_sismos,
                    d,
                    original=sin_filtros,
                )

            with g:

                columnas = [
                    "mag",
                    "depth",
                    "latitude",
                    "longitude",
                ]

                if (
                    len(d) > 1
                    and d[columnas].nunique().gt(1).sum() >= 2
                ):

                    figura(
                        v.grafica_correlacion,
                        d,
                        original=sin_filtros,
                    )

                else:

                    st.info(
                        "Datos insuficientes para "
                        "calcular correlaciones."
                    )

        elif pagina == "Cartografía sísmica":

            mapa_geografico(d)

        else:

            st.dataframe(
                d.sort_values(
                    "time",
                    ascending=False,
                ),
                hide_index=True,
                width="stretch",
            )

            st.download_button(
                "Descargar selección CSV",
                d.to_csv(index=False).encode("utf-8"),
                file_name="sismos_filtrados.csv",
                mime="text/csv",
            )


elif pagina == "Asistente":

    st.header(
        "Asistente",
        anchor=False,
    )

    st.caption(
        "Consultas sobre el catálogo histórico de Panamá. "
        "No ofrece alertas ni predicciones."
    )

    if "atlas_mensajes" not in st.session_state:

        st.session_state.atlas_mensajes = []

    if st.button("Nueva conversación"):

        sesion = st.session_state.pop(
            "atlas_sesion",
            None,
        )

        if sesion is not None:

            sesion.cliente.close()

        st.session_state.atlas_mensajes = []

        st.rerun()

    with st.chat_message("assistant"):

        st.markdown(
            "Bienvenido al Atlas Sísmico. "
            "Puedes consultar magnitudes, fechas, zonas "
            "y estadísticas del catálogo."
        )

    pregunta = None

    if not st.session_state.atlas_mensajes:

        sugerencias = [
            "¿Cuántos sismos contiene el catálogo?",
            "¿Cuál fue la magnitud máxima?",
            "¿Qué significa la profundidad?",
        ]

        for columna, texto in zip(
            st.columns(3),
            sugerencias,
        ):

            if columna.button(texto):

                pregunta = texto

    for mensaje in st.session_state.atlas_mensajes:

        with st.chat_message(mensaje["role"]):

            st.markdown(mensaje["content"])

    entrada = st.chat_input(
        "Escribe tu pregunta..."
    )

    pregunta = entrada or pregunta

    if pregunta:

        st.session_state.atlas_mensajes.append(
            {
                "role": "user",
                "content": pregunta,
            }
        )

        with st.chat_message("user"):

            st.markdown(pregunta)

        with st.chat_message("assistant"):

            with st.spinner("Consultando..."):

                try:

                    from src.chatbot import (
                        crear_conversacion,
                        preguntar,
                    )

                    if "atlas_sesion" not in st.session_state:

                        st.session_state.atlas_sesion = (
                            crear_conversacion()
                        )

                    respuesta = preguntar(
                        st.session_state.atlas_sesion,
                        pregunta,
                    )

                except Exception:

                    respuesta = (
                        "El servicio de consultas no está "
                        "disponible en este momento. "
                        "Verifica la configuración de Gemini. "
                        "Puedes seguir explorando las gráficas "
                        "y el catálogo."
                    )

            st.markdown(respuesta)

        st.session_state.atlas_mensajes.append(
            {
                "role": "assistant",
                "content": respuesta,
            }
        )