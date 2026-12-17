import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
from hmac import compare_digest
ROOT = Path(__file__).resolve().parent

# ==============================================================================
# 1. CONFIGURACIÓN DE PÁGINA Y ESTILOS INSTITUCIONALES (USACH)
# ==============================================================================
st.set_page_config(
    page_title="Infografía Ejecutiva JCE - USACH",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==============================================================================
# CONTROL DE ACCESO MEDIANTE CONTRASEÑA (STREAMLIT SECRETS)
# ==============================================================================
def verificar_acceso():
    """Bloquea la visualización hasta que se ingrese la contraseña institucional."""
    if st.session_state.get("autenticado", False):
        return True


    try:
        clave_correcta = st.secrets["PASSWORD"]
    except (FileNotFoundError, KeyError):
        st.error("Acceso desactivado. Configura PASSWORD en los secretos de Streamlit.")
        return False
    if not isinstance(clave_correcta, str) or not clave_correcta.strip():
        st.error("PASSWORD debe ser una cadena de texto no vacía.")
        return False

    col_izq, col_centro, col_der = st.columns([1, 1.5, 1])
    with col_centro:
        st.markdown("### 🔒 Acceso Restringido — USACH")
        st.caption("Informe JCE • Diciembre 2026 • Unidad de Estudios y Datos")
        clave_ingresada = st.text_input("Ingrese la clave de acceso:", type="password")
        if st.button("Ingresar", width='stretch', type="primary"):
            if compare_digest(clave_ingresada.encode(), clave_correcta.encode()):
                st.session_state["autenticado"] = True
                st.rerun()
            else:
                st.error("Contraseña incorrecta. Intente nuevamente.")
    return False

if not verificar_acceso():
    st.stop()

# Inyección de CSS personalizado para estética ejecutiva USACH
st.markdown("""
<style>
    .header-box h1 { color:white; }
    .main {
        background-color: #F8FAFC;
    }
    .header-box {
        background: linear-gradient(135deg, #0F172A 0%, #1E293B 65%, #EA7600 180%);
        padding: 2rem;
        border-radius: 1rem;
        color: white;
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
    }
    .header-badge {
        background-color: rgba(255, 255, 255, 0.12);
        border: 1px solid rgba(255, 255, 255, 0.25);
        color: #FDBA74;
        padding: 0.25rem 0.75rem;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 700;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        display: inline-block;
        margin-bottom: 0.75rem;
    }
    .kpi-card {
        background-color: white;
        padding: 1.25rem;
        border-radius: 0.85rem;
        border-top: 4px solid #00A499;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
        height: 100%;
    }
    .kpi-card-orange { border-top-color: #EA7600; }
    .kpi-card-blue { border-top-color: #1D4ED8; }
    .roadmap-box {
        background-color: #0F172A;
        color: white;
        padding: 1.5rem;
        border-radius: 1rem;
        margin-top: 1.5rem;
    }
</style>
""", unsafe_allow_html=True)


# ==============================================================================
# 2. DATOS DEL INFORME (UNIDAD DE ESTUDIOS Y DATOS - USACH)
# ==============================================================================
@st.cache_data
def cargar_datos():
    # Figura 4: Tasa Matrícula Total Pregrado / JCE (2016-2026)
    df_matricula = pd.DataFrame({
        "Año": [2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026],
        "44 hrs": [20.246, 19.277, 19.093, 20.014, 20.609, 18.661, 19.174, 17.250, 16.427, 16.691, 16.859],
        "42 hrs": [19.837, 18.884, 18.703, 19.627, 20.179, 18.251, 18.731, 16.860, 16.061, 16.335, 16.499],
        "40 hrs": [19.409, 18.472, 18.295, 19.219, 19.726, 17.820, 18.267, 16.451, 15.678, 15.960, 16.121],
    })

    # Figura 2: Curvas de Densidad de Probabilidad (PDF) Corte 2026
    x_jce = np.linspace(0.0, 1.0, 100)
    # Aproximación paramétrica fiel a las curvas bimodales del informe
    def generar_pdf(escala_parcial, pico_ped, pico_cron):
        ped = pico_ped * np.exp(-((x_jce - (0.14 * escala_parcial)) ** 2) / 0.035) + \
              0.55 * np.exp(-((x_jce - (0.36 * escala_parcial)) ** 2) / 0.025) + \
              1.32 * np.exp(-((x_jce - 1.0) ** 2) / 0.008)
        cron = pico_cron * np.exp(-((x_jce - (0.12 * escala_parcial)) ** 2) / 0.022) + \
               1.26 * np.exp(-((x_jce - 1.0) ** 2) / 0.008)
        return ped, cron

    pdf_44_ped, pdf_44_cron = generar_pdf(1.00, 1.95, 2.55)
    pdf_42_ped, pdf_42_cron = generar_pdf(1.045, 1.88, 2.48)
    pdf_40_ped, pdf_40_cron = generar_pdf(1.095, 1.82, 2.41)

    df_densidad = pd.DataFrame({
        "JCE": x_jce,
        "44_ped": pdf_44_ped, "44_cron": pdf_44_cron,
        "42_ped": pdf_42_ped, "42_cron": pdf_42_cron,
        "40_ped": pdf_40_ped, "40_cron": pdf_40_cron,
    })

    # Figura 3: Medianas interanuales 2023-2026 (Horas Pedagógicas vs Cronológicas)
    df_medianas = pd.DataFrame({
        "Año": ["2023", "2024", "2025", "2026"] * 6,
        "Criterio": (["Horas Pedagógicas"] * 12) + (["Horas Cronológicas"] * 12),
        "Jornada": (["44 hrs"] * 4 + ["42 hrs"] * 4 + ["40 hrs"] * 4) * 2,
        "Mediana_JCE": [
            # Pedagógicas
            0.270, 0.271, 0.272, 0.272,  # 44h
            0.283, 0.284, 0.285, 0.285,  # 42h
            0.297, 0.298, 0.300, 0.300,  # 40h
            # Cronológicas
            0.180, 0.181, 0.181, 0.181,  # 44h
            0.189, 0.190, 0.190, 0.190,  # 42h
            0.198, 0.199, 0.200, 0.200,  # 40h
        ]
    })

    return df_matricula, df_densidad, df_medianas

df_matricula, df_densidad, df_medianas = cargar_datos()

# ==============================================================================

# Figura 4 B. Se conserva la precisión publicada hasta la presentación final.
df_cron = pd.DataFrame({
    "Año": list(range(2016, 2027)),
    "44 hrs": [23.118,22.042,21.907,22.856,23.800,21.813,22.607,20.355,19.228,19.387,19.409],
    "42 hrs": [22.719,21.674,21.542,22.462,23.388,21.353,22.178,19.904,18.867,19.018,19.051],
    "40 hrs": [22.293,21.285,21.153,22.084,22.959,20.938,21.724,19.507,18.497,18.661,18.690],
})
# 3. BARRA LATERAL (CONTROLES INTERACTIVOS PARA JEFATURAS)
# ==============================================================================
with st.sidebar:
    # --- ÍCONO DE DOCUMENTO Y BOTÓN DE DESCARGA DEL INFORME PDF ---
    st.markdown("""
    <div style="text-align: center; padding: 0.5rem 0 0.75rem 0;">
        <svg width="78" height="78" viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg">
            <rect x="24" y="16" width="60" height="76" rx="7" fill="#A5B8C8" stroke="#0F172A" stroke-width="4.5"/>
            <path d="M14 21L27 8H66C70.4183 8 74 11.5817 74 16V76C74 80.4183 70.4183 84 66 84H22C17.5817 84 14 80.4183 14 76V21Z" fill="#FCD166" stroke="#0F172A" stroke-width="4.5" stroke-linejoin="round"/>
            <path d="M14 21H27V8L14 21Z" fill="#638399" stroke="#0F172A" stroke-width="4.5" stroke-linejoin="round"/>
            <line x1="36" y1="18" x2="62" y2="18" stroke="#0F172A" stroke-width="4.5" stroke-linecap="round"/>
            <line x1="25" y1="34" x2="50" y2="34" stroke="#0F172A" stroke-width="4.5" stroke-linecap="round"/>
            <line x1="25" y1="48" x2="48" y2="48" stroke="#0F172A" stroke-width="4.5" stroke-linecap="round"/>
            <line x1="25" y1="62" x2="48" y2="62" stroke="#0F172A" stroke-width="4.5" stroke-linecap="round"/>
            <line x1="25" y1="74" x2="52" y2="74" stroke="#0F172A" stroke-width="4.5" stroke-linecap="round"/>
            <circle cx="72" cy="54" r="22" fill="#9AE19D" stroke="#0F172A" stroke-width="4.5"/>
            <path d="M68 42H76V54H83L72 67L61 54H68V42Z" fill="#F1F5F9" stroke="#0F172A" stroke-width="4" stroke-linejoin="round"/>
        </svg>
        <div style="font-size: 0.85rem; font-weight: 700; color: #0F172A; margin-top: 0.35rem;">
            Documento Técnico Completo
        </div>
    </div>
    """, unsafe_allow_html=True)

    nombre_pdf = (
        "Impacto de la reducción de la jornada laboral de 44 a 42 horas semanales "
        "en las Jornadas Completas Equivalentes del Personal Académico - USACH.pdf"
    )
    try:
        with open(ROOT / nombre_pdf, "rb") as pdf_file:
            pdf_bytes = pdf_file.read()
        st.download_button(
            label="Descargar Informe (PDF)",
            data=pdf_bytes,
            file_name=nombre_pdf,
            mime="application/pdf",
            width="stretch",
            type="primary"
        )
    except FileNotFoundError:
        st.warning("⚠️ Sube el archivo PDF al repositorio en GitHub para activar este botón.")

    st.divider()

    st.markdown("### 🎛️ Simulador de Escenarios")
    st.caption("Seleccione los parámetros para evaluar el impacto en tiempo real:")

    jornada_sel = st.radio(
        "Jornada Laboral Semanal:",
        options=["44 hrs (Base Histórica)", "42 hrs (Tramo Intermedio)", "40 hrs (Horizonte Ley 21.561)"],
        index=1
    )
    codigo_jornada = jornada_sel.split(" ")[0]

    criterio_sel = st.selectbox(
        "Criterio Contable Prof. por Hora:",
        options=["Comparar Ambos Criterios", "Solo Horas Pedagógicas", "Solo Horas Cronológicas"],
        index=0
    )

    st.divider()
    st.markdown("#### 📌 Resumen Metodológico")
    st.info(
        "El ajuste entre horas pedagógicas y cronológicas se aplica **exclusivamente** "
        "a los contratos por hora. Los contratos de jornada completa (JCE = 1) permanecen fijos."
    )
    st.caption("Fuente: Unidad de Estudios y Datos • Prorrectoría USACH (Dic 2026)")


# ==============================================================================
# 4. ENCABEZADO EJECUTIVO
# ==============================================================================
st.markdown("""
<div class="header-box">
    <div class="header-badge">Ley N° 21.561 (40 Horas) • Análisis Preliminar PAC 2026</div>
    <h1 style="margin:0; font-size: 2.1rem; font-weight: 800; line-height: 1.2;">
        Reducción de Jornada Laboral y su Impacto en las <span style="color:#EA7600;">JCE</span> del Personal Académico - USACH
    </h1>
    <p style="margin-top: 0.75rem; color: #CBD5E1; font-size: 1rem; max-width: 850px;">
        Al bajar la jornada base de referencia (44h → 42h → 40h), cada contrato parcial representa una fracción mayor de jornada completa. Esto <strong>eleva las JCE sin aumentar la dotación</strong> y reduce la razón de estudiantes por JCE. La conversión horaria compensa esta caída.
    </p>
</div>
""", unsafe_allow_html=True)

# ==============================================================================
# 5. TARJETAS DE HALLAZGOS CLAVE (DINÁMICAS SEGÚN ESCENARIO)
# ==============================================================================
# Cálculo dinámico de métricas 2026 según jornada seleccionada

# La base común es siempre 44 horas pedagógicas en 2026.
h = f"{codigo_jornada} hrs"
base = float(df_matricula.iloc[-1]["44 hrs"])
ped = float(df_matricula.iloc[-1][h])
cro = float(df_cron.iloc[-1][h])
ambos = criterio_sel.startswith("Comparar")
ver_a = ambos or "Pedagógicas" in criterio_sel
ver_b = ambos or "Cronológicas" in criterio_sel
diferencia = (Decimal(str(cro))-Decimal(str(ped))).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
delta_tasa = (cro if ver_b else ped) - base
cifras = []
if ver_a:
    cifras.append(f"Pedagógicas <b>{ped:.1f}</b>")
if ver_b:
    cifras.append(f"Cronológicas <b>{cro:.1f}</b>")
texto_delta = f"{100*delta_tasa/base:+.1f}% vs. 44 h sin conversión" if delta_tasa else "Referencia · 44 h sin conversión"
if ambos:
    texto_delta = "Con conversión " + texto_delta

col1, col2, col3 = st.columns(3)

with col1:
    pct_alza = ((44 / int(codigo_jornada)) - 1) * 100
    texto_alza = f"+{pct_alza:.1f}% por ajuste de fórmula (sin sumar horas)" if pct_alza > 0 else "Base de referencia (0.0%)"
    st.markdown(f"""
    <div class="kpi-card">
        <span style="color:#00A499; font-weight:700; font-size:1.0rem; text-transform:uppercase;">01. Foco del Impacto ({codigo_jornada} hrs)</span>
        <h3 style="margin:0.3rem 0; font-size:1.5rem; color:#0F172A;">Impacto en dedicaciones parciales</h3>
        <p style="font-size:0.88rem; color:#475569; margin-bottom:0.5rem;">
            Con las mismas horas, una dedicación parcial equivale a una fracción mayor al reducir la jornada. La completa se mantiene en 1 JCE.
        </p>
        <div style="font-size:0.78rem; color:#00A499; font-weight:700; border-top:1px solid #F1F5F9; padding-top:0.5rem;">
            Alza por contrato: {texto_alza}
        </div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="kpi-card kpi-card-orange">
        <span style="color:#EA7600; font-weight:700; font-size:1.0rem; text-transform:uppercase;">02. Criterio Metodológico ({codigo_jornada} hrs)</span>
        <h3 style="margin:0.3rem 0; font-size:1.5rem; color:#0F172A;">Hora Pedagógica vs. Cronológica</h3>
        <p style="font-size:0.88rem; color:#475569; margin-bottom:0.5rem;">
            La unidad de conversión horaria incide con <b>mayor magnitud</b> en el cálculo agregado de JCE que la propia reducción de la jornada laboral.
        </p>
        <div style="font-size:0.78rem; color:#EA7600; font-weight:700; border-top:1px solid #F1F5F9; padding-top:0.5rem;">
            Conversión a {codigo_jornada} h: +{diferencia} estudiantes por JCE
        </div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    color_delta = "#DC2626" if delta_tasa < 0 else "#059669"
    st.markdown(f"""
    <div class="kpi-card kpi-card-blue">
        <span style="color:#1D4ED8; font-weight:700; font-size:1.0rem; text-transform:uppercase;">03. Indicador AFD (DFL N°4)</span>
        <h3 style="margin:0.3rem 0; font-size:1.5rem; color:#0F172A;">Matrícula / JCE (2026)</h3>
        <p style="font-size:0.88rem; color:#475569; margin-bottom:0.5rem;">
            {codigo_jornada} h · {" · ".join(cifras)} estudiantes/JCE.
        </p>
        <div style="font-size:0.78rem; color:{color_delta}; font-weight:700; border-top:1px solid #F1F5F9; padding-top:0.5rem;">
            Variación: {texto_delta}
        </div>
    </div>
    """, unsafe_allow_html=True)

st.write("")

# ==============================================================================
# 6. VISUALIZACIONES INTERACTIVAS (PLOTLY)
# ==============================================================================
g_col1, g_col2 = st.columns([7, 5])

# --- GRÁFICA 1: EVOLUCIÓN TASA MATRÍCULA / JCE (2016-2026) ---
with g_col1:
    st.subheader("📉 Tasa Matrícula Total Pregrado / JCE (2016–2026)")

    st.markdown("<p style='color:#0a0a0a; font-size:1.0rem; margin-top:-0.5rem; margin-bottom:1rem;'>A · Pedagógicas &nbsp; B · Cronológicas. La jornada seleccionada se destaca en color.</p>", unsafe_allow_html=True)
    fig_mat = go.Figure()
    colores_jornada = {"44 hrs": "#2563EB", "42 hrs": "#EA7600", "40 hrs": "#059669"}
    for panel, df, visible in [("A",df_matricula,ver_a),("B",df_cron,ver_b)]:
        if not visible:
            continue
        for j, color in colores_jornada.items():
            foco = j == h
            fig_mat.add_trace(go.Scatter(
                x=df["Año"].tolist(), y=df[j].tolist(),
                mode="lines+markers+text" if foco else "lines+markers",
                name=f"{panel} {j[:2]} h",
                text=[f"<b>{val:.2f}</b>" if yr in (2016,2020,2024,2026) else "" for yr,val in zip(df["Año"],df[j])],
                textposition="bottom center" if panel=="A" and (ambos or j=="40 hrs") else "top center",
                textfont=dict(size=13,color=color),cliponaxis=False,
                line=dict(color=color,width=4.5 if foco else 2.2,dash="solid" if panel=="A" else "dash"),
                opacity=1 if foco else .6,
                marker=dict(size=9 if foco else 6,symbol="circle" if panel=="A" else "diamond"),
                hovertemplate="%{y:.3f}<extra>"+panel+" · "+j+"</extra>"
            ))
    fig_mat.update_layout(
        height=400,
        margin=dict(l=40, r=45, t=55, b=40),
        plot_bgcolor="white",
        paper_bgcolor="white",
        font=dict(size=13, color="#1E293B"),
        yaxis=dict(
            title=dict(text="Estudiantes / JCE", font=dict(size=14, weight="bold")),
            range=[14,25] if ambos else ([14,22] if ver_a else [17,25]),dtick=1,
            gridcolor="#E2E8F0",
            zeroline=False,
            showline=True,
            linecolor="#94A3B8",
            tickfont=dict(size=13)
        ),
        xaxis=dict(
            tickmode="linear",
            dtick=1,
            gridcolor="#F1F5F9",
            showline=True,
            linecolor="#94A3B8",
            tickfont=dict(size=13)
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.03,
            xanchor="left",
            x=0,
            font=dict(size=15, color="#0F172A"),
            bgcolor="rgba(248, 250, 252, 0.9)",
            bordercolor="#CBD5E1",
            borderwidth=1
        ),
        hovermode="x unified"
    )
    st.plotly_chart(fig_mat, width="stretch")

# --- GRÁFICA 2: DISTRIBUCIÓN DE DENSIDAD PDF (CORTE 2026) ---
with g_col2:
    st.subheader(f"📊 Distribución JCE 2026 ({codigo_jornada} hrs)")
    st.markdown("<p style='color:#0a0a0a; font-size:1.0rem; margin-top:-0.5rem; margin-bottom:1rem;'>Curvas de densidad aproximadas. Ver Figura 2 en el PDF para los resultados originales.</p>", unsafe_allow_html=True)

    fig_pdf = go.Figure()

    if criterio_sel in ["Comparar Ambos Criterios", "Solo Horas Pedagógicas"]:
        fig_pdf.add_trace(go.Scatter(
            x=df_densidad["JCE"],
            y=df_densidad[f"{codigo_jornada}_ped"],
            mode="lines",
            name="Horas Pedagógicas",
            fill="tozeroy",
            line=dict(color="#1E3A8A", width=3.5),
            fillcolor="rgba(30, 58, 138, 0.18)"
        ))

    if criterio_sel in ["Comparar Ambos Criterios", "Solo Horas Cronológicas"]:
        fig_pdf.add_trace(go.Scatter(
            x=df_densidad["JCE"],
            y=df_densidad[f"{codigo_jornada}_cron"],
            mode="lines",
            name="Horas Cronológicas",
            fill="tozeroy",
            line=dict(color="#EA7600", width=3.5, dash="dash"),
            fillcolor="rgba(234, 118, 0, 0.18)"
        ))

    fig_pdf.update_layout(
        height=400,
        margin=dict(l=40, r=20, t=55, b=40),
        plot_bgcolor="white",
        paper_bgcolor="white",
        font=dict(size=13, color="#1E293B"),
        yaxis=dict(
            title=dict(text="Densidad (PDF)", font=dict(size=14, weight="bold")),
            range=[0, 2.8],
            gridcolor="#E2E8F0",
            showline=True,
            linecolor="#94A3B8",
            tickfont=dict(size=13)
        ),
        xaxis=dict(
            title=dict(text="N° de JCE", font=dict(size=13, weight="bold")),
            gridcolor="#F1F5F9",
            showline=True,
            linecolor="#94A3B8",
            tickfont=dict(size=13)
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.03,
            xanchor="left",
            x=0,
            font=dict(size=14, color="#0F172A"),
            bgcolor="rgba(248, 250, 252, 0.9)",
            bordercolor="#CBD5E1",
            borderwidth=1
        ),
        hovermode="x unified"
    )
    st.plotly_chart(fig_pdf, width="stretch")

# --- GRÁFICA 3: HEATMAP DOBLE (SPLIT HEATMAP) PEDAGÓGICA VS CRONOLÓGICA (2023-2026) ---
st.subheader("Comparación: Horas Pedagógicas vs. Cronológicas (2023–2026)")
st.markdown("<p style='color:#0a0a0a; font-size:1.0rem; margin-top:-0.5rem; margin-bottom:1rem;'>Cada celda compara la mediana aproximada de JCE (y su rango intercuartílico entre paréntesis) según criterio: mitad izquierda en Horas Pedagógicas (azul) vs. mitad derecha en Horas Cronológicas (naranjo).</p>", unsafe_allow_html=True)

jornadas_split = ["44 hrs (Base Histórica)", "42 hrs (Tramo Intermedio)", "40 hrs (Horizonte Ley 21.561)"]
anios_split = ["2023", "2024", "2025", "2026"]

# Matrices 3x4 (Filas: 44h, 42h, 40h | Columnas: 2023, 2024, 2025, 2026)
z_ped = [
    [0.270, 0.271, 0.272, 0.272],  # 44h
    [0.283, 0.284, 0.285, 0.285],  # 42h
    [0.297, 0.298, 0.300, 0.300],  # 40h
]
z_cron = [
    [0.180, 0.181, 0.181, 0.181],  # 44h
    [0.189, 0.190, 0.190, 0.190],  # 42h
    [0.198, 0.199, 0.200, 0.200],  # 40h
]

rango_ped = [
    ["0.18–0.50", "0.14–0.50", "0.14–0.55", "0.14–0.55"],
    ["0.19–0.52", "0.14–0.52", "0.14–0.57", "0.14–0.57"],
    ["0.20–0.55", "0.15–0.55", "0.15–0.60", "0.15–0.60"],
]
rango_cron = [
    ["0.09–0.33", "0.09–0.36", "0.09–0.36", "0.09–0.36"],
    ["0.09–0.35", "0.09–0.38", "0.09–0.38", "0.09–0.38"],
    ["0.10–0.37", "0.10–0.40", "0.10–0.40", "0.10–0.40"],
]

# Funciones de color proporcionales (estilo PuBuGn para Pedagógica y OrRd para Cronológica)
def color_ped(val):
    # Escala entre 0.265 y 0.305
    t = np.clip((val - 0.265) / (0.305 - 0.265), 0, 1)
    r = int(166 + t * (1 - 166))
    g = int(216 + t * (128 - 216))
    b = int(229 + t * (122 - 229))
    return f"rgb({r},{g},{b})"

def color_cron(val):
    # Escala entre 0.175 y 0.205
    t = np.clip((val - 0.175) / (0.205 - 0.175), 0, 1)
    r = int(253 + t * (227 - 253))
    g = int(208 + t * (74 - 208))
    b = int(162 + t * (51 - 162))
    return f"rgb({r},{g},{b})"

fig_split = go.Figure()

# Construcción de bloques divididos por celda
ancho_mitad = 0.38
alto_celda = 0.62

for i, jor in enumerate(jornadas_split):
    for j, anio in enumerate(anios_split):
        vp = z_ped[i][j]
        vc = z_cron[i][j]

        # Mitad Izquierda: Horas Pedagógicas
        fig_split.add_shape(
            type="rect",
            x0=j - ancho_mitad, x1=j,
            y0=i - alto_celda / 2, y1=i + alto_celda / 2,
            fillcolor=color_ped(vp),
            line=dict(color="#0F172A", width=1.5)
        )
        fig_split.add_annotation(
            x=j - ancho_mitad / 2, y=i,
            text=f"<b>{vp:.2f}</b><br><span style='font-size:12.5px'>({rango_ped[i][j]})</span>",
            showarrow=False,
            font=dict(size=16, color="#0F172A")
        )

        # Mitad Derecha: Horas Cronológicas
        fig_split.add_shape(
            type="rect",
            x0=j, x1=j + ancho_mitad,
            y0=i - alto_celda / 2, y1=i + alto_celda / 2,
            fillcolor=color_cron(vc),
            line=dict(color="#0F172A", width=1.5)
        )
        fig_split.add_annotation(
            x=j + ancho_mitad / 2, y=i,
            text=f"<b>{vc:.2f}</b><br><span style='font-size:12.5px'>({rango_cron[i][j]})</span>",
            showarrow=False,
            font=dict(size=16, color="#0F172A")
        )

# Trazas invisibles para generar las dos barras de color laterales más alargadas
fig_split.add_trace(go.Scatter(
    x=[None], y=[None], mode="markers",
    marker=dict(
        colorscale=[[0, "#A6D8E5"], [0.5, "#3690C0"], [1, "#01807A"]],
        cmin=0.27, cmax=0.30, showscale=True,
        colorbar=dict(
            title=dict(text="H. Pedagógica", font=dict(size=12, weight="bold")),
            x=1.01, y=0.5, len=0.98, thickness=16, tickformat=".2f"
        )
    ),
    showlegend=False
))

fig_split.add_trace(go.Scatter(
    x=[None], y=[None], mode="markers",
    marker=dict(
        colorscale=[[0, "#FDD0A2"], [0.5, "#FC8D59"], [1, "#E34A33"]],
        cmin=0.18, cmax=0.20, showscale=True,
        colorbar=dict(
            title=dict(text="H. Cronológica", font=dict(size=12, weight="bold")),
            x=1.11, y=0.5, len=0.98, thickness=16, tickformat=".2f"
        )
    ),
    showlegend=False
))

fig_split.update_layout(
    height=410,
    margin=dict(l=20, r=155, t=45, b=30),
    plot_bgcolor="white",
    paper_bgcolor="white",
    xaxis=dict(
        tickmode="array",
        tickvals=[0, 1, 2, 3],
        ticktext=anios_split,
        range=[-0.55, 3.55],
        side="top",
        showgrid=False,
        zeroline=False,
        tickfont=dict(size=15, weight="bold", color="#0F172A")
    ),
    yaxis=dict(
        tickmode="array",
        tickvals=[0, 1, 2],
        ticktext=jornadas_split,
        range=[2.55, -0.55],
        showgrid=False,
        zeroline=False,
        tickfont=dict(size=14, weight="bold", color="#0F172A")
    )
)

st.plotly_chart(fig_split, width="stretch")

st.markdown("""
<div style="background-color:#F8FAFC; border-left:4px solid #00A499; padding:1rem 1.25rem; border-radius:0.5rem; margin-top:-0.5rem; margin-bottom:1rem; border:1px solid #E2E8F0; border-left-width:4px;">
    <div style="font-size:0.82rem; font-weight:700; color:#00A499; text-transform:uppercase; letter-spacing:0.04em; margin-bottom:0.35rem;">
        ¿Qué nos muestra esta matriz? (Lectura Ejecutiva)
    </div>
    <ul style="font-size:0.9rem; color:#334155; margin:0; padding-left:1.2rem; line-height:1.55;">
        <li><b>Efecto compensatorio en 2026.</b> Frente a 44 h sin conversión (16.9 estudiantes por JCE), la conversión eleva la razón a 19.1 con 42 h (<b>+13.0%</b>) y a 18.7 con 40 h (<b>+10.9%</b>).</li>
        <li><b>Estabilidad interanual.</b> Las medianas de JCE se mantienen estables entre 2023 y 2026. En los once años estudiados, la razón con 40 h cronológicas supera a la de 44 h sin conversión. Los porcentajes corresponden al indicador, no al financiamiento.</li>
    </ul>
</div>
""", unsafe_allow_html=True)

# ==============================================================================
# 7. HOJA DE RUTA PARA JEFATURAS
# ==============================================================================
st.markdown("""
<div class="roadmap-box">
    <div style="color:#EA7600; font-size:0.75rem; font-weight:700; text-transform:uppercase; letter-spacing:0.05em;">
        Próximos Pasos para la Toma de Decisiones
    </div>
    <h3 style="margin:0.25rem 0 1rem 0; font-size:1.3rem;">¿Qué requiere definición institucional inmediata?</h3>
    <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 1rem;">
        <div style="background:rgba(255,255,255,0.06); padding:1rem; border-radius:0.75rem; border:1px solid rgba(255,255,255,0.1);">
            <strong style="color:#00A499;">1. Homologar Criterio Horario</strong>
            <p style="font-size:0.85rem; color:#CBD5E1; margin-top:0.4rem; margin-bottom:0;">
                Definir un estándar único de reporte (pedagógica vs. cronológica) junto a DGP antes de proyectar impactos presupuestarios.
            </p>
        </div>
        <div style="background:rgba(255,255,255,0.06); padding:1rem; border-radius:0.75rem; border:1px solid rgba(255,255,255,0.1);">
            <strong style="color:#EA7600;">2. Evaluar el impacto global en el AFD</strong>
            <p style="font-size:0.85rem; color:#CBD5E1; margin-top:0.4rem; margin-bottom:0;">
                Incorporar los otros cuatro indicadores, sus ponderaciones y el desempeño de las demás universidades.
            </p>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)
