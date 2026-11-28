import streamlit as st
import streamlit.components.v1 as components
from st_clickable_images import clickable_images
from supabase import create_client
from datetime import datetime, timezone
import base64
import os
import time

st.set_page_config(page_title="Aromatex", page_icon="🌿", layout="centered")

components.html("""
<script>
    const doc = window.parent.document;
    doc.addEventListener('touchmove', function(e) {
        if (e.scale !== 1 || e.touches.length > 1) e.preventDefault();
    }, { passive: false });
    let last = 0;
    doc.addEventListener('touchend', function(e) {
        const now = Date.now();
        if (now - last <= 300) e.preventDefault();
        last = now;
    }, false);
</script>
""", height=0, width=0)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;1,400&family=Poppins:wght@300;400&display=swap');

:root {
    --bg:    #0F1D16;
    --sage:  #54866B;
    --gold:  #B69B53;
    --terra: #B46161;
    --ivory: #F5F1EA;
}

html, body {
    overflow: hidden !important;
    overscroll-behavior: none !important;
    position: fixed !important;
    width: 100vw !important;
    height: 100vh !important;
    margin: 0 !important;
    padding: 0 !important;
    touch-action: none !important;
    -webkit-user-select: none !important;
    user-select: none !important;
}

.stApp {
    background: linear-gradient(155deg, #0F1D16 0%, #0A1410 55%, #060D09 100%) !important;
}

[data-testid="stMain"] {
    display: flex !important;
    flex-direction: column !important;
    justify-content: center !important;
    min-height: 100vh !important;
}

[data-testid="stMainBlockContainer"] {
    background: transparent !important;
    box-shadow: none !important;
    border: none !important;
    border-radius: 0 !important;
    max-width: 500px !important;
    width: 100% !important;
    margin: 0 auto !important;
    padding: 0 40px !important;
}

#MainMenu, footer, header,
[data-testid="stHeader"],
[data-testid="stBottom"],
[data-testid="stDecoration"] { display: none !important; }

iframe { border: none !important; pointer-events: auto !important; }

.logo-area { text-align: center; margin-bottom: 20px; }
.logo-area img {
    max-width: 150px;
    height: auto;
    display: block;
    margin: 0 auto;
    filter: brightness(0) invert(1);
    opacity: 0.9;
}

.divisor {
    width: 32px;
    height: 1px;
    background-color: var(--gold);
    opacity: 0.4;
    margin: 0 auto 28px;
}

.progreso {
    display: flex;
    justify-content: center;
    gap: 10px;
    margin-bottom: 22px;
}
.dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: rgba(245,241,234,0.18);
    transition: background 0.3s;
}
.dot.activo { background: var(--gold); }

.pregunta {
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 25px;
    font-weight: 400;
    font-style: italic;
    color: var(--ivory);
    text-align: center;
    line-height: 1.55;
    margin-bottom: 40px;
    letter-spacing: 0.01em;
    opacity: 0.92;
}

.etiquetas {
    display: flex;
    justify-content: space-between;
    margin-top: 16px;
    font-family: 'Poppins', sans-serif;
    font-size: 10px;
    font-weight: 300;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: var(--ivory);
    opacity: 0.4;
}

