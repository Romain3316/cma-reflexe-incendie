"""Shared CMA visual identity, based on the existing CMA Réflexe Incendie app."""
from pathlib import Path
from html import escape
import base64
import streamlit as st

BLUE = '#17365D'
RED = '#D8232A'
LIGHT = '#F5F7FA'
TEXT = '#263445'
LOGO = Path(__file__).parent / 'assets' / 'logo_cma.png'


def logo_uri():
    return 'data:image/png;base64,' + base64.b64encode(LOGO.read_bytes()).decode()


def apply_style():
    st.markdown('''<style>
:root {--cma-blue:#17365D;--cma-red:#D8232A;--cma-text:#263445}
.stApp,[data-testid="stAppViewContainer"]{background:#F5F7FA;color:#263445;color-scheme:light}
.block-container{max-width:1180px;padding-top:1.6rem;padding-bottom:3rem}
[data-testid="stHeader"]{background:#F5F7FA}
[data-testid="stSidebar"]{background:white;border-right:1px solid #DDE3EA}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"]{color:#263445}
h1,h2,h3,h4{color:#17365D!important;letter-spacing:-.025em}
[data-testid="stMarkdownContainer"],label,p{color:inherit}
[data-testid="stCaptionContainer"]{color:#667085!important}
[data-testid="stForm"], [data-testid="stVerticalBlockBorderWrapper"]>div{border-radius:16px}
[data-testid="stForm"]{background:#fff;border:1px solid #DDE3EA;padding:24px}
[data-testid="stTextInput"] input,[data-testid="stTextArea"] textarea{background:#fff;color:#263445;border:1px solid #CAD4E0;border-radius:8px}
[data-baseweb="select"]>div{background:white;color:#263445;border-color:#CAD4E0}
[data-baseweb="popover"],[role="listbox"]{background:white;color:#263445}
[data-testid="stRadio"] label,[data-testid="stCheckbox"] label{color:#263445}
[data-testid="stBaseButton-primary"],button[kind="primary"]{background:#17365D;color:white;border:1px solid #17365D;border-radius:9px;min-height:44px;font-weight:650}
[data-testid="stBaseButton-secondary"],button[kind="secondary"]{background:white;color:#17365D;border:1px solid #CAD4E0;border-radius:9px;min-height:42px}
button:focus-visible,a:focus-visible{outline:3px solid #D8232A!important;outline-offset:3px}
[data-testid="stMetric"]{background:white;border:1px solid #DDE3EA;border-top:3px solid #17365D;border-radius:12px;padding:18px}
[data-testid="stMetricValue"],[data-testid="stMetricLabel"]{color:#17365D}
[data-testid="stExpander"]{background:white;border:1px solid #DDE3EA;border-radius:12px;color:#263445}
.cma-header{display:flex;align-items:center;justify-content:space-between;gap:24px;margin:0 0 22px}
.cma-header img{width:205px;height:auto;display:block}.cma-header .territory{border-left:1px solid #CBD5E1;padding-left:22px;color:#667085;font-size:13px;line-height:1.7;text-align:right}
.cma-hero{position:relative;background:#17365D;border-radius:18px;overflow:hidden;padding:32px 36px;margin-bottom:22px;border-bottom:5px solid #D8232A}
.cma-hero h1{color:#fff!important;font-size:2.55rem!important;line-height:1.12;margin:10px 0 13px!important;font-weight:750}
.cma-hero p{color:#e6edf6;max-width:650px;font-size:16px;line-height:1.6;margin:0}
.cma-kicker{color:#fff;font-size:11px;letter-spacing:.13em;font-weight:700;text-transform:uppercase}
.cma-pill{display:inline-block;background:#ffffff20;border:1px solid #ffffff50;border-radius:30px;padding:5px 12px;color:#fff;font-size:12px;margin-bottom:6px}
.cma-steps{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin:20px 0 30px}
.cma-step{display:flex;align-items:flex-start;gap:12px;padding:18px;background:white;border:1px solid #DDE3EA;border-radius:12px}
.cma-step b{background:#FCEDEE;color:#B11D26;font-size:12px;border-radius:8px;padding:7px}.cma-step strong{color:#17365D;font-size:14px;display:block}.cma-step small{font-size:12px;color:#667085;display:block;margin-top:3px}
.cma-code{background:#fff;border:1px solid #DDE3EA;border-top:4px solid #17365D;border-radius:13px;padding:22px;margin:10px 0 16px;min-height:190px}
.cma-code.new{border-top-color:#D8232A;background:#fff}.cma-code .label{font-size:11px;letter-spacing:.08em;text-transform:uppercase;color:#667085;font-weight:700}
.cma-code .value{color:#17365D;font-size:30px;font-weight:750;margin:12px 0 8px;line-height:1.2}.cma-code .description{font-size:14px;line-height:1.5;color:#263445;overflow-wrap:anywhere}
.cma-contact{background:#17365D;border-radius:12px;padding:20px;color:white;margin:20px 0}.cma-contact strong{font-size:32px;color:#fff;display:block;letter-spacing:1px}.cma-contact small{color:#dae4f1;font-size:12px}
.cma-foot{margin-top:36px;border-top:1px solid #DDE3EA;padding-top:16px;color:#667085;font-size:12px}
@media(max-width:640px){.block-container{padding:1rem}.cma-header img{width:145px}.cma-header .territory{font-size:10px;padding-left:12px}.cma-hero{padding:24px}.cma-hero h1{font-size:1.9rem!important}.cma-steps{grid-template-columns:1fr;gap:8px}.cma-step{padding:12px}.cma-code{min-height:0}.cma-code .value{font-size:26px}}
</style>''', unsafe_allow_html=True)


def header():
    st.markdown(f'<div class="cma-header"><img src="{logo_uri()}" alt="Chambre de Métiers et de l’Artisanat Nouvelle-Aquitaine"><div class="territory"><strong>CMA NOUVELLE-AQUITAINE</strong><br>Gironde · Accompagnement des entreprises</div></div>', unsafe_allow_html=True)
    st.markdown('''<div class="cma-hero"><span class="cma-pill">Réforme des codes d’activité · 2027</span><h1>CMA NAFA Repère</h1><p>Comprendre votre nouveau code d’activité<br>et avancer avec le bon interlocuteur.</p></div>''', unsafe_allow_html=True)


def steps():
    st.markdown('''<div class="cma-steps"><div class="cma-step"><b>01</b><div><strong>Votre établissement</strong><small>Rechercher à partir du SIRET</small></div></div><div class="cma-step"><b>02</b><div><strong>Vos codes d’activité</strong><small>Comparer et comprendre la bascule</small></div></div><div class="cma-step"><b>03</b><div><strong>Votre prochaine démarche</strong><small>Préparer une fiche personnalisée</small></div></div></div>''', unsafe_allow_html=True)


def code_card(label, code, description, new=False):
    st.markdown(f'<div class="cma-code {"new" if new else ""}"><div class="label">{escape(str(label))}</div><div class="value">{escape(str(code))}</div><div class="description">{escape(str(description))}</div></div>', unsafe_allow_html=True)
