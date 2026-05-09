import streamlit as st
import pandas as pd
import plotly.express as px
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="Dashboard producción industrial",
    layout="wide"
)

# =========================
# ESTILOS GENERALES
# =========================
st.markdown("""
<style>

.main {
    background-color: #F3F4F6;
}

h1, h2, h3 {
    color: #111827;
}

/* =========================
   KPIs
========================= */

.kpi-card {
    background-color: white;
    padding: 22px;
    border-radius: 18px;
    border: 1px solid #E5E7EB;
    box-shadow: 0px 4px 14px rgba(0,0,0,0.06);

    height: 150px;

    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;

    text-align: center;

    transition: 0.3s;
}

.kpi-card:hover {
    transform: translateY(-3px);
}

.kpi-title {
    font-size: 15px;
    color: #6B7280;
    font-weight: 600;
    margin-bottom: 10px;
}

.kpi-value {
    font-size: 30px;
    color: #111827;
    font-weight: 800;
}

.kpi-red {
    color: #B91C1C;
}

/* =========================
   SIDEBAR
========================= */

div[data-baseweb="select"] {
    background-color: white;
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)

# =========================
# TITULO
# =========================
st.title("Dashboard de producción industrial")

st.write(
    "Aplicación para analizar el desempeño de líneas de producción "
    "por fecha, turno y productividad."
)

# =========================
# CARGA DE DATOS
# =========================
@st.cache_data
def cargar_datos():

    df = pd.read_csv("produccion_planta.csv")

    df["fecha"] = pd.to_datetime(df["fecha"])

    columnas_requeridas = [
        "fecha",
        "linea",
        "turno",
        "unidades_producidas",
        "unidades_defectuosas",
        "tiempo_operacion_min"
    ]

    columnas_faltantes = [
        col for col in columnas_requeridas
        if col not in df.columns
    ]

    if columnas_faltantes:
        st.error(f"Faltan columnas: {columnas_faltantes}")
        st.stop()

    # Indicadores calculados
    df["tasa_defectos"] = (
        df["unidades_defectuosas"] /
        df["unidades_producidas"]
    )

    df["productividad_min"] = (
        df["unidades_producidas"] /
        df["tiempo_operacion_min"]
    )

    return df

datos = cargar_datos()

# =========================
# SIDEBAR
# =========================
st.sidebar.header("Filtros")

lineas = ["Todas"] + sorted(datos["linea"].unique())
turnos = ["Todos"] + sorted(datos["turno"].unique())

linea_seleccionada = st.sidebar.selectbox(
    "Línea de producción",
    lineas
)

turno_seleccionado = st.sidebar.selectbox(
    "Turno",
    turnos
)

fecha_min = datos["fecha"].min()
fecha_max = datos["fecha"].max()

rango_fechas = st.sidebar.date_input(
    "Rango de fechas",
    value=(fecha_min, fecha_max),
    min_value=fecha_min,
    max_value=fecha_max
)

# =========================
# FILTROS
# =========================
datos_filtrados = datos.copy()

if linea_seleccionada != "Todas":
    datos_filtrados = datos_filtrados[
        datos_filtrados["linea"] == linea_seleccionada
    ]

if turno_seleccionado != "Todos":
    datos_filtrados = datos_filtrados[
        datos_filtrados["turno"] == turno_seleccionado
    ]

if len(rango_fechas) == 2:

    inicio, fin = rango_fechas

    datos_filtrados = datos_filtrados[
        (datos_filtrados["fecha"] >= pd.to_datetime(inicio)) &
        (datos_filtrados["fecha"] <= pd.to_datetime(fin))
    ]

if datos_filtrados.empty:
    st.warning("No hay datos para los filtros seleccionados.")
    st.stop()

# =========================
# KPIs
# =========================
produccion_total = datos_filtrados["unidades_producidas"].sum()

defectuosas_total = datos_filtrados[
    "unidades_defectuosas"
].sum()

tasa_defectos = (
    defectuosas_total /
    produccion_total
)

tiempo_promedio = datos_filtrados[
    "tiempo_operacion_min"
].mean()

productividad = (
    produccion_total /
    datos_filtrados["tiempo_operacion_min"].sum()
)

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-title">
            Producción total
        </div>
        <div class="kpi-value">
            {produccion_total:,.0f}
        </div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-title">
            Tasa de defectos
        </div>
        <div class="kpi-value kpi-red">
            {tasa_defectos:.2%}
        </div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-title">
            Tiempo promedio
        </div>
        <div class="kpi-value">
            {tiempo_promedio:.2f} min
        </div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-title">
            Productividad/min
        </div>
        <div class="kpi-value">
            {productividad:.2f}
        </div>
    </div>
    """, unsafe_allow_html=True)

# =========================
# TABS
# =========================
tab1, tab2, tab3 = st.tabs([
    "Evolución",
    "Comparación",
    "Datos filtrados"
])

# =========================
# TAB 1
# =========================
with tab1:

    st.subheader(
        "Evolución temporal de unidades producidas"
    )

    produccion_fecha = datos_filtrados.groupby(
        "fecha",
        as_index=False
    )["unidades_producidas"].sum()

    fig_linea = px.line(
        produccion_fecha,
        x="fecha",
        y="unidades_producidas",
        markers=True,
        title="Unidades producidas por fecha"
    )

    fig_linea.update_traces(
        line_color="#4B5563",
        marker_color="#B91C1C"
    )

    fig_linea.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        title_font_color="#111827",
        font_color="#374151"
    )

    st.plotly_chart(
        fig_linea,
        use_container_width=True
    )

# =========================
# TAB 2
# =========================
with tab2:

    st.subheader(
        "Comparación de tasa de defectos por línea"
    )

    defectos_linea = datos_filtrados.groupby(
        "linea",
        as_index=False
    ).agg(
        unidades_producidas=(
            "unidades_producidas",
            "sum"
        ),
        unidades_defectuosas=(
            "unidades_defectuosas",
            "sum"
        )
    )

    defectos_linea["tasa_defectos"] = (
        defectos_linea["unidades_defectuosas"] /
        defectos_linea["unidades_producidas"]
    )

    fig, ax = plt.subplots(figsize=(9, 5))

    colores = [
        "#B91C1C"
        if valor == defectos_linea[
            "tasa_defectos"
        ].max()
        else "#6B7280"
        for valor in defectos_linea[
            "tasa_defectos"
        ]
    ]

    ax.bar(
        defectos_linea["linea"],
        defectos_linea["tasa_defectos"],
        color=colores
    )

    ax.set_title(
        "Tasa de defectos por línea",
        fontsize=14
    )

    ax.set_xlabel("Línea de producción")
    ax.set_ylabel("Tasa de defectos")

    ax.yaxis.set_major_formatter(
        lambda x, pos: f"{x:.1%}"
    )

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    st.pyplot(fig)

# =========================
# TAB 3
# =========================
with tab3:

    st.subheader("Datos filtrados")

    st.dataframe(
        datos_filtrados,
        use_container_width=True
    )

# =========================
# LECTURA ANALITICA
# =========================
st.markdown("### Lectura analítica")

st.write(
    "El dashboard permite identificar qué líneas producen "
    "más unidades, cuáles presentan mayor tasa de defectos "
    "y cómo cambia la producción a lo largo del tiempo. "
    "Esto facilita tomar decisiones sobre control de calidad, "
    "turnos críticos y eficiencia operativa."
)