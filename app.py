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
    width: 100vw !important; height: 100vh !important;
    margin: 0 !important; padding: 0 !important;
    touch-action: none !important;
    -webkit-user-select: none !important; user-select: none !important;
}

.stApp {
    background: linear-gradient(155deg, #052D26 0%, #031A17 55%, #020D0B 100%) !important;
}

/* Quitar la tarjeta — full screen */
[data-testid="stMainBlockContainer"] {
    background: transparent !important;
    box-shadow: none !important;
    border: none !important;
    border-radius: 0 !important;
    max-width: 420px !important;
    margin: 0 auto !important;
    padding: 9vh 32px 6vh !important;
}

#MainMenu, footer, header,
[data-testid="stHeader"],
[data-testid="stBottom"],
[data-testid="stDecoration"] { display: none !important; }

iframe { border: none !important; pointer-events: auto !important; }

.logo-area { text-align: center; margin-bottom: 20px; }
.logo-area img { max-width: 130px; height: auto; }

.divisor {
    width: 28px; height: 1px;
    background: rgba(201,218,208,0.28);
    margin: 0 auto 28px;
}

.pregunta {
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 22px;
    font-weight: 400;
    font-style: italic;
    color: rgba(255,255,255,0.88);
    text-align: center;
    line-height: 1.6;
    margin-bottom: 38px;
    letter-spacing: 0.01em;
}

.etiquetas {
    display: flex;
    justify-content: space-between;
    margin-top: 14px;
    font-family: 'Poppins', sans-serif;
    font-size: 9px;
    font-weight: 300;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: rgba(201,218,208,0.4);
}

.gracias-area { text-align: center; padding: 16px 0; }
.gracias-puntos {
    font-size: 10px;
    font-family: 'Poppins', sans-serif;
    font-weight: 300;
    color: rgba(201,218,208,0.35);
    letter-spacing: 14px;
    margin-bottom: 28px;
}
.gracias-titulo {
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 28px;
    font-weight: 400;
    color: rgba(255,255,255,0.93);
    line-height: 1.4;
    margin-bottom: 14px;
}
.gracias-sub {
    font-family: 'Poppins', sans-serif;
    font-size: 10px;
    font-weight: 300;
    color: rgba(201,218,208,0.45);
    letter-spacing: 0.22em;
    text-transform: uppercase;
}
</style>
""", unsafe_allow_html=True)

# Supabase
db = create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])

# Iconos SVG — ondas de aroma, progresión de intensidad sobre fondo oscuro
def svg_b64(svg: str) -> str:
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()

# 1 onda tenue — Decepcionante
ICO_1 = svg_b64("""<svg width="100" height="100" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <circle cx="50" cy="50" r="46" fill="none" stroke="rgba(201,218,208,0.28)" stroke-width="1.5"/>
  <path d="M28 52 Q35 43 42 52 Q49 61 56 52 Q63 43 70 52"
        fill="none" stroke="rgba(201,218,208,0.38)" stroke-width="2.5" stroke-linecap="round"/>
</svg>""")

# 2 ondas medias — Agradable
ICO_2 = svg_b64("""<svg width="100" height="100" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <circle cx="50" cy="50" r="46" fill="none" stroke="rgba(201,218,208,0.6)" stroke-width="1.5"/>
  <path d="M24 44 Q32 34 40 44 Q48 54 56 44 Q64 34 72 44"
        fill="none" stroke="rgba(201,218,208,0.75)" stroke-width="2.5" stroke-linecap="round"/>
  <path d="M24 58 Q32 48 40 58 Q48 68 56 58 Q64 48 72 58"
        fill="none" stroke="rgba(201,218,208,0.4)" stroke-width="2.5" stroke-linecap="round"/>
</svg>""")

# 3 ondas plenas — Excepcional
ICO_3 = svg_b64("""<svg width="100" height="100" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <circle cx="50" cy="50" r="46" fill="rgba(201,218,208,0.06)"/>
  <circle cx="50" cy="50" r="46" fill="none" stroke="rgba(201,218,208,0.9)" stroke-width="1.5"/>
  <path d="M22 38 Q30 27 38 38 Q46 49 54 38 Q62 27 70 38"
        fill="none" stroke="rgba(201,218,208,0.9)" stroke-width="2.5" stroke-linecap="round"/>
  <path d="M22 51 Q30 40 38 51 Q46 62 54 51 Q62 40 70 51"
        fill="none" stroke="rgba(201,218,208,0.6)" stroke-width="2.5" stroke-linecap="round"/>
  <path d="M22 64 Q30 53 38 64 Q46 75 54 64 Q62 53 70 64"
        fill="none" stroke="rgba(201,218,208,0.35)" stroke-width="2.5" stroke-linecap="round"/>
</svg>""")

def cargar_png(nombre):
    ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), nombre)
    try:
        with open(ruta, "rb") as f:
            return f"data:image/png;base64,{base64.b64encode(f.read()).decode()}"
    except:
        return ""

logo_b64 = cargar_png("Aromatex_Logo_Pagina-removebg-preview.png")
ETIQUETAS = ["Decepcionante", "Agradable", "Excepcional"]

if 'enviado'  not in st.session_state: st.session_state['enviado']  = False
if 'form_key' not in st.session_state: st.session_state['form_key'] = 0

placeholder = st.empty()

if not st.session_state['enviado']:
    with placeholder.container():
        st.markdown(f'<div class="logo-area"><img src="{logo_b64}" alt="Aromatex"></div>', unsafe_allow_html=True)
        st.markdown('<div class="divisor"></div>', unsafe_allow_html=True)
        st.markdown('<div class="pregunta">¿Cómo describirías el aroma<br>de nuestra sucursal hoy?</div>', unsafe_allow_html=True)

        clic = clickable_images(
            [ICO_1, ICO_2, ICO_3],
            titles=ETIQUETAS,
            div_style={
                "display": "flex",
                "justify-content": "center",
                "gap": "28px",
                "background": "transparent",
                "padding": "4px 0",
            },
            img_style={
                "width": "90px", "height": "90px",
                "cursor": "pointer",
                "transition": "opacity 0.2s, transform 0.15s",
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
            st.session_state['enviado']  = True
            st.session_state['form_key'] += 1
            st.rerun()

else:
    with placeholder.container():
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
        st.session_state['enviado'] = False
        st.rerun()
