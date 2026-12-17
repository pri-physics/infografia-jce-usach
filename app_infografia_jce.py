# -*- coding: utf-8 -*-
"""
Created on Thu Dec 10 13:29:57 2026

@author: Pri
"""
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


# Valores publicados en la Figura 4, en milésimas de estudiante por JCE.
# Columnas ordenadas por panel, luego por jornada. No son datos individuales.
datos = pd.DataFrame([
    [2016,20246,19837,19409,23118,22719,22293],
    [2017,19277,18884,18472,22042,21674,21285],
    [2018,19093,18703,18295,21907,21542,21153],
    [2019,20014,19627,19219,22856,22462,22084],
    [2020,20609,20179,19726,23800,23388,22959],
    [2021,18661,18251,17820,21813,21353,20938],
    [2022,19174,18731,18267,22607,22178,21724],
    [2023,17250,16860,16451,20355,19904,19507],
    [2024,16427,16061,15678,19228,18867,18497],
    [2025,16691,16335,15960,19387,19018,18661],
    [2026,16859,16499,16121,19409,19051,18690],
], columns=["Año","A44","A42","A40","B44","B42","B40"]).set_index("Año")

def valor(cantidad, signo=False):
    x = (Decimal(int(cantidad))/1000).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    return format(x, "+.1f" if signo and x else ".1f")

def porcentaje(actual, base):
    return f"{100*(actual/base-1):+.1f}%" if actual != base else "0.0%"

