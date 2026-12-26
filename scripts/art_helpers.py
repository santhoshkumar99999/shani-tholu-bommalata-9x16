"""Core Tholu Bommalata 9:16 vertical Skia drawing helpers for Lord Shani.
Produces authentic translucent stained-goatskin shadow puppets with:
  - Crisp dark ink outlines (#1B111C)
  - Smooth organic mottled leather texture (zero blocky artifacts, true RGBA)
  - Perforated filigree patterns (dots, floral petals, crowns, borders, halos)
  - Visible brass articulation pin-joints (#D4A853 / #FCE29A)
  - Thin vertical control rods & hanging-string celestial props
  - Backlit stretched-cotton screen radial glows matching locked mood palettes
"""
import math
import random
import numpy as np
from PIL import Image
import skia as sk

# Vertical 9:16 backdrop headroom (1.10x of 1080x1920 for smooth 1.0x->1.08x push-in)
BG_W, BG_H = 1188, 2112
OUT_W, OUT_H = 1080, 1920

# Core palette tokens
INK = "#1B111C"
BRASS = "#D4A853"
BRASS_HI = "#FCE29A"
GOLD = "#F6C453"
GOLD_SUB = "#FFD166"
SAFFRON = "#E09F3E"
CRIMSON = "#B82424"
EMBER = "#D62828"
EMERALD = "#1D6B53"
INDIGO = "#1B263B"
CYAN = "#4EA8DE"
TURQUOISE = "#48BFE3"
ROSE = "#D96B84"
SILVER = "#D8E2EC"
VIOLET = "#6C5CE7"
IVORY = "#F6EFE0"

# Four locked Lighting Mood Hex Palettes from specification
MOOD_PALETTES = {
    "divine": {
        "highlight": "#FFF4C8",
        "center": "#F6C453",
        "mid": "#735A45",
        "edge": "#1B263B",
        "accent1": "#F6EFE0",
        "accent2": "#48BFE3",
        "arch": "#141E30",
        "trim": "#F6C453",
    },
    "pathos": {
        "highlight": "#FFE8B8",
        "center": "#E09F3E",
        "mid": "#78442C",
        "edge": "#2B1B17",
        "accent1": "#F5D996",
        "accent2": "#D96B84",
        "arch": "#21120E",
        "trim": "#E09F3E",
    },
    "conflict": {
        "highlight": "#FFD098",
        "center": "#D62828",
        "mid": "#6A1614",
        "edge": "#14080E",
        "accent1": "#FF8C24",
        "accent2": "#FFD166",
        "arch": "#1A0A10",
        "trim": "#FF8C24",
    },
    "prophecy": {
        "highlight": "#DDF3FF",
        "center": "#4EA8DE",
        "mid": "#1D466E",
        "edge": "#0D1B2A",
        "accent1": "#D8E2EC",
        "accent2": "#8B7CE8",
        "arch": "#0B1522",
        "trim": "#A8D5F0",
    },
}


def hx(c: str, a: float = 1.0) -> int:
    c = c.lstrip("#")
    r, g, b = int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
    return sk.ColorSetARGB(max(0, min(255, int(round(a * 255)))), r, g, b)


def fill_p(c: str, a: float = 1.0) -> sk.Paint:
    return sk.Paint(Color=hx(c, a), AntiAlias=True, Style=sk.Paint.kFill_Style)


def stroke_p(c: str, w: float = 2.8, a: float = 1.0) -> sk.Paint:
    p = sk.Paint(Color=hx(c, a), AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=w)
    p.setStrokeCap(sk.Paint.kRound_Cap)
    p.setStrokeJoin(sk.Paint.kRound_Join)
    return p


def grad_fill_radial(cx, cy, r, colors, stops, a=1.0, alphas=None) -> sk.Paint:
    p = sk.Paint(AntiAlias=True, Style=sk.Paint.kFill_Style)
    if alphas is None:
        # Fade final stop to zero alpha whenever the caller passed black/transparent fadeout
        alphas = [a if (i < len(colors) - 1 or colors[i].upper() != "#000000") else 0.0
                  for i in range(len(colors))]
    cols = [hx(c, al) for c, al in zip(colors, alphas)]
    p.setShader(sk.GradientShader.MakeRadial(
        (cx, cy), max(1.0, r), cols, stops
    ))
    return p


