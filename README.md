# Pertolongan Pertama: Luka dan Ruam (demo Streamlit)

Dua modul dalam satu aplikasi. Pengguna memilih di bagian atas.

| Modul | Hasil | Berkas model |
|---|---|---|
| Luka cedera | satu jenis luka + langkah pertolongan pertama | `model_luka.tflite`, `labels.json`, `config.json` |
| Ruam / kelainan kulit | tiga **kemungkinan** teratas + kapan ke dokter (bukan diagnosis) | `model_ruam.tflite`, `labels_ruam.json`, `config_ruam.json` |

Alur kedua modul: foto -> foto valid? -> tanda bahaya? -> model -> keyakinan cukup? -> hasil. Jawaban "ya" pada tanda bahaya
mengalahkan model dan langsung mengarahkan ke IGD. Jika modul Luka menjawab `Bukan_luka`, ada tombol untuk pindah ke modul Ruam.

## Menjalankan di VS Code
1. Salin **keenam** berkas model (hasil dua pelatihan Colab) ke folder `model/`. Nama berkas sengaja berbeda supaya tidak tertukar.
   Satu modul boleh belum ada; modul itu akan menampilkan petunjuk dan modul lain tetap jalan.
2. Buat lingkungan dan pasang pustaka (Python 3.10-3.12 disarankan):
   ```
   python -m venv .venv
   .venv\Scripts\activate        # Windows  (Mac/Linux: source .venv/bin/activate)
   pip install -r requirements.txt
   ```
3. Jalankan: `streamlit run app.py` (membuka browser di http://localhost:8501).
4. Untuk mencoba dari ponsel di jaringan Wi-Fi yang sama, buka alamat "Network URL" yang tampil di terminal. Kamera di ponsel biasanya butuh HTTPS; jika tidak muncul, pakai "Unggah foto" atau deploy ke Streamlit Community Cloud / Hugging Face Spaces (HTTPS otomatis).

## Berkas
- `app.py` tampilan, pemilihan modul, input foto; `flow.py` alur sesuai flowchart; `logic.py` validasi, praproses, prediksi.
- `guidance.json` (luka) dan `guidance_ruam.json` (ruam): pertanyaan tanda bahaya dan teks panduan. **Keduanya draf**; minta dokter meninjau,
  lalu ubah `"tervalidasi"` menjadi `true` (banner peringatan di sidebar hilang).
- File `config*.json` (dari Colab) berisi ambang keyakinan dan cara praproses; `logic.preprocess` membacanya, jadi tidak perlu diubah manual.
- Nama kelas di `labels*.json` harus punya entri di `kelas` pada berkas panduan modulnya (kelas tanpa entri memakai panduan umum).
  Jika di Colab modul ruam `MERGE_DERMATITIS = False`, kelas `Eczema` dan `Allergic Contact Dermatitis` terpisah; teks keduanya sudah tersedia.

## Yang bisa disetel
- Ambang keyakinan: `ambang_keyakinan` di `config*.json` masing-masing modul.
- Kriteria foto: konstanta `MIN_SIDE`, `BLUR_MIN`, `DARK_MAX`, `BRIGHT_MIN` di `logic.py`. Jika foto ponsel yang wajar sering ditolak sebagai buram, turunkan `BLUR_MIN`.

## Batasan
Alat bantu, bukan diagnosis. Model hanya mengenali kelas yang dilatih; foto di luar itu tetap dipaksa masuk satu kelas, jadi ambang
keyakinan, tampilan top-3 untuk ruam, dan pertanyaan tanda bahaya adalah pengamannya. Modul ruam hanya mengenali 10 kondisi dari SCIN.