def imagen(n):
    ruta = ROOT / f"im{n}.webp"
    if ruta.exists():
        st.image(ruta.read_bytes(), width='stretch')
    else:
        st.warning(f"Falta im{n}.webp. Puedes consultar la figura en el PDF.")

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
            width='stretch',
            type="primary"
        )
    except FileNotFoundError:
        st.warning("⚠️ Sube el archivo PDF al repositorio en GitHub para activar este botón.")

    st.divider()

    st.markdown("### 🎛️ Simulador de Escenarios")
    st.caption("Seleccione los parámetros para evaluar el impacto en tiempo real:")

    jornada_sel = st.radio(
        "Jornada semanal de referencia",
        options=["44 hrs (Base Histórica)", "42 hrs (Tramo Intermedio)", "40 hrs (Horizonte Ley 21.561)"],
        index=1
    )
    codigo_jornada = jornada_sel.split(" ")[0]

    criterio_sel = st.selectbox(
        "Criterio horario para matrícula/JCE",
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


    if st.button("Cerrar sesión"):
        st.session_state.clear()
        st.rerun()

st.markdown("""
<style>
.header-box h1 {color:white!important; font-size:clamp(1.5rem,2.4vw,2.2rem); line-height:1.16; padding:0 0 0.6rem;}
.kpi-card {color:#132339; min-height:162px;}
.kpi-card small {font-weight:700;letter-spacing:.04em;color:#475569}
.numero {font-size:2rem;font-weight:750;line-height:1.35;margin:0.3rem 0;}
.pie {color:#475569;font-size:.92rem}
</style>
<div class="header-box">
<div class="header-badge">USACH &nbsp; / &nbsp; PRORRECTORÍA &nbsp; / &nbsp; 17 DIC 2026</div>
<h1>Reducción de jornada y <span style="color:#65DED2">matrícula de pregrado por JCE</span></h1>
<div style="color:#DFE8F2">Personal académico · Universidad de Santiago de Chile · 2016–2026</div>
</div>
""",unsafe_allow_html=True)

h = codigo_jornada
paneles = ["A","B"] if criterio_sel.startswith("Comparar") else (["A"] if "Pedagógicas" in criterio_sel else ["B"])
nombres = {"A":"Horas pedagógicas","B":"Horas cronológicas"}
r = datos.loc[2026]
base = r["A44"]
a, b = r["A"+h], r["B"+h]
st.subheader(f"Escenario 2026 · {h} horas")
st.caption("Estudiantes de pregrado por Jornada Completa Equivalente (JCE) · Matrícula total de programas regulares y especiales.")
def tarjeta(col, etiqueta, cifra, detalle, clase=""):
    col.markdown(f'<div class="kpi-card {clase}"><small>{etiqueta}</small><div class="numero">{cifra}</div><div class="pie">{detalle}</div></div>',unsafe_allow_html=True)

c1,c2,c3 = st.columns(3)
if len(paneles)==2:
    tarjeta(c1,"A · HORAS PEDAGÓGICAS",valor(a),f"{porcentaje(a,base)} frente a 44 h sin conversión")
    tarjeta(c2,"B · HORAS CRONOLÓGICAS",valor(b),f"{porcentaje(b,base)} frente a 44 h sin conversión","kpi-card-orange")
    tarjeta(c3,"DIFERENCIA B − A",valor(b-a,True),f"Estudiantes por JCE al convertir las horas, con jornada fija de {h} h","kpi-card-blue")
else:
    p=paneles[0]
    x, ref = r[p+h],r[p+"44"]
    tarjeta(c1,f"{p} · {nombres[p].upper()}",valor(x),f"Estudiantes por JCE a {h} h")
    tarjeta(c2,"EFECTO DE LA JORNADA",valor(x-ref,True),f"{porcentaje(x,ref)} frente a 44 h con el mismo criterio","kpi-card-orange")
    tarjeta(c3,"CAMBIO DESDE LA BASE",porcentaje(x,base),f"Frente a {valor(base)} estudiantes por JCE a 44 h sin conversión","kpi-card-blue")

if paneles==["A"]:
    st.info("Con horas pedagógicas, reducir la jornada eleva las JCE de las dedicaciones parciales y disminuye la razón de estudiantes por JCE. La matrícula se mantiene fija entre escenarios del mismo año.")
elif h=="44":
    st.info("A 44 horas se aísla la conversión horaria. El cambio de 16.9 a 19.4 estudiantes por JCE equivale a un aumento de 15.1% respecto del criterio pedagógico.")
else:
    st.info(f"**La conversión compensa la reducción de jornada.** Pasar de 44 a {h} horas reduce la razón en {valor(base-a)}. Convertir las horas de los profesores por hora la eleva en {valor(b-a)}. El cambio conjunto es de **{valor(b-base,True)} estudiantes por JCE ({porcentaje(b,base)})** frente a 44 horas sin conversión.")

hist, perfiles, marco = st.tabs(["Matrícula / JCE", "Distribución de las JCE", "Interpretación para el AFD"])
with hist:
    st.subheader("Evolución de la matrícula total por JCE")
    st.caption("La línea más gruesa destaca la jornada seleccionada. Pase el cursor por cada año para consultar las tres cifras.")
    for panel in paneles:
        st.markdown(f"**{panel} · {nombres[panel]}**")
        fig = go.Figure()
        for j,color in zip(["44","42","40"],["#1f77b4","#e56c00","#239444"]):
            y=datos[panel+j]/1000
            foco = j==h
            fig.add_scatter(x=datos.index.tolist(), y=y.tolist(),name=j+" h",
                line=dict(color=color,width=3.5 if foco else 1.65),
                mode="lines+markers+text" if foco else "lines+markers",
                marker=dict(size=7 if foco else 4),
                text=[f"{v:.3f}" if an in [2016,2020,2024,2026] else "" for an,v in y.items()] if foco else None,
                textposition="bottom center" if j=="40" else "top center",
                textfont=dict(color="#17273E",size=12),
                hovertemplate="%{y:.3f}<extra>"+j+" h</extra>")
        fig.update_layout(height=355,margin=dict(l=8,r=12,t=10,b=8),hovermode="x unified",
            legend=dict(orientation="h",y=1.03,yanchor="bottom"),template="plotly_white",font_color="#26384A",
            xaxis=dict(range=[2015.5,2026.5],dtick=1,tickformat="d",automargin=True),
            yaxis=dict(range=[14,22] if panel=="A" else [17,25],dtick=1,title="Estudiantes por JCE",automargin=True))
        st.plotly_chart(fig, width='stretch', theme=None, key="hist"+panel)
    if len(paneles)==2:
        st.caption("El eje vertical comienza en 14 en A y en 17 en B. Compare las cifras de cada panel. En los 11 años, B a 40 horas supera a A a 44 horas.")
    st.markdown("#### Comparación de los seis escenarios de 2026")
    tabla = []
    for j in ["44","42","40"]:
        u,v=r["A"+j],r["B"+j]
        tabla.append({"Jornada":j+" h","Pedagógicas (A)":valor(u),"Cronológicas (B)":valor(v),
                      "B − A":valor(v-u,True),"B frente a 44 h de A":porcentaje(v,base)})
    st.dataframe(pd.DataFrame(tabla),hide_index=True,width='stretch')
    st.caption("Diferencias y porcentajes calculados antes del redondeo, con las cifras de tres decimales de la Figura 4. La última columna combina los cambios de jornada y de criterio.")
    st.download_button("Descargar las seis series (CSV)", (datos/1000).to_csv(sep=";",decimal=",",float_format="%.3f").encode("utf-8-sig"),"Matricula_JCE_2016_2026.csv","text/csv")
    with st.expander("Figura 4 original del informe"):
        imagen(4)
with perfiles:
    st.subheader("Dedicaciones académicas en 2026")
    st.caption("Las figuras originales muestran todas las jornadas. Los controles de matrícula no modifican estas imágenes.")
    imagen(1)
    st.write("Las dedicaciones parciales se concentran principalmente entre 0.05 y 0.6 JCE. Los contratos de jornada completa mantienen su equivalencia de una JCE.")
    st.markdown("#### Criterio horario de los profesores por hora")
    imagen(2)
    st.write("La conversión desplaza las dedicaciones parciales hacia valores menores de JCE. Con matrícula fija, una reducción del total de JCE eleva el indicador.")
    st.markdown("#### Distribución anual · 2023–2026")
    imagen(3)
    st.caption("La línea negra representa la mediana y la caja contiene el 50% central. El denominador del indicador es la suma de las JCE institucionales.")
    with st.expander("Matriz de medianas e intervalos intercuartílicos"):
        st.caption("Valores aproximados de la matriz de la aplicación original. Izquierda en azul, horas pedagógicas. Derecha en naranja, horas cronológicas. Entre paréntesis se muestran los cuartiles primero y tercero.")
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
                    title=dict(text="H. Pedagógica", font=dict(size=12)),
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
                    title=dict(text="H. Cronológica", font=dict(size=12)),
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
                tickfont=dict(size=15, color="#0F172A")
            ),
            yaxis=dict(
                tickmode="array",
                tickvals=[0, 1, 2],
                ticktext=jornadas_split,
                range=[2.55, -0.55],
                showgrid=False,
                zeroline=False,
                tickfont=dict(size=14, color="#0F172A")
            )
        )

        st.plotly_chart(fig_split, width='stretch')