.gracias-area { text-align: center; padding: 20px 0; }
.gracias-puntos {
    font-family: 'Poppins', sans-serif;
    font-size: 11px;
    color: var(--gold);
    opacity: 0.6;
    letter-spacing: 14px;
    margin-bottom: 28px;
}
.gracias-titulo {
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 29px;
    font-weight: 400;
    color: var(--ivory);
    line-height: 1.4;
    margin-bottom: 16px;
    opacity: 0.95;
}
.gracias-sub {
    font-family: 'Poppins', sans-serif;
    font-size: 10px;
    font-weight: 300;
    color: var(--ivory);
    opacity: 0.4;
    letter-spacing: 0.2em;
    text-transform: uppercase;
}
</style>
""", unsafe_allow_html=True)

db = create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])

def cargar_img(nombre):
    mime = "image/svg+xml" if nombre.endswith(".svg") else "image/png"
    for base in [os.path.dirname(os.path.abspath(__file__)), os.getcwd()]:
        try:
            with open(os.path.join(base, nombre), "rb") as f:
                return f"data:{mime};base64," + base64.b64encode(f.read()).decode()
        except:
            continue
    return ""

logo_b64 = cargar_img("Aromatex_Logo_Pagina-removebg-preview.png")

IMGS_AGRADO     = [cargar_img("Me agrada.svg"), cargar_img("Me es indiferente.svg"), cargar_img("No me agrada.svg")]
ETIQ_AGRADO     = ["Me agrada", "Me es indiferente", "No me agrada"]

IMGS_INTENSIDAD = [cargar_img("Muy suave.svg"), cargar_img("Ideal.svg"), cargar_img("Muy intenso.svg")]
ETIQ_INTENSIDAD = ["Muy suave", "Ideal", "Muy intenso"]

ICON_STYLE = {
    "display": "flex", "justify-content": "center",
    "gap": "28px", "background": "transparent", "padding": "6px 0",
}
IMG_STYLE = {"width": "110px", "height": "110px", "cursor": "pointer"}

if "paso"     not in st.session_state: st.session_state["paso"]     = 1
if "agrado"   not in st.session_state: st.session_state["agrado"]   = None
if "form_key" not in st.session_state: st.session_state["form_key"] = 0
if "enviado"  not in st.session_state: st.session_state["enviado"]  = False

def mostrar_header():
    st.markdown(f'<div class="logo-area"><img src="{logo_b64}" alt="Aromatex"></div>', unsafe_allow_html=True)
    st.markdown('<div class="divisor"></div>', unsafe_allow_html=True)

placeholder = st.empty()

if not st.session_state["enviado"]:
    with placeholder.container():
        mostrar_header()

        if st.session_state["paso"] == 1:
            st.markdown('<div class="progreso"><span class="dot activo"></span><span class="dot"></span></div>', unsafe_allow_html=True)
            st.markdown('<div class="pregunta">¿Qué te parece el aroma<br>de este espacio?</div>', unsafe_allow_html=True)

            clic = clickable_images(
                IMGS_AGRADO, titles=ETIQ_AGRADO,
                div_style=ICON_STYLE, img_style=IMG_STYLE,
                key=f"agrado_{st.session_state['form_key']}"
            )
            st.markdown('<div class="etiquetas"><span>Me agrada</span><span>No me agrada</span></div>', unsafe_allow_html=True)

            if clic > -1:
                st.session_state["agrado"]   = ETIQ_AGRADO[clic]
                st.session_state["paso"]     = 2
                st.session_state["form_key"] += 1
                st.rerun()

        else:
            st.markdown('<div class="progreso"><span class="dot activo"></span><span class="dot activo"></span></div>', unsafe_allow_html=True)
            st.markdown('<div class="pregunta">¿Cómo percibes la intensidad<br>del aroma?</div>', unsafe_allow_html=True)

            clic = clickable_images(
                IMGS_INTENSIDAD, titles=ETIQ_INTENSIDAD,
                div_style=ICON_STYLE, img_style=IMG_STYLE,
                key=f"intensidad_{st.session_state['form_key']}"
            )
            st.markdown('<div class="etiquetas"><span>Muy suave</span><span>Muy intenso</span></div>', unsafe_allow_html=True)

            if clic > -1:
                try:
                    db.table("respuestas").insert({
                        "fecha":      datetime.now(timezone.utc).isoformat(),
                        "sucursal":   "General",
                        "agrado":     st.session_state["agrado"],
                        "intensidad": ETIQ_INTENSIDAD[clic],
                    }).execute()
                except Exception as e:
                    st.error(f"Error: {e}")
                st.session_state["enviado"]  = True
                st.session_state["form_key"] += 1
                st.rerun()

else:
    with placeholder.container():
        mostrar_header()
        st.markdown("""
            <div class="gracias-area">
                <div class="gracias-puntos">· · ·</div>
                <div class="gracias-titulo">Gracias por compartir<br>tu experiencia</div>
                <div class="gracias-sub">Tu opinión transforma nuestros espacios</div>
            </div>
        """, unsafe_allow_html=True)
        time.sleep(3)
        st.session_state["enviado"] = False
        st.session_state["paso"]    = 1
        st.session_state["agrado"]  = None
        st.rerun()
