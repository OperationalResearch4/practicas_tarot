#!/usr/bin/env python
# coding: utf-8

# In[ ]:


import os
import random
from PIL import Image
import streamlit as st

CARPETA_CARTAS = "cartas"
PROBABILIDAD_INVERSA = 0.35  # 35% de probabilidad de salir al revés

st.set_page_config(page_title="Mazo de Tarot", page_icon="🔮", layout="wide")
st.title("🔮 Tarot: Casos prácticos y mazo virtual")

# Verifica la carpeta de cartas
if not os.path.exists(CARPETA_CARTAS):
  st.error(f"No se encontró la carpeta '{CARPETA_CARTAS}'.")
  st.stop()

archivos_cartas = [
    f
    for f in os.listdir(CARPETA_CARTAS)
    if f.lower().endswith((".png", ".jpg", ".jpeg"))
]

if not archivos_cartas:
  st.warning(f"La carpeta '{CARPETA_CARTAS}' está vacía.")
  st.stop()

# --- DETECCIÓN AUTOMÁTICA DE ARCHIVOS .TXT ---
# Busca todos los .txt en la carpeta raíz (ignorando requirements.txt)
archivos_txt = sorted([
    f
    for f in os.listdir(".")
    if f.lower().endswith(".txt") and f.lower() != "requirements.txt"
])

if archivos_txt:
  with st.expander(
      "📖 Modo Práctica: Sacar caso/pregunta de tus listas", expanded=True
  ):
    # Crea un diccionario con el nombre limpio como etiqueta (ej: "Dilemas") y el archivo real
    opciones_txt = {
        os.path.splitext(f)[0].capitalize(): f for f in archivos_txt
    }

    col_cat, col_btn_caso = st.columns([3, 1])

    with col_cat:
      categoria_elegida = st.selectbox(
          "Elige una categoría:", options=list(opciones_txt.keys())
      )

    with col_btn_caso:
      st.write("")
      st.write("")
      sacar_caso = st.button("🎲 Sacar Caso", use_container_width=True)

    # Si presiona el botón, lee el .txt seleccionado (soportando tildes y ñ)
    if sacar_caso:
      archivo_seleccionado = opciones_txt[categoria_elegida]
      try:
        with open(archivo_seleccionado, "r", encoding="utf-8") as f:
          lineas = [linea.strip() for linea in f if linea.strip()]
      except UnicodeDecodeError:
        with open(archivo_seleccionado, "r", encoding="latin-1") as f:
          lineas = [linea.strip() for linea in f if linea.strip()]

      if lineas:
        st.session_state.caso_actual = (
            f"**[{categoria_elegida}]** {random.choice(lineas)}"
        )
      else:
        st.warning(f"El archivo '{archivo_seleccionado}' está vacío.")

    # Muestra el caso seleccionado en pantalla (se mantiene visible mientras sacas cartas)
    if "caso_actual" in st.session_state and st.session_state.caso_actual:
      st.info(st.session_state.caso_actual)
      if st.button("✖️ Quitar caso de la pantalla"):
        st.session_state.caso_actual = None
        st.rerun()

st.divider()

# --- MEMORIA DEL MAZO (evita repeticiones entre tiradas) ---
if "mazo_restante" not in st.session_state:
  st.session_state.mazo_restante = archivos_cartas.copy()
  random.shuffle(st.session_state.mazo_restante)

if "mesa" not in st.session_state:
  st.session_state.mesa = []

# Barra de estado del mazo
st.caption(
    f"🃏 Cartas disponibles en el mazo: **{len(st.session_state.mazo_restante)}**"
    f" de {len(archivos_cartas)} | Cartas en la mesa:"
    f" **{len(st.session_state.mesa)}**"
)

# Controles principales del mazo
col_input, col_sacar, col_barajar = st.columns([1, 2, 2])
disponibles = len(st.session_state.mazo_restante)

with col_input:
  cantidad = st.number_input(
      "¿Cuántas cartas sacar?",
      min_value=1,
      max_value=max(1, disponibles),
      value=min(3, max(1, disponibles)),
      step=1,
      disabled=(disponibles == 0),
  )

with col_sacar:
  st.write("")
  st.write("")
  sacar = st.button(
      "✨ Sacar del Mazo",
      type="primary",
      use_container_width=True,
      disabled=(disponibles == 0),
  )

with col_barajar:
  st.write("")
  st.write("")
  barajar = st.button("🔄 Barajar Mazo", use_container_width=True)

# Acción: Barajar todo de nuevo
if barajar:
  st.session_state.mazo_restante = archivos_cartas.copy()
  random.shuffle(st.session_state.mazo_restante)
  st.session_state.mesa = []
  st.rerun()

# Acción: Sacar cartas sin devolverlas al mazo
if sacar and disponibles > 0:
  for _ in range(cantidad):
    carta = st.session_state.mazo_restante.pop(0)
    es_inversa = random.random() < PROBABILIDAD_INVERSA
    st.session_state.mesa.append((carta, es_inversa))
  st.rerun()

# Mostrar todas las cartas acumuladas en la mesa
if st.session_state.mesa:
  st.divider()
  columnas_por_fila = 5
  total_mesa = len(st.session_state.mesa)

  for i in range(0, total_mesa, columnas_por_fila):
    cols = st.columns(columnas_por_fila)
    bloque = st.session_state.mesa[i : i + columnas_por_fila]

    for idx, (archivo, es_inversa) in enumerate(bloque):
      ruta = os.path.join(CARPETA_CARTAS, archivo)
      img = Image.open(ruta)

      if es_inversa:
        img = img.rotate(180)
        estado = "🔄 Inversa"
      else:
        estado = "⬆️ Derecha"

      nombre = os.path.splitext(archivo)[0].replace("_", " ").title()
      numero_carta = i + idx + 1

      with cols[idx]:
        st.image(img, use_container_width=True)
        st.markdown(f"**{numero_carta}. {nombre}**")
        st.caption(estado)
elif disponibles == 0:
  st.info("Ya sacaste todas las cartas. Presiona **Barajar Mazo** para reiniciar.")

