"""Alur layar sesuai flowchart: foto -> valid? -> tanda bahaya? -> model -> keyakinan cukup? -> hasil."""
import hashlib

import streamlit as st

import logic

DISCLAIMER = ("Aplikasi ini alat bantu pertolongan pertama, bukan diagnosis. Hasilnya bisa salah. "
              "Jika ragu atau kondisi memburuk, segera hubungi tenaga kesehatan.")


def _steps(items):
    for i, s in enumerate(items, 1):
        st.markdown(f"{i}. {s}")


def render(data: bytes, model, guidance: dict):
    sig = hashlib.md5(data).hexdigest()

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
        st.caption("Petunjuk: dekat, terang, luka di tengah gambar, kamera stabil.")
        return
    st.image(im, caption="Foto diterima", width=320)

    # 3. Tanda bahaya ada?
    with st.form(f"form_{sig}"):
        st.subheader("Pertanyaan tanda bahaya")
        st.caption("Centang yang sesuai. Jika tidak ada yang sesuai, biarkan kosong.")
        answers = [st.checkbox(q, key=f"flag_{sig}_{i}") for i, q in enumerate(guidance["tanda_bahaya"])]
        submitted = st.form_submit_button("Lanjutkan")
    if submitted:
        st.session_state["answers"] = {"sig": sig, "yes": any(answers)}
    ans = st.session_state.get("answers")
    if not ans or ans["sig"] != sig:
        st.info("Jawab pertanyaan di atas, lalu tekan **Lanjutkan**.")
        return

    if ans["yes"]:
        d = guidance["darurat"]
        st.error(f"## {d['judul']}")
        st.write(d["pesan"])
        _steps(d["langkah_sementara"])
        st.caption(DISCLAIMER)
        return

    # 4. Model memprediksi
    try:
        probs = model.predict(im)
    except Exception:
        st.error("Terjadi kesalahan saat memproses foto. Silakan coba foto ulang.")
        return
    res = logic.decide(probs, model.labels, model.threshold)

    # 5. Keyakinan cukup?
    if not res["yakin"]:
        u = guidance["umum"]
        st.warning("## Tidak yakin")
        st.write("Aplikasi belum cukup yakin menentukan jenis luka. Coba foto ulang dengan lebih dekat dan terang, "
                 "atau ikuti panduan umum di bawah ini.")
        st.subheader(u["judul"])
        _steps(u["langkah"])
        st.subheader("Periksa ke tenaga kesehatan bila:")
        for r in u["rujuk"]:
            st.write("- " + r)
        st.caption(DISCLAIMER)
        return

    # 6. Tampilkan hasil
    g = guidance["kelas"].get(res["label"])
    nama = g["nama"] if g else res["label"]
    st.success(f"## Perkiraan jenis luka: {nama}")
    st.write(f"Tingkat keyakinan: **{res['conf'] * 100:.0f}%**")
    if len(res["top"]) > 1:
        lab2, p2 = res["top"][1]
        st.caption(f"Kemungkinan kedua: {guidance['kelas'].get(lab2, {}).get('nama', lab2)} ({p2 * 100:.0f}%)")
        st.progress(min(max(res["conf"], 0.0), 1.0))
    if g:
        st.write(g["ringkas"])
        st.subheader("Langkah pertolongan pertama")
        _steps(g["langkah"])
        st.subheader("Periksa ke tenaga kesehatan bila:")
        for r in g["rujuk"]:
            st.write("- " + r)
    else:
        u = guidance["umum"]
        st.subheader(u["judul"])
        _steps(u["langkah"])
    st.caption(DISCLAIMER)
