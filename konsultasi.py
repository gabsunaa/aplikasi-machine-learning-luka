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
