# Kenali Luka: Pertolongan Pertama (demo Streamlit)

Alur: foto -> foto valid? -> tanda bahaya? -> model -> keyakinan cukup? -> hasil dan panduan.

## Menjalankan di VS Code
1. Salin `model_luka.tflite`, `labels.json`, `config.json` (hasil Colab, satu kali pelatihan yang sama) ke folder `model/`.
2. Buat lingkungan dan pasang pustaka (Python 3.10-3.12 disarankan):
   ```
   python -m venv .venv
   .venv\Scripts\activate        # Windows  (Mac/Linux: source .venv/bin/activate)
   pip install -r requirements.txt
   ```
3. Jalankan: `streamlit run app.py` (membuka browser di http://localhost:8501).
4. Untuk mencoba dari ponsel di jaringan Wi-Fi yang sama, buka alamat "Network URL" yang tampil di terminal. Kamera di ponsel biasanya butuh HTTPS; jika tidak muncul, pakai "Unggah foto" atau deploy ke Streamlit Community Cloud / Hugging Face Spaces (HTTPS otomatis).

## File
- `app.py` tampilan dan input foto; `flow.py` alur sesuai flowchart; `logic.py` validasi, praproses, prediksi.
- `guidance.json` pertanyaan tanda bahaya dan teks panduan. **Ini draf**; minta dokter meninjau, lalu ubah `"tervalidasi"` menjadi `true` (banner peringatan di sidebar hilang).
- `config.json` (dari Colab) berisi ambang keyakinan dan cara praproses; `logic.preprocess` membacanya, jadi tidak perlu diubah manual.

## Yang bisa disetel
- Ambang keyakinan: `ambang_keyakinan` di `model/config.json`.
- Kriteria foto: konstanta `MIN_SIDE`, `BLUR_MIN`, `DARK_MAX`, `BRIGHT_MIN` di `logic.py`. Jika foto ponsel yang wajar sering ditolak sebagai buram, turunkan `BLUR_MIN`.

## Batasan
Alat bantu, bukan diagnosis. Foto yang bukan luka tetap dipaksa masuk satu kelas oleh model; ambang keyakinan dan pertanyaan tanda bahaya adalah pengamannya.
