#!/usr/bin/env python3
"""Build the Dec 5 2026 world-news poster (1024x1024) for make.fun news-image-20261205.

Layout: newspaper front page. Masthead with the date, one lead story (Havana),
three secondary stories (Kennedy Center, RBI rate hike, Gaza floods), and a
bottom ticker with three more one-line stories. All text is drawn with real
fonts (no AI text) so nothing can come out garbled. Photos are AI-generated
illustrations made in-session by the agent's image tool; see assets/.

Deterministic: fixed texts, fixed layout, fixed JPEG quality; running this
twice on the same machine produces byte-identical output.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")

W, H = 1024, 1024
PAPER = (248, 245, 238)
INK = (17, 17, 17)
RED = (155, 27, 27)
GREY = (85, 85, 85)
BAND = (20, 20, 20)
RULE = (180, 175, 165)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def font(path, size):
    return ImageFont.truetype(path, size)

def wrap(draw, text, fnt, max_w):
    """Greedy word wrap to a pixel width; returns list of lines."""
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def fit_font(draw, text, path, start_size, max_w, min_size=18):
    """Largest size (from start_size down) at which text fits max_w on one line."""
    size = start_size
    while size > min_size:
        f = font(path, size)
        if draw.textlength(text, font=f) <= max_w:
            return f
        size -= 1
    return font(path, min_size)

def crop_fill(im, w, h, y_frac=0.5):
    """Center-crop (vertical bias y_frac) then resize to w x h."""
    iw, ih = im.size
    target = w / h
    if iw / ih > target:  # too wide: crop sides
        nw = int(ih * target)
        x0 = (iw - nw) // 2
        box = (x0, 0, x0 + nw, ih)
    else:  # too tall: crop top/bottom around y_frac
        nh = int(iw / target)
        y0 = int((ih - nh) * y_frac)
        box = (0, y0, iw, y0 + nh)
    return im.crop(box).resize((w, h), Image.LANCZOS)

def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    MX = 24  # margin
    CW = W - 2 * MX  # 976 content width

    # ---- Masthead ----
    d.text((W // 2, 30), "THE WORLD IN ONE PICTURE", font=font(SANS_B, 25),
           fill=RED, anchor="ma")
    d.text((W // 2, 62), "SATURDAY, 5 DECEMBER 2026", font=font(SERIF_B, 52),
           fill=INK, anchor="ma")
    d.line([(MX, 122), (W - MX, 122)], fill=INK, width=3)
    d.line([(MX, 128), (W - MX, 128)], fill=INK, width=1)

    # ---- Lead story: Havana ----
    havana = Image.open(os.path.join(ASSETS, "media-generation-panel-havana-0-035e1864-4adf-4d16-9809-44ab813cbd48.webp"))
    img.paste(crop_fill(havana, CW, 258, y_frac=0.42), (MX, 140))
    d.text((MX, 410), "CUBA  \u2022  HAVANA", font=font(SANS_B, 23), fill=RED)
    headline = "Mystery plane drops leaflets over Havana"
    d.text((MX, 440), headline, font=fit_font(d, headline, SERIF_B, 44, CW), fill=INK)
    deck = "Cuba calls it a \u201cflagrant violation\u201d of its airspace; a jet is scrambled."
    d.text((MX, 492), deck, font=fit_font(d, deck, SANS, 24, CW), fill=GREY)
    d.line([(MX, 528), (W - MX, 528)], fill=RULE, width=1)

    # ---- Three secondary stories ----
    cols = [
        ("media-generation-panel-kennedy-0-6d2ba0ae-d487-4365-8e22-886df72b5af3.webp",
         "U.S.  \u2022  WASHINGTON",
         "Judge lets Kennedy Center close for two years",
         "No demolition, no renaming: a partial win for Trump\u2019s board."),
        ("media-generation-panel-rbi-0-201cc817-3d93-4884-915b-f6a029dbf8df.webp",
         "INDIA  \u2022  ECONOMY",
         "India hikes interest rates to 6% in inflation fight",
         "Biggest rise since 2022; loans set to cost more."),
        ("media-generation-panel-gaza-0-c24be705-2b15-4e38-9d40-d85fe742bbde.webp",
         "GAZA  \u2022  WEATHER",
         "Winter storms flood Gaza camps; a child drowns",
         "UN raises the alarm as rains swamp displaced families\u2019 tents."),
    ]
    col_w, gap = 312, 20
    y_img = 544
    for i, (fname, kicker, head, dk) in enumerate(cols):
        x = MX + i * (col_w + gap)
        im = Image.open(os.path.join(ASSETS, fname))
        img.paste(crop_fill(im, col_w, 150, y_frac=0.5), (x, y_img))
        d.text((x, y_img + 160), kicker, font=font(SANS_B, 19), fill=RED)
        hl = wrap(d, head, font(SERIF_B, 27), col_w)
        y = y_img + 188
        for line in hl[:3]:
            d.text((x, y), line, font=font(SERIF_B, 27), fill=INK)
            y += 33
        y += 4
        for line in wrap(d, dk, font(SANS, 20), col_w)[:2]:
            d.text((x, y), line, font=font(SANS, 20), fill=GREY)
            y += 25
        if i < 2:  # vertical divider between columns
            d.line([(x + col_w + gap // 2, y_img), (x + col_w + gap // 2, 900)],
                   fill=RULE, width=1)

    # ---- Bottom ticker ----
    d.rectangle([(0, 922), (W, H)], fill=BAND)
    d.text((W // 2, 932), "Trump touts AI jobs in Arizona after a week of Nvidia headlines",
           font=font(SANS, 20), fill=(240, 240, 240), anchor="ma")
    d.text((W // 2, 962), "Flu surging across the U.S.  \u2022  Japan court recognises overseas same-sex marriage",
           font=font(SANS, 20), fill=(240, 240, 240), anchor="ma")

    out = os.path.join(HERE, "entry.png")
    img.save(out, "JPEG", quality=90, optimize=True)
    print("saved", out, os.path.getsize(out), "bytes", img.size)

if __name__ == "__main__":
    main()
