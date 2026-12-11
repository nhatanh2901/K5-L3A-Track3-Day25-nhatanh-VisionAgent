"""Bước 6 — Visual overlay: Gold box (xanh lá) + Predicted box (đỏ)."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

GOLD_COLOR = (0, 200, 0)
PRED_COLOR = (230, 0, 0)


def norm1000_to_pixels(box, img_w: int, img_h: int) -> list[int]:
    """[xmin, ymin, xmax, ymax] 0–1000 -> pixel của ảnh kích thước (img_w, img_h)."""
    if box is None:
        return []
    x1, y1, x2, y2 = box
    return [round(x1 * img_w / 1000), round(y1 * img_h / 1000),
            round(x2 * img_w / 1000), round(y2 * img_h / 1000)]


def draw_overlay(image_path, gold_box, pred_box, out_path, caption: str = "") -> Path:
    """Vẽ gold (xanh lá) và pred (đỏ) lên ảnh gốc, lưu PNG vào out_path.

    - gold_box / pred_box: box 0–1000 hoặc None (bỏ qua box None).
    - Độ dày nét tỉ lệ với kích thước ảnh (≥ 3 px), có nhãn "GOLD"/"PRED".
    - caption (tuỳ chọn) in ở góc trên trái trên nền đen.
    """
    src = Path(image_path)
    out = Path(out_path)
    with Image.open(src) as im:
        canvas = ImageOps.exif_transpose(im).convert("RGB")
    draw = ImageDraw.Draw(canvas)
    width = max(3, round(min(canvas.size) * 0.008))
    font = ImageFont.load_default()
    if gold_box:
        box = norm1000_to_pixels(gold_box, canvas.width, canvas.height)
        draw.rectangle(box, outline=GOLD_COLOR, width=width)
        draw.text((box[0], max(0, box[1] - 20)), "GOLD", fill=GOLD_COLOR, font=font,
                  stroke_width=1, stroke_fill=(0, 0, 0))
    if pred_box:
        box = norm1000_to_pixels(pred_box, canvas.width, canvas.height)
        draw.rectangle(box, outline=PRED_COLOR, width=width)
        draw.text((box[0], max(0, box[1] - 20)), "PRED", fill=PRED_COLOR, font=font,
                  stroke_width=1, stroke_fill=(0, 0, 0))
    if caption:
        bbox = draw.textbbox((0, 0), caption, font=font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        draw.rectangle((10, 10, 10 + tw + 16, 10 + th + 12), fill=(0, 0, 0))
        draw.text((18, 14), caption, fill=(255, 255, 255), font=font)
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out, format="PNG")
    return out
