"""Tautan konsultasi WhatsApp. Tidak bergantung pada Streamlit.

Aplikasi TIDAK mengirim apa pun sendiri: hanya membuat tautan wa.me berisi pesan yang sudah terisi.
Pengguna melihat, boleh mengubahnya, lalu menekan kirim sendiri di WhatsApp. Foto tidak ikut terkirim.
"""
import json
from pathlib import Path
from urllib.parse import quote

MAKS_TEKS = 500


def muat_pengaturan(path) -> dict:
    p = Path(path)
    if not p.exists():
        return {}
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def normalisasi_nomor(nomor: str) -> str:
    """'0812-3456-7890' / '+62 812 ...' -> '628123456789'. Kosong bila tidak valid."""
    d = "".join(c for c in str(nomor or "") if c.isdigit())
    if d.startswith("0"):
        d = "62" + d[1:]
    elif d.startswith("8"):
        d = "62" + d
    return d if d.startswith("62") and 10 <= len(d) <= 15 else ""


def buat_pesan(nama_dokter: str, modul: str, hasil: str, lainnya: str, teks: str, pilihan: list) -> str:
    baris = [
        f"Halo {nama_dokter}, saya memakai aplikasi Kenali Luka (prototipe) dan ingin berkonsultasi.",
        f"Pemeriksaan: {modul}",
        f"Perkiraan aplikasi: {hasil}" + (f" (kemungkinan lain: {lainnya})" if lainnya else ""),
    ]
    if pilihan:
        baris.append("Yang saya alami: " + "; ".join(pilihan))
    if (teks or "").strip():
        baris.append("Kronologi: " + teks.strip()[:MAKS_TEKS])
    baris.append("Foto akan saya kirim terpisah. Mohon arahannya. Terima kasih.")
    return "\n".join(baris)


def buat_url(nomor: str, pesan: str) -> str:
    n = normalisasi_nomor(nomor)
    return f"https://wa.me/{n}?text={quote(pesan)}" if n else ""


SPESIALIS_LUKA = {
    "Abrasions": {
        "spesialis": "Dokter Spesialis Bedah Umum (Sp.B)",
        "alternatif": "Dokter Umum (Puskesmas / Klinik) untuk luka lecet ringan",
        "alasan": "Untuk pembersihan luka secara steril bila ada kotoran membandel, pencegahan infeksi, dan penilaian kebutuhan vaksin tetanus.",
        "cari": "Dokter Spesialis Bedah Umum terdekat",
    },
    "Bruises": {
        "spesialis": "Dokter Spesialis Ortopedi & Traumatologi (Sp.OT)",
        "alternatif": "Dokter Umum, atau Sp.PD bila sering memar tanpa benturan jelas",
        "alasan": "Untuk memastikan tidak ada cedera jaringan dalam, keseleo berat, atau patah tulang tersembunyi di bawah area memar.",
        "cari": "Dokter Spesialis Ortopedi terdekat",
    },
    "Burns": {
        "spesialis": "Dokter Spesialis Bedah Plastik Rekonstruksi & Estetik (Sp.B.P.R.E.)",
        "alternatif": "Dokter Spesialis Bedah Umum (Sp.B) atau IGD bila luka bakar luas",
        "alasan": "Untuk menilai derajat kedalaman luka bakar, perawatan balutan khusus, pencegahan infeksi, serta meminimalkan bekas luka.",
        "cari": "Dokter Spesialis Bedah Plastik terdekat",
    },
    "Cut+Laceration": {
        "spesialis": "Dokter Spesialis Bedah Umum (Sp.B)",
        "alternatif": "Sp.B.P.R.E. bila luka di wajah/area sensitif, atau IGD bila perlu jahitan segera",
        "alasan": "Untuk menilai kebutuhan jahitan, memeriksa kemungkinan cedera otot/saraf/tendon, serta pencegahan infeksi dan tetanus.",
        "cari": "Dokter Spesialis Bedah Umum terdekat",
    },
    "Cut": {
        "spesialis": "Dokter Spesialis Bedah Umum (Sp.B)",
        "alternatif": "Dokter Umum / IGD bila luka dalam atau perlu penjahitan",
        "alasan": "Untuk evaluasi kedalaman luka sayat, penutupan luka yang tepat, serta pencegahan infeksi dan tetanus.",
        "cari": "Dokter Spesialis Bedah Umum terdekat",
    },
    "Laceration": {
        "spesialis": "Dokter Spesialis Bedah Umum (Sp.B)",
        "alternatif": "Sp.B.P.R.E. bila di wajah, atau IGD bila perdarahan sulit berhenti",
        "alasan": "Luka robek bertepi tidak rata sering membutuhkan pembersihan jaringan dan penjahitan agar sembuh optimal.",
        "cari": "Dokter Spesialis Bedah Umum terdekat",
    },
    "Diabetic Wounds": {
        "spesialis": "Dokter Spesialis Penyakit Dalam (Sp.PD) & Bedah Umum / Vaskular (Sp.B)",
        "alternatif": "Klinik Perawatan Luka Diabetes di rumah sakit",
        "alasan": "Luka diabetes membutuhkan perawatan luka khusus sekaligus pengaturan gula darah dan evaluasi aliran darah kaki agar tidak meluas.",
        "cari": "Dokter Spesialis Penyakit Dalam perawatan luka diabetes terdekat",
    },
    "Pressure Wounds": {
        "spesialis": "Dokter Spesialis Bedah Umum (Sp.B) atau Bedah Plastik (Sp.B.P.R.E.)",
        "alternatif": "Dokter Spesialis Rehabilitasi Medik (Sp.KFR) untuk pencegahan kekambuhan",
        "alasan": "Untuk menentukan stadium luka tekan, membersihkan jaringan mati secara aman, dan memilih balutan luka yang sesuai.",
        "cari": "Dokter Spesialis Bedah Umum perawatan luka terdekat",
    },
    "Venous Wounds": {
        "spesialis": "Dokter Spesialis Bedah Toraks, Kardiak & Vaskular (Sp.BTKV / Sp.B.Subsp.BVE)",
        "alternatif": "Dokter Spesialis Dermatologi, Venereologi & Estetika (Sp.D.V.E.)",
        "alasan": "Luka vena berkaitan dengan gangguan aliran balik pembuluh darah tungkai sehingga perlu evaluasi vaskular dan terapi kompresi yang aman.",
        "cari": "Dokter Spesialis Bedah Vaskular terdekat",
    },
    "Bukan_luka": {
        "spesialis": "Dokter Spesialis Dermatologi, Venereologi & Estetika (Sp.D.V.E. / Sp.KK)",
        "alternatif": "Dokter Umum di Puskesmas / Klinik, atau coba modul Ruam / kelainan kulit di atas",
        "alasan": "Foto tidak dikenali sebagai luka cedera dan lebih mengarah pada kelainan kulit/ruam; pemeriksaan langsung dokter spesialis kulit membantu menentukan penyebab dan obat yang tepat.",
        "cari": "Dokter Spesialis Kulit dan Kelamin terdekat",
    },
}

