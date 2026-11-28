import streamlit as st
import streamlit.components.v1 as components
from st_clickable_images import clickable_images
from supabase import create_client
from datetime import datetime, timezone
import base64
import os
import time

# --- 1. CONFIGURACIÓN ---
st.set_page_config(page_title="Evaluación Aromatex", page_icon="🌸", layout="centered")

# --- 2. ESCUDO ANTI-ZOOM (JAVASCRIPT) ---
js_lockdown = """
<script>
    const doc = window.parent.document;
    doc.addEventListener('touchmove', function (event) {
        if (event.scale !== 1 || event.touches.length > 1) { event.preventDefault(); }
    }, { passive: false });
    let lastTouchEnd = 0;
    doc.addEventListener('touchend', function (event) {
        const now = (new Date()).getTime();
        if (now - lastTouchEnd <= 300) { event.preventDefault(); }
        lastTouchEnd = now;
    }, false);
</script>
"""
components.html(js_lockdown, height=0, width=0)

# --- 3. CSS ---
st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700&display=swap');

        :root {
            --primary-dark:    #052D26;
            --primary-mid:     #0D5547;
            --primary-light:   #EDEDED;
            --sec-mint:        #C9DAD0;
            --sec-cream:       #EEEFDB;
            --sec-deep:        #014035;
            --sec-offwhite:    #F6F6F6;
            --text-dark:       #231F20;
            --text-mid:        #4F4F4F;
            --text-soft:       #757575;
            --text-black:      #121212;
        }

        html, body {
            font-family: 'Poppins', sans-serif !important;
            overflow: hidden !important; overscroll-behavior: none !important;
            position: fixed !important; width: 100vw !important; height: 100vh !important;
            margin: 0 !important; padding: 0 !important;
            touch-action: none !important; -webkit-user-select: none !important; user-select: none !important;
        }

        /* Fondo pantalla */
        .stApp { background-color: var(--primary-dark) !important; }

        /* Tarjeta blanca */
        [data-testid="stMainBlockContainer"] {
            background-color: var(--sec-offwhite) !important;
            border-radius: 20px !important;
            padding: 40px !important;
            box-shadow: 0 10px 30px rgba(5, 45, 38, 0.35) !important;
            max-width: 600px !important;
            margin: 15vh auto !important;
        }

        #MainMenu, footer, header, [data-testid="stHeader"] { display: none !important; }
        iframe { border: none !important; pointer-events: auto !important; }

        .card-title {
            color: var(--text-soft);
            font-size: 14px; font-weight: 600;
            letter-spacing: 2px; text-align: center; margin-bottom: 10px;
        }
        .card-question {
            color: var(--text-dark);
            font-size: 24px; font-weight: 700;
            line-height: 1.3; text-align: center; margin-bottom: 30px;
        }
        .labels-container {
            display: flex; justify-content: space-between;
            padding: 0 15px; margin-top: -10px;
            color: var(--text-soft); font-size: 14px; font-weight: 600;
        }
        .thanks-icon { font-size: 80px; text-align: center; color: var(--primary-mid); margin: 20px 0; }
    </style>
""", unsafe_allow_html=True)

# --- 4. CONEXIÓN SUPABASE ---
supabase_url = st.secrets["SUPABASE_URL"]
supabase_key = st.secrets["SUPABASE_KEY"]
db = create_client(supabase_url, supabase_key)

# --- 5. CARGADOR IMÁGENES ---
def cargar_imagen(nombre):
    ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), nombre)
    try:
        with open(ruta, "rb") as f: return f"data:image/png;base64,{base64.b64encode(f.read()).decode()}"
    except: return ""

imagenes = [
    cargar_imagen("malo.png"),
    cargar_imagen("malo.png"),
    cargar_imagen("regular.png"),
    cargar_imagen("bueno.png"),
    cargar_imagen("excelente.png")
]

# --- 6. INTERFAZ ---
if 'enviado' not in st.session_state: st.session_state['enviado'] = False
placeholder = st.empty()

if not st.session_state['enviado']:
    with placeholder.container():
        st.markdown('<div class="card-title">AROMATEX</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-question">¿Cómo fue tu experiencia con el aroma de esta sucursal?</div>', unsafe_allow_html=True)

        clic = clickable_images(
            imagenes,
            titles=["Terrible", "Malo", "Regular", "Bueno", "Excelente"],
            div_style={"display": "flex", "justify-content": "space-between", "gap": "10px", "background-color": "#F6F6F6", "padding": "10px"},
            img_style={"width": "65px", "height": "65px", "cursor": "pointer", "transition": "transform 0.2s"}
        )

        st.markdown('<div class="labels-container"><span>Terrible</span><span>Excelente</span></div>', unsafe_allow_html=True)

        if clic > -1:
            try:
                db.table("respuestas").insert({
                    "fecha": datetime.now(timezone.utc).isoformat(),
                    "sucursal": "General",
                    "calificacion": [1, 2, 3, 4, 5][clic],
                    "etiqueta": ["Terrible", "Malo", "Regular", "Bueno", "Excelente"][clic]
                }).execute()
            except Exception as e:
                st.error(f"❌ Error al guardar: {e}")
            st.session_state['enviado'] = True
            st.rerun()

else:
    with placeholder.container():
        st.markdown('<div class="card-title">AROMATEX</div>', unsafe_allow_html=True)
        st.markdown('<div class="thanks-icon">✅</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-question">¡Gracias por tu opinión!</div>', unsafe_allow_html=True)
        time.sleep(3)
        st.session_state['enviado'] = False
        st.rerun()