with marco:
    st.subheader("Matrícula de pregrado y Aporte Fiscal Directo")
    st.markdown("**Estudiantes por JCE = matrícula total de pregrado al 30 de abril / suma de las JCE institucionales.**")
    st.write("El Decreto Supremo N.º 128 establece un procedimiento común para los cinco indicadores del componente variable del AFD (5%). Esta primera entrega estudia únicamente la matrícula por JCE.")
    iz, de = st.columns(2)
    iz.error("↓ Matrícula/JCE  →  ↓ Puntaje del indicador")
    de.success("↑ Matrícula/JCE  →  ↑ Puntaje del indicador")
    st.caption("Relaciones válidas con parámetros de referencia constantes y ponderación positiva.")
    st.write("La simulación mantiene la dotación, la matrícula y la carga docente dentro de cada año. Los escenarios de 42 y 40 horas permiten evaluar la sensibilidad a la jornada de referencia. El artículo 2.º del reglamento consultado especifica 44 horas para el cálculo del AFD.")
    st.markdown("[Consultar Decreto Supremo N.º 128 · Biblioteca del Congreso Nacional](https://www.bcn.cl/leychile/navegar?idNorma=9705)")
    st.warning("Los aumentos de 13.0% y 10.9% corresponden a estudiantes por JCE. No equivalen a aumentos del financiamiento.")
    st.markdown("""<div class="roadmap-box"><strong style="color:#7DE5D6">Gestión institucional</strong><p>Validar con la Dirección de Gestión de Personas las unidades de los contratos y su correspondencia con las instrucciones de reporte.</p><strong style="color:#FDBA74">Segunda entrega</strong><p>Incorporar los cuatro indicadores restantes, sus ponderaciones y el desempeño de las demás instituciones para evaluar el impacto financiero.</p></div>""",unsafe_allow_html=True)
st.caption("Unidad de Estudios y Datos · Prorrectoría USACH · Registros PAC y matrícula de pregrado, 2016–2026")

