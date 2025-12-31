#!/usr/bin/env python3
"""
Generates a simple share-card style PNG image.

Output: /workspace/generated-image.png
"""

from __future__ import annotations

import datetime as _dt
import math as _math
import os as _os
import random as _random
from typing import Tuple

from PIL import Image, ImageDraw, ImageFilter, ImageFont


def _lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def _lerp_color(c1: Tuple[int, int, int], c2: Tuple[int, int, int], t: float) -> Tuple[int, int, int]:
    return (
        int(_lerp(c1[0], c2[0], t)),
        int(_lerp(c1[1], c2[1], t)),
        int(_lerp(c1[2], c2[2], t)),
    )


def _load_font(size: int) -> ImageFont.FreeTypeFont:
    """
    Try a few common fonts; fall back to PIL's default.
    """
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]
    for path in candidates:
        if _os.path.exists(path):
            try:
                return ImageFont.truetype(path, size=size)
            except Exception:
                pass
    return ImageFont.load_default()


def main() -> int:
    width, height = 1200, 630
    out_path = "/workspace/generated-image.png"

    # Base gradient background.
    top_left = (18, 24, 64)
    bottom_right = (10, 122, 140)
    img = Image.new("RGB", (width, height), top_left)
    px = img.load()
    for y in range(height):
        ty = y / max(1, height - 1)
        for x in range(width):
            tx = x / max(1, width - 1)
            t = (tx + ty) / 2.0
            px[x, y] = _lerp_color(top_left, bottom_right, t)

    # Add subtle vignette.
    vignette = Image.new("L", (width, height), 0)
    vd = ImageDraw.Draw(vignette)
    vd.ellipse(
        (-width * 0.15, -height * 0.25, width * 1.15, height * 1.25),
        fill=255,
    )
    vignette = vignette.filter(ImageFilter.GaussianBlur(radius=90))
    img = Image.composite(img, Image.new("RGB", (width, height), (6, 10, 20)), vignette.point(lambda v: 255 - v))

    # Add subtle noise texture.
    noise = Image.new("L", (width, height), 0)
    np = noise.load()
    for y in range(height):
        for x in range(width):
            np[x, y] = int(_random.random() * 30)
    noise = noise.filter(ImageFilter.GaussianBlur(radius=0.6))
    img = Image.blend(img, Image.merge("RGB", (noise, noise, noise)), alpha=0.08)

    # Decorative wave.
    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    wave_color = (255, 255, 255, 32)
    base_y = int(height * 0.72)
    amp = int(height * 0.06)
    step = 6
    points = []
    for x in range(0, width + step, step):
        y = base_y + int(_math.sin(x / 110.0) * amp) + int(_math.sin(x / 37.0) * (amp * 0.3))
        points.append((x, y))
    points += [(width, height), (0, height)]
    od.polygon(points, fill=wave_color)
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")

    # Text.
    draw = ImageDraw.Draw(img)
    title = "Generated Image"
    subtitle = _dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    title_font = _load_font(86)
    subtitle_font = _load_font(32)

    # Centered block.
    title_bbox = draw.textbbox((0, 0), title, font=title_font)
    subtitle_bbox = draw.textbbox((0, 0), subtitle, font=subtitle_font)
    title_w = title_bbox[2] - title_bbox[0]
    title_h = title_bbox[3] - title_bbox[1]
    subtitle_w = subtitle_bbox[2] - subtitle_bbox[0]
    subtitle_h = subtitle_bbox[3] - subtitle_bbox[1]
    block_h = title_h + 18 + subtitle_h
    x_title = (width - title_w) // 2
    y_title = (height - block_h) // 2 - 10
    x_sub = (width - subtitle_w) // 2
    y_sub = y_title + title_h + 18

    # Soft shadow for legibility.
    shadow_offset = 3
    shadow_fill = (0, 0, 0)
    for dx, dy in ((shadow_offset, shadow_offset), (shadow_offset, shadow_offset + 1), (shadow_offset + 1, shadow_offset)):
        draw.text((x_title + dx, y_title + dy), title, font=title_font, fill=shadow_fill)
        draw.text((x_sub + dx, y_sub + dy), subtitle, font=subtitle_font, fill=shadow_fill)

    draw.text((x_title, y_title), title, font=title_font, fill=(245, 250, 255))
    draw.text((x_sub, y_sub), subtitle, font=subtitle_font, fill=(210, 235, 245))

    img.save(out_path, format="PNG", optimize=True)
    print(out_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

