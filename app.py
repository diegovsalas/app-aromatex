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
    background: linear-gradient(155deg, #052D26 0%, #031A17 55%, #020D0B 100%) !important;
}

/* Centrado vertical full screen */
[data-testid="stMain"] {
    display: flex !important;
    flex-direction: column !important;
    justify-content: center !important;
    align-items: center !important;
    min-height: 100vh !important;
    padding: 0 !important;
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

.logo-area {
    text-align: center;
    margin-bottom: 24px;
}
.logo-area img {
    max-width: 160px;
    height: auto;
    display: block;
    margin: 0 auto;
}

.divisor {
    width: 32px;
    height: 1px;
    background-color: #C9DAD0;
    opacity: 0.3;
    margin: 0 auto 32px;
}

.pregunta {
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 26px;
    font-weight: 400;
    font-style: italic;
    color: rgba(255,255,255,0.9);
    text-align: center;
    line-height: 1.55;
    margin-bottom: 44px;
    letter-spacing: 0.01em;
}

.etiquetas {
    display: flex;
    justify-content: space-between;
    margin-top: 16px;
    font-family: 'Poppins', sans-serif;
    font-size: 10px;
    font-weight: 300;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: #C9DAD0;
    opacity: 0.5;
}

.gracias-area { text-align: center; padding: 20px 0; }
.gracias-puntos {
    font-family: 'Poppins', sans-serif;
    font-size: 11px;
    font-weight: 300;
    color: #C9DAD0;
    opacity: 0.4;
    letter-spacing: 14px;
    margin-bottom: 32px;
}
.gracias-titulo {
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 30px;
    font-weight: 400;
    color: rgba(255,255,255,0.93);
    line-height: 1.4;
    margin-bottom: 16px;
}
.gracias-sub {
    font-family: 'Poppins', sans-serif;
    font-size: 10px;
    font-weight: 300;
    color: #C9DAD0;
    opacity: 0.5;
    letter-spacing: 0.2em;
    text-transform: uppercase;
}
</style>
""", unsafe_allow_html=True)

# Supabase
db = create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])

# SVG con stroke-opacity/fill-opacity (sin rgba en atributos)
def svg_b64(svg: str) -> str:
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode()

ICO_1 = svg_b64("""<svg width="110" height="110" viewBox="0 0 110 110" xmlns="http://www.w3.org/2000/svg">
  <circle cx="55" cy="55" r="50" fill="none" stroke="#C9DAD0" stroke-width="1.5" stroke-opacity="0.3"/>
  <path d="M32 60 Q40 49 48 60 Q56 71 64 60 Q72 49 80 60"
        fill="none" stroke="#C9DAD0" stroke-width="3" stroke-linecap="round" stroke-opacity="0.4"/>
</svg>""")

ICO_2 = svg_b64("""<svg width="110" height="110" viewBox="0 0 110 110" xmlns="http://www.w3.org/2000/svg">
  <circle cx="55" cy="55" r="50" fill="none" stroke="#C9DAD0" stroke-width="1.5" stroke-opacity="0.65"/>
  <path d="M28 48 Q37 36 46 48 Q55 60 64 48 Q73 36 82 48"
        fill="none" stroke="#C9DAD0" stroke-width="3" stroke-linecap="round" stroke-opacity="0.8"/>
  <path d="M28 64 Q37 52 46 64 Q55 76 64 64 Q73 52 82 64"
        fill="none" stroke="#C9DAD0" stroke-width="3" stroke-linecap="round" stroke-opacity="0.4"/>
</svg>""")

ICO_3 = svg_b64("""<svg width="110" height="110" viewBox="0 0 110 110" xmlns="http://www.w3.org/2000/svg">
  <circle cx="55" cy="55" r="50" fill="#C9DAD0" fill-opacity="0.07"/>
  <circle cx="55" cy="55" r="50" fill="none" stroke="#C9DAD0" stroke-width="1.5" stroke-opacity="0.95"/>
  <path d="M24 42 Q33 29 42 42 Q51 55 60 42 Q69 29 78 42"
        fill="none" stroke="#C9DAD0" stroke-width="3" stroke-linecap="round" stroke-opacity="0.95"/>
  <path d="M24 57 Q33 44 42 57 Q51 70 60 57 Q69 44 78 57"
        fill="none" stroke="#C9DAD0" stroke-width="3" stroke-linecap="round" stroke-opacity="0.65"/>
  <path d="M24 72 Q33 59 42 72 Q51 85 60 72 Q69 59 78 72"
        fill="none" stroke="#C9DAD0" stroke-width="3" stroke-linecap="round" stroke-opacity="0.35"/>
</svg>""")

# Logo — rutas alternativas para Streamlit Cloud
def cargar_png(nombre):
    for base in [os.path.dirname(os.path.abspath(__file__)), os.getcwd(), "."]:
        ruta = os.path.join(base, nombre)
        try:
            with open(ruta, "rb") as f:
                return "data:image/png;base64," + base64.b64encode(f.read()).decode()
        except:
            continue
    return ""

logo_b64  = cargar_png("Aromatex_Logo_Pagina-removebg-preview.png")
ETIQUETAS = ["Decepcionante", "Agradable", "Excepcional"]

if "enviado"  not in st.session_state: st.session_state["enviado"]  = False
if "form_key" not in st.session_state: st.session_state["form_key"] = 0

placeholder = st.empty()

if not st.session_state["enviado"]:
    with placeholder.container():
        if logo_b64:
            st.markdown(f'<div class="logo-area"><img src="{logo_b64}" alt="Aromatex"></div>', unsafe_allow_html=True)
        st.markdown('<div class="divisor"></div>', unsafe_allow_html=True)
        st.markdown('<div class="pregunta">¿Cómo describirías el aroma<br>de nuestra sucursal hoy?</div>', unsafe_allow_html=True)

        clic = clickable_images(
            [ICO_1, ICO_2, ICO_3],
            titles=ETIQUETAS,
            div_style={
                "display": "flex",
                "justify-content": "center",
                "gap": "32px",
                "background": "transparent",
                "padding": "6px 0",
            },
            img_style={
                "width": "110px",
                "height": "110px",
                "cursor": "pointer",
            },
            key=f"rating_{st.session_state['form_key']}"
        )

        st.markdown("""
            <div class="etiquetas">
                <span>Decepcionante</span>
                <span>Excepcional</span>
            </div>
        """, unsafe_allow_html=True)

        if clic > -1:
            try:
                db.table("respuestas").insert({
                    "fecha":        datetime.now(timezone.utc).isoformat(),
                    "sucursal":     "General",
                    "calificacion": [1, 2, 3][clic],
                    "etiqueta":     ETIQUETAS[clic],
                }).execute()
            except Exception as e:
                st.error(f"Error: {e}")
            st.session_state["enviado"]  = True
            st.session_state["form_key"] += 1
            st.rerun()

else:
    with placeholder.container():
        if logo_b64:
            st.markdown(f'<div class="logo-area"><img src="{logo_b64}" alt="Aromatex"></div>', unsafe_allow_html=True)
        st.markdown('<div class="divisor"></div>', unsafe_allow_html=True)
        st.markdown("""
            <div class="gracias-area">
                <div class="gracias-puntos">· · ·</div>
                <div class="gracias-titulo">Gracias por compartir<br>tu experiencia</div>
                <div class="gracias-sub">Tu opinión transforma nuestros espacios</div>
            </div>
        """, unsafe_allow_html=True)
        time.sleep(3)
        st.session_state["enviado"] = False
        st.rerun()
