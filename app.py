import streamlit as st
import pandas as pd
import plotly.express as px
from io import BytesIO

# =========================
# Configuración inicial
# =========================
st.set_page_config(page_title="Dashboard de Ventas", layout="wide")

# =========================
# CSS para modo oscuro y estilo moderno
# =========================
st.markdown("""
    <style>
    body, .main {
        background-color: #0e1117;
        color: #fafafa;
    }
    section[data-testid="stSidebar"] {
        background-color: #161b22;
    }
    h1, h2, h3, h4, h5, h6 {
        color: #fafafa;
    }
    div[data-testid="metric-container"] {
        background-color: #161b22;
        border-radius: 10px;
        padding: 15px;
        box-shadow: 0 0 5px rgba(250,250,250,0.1);
    }
    .stPlotlyChart, .stImage, .stPyplot {
        background-color: #0e1117;
        border-radius: 10px;
        padding: 10px;
    }
    </style>
""", unsafe_allow_html=True)

# =========================
# Cargar datos
# =========================
@st.cache_data
def load_data():
    return pd.read_excel("AnalisisDeDatos.xlsx", sheet_name="Ventas")

df = load_data()

# =========================
# Menú lateral colapsable
# =========================
with st.sidebar.expander("📊 Filtros", expanded=False):
    fecha_min, fecha_max = df["Fecha"].min(), df["Fecha"].max()
    fecha_sel = st.date_input("Rango de fechas", [fecha_min, fecha_max])

    provincias_sel = st.multiselect(
        "Provincia", options=df["Provincia"].unique(), default=df["Provincia"].unique()
    )
    vendedores_sel = st.multiselect(
        "Vendedor", options=df["Vendedor"].unique(), default=df["Vendedor"].unique()
    )
    categorias_sel = st.multiselect(
        "Categoría", options=df["Categoría"].unique(), default=df["Categoría"].unique()
    )

# =========================
# Filtrado de datos
# =========================
df_filtro = df[
    (df["Fecha"] >= pd.to_datetime(fecha_sel[0])) &
    (df["Fecha"] <= pd.to_datetime(fecha_sel[1])) &
    (df["Provincia"].isin(provincias_sel)) &
    (df["Vendedor"].isin(vendedores_sel)) &
    (df["Categoría"].isin(categorias_sel))
]

# =========================
# Botones de descarga
# =========================
def to_excel(dataframe):
    output = BytesIO()
    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        dataframe.to_excel(writer, index=False, sheet_name="Datos Filtrados")
    return output.getvalue()

with st.sidebar.expander("📥 Descargar datos"):
    st.download_button(
        label="Descargar CSV",
        data=df_filtro.to_csv(index=False).encode("utf-8"),
        file_name="datos_filtrados.csv",
        mime="text/csv"
    )

    st.download_button(
        label="Descargar Excel",
        data=to_excel(df_filtro),
        file_name="datos_filtrados.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

# =========================
# KPIs con resumen automático
# =========================
st.markdown("## 📌 Resumen General")
total_ventas = df_filtro["Ventas"].sum()
total_cantidad = df_filtro["Cantidad"].sum()
total_clientes = df_filtro["Id Cliente"].nunique()
ticket_promedio = total_ventas / total_clientes if total_clientes > 0 else 0

col1, col2, col3, col4 = st.columns(4)
col1.metric("💰 Ventas Totales", f"$ {total_ventas:,.2f}")
col2.metric("📦 Unidades Vendidas", f"{total_cantidad:,}")
col3.metric("🧍‍♂️ Clientes Únicos", f"{total_clientes:,}")
col4.metric("💳 Ticket Promedio", f"$ {ticket_promedio:,.2f}")

# =========================
# Gráficos con Plotly
# =========================

tab1, tab2, tab3, tab4 = st.tabs(["📊 Ventas", "🏆 Productos", "🧍 Clientes", "💳 Formas de Pago"])

with tab1:
    ventas_vendedor = df_filtro.groupby("Vendedor")["Ventas"].sum().reset_index().sort_values(by="Ventas", ascending=False)
    fig1 = px.bar(
        ventas_vendedor,
        x="Ventas",
        y="Vendedor",
        orientation="h",
        color="Ventas",
        color_continuous_scale="Plasma",
        title="Ventas por Vendedor",
        height=350
    )
    st.plotly_chart(fig1, use_container_width=True)

    ventas_provincia = df_filtro.groupby("Provincia")["Ventas"].sum().reset_index().sort_values(by="Ventas", ascending=False)
    fig2 = px.bar(
        ventas_provincia,
        x="Ventas",
        y="Provincia",
        orientation="h",
        color="Ventas",
        color_continuous_scale="Viridis",
        title="Ventas por Provincia",
        height=350
    )
    st.plotly_chart(fig2, use_container_width=True)

    ventas_fecha = df_filtro.groupby("Fecha")["Ventas"].sum().reset_index()
    fig4 = px.line(
        ventas_fecha,
        x="Fecha",
        y="Ventas",
        title="Evolución de Ventas",
        markers=True,
        height=350
    )
    st.plotly_chart(fig4, use_container_width=True)

with tab2:
    top_productos = df_filtro.groupby("Producto")["Ventas"].sum().reset_index().sort_values(by="Ventas", ascending=False).head(10)
    fig5 = px.bar(
        top_productos,
        x="Ventas",
        y="Producto",
        orientation="h",
        color="Ventas",
        color_continuous_scale="Inferno",
        title="Top 10 Productos Más Vendidos",
        height=350
    )
    st.plotly_chart(fig5, use_container_width=True)

with tab3:
    fig7 = px.scatter(
        df_filtro,
        x="Cantidad",
        y="Ventas",
        color="Categoría",
        title="Cantidad vs Ventas",
        height=350,
        opacity=0.7
    )
    st.plotly_chart(fig7, use_container_width=True)

with tab4:
    formas_pago = df_filtro.groupby("Forma de pago")["Ventas"].sum().reset_index()
    fig6 = px.pie(
        formas_pago,
        names="Forma de pago",
        values="Ventas",
        title="Ventas por Forma de Pago",
        color_discrete_sequence=px.colors.qualitative.Pastel,
        height=350
    )
    st.plotly_chart(fig6, use_container_width=True)

st.markdown("**Dashboard generado con Streamlit | Modo Oscuro | Gráficos Interactivos con Plotly**")
