# Pembaruan v2: langkah Kronologi, panduan per jenis luka, tombol WhatsApp

## Berkas baru / berubah
| Berkas | Status | Isi |
|---|---|---|
| `kronologi.py` | baru | Membaca kata kunci kronologi (dengan negasi), menggabungkan dengan peluang foto |
| `konsultasi.py` | baru | Membuat tautan WhatsApp (wa.me) berisi pesan terisi otomatis |
| `kronologi_rules.json` | baru | Kata kunci, bobot per kelas, tanda bahaya teks, peringatan rujukan (DRAF) |
| `pengaturan.json` | baru | Nomor WhatsApp dokter (kosong = kartu WhatsApp disembunyikan) |
| `build_rules.py`, `build_guidance.py` | baru | Pembuat JSON bobot dan panduan (opsional, untuk mengubah isi dengan mudah) |
| `bobot_kronologi_untuk_dokter.csv` | baru | Semua bobot dalam satu tabel untuk ditinjau dr. Ridhoi |
| `guidance.json` | diganti | Panduan luka per jenis (langkah, jangan, rujuk, perjalanan, varian sayat/robek) |
| `flow.py`, `ui.py`, `app.py` | diganti | Langkah 3 Kronologi, kartu hasil, WhatsApp. Gaya tampilan dipertahankan |
| `requirements.txt` | diganti | Streamlit >= 1.50 |

TIDAK berubah: `logic.py`, `guidance_ruam.json`, folder `model/` (model foto tidak disentuh).

## Cara kerja singkat
1. Foto + tanda bahaya (tetap seperti sebelumnya). Jawaban "Ya" tetap langsung ke kartu darurat.
2. Kronologi opsional: pilihan cepat + teks bebas. Boleh dilewati.
3. Peluang foto dikali pengali dari fakta yang terbaca di kronologi, lalu dinormalkan. Tanpa kronologi, hasil = foto saja.
4. Kronologi hanya bisa MENAIKKAN kewaspadaan: kata bahaya di teks (sesak, pingsan, darah tidak berhenti, dst.) memunculkan kartu darurat; kronologi tidak bisa menurunkan tingkat bahaya.
5. Jika foto hampir tidak mendukung kelas teratas hasil gabungan (peluang foto < 10%), aplikasi menampilkan "Foto dan kronologi tidak sejalan" dan tidak memberi satu jawaban.

## Mengaktifkan tombol WhatsApp
Isi `pengaturan.json`:
```json
{"whatsapp": {"nomor": "0812xxxxxxxx", "nama": "dr. Ahmad Ridhoi", "tampil_bila": "yakin"}}
```
`tampil_bila`: `"yakin"` (hanya bila hasil cukup yakin) atau `"selalu"`. Pastikan dokter setuju dan tahu jam layanannya. Foto tidak ikut terkirim otomatis.

## Mengubah bobot
Ubah angka di `build_rules.py` lalu jalankan `python build_rules.py` (membuat ulang JSON dan CSV). Pengali > 1 menguatkan kelas, < 1 melemahkan.

## Catatan penting
- Bobot dan kata kunci adalah DRAF yang disusun dari dokumen dokter, belum dilatih dari data kronologi nyata dan belum divalidasi. `tervalidasi` tetap `false` sampai dokter menyetujui.
- Panduan hanya pertolongan pertama (tanpa nama obat atau dosis).
