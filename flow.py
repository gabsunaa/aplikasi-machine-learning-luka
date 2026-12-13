"""Alur layar sesuai flowchart: foto -> valid? -> tanda bahaya? -> model -> keyakinan cukup? -> hasil.

Dua modul memakai alur yang sama sampai tanda bahaya:
  - MODUL_LUKA : satu jenis luka + langkah pertolongan pertama
  - MODUL_RUAM : tiga KEMUNGKINAN teratas + kapan ke dokter (bukan diagnosis)
"""
import hashlib

import streamlit as st

import logic
import ui

MODUL_LUKA = "Luka cedera"
MODUL_RUAM = "Ruam / kelainan kulit"

DISCLAIMER = (
    "Aplikasi ini alat bantu pertolongan pertama, bukan diagnosis. Hasilnya bisa salah. "
    "Jika ragu atau kondisi memburuk, segera hubungi tenaga kesehatan."
)
DISCLAIMER_RUAM = (
    "Ini perkiraan dari foto, bukan diagnosis. Banyak kelainan kulit tampak mirip dan aplikasi ini hanya "
    "mengenali 10 kondisi. Jika ragu, ruam menyebar, atau kondisi memburuk, periksakan ke tenaga kesehatan."
)


def photo_sig(data: bytes, modul: str = MODUL_LUKA) -> str:
    return hashlib.md5(data).hexdigest() + ("_r" if modul == MODUL_RUAM else "")


def _ke_ruam():
    st.session_state["modul"] = MODUL_RUAM


def _ke_luka():
    st.session_state["modul"] = MODUL_LUKA


def _reset_answers(sig: str):
    ans = st.session_state.get("answers")
    if ans and ans.get("sig") == sig:
        st.session_state.pop("answers", None)


def _on_none_change(sig: str, flag_keys: list, none_key: str):
    if st.session_state.get(none_key):
        for k in flag_keys:
            st.session_state[k] = False
    _reset_answers(sig)


def _on_flag_change(sig: str, none_key: str):
    st.session_state[none_key] = False
    _reset_answers(sig)


def _tampil_panduan(g, judul_langkah="Langkah pertolongan pertama"):
    ui.guidance_card(g["ringkas"], judul_langkah, g["langkah"])
    ui.referral_card(g["rujuk"])


def _hasil_ruam(res, guidance, sig):
    kelas = guidance["kelas"]
    nama = lambda lab: kelas.get(lab, {}).get("nama", lab)

    if res["yakin"]:
        ui.result_status_card(
            "Kemungkinan Terkuat",
            nama(res["label"]),
            "Tiga kemungkinan terdekat ditampilkan di bawah ini. Tetap konsultasikan ke tenaga kesehatan untuk kepastian.",
            variant="",
        )
    else:
        ui.result_status_card(
            "Belum Jelas",
            "Keyakinan model belum cukup",
            "Tiga kemungkinan terdekat ada di bawah, tetapi jangan dijadikan pegangan. "
            "Periksakan ke tenaga kesehatan, atau foto ulang lebih dekat dengan cahaya alami.",
            variant="warn",
        )

    ui.section_header("Tiga kemungkinan teratas", "Buka tiap kartu di bawah untuk melihat penjelasan dan langkah awal.")
    ui.ruam_rank_cards([(nama(lab), p) for lab, p in res["top"]])

    for k, (lab, p) in enumerate(res["top"], 1):
        g = kelas.get(lab)
        if not g:
            continue
        with st.expander(f"{k}. Penjelasan & langkah: {g['nama']}", expanded=(k == 1 and res["yakin"])):
            _tampil_panduan(g, "Yang sebaiknya dilakukan")

    if not res["yakin"]:
        u = guidance["umum"]
        ui.guidance_card("", u["judul"], u["langkah"])
        ui.referral_card(u["rujuk"])

    st.button(
        "Ini luka akibat cedera? Buka modul Luka",
        on_click=_ke_luka,
        key=f"ke_luka_{sig}",
        width="stretch",
    )
    ui.disclaimer_box(DISCLAIMER_RUAM)


