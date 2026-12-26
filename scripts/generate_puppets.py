"""Generate custom articulated Andhra Tholu Bommalata leather shadow-puppets
for the Lord Shani vertical 9:16 film using Skia (skia-python).
Each puppet has:
  - Translucent stained goatskin body PNG (with alpha + organic leather texture)
  - Separate articulated right/front forearm+prop PNG for real brass pin-joint motion!
  - Crisp dark outlines (#1B111C), perforated filigree patterns, ornate crowns/jewelry
  - Visible circular brass pin-joints (#D4A853 / #FCE29A) at neck, shoulders, elbows, wrists, waist, hips
  - Metadata JSON inside shani_project/characters/<id>.json + identity.lock
"""
import json
import math
from pathlib import Path
import skia as sk
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from art_helpers import (
    INK, BRASS, BRASS_HI, GOLD, SAFFRON, CRIMSON, EMBER, EMERALD, INDIGO, CYAN,
    TURQUOISE, ROSE, SILVER, IVORY,
    hx, fill_p, stroke_p, grad_fill_radial, grad_fill_linear,
    save_textured_rgba, draw_brass_pin, draw_filigree_arc, draw_filigree_line
)

PROJ = ROOT / "shani_project"
PUP_DIR = PROJ / "art" / "puppets"
CHARS_DIR = PROJ / "characters"
PUP_DIR.mkdir(parents=True, exist_ok=True)
CHARS_DIR.mkdir(parents=True, exist_ok=True)

PW, PH = 640, 920  # generous transparent canvas for tall vertical puppets


def draw_crown_kireetam(c: sk.Canvas, cx: float, base_y: float, w: float, h: float,
                        main_col: str, trim_col: str = GOLD, jewel_col: str = CRIMSON):
    """Ornate tiered Andhra Tholu Bommalata crown with perforated gold filigree."""
    # Base band
    c.drawRoundRect(sk.Rect.MakeXYWH(cx - w * 0.56, base_y - 18, w * 1.12, 22), 6, 6, fill_p(trim_col))
    c.drawRoundRect(sk.Rect.MakeXYWH(cx - w * 0.56, base_y - 18, w * 1.12, 22), 6, 6, stroke_p(INK, 2.5))
    draw_filigree_line(c, cx - w * 0.44, base_y - 7, cx + w * 0.44, base_y - 7, 7, 2.2, "#FFF6D6", 0.9)
    # 3 stepped dome tiers
    for i in range(3):
        tw = w * (0.92 - i * 0.24)
        th = h * (0.34 - i * 0.05)
        ty = base_y - 18 - sum(h * (0.34 - j * 0.05) for j in range(i + 1))
        p = sk.Path()
        p.moveTo(cx - tw * 0.52, ty + th)
        p.quadTo(cx - tw * 0.46, ty + th * 0.2, cx, ty)
        p.quadTo(cx + tw * 0.46, ty + th * 0.2, cx + tw * 0.52, ty + th)
        p.close()
        c.drawPath(p, fill_p(main_col if i % 2 == 0 else trim_col))
        c.drawPath(p, stroke_p(INK, 2.5))
        draw_filigree_line(c, cx - tw * 0.34, ty + th * 0.68, cx + tw * 0.34, ty + th * 0.68,
                           max(3, 6 - i), 2.0, "#FFF2C2", 0.85)
    # Finial kalasha spire
    top_y = base_y - 18 - h * 0.87
    spire = sk.Path()
    spire.moveTo(cx - 10, top_y + 4)
    spire.quadTo(cx - 4, top_y - 26, cx, top_y - 40)
    spire.quadTo(cx + 4, top_y - 26, cx + 10, top_y + 4)
    spire.close()
    c.drawPath(spire, fill_p(trim_col))
    c.drawPath(spire, stroke_p(INK, 2.2))
    # Central crown ruby/gem
    c.drawCircle(cx, base_y - 34, 8.0, fill_p(jewel_col))
    c.drawCircle(cx, base_y - 34, 8.0, stroke_p(INK, 1.8))
    c.drawCircle(cx - 2.2, base_y - 36.2, 2.4, fill_p("#FFFFFF", 0.78))


def draw_almond_eye(c: sk.Canvas, x: float, y: float, w: float = 28, facing: int = 1,
                    iris_col: str = "#1A1216", glow_col: str | None = None):
    """Expressive stylized Tholu Bommalata almond eye in profile/3/4."""
    p = sk.Path()
    p.moveTo(x - w * 0.5, y)
    p.quadTo(x, y - w * 0.42, x + w * 0.5, y + 1)
    p.quadTo(x, y + w * 0.30, x - w * 0.5, y)
    p.close()
    c.drawPath(p, fill_p(glow_col if glow_col else "#FFF6DF"))
    c.drawPath(p, stroke_p(INK, 2.6))
    c.drawCircle(x + facing * 3.5, y - 0.5, w * 0.21, fill_p(iris_col))
    c.drawCircle(x + facing * 5.2, y - 2.8, w * 0.07, fill_p("#FFFFFF", 0.9))
    # Dramatic curved eyebrow
    brow = sk.Path()
    brow.moveTo(x - w * 0.62, y - w * 0.36)
    brow.quadTo(x, y - w * 0.68, x + w * 0.58, y - w * 0.32)
    c.drawPath(brow, stroke_p(INK, 3.4))


def draw_profile_head(c: sk.Canvas, cx: float, cy: float, skin: str, tilak_col: str = GOLD,
                      earring_col: str = GOLD, eye_glow: str | None = None, scale: float = 1.0,
                      smile: bool = False):
    """Classic stylized side-profile leather puppet head facing RIGHT (+1)."""
    c.save()
    c.translate(cx, cy)
    c.scale(scale, scale)
    head = sk.Path()
    head.moveTo(-42, -38)
    head.quadTo(-46, 26, -12, 52)
    head.quadTo(12, 62, 34, 54)   # jaw/chin
    head.lineTo(44, 34)           # lips
    head.lineTo(38, 26)
    head.lineTo(54, 16)           # sharp classical nose
    head.lineTo(38, -2)           # nose bridge
    head.quadTo(40, -34, 12, -52) # forehead
    head.quadTo(-20, -60, -42, -38)
    head.close()
    c.drawPath(head, fill_p(skin))
    c.drawPath(head, stroke_p(INK, 3.0))
    # Soft backlit cheek warmth
    c.drawOval(sk.Rect.MakeXYWH(-10, 6, 30, 22), fill_p("#FFFFFF", 0.10))
    # Eye
    draw_almond_eye(c, 16, -8, 28, facing=1, glow_col=eye_glow)
    # Tilak / forehead mark
    c.drawOval(sk.Rect.MakeXYWH(28, -32, 9, 14), fill_p(tilak_col))
    # Mouth
    mp = sk.Path()
    mp.moveTo(28, 36)
    mp.quadTo(36, 40 if smile else 36, 42, 33)
    c.drawPath(mp, stroke_p(INK, 2.2))
    # Ornate ear disc / kundala
    c.drawCircle(-14, 18, 12, fill_p(earring_col))
    c.drawCircle(-14, 18, 12, stroke_p(INK, 2.2))
    c.drawCircle(-14, 18, 4.5, fill_p("#FFF4C8", 0.9))
    c.restore()


