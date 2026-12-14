"""Kronologi -> bukti penunjang bagi hasil foto. Tidak bergantung pada Streamlit.

Cara kerja (tanpa pelatihan teks, karena belum ada data kronologi berlabel):
  1. Teks bebas dicari kata kuncinya (dengan penanganan negasi: "tidak demam" tidak dihitung demam).
  2. Pilihan cepat yang dicentang pengguna ditambahkan.
  3. Setiap fakta punya PENGALI per kelas (mis. "tersiram air panas": Luka bakar x6). Pengali dan
     kata kunci ada di kronologi_rules.json supaya dokter bisa membaca dan mengoreksinya.
  4. Peluang foto dikali pengali lalu dinormalkan. Model gambar TIDAK diubah.

Prinsip keselamatan: kronologi hanya boleh MENAIKKAN kewaspadaan (peringatan, rujukan, layar darurat);
tidak pernah menurunkannya, dan tidak pernah mengalahkan tanda bahaya yang dijawab pengguna.
"""
import json
import re
from pathlib import Path

import numpy as np

# Kelas gabungan di model -> nama kelas di tabel aturan (diambil pengali terbesar).
ALIAS = {"Dermatitis (eksim/kontak)": ["Eczema", "Allergic Contact Dermatitis"]}

NEGASI_BAWAAN = ["tidak", "tak", "bukan", "tanpa", "belum", "gak", "ga", "nggak", "enggak", "ndak"]
PUTUS_NEGASI = {"tapi", "tetapi", "namun", "melainkan", "sedangkan", "lalu", "kemudian", "cuma", "hanya"}
JENDELA_NEGASI = 3

PARAM_BAWAAN = {"batas_konflik": 0.10, "pengali_maks": 12.0, "pengali_min": 0.08}


