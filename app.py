import streamlit as st
import streamlit.components.v1 as components
from supabase import create_client
from datetime import datetime, timezone
import base64
import os
import time

st.set_page_config(page_title="Aromatex", page_icon="🌿", layout="centered")

components.html("""
<script>
    const doc = window.parent.document;

    // Anti-zoom
    doc.addEventListener('touchmove', function(e) {
        if (e.scale !== 1 || e.touches.length > 1) e.preventDefault();
    }, { passive: false });
    let last = 0;
    doc.addEventListener('touchend', function(e) {
        const now = Date.now();
        if (now - last <= 300) e.preventDefault();
        last = now;
    }, false);

    // Hacer que las imágenes disparen el botón de su columna
    function linkImagesToButtons() {
        doc.querySelectorAll('.icono-wrap img').forEach(function(img) {
            if (img.dataset.linked) return;
            img.dataset.linked = '1';
            img.style.cursor = 'pointer';
            img.addEventListener('click', function() {
                var col = img.closest('[data-testid="stColumn"]');
                if (col) {
                    var btn = col.querySelector('button');
                    if (btn) btn.click();
                }
            });
        });
    }

    setTimeout(linkImagesToButtons, 600);
    new MutationObserver(linkImagesToButtons).observe(doc.body, {childList: true, subtree: true});
</script>
""", height=0, width=0)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,300;9..40,400;9..40,500;9..40,600&family=Cormorant+Garant:wght@400;500&display=swap');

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
    background: linear-gradient(155deg, #0F1D16 0%, #0A1410 55%, #060D09 100%) !important;
}

[data-testid="stMainBlockContainer"] {
    background: transparent !important;
    box-shadow: none !important;
    border: none !important;
    border-radius: 0 !important;
    max-width: 520px !important;
    width: 100% !important;
    margin: 0 auto !important;
    padding: 7vh 32px 0 !important;
}

#MainMenu, footer, header,
[data-testid="stHeader"],
[data-testid="stBottom"],
[data-testid="stDecoration"] { display: none !important; }

iframe { border: none !important; pointer-events: auto !important; }

.logo-area { text-align: center; margin-bottom: 18px; }
.logo-area img {
    max-width: 150px; height: auto;
    display: block; margin: 0 auto;
    filter: brightness(0) invert(1); opacity: 0.9;
}

.divisor {
    width: 32px; height: 1px;
    background-color: #B69B53; opacity: 0.45;
    margin: 0 auto 24px;
}