def draw_beaded_necklace(c: sk.Canvas, cx: float, cy: float, rx: float, ry: float,
                         color: str = GOLD, accent: str = CRIMSON, n: int = 11):
    arc = sk.Path()
    arc.addArc(sk.Rect.MakeXYWH(cx - rx, cy - ry, rx * 2, ry * 2), 18, 144)
    c.drawPath(arc, stroke_p(INK, 5.5))
    c.drawPath(arc, stroke_p(color, 3.2))
    for i in range(n):
        ang = math.radians(24 + i * (132 / max(1, n - 1)))
        x = cx + rx * math.cos(ang)
        y = cy + ry * math.sin(ang)
        r = 7.5 if i == n // 2 else 4.8
        c.drawCircle(x, y, r, fill_p(accent if i == n // 2 else color))
        c.drawCircle(x, y, r, stroke_p(INK, 1.5))


def draw_prabhavali_halo(c: sk.Canvas, cx: float, cy: float, r: float, main_col: str,
                         dot_col: str = "#FFF4C8", rays: int = 16):
    """Perforated leather halo ring behind deity's head."""
    c.drawCircle(cx, cy, r, fill_p(main_col, 0.30))
    c.drawCircle(cx, cy, r, stroke_p(main_col, 4.5, 0.92))
    c.drawCircle(cx, cy, r * 0.85, stroke_p(INK, 2.2, 0.85))
    draw_filigree_arc(c, cx, cy, r * 0.92, 0, 360, 32, 3.0, dot_col, 0.90)
    for i in range(rays):
        ang = math.radians(i * (360 / rays))
        p = sk.Path()
        bx, by = cx + r * 0.98 * math.cos(ang), cy + r * 0.98 * math.sin(ang)
        lx, ly = cx + r * 1.18 * math.cos(ang), cy + r * 1.18 * math.sin(ang)
        ox, oy = -math.sin(ang) * 7, math.cos(ang) * 7
        p.moveTo(bx - ox, by - oy)
        p.lineTo(lx, ly)
        p.lineTo(bx + ox, by + oy)
        p.close()
        c.drawPath(p, fill_p(main_col, 0.88))
        c.drawPath(p, stroke_p(INK, 1.5, 0.8))


def draw_dhoti_legs(c: sk.Canvas, cx: float, waist_y: float, dhoti_col: str, border_col: str,
                    skin: str, scale: float = 1.0, stride: float = 0.0):
    """Traditional flared Andhra leather puppet dhoti + ankles + bare profile feet."""
    c.save()
    c.translate(cx, waist_y)
    c.scale(scale, scale)
    # Waist sash / kamarbandh
    # Skirt / dhoti panels
    sk_p = sk.Path()
    sk_p.moveTo(-58, 0)
    sk_p.quadTo(-74 - stride * 20, 145, -82 - stride * 26, 265)
    sk_p.quadTo(-20, 286, 86 + stride * 26, 262)
    sk_p.quadTo(76 + stride * 20, 145, 58, 0)
    sk_p.close()
    c.drawPath(sk_p, fill_p(dhoti_col))
    c.drawPath(sk_p, stroke_p(INK, 3.2))
    # Pleat lines
    for px in (-40, -14, 14, 42):
        c.drawLine(px * 0.72, 16, px * 1.15, 258, stroke_p(INK, 1.8, 0.52))
    # Perforated gold lower border
    bdr = sk.Path()
    bdr.moveTo(-79 - stride * 24, 232)
    bdr.quadTo(0, 252, 82 + stride * 24, 228)
    bdr.lineTo(86 + stride * 26, 262)
    bdr.quadTo(-20, 286, -82 - stride * 26, 265)
    bdr.close()
    c.drawPath(bdr, fill_p(border_col))
    c.drawPath(bdr, stroke_p(INK, 2.2))
    draw_filigree_line(c, -66, 248, 70, 245, 13, 2.5, "#FFF4C8", 0.90)
    # Front sash hanging down center
    sash = sk.Path()
    sash.moveTo(-22, 6)
    sash.lineTo(22, 6)
    sash.lineTo(28, 200)
    sash.lineTo(0, 228)
    sash.lineTo(-28, 200)
    sash.close()
    c.drawPath(sash, fill_p(border_col, 0.94))
    c.drawPath(sash, stroke_p(INK, 2.2))
    draw_filigree_line(c, 0, 28, 0, 198, 9, 2.4, "#FFF4C8", 0.85)
    # Waist belt
    c.drawRoundRect(sk.Rect.MakeXYWH(-64, -14, 128, 28), 10, 10, fill_p(border_col))
    c.drawRoundRect(sk.Rect.MakeXYWH(-64, -14, 128, 28), 10, 10, stroke_p(INK, 2.8))
    draw_filigree_line(c, -48, 0, 48, 0, 7, 2.6, "#FFF4C8", 0.92)
    # Profile feet peeking beneath dhoti
    for fx in (-38 - stride * 12, 34 + stride * 16):
        foot = sk.Path()
        foot.moveTo(fx - 14, 262)
        foot.lineTo(fx - 14, 294)
        foot.quadTo(fx + 14, 304, fx + 44, 296)
        foot.quadTo(fx + 42, 282, fx + 12, 276)
        foot.lineTo(fx + 10, 262)
        foot.close()
        c.drawPath(foot, fill_p(skin))
        c.drawPath(foot, stroke_p(INK, 2.6))
        # Anklet
        c.drawRect(sk.Rect.MakeXYWH(fx - 15, 272, 28, 7), fill_p(GOLD))
        c.drawRect(sk.Rect.MakeXYWH(fx - 15, 272, 28, 7), stroke_p(INK, 1.5))
    c.restore()


def draw_torso(c: sk.Canvas, cx: float, top_y: float, skin: str, ornament: str = GOLD,
               accent: str = CRIMSON, broad: float = 1.0, saree_drape: str | None = None):
    """Articulated chest/torso silhouette with sacred thread, jewelry & optional saree blouse."""
    hw = 68 * broad
    p = sk.Path()
    p.moveTo(cx - hw, top_y)
    p.lineTo(cx + hw, top_y)
    p.quadTo(cx + hw * 0.92, top_y + 92, cx + 52 * broad, top_y + 150)
    p.lineTo(cx - 52 * broad, top_y + 150)
    p.quadTo(cx - hw * 0.92, top_y + 92, cx - hw, top_y)
    p.close()
    c.drawPath(p, fill_p(skin))
    c.drawPath(p, stroke_p(INK, 3.2))
    if saree_drape:
        # Angavastram / saree diagonal drape across chest
        dr = sk.Path()
        dr.moveTo(cx - hw * 0.92, top_y + 4)
        dr.lineTo(cx - hw * 0.16, top_y + 4)
        dr.lineTo(cx + 52 * broad, top_y + 148)
        dr.lineTo(cx - 24 * broad, top_y + 148)
        dr.close()
        c.drawPath(dr, fill_p(saree_drape, 0.92))
        c.drawPath(dr, stroke_p(INK, 2.2))
        draw_filigree_line(c, cx - hw * 0.55, top_y + 18, cx + 16 * broad, top_y + 132, 7, 2.3, "#FFF2BE", 0.85)
    # Shoulder epaulets
    for side in (-1, 1):
        c.drawOval(sk.Rect.MakeXYWH(cx + side * hw * 0.92 - 18, top_y - 10, 36, 26), fill_p(ornament))
        c.drawOval(sk.Rect.MakeXYWH(cx + side * hw * 0.92 - 18, top_y - 10, 36, 26), stroke_p(INK, 2.0))
    # Neck & chest jewelry (overlaps smoothly behind jaw and shoulders!)
    c.drawRect(sk.Rect.MakeXYWH(cx - 22, top_y - 44, 44, 52), fill_p(skin))
    c.drawRect(sk.Rect.MakeXYWH(cx - 22, top_y - 44, 44, 52), stroke_p(INK, 2.5))
    draw_beaded_necklace(c, cx, top_y + 4, 42 * broad, 32, ornament, accent, 9)
    draw_beaded_necklace(c, cx, top_y + 16, 54 * broad, 62, ornament, accent, 13)


def draw_back_arm(c: sk.Canvas, sx: float, sy: float, skin: str, angle_deg: float = -22,
                  length: float = 112, prop: str | None = None):
    """Static rear arm + optional held sacred emblem/weapon."""
    c.save()
    c.translate(sx, sy)
    c.rotate(angle_deg)
    # Upper arm
    c.drawRoundRect(sk.Rect.MakeXYWH(-14, -10, 28, length), 12, 12, fill_p(skin))
    c.drawRoundRect(sk.Rect.MakeXYWH(-14, -10, 28, length), 12, 12, stroke_p(INK, 2.8))
    # Armlet
    c.drawRect(sk.Rect.MakeXYWH(-16, 26, 32, 11), fill_p(GOLD))
    c.drawRect(sk.Rect.MakeXYWH(-16, 26, 32, 11), stroke_p(INK, 1.8))
    # Forearm bent forward
    c.translate(0, length - 12)
    c.rotate(-64)
    c.drawRoundRect(sk.Rect.MakeXYWH(-12, -8, 24, length * 0.92), 11, 11, fill_p(skin))
    c.drawRoundRect(sk.Rect.MakeXYWH(-12, -8, 24, length * 0.92), 11, 11, stroke_p(INK, 2.6))
    # Wrist bangle + palm
    c.drawRect(sk.Rect.MakeXYWH(-14, length * 0.72, 28, 10), fill_p(GOLD))
    c.drawRect(sk.Rect.MakeXYWH(-14, length * 0.72, 28, 10), stroke_p(INK, 1.6))
    c.drawCircle(0, length * 0.92, 14, fill_p(skin))
    c.drawCircle(0, length * 0.92, 14, stroke_p(INK, 2.2))
    draw_brass_pin(c, 0, length * 0.80, 5.2)  # wrist pin
    c.translate(0, length * 0.92)
    # Undo arm rotation so sacred weapons/emblems stand majestically upright!
    c.rotate(64 - angle_deg)
    if prop == "trishul":
        draw_trishul(c, 0, -18, 280, GOLD)
    elif prop == "danda":
        draw_shani_danda(c, 0, -16, 285)
    elif prop == "lotus":
        draw_lotus_prop(c, 0, -24, 34, "#F2798F")
    elif prop == "gada":
        draw_gada(c, 0, -10, 210, GOLD)
    elif prop == "sword":
        draw_curved_sword(c, 0, -6, 195)
    elif prop == "pasha":
        draw_pasha_noose(c, 0, -12)
    c.restore()
    draw_brass_pin(c, sx, sy, 7.2)


def draw_trishul(c: sk.Canvas, x: float, y: float, h: float, col: str = GOLD):
    c.drawLine(x, y + h * 0.48, x, y - h * 0.65, stroke_p(INK, 9.0))
    c.drawLine(x, y + h * 0.48, x, y - h * 0.65, stroke_p(col, 5.0))
    ty = y - h * 0.56
    # Three prongs
    for side in (-1, 1):
        p = sk.Path()
        p.moveTo(x, ty + 20)
        p.quadTo(x + side * 34, ty + 8, x + side * 30, ty - 42)
        c.drawPath(p, stroke_p(INK, 8.5))
        c.drawPath(p, stroke_p(col, 4.5))
    mid = sk.Path()
    mid.moveTo(x - 10, ty + 8)
    mid.lineTo(x, ty - 68)
    mid.lineTo(x + 10, ty + 8)
    mid.close()
    c.drawPath(mid, fill_p(col))
    c.drawPath(mid, stroke_p(INK, 2.2))


def draw_shani_danda(c: sk.Canvas, x: float, y: float, h: float):
    """Lord Shani's iron-and-gold justice staff crowned with dark sapphire ring."""
    c.drawLine(x, y + h * 0.55, x, y - h * 0.62, stroke_p(INK, 10.5))
    c.drawLine(x, y + h * 0.55, x, y - h * 0.62, stroke_p("#4C6B94", 5.5))
    ty = y - h * 0.65
    c.drawCircle(x, ty, 24, fill_p("#1B263B"))
    c.drawCircle(x, ty, 24, stroke_p(GOLD, 4.2))
    c.drawCircle(x, ty, 11, fill_p("#4EA8DE"))
    draw_filigree_arc(c, x, ty, 24, 0, 360, 10, 2.2, "#FFF4C8", 0.9)


def draw_lotus_prop(c: sk.Canvas, x: float, y: float, r: float, col: str = "#F2798F"):
    c.drawLine(x, y + r * 1.4, x, y + r * 0.3, stroke_p("#2A7B48", 5.0))
    for ang in (-48, -24, 0, 24, 48):
        c.save()
        c.translate(x, y)
        c.rotate(ang)
        p = sk.Path()
        p.moveTo(0, r * 0.35)
        p.quadTo(-r * 0.34, -r * 0.35, 0, -r)
        p.quadTo(r * 0.34, -r * 0.35, 0, r * 0.35)
        p.close()
        c.drawPath(p, fill_p(col))
        c.drawPath(p, stroke_p(INK, 1.8))
        c.restore()


def draw_gada(c: sk.Canvas, x: float, y: float, h: float, col: str = GOLD):
    """Lord Hanuman's ornate golden mace."""
    c.drawLine(x, y + h * 0.30, x, y - h * 0.68, stroke_p(INK, 11.0))
    c.drawLine(x, y + h * 0.30, x, y - h * 0.68, stroke_p(col, 6.2))
    cy = y - h * 0.72
    c.drawOval(sk.Rect.MakeXYWH(x - 36, cy - 42, 72, 84), fill_p(col))
    c.drawOval(sk.Rect.MakeXYWH(x - 36, cy - 42, 72, 84), stroke_p(INK, 3.0))
    draw_filigree_arc(c, x, cy, 28, 0, 360, 12, 2.8, "#FFF4C8", 0.9)
    # Finial
    fin = sk.Path()
    fin.moveTo(x - 10, cy - 42)
    fin.lineTo(x, cy - 68)
    fin.lineTo(x + 10, cy - 42)
    fin.close()
    c.drawPath(fin, fill_p(col))
    c.drawPath(fin, stroke_p(INK, 2.0))


def draw_curved_sword(c: sk.Canvas, x: float, y: float, length: float):
    blade = sk.Path()
    blade.moveTo(x - 8, y)
    blade.quadTo(x - 24, y - length * 0.55, x + 24, y - length)
    blade.quadTo(x + 2, y - length * 0.52, x + 10, y)
    blade.close()
    c.drawPath(blade, fill_p("#D9E4EC"))
    c.drawPath(blade, stroke_p(INK, 2.4))
    c.drawRoundRect(sk.Rect.MakeXYWH(x - 24, y - 6, 48, 12), 4, 4, fill_p(GOLD))
    c.drawRoundRect(sk.Rect.MakeXYWH(x - 24, y - 6, 48, 12), 4, 4, stroke_p(INK, 1.8))


def draw_pasha_noose(c: sk.Canvas, x: float, y: float):
    c.drawOval(sk.Rect.MakeXYWH(x - 28, y - 66, 56, 72), stroke_p(INK, 8.5))
    c.drawOval(sk.Rect.MakeXYWH(x - 28, y - 66, 56, 72), stroke_p(GOLD, 4.5))
    draw_filigree_arc(c, x, y - 30, 28, 0, 360, 12, 2.0, "#FFF4C8", 0.85)


def make_articulated_front_arm(skin: str, bangle: str = GOLD, prop: str | None = None,
                               out_path: Path | None = None) -> tuple[int, int]:
    """Build a separate hinged front-arm PNG layer pivoted at the shoulder (80, 70)."""
    aw, ah = 260, 360
    px, py = 80, 80
    surf = sk.Surface(aw, ah)
    c = surf.getCanvas()
    c.save()
    c.translate(px, py)
    # Upper arm slightly forward
    c.rotate(-14)
    c.drawRoundRect(sk.Rect.MakeXYWH(-14, -10, 28, 108), 12, 12, fill_p(skin))
    c.drawRoundRect(sk.Rect.MakeXYWH(-14, -10, 28, 108), 12, 12, stroke_p(INK, 2.8))
    c.drawRect(sk.Rect.MakeXYWH(-16, 26, 32, 11), fill_p(bangle))
    c.drawRect(sk.Rect.MakeXYWH(-16, 26, 32, 11), stroke_p(INK, 1.8))
    # Forearm raised expressively (abhaya / gesture)
    c.translate(0, 96)
    c.rotate(-72)
    c.drawRoundRect(sk.Rect.MakeXYWH(-12, -8, 24, 96), 11, 11, fill_p(skin))
    c.drawRoundRect(sk.Rect.MakeXYWH(-12, -8, 24, 96), 11, 11, stroke_p(INK, 2.6))
    c.drawRect(sk.Rect.MakeXYWH(-14, 70, 28, 10), fill_p(bangle))
    c.drawRect(sk.Rect.MakeXYWH(-14, 70, 28, 10), stroke_p(INK, 1.6))
    # Stylized palm
    palm = sk.Path()
    palm.moveTo(-10, 84)
    palm.quadTo(-16, 104, -6, 118)
    palm.quadTo(8, 122, 16, 106)
    palm.quadTo(16, 90, 10, 84)
    palm.close()
    c.drawPath(palm, fill_p(skin))
    c.drawPath(palm, stroke_p(INK, 2.2))
    draw_brass_pin(c, 0, 74, 5.2)  # wrist pin
    if prop == "trishul":
        c.translate(4, 96)
        c.rotate(86)
        draw_trishul(c, 0, 0, 250, GOLD)
    elif prop == "danda":
        c.translate(4, 96)
        c.rotate(86)
        draw_shani_danda(c, 0, 0, 260)
    elif prop == "gada":
        c.translate(4, 96)
        c.rotate(86)
        draw_gada(c, 0, 0, 195, GOLD)
    c.restore()
    # Elbow pin + shoulder pin
    draw_brass_pin(c, px + 23, py + 93, 6.2)
    draw_brass_pin(c, px, py, 7.6)
    if out_path:
        save_textured_rgba(surf, out_path, seed=abs(hash(out_path.name)) % 9999, strength=0.05)
    return (px, py)


def save_character(cid: str, name: str, surf: sk.Surface, shoulder_pt: tuple[int, int],
                   arm_skin: str, arm_prop: str | None = None, scale: float = 1.0,
                   rod_head_pt: tuple[int, int] = (320, 175)):
    """Save body PNG + optional articulated front arm PNG + JSON metadata."""
    body_path = PUP_DIR / f"{cid}_body.png"
    arm_path = PUP_DIR / f"{cid}_arm.png"
    save_textured_rgba(surf, body_path, seed=abs(hash(cid)) % 9999, strength=0.055)
    arm_piv = make_articulated_front_arm(arm_skin, GOLD, arm_prop, arm_path)
    meta = {
        "id": cid,
        "name": name,
        "scale": scale,
        "pivot": [320, 845],
        "shoulder_attach": list(shoulder_pt),
        "rod_head": list(rod_head_pt),
        "layers": [
            {"id": "body", "file": f"puppets/{body_path.name}", "pivot": [320, 845]},
            {"id": "front_arm", "file": f"puppets/{arm_path.name}", "pivot": list(arm_piv)},
        ],
    }
    (CHARS_DIR / f"{cid}.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return meta


def finalize_joints(c: sk.Canvas, cx: float, neck_y: float, shoulder_y: float,
                    waist_y: float, broad: float = 1.0):
    draw_brass_pin(c, cx, neck_y, 6.2)
    draw_brass_pin(c, cx - 64 * broad, shoulder_y, 7.2)
    draw_brass_pin(c, cx, waist_y, 7.8)
    draw_brass_pin(c, cx - 28 * broad, waist_y + 110, 6.2)
    draw_brass_pin(c, cx + 28 * broad, waist_y + 110, 6.2)


def build_shani():
    """Lord Shani — obsidian-indigo leather, sapphire aura, gold filigree, justice staff."""
    surf = sk.Surface(PW, PH)
    c = surf.getCanvas()
    cx = 320
    draw_prabhavali_halo(c, cx, 265, 138, "#4EA8DE", "#FFE8A8", rays=18)
    draw_dhoti_legs(c, cx, 555, "#1E2C47", GOLD, "#28354E", scale=1.02)
    draw_back_arm(c, cx + 68, 412, "#28354E", angle_deg=-18, prop="danda")
    draw_torso(c, cx, 395, "#28354E", GOLD, "#4EA8DE", broad=1.06, saree_drape="#1B3C59")
    # Dark celestial blue-black halo sash
    draw_profile_head(c, cx + 4, 298, "#2C3A57", tilak_col="#4EA8DE", earring_col=GOLD,
                      eye_glow="#DFF4FF", scale=1.02)
    draw_crown_kireetam(c, cx, 250, 108, 128, "#18243A", GOLD, "#4EA8DE")
    finalize_joints(c, cx, 376, 412, 555, 1.06)
    return save_character("shani", "Lord Shani", surf, (cx - 58, 414), "#28354E",
                          arm_prop=None, scale=1.02, rod_head_pt=(cx, 125))


def build_shani_child():
    """Young Shani — smaller luminous dark-indigo boy puppet, serene eyes."""
    surf = sk.Surface(PW, PH)
    c = surf.getCanvas()
    cx = 320
    draw_prabhavali_halo(c, cx, 335, 105, "#4EA8DE", "#F6EFE0", rays=12)
    draw_dhoti_legs(c, cx, 595, "#2B3C5A", SAFFRON, "#324363", scale=0.84)
    draw_back_arm(c, cx + 52, 468, "#324363", angle_deg=-16, length=94)
    draw_torso(c, cx, 456, "#324363", GOLD, "#4EA8DE", broad=0.84, saree_drape="#5B3420")
    draw_profile_head(c, cx + 4, 368, "#36496C", tilak_col="#FFD166", earring_col=GOLD,
                      eye_glow="#FFFFFF", scale=0.92, smile=True)
    draw_crown_kireetam(c, cx, 324, 78, 76, "#22314A", GOLD, "#4EA8DE")
    finalize_joints(c, cx, 440, 468, 595, 0.84)
    return save_character("shani_child", "Young Shani", surf, (cx - 46, 468), "#324363",
                          arm_prop=None, scale=0.82, rod_head_pt=(cx, 232))


def build_surya():
    """Lord Surya — radiant saffron-gold solar god with giant perforated sun disc."""
    surf = sk.Surface(PW, PH)
    c = surf.getCanvas()
    cx = 320
    # Massive radiant solar prabhavali
    draw_prabhavali_halo(c, cx, 285, 168, "#F6C453", "#FFF8D6", rays=24)
    c.drawCircle(cx, 285, 128, fill_p("#FFE08A", 0.34))
    draw_dhoti_legs(c, cx, 555, "#C93D22", GOLD, "#E89B3C", scale=1.02)
    draw_back_arm(c, cx + 68, 412, "#E89B3C", angle_deg=-20, prop="lotus")
    draw_torso(c, cx, 395, "#E89B3C", GOLD, CRIMSON, broad=1.08, saree_drape="#B82424")
    draw_profile_head(c, cx + 4, 298, "#F0A842", tilak_col=CRIMSON, earring_col=GOLD,
                      eye_glow="#FFF9DC", scale=1.02)
    draw_crown_kireetam(c, cx, 250, 112, 134, "#B82424", GOLD, "#FFD166")
    finalize_joints(c, cx, 376, 412, 555, 1.08)
    return save_character("surya", "Lord Surya", surf, (cx - 58, 414), "#E89B3C",
                          arm_prop=None, scale=1.04, rod_head_pt=(cx, 108))


def build_chhaya():
    """Goddess Chhaya — shadow-emerald & pale amber mother puppet, graceful saree."""
    surf = sk.Surface(PW, PH)
    c = surf.getCanvas()
    cx = 320
    draw_prabhavali_halo(c, cx, 285, 118, "#48BFE3", "#E8F7FC", rays=14)
    draw_dhoti_legs(c, cx, 550, "#1D5E56", GOLD, "#D69E6B", scale=0.96)
    draw_back_arm(c, cx + 58, 414, "#D69E6B", angle_deg=-15, length=100, prop="lotus")
    draw_torso(c, cx, 400, "#D69E6B", GOLD, "#48BFE3", broad=0.90, saree_drape="#1D5E56")
    # Hair bun behind head
    c.drawCircle(cx - 40, 314, 26, fill_p("#1A1320"))
    draw_filigree_arc(c, cx - 40, 314, 22, 0, 360, 10, 2.2, GOLD, 0.9)
    draw_profile_head(c, cx + 4, 306, "#DCA472", tilak_col=CRIMSON, earring_col=GOLD,
                      eye_glow="#FFF5DE", scale=0.94, smile=True)
    draw_crown_kireetam(c, cx, 260, 82, 84, "#1D5E56", GOLD, "#D96B84")
    finalize_joints(c, cx, 386, 416, 550, 0.90)
    return save_character("chhaya", "Goddess Chhaya", surf, (cx - 48, 418), "#D69E6B",
                          arm_prop=None, scale=0.96, rod_head_pt=(cx, 168))


def build_shani_wife():
    """Dhamini (Shani's Wife) — rose-crimson bridal leather, dramatic fiery aura for curse beat."""
    surf = sk.Surface(PW, PH)
    c = surf.getCanvas()
    cx = 320
    draw_prabhavali_halo(c, cx, 285, 126, "#D96B84", "#FFE4C4", rays=16)
    draw_dhoti_legs(c, cx, 550, "#9E1F3A", GOLD, "#DF9E72", scale=0.96)
    draw_back_arm(c, cx + 58, 414, "#DF9E72", angle_deg=-42, length=102)
    draw_torso(c, cx, 400, "#DF9E72", GOLD, "#FF6B6B", broad=0.90, saree_drape="#9E1F3A")
    c.drawCircle(cx - 40, 314, 26, fill_p("#1A1320"))
    draw_filigree_arc(c, cx - 40, 314, 22, 0, 360, 10, 2.2, GOLD, 0.9)
    draw_profile_head(c, cx + 4, 306, "#E3A67C", tilak_col="#FF3B30", earring_col=GOLD,
                      eye_glow="#FFE6A8", scale=0.94)
    draw_crown_kireetam(c, cx, 260, 86, 90, "#9E1F3A", GOLD, "#FFD166")
    finalize_joints(c, cx, 386, 416, 550, 0.90)
    return save_character("shani_wife", "Dhamini (Shani's Wife)", surf, (cx - 48, 418), "#DF9E72",
                          arm_prop=None, scale=0.96, rod_head_pt=(cx, 162))


def build_shiva():
    """Lord Shiva — ash-silver-blue leather, matted jata + crescent moon, trishul."""
    surf = sk.Surface(PW, PH)
    c = surf.getCanvas()
    cx = 320
    draw_prabhavali_halo(c, cx, 265, 140, "#A8D5F0", "#FFFFFF", rays=16)
    draw_dhoti_legs(c, cx, 555, "#B86E28", "#2B180E", "#8FB2C9", scale=1.02)
    # Tiger skin stripes on dhoti
    for sy in (590, 640, 695, 745):
        c.drawLine(cx - 50, sy, cx + 48, sy + 12, stroke_p("#23150C", 4.5, 0.65))
    draw_back_arm(c, cx + 68, 412, "#8FB2C9", angle_deg=-18, prop="trishul")
    draw_torso(c, cx, 395, "#8FB2C9", "#C29B61", CRIMSON, broad=1.08, saree_drape="#4B3B2E")
    # Blue throat (Neelakantha) accent
    c.drawOval(sk.Rect.MakeXYWH(cx - 18, 378, 36, 18), fill_p("#274C8C", 0.72))
    draw_profile_head(c, cx + 4, 298, "#94B6CE", tilak_col="#FFF7E2", earring_col=GOLD,
                      eye_glow="#E8F6FF", scale=1.02)
    # Jata topknot + crescent moon
    jata = sk.Path()
    jata.moveTo(cx - 46, 262)
    jata.quadTo(cx - 38, 178, cx, 166)
    jata.quadTo(cx + 38, 178, cx + 44, 262)
    jata.close()
    c.drawPath(jata, fill_p("#2A1D1B"))
    c.drawPath(jata, stroke_p(INK, 3.0))
    draw_filigree_arc(c, cx, 232, 34, 200, 340, 10, 2.5, "#FCE29A", 0.85)
    # True crescent moon on jata
    outer = sk.Path(); outer.addCircle(cx - 28, 212, 18)
    inner = sk.Path(); inner.addCircle(cx - 21, 208, 15)
    c.drawPath(sk.Op(outer, inner, sk.PathOp.kDifference_PathOp), fill_p("#FFF7DE"))
    finalize_joints(c, cx, 376, 412, 555, 1.08)
    return save_character("shiva", "Lord Shiva", surf, (cx - 58, 414), "#8FB2C9",
                          arm_prop=None, scale=1.04, rod_head_pt=(cx, 155))


def build_hanuman():
    """Lord Hanuman — vibrant vermilion-saffron leather, curved tail, golden gada mace."""
    surf = sk.Surface(PW, PH)
    c = surf.getCanvas()
    cx = 320
    # Iconic arching heroic tail with perforated brass joint!
    tail = sk.Path()
    tail.moveTo(cx - 38, 560)
    tail.cubicTo(cx - 190, 560, cx - 220, 320, cx - 150, 190)
    tail.quadTo(cx - 120, 130, cx - 80, 145)
    c.drawPath(tail, stroke_p(INK, 24.0))
    c.drawPath(tail, stroke_p("#E06D1F", 16.0))
    c.drawCircle(cx - 80, 145, 14, fill_p("#FFD166"))
    c.drawCircle(cx - 80, 145, 14, stroke_p(INK, 2.0))
    draw_brass_pin(c, cx - 155, 420, 6.2)

    draw_prabhavali_halo(c, cx, 272, 136, "#FF8C24", "#FFF0C2", rays=18)
    draw_dhoti_legs(c, cx, 555, "#B82424", GOLD, "#E06D1F", scale=1.02, stride=0.45)
    draw_back_arm(c, cx + 68, 410, "#E06D1F", angle_deg=-24, prop="gada")
    draw_torso(c, cx, 395, "#E06D1F", GOLD, CRIMSON, broad=1.10, saree_drape="#D62828")
    # Stylized vanara profile head
    draw_profile_head(c, cx + 4, 298, "#E87524", tilak_col="#FFF2B8", earring_col=GOLD,
                      eye_glow="#FFF8E2", scale=1.02)
    # Pronounced jaw/snout highlight
    c.drawOval(sk.Rect.MakeXYWH(cx + 22, 312, 34, 28), fill_p("#F29B4B"))
    c.drawOval(sk.Rect.MakeXYWH(cx + 22, 312, 34, 28), stroke_p(INK, 2.5))
    draw_crown_kireetam(c, cx, 250, 106, 118, "#D62828", GOLD, "#FFD166")
    finalize_joints(c, cx, 376, 412, 555, 1.10)
    return save_character("hanuman", "Lord Hanuman", surf, (cx - 60, 414), "#E06D1F",
                          arm_prop=None, scale=1.05, rod_head_pt=(cx, 128))


def build_ravana():
    """Ravana — dark crimson-charcoal leather, iconic fanned ten-headed crown, curved sword."""
    surf = sk.Surface(PW, PH)
    c = surf.getCanvas()
    cx = 320
    # Fanned secondary heads left & right (Dashakantha silhouette!)
    for i in (-4, -3, -2, -1, 1, 2, 3, 4, 5):
        hx_off = i * 28
        hy_off = abs(i) * 4 + 286
        sc = 0.44
        c.drawOval(sk.Rect.MakeXYWH(cx + hx_off - 16, hy_off - 20, 32, 38), fill_p("#69222C"))
        c.drawOval(sk.Rect.MakeXYWH(cx + hx_off - 16, hy_off - 20, 32, 38), stroke_p(INK, 2.0))
        # Mini crown peak
        mk = sk.Path()
        mk.moveTo(cx + hx_off - 11, hy_off - 18)
        mk.lineTo(cx + hx_off, hy_off - 48)
        mk.lineTo(cx + hx_off + 11, hy_off - 18)
        mk.close()
        c.drawPath(mk, fill_p(GOLD))
        c.drawPath(mk, stroke_p(INK, 1.5))

    draw_dhoti_legs(c, cx, 555, "#421218", GOLD, "#6E2630", scale=1.04)
    draw_back_arm(c, cx + 72, 412, "#6E2630", angle_deg=-26, prop="sword")
    draw_torso(c, cx, 395, "#6E2630", GOLD, "#FF5252", broad=1.16, saree_drape="#3B0D14")
    draw_profile_head(c, cx + 4, 298, "#7D2C37", tilak_col=GOLD, earring_col=GOLD,
                      eye_glow="#FFD166", scale=1.04)
    draw_crown_kireetam(c, cx, 248, 114, 136, "#4A1219", GOLD, "#FF4500")
    finalize_joints(c, cx, 376, 412, 555, 1.16)
    return save_character("ravana", "Ravana", surf, (cx - 64, 414), "#6E2630",
                          arm_prop=None, scale=1.06, rod_head_pt=(cx, 108))


def build_crow():
    """Shani's sacred Crow (Kaka vahana) — perforated obsidian bird with glowing eye & brass wing pin."""
    surf = sk.Surface(520, 380)
    c = surf.getCanvas()
    # Tail feathers
    tail = sk.Path()
    tail.moveTo(180, 210); tail.lineTo(52, 265); tail.lineTo(68, 220); tail.lineTo(44, 200); tail.lineTo(175, 178)
    tail.close()
    c.drawPath(tail, fill_p("#182030"))
    c.drawPath(tail, stroke_p(GOLD, 2.2))
    # Body
    c.drawOval(sk.Rect.MakeXYWH(145, 132, 210, 120), fill_p("#1D263B"))
    c.drawOval(sk.Rect.MakeXYWH(145, 132, 210, 120), stroke_p(INK, 3.0))
    # Perforated feather pattern
    draw_filigree_arc(c, 245, 192, 62, 160, 360, 12, 3.0, "#4EA8DE", 0.72)
    # Wing
    wing = sk.Path()
    wing.moveTo(175, 168)
    wing.quadTo(120, 52, 240, 38)
    wing.quadTo(290, 92, 285, 175)
    wing.close()
    c.drawPath(wing, fill_p("#141B29"))
    c.drawPath(wing, stroke_p("#4EA8DE", 2.4))
    draw_filigree_arc(c, 210, 118, 44, 190, 320, 9, 2.6, "#FFE8A6", 0.85)
    draw_brass_pin(c, 232, 168, 7.2)
    # Head + beak
    c.drawCircle(358, 152, 42, fill_p("#1D263B"))
    c.drawCircle(358, 152, 42, stroke_p(INK, 2.8))
    beak = sk.Path()
    beak.moveTo(392, 140); beak.lineTo(458, 158); beak.lineTo(392, 172); beak.close()
    c.drawPath(beak, fill_p(BRASS))
    c.drawPath(beak, stroke_p(INK, 2.4))
    c.drawCircle(368, 144, 8.5, fill_p("#FFD166"))
    c.drawCircle(370, 144, 3.8, fill_p(INK))
    # Feet
    for fx in (215, 265):
        c.drawLine(fx, 248, fx - 6, 304, stroke_p(BRASS, 5.0))
        c.drawLine(fx - 18, 306, fx + 18, 306, stroke_p(BRASS, 4.5))
    body_path = PUP_DIR / "crow_body.png"
    save_textured_rgba(surf, body_path, seed=777, strength=0.05)
    meta = {
        "id": "crow",
        "name": "Shani's Crow Vahana",
        "scale": 0.72,
        "pivot": [250, 200],
        "shoulder_attach": [232, 168],
        "rod_head": [260, 48],
        "layers": [{"id": "body", "file": f"puppets/{body_path.name}", "pivot": [250, 200]}],
    }
    (CHARS_DIR / "crow.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return meta


def build_samjna():
    """Goddess Samjna — luminous ivory-gold solar queen, distinct from shadow Chhaya."""
    surf = sk.Surface(PW, PH)
    c = surf.getCanvas()
    cx = 320
    draw_prabhavali_halo(c, cx, 285, 122, "#F6C453", "#FFF9DD", rays=16)
    draw_dhoti_legs(c, cx, 550, "#E07A2B", GOLD, "#F0BA82", scale=0.96)
    draw_back_arm(c, cx + 58, 414, "#F0BA82", angle_deg=-15, length=100, prop="lotus")
    draw_torso(c, cx, 400, "#F0BA82", GOLD, "#D62828", broad=0.90, saree_drape="#E8B949")
    c.drawCircle(cx - 40, 314, 26, fill_p("#2A1B14"))
    draw_filigree_arc(c, cx - 40, 314, 22, 0, 360, 10, 2.2, GOLD, 0.9)
    draw_profile_head(c, cx + 4, 306, "#F3C08A", tilak_col=CRIMSON, earring_col=GOLD,
                      eye_glow="#FFF9E6", scale=0.94, smile=True)
    draw_crown_kireetam(c, cx, 260, 84, 86, "#E07A2B", GOLD, "#FFF0B0")
    finalize_joints(c, cx, 386, 416, 550, 0.90)
    return save_character("samjna", "Goddess Samjna", surf, (cx - 48, 418), "#F0BA82",
                          arm_prop=None, scale=0.96, rod_head_pt=(cx, 166))


def build_yama():
    """Lord Yama — dark bronze-teal leather, horned royal crown, golden pasha noose."""
    surf = sk.Surface(PW, PH)
    c = surf.getCanvas()
    cx = 320
    draw_prabhavali_halo(c, cx, 268, 134, "#D62828", "#FFE0A0", rays=14)
    draw_dhoti_legs(c, cx, 555, "#5E161E", GOLD, "#3A5452", scale=1.02, stride=0.25)
    draw_back_arm(c, cx + 68, 412, "#3A5452", angle_deg=-24, prop="pasha")
    draw_torso(c, cx, 395, "#3A5452", GOLD, "#D62828", broad=1.10, saree_drape="#4E1820")
    draw_profile_head(c, cx + 4, 298, "#415E5B", tilak_col="#FF5252", earring_col=GOLD,
                      eye_glow="#FFE4B0", scale=1.02)
    # Iconic curved horns beside crown
    for side in (-1, 1):
        horn = sk.Path()
        horn.moveTo(cx + side * 44, 250)
        horn.quadTo(cx + side * 88, 224, cx + side * 74, 174)
        c.drawPath(horn, stroke_p(INK, 14.0))
        c.drawPath(horn, stroke_p("#C2A060", 8.0))
    draw_crown_kireetam(c, cx, 250, 106, 122, "#3B1419", GOLD, "#FF5252")
    finalize_joints(c, cx, 376, 412, 555, 1.10)
    return save_character("yama", "Lord Yama", surf, (cx - 58, 414), "#3A5452",
                          arm_prop=None, scale=1.02, rod_head_pt=(cx, 128))


def build_vikramaditya():
    """King Vikramaditya of Ujjain — emerald-crimson regal leather king with royal sword."""
    surf = sk.Surface(PW, PH)
    c = surf.getCanvas()
    cx = 320
    draw_prabhavali_halo(c, cx, 272, 128, "#F6C453", "#FFF2BE", rays=16)
    draw_dhoti_legs(c, cx, 555, "#1E5C45", GOLD, "#D89A68", scale=1.02)
    draw_back_arm(c, cx + 68, 412, "#D89A68", angle_deg=-22, prop="sword")
    draw_torso(c, cx, 395, "#D89A68", GOLD, CRIMSON, broad=1.08, saree_drape="#8A1C28")
    draw_profile_head(c, cx + 4, 298, "#DDA170", tilak_col=CRIMSON, earring_col=GOLD,
                      eye_glow="#FFF5DD", scale=1.02, smile=True)
    # Royal mustache curl
    mp = sk.Path()
    mp.moveTo(cx + 20, 326); mp.quadTo(cx + 42, 318, cx + 52, 328)
    c.drawPath(mp, stroke_p(INK, 3.8))
    draw_crown_kireetam(c, cx, 250, 110, 124, "#1E5C45", GOLD, CRIMSON)
    finalize_joints(c, cx, 376, 412, 555, 1.08)
    return save_character("vikramaditya", "King Vikramaditya", surf, (cx - 58, 414), "#D89A68",
                          arm_prop=None, scale=1.02, rod_head_pt=(cx, 126))


def build_shani_shila():
    """Sacred black Shani Shila stone idol with golden oil stream, lotus garland & glowing diya."""
    surf = sk.Surface(560, 760)
    c = surf.getCanvas()
    cx = 280
    # Warm backlit halo behind stone shrine (smooth zero-alpha fade!)
    c.drawCircle(cx, 360, 250, grad_fill_radial(
        cx, 360, 250, ["#FFE9A6", "#F6C453", "#F6C453"], [0.0, 0.35, 1.0],
        alphas=[0.55, 0.24, 0.0]
    ))
    # Carved stone pedestal
    c.drawRoundRect(sk.Rect.MakeXYWH(cx - 175, 570, 350, 56), 10, 10, fill_p("#2A2228"))
    c.drawRoundRect(sk.Rect.MakeXYWH(cx - 175, 570, 350, 56), 10, 10, stroke_p(GOLD, 3.0))
    draw_filigree_line(c, cx - 150, 598, cx + 150, 598, 17, 2.8, GOLD, 0.78)
    # Upright rounded obsidian Shani Shila stone
    st = sk.Path()
    st.moveTo(cx - 108, 572)
    st.quadTo(cx - 118, 360, cx - 82, 232)
    st.quadTo(cx, 162, cx + 82, 232)
    st.quadTo(cx + 118, 360, cx + 108, 572)
    st.close()
    c.drawPath(st, fill_p("#151A24"))
    c.drawPath(st, stroke_p(GOLD, 4.0))
    # Glowing golden-cyan oil sheen streaming down stone
    for ox, oy, hh in [(-32, 240, 220), (8, 220, 290), (42, 260, 190)]:
        c.drawLine(cx + ox, oy, cx + ox, oy + hh, stroke_p("#F6C453", 5.0, 0.58))
        c.drawLine(cx + ox, oy, cx + ox, oy + hh * 0.7, stroke_p("#FFF4C8", 2.2, 0.65))
    # Sacred orange sindoor / tilak horizontal bands (three-line tripundra)
    for ty in (306, 326, 346):
        c.drawLine(cx - 52, ty, cx + 52, ty, stroke_p("#FFF0C8", 5.5, 0.85))
    c.drawCircle(cx, 326, 12, fill_p("#D62828"))
    # Stylized downward-averted serene gold eyes (don't look directly into eyes!)
    for side in (-1, 1):
        ep = sk.Path()
        ep.moveTo(cx + side * 18, 378)
        ep.quadTo(cx + side * 38, 392, cx + side * 56, 378)
        c.drawPath(ep, stroke_p(GOLD, 3.6))
    # Marigold garland draped around stone
    for i in range(13):
        ang = math.radians(18 + i * (144 / 12))
        gx = cx + 102 * math.cos(ang)
        gy = 435 + 88 * math.sin(ang)
        c.drawCircle(gx, gy, 11 if i % 2 == 0 else 8, fill_p("#F4A226" if i % 2 == 0 else "#C92A2A"))
        c.drawCircle(gx, gy, 11 if i % 2 == 0 else 8, stroke_p(INK, 1.5))
    # Brass kalash vessel pouring oil above top-right
    c.save()
    c.translate(cx + 108, 122)
    c.rotate(-42)
    c.drawOval(sk.Rect.MakeXYWH(-28, -32, 56, 62), fill_p(BRASS))
    c.drawOval(sk.Rect.MakeXYWH(-28, -32, 56, 62), stroke_p(INK, 2.5))
    c.drawRect(sk.Rect.MakeXYWH(-14, -46, 28, 18), fill_p(GOLD))
    c.drawRect(sk.Rect.MakeXYWH(-14, -46, 28, 18), stroke_p(INK, 2.0))
    c.restore()
    # Shimmering oil drop stream
    c.drawLine(cx + 72, 148, cx + 12, 224, stroke_p("#FFD166", 4.5, 0.85))
    # Glowing brass diya right in front
    from art_helpers import draw_diya
    draw_diya(c, cx, 562, s=1.35, glow_a=0.65)
    body_path = PUP_DIR / "shani_shila_body.png"
    save_textured_rgba(surf, body_path, seed=404, strength=0.05)
    meta = {
        "id": "shani_shila",
        "name": "Sacred Shani Shila Shrine",
        "scale": 1.0,
        "pivot": [280, 620],
        "shoulder_attach": [280, 326],
        "rod_head": [280, 182],
        "layers": [{"id": "body", "file": f"puppets/{body_path.name}", "pivot": [280, 620]}],
    }
    (CHARS_DIR / "shani_shila.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return meta


def build_saturn_planet():
    """Golden-amber perforated shadow-puppet Saturn with tilted rings (cosmic finale!)."""
    surf = sk.Surface(720, 520)
    c = surf.getCanvas()
    cx, cy = 360, 260
    # Back glow (smooth zero-alpha fade!)
    c.drawCircle(cx, cy, 240, grad_fill_radial(
        cx, cy, 240, ["#FFF6D2", "#F6C453", "#F6C453"], [0.0, 0.32, 1.0],
        alphas=[0.58, 0.22, 0.0]
    ))
    c.save()
    c.translate(cx, cy)
    c.rotate(-19)
    # Back ring half
    back = sk.Path()
    back.addArc(sk.Rect.MakeXYWH(-275, -62, 550, 124), 180, 180)
    c.drawPath(back, stroke_p("#1B263B", 38.0, 0.90))
    c.drawPath(back, stroke_p("#F6C453", 22.0, 0.85))
    c.drawPath(back, stroke_p("#FFF2C2", 6.0, 0.80))
    c.restore()

    # Planet sphere with warm amber-indigo bands + filigree
    c.drawCircle(cx, cy, 118, grad_fill_radial(
        cx - 32, cy - 32, 160, ["#FFF6CE", "#F6C453", "#8E5E2A", "#1B263B"], [0.0, 0.38, 0.72, 1.0]
    ))
    c.drawCircle(cx, cy, 118, stroke_p(INK, 3.8))
    draw_filigree_arc(c, cx, cy, 102, 0, 360, 36, 2.6, "#FFF2C2", 0.72)

    c.save()
    c.translate(cx, cy)
    c.rotate(-19)
    # Front ring half
    front = sk.Path()
    front.addArc(sk.Rect.MakeXYWH(-275, -62, 550, 124), 0, 180)
    c.drawPath(front, stroke_p("#1B263B", 38.0, 0.92))
    c.drawPath(front, stroke_p("#FFD166", 22.0, 0.92))
    c.drawPath(front, stroke_p("#FFF7DE", 6.0, 0.88))
    c.drawPath(sk.Path().addArc(sk.Rect.MakeXYWH(-230, -48, 460, 96), 0, 180), stroke_p("#4EA8DE", 5.0, 0.75))
    c.restore()

    body_path = PUP_DIR / "saturn_planet_body.png"
    save_textured_rgba(surf, body_path, seed=909, strength=0.04)
    meta = {
        "id": "saturn_planet",
        "name": "Shani Graha (Saturn)",
        "scale": 1.0,
        "pivot": [360, 260],
        "shoulder_attach": [360, 260],
        "rod_head": [360, 120],
        "layers": [{"id": "body", "file": f"puppets/{body_path.name}", "pivot": [360, 260]}],
    }
    (CHARS_DIR / "saturn_planet.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return meta


def main():
    cast = {}
    for fn in (build_shani, build_shani_child, build_surya, build_samjna, build_chhaya,
               build_shani_wife, build_shiva, build_hanuman, build_ravana,
               build_yama, build_vikramaditya, build_crow, build_shani_shila, build_saturn_planet):
        m = fn()
        cast[m["id"]] = f"characters/{m['id']}.json"
        print(f"  [PUPPET] Built {m['id']} ({m['name']})")
    (PROJ / "identity.lock").write_text(json.dumps(cast, indent=2), encoding="utf-8")
    print(f"[DONE] Saved {len(cast)} custom Tholu Bommalata puppets -> {PUP_DIR}")


if __name__ == "__main__":
    main()
