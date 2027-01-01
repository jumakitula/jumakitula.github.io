#!/usr/bin/env python3
"""Generate minimalist academic favicon PNGs and Open Graph preview image (1200x630)."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

IMG_DIR = Path(__file__).resolve().parent.parent / "assets" / "images"
IMG_DIR.mkdir(parents=True, exist_ok=True)

NAVY = (15, 31, 56)
PAPER = (250, 250, 248)
TEAL = (14, 98, 120)
TEAL_LIGHT = (92, 192, 214)
SLATE = (65, 80, 102)
MUTED = (94, 107, 126)
RULE = (218, 224, 232)


def load_font(candidates, size):
    for path in candidates:
        p = Path(path)
        if p.exists():
            return ImageFont.truetype(str(p), size=size)
    return ImageFont.load_default()


SERIF_BOLD = [
    "/usr/share/fonts/liberation-serif-fonts/LiberationSerif-Bold.ttf",
    "/usr/share/fonts/google-noto-vf/NotoSerif[wght].ttf",
]
SERIF_REG = [
    "/usr/share/fonts/liberation-serif-fonts/LiberationSerif-Regular.ttf",
    "/usr/share/fonts/google-noto-vf/NotoSerif[wght].ttf",
]
SANS_BOLD = [
    "/usr/share/fonts/liberation-sans-fonts/LiberationSans-Bold.ttf",
    "/usr/share/fonts/google-noto-vf/NotoSans[wght].ttf",
]
SANS_REG = [
    "/usr/share/fonts/liberation-sans-fonts/LiberationSans-Regular.ttf",
    "/usr/share/fonts/google-noto-vf/NotoSans[wght].ttf",
]


def make_icon(size: int, filename: str) -> None:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    r = max(2, int(size * 0.16))
    draw.rounded_rectangle([0, 0, size - 1, size - 1], radius=r, fill=NAVY)
    pad = max(2, int(size * 0.1))
    if size >= 64:
        draw.rounded_rectangle(
            [pad, pad, size - 1 - pad, size - 1 - pad],
            radius=max(2, int(size * 0.1)),
            outline=TEAL,
            width=max(2, size // 42),
        )
    font = load_font(SERIF_BOLD, int(size * 0.44))
    text = "JK"
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx = (size - tw) / 2 - bbox[0]
    ty = (size - th) / 2 - bbox[1] - size * 0.04
    draw.text((tx, ty), text, font=font, fill=PAPER)
    y_line = int(size * 0.77)
    draw.line([int(size * 0.28), y_line, int(size * 0.72), y_line], fill=TEAL_LIGHT, width=max(2, size // 30))
    img.save(IMG_DIR / filename, "PNG")


def make_og_preview() -> None:
    w, h = 1200, 630
    img = Image.new("RGB", (w, h), PAPER)
    draw = ImageDraw.Draw(img)

    # Top navy bar & subtle left accent rule
    draw.rectangle([0, 0, w, 14], fill=NAVY)
    draw.rectangle([88, 128, 94, 502], fill=TEAL)

    # Outer hairline frame
    draw.rectangle([42, 42, w - 42, h - 42], outline=RULE, width=2)

    f_eyebrow = load_font(SANS_BOLD, 22)
    f_name = load_font(SERIF_BOLD, 70)
    f_tagline = load_font(SANS_REG, 30)
    f_meta = load_font(SANS_REG, 24)
    f_url = load_font(SANS_BOLD, 23)

    x = 126
    draw.text((x, 140), "ACADEMIC RESEARCH PORTFOLIO", font=f_eyebrow, fill=TEAL)
    draw.text((x, 198), "Juma Bakari Kitula", font=f_name, fill=NAVY)
    draw.text((x, 306), "AI Safety Research  |  Agentic AI  |  Multilingual AI Evaluation", font=f_tagline, fill=SLATE)
    draw.line([x, 376, 1080, 376], fill=RULE, width=2)
    draw.text((x, 404), "B.Sc. Artificial Intelligence & Data Science", font=f_meta, fill=MUTED)
    draw.text((x, 442), "Marwadi University, India", font=f_meta, fill=MUTED)
    draw.text((x, 518), "jumakitula.github.io", font=f_url, fill=TEAL)

    img.save(IMG_DIR / "og-preview.png", "PNG", optimize=True)


if __name__ == "__main__":
    make_icon(32, "favicon-32.png")
    make_icon(180, "apple-touch-icon.png")
    make_og_preview()
    print("Generated favicon-32.png, apple-touch-icon.png, and og-preview.png")