.progreso { display: flex; justify-content: center; gap: 10px; margin-bottom: 20px; }
.dot { width: 7px; height: 7px; border-radius: 50%; background: rgba(245,241,234,0.18); }
.dot.activo { background: #B69B53; }

.pregunta {
    font-family: 'Cormorant Garant', Georgia, serif;
    font-size: 30px; font-weight: 500;
    color: #F5F1EA;
    text-align: center; line-height: 1.55; margin-bottom: 32px;
}

/* Imagen + botón forman una sola unidad visual */
.icono-wrap {
    text-align: center;
    margin-bottom: 0;
    padding-bottom: 0;
}
.icono-wrap img {
    width: 90px; height: 90px;
    display: block; margin: 0 auto;
    transition: transform 0.15s;
}
.icono-wrap img:hover { transform: scale(1.06); }

[data-testid="stButton"] > button {
    background: transparent !important;
    border: none !important;
    color: rgba(245,241,234,0.75) !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 12px !important;
    font-weight: 400 !important;
    letter-spacing: 0.06em !important;
    text-transform: uppercase !important;
    border-radius: 0 !important;
    padding: 8px 4px !important;
    width: 100% !important;
    box-shadow: none !important;
    margin-top: -4px !important;
}
[data-testid="stButton"] > button:hover,
[data-testid="stButton"] > button:focus {
    color: #B69B53 !important;
    background: transparent !important;
    box-shadow: none !important;
}

.etiquetas {
    display: flex; justify-content: space-between;
    margin-top: 6px;
    font-family: 'DM Sans', sans-serif;
    font-size: 10px; font-weight: 400;
    letter-spacing: 0.1em; text-transform: uppercase;
    color: rgba(245,241,234,0.5);
}

.gracias-area { text-align: center; padding: 24px 0; }
.gracias-puntos {
    font-family: 'DM Sans', sans-serif; font-size: 11px;
    color: #B69B53; opacity: 0.6; letter-spacing: 14px; margin-bottom: 28px;
}
.gracias-titulo {
    font-family: 'Cormorant Garant', Georgia, serif;
    font-size: 32px; font-weight: 500;
    color: #F5F1EA; line-height: 1.4; margin-bottom: 14px;
}
.gracias-sub {
    font-family: 'DM Sans', sans-serif; font-size: 11px; font-weight: 400;
    color: rgba(245,241,234,0.55); letter-spacing: 0.12em; text-transform: uppercase;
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

AGRADO = {
    "imgs":  [cargar_img("Me agrada.svg"), cargar_img("Me es indiferente.svg"), cargar_img("No me agrada.svg")],
    "etiq":  ["Me agrada", "Me es indiferente", "No me agrada"],
    "left":  "Me agrada", "right": "No me agrada",
}
INTENSIDAD = {
    "imgs":  [cargar_img("Muy suave.svg"), cargar_img("Ideal.svg"), cargar_img("Muy intenso.svg")],
    "etiq":  ["Muy suave", "Ideal", "Muy intenso"],
    "left":  "Muy suave", "right": "Muy intenso",
}

if "paso"     not in st.session_state: st.session_state["paso"]     = 1
if "agrado"   not in st.session_state: st.session_state["agrado"]   = None
if "form_key" not in st.session_state: st.session_state["form_key"] = 0
if "enviado"  not in st.session_state: st.session_state["enviado"]  = False

def header():
    st.markdown(f'<div class="logo-area"><img src="{logo_b64}" alt="Aromatex"></div>', unsafe_allow_html=True)
    st.markdown('<div class="divisor"></div>', unsafe_allow_html=True)

def mostrar_opciones(data, prefijo):
    cols = st.columns(3)
    seleccion = -1
    for i, col in enumerate(cols):
        with col:
            st.markdown(f'<div class="icono-wrap"><img src="{data["imgs"][i]}" alt="{data["etiq"][i]}"></div>', unsafe_allow_html=True)
            if st.button(data["etiq"][i], key=f"{prefijo}_{i}_{st.session_state['form_key']}", use_container_width=True):
                seleccion = i
    return seleccion

placeholder = st.empty()

if not st.session_state["enviado"]:
    with placeholder.container():
        header()

        if st.session_state["paso"] == 1:
            st.markdown('<div class="progreso"><span class="dot activo"></span><span class="dot"></span></div>', unsafe_allow_html=True)
            st.markdown('<div class="pregunta">¿Qué te parece el aroma<br>de este espacio?</div>', unsafe_allow_html=True)
            seleccion = mostrar_opciones(AGRADO, "agrado")
            st.markdown(f'<div class="etiquetas"><span>{AGRADO["left"]}</span><span>{AGRADO["right"]}</span></div>', unsafe_allow_html=True)

            if seleccion > -1:
                st.session_state["agrado"]   = AGRADO["etiq"][seleccion]
                st.session_state["paso"]     = 2
                st.session_state["form_key"] += 1
                st.rerun()

        else:
            st.markdown('<div class="progreso"><span class="dot activo"></span><span class="dot activo"></span></div>', unsafe_allow_html=True)
            st.markdown('<div class="pregunta">¿Cómo percibes la intensidad<br>del aroma?</div>', unsafe_allow_html=True)
            seleccion = mostrar_opciones(INTENSIDAD, "intensidad")
            st.markdown(f'<div class="etiquetas"><span>{INTENSIDAD["left"]}</span><span>{INTENSIDAD["right"]}</span></div>', unsafe_allow_html=True)

            if seleccion > -1:
                try:
                    db.table("respuestas").insert({
                        "fecha":      datetime.now(timezone.utc).isoformat(),
                        "sucursal":   "General",
                        "agrado":     st.session_state["agrado"],
                        "intensidad": INTENSIDAD["etiq"][seleccion],
                    }).execute()
                except Exception as e:
                    st.error(f"Error Supabase: {e}")
                    time.sleep(3)
                st.session_state["enviado"]  = True
                st.session_state["form_key"] += 1
                st.rerun()

else:
    with placeholder.container():
        header()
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
