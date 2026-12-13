"""Logika inti: validasi foto, praproses, prediksi. Tidak bergantung pada Streamlit."""
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

try:
    from ai_edge_litert.interpreter import Interpreter
except ImportError:
    try:
        from tflite_runtime.interpreter import Interpreter
    except ImportError:
        from tensorflow.lite.python.interpreter import Interpreter

# Batas validasi foto (bisa disesuaikan).
MAX_BYTES = 10 * 1024 * 1024   # 10 MB
MIN_SIDE = 160                 # piksel, sisi terpendek
BLUR_MIN = 10.0                # varians Laplacian pada gambar 256 px; di bawah ini dianggap buram
DARK_MAX = 40                  # rata-rata kecerahan (0-255) di bawah ini = terlalu gelap
BRIGHT_MIN = 235               # di atas ini = terlalu terang


class ImageProblem(Exception):
    """Foto tidak bisa dipakai; pesan ditampilkan ke pengguna."""


def open_image(data: bytes) -> Image.Image:
    if not data:
        raise ImageProblem("Tidak ada foto yang diterima.")
    if len(data) > MAX_BYTES:
        raise ImageProblem("Ukuran file terlalu besar (maksimum 10 MB). Coba foto ulang.")
    try:
        im = Image.open(io.BytesIO(data))
        fmt = im.format
        im.load()
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError):
        raise ImageProblem("File tidak bisa dibaca sebagai gambar. Gunakan foto JPG atau PNG "
                           "(foto HEIC dari iPhone: ubah dulu ke JPG).")
    if fmt not in {"JPEG", "PNG", "WEBP"}:
        raise ImageProblem("Format gambar tidak didukung. Gunakan JPG atau PNG.")
    return ImageOps.exif_transpose(im).convert("RGB")


def check_quality(im: Image.Image) -> list:
    """Kembalikan daftar masalah (kosong = foto layak)."""
    w, h = im.size
    if min(w, h) < MIN_SIDE:
        return [f"Foto terlalu kecil ({w}x{h} piksel). Dekatkan kamera atau pakai resolusi lebih tinggi."]
    small = im.copy()
    small.thumbnail((256, 256))
    g = np.asarray(small.convert("L"), dtype=np.float32)
    lap = -4 * g[1:-1, 1:-1] + g[:-2, 1:-1] + g[2:, 1:-1] + g[1:-1, :-2] + g[1:-1, 2:]
    mean = float(g.mean())
    problems = []
    if mean < DARK_MAX:
        problems.append("Foto terlalu gelap. Cari tempat yang lebih terang.")
    elif mean > BRIGHT_MIN:
        problems.append("Foto terlalu terang atau silau. Hindari cahaya langsung ke kamera.")
    elif float(lap.var()) < BLUR_MIN:
        problems.append("Foto buram. Tahan kamera stabil dan tunggu fokus sebelum memotret.")
    return problems


def preprocess(im: Image.Image, cfg: dict) -> np.ndarray:
    """Harus sama persis dengan praproses di notebook pelatihan (lihat config.json)."""
    size = int(cfg["praproses"]["ukuran"])
    eq = cfg["praproses"].get("resolusi_samakan")
    im = ImageOps.fit(im, (size, size), Image.BICUBIC, centering=(0.5, 0.5))
    if eq:
        im = im.resize((int(eq), int(eq)), Image.LANCZOS).resize((size, size), Image.BICUBIC)
    return np.asarray(im, dtype=np.float32)[None, ...]


class Model:
    def __init__(self, folder, tflite="model_luka.tflite", labels="labels.json", config="config.json"):
        folder = Path(folder)
        need = [tflite, labels, config]
        missing = [n for n in need if not (folder / n).exists()]
        if missing:
            raise FileNotFoundError(", ".join(missing))
        self.labels = json.loads((folder / labels).read_text(encoding="utf-8"))
        self.cfg = json.loads((folder / config).read_text(encoding="utf-8"))
        self.threshold = float(self.cfg.get("ambang_keyakinan", 0.7))
        self.interp = Interpreter(model_path=str(folder / tflite))
        self.interp.allocate_tensors()
        self._in = self.interp.get_input_details()[0]
        self._out = self.interp.get_output_details()[0]
        if int(self._out["shape"][-1]) != len(self.labels):
            raise ValueError("Jumlah kelas di model dan labels tidak sama. "
                             "Pastikan ketiga file berasal dari satu kali pelatihan.")

    def predict(self, im: Image.Image) -> np.ndarray:
        x = preprocess(im, self.cfg).astype(self._in["dtype"])
        self.interp.set_tensor(self._in["index"], x)
        self.interp.invoke()
        return self.interp.get_tensor(self._out["index"])[0].astype(np.float64)


def decide(probs: np.ndarray, labels: list, threshold: float, k: int = 2) -> dict:
    order = np.argsort(probs)[::-1]
    top = [(labels[i], float(probs[i])) for i in order[:k]]
    return {"label": top[0][0], "conf": top[0][1], "top": top, "yakin": top[0][1] >= threshold}