SPESIALIS_RUAM_KHUSUS = {
    "Herpes Zoster": {
        "spesialis": "Dokter Spesialis Dermatologi, Venereologi & Estetika (Sp.D.V.E. / Sp.KK)",
        "alternatif": "Dokter Spesialis Mata (Sp.M) bila ruam di sekitar mata, atau Sp.N bila nyeri saraf berat",
        "alasan": "Antivirus paling efektif bila diberikan sedini mungkin (idealnya dalam 72 jam sejak ruam muncul) dan untuk mencegah nyeri saraf berkepanjangan.",
        "cari": "Dokter Spesialis Kulit dan Kelamin terdekat",
    },
    "Pigmented purpuric eruption": {
        "spesialis": "Dokter Spesialis Dermatologi, Venereologi & Estetika (Sp.D.V.E. / Sp.KK)",
        "alternatif": "Dokter Spesialis Penyakit Dalam (Sp.PD) bila disertai memar luas atau keluhan sistemik",
        "alasan": "Untuk memastikan diagnosis bercak pembuluh darah kulit dan menyingkirkan gangguan pembekuan darah atau pembuluh darah lain.",
        "cari": "Dokter Spesialis Kulit dan Kelamin terdekat",
    },
    "Urticaria": {
        "spesialis": "Dokter Spesialis Dermatologi, Venereologi & Estetika (Sp.D.V.E. / Sp.KK)",
        "alternatif": "Sp.PD-KAI (Alergi & Imunologi) bila biduran sering kambuh atau kronis",
        "alasan": "Untuk mencari pemicu alergi/non-alergi secara tepat dan menentukan terapi antihistamin yang aman.",
        "cari": "Dokter Spesialis Kulit dan Kelamin terdekat",
    },
}

_DEFAULT_LUKA = {
    "spesialis": "Dokter Spesialis Bedah Umum (Sp.B)",
    "alternatif": "Dokter Umum di Puskesmas atau Klinik terdekat",
    "alasan": "Untuk pemeriksaan langsung kondisi luka, perawatan steril, dan penanganan medis yang sesuai.",
    "cari": "Dokter Spesialis Bedah Umum terdekat",
}

_DEFAULT_RUAM = {
    "spesialis": "Dokter Spesialis Dermatologi, Venereologi & Estetika (Sp.D.V.E. / Sp.KK)",
    "alternatif": "Dokter Umum untuk pemeriksaan awal bila spesialis kulit belum tersedia",
    "alasan": "Banyak kelainan kulit tampak serupa dari foto; pemeriksaan langsung oleh dokter spesialis kulit diperlukan untuk diagnosis pasti dan resep obat yang tepat.",
    "cari": "Dokter Spesialis Kulit dan Kelamin terdekat",
}


def rekomendasi_spesialis(label: str, ruam: bool = False) -> dict:
    """Kembalikan rekomendasi dokter spesialis sesuai kelas yang terdeteksi."""
    if ruam:
        return dict(SPESIALIS_RUAM_KHUSUS.get(label, _DEFAULT_RUAM))
    return dict(SPESIALIS_LUKA.get(label, _DEFAULT_LUKA))


def buat_url_maps(kata_kunci: str) -> str:
    q = (kata_kunci or "Dokter Spesialis terdekat").strip()
    return f"https://www.google.com/maps/search/?api=1&query={quote(q)}"
