"""Shared Streamlit presentation helpers."""
import pandas as pd
import streamlit as st
from views.charts import count_figure, pipeline_figure, contribution_figure


def style():

    st.html("""
    <style>

    /* Global scroll reveal */
    .pn-global-reveal {
        transition:
            opacity 0.65s ease,
            translate 0.65s cubic-bezier(0.22,1,0.36,1);
    }

    .pn-global-reveal.pn-global-waiting {
        opacity: 0;
        translate: 0 28px;
    }

    /* Premium metric cards */
    [data-testid="stMetric"] {
        transition:
            transform 0.25s ease,
            box-shadow 0.3s ease,
            border-color 0.3s ease;
    }

    [data-testid="stMetric"]:hover {
        box-shadow: 0 10px 35px #A855F755;
        border-color: #A855F7 !important;
    }

    /* Premium table animations */
    [data-testid="stDataFrame"],
    [data-testid="stTable"] {
        border-radius: 16px;
        transition:
            opacity 0.65s ease,
            translate 0.65s ease,
            scale 0.65s ease,
            box-shadow 0.3s ease;
    }

    [data-testid="stDataFrame"].pn-global-waiting,
    [data-testid="stTable"].pn-global-waiting {
        opacity: 0;
        translate: 0 30px;
        scale: 0.96;
    }

    [data-testid="stDataFrame"]:hover,
    [data-testid="stTable"]:hover {
        box-shadow: 0 0 30px #A855F755;
    }

    @media (prefers-reduced-motion: reduce) {
        [data-testid="stDataFrame"],
        [data-testid="stTable"] {
            transition: none !important;
            scale: 1 !important;
        }
    }


    /* Interactive chart panels */
    [data-testid="stPlotlyChart"] {
        border-radius: 18px;
        transition: box-shadow 0.35s ease;
    }

    [data-testid="stPlotlyChart"]:hover {
        box-shadow: 0 0 28px #A855F733;
    }

    /* Global scroll indicator */
    #pn-global-progress {
        position: fixed;
        top: 0;
        left: 0;
        height: 4px;
        width: 0;
        background: linear-gradient(
            90deg, #7C3AED, #A855F7, #C4B5FD
        );
        box-shadow: 0 0 15px #A855F7;
        z-index: 999999;
        pointer-events: none;
        transition: width 0.1s linear;
    }

    /* Accessibility */
    @media (prefers-reduced-motion: reduce) {
        .pn-global-reveal,
        .pn-global-waiting,
        [data-testid="stMetric"],
        [data-testid="stPlotlyChart"],
        #pn-global-progress {
            transition: none !important;
            opacity: 1 !important;
            translate: none !important;
            transform: none !important;
        }
    }

    </style>
    """)

    st.markdown("""
    <style>

    /* PREMIUM COLOUR PALETTE */
    :root {
        --forest: #0E2A22;
        --forest-light: #1D4337;
        --sand: #F3E7D3;
        --purple: #8B5CF6;
        --glow: #A855F7;
    }

    /* IMMERSIVE BACKGROUND */
    .stApp {
        background-color: #0E2A22;
        background-image:
            radial-gradient(
                ellipse at 50% 90%,
                rgba(139, 92, 246, 0.30),
                transparent 65%
            ),
            radial-gradient(
                rgba(243, 231, 211, 0.13) 0.8px,
                transparent 0.8px
            );
        background-size: 100% 100%, 22px 22px;
        background-attachment: fixed;
        color: var(--sand);
        animation: atmosphere 14s ease-in-out infinite;
    }

    @keyframes atmosphere {
        0%, 100% {
            background-position: center, 0px 0px;
        }
        50% {
            background-position: center, 11px 22px;
        }
    }

    /* MAIN WORKSPACE */
    .block-container {
        max-width: 1440px;
        padding: 3rem 2.5rem;
        animation: pageReveal 0.7s ease-out both;
    }

    @keyframes pageReveal {
        from {
            opacity: 0;
            transform: translateY(16px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }

    /* TOP HEADER */
    [data-testid="stHeader"] {
        background: rgba(14, 42, 34, 0.85);
        backdrop-filter: blur(18px);
    }

    
    /* PREMIUM ANIMATED SIDEBAR */
    [data-testid="stSidebar"] {
        background: linear-gradient(
            155deg,
            #0B241C 0%,
            #15392E 55%,
            #292345 100%
        );
        border-right: 1px solid #F3E7D325;
        box-shadow: 10px 0 40px #00000025;
    }

    [data-testid="stSidebar"] h1 {
        font-size: 28px !important;
        font-weight: 800 !important;
        letter-spacing: -1.2px;
        color: #F3E7D3 !important;
    }

    [data-testid="stSidebar"] h1::before {
        content: "✳";
        display: block;
        width: 58px;
        height: 58px;
        line-height: 58px;
        text-align: center;
        font-size: 38px;
        color: #C4B5FD;
        background: #8B5CF620;
        border: 1px solid #A855F766;
        border-radius: 18px;
        margin-bottom: 18px;
        box-shadow: 0 0 25px #A855F744;
        animation: brandPulse 4s ease-in-out infinite;
    }

    @keyframes brandPulse {
        0%, 100% {
            box-shadow: 0 0 15px #A855F744;
        }
        50% {
            box-shadow: 0 0 35px #A855F799;
        }
    }

    [data-testid="stSidebar"] [role="radiogroup"] {
        gap: 7px;
        width: 100%;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label {
        position: relative;
        box-sizing: border-box;
        width: 100%;
        min-height: 46px;
        padding: 12px 15px;
        border: 1px solid transparent;
        border-radius: 12px;
        transition: background .25s,
                    transform .25s,
                    box-shadow .25s;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label:hover {
        background: #F3E7D30D;
        border-color: #F3E7D320;
        transform: translateX(3px);
    }

    [data-testid="stSidebar"] label:has(input:checked) {
        background: linear-gradient(
            90deg,
            #8B5CF640,
            #8B5CF615
        );
        border: 1px solid #A855F744;
        box-shadow:
            inset 3px 0 0 #A855F7,
            0 4px 20px #8B5CF620;
    }

    [data-testid="stSidebar"] label:has(input:checked) p {
        color: #F3E7D3 !important;
        font-weight: 600;
    }

    [data-testid="stSidebar"] hr {
        border-color: #F3E7D320;
    }

    /* SIDEBAR BRAND AND NAVIGATION FIX */

    [data-testid="stSidebar"]
    [data-testid="stHeading"] h1::before {
        content: "✳";
        display: grid;
        place-items: center;
        width: 55px;
        height: 55px;
        font-size: 32px;
        color: #C4B5FD;
        background: rgba(139,92,246,.15);
        border: 1px solid #A855F7;
        border-radius: 16px;
        margin-bottom: 16px;
        animation: brandPulse 4s ease-in-out infinite;
    }

    [data-testid="stSidebar"] .stRadio,
    [data-testid="stSidebar"] [role="radiogroup"],
    [data-testid="stSidebar"] [data-baseweb="radio"] {
        width: 100% !important;
        align-items: stretch !important;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label {
        display: flex !important;
        width: 100% !important;
        min-height: 46px;
        box-sizing: border-box;
    }





    /* TYPOGRAPHY */
    h1, h2, h3 {
        color: #F3E7D3 !important;
        letter-spacing: -0.035em;
    }

    h1 {
        font-size: clamp(2rem, 4vw, 3.5rem) !important;
        font-weight: 800 !important;
        text-shadow: 0 0 35px rgba(168,85,247,0.24);
    }

    /* FLOATING SAND-BEIGE METRIC CARDS */
    [data-testid="stMetric"] {
        background: linear-gradient(
            135deg, #FFF8EC, #E8DAC3
        );
        border: 1px solid rgba(243,231,211,0.6);
        border-radius: 22px;
        padding: 22px;
        box-shadow: 0 12px 30px rgba(0,0,0,0.18);
        transition: all 0.35s cubic-bezier(.2,.8,.2,1);
        animation: cardReveal 0.8s ease both;
    }

    [data-testid="stMetric"] * {
        color: #173B30 !important;
    }

   [data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] div,
[data-testid="stMetricLabel"] p {
    white-space: normal !important;
    overflow: visible !important;
    text-overflow: unset !important;
    overflow-wrap: anywhere;
    line-height: 1.4;
}

[data-testid="stMetricLabel"] {
    min-height: 42px;
}

    [data-testid="stMetricValue"] {
        font-weight: 800;
        letter-spacing: -2px;
    }

    [data-testid="stMetric"]:hover {
        transform: translateY(-7px);
        box-shadow:
            0 18px 45px rgba(0,0,0,0.25),
            0 0 30px rgba(139,92,246,0.35);
        border-color: #A855F7;
    }

    @keyframes cardReveal {
        from {
            opacity: 0;
            transform: translateY(25px) scale(0.97);
        }
        to {
            opacity: 1;
            transform: translateY(0) scale(1);
        }
    }

    /* ELECTRIC PURPLE BUTTONS */
    .stButton > button,
    .stFormSubmitButton > button,
    .stDownloadButton > button {
        background: linear-gradient(
            135deg, #7C3AED, #9333EA
        );
        color: #FFF8EC !important;
        border: 1px solid rgba(196,181,253,0.4);
        border-radius: 13px;
        font-weight: 600;
        padding: 0.65rem 1.4rem;
        box-shadow: 0 4px 20px rgba(139,92,246,0.25);
        transition: all 0.25s ease;
    }

    .stButton > button:not(:disabled):hover,
    .stFormSubmitButton > button:not(:disabled):hover,
    .stDownloadButton > button:not(:disabled):hover {
        transform: translateY(-3px);
        box-shadow: 0 0 30px rgba(168,85,247,0.65);
        border-color: #C4B5FD;
    }

    button:disabled {
        opacity: 0.45;
    }

    /* GLASS PANELS AND FORMS */
    [data-testid="stForm"],
    [data-testid="stExpander"],
    [data-testid="stPlotlyChart"] {
        background: rgba(29,67,55,0.65);
        border: 1px solid rgba(243,231,211,0.14);
        border-radius: 20px;
        padding: 16px;
        backdrop-filter: blur(14px);
        box-shadow: 0 8px 25px rgba(0,0,0,0.10);
    }

    /* PREMIUM TABLES */
    [data-testid="stDataFrame"] {
        border: 1px solid rgba(243,231,211,0.18);
        border-radius: 16px;
        overflow: hidden;
    }

    /* ANIMATED TABS */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: rgba(243,231,211,0.06);
        padding: 6px;
        border-radius: 14px;
    }

    .stTabs [data-baseweb="tab"] {
        border-radius: 10px;
        padding: 10px 16px;
        transition: all 0.25s ease;
    }

    .stTabs [aria-selected="true"] {
        background: rgba(139,92,246,0.20);
        color: #C4B5FD;
    }

    .stTabs [data-baseweb="tab-highlight"] {
        background: #A855F7;
        box-shadow: 0 0 12px #A855F7;
    }

    /* RESPONSIVE DESIGN */
    @media(max-width: 700px) {
        .block-container {
            padding: 1.5rem 1rem;
        }

        [data-testid="stMetric"] {
            padding: 15px;
            border-radius: 16px;
        }
    }

    /* ACCESSIBILITY */
    @media(prefers-reduced-motion: reduce) {
        *, *::before, *::after {
            animation: none !important;
            transition: none !important;
        }
    }

    </style>
    """, unsafe_allow_html=True)




def chart(fig):
    fig.update_layout(template='plotly_dark',paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',font=dict(color='#F1F5F9'),margin=dict(l=10,r=10,t=20,b=10),height=300,legend_title_text='')
    st.plotly_chart(fig,use_container_width=True,config={'displayModeBar':False})

def show(fig):
    if fig is None: st.info('No records to chart yet.')
    else: chart(fig)

def counts(values,label,order=None):
    show(count_figure(values,label,order))

def pipeline(stages):
    show(pipeline_figure(stages))

def contributions(points,maximum):
    show(contribution_figure(points,maximum))

def table(rows, columns=None):
    frame=pd.DataFrame(rows)
    if frame.empty: st.info('No records yet.'); return
    if columns: frame=frame[[k for k in columns if k in frame.columns]]
    st.dataframe(frame,hide_index=True,use_container_width=True)
