"""Alur layar: foto -> valid? -> tanda bahaya? -> kronologi (opsional) -> model + kronologi -> hasil.

Dua modul memakai alur yang sama sampai tanda bahaya:
  - MODUL_LUKA : satu jenis luka + langkah pertolongan pertama
  - MODUL_RUAM : tiga KEMUNGKINAN teratas + kapan ke dokter (bukan diagnosis)
"""
import hashlib

import streamlit as st

import kronologi as kron
import konsultasi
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
    k = st.session_state.get("kron")
    if k and k.get("sig") == sig:
        st.session_state.pop("kron", None)


def _on_none_change(sig: str, flag_keys: list, none_key: str):
    if st.session_state.get(none_key):
        for k in flag_keys:
            st.session_state[k] = False
    _reset_answers(sig)


def _on_flag_change(sig: str, none_key: str):
    st.session_state[none_key] = False
    _reset_answers(sig)


def _pilih_varian(g, label, fakta_ids):
    """Luka sayat vs robek berdasarkan kronologi; tanpa petunjuk tegas dipakai panduan gabungan."""
    v = g.get("varian")
    if not v:
        return g
    ada = set(fakta_ids)
    pilih = None
    if "mek_tajam" in ada and "mek_tumpul" not in ada:
        pilih = "sayat"
    elif "mek_tumpul" in ada and "mek_tajam" not in ada:
        pilih = "robek"
    if not pilih or pilih not in v:
        return g
    vv = v[pilih]
    g2 = dict(g)
    g2["nama"] = vv.get("nama", g["nama"])
    g2["ringkas"] = vv.get("ringkas", g["ringkas"])
    g2["langkah"] = list(g["langkah"]) + vv.get("tambah_langkah", [])
    g2["rujuk"] = list(g["rujuk"]) + vv.get("tambah_rujuk", [])
    return g2


def _tampil_panduan(g, judul_langkah="Langkah pertolongan pertama", fakta_ids=()):
    ada = set(fakta_ids)
    ui.guidance_card(g["ringkas"], judul_langkah, g["langkah"])
    ui.dont_card(g.get("jangan", []))
    extra = [t["pesan"] for t in g.get("tambahan", []) if any(f in ada for f in t.get("jika_fakta", []))]
    if extra:
        ui.notice_card("Catatan untuk kondisi Anda", extra)
    if g.get("perjalanan"):
        ui.info_text("Perkiraan perjalanan: " + g["perjalanan"])
    ui.referral_card(g["rujuk"])


def _panduan_fakta(guidance, fakta_ids):
    """Kartu tambahan untuk fakta yang tidak ada di model (mis. luka bekas operasi)."""
    for fid in fakta_ids:
        g = guidance.get("fakta_panduan", {}).get(fid)
        if g:
            ui.guidance_card(g["ringkas"], g["nama"], g["langkah"])
            ui.referral_card(g["rujuk"])


def _kartu_spesialis(label: str, ruam: bool = False):
    info = konsultasi.rekomendasi_spesialis(label, ruam=ruam)
    ui.specialist_card(
        info["spesialis"],
        info["alasan"],
        info.get("alternatif", ""),
        konsultasi.buat_url_maps(info.get("cari", info["spesialis"])),
    )


def _hasil_ruam(res, guidance, sig, fakta_ids=(), wa=None):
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
            _tampil_panduan(g, "Yang sebaiknya dilakukan", fakta_ids)

    if res["yakin"]:
        _kartu_spesialis(res["label"], ruam=True)

    if wa:
        wa()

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


def _reset_kron(sig: str):
    k = st.session_state.get("kron")
    if k and k.get("sig") == sig:
        st.session_state.pop("kron", None)


