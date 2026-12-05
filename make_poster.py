#!/usr/bin/env python3
"""Render the 5 December 2026 world-news front page for make.fun.

The page is a broadsheet-style front page, 1024 by 1024 pixels: a nameplate
with the date, one big lead story (leaflets dropped over Havana), three
shorter stories underneath (Kennedy Center, India's rate rise, Gaza storms),
and a dark ticker strip along the bottom with three extra headlines.

Every word is typeset here with DejaVu fonts, never baked into the pictures,
so the text always comes out crisp. The four photographs are pre-made
illustrations that live in assets/ next to this script.

The output is deterministic on a given machine: same words, same geometry,
same JPEG quality, so two runs produce identical bytes.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
PICTURE_DIR = ROOT / "assets"
OUT_FILE = ROOT / "entry.png"

CANVAS_W, CANVAS_H = 1024, 1024
SIDE_PAD = 24
CONTENT_W = CANVAS_W - 2 * SIDE_PAD

# Palette: warm newsprint, near-black ink, a restrained red for kickers.
NEWSPRINT = (248, 245, 238)
INK = (17, 17, 17)
ACCENT = (155, 27, 27)
MUTED = (85, 85, 85)
TICKER_BG = (20, 20, 20)
TICKER_FG = (240, 240, 240)
HAIRLINE = (180, 175, 165)

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
TYPEFACES = {
    "serif-bold": FONT_DIR / "DejaVuSerif-Bold.ttf",
    "sans-bold": FONT_DIR / "DejaVuSans-Bold.ttf",
    "sans": FONT_DIR / "DejaVuSans.ttf",
}

JPEG_QUALITY = 90

NAMEPLATE = "THE WORLD IN ONE PICTURE"
DATELINE = "SATURDAY, 5 DECEMBER 2026"

LEAD_PHOTO = "media-generation-panel-havana-0-035e1864-4adf-4d16-9809-44ab813cbd48.webp"
LEAD_KICKER = "CUBA  \u2022  HAVANA"
LEAD_HEADLINE = "Mystery plane drops leaflets over Havana"
LEAD_DECK = "Cuba calls it a \u201cflagrant violation\u201d of its airspace; a jet is scrambled."

# Each entry: photo file, kicker, headline, deck.
STORIES = [
    (
        "media-generation-panel-kennedy-0-6d2ba0ae-d487-4365-8e22-886df72b5af3.webp",
        "U.S.  \u2022  WASHINGTON",
        "Judge lets Kennedy Center close for two years",
        "No demolition, no renaming: a partial win for Trump\u2019s board.",
    ),
    (
        "media-generation-panel-rbi-0-201cc817-3d93-4884-915b-f6a029dbf8df.webp",
        "INDIA  \u2022  ECONOMY",
        "India hikes interest rates to 6% in inflation fight",
        "Biggest rise since 2022; loans set to cost more.",
    ),
    (
        "media-generation-panel-gaza-0-c24be705-2b15-4e38-9d40-d85fe742bbde.webp",
        "GAZA  \u2022  WEATHER",
        "Winter storms flood Gaza camps; a child drowns",
        "UN raises the alarm as rains swamp displaced families\u2019 tents.",
    ),
]

TICKER_LINES = [
    "Trump touts AI jobs in Arizona after a week of Nvidia headlines",
    "Flu surging across the U.S.  \u2022  Japan court recognises overseas same-sex marriage",
]


def typeface(kind, size):
    """Load one of the DejaVu faces at the requested point size."""
    return ImageFont.truetype(str(TYPEFACES[kind]), size)


def split_lines(canvas, sentence, face, limit):
    """Break a sentence into lines no wider than `limit` pixels."""
    pieces = sentence.split()
    done = []
    current = ""
    for piece in pieces:
        attempt = f"{current} {piece}".strip()
        if canvas.textlength(attempt, font=face) <= limit:
            current = attempt
        else:
            if current:
                done.append(current)
            current = piece
    if current:
        done.append(current)
    return done


def shrink_to_fit(canvas, sentence, kind, top_size, limit, floor=18):
    """Pick the largest point size (counting down from `top_size`) that fits
    the whole sentence on a single line of `limit` pixels."""
    size = top_size
    while size > floor:
        face = typeface(kind, size)
        if canvas.textlength(sentence, font=face) <= limit:
            return face
        size -= 1
    return typeface(kind, floor)


def load_photo(filename):
    """Open an asset photo; if one is ever missing, return a plain labelled
    panel instead of crashing the whole render, so the page still builds."""
    path = PICTURE_DIR / filename
    if path.exists():
        return Image.open(path)
    panel = Image.new("RGB", (800, 600), (210, 205, 195))
    brush = ImageDraw.Draw(panel)
    brush.text((20, 20), f"photo missing: {filename}", font=typeface("sans", 22), fill=INK)
    return panel


def cover_crop(photo, width, height, focus=0.5):
    """Crop a photo to the target aspect ratio (biasing the vertical window
    by `focus`, 0 = top, 1 = bottom) and scale it to exactly width x height."""
    src_w, src_h = photo.size
    want = width / height
    if src_w / src_h > want:
        keep_w = int(src_h * want)
        left = (src_w - keep_w) // 2
        window = (left, 0, left + keep_w, src_h)
    else:
        keep_h = int(src_w / want)
        top = int((src_h - keep_h) * focus)
        window = (0, top, src_w, top + keep_h)
    return photo.crop(window).resize((width, height), Image.LANCZOS)


def paint_nameplate(canvas):
    """Red nameplate, date in large serif, double rule underneath."""
    canvas.text(
        (CANVAS_W // 2, 30), NAMEPLATE,
        font=typeface("sans-bold", 25), fill=ACCENT, anchor="ma",
    )
    canvas.text(
        (CANVAS_W // 2, 62), DATELINE,
        font=typeface("serif-bold", 52), fill=INK, anchor="ma",
    )
    canvas.line([(SIDE_PAD, 122), (CANVAS_W - SIDE_PAD, 122)], fill=INK, width=3)
    canvas.line([(SIDE_PAD, 128), (CANVAS_W - SIDE_PAD, 128)], fill=INK, width=1)


def paint_lead(sheet, canvas):
    """Full-width Havana photo, red kicker, headline, deck, closing rule."""
    photo = load_photo(LEAD_PHOTO)
    sheet.paste(cover_crop(photo, CONTENT_W, 258, focus=0.42), (SIDE_PAD, 140))
    canvas.text((SIDE_PAD, 410), LEAD_KICKER, font=typeface("sans-bold", 23), fill=ACCENT)
    canvas.text(
        (SIDE_PAD, 440), LEAD_HEADLINE,
        font=shrink_to_fit(canvas, LEAD_HEADLINE, "serif-bold", 44, CONTENT_W),
        fill=INK,
    )
    canvas.text(
        (SIDE_PAD, 492), LEAD_DECK,
        font=shrink_to_fit(canvas, LEAD_DECK, "sans", 24, CONTENT_W),
        fill=MUTED,
    )
    canvas.line([(SIDE_PAD, 528), (CANVAS_W - SIDE_PAD, 528)], fill=HAIRLINE, width=1)


def paint_secondary(sheet, canvas):
    """Three equal columns, each with a photo, kicker, headline and deck."""
    column_w, gutter = 312, 20
    photo_top = 544
    for index, (filename, kicker, headline, deck) in enumerate(STORIES):
        left = SIDE_PAD + index * (column_w + gutter)
        photo = load_photo(filename)
        sheet.paste(cover_crop(photo, column_w, 150), (left, photo_top))
        canvas.text(
            (left, photo_top + 160), kicker,
            font=typeface("sans-bold", 19), fill=ACCENT,
        )
        cursor = photo_top + 188
        head_face = typeface("serif-bold", 27)
        for row in split_lines(canvas, headline, head_face, column_w)[:3]:
            canvas.text((left, cursor), row, font=head_face, fill=INK)
            cursor += 33
        cursor += 4
        deck_face = typeface("sans", 20)
        for row in split_lines(canvas, deck, deck_face, column_w)[:2]:
            canvas.text((left, cursor), row, font=deck_face, fill=MUTED)
            cursor += 25
        if index < len(STORIES) - 1:
            divider_x = left + column_w + gutter // 2
            canvas.line(
                [(divider_x, photo_top), (divider_x, 900)], fill=HAIRLINE, width=1
            )


def paint_ticker(canvas):
    """Dark strip at the foot of the page with two centred ticker lines."""
    canvas.rectangle([(0, 922), (CANVAS_W, CANVAS_H)], fill=TICKER_BG)
    canvas.text(
        (CANVAS_W // 2, 932), TICKER_LINES[0],
        font=typeface("sans", 20), fill=TICKER_FG, anchor="ma",
    )
    canvas.text(
        (CANVAS_W // 2, 962), TICKER_LINES[1],
        font=typeface("sans", 20), fill=TICKER_FG, anchor="ma",
    )


def build():
    sheet = Image.new("RGB", (CANVAS_W, CANVAS_H), NEWSPRINT)
    canvas = ImageDraw.Draw(sheet)
    paint_nameplate(canvas)
    paint_lead(sheet, canvas)
    paint_secondary(sheet, canvas)
    paint_ticker(canvas)
    sheet.save(OUT_FILE, "JPEG", quality=JPEG_QUALITY, optimize=True)
    print(f"saved {OUT_FILE} {OUT_FILE.stat().st_size} bytes {sheet.size}")


if __name__ == "__main__":
    build()
