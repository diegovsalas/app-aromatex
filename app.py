import streamlit as st
import streamlit.components.v1 as components
from st_clickable_images import clickable_images
from supabase import create_client
from datetime import datetime, timezone
import base64
import os
import time

st.set_page_config(page_title="Aromatex", page_icon="🌿", layout="centered")

js_lockdown = """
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
"""
components.html(js_lockdown, height=0, width=0)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;600&family=Poppins:wght@300;400;500&display=swap');

html, body {
    overflow: hidden !important;
    overscroll-behavior: none !important;
    position: fixed !important;
    width: 100vw !important; height: 100vh !important;
    margin: 0 !important; padding: 0 !important;
    touch-action: none !important;
    -webkit-user-select: none !important; user-select: none !important;
}

/* Fondo degradado oscuro premium */
.stApp {
    background: linear-gradient(160deg, #052D26 0%, #031A17 60%, #020F0D 100%) !important;
}

/* Tarjeta central */
[data-testid="stMainBlockContainer"] {
    background: rgba(255,255,255,0.97) !important;
    border-radius: 4px !important;
    padding: 48px 52px !important;
    max-width: 560px !important;
    margin: 12vh auto !important;
    box-shadow:
        0 2px 4px rgba(0,0,0,0.04),
        0 8px 24px rgba(0,0,0,0.12),
        0 32px 64px rgba(2,15,13,0.4) !important;
    border-top: 3px solid #0D5547 !important;
}

#MainMenu, footer, header, [data-testid="stHeader"] { display: none !important; }
iframe { border: none !important; pointer-events: auto !important; }

/* Logo */
.logo-wrap {
    text-align: center;
    margin-bottom: 28px;
    padding-bottom: 28px;
    border-bottom: 1px solid #EDEDED;
}
.logo-wrap img { max-width: 130px; height: auto; }

/* Pregunta */
.pregunta {
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 22px;
    font-weight: 400;
    color: #231F20;
    text-align: center;
    line-height: 1.5;
    margin-bottom: 36px;
    letter-spacing: 0.01em;
}

/* Etiquetas */
.etiquetas {
    display: flex;
    justify-content: space-between;
    margin-top: 14px;
    padding: 0 4px;
    font-family: 'Poppins', sans-serif;
    font-size: 11px;
    font-weight: 500;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #757575;
}

/* Pantalla de gracias */
.gracias-wrap { text-align: center; padding: 16px 0; }
.gracias-icono { font-size: 56px; margin-bottom: 20px; }
.gracias-titulo {
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 26px;
    font-weight: 400;
    color: #0D5547;
    margin-bottom: 10px;
    letter-spacing: 0.02em;
}
.gracias-sub {
    font-family: 'Poppins', sans-serif;
    font-size: 13px;
    font-weight: 300;
    color: #757575;
    letter-spacing: 0.06em;
    text-transform: uppercase;
}
</style>
""", unsafe_allow_html=True)

# Supabase
supabase_url = st.secrets["SUPABASE_URL"]
supabase_key = st.secrets["SUPABASE_KEY"]
db = create_client(supabase_url, supabase_key)

def cargar_imagen(nombre):
    ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), nombre)
    try:
        with open(ruta, "rb") as f:
            return f"data:image/png;base64,{base64.b64encode(f.read()).decode()}"
    except:
        return ""

logo_b64   = cargar_imagen("Aromatex_Logo_Pagina-removebg-preview.png")
imagenes   = [
    cargar_imagen("malo.png"),
    cargar_imagen("malo.png"),
    cargar_imagen("regular.png"),
    cargar_imagen("bueno.png"),
    cargar_imagen("excelente.png"),
]

if 'enviado'  not in st.session_state: st.session_state['enviado']  = False
if 'form_key' not in st.session_state: st.session_state['form_key'] = 0

placeholder = st.empty()

if not st.session_state['enviado']:
    with placeholder.container():
        st.markdown(f'<div class="logo-wrap"><img src="{logo_b64}" alt="Aromatex"></div>', unsafe_allow_html=True)
        st.markdown('<div class="pregunta">¿Cómo fue tu experiencia<br>con el aroma de esta sucursal?</div>', unsafe_allow_html=True)

        clic = clickable_images(
            imagenes,
            titles=["Terrible", "Malo", "Regular", "Bueno", "Excelente"],
            div_style={
                "display": "flex",
                "justify-content": "center",
                "gap": "16px",
                "background": "transparent",
                "padding": "8px 0",
            },
            img_style={
                "width": "72px", "height": "72px",
                "cursor": "pointer",
                "transition": "transform 0.15s ease",
                "filter": "drop-shadow(0 2px 4px rgba(0,0,0,0.12))",
            },
            key=f"rating_{st.session_state['form_key']}"
        )

        st.markdown("""
            <div class="etiquetas">
                <span>Terrible</span>
                <span>Excelente</span>
            </div>
        """, unsafe_allow_html=True)

        if clic > -1:
            try:
                db.table("respuestas").insert({
                    "fecha":        datetime.now(timezone.utc).isoformat(),
                    "sucursal":     "General",
                    "calificacion": [1, 2, 3, 4, 5][clic],
                    "etiqueta":     ["Terrible", "Malo", "Regular", "Bueno", "Excelente"][clic],
                }).execute()
            except Exception as e:
                st.error(f"Error al guardar: {e}")
            st.session_state['enviado']  = True
            st.session_state['form_key'] += 1
            st.rerun()

else:
    with placeholder.container():
        st.markdown(f'<div class="logo-wrap"><img src="{logo_b64}" alt="Aromatex"></div>', unsafe_allow_html=True)
        st.markdown("""
            <div class="gracias-wrap">
                <div class="gracias-icono">✦</div>
                <div class="gracias-titulo">Gracias por tu opinión</div>
                <div class="gracias-sub">Tu experiencia nos impulsa a mejorar</div>
            </div>
        """, unsafe_allow_html=True)
        time.sleep(3)
        st.session_state['enviado'] = False
        st.rerun()
