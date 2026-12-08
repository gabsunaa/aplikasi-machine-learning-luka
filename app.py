from pathlib import Path
import json

import streamlit as st

import flow
import logic

BASE = Path(__file__).parent
MODEL_DIR = BASE / "model"

st.set_page_config(page_title="Kenali Luka: Pertolongan Pertama", layout="centered")


@st.cache_resource
def load_model():
    return logic.Model(MODEL_DIR)


@st.cache_data
def load_guidance():
    return json.loads((BASE / "guidance.json").read_text(encoding="utf-8"))


guidance = load_guidance()

st.title("Kenali Luka: Pertolongan Pertama")
st.caption("Foto luka, jawab beberapa pertanyaan, lalu ikuti panduan. Foto diproses di memori dan tidak disimpan.")

with st.sidebar:
    st.header("Tips foto")
    st.write("- Dekat dengan luka\n- Tempat terang, tanpa silau\n- Luka di tengah gambar\n- Kamera stabil, tunggu fokus")
    st.header("Darurat")
    st.write("Hubungi **119** (ambulans) atau **112**.")
    if not guidance["_meta"].get("tervalidasi", False):
        st.warning("Versi demo: panduan belum divalidasi dokter.")

try:
    model = load_model()
except FileNotFoundError as e:
    st.error("File model belum lengkap: " + str(e))
    st.write("Salin `model_luka.tflite`, `labels.json`, dan `config.json` dari hasil Colab ke folder `model/`, "
             "lalu muat ulang halaman.")
    st.stop()
except Exception as e:
    st.error("Model gagal dimuat: " + str(e))
    st.stop()

mode = st.radio("Sumber foto", ["Unggah foto", "Kamera"], horizontal=True)
if mode == "Kamera":
    f = st.camera_input("Ambil foto luka")
else:
    f = st.file_uploader("Pilih foto luka (JPG atau PNG)", type=["jpg", "jpeg", "png"])

if f is None:
    st.info("Ambil atau unggah foto untuk memulai.")
else:
    flow.render(f.getvalue(), model, guidance)
