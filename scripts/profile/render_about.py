"""Build the two README compositions with Pillow: python3 scripts/profile/render_about.py."""

from pathlib import Path
import re

from PIL import Image, ImageDraw, ImageFont

SOURCE = Path(__file__).resolve().parent
ASSETS = SOURCE.parents[1] / "assets"
BACKGROUND = "#0D1116"
SURFACE = "#161B22"
BORDER = "#30363D"
PRIMARY = "#F0F6FC"
SECONDARY = "#8B949E"
SCALE = 2


def render(filename, *, stacked):
    lines = (SOURCE / "about.js").read_text(encoding="utf-8").splitlines()
    width, gap = (360, 12) if stacked else (850, 16)
    editor_width = width if stacked else 500
    art_width = width if stacked else width - editor_width - gap
    left_padding, font_size, leading = (49, 12, 19) if stacked else (69, 16, 21)

    with Image.open(ASSETS / "about-me.png") as original:
        art_height = round(art_width * original.height / original.width)
        artwork = original.convert("RGB").resize(
            (art_width * SCALE, art_height * SCALE), Image.Resampling.LANCZOS
        )

    last_baseline = 62 + (len(lines) - 1) * leading
    editor_height = 58 + len(lines) * leading if stacked else max(art_height, last_baseline + 30)
    height = editor_height + gap + art_height if stacked else editor_height
    canvas = Image.new("RGB", (width * SCALE, height * SCALE), BACKGROUND)
    artwork_position = (0, editor_height + gap) if stacked else (editor_width + gap, 0)
    canvas.paste(artwork, tuple(value * SCALE for value in artwork_position))
    draw = ImageDraw.Draw(canvas)

    def rectangle(box, **paint):
        draw.rectangle(tuple(value * SCALE for value in box), width=SCALE, **paint)

    def line(points, color):
        draw.line(tuple(value * SCALE for value in points), fill=color, width=SCALE)

    def load_font(size):
        return ImageFont.truetype(SOURCE / "JetBrainsMono-Regular.ttf", size * SCALE)

    def label(x, y, value, color, font):
        draw.text((x * SCALE, y * SCALE), value, fill=color, font=font, anchor="ls")

    rectangle((0, 0, editor_width - 1, 35), fill=SURFACE)
    rectangle((1, 36, left_padding - 15, editor_height - 2), fill=SURFACE)
    rectangle((0, 0, editor_width - 1, editor_height - 1), outline=BORDER)
    line((0, 35, editor_width - 1, 35), BORDER)
    line((left_padding - 15, 35, left_padding - 15, editor_height - 1), BORDER)
    label(15, 23, "about.js", PRIMARY, load_font(13))

    for index in range(1, 4):
        x = editor_width - 31 * index
        line((x, 0, x, 35), BORDER)
    x = editor_width - 78
    line((x - 4, 21, x + 4, 21), SECONDARY)
    x += 31
    rectangle((x - 4, 13, x + 4, 21), outline=SECONDARY)
    x += 31
    line((x - 4, 13, x + 4, 21), SECONDARY)
    line((x + 4, 13, x - 4, 21), SECONDARY)

    code_font = load_font(font_size)
    number_font = load_font(11)
    advance = code_font.getlength(" ") / SCALE
    for number, code in enumerate(lines, 1):
        y = 62 + (number - 1) * leading
        _, top, right, bottom = code_font.getbbox(code, anchor="ls")
        if left_padding + right / SCALE >= editor_width - 1 or y + bottom / SCALE >= editor_height - 1 or y + top / SCALE <= 35:
            raise ValueError(f"{filename}: line {number} exceeds the code area")
        label(11 if stacked else 19, y, f"{number:02}", SECONDARY, number_font)
        x = left_padding
        for token in re.split(r'("[^"]*"|\bconst\b)', code):
            color = PRIMARY if token.startswith('"') or token == "const" else SECONDARY
            label(x, y, token, color, code_font)
            x += len(token) * advance

    canvas.save(ASSETS / filename, optimize=True)


if __name__ == "__main__":
    render("about-desktop-v2.png", stacked=False)
    render("about-mobile-v2.png", stacked=True)