def grad_fill_linear(x0, y0, x1, y1, colors, stops, a=1.0) -> sk.Paint:
    p = sk.Paint(AntiAlias=True, Style=sk.Paint.kFill_Style)
    p.setShader(sk.GradientShader.MakeLinear(
        [(x0, y0), (x1, y1)], [hx(c, a) for c in colors], stops
    ))
    return p


def save_textured_rgba(surf: sk.Surface, path, seed: int = 1, strength: float = 0.055):
    """Apply smooth organic mottled goatskin/cotton translucency & save exact RGBA PNG."""
    arr = surf.toarray(colorType=sk.ColorType.kRGBA_8888_ColorType).copy()
    h, w, _ = arr.shape
    rng = np.random.default_rng(seed)
    sh, sw = max(8, h // 44), max(8, w // 44)
    low = rng.normal(0.5, 0.22, (sh, sw)).clip(0, 1)
    low_img = Image.fromarray((low * 255).astype(np.uint8), mode="L").resize((w, h), Image.Resampling.BICUBIC)
    cloud = (np.asarray(low_img, dtype=np.float32) / 255.0 - 0.5) * 2.0
    fine = rng.normal(0.0, 0.24, (h, w)).astype(np.float32)
    tex = 1.0 + strength * (0.78 * cloud + 0.22 * fine)
    mask = arr[:, :, 3] > 0
    for ch in range(3):
        vals = arr[:, :, ch].astype(np.float32) * tex
        arr[:, :, ch] = np.where(mask, np.clip(vals, 0, 255), arr[:, :, ch]).astype(np.uint8)
    Image.fromarray(arr, mode="RGBA").save(path)


def draw_brass_pin(c: sk.Canvas, x: float, y: float, r: float = 7.2):
    """Visible traditional Andhra Tholu Bommalata brass articulation pin-joint."""
    c.drawCircle(x, y, r + 2.0, fill_p(INK))
    c.drawCircle(x, y, r, fill_p(BRASS))
    c.drawCircle(x, y, r * 0.62, stroke_p(INK, 1.4))
    c.drawCircle(x - r * 0.24, y - r * 0.24, r * 0.28, fill_p(BRASS_HI))
    c.drawCircle(x, y, r * 0.16, fill_p(INK, 0.75))


def draw_filigree_arc(c: sk.Canvas, cx: float, cy: float, r: float, a0: float, a1: float,
                      n: int, dot_r: float = 2.6, color: str = "#FFF2C2", alpha: float = 0.85):
    p = fill_p(color, alpha)
    for i in range(n):
        ang = math.radians(a0 + (a1 - a0) * (i / max(1, n - 1)))
        c.drawCircle(cx + r * math.cos(ang), cy + r * math.sin(ang), dot_r, p)


def draw_filigree_line(c: sk.Canvas, x0: float, y0: float, x1: float, y1: float,
                       n: int, r: float = 2.2, color: str = "#FFF0B8", alpha: float = 0.80):
    p = fill_p(color, alpha)
    for i in range(n):
        u = i / max(1, n - 1)
        c.drawCircle(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r, p)


def draw_hanging_star(c: sk.Canvas, cx: float, cy: float, r: float, string_top: float = 0.0,
                      color: str = "#FFE9A6"):
    """Golden star visibly suspended from a thin vertical black puppetry thread."""
    c.drawLine(cx, string_top, cx, cy - r * 0.85, stroke_p("#100B12", 1.5, 0.68))
    p = sk.Path()
    for i in range(8):
        ang = math.radians(-90 + i * 45)
        rad = r if i % 2 == 0 else r * 0.38
        x, y = cx + rad * math.cos(ang), cy + rad * math.sin(ang)
        if i == 0:
            p.moveTo(x, y)
        else:
            p.lineTo(x, y)
    p.close()
    c.drawPath(p, fill_p(color, 0.94))
    c.drawPath(p, stroke_p(INK, 1.4, 0.8))
    c.drawCircle(cx, cy, max(1.6, r * 0.16), fill_p("#FFF9DD"))


def draw_hanging_crescent(c: sk.Canvas, cx: float, cy: float, r: float, string_top: float = 0.0,
                          color: str = "#FFF2C8"):
    """True vector crescent moon hung on a thin vertical puppet thread."""
    c.drawLine(cx, string_top, cx, cy - r * 0.85, stroke_p("#100B12", 1.7, 0.72))
    outer = sk.Path()
    outer.addCircle(cx, cy, r)
    inner = sk.Path()
    inner.addCircle(cx + r * 0.38, cy - r * 0.20, r * 0.84)
    crescent = sk.Op(outer, inner, sk.PathOp.kDifference_PathOp)
    c.drawPath(crescent, fill_p(color, 0.95))
    c.drawPath(crescent, stroke_p(INK, 1.8, 0.75))


def draw_hanging_cloud(c: sk.Canvas, cx: float, cy: float, w: float, string_top: float = 0.0,
                       fill_col: str = "#2A3348", trim_col: str = "#F6C453"):
    """Stylized scalloped Andhra cloud cutout hung from two thin puppet threads."""
    c.drawLine(cx - w * 0.28, string_top, cx - w * 0.28, cy - 18, stroke_p("#100B12", 1.4, 0.55))
    c.drawLine(cx + w * 0.28, string_top, cx + w * 0.28, cy - 18, stroke_p("#100B12", 1.4, 0.55))
    p = sk.Path()
    h = w * 0.28
    p.moveTo(cx - w * 0.5, cy + h * 0.35)
    p.quadTo(cx - w * 0.45, cy - h * 0.35, cx - w * 0.22, cy - h * 0.22)
    p.quadTo(cx - w * 0.06, cy - h * 0.90, cx + w * 0.14, cy - h * 0.32)
    p.quadTo(cx + w * 0.40, cy - h * 0.50, cx + w * 0.50, cy + h * 0.35)
    p.close()
    c.drawPath(p, fill_p(fill_col, 0.78))
    c.drawPath(p, stroke_p(trim_col, 1.8, 0.48))
    draw_filigree_line(c, cx - w * 0.36, cy + h * 0.16, cx + w * 0.36, cy + h * 0.16, 9, 1.8, trim_col, 0.45)


def draw_diya(c: sk.Canvas, cx: float, cy: float, s: float = 1.0, glow_a: float = 0.35):
    """Traditional glowing brass footlight oil lamp (diya)."""
    c.drawCircle(cx, cy - 26 * s, 68 * s, grad_fill_radial(
        cx, cy - 26 * s, 68 * s,
        ["#FFF4B8", "#FFAD38", "#FFAD38"], [0.0, 0.38, 1.0],
        alphas=[glow_a * 1.15, glow_a * 0.45, 0.0]
    ))
    # Brass saucer base
    bowl = sk.Path()
    bowl.moveTo(cx - 26 * s, cy)
    bowl.quadTo(cx - 18 * s, cy + 16 * s, cx, cy + 17 * s)
    bowl.quadTo(cx + 18 * s, cy + 16 * s, cx + 26 * s, cy)
    bowl.lineTo(cx + 32 * s, cy - 4 * s)
    bowl.quadTo(cx, cy + 4 * s, cx - 32 * s, cy - 4 * s)
    bowl.close()
    c.drawPath(bowl, fill_p(BRASS, 0.96))
    c.drawPath(bowl, stroke_p(INK, 2.0))
    # Flame teardrop
    fl = sk.Path()
    fl.moveTo(cx - 9 * s, cy - 6 * s)
    fl.quadTo(cx - 11 * s, cy - 24 * s, cx, cy - 40 * s)
    fl.quadTo(cx + 11 * s, cy - 24 * s, cx + 9 * s, cy - 6 * s)
    fl.close()
    c.drawPath(fl, fill_p("#FF9A1F", 0.95))
    core = sk.Path()
    core.moveTo(cx - 5 * s, cy - 8 * s)
    core.quadTo(cx - 5 * s, cy - 20 * s, cx, cy - 29 * s)
    core.quadTo(cx + 5 * s, cy - 20 * s, cx + 5 * s, cy - 8 * s)
    core.close()
    c.drawPath(core, fill_p("#FFF7CC", 0.98))


def draw_backlit_screen(c: sk.Canvas, mood: str, sun_x: float = BG_W * 0.5,
                        sun_y: float = BG_H * 0.36, rays_alpha: float = 0.08, seed: int = 1):
    """Vertical 9:16 stretched-cotton backlit screen with subtle oil-lamp rays & weave."""
    pal = MOOD_PALETTES[mood]
    p = sk.Paint()
    p.setShader(sk.GradientShader.MakeRadial(
        (sun_x, sun_y), BG_H * 0.62,
        [hx(pal["highlight"], 1.0), hx(pal["center"], 1.0), hx(pal["mid"], 1.0), hx(pal["edge"], 1.0)],
        [0.0, 0.22, 0.56, 1.0]
    ))
    c.drawRect(sk.Rect.MakeWH(BG_W, BG_H), p)
    # Subtle radial backlight rays
    for i in range(-12, 13):
        a = math.radians(i * 15.0)
        path = sk.Path()
        path.moveTo(sun_x, sun_y)
        r = 1900
        path.lineTo(sun_x + r * math.sin(a - 0.032), sun_y + r * math.cos(a - 0.032))
        path.lineTo(sun_x + r * math.sin(a + 0.032), sun_y + r * math.cos(a + 0.032))
        path.close()
        c.drawPath(path, fill_p(pal["highlight"], rays_alpha * (0.42 if i % 2 else 1.0)))
    # Subtle cotton cloth weave
    wp = stroke_p("#1F150C", 0.65, 0.045)
    for y in range(0, BG_H, 12):
        c.drawLine(0, y, BG_W, y, wp)
    for x in range(0, BG_W, 14):
        c.drawLine(x, 0, x, BG_H, wp)
    # Ambient illuminated cotton specks
    rng = random.Random(seed)
    for _ in range(70):
        mx = rng.uniform(60, BG_W - 60)
        my = rng.uniform(140, BG_H - 220)
        c.drawCircle(mx, my, rng.uniform(1.4, 3.8), fill_p(pal["highlight"], rng.uniform(0.14, 0.36)))


def draw_vertical_theatre_frame(c: sk.Canvas, mood: str, night_props: bool = True, seed: int = 10):
    """Symmetrical Andhra shadow-theatre valance, side pillars, hanging sky & diya footlights."""
    pal = MOOD_PALETTES[mood]
    # Hanging stars / moon / clouds anchored behind top valance
    if night_props:
        rng = random.Random(seed)
        star_xs = [180, 310, 440, 745, 875, 1005]
        for sx in star_xs:
            sy = rng.uniform(210, 410)
            sr = rng.uniform(12, 21)
            draw_hanging_star(c, sx, sy, sr, string_top=80, color=pal["accent1"])
        draw_hanging_crescent(c, 920, 290, 44, string_top=80, color=pal["highlight"])
        draw_hanging_cloud(c, 260, 340, 200, string_top=80, fill_col=pal["mid"], trim_col=pal["trim"])
        draw_hanging_cloud(c, 940, 460, 175, string_top=80, fill_col=pal["mid"], trim_col=pal["trim"])

    # Side carved temple pillars (thin so central 1080x1350 stays generous!)
    pw = 58
    for px in (0, BG_W - pw):
        c.drawRect(sk.Rect.MakeXYWH(px, 0, pw, BG_H), fill_p(pal["arch"], 0.94))
        edge_x = px + pw if px == 0 else px
        c.drawLine(edge_x, 0, edge_x, BG_H, stroke_p(pal["trim"], 2.4, 0.50))
        for y in range(210, BG_H - 260, 105):
            cx = px + pw * 0.5
            c.drawOval(sk.Rect.MakeXYWH(cx - 14, y, 28, 52), stroke_p(pal["trim"], 1.5, 0.45))
            c.drawCircle(cx, y + 26, 4.8, fill_p(pal["highlight"], 0.50))

    # Top scalloped curtain valance (0%–10% height)
    p = sk.Path()
    p.moveTo(0, 0)
    p.lineTo(BG_W, 0)
    p.lineTo(BG_W, 138)
    n_scallops = 8
    step = BG_W / n_scallops
    for i in range(n_scallops, 0, -1):
        x1 = i * step
        x0 = (i - 1) * step
        p.quadTo((x0 + x1) * 0.5, 202, x0, 138)
    p.close()
    c.drawPath(p, fill_p(pal["arch"], 0.97))
    c.drawPath(p, stroke_p(pal["trim"], 2.8, 0.65))
    for i in range(n_scallops):
        cx = (i + 0.5) * step
        c.drawCircle(cx, 152, 5.2, fill_p(pal["highlight"], 0.85))
        c.drawCircle(cx - 22, 126, 2.8, fill_p(pal["trim"], 0.72))
        c.drawCircle(cx + 22, 126, 2.8, fill_p(pal["trim"], 0.72))

    # Bottom wooden stage apron + perforated border + 5 glowing footlight diyas
    floor_y = 1710
    c.drawRect(sk.Rect.MakeXYWH(0, floor_y, BG_W, BG_H - floor_y), fill_p(pal["arch"], 0.97))
    c.drawLine(0, floor_y, BG_W, floor_y, stroke_p(pal["trim"], 2.8, 0.58))
    draw_filigree_line(c, 70, floor_y + 18, BG_W - 70, floor_y + 18, 42, 2.5, pal["highlight"], 0.50)
    for dx in (210, 400, 594, 788, 978):
        draw_diya(c, dx, floor_y + 115, s=1.08, glow_a=0.34)


def draw_temple_arch(c: sk.Canvas, cx: float, top_y: float, w: float, h: float,
                     fill_col: str, trim_col: str):
    """Ornate South Indian kirtimukha / lotus temple arch framing central hero stage."""
    hw = w * 0.5
    p = sk.Path()
    p.moveTo(cx - hw, top_y + h)
    p.lineTo(cx - hw, top_y + h * 0.34)
    p.cubicTo(cx - hw, top_y + h * 0.08, cx - hw * 0.35, top_y + 34, cx, top_y)
    p.cubicTo(cx + hw * 0.35, top_y + 34, cx + hw, top_y + h * 0.08, cx + hw, top_y + h * 0.34)
    p.lineTo(cx + hw, top_y + h)
    c.drawPath(p, stroke_p(fill_col, 24.0, 0.85))
    c.drawPath(p, stroke_p(trim_col, 3.0, 0.72))
    # Perforated lotus scallops around upper arch
    for i in range(19):
        u = i / 18.0
        ang = math.radians(190 + u * 160)
        rx, ry = hw + 2, h * 0.28
        ax = cx + rx * math.cos(ang)
        ay = top_y + h * 0.28 + ry * math.sin(ang)
        c.drawCircle(ax, ay, 4.0, fill_p("#FFF0BE", 0.78))
    # Top finial kalasha
    fin = sk.Path()
    fin.moveTo(cx - 22, top_y + 12)
    fin.quadTo(cx - 9, top_y - 28, cx, top_y - 46)
    fin.quadTo(cx + 9, top_y - 28, cx + 22, top_y + 12)
    fin.close()
    c.drawPath(fin, fill_p(trim_col, 0.90))
    c.drawPath(fin, stroke_p(INK, 2.0))


def draw_mountains(c: sk.Canvas, base_y: float, height: float, color: str, alpha: float = 0.86,
                   seed: int = 3, rim_color: str | None = None):
    rng = random.Random(seed)
    p = sk.Path()
    p.moveTo(-40, BG_H)
    p.lineTo(-40, base_y)
    xs = np.linspace(-40, BG_W + 40, 16)
    pts = [(float(x), float(base_y - abs(math.sin(i * 0.78 + seed)) * height * rng.uniform(0.55, 1.05)))
           for i, x in enumerate(xs)]
    for i in range(len(pts) - 1):
        mx, my = 0.5 * (pts[i][0] + pts[i + 1][0]), 0.5 * (pts[i][1] + pts[i + 1][1])
        p.quadTo(pts[i][0], pts[i][1], mx, my)
    p.lineTo(BG_W + 40, base_y)
    p.lineTo(BG_W + 40, BG_H)
    p.close()
    c.drawPath(p, fill_p(color, alpha))
    if rim_color:
        rim = sk.Path()
        rim.moveTo(*pts[0])
        for i in range(len(pts) - 1):
            mx, my = 0.5 * (pts[i][0] + pts[i + 1][0]), 0.5 * (pts[i][1] + pts[i + 1][1])
            rim.quadTo(pts[i][0], pts[i][1], mx, my)
        c.drawPath(rim, stroke_p(rim_color, 2.8, 0.50))


def draw_gopuram(c: sk.Canvas, cx: float, base_y: float, s: float, fill: str, trim: str):
    """South Indian temple gopuram silhouette with backlit perforated windows."""
    c.save()
    c.translate(cx, base_y)
    c.scale(s, s)
    tiers = 6
    for i in range(tiers):
        w = 240 - i * 30
        h = 52
        y = -130 - i * 50
        c.drawRect(sk.Rect.MakeXYWH(-w * 0.5, y, w, h), fill_p(fill, 0.94))
        c.drawRect(sk.Rect.MakeXYWH(-w * 0.5 - 6, y - 5, w + 12, 8), fill_p(trim, 0.48))
        for j in range(-int(w // 52), int(w // 52) + 1):
            c.drawRect(sk.Rect.MakeXYWH(j * 38 - 5, y + 16, 10, 22), fill_p("#FFE89C", 0.68))
    fin = sk.Path()
    fin.moveTo(-28, -130 - tiers * 50)
    fin.quadTo(-10, -176 - tiers * 50, 0, -206 - tiers * 50)
    fin.quadTo(10, -176 - tiers * 50, 28, -130 - tiers * 50)
    fin.close()
    c.drawPath(fin, fill_p(trim, 0.85))
    c.drawRect(sk.Rect.MakeXYWH(-165, -130, 330, 130), fill_p(fill, 0.96))
    c.drawRect(sk.Rect.MakeXYWH(-42, -92, 84, 92), fill_p("#FFD870", 0.72))
    c.restore()


def draw_solar_mandala(c: sk.Canvas, cx: float, cy: float, r: float, color: str = "#FFF2BE",
                       alpha: float = 0.55):
    """Perforated cosmic Navagraha / solar wheel behind backlit deity scenes."""
    c.drawCircle(cx, cy, r, fill_p(color, alpha * 0.35))
    c.drawCircle(cx, cy, r, stroke_p(color, 3.0, alpha))
    c.drawCircle(cx, cy, r * 0.82, stroke_p(color, 1.8, alpha * 0.85))
    draw_filigree_arc(c, cx, cy, r * 0.91, 0, 360, 48, 3.2, color, alpha)
    draw_filigree_arc(c, cx, cy, r * 0.68, 0, 360, 24, 2.8, color, alpha * 0.8)
    for i in range(12):
        ang = math.radians(i * 30)
        x0, y0 = cx + r * 0.82 * math.cos(ang), cy + r * 0.82 * math.sin(ang)
        x1, y1 = cx + r * 1.18 * math.cos(ang), cy + r * 1.18 * math.sin(ang)
        c.drawLine(x0, y0, x1, y1, stroke_p(color, 2.6, alpha * 0.75))
        # Lotus ray tip
        c.drawCircle(x1, y1, 5.5, fill_p(color, alpha * 0.85))
