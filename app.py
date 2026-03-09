import pandas as pd
import streamlit as st
import plotly.express as px

# ===============================
# CONFIGURAÇÃO GERAL
# ===============================
st.set_page_config(
    page_title="Dashboard Financeira",
    layout="wide"
)

st.markdown("""
<style>
body {
    background-color: #0f172a;
}
div[data-testid="metric-container"] {
    background-color: #111827;
    padding: 20px;
    border-radius: 12px;
    border-left: 5px solid #2563eb;
}
</style>
""", unsafe_allow_html=True)

st.title("Faturamento zaaz telecom")

# ===============================
# CARREGAR DADOS
# ===============================
@st.cache_data
def load_data():
    df = pd.read_excel("base de dash.xlsx")

    df.columns = [
        "UF", "MES", "SCM", "MOM_1_SCM",
        "SVA", "MOM_12_SVA",
        "SERVICO", "TOTAL",
        "MOM_13", "EMPTY",
        "MES_TOTAL", "TOTAL_GERAL",
        "MOM_1_TOTAL"
    ]

    df = df[df["UF"] != "UF"]

    for col in ["SCM", "SVA", "SERVICO", "TOTAL", "MOM_1_TOTAL"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    return df

df = load_data()

# ===============================
# FILTROS
# ===============================
st.sidebar.header("Filtros")

uf = st.sidebar.selectbox(
    "UF",
    ["Todas"] + sorted(df["UF"].dropna().unique())
)

if uf != "Todas":
    df = df[df["UF"] == uf]

# ===============================
# KPIs
# ===============================
total = df["TOTAL"].sum()
media = df["TOTAL"].mean()
melhor_mes = df.loc[df["TOTAL"].idxmax()]["MES"]
crescimento = df["MOM_1_TOTAL"].mean()

if pd.isna(crescimento):
    crescimento = 0
else:
    crescimento *= 100

if crescimento > 0:
    cor_crescimento = "🟢"
elif crescimento < 0:
    cor_crescimento = "🔴"
else:
    cor_crescimento = "⚪"


k1, k2, k3, k4 = st.columns(4)

k1.metric("Faturamento Total", f"R$ {total:,.2f}")
k2.metric("Média Mensal", f"R$ {media:,.2f}")
k3.metric("Crescimento M/M", f"{crescimento:.2f}%", cor_crescimento)
k4.metric("Melhor Mês", melhor_mes)

st.markdown("---")

# ===============================
# GRÁFICO PRINCIPAL
# ===============================
st.subheader("📈 Evolução Mensal do Faturamento")

fig_linha = px.line(
    df,
    x="MES",
    y="TOTAL",
    markers=True,
    template="plotly_dark"
)

st.plotly_chart(fig_linha, use_container_width=True)

# ===============================
# COMPOSIÇÃO
# ===============================
st.subheader("Composição do Faturamento")

df_long = df.melt(
    id_vars=["MES"],
    value_vars=["SCM", "SVA", "SERVICO"],
    var_name="Tipo",
    value_name="Valor"
)

fig_stack = px.bar(
    df_long,
    x="MES",
    y="Valor",
    color="Tipo",
    barmode="stack",
    template="plotly_dark"
)

st.plotly_chart(fig_stack, use_container_width=True)

# ===============================
# TABELA FINAL
# ===============================
st.subheader("Detalhamento dos Dados")
st.dataframe(df, use_container_width=True)
