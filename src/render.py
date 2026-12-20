# -*- coding: utf-8 -*-
"""Render Sahaba infographic cards: 1080x1440 PNG, no depiction of persons."""
import json, os, math, sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1440
FD = "/usr/share/fonts/truetype/noto"
def F(name, size): return ImageFont.truetype(os.path.join(FD, name), size)
KUFI_B = lambda s: F("NotoKufiArabic-Bold.ttf", s)
KUFI = lambda s: F("NotoKufiArabic-Regular.ttf", s)
NASKH_B = lambda s: F("NotoNaskhArabic-Bold.ttf", s)
NASKH = lambda s: F("NotoNaskhArabic-Regular.ttf", s)

CREAM = (255, 248, 236); DARK = (38, 38, 44); GOLD = (201, 162, 39)
WHITE = (255, 255, 255)

def txt(d, x, y, s, font, fill, anchor="ra"):
    d.text((x, y), s, font=font, fill=fill, anchor=anchor, direction="rtl", language="ar")

def wrap(d, s, font, maxw):
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font, direction="rtl", language="ar") <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def star(d, cx, cy, r, fill, rot=math.pi/8):
    pts = []
    for i in range(16):
        ang = rot + i * math.pi / 8
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=fill)

def rrect(d, box, rad, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=rad, fill=fill, outline=outline, width=width)

def section_title(d, x_right, y, s, color):
    rrect(d, (x_right-46, y, x_right, y+40), 10, fill=tuple(color))
    txt(d, x_right-58, y+20, s, KUFI_B(27), tuple(color), anchor="rm")

def render(c, outdir):
    color = tuple(c["color"]); accent = tuple(c["accent"])
    img = Image.new("RGB", (W, H), CREAM); d = ImageDraw.Draw(img, "RGBA")
    # header
    d.rectangle((0, 0, W, 218), fill=color)
    for i in range(9):  # faint geometric stars
        star(d, 60 + i*130, 30 + (i % 2)*150, 26, (255,255,255,22))
    d.ellipse((28, 52, 142, 166), fill=accent)
    txt(d, 85, 109, str(c["n"]), KUFI_B(46), WHITE, anchor="mm")
    txt(d, 85, 196, "من 300", KUFI(19), WHITE, anchor="mm")
    name_s = c["name"] + " رضي الله " + c.get("sfx", "عنه"); ns = 52
    while d.textlength(name_s, font=KUFI_B(ns), direction="rtl", language="ar") > 850 and ns > 34: ns -= 2
    txt(d, 1030, 56, name_s, KUFI_B(ns), WHITE, anchor="ra")
    txt(d, 1030, 134, c["full"], NASKH(28), (255,255,255,225), anchor="ra")
    txt(d, 1030, 176, f"الكنية: {c['kunya']}، اللقب: {c['laqab']}", NASKH_B(24), accent, anchor="ra")
    txt(d, 540, 240, c["category"], KUFI_B(24), color, anchor="ma")

    # ---- mind map ----
    fem = c.get("sfx") == "عنها"
    section_title(d, 1030, 282, "الخريطة الذهنية لحياتها" if fem else "الخريطة الذهنية لحياته", color)
    cy = 520; cx = 540
    # branches: 3 right, 3 left
    boxes_r = [(760, 330), (760, 452), (760, 574)]
    boxes_l = [(20, 330), (20, 452), (20, 574)]
    positions = boxes_r + boxes_l
    for (bx, by), (title, body) in zip(positions, c["mind"]):
        cxb = bx + 150
        d.line((cx, cy, cxb, by+55), fill=accent, width=5)
    star(d, cx, cy, 104, color); star(d, cx, cy, 78, accent)
    for i, line in enumerate(wrap(d, c["symbol"], KUFI_B(20), 108)[:3]):
        txt(d, cx, cy - 32 + i*34, line, KUFI_B(20), WHITE, anchor="ma")
    for (bx, by), (title, body) in zip(positions, c["mind"]):
        rrect(d, (bx, by, bx+300, by+110), 16, fill=WHITE, outline=color, width=3)
        d.rectangle((bx, by, bx+300, by+38), fill=color)
        txt(d, bx+288, by+19, title, KUFI_B(22), WHITE, anchor="rm")
        for i, line in enumerate(wrap(d, body, NASKH(20), 272)[:3]):
            txt(d, bx+286, by+52+i*24, line, NASKH(20), DARK, anchor="ra")

    # ---- places ----
    section_title(d, 1030, 716, "أماكنها وتنقّلاتها" if fem else "أماكنه وتنقّلاته", color)
    places = c["places"]; n = len(places)
    y0 = 776; chip_w = (980 - (n-1)*44) // n
    for i, p in enumerate(places):  # RTL: first place at right
        x1 = 1030 - i*(chip_w+44); x0 = x1 - chip_w
        rrect(d, (x0, y0, x1, y0+64), 30, fill=color if i in (0, n-1) else (245, 233, 205), outline=accent, width=3)
        ps = 21
        while d.textlength(p, font=KUFI_B(ps), direction="rtl", language="ar") > chip_w-18 and ps > 13: ps -= 1
        txt(d, (x0+x1)//2, y0+32, p, KUFI_B(ps), WHITE if i in (0, n-1) else DARK, anchor="mm")
        if i < n-1:
            ax = x0 - 22
            d.polygon([(ax+12, y0+32), (ax-14, y0+20), (ax-14, y0+44)], fill=accent)

    # ---- timeline ----
    section_title(d, 1030, 866, "الخط الزمني", color)
    tl = c["timeline"]; ty = 978
    d.line((130, ty, 950, ty), fill=accent, width=6)
    step = 820 // (len(tl)-1)
    for i, (date, ev) in enumerate(tl):
        x = 950 - i*step
        d.ellipse((x-13, ty-13, x+13, ty+13), fill=color, outline=WHITE, width=3)
        txt(d, x, ty-58, date, KUFI_B(22), color, anchor="mm")
        for j, line in enumerate(wrap(d, ev, NASKH(19), 168)[:3]):
            txt(d, x, ty+30+j*23, line, NASKH(19), DARK, anchor="ma")

    # ---- table + quote ----
    section_title(d, 1030, 1092, "معلومات سريعة", color)
    rows = c["table"]
    for i, (k, v) in enumerate(rows):
        y = 1146 + i*42
        if i % 2 == 0: d.rectangle((560, y-4, 1030, y+36), fill=(243, 236, 218))
        txt(d, 1016, y+16, k, KUFI_B(21), color, anchor="rm")
        txt(d, 712, y+16, v, NASKH(21), DARK, anchor="rm")
    rrect(d, (50, 1142, 530, 1330), 16, fill=(255,255,255), outline=accent, width=3)
    txt(d, 500, 1166, "موقف وأثر مشهور", KUFI_B(22), color, anchor="ra")
    qy = 1200
    for line in wrap(d, c["quote"], NASKH(21), 430)[:5]:
        txt(d, 500, qy, line, NASKH(21), DARK, anchor="ra"); qy += 28

    # ---- footer lesson ----
    d.rectangle((0, 1352, W, H), fill=color)
    txt(d, 540, 1396, c["lesson"], NASKH_B(25), WHITE, anchor="mm")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, f"{c['n']:03d}_{c['name']}.png")
    img.save(path); return path

if __name__ == "__main__":
    data = json.load(open(sys.argv[1], encoding="utf-8"))
    out = sys.argv[2]
    for c in data: print(render(c, out))
