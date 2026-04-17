# ============================================================
# SISTEMA COMANDO B2B — MÓVEIS & FERRAGENS  v2.0
# app.py — Streamlit + AgGrid + Pandas
# ============================================================

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import date, timedelta
import random
from st_aggrid import AgGrid, GridOptionsBuilder, JsCode, GridUpdateMode

# ──────────────────────────────────────────────────────────────
# CONFIGURAÇÃO DA PÁGINA
# ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Comando B2B · Móveis & Ferragens",
    page_icon="⬡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ──────────────────────────────────────────────────────────────
# CSS GLOBAL — DARK INDUSTRIAL
# ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── Reset Streamlit ── */
#MainMenu, header, footer { visibility: hidden; height: 0; }
[data-testid="stAppViewContainer"] { background: #111111; }
[data-testid="stSidebar"]          { background: #141414; }
[data-testid="block-container"]    {
    padding: 0 2.5rem 2rem 2.5rem;
    max-width: 100%;
}
/* ── Scrollbar ── */
::-webkit-scrollbar { width: 5px; height: 5px; }
::-webkit-scrollbar-track { background: #1A1A1A; }
::-webkit-scrollbar-thumb { background: #D4A373; border-radius: 3px; }

/* ── Topbar custom ── */
.topbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 1.1rem 0 0.6rem 0;
    border-bottom: 1px solid #2a2a2a;
    margin-bottom: 1.4rem;
}
.topbar-logo {
    font-family: 'Courier New', monospace;
    font-size: 1.35rem;
    font-weight: 700;
    color: #D4A373;
    letter-spacing: 0.18em;
    text-transform: uppercase;
}
.topbar-badge {
    background: #D4A373;
    color: #111;
    font-size: 0.65rem;
    font-weight: 800;
    padding: 2px 8px;
    border-radius: 2px;
    margin-left: 10px;
    letter-spacing: 0.1em;
    vertical-align: middle;
}
.topbar-date {
    color: #555;
    font-size: 0.78rem;
    font-family: 'Courier New', monospace;
}

/* ── Tabs ── */
[data-testid="stTabs"] > div:first-child {
    border-bottom: 1px solid #2a2a2a;
    gap: 0;
}
button[data-baseweb="tab"] {
    background: transparent !important;
    color: #555 !important;
    font-size: 0.78rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.12em !important;
    text-transform: uppercase !important;
    padding: 0.5rem 1.4rem !important;
    border-bottom: 2px solid transparent !important;
    border-radius: 0 !important;
    transition: all 0.2s !important;
}
button[data-baseweb="tab"]:hover { color: #D4A373 !important; }
button[aria-selected="true"][data-baseweb="tab"] {
    color: #D4A373 !important;
    border-bottom: 2px solid #D4A373 !important;
}
[data-testid="stTabsContent"] { padding-top: 1.2rem; }

/* ── KPI Cards ── */
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 1px;
    background: #222;
    border: 1px solid #2a2a2a;
    border-radius: 4px;
    overflow: hidden;
    margin-bottom: 1.4rem;
}
.kpi-cell {
    background: #1A1A1A;
    padding: 1rem 1.3rem;
    display: flex;
    flex-direction: column;
    gap: 4px;
}
.kpi-label {
    color: #444;
    font-size: 0.65rem;
    font-weight: 700;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    font-family: 'Courier New', monospace;
}
.kpi-value {
    color: #E8E0D5;
    font-size: 1.7rem;
    font-weight: 300;
    line-height: 1;
    font-family: 'Courier New', monospace;
}
.kpi-sub {
    color: #555;
    font-size: 0.68rem;
    margin-top: 2px;
}
.kpi-accent { color: #D4A373; }
.kpi-danger { color: #E05252; }
.kpi-warn   { color: #E0A852; }
.kpi-ok     { color: #52C07A; }

/* ── Section header ── */
.sec-header {
    display: flex;
    align-items: baseline;
    gap: 10px;
    margin-bottom: 0.9rem;
}
.sec-title {
    color: #E8E0D5;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    font-family: 'Courier New', monospace;
}
.sec-line {
    flex: 1;
    height: 1px;
    background: #222;
}
.sec-count {
    color: #D4A373;
    font-size: 0.68rem;
    font-family: 'Courier New', monospace;
}

/* ── Filter row ── */
.filter-row {
    display: flex;
    gap: 8px;
    align-items: center;
    margin-bottom: 0.9rem;
    flex-wrap: wrap;
}
.filter-label {
    color: #444;
    font-size: 0.65rem;
    font-family: 'Courier New', monospace;
    text-transform: uppercase;
    letter-spacing: 0.1em;
}

/* ── Selectbox ── */
[data-testid="stSelectbox"] label { display: none !important; }
[data-testid="stSelectbox"] > div > div {
    background: #1E1E1E !important;
    border: 1px solid #2a2a2a !important;
    border-radius: 3px !important;
    color: #aaa !important;
    font-size: 0.78rem !important;
    min-height: 32px !important;
}
[data-testid="stSelectbox"] > div > div:hover {
    border-color: #D4A373 !important;
}

/* ── Text input ── */
[data-testid="stTextInput"] label { display: none !important; }
[data-testid="stTextInput"] input {
    background: #1E1E1E !important;
    border: 1px solid #2a2a2a !important;
    border-radius: 3px !important;
    color: #E8E0D5 !important;
    font-size: 0.78rem !important;
    padding: 5px 10px !important;
    font-family: 'Courier New', monospace !important;
}
[data-testid="stTextInput"] input:focus {
    border-color: #D4A373 !important;
    box-shadow: 0 0 0 1px #D4A37333 !important;
}

/* ── Churn badges ── */
.badge {
    display: inline-block;
    padding: 2px 8px;
    border-radius: 2px;
    font-size: 0.65rem;
    font-weight: 800;
    letter-spacing: 0.1em;
}
.badge-crit  { background: #3D1A1A; color: #E05252; border: 1px solid #E05252; }
.badge-alert { background: #3D2E1A; color: #E0A852; border: 1px solid #E0A852; }
.badge-ok    { background: #1A3D25; color: #52C07A; border: 1px solid #52C07A; }

/* ── 360 result card ── */
.card-360 {
    background: #1A1A1A;
    border: 1px solid #2a2a2a;
    border-radius: 4px;
    padding: 1.2rem 1.5rem;
    margin-bottom: 1rem;
}
.card-360-title {
    color: #D4A373;
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    font-family: 'Courier New', monospace;
    margin-bottom: 0.6rem;
}
.card-360-name {
    color: #E8E0D5;
    font-size: 1.3rem;
    font-weight: 300;
    margin-bottom: 0.4rem;
}
.card-360-meta {
    color: #555;
    font-size: 0.72rem;
    font-family: 'Courier New', monospace;
}

/* ── Plotly override ── */
.stPlotlyChart { border: 1px solid #222; border-radius: 4px; overflow: hidden; }

/* ── Divider ── */
hr { border-color: #1E1E1E !important; margin: 1.2rem 0 !important; }
</style>
""", unsafe_allow_html=True)


# ──────────────────────────────────────────────────────────────
# CONEXÃO SUPABASE (opcional — usa mock se não configurado)
# ──────────────────────────────────────────────────────────────
SUPABASE_ATIVO = False
try:
    from supabase import create_client
    if "SUPABASE_URL" in st.secrets and "SUPABASE_KEY" in st.secrets:
        _sb = create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])
        SUPABASE_ATIVO = True
except Exception:
    pass

def carregar_do_supabase():
    """Carrega dados reais do Supabase quando configurado."""
    df_ped = pd.DataFrame(_sb.table("v_logistica_ativa").select("*").execute().data)
    df_cli = pd.DataFrame(_sb.table("clientes").select("*").execute().data)
    df_chu = pd.DataFrame(_sb.table("v_churn_alerta").select("*").execute().data)
    df_mix = pd.DataFrame(_sb.table("v_mix_ausente").select("*").execute().data)
    # Converte datas
    for col in ["data_pedido","data_faturamento","data_expedicao","data_entrega","data_prev_entrega"]:
        if col in df_ped.columns:
            df_ped[col] = pd.to_datetime(df_ped[col], errors="coerce").dt.date
    if "ultima_compra" in df_chu.columns:
        df_chu["ultima_compra"] = pd.to_datetime(df_chu["ultima_compra"], errors="coerce").dt.date
    return df_ped, df_cli, df_chu, df_mix

# ──────────────────────────────────────────────────────────────
# MOCK DATA — Geração determinística
# ──────────────────────────────────────────────────────────────
random.seed(42)
np.random.seed(42)

FABRICAS = [
    {"nome": "Grass Brasil",   "sla_fat": 2,  "sla_ent": 7},
    {"nome": "Häfele",         "sla_fat": 1,  "sla_ent": 5},
    {"nome": "Hettich",        "sla_fat": 2,  "sla_ent": 8},
    {"nome": "Blum",           "sla_fat": 1,  "sla_ent": 6},
    {"nome": "King Slide",     "sla_fat": 3,  "sla_ent": 10},
    {"nome": "Accuride",       "sla_fat": 2,  "sla_ent": 7},
    {"nome": "Papaiz",         "sla_fat": 2,  "sla_ent": 6},
]
TRANSPORTADORAS = ["Rodonaves", "TNT Mercúrio", "Jamef", "Braspress", "Correios"]
STATUS_LIST = [
    "Aguardando Faturamento", "Faturado", "Em Trânsito",
    "Entregue", "Cancelado",
]
SEGMENTOS = ["Marcenaria", "Ferragens", "Distribuidora", "Indústria", "Revenda"]
CATEGORIAS = ["Corrediças", "Dobradiças", "Puxadores", "Parafusos", "Perfis", "MDF/Painéis"]

CLIENTES_MOCK = [
    ("12345678000195", "Marcenaria Estrela do Norte", "Maceió",       "AL", 30,  "Marcenaria"),
    ("98765432000101", "Ferragens Progresso Ltda",    "Recife",        "PE", 45,  "Ferragens"),
    ("11223344000182", "Madeiras & Cia Dist.",         "Salvador",      "BA", 20,  "Distribuidora"),
    ("55667788000173", "Industria Moveleira Alfa",     "Arapiraca",     "AL", 60,  "Indústria"),
    ("22334455000164", "Móveis Sob Medida ME",         "João Pessoa",   "PB", 25,  "Marcenaria"),
    ("33445566000155", "Ferragen Sul Atacado",          "Fortaleza",     "CE", 35,  "Ferragens"),
    ("44556677000146", "Madeireira 3 Irmãos",          "Natal",         "RN", 40,  "Distribuidora"),
    ("55668899000137", "Cozinhas Bello Design",        "Campina Grande","PB", 28,  "Marcenaria"),
    ("66779900000128", "Maquenorte Ferragens",         "Teresina",      "PI", 50,  "Ferragens"),
    ("77880011000119", "Planejados do Sertão",         "Caruaru",       "PE", 22,  "Marcenaria"),
    ("88990022000100", "Distribuidora Central NE",     "Maceió",        "AL", 55,  "Distribuidora"),
    ("99001133000191", "MDF & Corte Fácil",            "Aracaju",       "SE", 18,  "Indústria"),
]


@st.cache_data
def gerar_dados():
    today = date.today()

    # ── Clientes ──
    clientes = []
    for cnpj, nome, cidade, uf, ciclo, seg in CLIENTES_MOCK:
        status_fin = random.choices(
            ["Regular", "Regular", "Regular", "Atenção", "Bloqueado"],
            weights=[60, 15, 15, 7, 3]
        )[0]
        clientes.append({
            "cnpj": cnpj,
            "razao_social": nome,
            "cidade": cidade,
            "uf": uf,
            "ciclo_medio_compra": ciclo,
            "segmento": seg,
            "limite_credito": random.choice([10000, 20000, 30000, 50000, 80000]),
            "saldo_devedor": random.uniform(0, 15000),
            "status_financeiro": status_fin,
        })
    df_clientes = pd.DataFrame(clientes)

    # ── Pedidos ──
    pedidos = []
    num_counter = 1
    for i in range(120):
        cli = CLIENTES_MOCK[i % len(CLIENTES_MOCK)]
        fab = random.choice(FABRICAS)
        tra = random.choice(TRANSPORTADORAS)

        dt_ped = today - timedelta(days=random.randint(0, 180))
        status = random.choices(
            STATUS_LIST,
            weights=[20, 15, 20, 40, 5]
        )[0]

        # Datas dependentes do status
        dt_fat = dt_exp = dt_ent = dt_prev = None
        dias_fat = None
        dias_tra = None

        if status in ["Faturado", "Em Trânsito", "Entregue", "Cancelado"]:
            atraso_fat = random.randint(0, fab["sla_fat"] + 3)
            dt_fat = dt_ped + timedelta(days=atraso_fat)
            dias_fat = (dt_fat - dt_ped).days

        if status in ["Em Trânsito", "Entregue"]:
            dt_exp = dt_fat + timedelta(days=random.randint(0, 2))
            dt_prev = dt_exp + timedelta(days=fab["sla_ent"])

        if status == "Entregue":
            atraso_ent = random.randint(-2, 5)
            dt_ent = dt_prev + timedelta(days=atraso_ent)
            dias_tra = (dt_ent - dt_exp).days if dt_exp else None

        # Dias para faturar (pedidos ainda não faturados)
        if status == "Aguardando Faturamento":
            dias_fat = (today - dt_ped).days

        fat_no_prazo = True
        if status == "Aguardando Faturamento" and dias_fat is not None:
            fat_no_prazo = dias_fat <= fab["sla_fat"]

        ent_atrasada = False
        if dt_prev and not dt_ent and today > dt_prev:
            ent_atrasada = True
        if dt_ent and dt_prev and dt_ent > dt_prev:
            ent_atrasada = True

        valor = round(random.uniform(800, 28000), 2)

        # Categorias compradas
        n_cats = random.randint(1, 3)
        cats = random.sample(CATEGORIAS, n_cats)

        pedidos.append({
            "numero_pedido":      f"PED-{2024}-{num_counter:04d}",
            "cliente":            cli[1],
            "cnpj":               cli[0],
            "cidade_cliente":     cli[2],
            "uf_cliente":         cli[3],
            "fabrica":            fab["nome"],
            "sla_faturamento":    fab["sla_fat"],
            "transportadora":     tra,
            "data_pedido":        dt_ped,
            "data_faturamento":   dt_fat,
            "data_expedicao":     dt_exp,
            "data_entrega":       dt_ent,
            "data_prev_entrega":  dt_prev,
            "valor_total":        valor,
            "valor_comissao":     round(valor * 0.05, 2),
            "status":             status,
            "dias_para_faturar":  dias_fat,
            "dias_de_transporte": dias_tra,
            "faturamento_no_prazo": fat_no_prazo,
            "entrega_atrasada":   ent_atrasada,
            "categorias":         ", ".join(cats),
        })
        num_counter += 1

    df_pedidos = pd.DataFrame(pedidos)

    # ── Última compra por cliente ──
    df_ult = (
        df_pedidos[df_pedidos["status"] != "Cancelado"]
        .groupby("cnpj")
        .agg(
            ultima_compra=("data_pedido", "max"),
            total_pedidos=("numero_pedido", "count"),
            volume_total=("valor_total", "sum"),
            ticket_medio=("valor_total", "mean"),
        )
        .reset_index()
    )

    df_churn = df_clientes.merge(df_ult, on="cnpj", how="left")
    df_churn["dias_sem_compra"] = df_churn["ultima_compra"].apply(
        lambda d: (today - d).days if pd.notna(d) else None
    )
    df_churn["pct_ciclo"] = (
        df_churn["dias_sem_compra"] / df_churn["ciclo_medio_compra"] * 100
    ).round(1)

    def risco(row):
        if pd.isna(row["dias_sem_compra"]):
            return "SEM COMPRAS"
        if row["dias_sem_compra"] > row["ciclo_medio_compra"] * 2:
            return "CRÍTICO"
        if row["dias_sem_compra"] > row["ciclo_medio_compra"]:
            return "ALERTA"
        return "OK"

    df_churn["risco_churn"] = df_churn.apply(risco, axis=1)

    # ── Mix ausente simulado ──
    mix_rows = []
    cat_map = {
        "Corrediças":  ["Dobradiças", "Puxadores"],
        "Dobradiças":  ["Puxadores", "Parafusos"],
        "MDF/Painéis": ["Parafusos", "Perfis"],
    }
    for _, row in df_pedidos[df_pedidos["status"] != "Cancelado"].drop_duplicates("cnpj").iterrows():
        cats_cli = row["categorias"].split(", ")
        for cat in cats_cli:
            if cat in cat_map:
                for sugestao in cat_map[cat]:
                    if sugestao not in cats_cli:
                        mix_rows.append({
                            "cnpj": row["cnpj"],
                            "razao_social": row["cliente"],
                            "categoria_comprada": cat,
                            "categoria_sugerida": sugestao,
                        })
    df_mix = pd.DataFrame(mix_rows).drop_duplicates()

    return df_pedidos, df_clientes, df_churn, df_mix


if SUPABASE_ATIVO:
    df_pedidos, df_clientes, df_churn, df_mix = carregar_do_supabase()
else:
    df_pedidos, df_clientes, df_churn, df_mix = gerar_dados()
today = date.today()


# ──────────────────────────────────────────────────────────────
# HELPERS
# ──────────────────────────────────────────────────────────────
def fmt_brl(v):
    if pd.isna(v):
        return "—"
    return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def fmt_pct(v):
    if pd.isna(v):
        return "—"
    return f"{v:.1f}%"

def sec_header(title, count=None):
    count_html = f'<span class="sec-count">({count})</span>' if count is not None else ""
    st.markdown(f"""
    <div class="sec-header">
      <span class="sec-title">{title}</span>
      {count_html}
      <span class="sec-line"></span>
    </div>""", unsafe_allow_html=True)


def plotly_dark():
    return dict(
        paper_bgcolor="#111111",
        plot_bgcolor="#1A1A1A",
        font=dict(color="#888", family="Courier New", size=11),
        xaxis=dict(gridcolor="#222", zerolinecolor="#222", tickfont=dict(color="#666")),
        yaxis=dict(gridcolor="#222", zerolinecolor="#222", tickfont=dict(color="#666")),
        margin=dict(l=16, r=16, t=40, b=16),
    )


# ──────────────────────────────────────────────────────────────
# TOPBAR
# ──────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="topbar">
  <div class="topbar-logo">
    ⬡ Comando B2B
    <span class="topbar-badge">MÓVEIS & FERRAGENS</span>
  </div>
  <div class="topbar-date">{today.strftime('%A, %d %b %Y').upper()}</div>
</div>
""", unsafe_allow_html=True)


# ──────────────────────────────────────────────────────────────
# KPIs GLOBAIS
# ──────────────────────────────────────────────────────────────
df_ativos = df_pedidos[~df_pedidos["status"].isin(["Cancelado"])]
total_pedidos     = len(df_ativos)
volume_total      = df_ativos["valor_total"].sum()
comissao_total    = df_ativos["valor_comissao"].sum()
pedidos_atrasados = df_pedidos[df_pedidos["entrega_atrasada"] == True].shape[0]
churn_critico     = df_churn[df_churn["risco_churn"] == "CRÍTICO"].shape[0]
pct_48h           = (
    df_ativos[df_ativos["dias_para_faturar"].notna() & (df_ativos["dias_para_faturar"] <= 2)].shape[0]
    / max(df_ativos[df_ativos["dias_para_faturar"].notna()].shape[0], 1) * 100
)

st.markdown(f"""
<div class="kpi-grid">
  <div class="kpi-cell">
    <span class="kpi-label">Pedidos Ativos</span>
    <span class="kpi-value">{total_pedidos}</span>
    <span class="kpi-sub">últimos 180 dias</span>
  </div>
  <div class="kpi-cell">
    <span class="kpi-label">Volume Total</span>
    <span class="kpi-value kpi-accent">{fmt_brl(volume_total)}</span>
    <span class="kpi-sub">comissão: {fmt_brl(comissao_total)}</span>
  </div>
  <div class="kpi-cell">
    <span class="kpi-label">Entregas Atrasadas</span>
    <span class="kpi-value {'kpi-danger' if pedidos_atrasados > 0 else 'kpi-ok'}">{pedidos_atrasados}</span>
    <span class="kpi-sub">requerem ação imediata</span>
  </div>
  <div class="kpi-cell">
    <span class="kpi-label">Churn Crítico</span>
    <span class="kpi-value {'kpi-danger' if churn_critico > 0 else 'kpi-ok'}">{churn_critico}</span>
    <span class="kpi-sub">{fmt_pct(pct_48h)} faturados em ≤48h</span>
  </div>
</div>
""", unsafe_allow_html=True)


# ──────────────────────────────────────────────────────────────
# TABS
# ──────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "⬡  GRADE DE COMANDO",
    "◎  INTELIGÊNCIA COMERCIAL",
    "▤  PERFORMANCE & ANALYTICS",
    "⊕  BUSCADOR 360°",
])


# ════════════════════════════════════════════════════════════
# MÓDULO 1 — GRADE DE COMANDO (Logística Ativa)
# ════════════════════════════════════════════════════════════
with tab1:

    # ── Filtros ──
    col_f1, col_f2, col_f3, col_f4 = st.columns([3, 3, 3, 2])
    with col_f1:
        st.markdown('<span class="filter-label">Cliente</span>', unsafe_allow_html=True)
        opcoes_cli = ["Todos"] + sorted(df_pedidos["cliente"].unique().tolist())
        filtro_cli = st.selectbox("Cliente", opcoes_cli, key="f_cli")
    with col_f2:
        st.markdown('<span class="filter-label">Fábrica</span>', unsafe_allow_html=True)
        opcoes_fab = ["Todas"] + sorted(df_pedidos["fabrica"].unique().tolist())
        filtro_fab = st.selectbox("Fábrica", opcoes_fab, key="f_fab")
    with col_f3:
        st.markdown('<span class="filter-label">Status</span>', unsafe_allow_html=True)
        opcoes_sta = ["Todos"] + STATUS_LIST
        filtro_sta = st.selectbox("Status", opcoes_sta, key="f_sta")
    with col_f4:
        st.markdown('<span class="filter-label">Mostrar</span>', unsafe_allow_html=True)
        filtro_sos = st.selectbox(
            "Mostrar",
            ["Todos os pedidos", "Somente atrasados", "Fora do SLA de faturamento"],
            key="f_sos"
        )

    # ── Aplicar filtros ──
    df_cmd = df_pedidos.copy()
    if filtro_cli != "Todos":
        df_cmd = df_cmd[df_cmd["cliente"] == filtro_cli]
    if filtro_fab != "Todas":
        df_cmd = df_cmd[df_cmd["fabrica"] == filtro_fab]
    if filtro_sta != "Todos":
        df_cmd = df_cmd[df_cmd["status"] == filtro_sta]
    if filtro_sos == "Somente atrasados":
        df_cmd = df_cmd[df_cmd["entrega_atrasada"] == True]
    elif filtro_sos == "Fora do SLA de faturamento":
        df_cmd = df_cmd[df_cmd["faturamento_no_prazo"] == False]

    sec_header("LOGÍSTICA ATIVA", len(df_cmd))

    # ── Preparar colunas para a grade ──
    df_grade = df_cmd[[
        "numero_pedido", "cliente", "fabrica", "transportadora",
        "data_pedido", "data_faturamento", "data_entrega",
        "valor_total", "status", "dias_para_faturar",
        "dias_de_transporte", "faturamento_no_prazo", "entrega_atrasada",
        "sla_faturamento",
    ]].copy()

    df_grade["data_pedido"]       = df_grade["data_pedido"].astype(str)
    df_grade["data_faturamento"]  = df_grade["data_faturamento"].fillna("—").astype(str)
    df_grade["data_entrega"]      = df_grade["data_entrega"].fillna("—").astype(str)
    df_grade["valor_total"]       = df_grade["valor_total"].round(2)
    df_grade["dias_para_faturar"] = df_grade["dias_para_faturar"].fillna(0).astype(int)
    df_grade["dias_de_transporte"]= df_grade["dias_de_transporte"].fillna(0).astype(int)

    # ── AgGrid config ──
    gb = GridOptionsBuilder.from_dataframe(df_grade)

    # Colunas escondidas (usadas para estilo)
    gb.configure_column("faturamento_no_prazo", hide=True)
    gb.configure_column("entrega_atrasada",      hide=True)
    gb.configure_column("sla_faturamento",       hide=True)

    gb.configure_column("numero_pedido",
        header_name="Nº PEDIDO", width=130,
        pinned="left",
        cellStyle={"fontFamily": "'Courier New', monospace", "color": "#D4A373", "fontSize": "12px"}
    )
    gb.configure_column("cliente",       header_name="CLIENTE",       flex=2, minWidth=160)
    gb.configure_column("fabrica",       header_name="FÁBRICA",       flex=1, minWidth=110)
    gb.configure_column("transportadora",header_name="TRANSP.",        flex=1, minWidth=110)
    gb.configure_column("data_pedido",   header_name="PEDIDO",         width=100,
        cellStyle={"color":"#666","fontFamily":"'Courier New', monospace","fontSize":"11px"})
    gb.configure_column("data_faturamento", header_name="FATURADO",   width=100,
        cellStyle={"color":"#666","fontFamily":"'Courier New', monospace","fontSize":"11px"})
    gb.configure_column("data_entrega",  header_name="ENTREGA",        width=100,
        cellStyle={"color":"#666","fontFamily":"'Courier New', monospace","fontSize":"11px"})
    gb.configure_column("valor_total",   header_name="VALOR (R$)",     width=115,
        type=["numericColumn"], valueFormatter="'R$ ' + value.toLocaleString('pt-BR', {minimumFractionDigits:2})",
        cellStyle={"textAlign":"right","fontFamily":"'Courier New', monospace","fontSize":"12px","color":"#E8E0D5"})
    gb.configure_column("dias_para_faturar", header_name="DIAS FAT.",  width=90,
        type=["numericColumn"],
        cellStyle={"textAlign":"center","fontFamily":"'Courier New', monospace","fontSize":"12px"})
    gb.configure_column("dias_de_transporte", header_name="DIAS TRA.", width=90,
        type=["numericColumn"],
        cellStyle={"textAlign":"center","fontFamily":"'Courier New', monospace","fontSize":"12px"})

    # Status com cor
    status_js = JsCode("""
    function(params) {
        const s = params.value;
        const colors = {
            'Aguardando Faturamento': '#E0A852',
            'Faturado':  '#6BAED6',
            'Em Trânsito': '#9ECAE1',
            'Entregue':  '#52C07A',
            'Cancelado': '#666',
        };
        return {
            color: colors[s] || '#aaa',
            fontWeight: '600',
            fontSize: '11px',
            letterSpacing: '0.05em',
        };
    }
    """)
    gb.configure_column("status", header_name="STATUS", width=180,
        cellStyle=status_js)

    # Linha inteira — cor condicional
    row_style_js = JsCode("""
    function(params) {
        const noFat = params.data.faturamento_no_prazo === false || params.data.faturamento_no_prazo === 'false';
        const atras = params.data.entrega_atrasada === true  || params.data.entrega_atrasada === 'true';
        if (atras)  return { 'color': '#E05252', 'background': '#1E1414' };
        if (noFat)  return { 'borderLeft': '3px solid #E0A852', 'background': '#1E1C14' };
        return {};
    }
    """)

    gb.configure_grid_options(
        rowStyle={"background": "#1A1A1A", "color": "#aaa", "fontSize": "12px"},
        getRowStyle=row_style_js,
        rowHeight=34,
        headerHeight=36,
        suppressMovableColumns=True,
        enableBrowserTooltips=True,
        pagination=True,
        paginationPageSize=20,
    )
    gb.configure_selection("single")

    grid_opts = gb.build()

    custom_css = {
        ".ag-root-wrapper": {
            "border": "1px solid #2a2a2a",
            "border-radius": "4px",
            "background": "#1A1A1A",
        },
        ".ag-header": {
            "background": "#141414",
            "border-bottom": "1px solid #2a2a2a",
        },
        ".ag-header-cell-label": {
            "color": "#444",
            "font-family": "'Courier New', monospace",
            "font-size": "10px",
            "font-weight": "700",
            "letter-spacing": "0.15em",
        },
        ".ag-row": {
            "border-bottom": "1px solid #1E1E1E",
        },
        ".ag-row-hover": {"background": "#212121 !important"},
        ".ag-row-selected": {"background": "#1E2820 !important"},
        ".ag-paging-panel": {
            "background": "#141414",
            "border-top": "1px solid #222",
            "color": "#555",
            "font-family": "'Courier New', monospace",
            "font-size": "11px",
        },
    }

    AgGrid(
        df_grade,
        gridOptions=grid_opts,
        custom_css=custom_css,
        update_mode=GridUpdateMode.SELECTION_CHANGED,
        allow_unsafe_jscode=True,
        fit_columns_on_grid_load=False,
        height=480,
        theme="alpine",
    )

    # ── Legenda ──
    st.markdown("""
    <div style="display:flex;gap:20px;margin-top:8px;padding:0 2px;">
      <span style="font-size:10px;color:#666;font-family:'Courier New',monospace;">
        <span style="color:#E05252">▮</span> ENTREGA ATRASADA
      </span>
      <span style="font-size:10px;color:#666;font-family:'Courier New',monospace;">
        <span style="color:#E0A852">▮</span> FORA DO SLA DE FATURAMENTO
      </span>
      <span style="font-size:10px;color:#666;font-family:'Courier New',monospace;">
        Clique em uma linha para selecionar o pedido
      </span>
    </div>
    """, unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════
# MÓDULO 2 — INTELIGÊNCIA COMERCIAL
# ════════════════════════════════════════════════════════════
with tab2:
    col_a, col_b = st.columns([1, 1], gap="large")

    # ── Alertas de Churn ──
    with col_a:
        sec_header("ALERTAS DE RECORRÊNCIA / CHURN",
                   df_churn[df_churn["risco_churn"].isin(["CRÍTICO","ALERTA"])].shape[0])

        df_churn_show = df_churn[[
            "cnpj", "razao_social", "ciclo_medio_compra",
            "dias_sem_compra", "pct_ciclo", "volume_total",
            "ticket_medio", "risco_churn", "status_financeiro"
        ]].sort_values("dias_sem_compra", ascending=False)

        gb2 = GridOptionsBuilder.from_dataframe(df_churn_show)
        gb2.configure_column("risco_churn", hide=True)

        badge_js = JsCode("""
        function(params) {
            const r = params.data.risco_churn;
            const colors = {
                'CRÍTICO':    '#E05252',
                'ALERTA':     '#E0A852',
                'OK':         '#52C07A',
                'SEM COMPRAS':'#666',
            };
            const bgs = {
                'CRÍTICO':    '#3D1A1A',
                'ALERTA':     '#3D2E1A',
                'OK':         '#1A3D25',
                'SEM COMPRAS':'#1A1A1A',
            };
            return {color: colors[r] || '#aaa', background: bgs[r] || '#1A1A1A'};
        }
        """)

        churn_cell_js = JsCode("""
        function(params) {
            const r = params.data.risco_churn;
            const map = {'CRÍTICO':'🔴 CRÍTICO','ALERTA':'🟡 ALERTA','OK':'🟢 OK','SEM COMPRAS':'⬛ SEM COMPRAS'};
            return map[r] || r;
        }
        """)

        gb2.configure_column("cnpj",              header_name="CNPJ",     width=140,
            cellStyle={"color":"#444","fontSize":"11px","fontFamily":"'Courier New', monospace"})
        gb2.configure_column("razao_social",       header_name="CLIENTE",  flex=2, minWidth=140)
        gb2.configure_column("ciclo_medio_compra", header_name="CICLO",    width=70,
            type=["numericColumn"],
            cellStyle={"textAlign":"center","color":"#555","fontSize":"11px","fontFamily":"'Courier New', monospace"})
        gb2.configure_column("dias_sem_compra",    header_name="S/ COMPRA",width=90,
            type=["numericColumn"],
            cellStyle={"textAlign":"center","fontFamily":"'Courier New', monospace","fontSize":"12px"})
        gb2.configure_column("pct_ciclo",          header_name="% CICLO",  width=85,
            type=["numericColumn"],
            valueFormatter="value ? value.toFixed(0) + '%' : '—'",
            cellStyle={"textAlign":"center","fontFamily":"'Courier New', monospace","fontSize":"12px"})
        gb2.configure_column("volume_total",       header_name="VOLUME",   width=115,
            type=["numericColumn"],
            valueFormatter="value ? 'R$ ' + value.toLocaleString('pt-BR',{minimumFractionDigits:0}) : '—'",
            cellStyle={"textAlign":"right","fontFamily":"'Courier New', monospace","fontSize":"11px"})
        gb2.configure_column("status_financeiro",  header_name="FIN.",      width=90,
            cellStyle=badge_js)

        gb2.configure_grid_options(
            rowHeight=32, headerHeight=34,
            getRowStyle=JsCode("""
            function(params) {
                const r = params.data.risco_churn;
                if (r==='CRÍTICO') return {background:'#1C1212'};
                if (r==='ALERTA')  return {background:'#1C1A12'};
                return {};
            }
            """),
            pagination=True, paginationPageSize=12,
        )
        gb2.configure_column("ticket_medio", hide=True)

        grid2 = gb2.build()
        css2 = {
            ".ag-root-wrapper": {"border":"1px solid #2a2a2a","border-radius":"4px","background":"#1A1A1A"},
            ".ag-header": {"background":"#141414","border-bottom":"1px solid #222"},
            ".ag-header-cell-label": {"color":"#444","font-family":"'Courier New', monospace","font-size":"10px","font-weight":"700","letter-spacing":"0.15em"},
            ".ag-row": {"border-bottom":"1px solid #1E1E1E"},
            ".ag-row-hover": {"background":"#212121 !important"},
            ".ag-paging-panel": {"background":"#141414","border-top":"1px solid #222","color":"#555","font-family":"'Courier New', monospace","font-size":"11px"},
        }
        AgGrid(df_churn_show, gridOptions=grid2, custom_css=css2,
               allow_unsafe_jscode=True, height=400, theme="alpine")

        # ── Gráfico Churn Pizza ──
        churn_counts = df_churn["risco_churn"].value_counts()
        fig_churn = go.Figure(go.Pie(
            labels=churn_counts.index,
            values=churn_counts.values,
            hole=0.6,
            marker=dict(colors=["#E05252","#E0A852","#52C07A","#444"],
                        line=dict(color="#111", width=2)),
            textfont=dict(color="#888", size=10, family="Courier New"),
            hovertemplate="%{label}: %{value} clientes<extra></extra>",
        ))
        fig_churn.update_layout(
            **plotly_dark(),
            title=dict(text="DISTRIBUIÇÃO DE RISCO", font=dict(color="#555", size=10,
                       family="Courier New"), x=0),
            showlegend=True,
            legend=dict(font=dict(color="#666", size=9, family="Courier New"),
                        bgcolor="rgba(0,0,0,0)"),
            height=240,
            annotations=[dict(text=f"<b>{len(df_churn)}</b>", x=0.5, y=0.5,
                              font=dict(size=20, color="#D4A373", family="Courier New"),
                              showarrow=False)],
        )
        st.plotly_chart(fig_churn, use_container_width=True, config={"displayModeBar": False})

    # ── Sugestão de Mix ──
    with col_b:
        sec_header("SUGESTÃO DE MIX — CROSS-SELL", len(df_mix))

        if not df_mix.empty:
            gb3 = GridOptionsBuilder.from_dataframe(df_mix)
            gb3.configure_column("cnpj",               header_name="CNPJ",           width=140,
                cellStyle={"color":"#444","fontSize":"11px","fontFamily":"'Courier New', monospace"})
            gb3.configure_column("razao_social",        header_name="CLIENTE",         flex=2, minWidth=140)
            gb3.configure_column("categoria_comprada",  header_name="JÁ COMPRA",       width=120,
                cellStyle={"color":"#6BAED6","fontSize":"11px"})
            gb3.configure_column("categoria_sugerida",  header_name="SUGESTÃO",         width=130,
                cellStyle={"color":"#D4A373","fontSize":"11px","fontWeight":"600"})
            gb3.configure_grid_options(rowHeight=32, headerHeight=34,
                                       pagination=True, paginationPageSize=14)
            grid3 = gb3.build()
            AgGrid(df_mix, gridOptions=grid3, custom_css=css2,
                   allow_unsafe_jscode=True, height=400, theme="alpine")
        else:
            st.markdown("<p style='color:#555;font-size:0.8rem;'>Nenhuma oportunidade de cross-sell identificada.</p>",
                        unsafe_allow_html=True)

        # ── Top categorias por volume ──
        df_cat_vol = (
            df_pedidos[df_pedidos["status"] != "Cancelado"]
            .assign(cat=df_pedidos["categorias"].str.split(", "))
            .explode("cat")
            .groupby("cat")["valor_total"].sum()
            .sort_values(ascending=True)
            .tail(6)
        )
        fig_cat = go.Figure(go.Bar(
            x=df_cat_vol.values,
            y=df_cat_vol.index,
            orientation="h",
            marker=dict(color="#D4A373", line=dict(color="#111", width=1)),
            text=[f"R$ {v/1000:.0f}k" for v in df_cat_vol.values],
            textposition="outside",
            textfont=dict(color="#888", size=9, family="Courier New"),
            hovertemplate="%{y}: R$ %{x:,.0f}<extra></extra>",
        ))
        fig_cat.update_layout(
            **plotly_dark(),
            title=dict(text="VOLUME POR CATEGORIA", font=dict(color="#555", size=10,
                       family="Courier New"), x=0),
            height=240, showlegend=False,
        )
        st.plotly_chart(fig_cat, use_container_width=True, config={"displayModeBar": False})


# ════════════════════════════════════════════════════════════
# MÓDULO 3 — PERFORMANCE & ANALYTICS
# ════════════════════════════════════════════════════════════
with tab3:

    # ── Métricas por Fábrica ──
    df_fat_perf = (
        df_pedidos[df_pedidos["status"] != "Cancelado"]
        .groupby(["fabrica", "sla_faturamento"])
        .agg(
            total_pedidos=("numero_pedido", "count"),
            media_dias_fat=("dias_para_faturar", "mean"),
            volume=("valor_total", "sum"),
            ticket=("valor_total", "mean"),
            dentro_48h=("dias_para_faturar", lambda x: (x <= 2).sum()),
        )
        .reset_index()
    )
    df_fat_perf["pct_48h"] = (
        df_fat_perf["dentro_48h"] / df_fat_perf["total_pedidos"] * 100
    ).round(1)
    df_fat_perf["media_dias_fat"] = df_fat_perf["media_dias_fat"].round(1)

    # ── Métricas por Transportadora ──
    df_tra_perf = (
        df_pedidos[
            (df_pedidos["status"] != "Cancelado") &
            (df_pedidos["dias_de_transporte"] > 0)
        ]
        .groupby("transportadora")
        .agg(
            total=("numero_pedido", "count"),
            media_dias_tra=("dias_de_transporte", "mean"),
        )
        .reset_index()
    )
    df_tra_perf["media_dias_tra"] = df_tra_perf["media_dias_tra"].round(1)

    sec_header("PERFORMANCE DAS FÁBRICAS (REPRESENTADAS)")

    col_g1, col_g2 = st.columns([3, 2], gap="large")

    with col_g1:
        # Gráfico comparativo médias de faturamento
        df_fat_sorted = df_fat_perf.sort_values("media_dias_fat", ascending=True)
        cores_fat = [
            "#52C07A" if row["media_dias_fat"] <= row["sla_faturamento"]
            else "#E0A852" if row["media_dias_fat"] <= row["sla_faturamento"] + 1
            else "#E05252"
            for _, row in df_fat_sorted.iterrows()
        ]
        fig_fab = go.Figure()
        fig_fab.add_trace(go.Bar(
            y=df_fat_sorted["fabrica"],
            x=df_fat_sorted["media_dias_fat"],
            orientation="h",
            name="Média Dias Fat.",
            marker=dict(color=cores_fat, line=dict(color="#111", width=1)),
            text=[f"{v}d" for v in df_fat_sorted["media_dias_fat"]],
            textposition="outside",
            textfont=dict(color="#888", size=9, family="Courier New"),
        ))
        # SLA reference line por fábrica
        for _, row in df_fat_sorted.iterrows():
            fig_fab.add_vline(
                x=row["sla_faturamento"],
                line=dict(color="rgba(212,163,115,0.35)", width=1, dash="dot"),
            )
        fig_fab.update_layout(
            **plotly_dark(),
            title=dict(text="TEMPO MÉDIO DE FATURAMENTO (dias) — linha pontilhada = SLA contratual",
                       font=dict(color="#555", size=10, family="Courier New"), x=0),
            height=300, showlegend=False,
        )
        st.plotly_chart(fig_fab, use_container_width=True, config={"displayModeBar": False})

    with col_g2:
        # Eficiência 48h
        fig_48 = go.Figure(go.Bar(
            x=df_fat_perf["fabrica"],
            y=df_fat_perf["pct_48h"],
            marker=dict(
                color=df_fat_perf["pct_48h"],
                colorscale=[[0,"#E05252"],[0.5,"#E0A852"],[1,"#52C07A"]],
                line=dict(color="#111", width=1),
            ),
            text=[f"{v}%" for v in df_fat_perf["pct_48h"]],
            textposition="outside",
            textfont=dict(color="#888", size=9, family="Courier New"),
            hovertemplate="%{x}: %{y}%<extra></extra>",
        ))
        _l48 = plotly_dark()
        _l48["xaxis"]["tickangle"] = -30
        fig_48.update_layout(
            **_l48,
            title=dict(text="% PEDIDOS FATURADOS EM ≤ 48h",
                       font=dict(color="#555", size=10, family="Courier New"), x=0),
            height=300, yaxis=dict(range=[0, 105], ticksuffix="%"),
        )
        st.plotly_chart(fig_48, use_container_width=True, config={"displayModeBar": False})

    # ── Tabela Fábricas ──
    df_fat_display = df_fat_perf[[
        "fabrica","sla_faturamento","total_pedidos",
        "media_dias_fat","pct_48h","volume","ticket"
    ]].copy()
    df_fat_display.columns = [
        "FÁBRICA","SLA (d)","PEDIDOS","MÉDIA FAT. (d)","% ≤48H","VOLUME (R$)","TICKET MÉDIO"
    ]
    df_fat_display["VOLUME (R$)"]  = df_fat_display["VOLUME (R$)"].apply(lambda v: fmt_brl(v))
    df_fat_display["TICKET MÉDIO"] = df_fat_display["TICKET MÉDIO"].apply(lambda v: fmt_brl(v))
    df_fat_display["% ≤48H"]       = df_fat_display["% ≤48H"].apply(lambda v: f"{v}%")

    gb4 = GridOptionsBuilder.from_dataframe(df_fat_display)
    gb4.configure_default_column(
        cellStyle={"fontFamily":"'Courier New', monospace","fontSize":"12px","color":"#aaa"})
    gb4.configure_column("FÁBRICA", flex=2,
        cellStyle={"color":"#D4A373","fontFamily":"'Courier New', monospace","fontSize":"12px"})
    gb4.configure_grid_options(rowHeight=34, headerHeight=34, domLayout="autoHeight")
    AgGrid(df_fat_display, gridOptions=gb4.build(), custom_css=css2,
           allow_unsafe_jscode=True, theme="alpine", height=None)

    st.markdown("<br>", unsafe_allow_html=True)
    sec_header("PERFORMANCE DAS TRANSPORTADORAS")

    col_t1, col_t2 = st.columns([1, 1], gap="large")
    with col_t1:
        fig_tra = go.Figure(go.Bar(
            x=df_tra_perf["transportadora"],
            y=df_tra_perf["media_dias_tra"],
            marker=dict(color="#6BAED6", line=dict(color="#111", width=1)),
            text=[f"{v}d" for v in df_tra_perf["media_dias_tra"]],
            textposition="outside",
            textfont=dict(color="#888", size=9, family="Courier New"),
            hovertemplate="%{x}: %{y} dias<extra></extra>",
        ))
        fig_tra.update_layout(
            **plotly_dark(),
            title=dict(text="TEMPO MÉDIO DE ENTREGA (dias)",
                       font=dict(color="#555", size=10, family="Courier New"), x=0),
            height=260,
        )
        st.plotly_chart(fig_tra, use_container_width=True, config={"displayModeBar": False})

    with col_t2:
        # Volume mensal
        df_men = df_pedidos[df_pedidos["status"] != "Cancelado"].copy()
        df_men["mes"] = df_men["data_pedido"].apply(lambda d: d.strftime("%b/%y") if d else None)
        df_men = df_men.groupby("mes")["valor_total"].sum().reset_index().tail(8)
        fig_men = go.Figure(go.Scatter(
            x=df_men["mes"], y=df_men["valor_total"],
            mode="lines+markers",
            line=dict(color="#D4A373", width=2),
            marker=dict(color="#D4A373", size=5),
            fill="tozeroy",
            fillcolor="rgba(212,163,115,0.08)",
            hovertemplate="%{x}: R$ %{y:,.0f}<extra></extra>",
        ))
        fig_men.update_layout(
            **plotly_dark(),
            title=dict(text="VOLUME MENSAL DE VENDAS",
                       font=dict(color="#555", size=10, family="Courier New"), x=0),
            height=260,
        )
        st.plotly_chart(fig_men, use_container_width=True, config={"displayModeBar": False})


# ════════════════════════════════════════════════════════════
# MÓDULO 4 — BUSCADOR 360°
# ════════════════════════════════════════════════════════════
with tab4:
    sec_header("BUSCADOR UNIVERSAL 360°")

    col_srch, _ = st.columns([2, 3])
    with col_srch:
        st.markdown('<span class="filter-label">Buscar por CNPJ ou Razão Social</span>',
                    unsafe_allow_html=True)
        query_360 = st.text_input("Busca 360", placeholder="00.000.000/0001-00 ou nome da empresa…",
                                  key="q360")

    if query_360:
        q = query_360.strip().replace(".", "").replace("/", "").replace("-", "").lower()

        # Tenta CNPJ
        mask_cnpj = df_clientes["cnpj"].str.replace(r"\D","",regex=True).str.contains(q)
        mask_nome = df_clientes["razao_social"].str.lower().str.contains(q)
        df_found = df_clientes[mask_cnpj | mask_nome]

        if df_found.empty:
            st.markdown("""
            <div style="padding:2rem;text-align:center;color:#444;
                        font-family:'Courier New',monospace;font-size:0.85rem;">
                ⊘ Nenhum cliente encontrado para essa busca.
            </div>""", unsafe_allow_html=True)
        else:
            for _, cli in df_found.iterrows():
                cnpj_f = f"{cli['cnpj'][:2]}.{cli['cnpj'][2:5]}.{cli['cnpj'][5:8]}/{cli['cnpj'][8:12]}-{cli['cnpj'][12:]}"
                fin_cor = {"Regular":"#52C07A","Atenção":"#E0A852","Bloqueado":"#E05252"}.get(
                    cli["status_financeiro"], "#888")

                st.markdown(f"""
                <div class="card-360">
                  <div class="card-360-title">⬡ FICHA DO CLIENTE</div>
                  <div class="card-360-name">{cli['razao_social']}</div>
                  <div class="card-360-meta">
                    CNPJ: {cnpj_f} &nbsp;·&nbsp; {cli['cidade']}/{cli['uf']}
                    &nbsp;·&nbsp; {cli['segmento']}
                    &nbsp;·&nbsp; Ciclo: {cli['ciclo_medio_compra']} dias
                    &nbsp;·&nbsp;
                    <span style="color:{fin_cor};font-weight:700;">
                      ● {cli['status_financeiro']}
                    </span>
                  </div>
                </div>""", unsafe_allow_html=True)

                # Dados financeiros
                col_f1, col_f2, col_f3, col_f4 = st.columns(4)
                col_f1.metric("Limite de Crédito", fmt_brl(cli["limite_credito"]))
                col_f2.metric("Saldo Devedor",     fmt_brl(cli["saldo_devedor"]))
                disponivel = cli["limite_credito"] - cli["saldo_devedor"]
                col_f3.metric("Disponível",         fmt_brl(disponivel),
                              delta=None if disponivel >= 0 else "⚠ Estourado")
                col_f4.metric("Status Financeiro",  cli["status_financeiro"])

                # Histórico de pedidos
                df_hist = df_pedidos[df_pedidos["cnpj"] == cli["cnpj"]].sort_values(
                    "data_pedido", ascending=False)

                sec_header(f"HISTÓRICO DE PEDIDOS", len(df_hist))

                if not df_hist.empty:
                    col_m1, col_m2, col_m3 = st.columns(3)
                    col_m1.metric("Volume Total",       fmt_brl(df_hist["valor_total"].sum()))
                    col_m2.metric("Ticket Médio",        fmt_brl(df_hist["valor_total"].mean()))
                    col_m3.metric("Último Pedido",
                                  df_hist["data_pedido"].max().strftime("%d/%m/%Y"))

                    df_hist_show = df_hist[[
                        "numero_pedido","data_pedido","fabrica","transportadora",
                        "valor_total","status","dias_para_faturar","dias_de_transporte"
                    ]].copy()
                    df_hist_show["data_pedido"]        = df_hist_show["data_pedido"].astype(str)
                    df_hist_show["valor_total"]        = df_hist_show["valor_total"].round(2)
                    df_hist_show["dias_para_faturar"]  = df_hist_show["dias_para_faturar"].fillna(0).astype(int)
                    df_hist_show["dias_de_transporte"] = df_hist_show["dias_de_transporte"].fillna(0).astype(int)

                    gb5 = GridOptionsBuilder.from_dataframe(df_hist_show)
                    gb5.configure_column("numero_pedido", header_name="Nº PEDIDO", width=130,
                        cellStyle={"color":"#D4A373","fontFamily":"'Courier New', monospace","fontSize":"11px"})
                    gb5.configure_column("data_pedido",  header_name="DATA",        width=100,
                        cellStyle={"color":"#666","fontFamily":"'Courier New', monospace","fontSize":"11px"})
                    gb5.configure_column("fabrica",      header_name="FÁBRICA",     flex=1, minWidth=100)
                    gb5.configure_column("transportadora",header_name="TRANSP.",    flex=1, minWidth=100)
                    gb5.configure_column("valor_total",  header_name="VALOR",       width=120,
                        type=["numericColumn"],
                        valueFormatter="'R$ ' + value.toLocaleString('pt-BR', {minimumFractionDigits:2})",
                        cellStyle={"textAlign":"right","fontFamily":"'Courier New', monospace","fontSize":"11px"})
                    gb5.configure_column("status",       header_name="STATUS",      width=170)
                    gb5.configure_column("dias_para_faturar",   header_name="D.FAT", width=70,
                        type=["numericColumn"], cellStyle={"textAlign":"center","fontFamily":"'Courier New', monospace"})
                    gb5.configure_column("dias_de_transporte",  header_name="D.TRA", width=70,
                        type=["numericColumn"], cellStyle={"textAlign":"center","fontFamily":"'Courier New', monospace"})
                    gb5.configure_grid_options(rowHeight=32, headerHeight=34, domLayout="autoHeight")

                    AgGrid(df_hist_show, gridOptions=gb5.build(), custom_css=css2,
                           allow_unsafe_jscode=True, theme="alpine", height=None)

                    # Gráfico de compras ao longo do tempo
                    df_hist_g = df_hist.groupby("data_pedido")["valor_total"].sum().reset_index()
                    df_hist_g["data_pedido"] = df_hist_g["data_pedido"].astype(str)
                    fig_hist = go.Figure(go.Bar(
                        x=df_hist_g["data_pedido"], y=df_hist_g["valor_total"],
                        marker=dict(color="#D4A373", line=dict(color="#111", width=1)),
                        hovertemplate="%{x}: R$ %{y:,.0f}<extra></extra>",
                    ))
                    fig_hist.update_layout(
                        **plotly_dark(),
                        title=dict(text="EVOLUÇÃO DE COMPRAS",
                                   font=dict(color="#555", size=10, family="Courier New"), x=0),
                        height=200,
                    )
                    st.plotly_chart(fig_hist, use_container_width=True,
                                    config={"displayModeBar": False})

                    # Sugestões de mix
                    df_mix_cli = df_mix[df_mix["cnpj"] == cli["cnpj"]]
                    if not df_mix_cli.empty:
                        sec_header("OPORTUNIDADES DE CROSS-SELL", len(df_mix_cli))
                        for _, mx in df_mix_cli.iterrows():
                            st.markdown(f"""
                            <div style="display:flex;align-items:center;gap:10px;
                                        padding:6px 0;border-bottom:1px solid #1E1E1E;">
                              <span style="color:#6BAED6;font-size:11px;font-family:'Courier New',monospace;">
                                {mx['categoria_comprada']}
                              </span>
                              <span style="color:#444;font-size:11px;">→</span>
                              <span style="color:#D4A373;font-size:11px;font-weight:700;
                                          font-family:'Courier New',monospace;">
                                + {mx['categoria_sugerida']}
                              </span>
                            </div>""", unsafe_allow_html=True)
                else:
                    st.markdown("<p style='color:#555;font-size:0.8rem;'>Sem pedidos registrados.</p>",
                                unsafe_allow_html=True)

                st.markdown("<hr>", unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="padding:3rem 0;text-align:center;color:#2a2a2a;
                    font-family:'Courier New',monospace;font-size:2rem;
                    letter-spacing:0.2em;">
            ⊕ DIGITE UM CNPJ OU RAZÃO SOCIAL
        </div>""", unsafe_allow_html=True)
