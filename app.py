from pathlib import Path
import json
from functools import partial

import streamlit as st

import flow
import konsultasi
import llm_kronologi
import kronologi
import logic
import ui
from flow import MODUL_LUKA, MODUL_RUAM

BASE = Path(__file__).parent
MODEL_DIR = BASE / "model"

st.set_page_config(
    page_title="Kenali Luka: Pertolongan Pertama",
    page_icon="🩺",
    layout="centered",
    initial_sidebar_state="collapsed",
)

ui.inject_styles()

MODUL = {
    MODUL_LUKA: dict(
        kicker="Modul Luka Cedera",
        judul="Kenali Luka & Pertolongan Pertama",
        deskripsi="Unggah foto luka, jawab skrining tanda bahaya, ceritakan kronologinya, lalu ikuti langkah pertolongan pertama sesuai jenis luka.",
        berkas=dict(tflite="model_luka.tflite", labels="labels.json", config="config.json"),
        guidance="guidance.json",
        unggah="Pilih foto luka (JPG atau PNG)",
        kamera="Ambil foto luka",
        tips=[
            "Dekatkan kamera ke area luka.",
            "Gunakan cahaya terang dan hindari silau.",
            "Posisikan luka di tengah gambar.",
            "Tahan kamera stabil hingga gambar fokus.",
        ],
    ),
    MODUL_RUAM: dict(
        kicker="Modul Ruam & Kulit",
        judul="Kenali Ruam & Kapan ke Dokter",
        deskripsi="Unggah foto kelainan kulit, jawab skrining tanda bahaya, ceritakan kronologinya, lalu lihat tiga kemungkinan terdekat dan langkah awalnya.",
        berkas=dict(tflite="model_ruam.tflite", labels="labels_ruam.json", config="config_ruam.json"),
        guidance="guidance_ruam.json",
        unggah="Pilih foto ruam (JPG atau PNG)",
        kamera="Ambil foto ruam",
        tips=[
            "Dekatkan kamera ke kelainan kulit.",
            "Gunakan cahaya alami tanpa lampu kilat.",
            "Sertakan sedikit kulit sehat di sekitarnya.",
            "Jangan memakai filter, tahan kamera hingga fokus.",
        ],
    ),
}


@st.cache_resource
def load_model(modul: str):
    return logic.Model(MODEL_DIR, **MODUL[modul]["berkas"])  # type: ignore[arg-type]


@st.cache_data
def load_rules():
    p = BASE / "kronologi_rules.json"
    return kronologi.load_rules(p) if p.exists() else None


@st.cache_data
def load_pengaturan():
    return konsultasi.muat_pengaturan(BASE / "pengaturan.json")


def siapkan_llm():
    """Fungsi pembaca kronologi AI (Gemini) bila kunci tersedia di Streamlit secrets; selain itu None."""
    try:
        kunci = st.secrets.get("GEMINI_API_KEY", "")
        model = st.secrets.get("GEMINI_MODEL", llm_kronologi.MODEL_BAWAAN)
    except Exception:
        kunci, model = "", llm_kronologi.MODEL_BAWAAN
    if not kunci:
        return None
    return partial(_baca_ai, kunci, model)


@st.cache_data(ttl=3600, show_spinner=False)
def _cache_ai(kunci: str, model: str, teks: str, modul_key: str, rules_json: str):
    return llm_kronologi.ekstrak(teks, json.loads(rules_json)[modul_key], kunci, model=model)


def _baca_ai(kunci, model, teks, modul_key):
    return _cache_ai(kunci, model, teks, modul_key, json.dumps(load_rules()))


@st.cache_data
def load_guidance(nama_berkas: str):
    return json.loads((BASE / nama_berkas).read_text(encoding="utf-8"))


ui.top_bar()

modul = st.radio(
    "Pilih jenis pemeriksaan",
    [MODUL_LUKA, MODUL_RUAM],
    horizontal=True,
    key="modul",
    label_visibility="collapsed",
)
cfg = MODUL[modul]

try:
    guidance = load_guidance(cfg["guidance"])
except FileNotFoundError:
    st.error(f"Berkas panduan `{cfg['guidance']}` tidak ditemukan di folder aplikasi.")
    st.stop()

tervalidasi = bool(guidance["_meta"].get("tervalidasi", False))
ui.hero_card(cfg["kicker"], cfg["judul"], cfg["deskripsi"], tervalidasi)

if modul == MODUL_RUAM:
    st.info("Ini luka akibat cedera (terpotong, lecet, terbakar, memar)? Pilih **Luka cedera** di atas.")

with st.sidebar:
    st.header("Tips foto")
    for tip in cfg["tips"]:
        st.write("- " + tip)
    st.header("Darurat")
    st.write("Hubungi **119** (ambulans) atau **112**.")
    if not tervalidasi:
        st.warning("Versi demo: panduan belum divalidasi dokter.")

with st.expander("Tips foto agar hasil akurat & info darurat"):
    for tip in cfg["tips"]:
        st.write("- " + tip)
    st.caption("Kondisi darurat? Hubungi **119** (ambulans) atau **112**.")

try:
    model = load_model(modul)
except FileNotFoundError as e:
    st.error("File model belum lengkap: " + str(e))
    b = cfg["berkas"]
    st.write(
        f"Salin `{b['tflite']}`, `{b['labels']}`, dan `{b['config']}` dari hasil Colab ke folder `model/`, "
        "lalu muat ulang halaman."
    )
    st.stop()
except Exception as e:
    st.error("Model gagal dimuat: " + str(e))
    st.stop()

step_slot = st.empty()

with st.container(border=True):
    ui.section_header("1. Foto kondisi kulit/luka", "Foto diproses di memori dan tidak disimpan.")
    sumber = st.radio(
        "Sumber foto",
        ["Unggah foto", "Kamera"],
        horizontal=True,
        key="sumber",
        label_visibility="collapsed",
    )
    if sumber == "Kamera":
        f = st.camera_input(cfg["kamera"], key="foto_kamera")
    else:
        f = st.file_uploader(cfg["unggah"], type=["jpg", "jpeg", "png"], key="foto_unggah")

if f is None:
    with step_slot:
        ui.step_tracker(1)
    st.info("Ambil atau unggah foto terlebih dahulu untuk melanjutkan ke pertanyaan tanda bahaya.")
else:
    data = f.getvalue()
    with step_slot:
        ui.step_tracker(2)
    flow.render(data, model, guidance, modul, step_slot=step_slot, rules=load_rules(), pengaturan=load_pengaturan(), llm=siapkan_llm())