def _form_kronologi(rm: dict, sig: str, ruam: bool, llm=None):
    """Langkah 3: pilihan cepat + teks bebas. Boleh dilewati."""
    fakta = rm["fakta"]
    with st.container(border=True):
        ui.section_header(
            "3. Kronologi (opsional)",
            "Ceritakan kejadian dan kondisi " + ("kulit" if ruam else "luka") + " Anda. Ini membantu menguatkan atau mengoreksi "
            "perkiraan dari foto. Tidak diisi pun tidak apa-apa.",
        )
        with st.form(key=f"kron_form_{sig}", border=False):
            pilihan_keys = []
            for kel in rm["kelompok"]:
                key = f"kron_{sig}_{kel['id']}"
                pilihan_keys.append((kel, key))
                st.caption(kel["judul"])
                st.pills(
                    kel["judul"],
                    kel["fakta"],
                    selection_mode="single" if kel.get("tipe") == "single" else "multi",
                    format_func=lambda fid: fakta[fid]["label"],
                    key=key,
                    label_visibility="collapsed",
                )
            teks = st.text_area(
                "Ceritakan dengan kata-kata Anda",
                key=f"kron_{sig}_teks",
                max_chars=600,
                height=120,
                placeholder=(
                    "Contoh: kemarin sore tersiram air panas di lengan, langsung melepuh dan perih."
                    if not ruam
                    else "Contoh: sudah 3 hari muncul bentol gatal sekali yang berpindah-pindah, hilang lalu muncul lagi."
                ),
            )
            st.caption("Jangan menuliskan nama, alamat, atau data pribadi lain.")
            izin = False
            if llm:
                izin = st.checkbox(
                    "Izinkan AI membaca cerita saya agar lebih akurat. Teks cerita (tanpa foto) dikirim ke layanan AI (Google Gemini) dan tidak disimpan aplikasi ini.",
                    key=f"kron_{sig}_izin",
                )
            lanjut = st.form_submit_button("Lanjutkan ke hasil", type="primary", width="stretch")
            lewati = st.form_submit_button("Lewati kronologi", width="stretch")
    if lanjut or lewati:
        dipilih = []
        for kel, key in pilihan_keys:
            v = st.session_state.get(key)
            if isinstance(v, list):
                dipilih += v
            elif v:
                dipilih.append(v)
        teks_bersih = (teks or "").strip()
        dari_ai = {}
        if llm and izin and teks_bersih and not lewati:
            with st.spinner("AI membaca kronologi..."):
                dari_ai = llm(teks_bersih, "ruam" if ruam else "luka")
        st.session_state["kron"] = {"sig": sig, "text": teks_bersih, "fakta": dipilih, "lewati": bool(lewati),
                                    "ai": list(dari_ai), "ai_dicoba": bool(llm and izin and teks_bersih and not lewati)}
        st.rerun()
    st.info("Isi bagian di atas lalu tekan **Lanjutkan ke hasil**, atau pilih **Lewati kronologi**.")


def _penjelasan_pengaruh(res_foto, res, fakta, rm, guidance):
    nama = lambda lab: guidance["kelas"].get(lab, {}).get("nama", lab)
    with st.expander("Bagaimana kronologi memengaruhi hasil"):
        st.write("**Foto saja:** " + ", ".join(f"{nama(l)} ({p * 100:.0f}%)" for l, p in res_foto["top"]))
        st.write("**Foto + kronologi:** " + ", ".join(f"{nama(l)} ({p * 100:.0f}%)" for l, p in res["top"]))
        st.write("**Hal yang terbaca dari kronologi:**")
        for fid, asal in fakta.items():
            st.write(f"- {rm['fakta'][fid]['label']} ({asal})")
        st.caption(
            "Kronologi hanya menjadi bukti tambahan; foto tetap dasar utama. Bobot kronologi masih draf dan perlu ditinjau dokter."
        )


def _wa_selalu(pengaturan):
    return bool(pengaturan) and pengaturan.get("whatsapp", {}).get("tampil_bila") == "selalu"


def _kartu_wa(pengaturan, modul, res, guidance, teks, pilihan_label, ruam):
    cfg = (pengaturan or {}).get("whatsapp", {})
    if not konsultasi.normalisasi_nomor(cfg.get("nomor", "")):
        return
    nama_k = lambda lab: guidance["kelas"].get(lab, {}).get("nama", lab)
    hasil = nama_k(res["label"])
    lainnya = ", ".join(nama_k(l) for l, _ in res["top"][1:]) if len(res["top"]) > 1 else ""
    dokter = cfg.get("nama", "dokter")
    pesan = konsultasi.buat_pesan(dokter, modul, hasil, lainnya, teks, pilihan_label)
    ui.wa_card(dokter, konsultasi.buat_url(cfg["nomor"], pesan))


