<div align="center">
  <img src="assets/logo.png" alt="gemini-unwatermark — Gemini Watermark Remover logo" width="128" />
  <h1>gemini-unwatermark</h1>
  <p><strong>Fast, lossless Gemini watermark remover — single-file Python library &amp; CLI.</strong></p>
  <p>Detect and remove Google Gemini &amp; Imagen visible star watermarks using exact inverse alpha compositing. Zero AI, zero GPU, zero external assets.</p>

  <p>
    <a href="https://github.com/hmk8386/gemini-unwatermark/actions/workflows/ci.yml"><img src="https://github.com/hmk8386/gemini-unwatermark/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
    <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python 3.10+" />
    <img src="https://img.shields.io/badge/Dependencies-Pillow%20only-4CAF50" alt="Pillow only" />
    <img src="https://img.shields.io/badge/Single--File-gemini__unwatermark.py-1E293B" alt="Single file" />
    <img src="https://img.shields.io/badge/License-CC%20BY--NC--SA%204.0-4F46E5" alt="License CC BY-NC-SA 4.0" />
  </p>

  <p>
    <a href="#installation">Install</a> ·
    <a href="#cli-usage">CLI Usage</a> ·
    <a href="#python-api">Python API</a> ·
    <a href="#how-it-works">How It Works</a> ·
    <a href="#faq">FAQ</a>
  </p>
</div>

---

## Demo (Before / After)

| Before | After |
| :---: | :---: |
| <img src="assets/before_clean.png" alt="Before removing Gemini watermark" width="420" /> | <img src="assets/after_clean.png" alt="After removing Gemini watermark" width="420" /> |

---

## Why `gemini-unwatermark`?

Most Gemini watermark removers rely on blurry AI inpainting, heavy C++/ONNX builds, or browser extensions. **`gemini-unwatermark`** takes the mathematically exact approach in a single, portable Python file:

- **Lightweight & low resource usage** — Uses modest CPU and RAM with no heavy ML runtimes, no model weights, and no GPU required. Only **Pillow** is needed.

- **Exact reverse alpha blending** — Recovers original pixels mathematically instead of hallucinating them with AI inpainting.
- **Single-file, zero bloat** — Both `48×48` and `96×96` reference alpha maps are embedded directly in [`gemini_unwatermark.py`](gemini_unwatermark.py). Only **Pillow** is required.
- **Built-in CLI & batch mode** — Process a single image, an entire folder recursively, or output JSON detection reports for automation and CI.
- **Fast-first detection** — Checks standard Gemini watermark coordinates first, then falls back to coarse-to-fine Pearson correlation scanning inside the bottom-right `180×180` px corner.
- **Adaptive alpha gain** — Uses outlier-resistant medians so watermarks straddling dark/light edges are removed cleanly without over-subtracting.
- **Safe by default** — Brightness-lift guards reject false positives. Clean images without a clear watermark are returned **completely unchanged**.
- **Privacy first** — Runs 100% locally and offline. Your images never leave your machine.

---

## Installation

Requires **Python 3.10+**.

### From GitHub (Library + CLI)

```bash
pip install git+https://github.com/hmk8386/gemini-unwatermark.git
```

### Local editable install

```bash
git clone https://github.com/hmk8386/gemini-unwatermark.git
cd gemini-unwatermark
pip install -e .
```

### Zero-install drop-in

Copy [`gemini_unwatermark.py`](gemini_unwatermark.py) into your project and install Pillow:

```bash
pip install Pillow
```

---

## CLI Usage

After installing, use the `gemini-unwatermark` command (or `python gemini_unwatermark.py`):

### Remove watermark from a single image

```bash
gemini-unwatermark input.png
# -> creates input_clean.png

gemini-unwatermark input.png -o output.png
```

### Batch process a directory

```bash
# Process all images in ./photos -> ./cleaned
gemini-unwatermark ./photos -o ./cleaned

# Recursively process subfolders
gemini-unwatermark ./photos -r -o ./cleaned
```

### Overwrite in place or force format

```bash
gemini-unwatermark photo.png --in-place
gemini-unwatermark photo.png -f webp -o photo.webp
```

### Detect only (read-only)

```bash
gemini-unwatermark photo.png --detect
gemini-unwatermark photo.png --detect --json
```

### All CLI options

| Option | Description |
| --- | --- |
| `inputs` | One or more image files or directories |
| `-o, --output PATH` | Output file path (single input) or directory (batch) |
| `--in-place` | Overwrite input files in place |
| `-r, --recursive` | Recursively scan directories for images |
| `-f, --format {png,jpeg,webp}` | Force output image format |
| `--detect` | Detect watermark only without modifying images |
| `--json` | Output detection results as JSON (use with `--detect`) |
| `-v, --verbose` | Enable detailed detection/timing logs |
| `-q, --quiet` | Suppress non-error output |
| `--version` | Show version number and exit |

---

## Python API

