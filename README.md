<div align="center">
  <img src="logo.png" alt="gemini-unwatermark logo" width="128" />
  <h1>gemini-unwatermark</h1>
  <p><strong>Single-file Python library to detect & remove Gemini image watermarks — fast, deterministic, zero bloat.</strong></p>

  <p>
    <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python" />
    <img src="https://img.shields.io/badge/Dependencies-Pillow%20only-4CAF50" alt="Dependencies" />
    <img src="https://img.shields.io/badge/Single--File-gemini__unwatermark.py-1E293B" alt="Single file" />
    <img src="https://img.shields.io/badge/License-CC%20BY--NC--SA%204.0-4F46E5" alt="License" />
  </p>
</div>

---

## Why `gemini-unwatermark`?

- **Drop-in single file** — Reference watermark alpha maps (`48×48` & `96×96`) are inlined inside `gemini_unwatermark.py`. No external assets, no model weights, no GPU.
- **Fast-first detection** — Checks standard Gemini watermark coordinates first, then falls back to coarse-to-fine correlation scanning inside the bottom-right `180×180` px corner.
- **Adaptive inverse alpha compositing** — Estimates the true alpha gain with outlier-resistant medians so stars straddling dark/light edges are removed cleanly without over-subtracting.
- **Safe by default** — Brightness-lift guards reject false positives; images without a clear watermark are returned **unchanged**.

---

## Install

Requires Python **3.10+** and **Pillow**:

```bash
pip install -r requirements.txt
# or
pip install Pillow
```

---

## Quick Start

### Remove watermark

```python
from pathlib import Path
from gemini_unwatermark import remove_gemini_watermark_bytes

raw = Path("input.png").read_bytes()
cleaned, out_mime = remove_gemini_watermark_bytes(raw, mime_type="image/png")

Path("output.png").write_bytes(cleaned)
print(out_mime)  # "image/png"
```

### Force output format

```python
cleaned, out_mime = remove_gemini_watermark_bytes(
    raw,
    mime_type="image/png",
    options={"format": "webp"},  # "png" | "jpeg" | "webp"
)
```

### Detect only (read-only)

```python
from pathlib import Path
from gemini_unwatermark import detect_gemini_watermark_sync

info = detect_gemini_watermark_sync(Path("input.png").read_bytes())
print(info)
```

---

## API Reference

### `remove_gemini_watermark_bytes(data, mime_type="image/png", options=None)`
Detects and removes the Gemini watermark from raw image bytes.
- **Alias:** `remove_watermark_sync`
- **Parameters:**
  - `data: bytes` — Raw encoded image bytes (`PNG`, `JPEG`, `WEBP`, etc.).
  - `mime_type: str = "image/png"` — Input MIME type (used as default output format).
  - `options: dict[str, Any] | None = None` — Optional `{"format": "png" | "jpeg" | "webp"}`.
- **Returns:** `tuple[bytes, str]` — `(output_bytes, output_mime_type)`.
- **Behavior:** If no watermark is detected, Pillow is unavailable, or processing fails, returns the original `(data, mime_type)` untouched.

### `detect_gemini_watermark_sync(data)`
Inspects raw image bytes without modifying them.
- **Parameters:**
  - `data: bytes` — Raw encoded image bytes.
- **Returns:** `dict[str, Any]`
  - When **matched**:
    ```python
    {
        "match_found": True,
        "score": 0.8732,     # Pearson correlation score
        "gain": 0.9415,      # Estimated alpha gain in [0.35, 1.0]
        "name": "wm-48",     # "wm-48" or "wm-96"
        "x": 944,            # Top-left X of watermark
        "y": 944,            # Top-left Y of watermark
        "size": 48,          # Watermark width & height in px
        "width": 1024,       # Image width in px
        "height": 1024,      # Image height in px
    }
    ```
  - When **not matched**:
    ```python
    {"match_found": False, "score": 0.1234, "width": 1024, "height": 1024}
    ```
  - When **invalid / Pillow missing**:
    ```python
    {"match_found": False, "score": 0.0}
    ```

### Low-level helpers
- `detect_watermark_config(w, h) -> dict[str, int]` — Default Gemini watermark size & margins for image dimensions.
- `calculate_watermark_position(w, h, cfg) -> dict[str, int]` — Computes `{x, y, width, height}` from config.
- `get_alpha_map(size) -> list[float]` — Returns cached `48×48` or `96×96` alpha map.
- `remove_watermark(img, alpha_map, pos, gain=1.0) -> PIL.Image.Image` — Applies inverse alpha removal directly on a Pillow `Image`.

---

## For AI Agents / Integration Notes

If you are integrating this module automatically:
1. Copy **`gemini_unwatermark.py`** directly into your project (no other project files required).
2. Ensure **`Pillow>=10.0.0`** is installed.
3. Prefer **`remove_gemini_watermark_bytes(data, mime_type)`** for byte pipelines (FastAPI, Flask, Discord/Telegram bots, scrapers, async workers).
4. Both primary functions are **synchronous** and **CPU-bound** — wrap in `asyncio.to_thread(...)` if calling inside an async event loop.
5. JPEG/WEBP outputs are saved at `quality=95`; PNG is lossless.
6. The detector only scans the bottom-right `180×180` px corner and supports `48×48` and `96×96` white Gemini star watermarks.

---

## Project Structure

```text
gemini-unwatermark/
├── gemini_unwatermark.py   # Self-contained library (stdlib + Pillow)
├── requirements.txt       # Pillow>=10.0.0
├── logo.png
├── README.md
└── LICENSE
```

---

## License

**CC BY-NC-SA 4.0** — see [LICENSE](LICENSE) for full terms.

- **Non-commercial use only**, unless written permission is granted by **Hmk8386**.
- You may modify and redistribute this project under a different name if you **credit `gemini-unwatermark` and `Hmk8386`** and **keep the original `LICENSE` file unchanged**.

---

<div align="center">
  Made by <strong>Hmk8386</strong>
</div>
