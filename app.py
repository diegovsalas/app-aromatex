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

.logo-area {
    text-align: center;
    margin-bottom: 24px;
}
.logo-area img {
    max-width: 160px;
    height: auto;
    display: block;
    margin: 0 auto;
    filter: brightness(0) invert(1);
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

db = create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])

def cargar_png(nombre):
    for base in [os.path.dirname(os.path.abspath(__file__)), os.getcwd()]:
        try:
            with open(os.path.join(base, nombre), "rb") as f:
                return "data:image/png;base64," + base64.b64encode(f.read()).decode()
        except:
            continue
    return ""

logo_b64  = cargar_png("Aromatex_Logo_Pagina-removebg-preview.png")
# 3 niveles usando los PNGs existentes
imagenes  = [cargar_png("malo.png"), cargar_png("regular.png"), cargar_png("excelente.png")]
ETIQUETAS = ["Decepcionante", "Agradable", "Excepcional"]

if "enviado"  not in st.session_state: st.session_state["enviado"]  = False
if "form_key" not in st.session_state: st.session_state["form_key"] = 0

placeholder = st.empty()

if not st.session_state["enviado"]:
    with placeholder.container():
        st.markdown(f'<div class="logo-area"><img src="{logo_b64}" alt="Aromatex"></div>', unsafe_allow_html=True)
        st.markdown('<div class="divisor"></div>', unsafe_allow_html=True)
        st.markdown('<div class="pregunta">¿Cómo describirías el aroma<br>de nuestra sucursal hoy?</div>', unsafe_allow_html=True)

        clic = clickable_images(
            imagenes,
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