def render(data: bytes, model, guidance: dict, modul: str = MODUL_LUKA, step_slot=None):
    # kunci widget memuat modul agar jawaban satu modul tidak terbawa ke modul lain
    sig = photo_sig(data, modul)
    ruam = modul == MODUL_RUAM

    # 1-2. Foto valid dan jelas?
    try:
        im = logic.open_image(data)
    except logic.ImageProblem as e:
        st.error(f"**Foto perlu diulang.** {e}")
        return
    problems = logic.check_quality(im)
    if problems:
        st.error("**Foto perlu diulang.**")
        for p in problems:
            st.write("- " + p)
        st.caption("Petunjuk: dekat, terang, kelainan di tengah gambar, kamera stabil.")
        return

    with st.container(border=True):
        st.image(im, width="stretch")
        ui.photo_badge()

    # 3. Tanda bahaya ada?
    tanda_bahaya = guidance["tanda_bahaya"]
    none_key = f"none_{sig}"
    flag_keys = [f"flag_{sig}_{i}" for i in range(len(tanda_bahaya))]
    tidak_ada = bool(st.session_state.get(none_key, False))

    with st.container(border=True):
        ui.section_header(
            "2. Pertanyaan tanda bahaya",
            "Apakah ada gejala tanda bahaya berikut? Centang yang sesuai, atau pilih Tidak ada pada pilihan.",
        )
        answers = [
            st.checkbox(
                q,
                key=flag_keys[i],
                disabled=tidak_ada,
                on_change=_on_flag_change,
                args=(sig, none_key),
            )
            for i, q in enumerate(tanda_bahaya)
        ]
        st.divider()
        tidak_ada = st.checkbox(
            "Tidak ada pada pilihan",
            key=none_key,
            on_change=_on_none_change,
            args=(sig, flag_keys, none_key),
        )
        submitted = st.button(
            "Lanjutkan",
            key=f"lanjut_{sig}",
            type="primary",
            width="stretch",
        )

    if submitted:
        if not any(answers) and not tidak_ada:
            st.warning(
                "Silakan centang gejala tanda bahaya yang dialami, atau pilih **Tidak ada pada pilihan** terlebih dahulu."
            )
            return
        st.session_state["answers"] = {"sig": sig, "yes": any(answers)}
    ans = st.session_state.get("answers")
    if not ans or ans["sig"] != sig:
        st.info("Pilih gejala yang sesuai atau centang **Tidak ada pada pilihan**, lalu tekan **Lanjutkan**.")
        return

    if step_slot is not None:
        with step_slot:
            ui.step_tracker(3)

    if ans["yes"]:
        d = guidance["darurat"]
        ui.emergency_card(d["judul"], d["pesan"], d["langkah_sementara"])
        ui.disclaimer_box(DISCLAIMER)
        return

    # 4. Model memprediksi
    try:
        probs = model.predict(im)
    except Exception:
        st.error("Terjadi kesalahan saat memproses foto. Silakan coba foto ulang.")
        return
    res = logic.decide(probs, model.labels, model.threshold, k=3 if ruam else 2)

    # 5-6. Hasil
    if ruam:
        _hasil_ruam(res, guidance, sig)
        return

    if not res["yakin"]:
        u = guidance["umum"]
        ui.result_status_card(
            "Keyakinan Rendah",
            "Belum yakin menentukan jenis luka",
            "Coba foto ulang dengan lebih dekat dan terang, atau ikuti panduan umum perawatan luka di bawah ini.",
            variant="warn",
        )
        ui.guidance_card("", u["judul"], u["langkah"])
        ui.referral_card(u["rujuk"])
        ui.disclaimer_box(DISCLAIMER)
        return

    g = guidance["kelas"].get(res["label"])
    nama = g["nama"] if g else res["label"]
    if g and g.get("bukan_cedera"):
        # Kelas 'Bukan_luka': jangan tampilkan sebagai jenis luka dan jangan beri langkah luka.
        ui.result_status_card("Bukan Luka Cedera", nama, g["ringkas"], variant="info")
        st.button(
            "Buka modul Ruam / kelainan kulit",
            on_click=_ke_ruam,
            key=f"ke_ruam_{sig}",
            width="stretch",
        )
        ui.guidance_card("", "Yang sebaiknya dilakukan", g["langkah"])
        ui.referral_card(g["rujuk"])
        ui.disclaimer_box(DISCLAIMER)
        return

    second_text = ""
    if len(res["top"]) > 1:
        lab2, p2 = res["top"][1]
        nama2 = guidance["kelas"].get(lab2, {}).get("nama", lab2)
        second_text = f"Kemungkinan kedua: {nama2} ({p2 * 100:.0f}%)"

    ui.result_luka_card(nama, res["conf"], second_text)
    if g:
        _tampil_panduan(g)
    else:
        u = guidance["umum"]
        ui.guidance_card("", u["judul"], u["langkah"])
    ui.disclaimer_box(DISCLAIMER)