def load_rules(path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def normalisasi(teks: str) -> str:
    t = (teks or "").lower()
    t = re.sub(r"[^\w\s]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def _pola(kata: str):
    """'*siram*' cocok untuk tersiram/disiram/menyiram; tanpa bintang = kata utuh atau frasa utuh."""
    awal, akhir = kata.startswith("*"), kata.endswith("*")
    inti = normalisasi(kata.strip("*"))
    isi = r"\s+".join(re.escape(p) for p in inti.split())
    return re.compile((r"\w*" if awal else r"\b") + isi + (r"\w*" if akhir else r"\b"))


def _ternegasi(teks: str, mulai: int, negasi) -> bool:
    kata = teks[:mulai].split()[-JENDELA_NEGASI:]
    for w in reversed(kata):
        if w in PUTUS_NEGASI:
            return False
        if w in negasi:
            return True
    return False


def _cari(teks: str, kata_kunci, negasi):
    """Frasa cocok pertama yang tidak dinegasikan, atau None."""
    for kk in kata_kunci:
        for m in _pola(kk).finditer(teks):
            if not _ternegasi(teks, m.start(), negasi):
                return m.group(0)
    return None


def deteksi(teks: str, rules_modul: dict, negasi=NEGASI_BAWAAN) -> dict:
    """{fakta_id: frasa pemicu} dari teks bebas."""
    t = normalisasi(teks)
    if not t:
        return {}
    hasil = {}
    for fid, f in rules_modul["fakta"].items():
        frasa = _cari(t, f.get("kata_kunci", []), negasi)
        if frasa:
            hasil[fid] = frasa
    return hasil


def cek_darurat(teks: str, rules: dict, modul_key: str) -> list:
    """Daftar tanda bahaya yang tertulis di kronologi. Butir 'semua' = semua kelompok kata harus muncul."""
    t = normalisasi(teks)
    if not t:
        return []
    negasi = rules.get("negasi", NEGASI_BAWAAN)
    daftar = list(rules.get("darurat", [])) + list(rules.get(modul_key, {}).get("darurat", []))
    keluar = []
    for d in daftar:
        kelompok = d.get("semua") or [d["kata_kunci"]]
        frasa = []
        for kel in kelompok:
            hit = _cari(t, kel, negasi)
            if not hit:
                break
            frasa.append(hit)
        else:
            keluar.append({"id": d["id"], "pesan": d["pesan"], "frasa": frasa})
    return keluar


def kumpulkan_fakta(teks: str, pilihan: list, rules_modul: dict, negasi=NEGASI_BAWAAN, tambahan_ai=()) -> dict:
    """Gabungkan fakta dari teks dan pilihan cepat. {fakta_id: 'tertulis ...' / 'dipilih'}.

    Kelompok bertipe 'single' (mis. lama keluhan) hanya boleh satu fakta: pilihan pengguna menang,
    jika tidak ada pilihan diambil yang terakhir (terpanjang) dari teks.
    """
    fakta = {fid: f'tertulis "{frasa}"' for fid, frasa in deteksi(teks, rules_modul, negasi).items()}
    for fid in tambahan_ai or []:
        if fid in rules_modul["fakta"] and fid not in fakta:
            fakta[fid] = "dibaca AI"
    for fid in pilihan or []:
        if fid in rules_modul["fakta"]:
            fakta[fid] = "dipilih"
    for kel in rules_modul.get("kelompok", []):
        if kel.get("tipe") != "single":
            continue
        ada = [f for f in kel["fakta"] if f in fakta]
        if len(ada) > 1:
            dipilih = [f for f in ada if fakta[f] == "dipilih"]
            ai = [f for f in ada if fakta[f] == "dibaca AI"]
            simpan = dipilih[-1] if dipilih else (ada[-1] if len(ai) == len(ada) or not ai else [f for f in ada if f not in ai][-1])
            for f in ada:
                if f != simpan:
                    del fakta[f]
    return fakta


def darurat_fakta(fakta_ids, rules_modul: dict) -> list:
    """Pilihan cepat yang sendirinya sudah berarti darurat (mis. luka akibat listrik)."""
    ada = set(fakta_ids)
    return [d for d in rules_modul.get("darurat_fakta", []) if any(f in ada for f in d["fakta"])]


def _bukti_kelas(fdef: dict, label: str):
    b = fdef.get("bukti", {})
    nilai = [b[n] for n in ALIAS.get(label, []) + [label] if n in b]
    return max(nilai) if nilai else None


def gabung(probs, labels, fakta_ids, rules_modul: dict, param=None):
    """Kembalikan (peluang gabungan, pengali per kelas, alasan per kelas, konflik).

    konflik=True bila kelas teratas setelah digabung hampir tidak didukung foto
    (peluang foto < batas_konflik): foto dan kronologi tidak sejalan.
    """
    p = {**PARAM_BAWAAN, **(param or {})}
    probs = np.asarray(probs, dtype=np.float64)
    pengali = np.ones(len(labels))
    alasan = {lab: [] for lab in labels}
    for i, lab in enumerate(labels):
        for fid in fakta_ids:
            v = _bukti_kelas(rules_modul["fakta"][fid], lab)
            if v is None:
                continue
            pengali[i] *= v
            alasan[lab].append((rules_modul["fakta"][fid]["label"], float(v)))
        pengali[i] = min(max(pengali[i], p["pengali_min"]), p["pengali_maks"])
    gab = probs * pengali
    s = gab.sum()
    gab = gab / s if s > 0 else probs
    atas = int(np.argmax(gab))
    konflik = bool(len(fakta_ids)) and probs[atas] < p["batas_konflik"]
    return gab, pengali, alasan, konflik


def _kelas_cocok(label: str, daftar) -> bool:
    return any(k == label or k in ALIAS.get(label, []) for k in daftar)


def peringatan(fakta_ids, label_atas: str, rules_modul: dict) -> list:
    """Pesan rujukan tambahan (tingkat 'rujuk') yang berlaku untuk fakta + kelas teratas."""
    ada = set(fakta_ids)
    keluar = []
    for p in rules_modul.get("peringatan", []):
        if not all(f in ada for f in p.get("jika_semua", [])):
            continue
        if p.get("jika_salah_satu") and not any(f in ada for f in p["jika_salah_satu"]):
            continue
        if p.get("kelas") and not _kelas_cocok(label_atas, p["kelas"]):
            continue
        keluar.append(p["pesan"])
    return keluar


def label_fakta(fakta_ids, rules_modul: dict) -> list:
    return [rules_modul["fakta"][f]["label"] for f in fakta_ids if f in rules_modul["fakta"]]
