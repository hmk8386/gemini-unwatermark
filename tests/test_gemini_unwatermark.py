import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from PIL import Image

import gemini_unwatermark as gu


def _make_clean_png(w: int = 256, h: int = 256, color: tuple[int, int, int] = (40, 80, 120)) -> bytes:
    img = Image.new("RGB", (w, h), color)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _apply_synthetic_watermark(base_bytes: bytes, size: int = 48, margin: int = 32, gain: float = 1.0) -> bytes:
    with Image.open(io.BytesIO(base_bytes)) as img:
        rgba = img.convert("RGBA")
        w, h = rgba.size
        pixels = bytearray(rgba.tobytes())
        amap = gu.get_alpha_map(size)
        x0 = w - margin - size
        y0 = h - margin - size
        for r in range(size):
            for c in range(size):
                a = amap[r * size + c] * gain
                if a <= 0:
                    continue
                idx = ((y0 + r) * w + (x0 + c)) * 4
                for ch in range(3):
                    orig = pixels[idx + ch]
                    pixels[idx + ch] = min(255, int(round(orig * (1.0 - a) + 255.0 * a)))
        out = Image.frombytes("RGBA", (w, h), bytes(pixels))
        buf = io.BytesIO()
        out.save(buf, format="PNG")
        return buf.getvalue()


class TestGeminiUnwatermark(unittest.TestCase):
    def test_detect_watermark_config(self) -> None:
        self.assertEqual(gu.detect_watermark_config(512, 512)["logoSize"], 48)
        self.assertEqual(gu.detect_watermark_config(1024, 1024)["logoSize"], 48)
        self.assertEqual(gu.detect_watermark_config(2048, 2048)["logoSize"], 96)

    def test_alpha_maps_load(self) -> None:
        self.assertEqual(len(gu.get_alpha_map(48)), 48 * 48)
        self.assertEqual(len(gu.get_alpha_map(96)), 96 * 96)

    def test_clean_image_returned_unchanged(self) -> None:
        raw = _make_clean_png(256, 256)
        info = gu.detect_gemini_watermark_sync(raw)
        self.assertFalse(info["match_found"])

        out, mime = gu.remove_gemini_watermark_bytes(raw, "image/png")
        self.assertEqual(mime, "image/png")
        self.assertEqual(out, raw)

    def test_detect_and_remove_synthetic_wm48(self) -> None:
        base = _make_clean_png(256, 256, color=(40, 80, 120))
        wm = _apply_synthetic_watermark(base, size=48, margin=32, gain=1.0)

        info = gu.detect_gemini_watermark_sync(wm)
        self.assertTrue(info["match_found"])
        self.assertEqual(info["name"], "wm-48")
        self.assertEqual(info["x"], 256 - 32 - 48)
        self.assertEqual(info["y"], 256 - 32 - 48)

        cleaned, out_mime = gu.remove_gemini_watermark_bytes(wm, "image/png")
        self.assertEqual(out_mime, "image/png")
        self.assertNotEqual(cleaned, wm)

        after = gu.detect_gemini_watermark_sync(cleaned)
        self.assertFalse(after["match_found"])

    def test_format_override_webp(self) -> None:
        base = _make_clean_png(256, 256)
        wm = _apply_synthetic_watermark(base, size=48, margin=32)
        cleaned, out_mime = gu.remove_gemini_watermark_bytes(
            wm, "image/png", options={"format": "webp"}
        )
        self.assertEqual(out_mime, "image/webp")
        self.assertTrue(cleaned.startswith(b"RIFF"))

    def test_cli_detect_json_and_remove(self) -> None:
        base = _make_clean_png(256, 256)
        wm = _apply_synthetic_watermark(base, size=48, margin=32)
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "sample.png"
            dst = Path(tmp) / "sample_out.png"
            src.write_bytes(wm)

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = gu.main(["--detect", "--json", str(src)])
            self.assertEqual(rc, 0)
            payload = json.loads(buf.getvalue())
            self.assertTrue(payload["match_found"])

            buf2 = io.StringIO()
            with redirect_stdout(buf2):
                rc2 = gu.main([str(src), "-o", str(dst)])
            self.assertEqual(rc2, 0)
            self.assertTrue(dst.exists())
            self.assertFalse(gu.detect_gemini_watermark_sync(dst.read_bytes())["match_found"])


if __name__ == "__main__":
    unittest.main()