def render(data: bytes, model, guidance: dict, modul: str = MODUL_LUKA, step_slot=None, rules=None, pengaturan=None, llm=None):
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

    if ans["yes"]:
        if step_slot is not None:
            with step_slot:
                ui.step_tracker(4)
        d = guidance["darurat"]
        ui.emergency_card(d["judul"], d["pesan"], d["langkah_sementara"])
        ui.disclaimer_box(DISCLAIMER)
        return

    # 3b. Kronologi (opsional)
    modul_key = "ruam" if ruam else "luka"
    rm = rules.get(modul_key) if rules else None
    if rm:
        if step_slot is not None:
            with step_slot:
                ui.step_tracker(3)
        kr = st.session_state.get("kron")
        if not kr or kr.get("sig") != sig:
            _form_kronologi(rm, sig, ruam, llm)
            return
        teks = "" if kr["lewati"] else kr["text"]
        pilihan = [] if kr["lewati"] else list(kr["fakta"])
        fakta_ai = [] if kr["lewati"] else list(kr.get("ai", []))
        with st.expander("Ubah kronologi"):
            st.button("Isi ulang kronologi", key=f"ulang_kron_{sig}", on_click=_reset_kron, args=(sig,), width="stretch")
    else:
        teks, pilihan, fakta_ai = "", [], []

    if step_slot is not None:
        with step_slot:
            ui.step_tracker(4)

    # Tanda bahaya yang tertulis di kronologi -> kartu darurat (kronologi hanya boleh menaikkan kewaspadaan)
    if rm:
        hit = kron.cek_darurat(teks, rules, modul_key)
        hit_f = kron.darurat_fakta(kron.kumpulkan_fakta(teks, pilihan, rm, rules.get("negasi", kron.NEGASI_BAWAAN), tambahan_ai=fakta_ai), rm)
        alasan_darurat = [h["pesan"] for h in hit] + [h["pesan"] for h in hit_f]
        if alasan_darurat:
            d = guidance["darurat"]
            ui.emergency_card(d["judul"], d["pesan"] + " " + " ".join(alasan_darurat), d["langkah_sementara"])
            ui.disclaimer_box(DISCLAIMER)
            return

    # 4. Model memprediksi, lalu digabung dengan kronologi
    try:
        probs = model.predict(im)
    except Exception:
        st.error("Terjadi kesalahan saat memproses foto. Silakan coba foto ulang.")
        return
    k_top = 3 if ruam else 2
    res_foto = logic.decide(probs, model.labels, model.threshold, k=k_top)
    fakta, fakta_ids, konflik = {}, [], False
    res = res_foto
    if rm:
        fakta = kron.kumpulkan_fakta(teks, pilihan, rm, rules.get("negasi", kron.NEGASI_BAWAAN), tambahan_ai=fakta_ai)
        fakta_ids = list(fakta)
        if fakta_ids:
            gab, _, _, konflik = kron.gabung(probs, model.labels, fakta_ids, rm, rules.get("gabungan"))
            res = logic.decide(gab, model.labels, model.threshold, k=k_top)
            if konflik:
                res = dict(res, yakin=False)

    if fakta_ids:
        ui.chips_card("Yang kami tangkap dari kronologi Anda", kron.label_fakta(fakta_ids, rm))
        _penjelasan_pengaruh(res_foto, res, fakta, rm, guidance)
    if konflik:
        ui.result_status_card(
            "Foto dan kronologi tidak sejalan",
            "Belum bisa menentukan dengan yakin",
            "Isi kronologi menunjuk ke jenis yang berbeda dari yang terlihat pada foto. Periksakan ke tenaga kesehatan, "
            "atau foto ulang dan periksa kembali kronologinya.",
            variant="warn",
        )
    peringatan = kron.peringatan(fakta_ids, res["label"], rm) if rm else []
    if peringatan:
        ui.notice_card("Sebaiknya segera diperiksa tenaga kesehatan", peringatan)

    wa = lambda: _kartu_wa(pengaturan, modul, res, guidance, teks, kron.label_fakta(fakta_ids, rm) if rm else [], ruam)

    # 5-6. Hasil
    if ruam:
        _hasil_ruam(res, guidance, sig, fakta_ids, wa if res["yakin"] or _wa_selalu(pengaturan) else None)
        return

    if not res["yakin"]:
        u = guidance["umum"]
        if not konflik:
            ui.result_status_card(
                "Keyakinan Rendah",
                "Belum yakin menentukan jenis luka",
                "Coba foto ulang dengan lebih dekat dan terang, atau ikuti panduan umum perawatan luka di bawah ini.",
                variant="warn",
            )
        _panduan_fakta(guidance, fakta_ids)
        ui.guidance_card("", u["judul"], u["langkah"])
        ui.referral_card(u["rujuk"])
        if _wa_selalu(pengaturan):
            wa()
        ui.disclaimer_box(DISCLAIMER)
        return

    g = guidance["kelas"].get(res["label"])
    if g:
        g = _pilih_varian(g, res["label"], fakta_ids)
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
        _kartu_spesialis(res["label"], ruam=False)
        ui.disclaimer_box(DISCLAIMER)
        return

    second_text = ""
    if len(res["top"]) > 1:
        lab2, p2 = res["top"][1]
        nama2 = guidance["kelas"].get(lab2, {}).get("nama", lab2)
        second_text = f"Kemungkinan kedua: {nama2} ({p2 * 100:.0f}%)"

    if fakta_ids:
        ui.result_luka_card(nama, res["conf"], second_text, conf_label="Keyakinan gabungan foto + kronologi")
    else:
        ui.result_luka_card(nama, res["conf"], second_text)
    _panduan_fakta(guidance, fakta_ids)
    if g:
        _tampil_panduan(g, fakta_ids=fakta_ids)
    else:
        u = guidance["umum"]
        ui.guidance_card("", u["judul"], u["langkah"])
    _kartu_spesialis(res["label"], ruam=False)
    wa()
    ui.disclaimer_box(DISCLAIMER)