### Remove watermark from bytes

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

### Detect watermark (read-only)

```python
from pathlib import Path
from gemini_unwatermark import detect_gemini_watermark_sync

info = detect_gemini_watermark_sync(Path("input.png").read_bytes())
print(info)
```

Example output when matched:

```python
{
    "match_found": True,
    "score": 0.8732,     # Pearson correlation score
    "gain": 0.9415,      # Estimated alpha gain in [0.35, 1.0]
    "name": "wm-48",     # "wm-48" or "wm-96"
    "x": 944,            # Top-left X coordinate
    "y": 944,            # Top-left Y coordinate
    "size": 48,          # Watermark width & height in px
    "width": 1024,       # Image width in px
    "height": 1024,      # Image height in px
}
```

### Low-level helpers

- `remove_watermark_sync` — Alias for `remove_gemini_watermark_bytes(data, mime_type="image/png", options=None)`.
- `detect_watermark_config(w, h) -> dict[str, int]` — Default Gemini watermark size & margins for image dimensions.
- `calculate_watermark_position(w, h, cfg) -> dict[str, int]` — Computes `{x, y, width, height}` from config.
- `get_alpha_map(size) -> list[float]` — Returns cached `48×48` or `96×96` alpha map.
- `remove_watermark(img, alpha_map, pos, gain=1.0) -> PIL.Image.Image` — Applies inverse alpha removal directly on a Pillow `Image`.

---

## How It Works

Google Gemini places a semi-transparent white star watermark in the bottom-right corner using standard alpha blending:

$$\text{watermarked} = \alpha \cdot 255 + (1 - \alpha) \cdot \text{original}$$

`gemini-unwatermark` inverts this formula pixel by pixel:

$$\text{original} = \frac{\text{watermarked} - \alpha \cdot 255}{1 - \alpha}$$

1. **Detection** — Checks standard Gemini watermark coordinates (`48×48` and `96×96`), then falls back to coarse-to-fine correlation scanning in the bottom-right `180×180` px corner.
2. **Verification** — Applies brightness-lift guards so bright textures aren't mistakenly edited.
3. **Adaptive gain estimation** — Estimates the true alpha gain with outlier-resistant medians to handle JPEG/WEBP compression and high-contrast edges cleanly.
4. **Reconstruction** — Outputs lossless PNG by default (or JPEG/WEBP at `quality=95`).

---

## Comparison

| Feature | `gemini-unwatermark` | AI Inpainting Tools |
| --- | :---: | :---: |
| Exact pixel recovery (no blur) | ✅ | ❌ |
| GPU required | ❌ | Often |
| External model weights | ❌ | Usually |
| Single-file Python library | ✅ | ❌ |
| Built-in CLI + batch mode | ✅ | Varies |
| Dependencies | Pillow only | PyTorch / OpenCV / etc. |
| Safe on unwatermarked images | ✅ | ❌ |

---

## FAQ

**Does this remove invisible SynthID watermarks?**
No. `gemini-unwatermark` only removes the **visible** corner star logo added to Google Gemini generated images.

**Will it damage images that don't have a watermark?**
No. If no watermark passes the correlation and brightness-lift checks, the original bytes are returned untouched.

**Is it safe to use in async backends (FastAPI, Discord/Telegram bots)?**
Yes. Both `remove_gemini_watermark_bytes` and `detect_gemini_watermark_sync` are synchronous and CPU-bound — wrap them with `asyncio.to_thread(...)` inside an async event loop.

**Does it work with JPEG, PNG, and WebP?**
Yes. Any image format Pillow can decode is supported. PNG is saved losslessly; JPEG and WebP are saved at `quality=95`.

---

## Related Projects & Inspiration

- [GargantuaX/gemini-watermark-remover](https://github.com/GargantuaX/gemini-watermark-remover) — Browser-based Gemini watermark remover.
- [allenk/GeminiWatermarkTool](https://github.com/allenk/GeminiWatermarkTool) — C++ desktop/CLI tool for Gemini watermark removal.

---

## Project Structure

```text
gemini-unwatermark/
├── gemini_unwatermark.py          # Self-contained library & CLI (stdlib + Pillow)
├── pyproject.toml                 # Packaging & console script entry point
├── requirements.txt               # Pillow>=10.0.0
├── tests/
│   └── test_gemini_unwatermark.py # Unit & CLI tests
├── .github/workflows/ci.yml       # GitHub Actions CI (Python 3.10–3.13)
├── CHANGELOG.md
├── CONTRIBUTING.md
├── assets/
│   ├── logo.png
│   ├── before_clean.png
│   └── after_clean.png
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
  If this project helped you, please consider giving it a ⭐ on GitHub!
  <br />
  <sub>Keywords: gemini unwatermark · gemini watermark remover · remove gemini watermark · google gemini watermark removal · python · cli · reverse alpha blending</sub>
  <br /><br />
  Made by <strong>Hmk8386</strong>
</div>
