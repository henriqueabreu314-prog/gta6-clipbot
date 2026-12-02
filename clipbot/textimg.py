"""Draw text with real colour emojis into a transparent PNG (libass can't draw colour emojis)."""
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
EMOJI_NATIVE = 109  # Noto Color Emoji is a bitmap font with a single size

_EMOJI = re.compile(
    "(?:[\U0001F1E6-\U0001F1FF]{2}"                       # flags
    "|[\U0001F000-\U0001FAFF☀-➿⬀-⯿⌀-⏿]"
    "[\U0001F3FB-\U0001F3FF️]*"
    "(?:‍[\U0001F000-\U0001FAFF☀-➿][\U0001F3FB-\U0001F3FF️]*)*)"
)


def has_emoji(text):
    return bool(_EMOJI.search(text or ""))


def strip_emoji(text):
    return " ".join(_EMOJI.sub("", text or "").split())


def _runs(text):
    """Split into [(is_emoji, piece)]."""
    out, pos = [], 0
    for m in _EMOJI.finditer(text):
        if m.start() > pos:
            out.append((False, text[pos:m.start()]))
        out.append((True, m.group()))
        pos = m.end()
    if pos < len(text):
        out.append((False, text[pos:]))
    return out


class _Painter:
    def __init__(self, size, stroke):
        self.size, self.stroke = size, stroke
        self.font = ImageFont.truetype(FONT_BOLD, size)
        self.emoji_font = ImageFont.truetype(FONT_EMOJI, EMOJI_NATIVE) if Path(FONT_EMOJI).exists() else None
        self.emoji_px = int(size * 1.15)

    def width(self, piece, is_emoji):
        if is_emoji:
            return self.emoji_px if self.emoji_font else 0
        return self.font.getlength(piece)

    def emoji_image(self, piece):
        img = Image.new("RGBA", (EMOJI_NATIVE * 3, EMOJI_NATIVE * 2), (0, 0, 0, 0))
        ImageDraw.Draw(img).text((0, 0), piece, font=self.emoji_font, embedded_color=True)
        box = img.getbbox()
        if not box:
            return None
        img = img.crop(box)
        ratio = self.emoji_px / max(img.size)
        return img.resize((max(1, int(img.width * ratio)), max(1, int(img.height * ratio))), Image.LANCZOS)


def render(text, path, size=74, max_width=940, stroke=7, upper=True, fill=(255, 255, 255, 255)):
    """Write a centred, word-wrapped PNG and return its path."""
    p = _Painter(size, stroke)
    text = " ".join((text or "").split())
    if upper:
        text = "".join(piece if is_e else piece.upper() for is_e, piece in _runs(text))
    words = text.split(" ")
    space = p.font.getlength(" ")

    def wlen(word):
        return sum(p.width(piece, e) for e, piece in _runs(word))

    lines, cur = [], []
    for w in words:
        trial = cur + [w]
        if cur and sum(wlen(x) for x in trial) + space * (len(trial) - 1) > max_width:
            lines.append(cur)
            cur = [w]
        else:
            cur = trial
    if cur:
        lines.append(cur)

    line_h = int(size * 1.22)
    pad = stroke + 6
    img = Image.new("RGBA", (max_width + 2 * pad, line_h * len(lines) + 2 * pad), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    ascent = p.font.getmetrics()[0]
    for i, line in enumerate(lines):
        line_text = " ".join(line)
        total = sum(p.width(piece, e) for e, piece in _runs(line_text))
        x = pad + (max_width - total) / 2
        y = pad + i * line_h
        for is_e, piece in _runs(line_text):
            if is_e:
                em = p.emoji_image(piece) if p.emoji_font else None
                if em:
                    img.alpha_composite(em, (int(x), int(y + (ascent - em.height) * 0.7)))
                x += p.width(piece, True)
            else:
                draw.text((x, y), piece, font=p.font, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
                x += p.width(piece, False)
    box = img.getbbox()
    if box:  # trim empty space so positioning is exact
        img = img.crop((0, box[1], img.width, box[3]))
    img.save(path)
    return path
