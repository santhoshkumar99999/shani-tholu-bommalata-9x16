"""Generate 10 vertical 9:16 (1188x2112) backlit stretched-cotton Andhra Tholu Bommalata
backdrops for the Lord Shani saga across all 4 locked lighting mood hex palettes:
  - divine   (#F6C453 -> #1B263B)
  - pathos   (#E09F3E -> #2B1B17)
  - conflict (#D62828 -> #14080E)
  - prophecy (#4EA8DE -> #0D1B2A)
"""
import math
from pathlib import Path
import skia as sk
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from art_helpers import (
    BG_W, BG_H, GOLD, INK, MOOD_PALETTES,
    fill_p, stroke_p, grad_fill_radial, save_textured_rgba,
    draw_backlit_screen, draw_vertical_theatre_frame, draw_temple_arch,
    draw_mountains, draw_gopuram, draw_solar_mandala, draw_filigree_arc, draw_filigree_line
)

BG_DIR = ROOT / "shani_project" / "art" / "bg"
BG_DIR.mkdir(parents=True, exist_ok=True)


def draw_waves(c: sk.Canvas, top_y: float, bottom_y: float, col: str, trim: str, seed: int = 1):
    c.drawRect(sk.Rect.MakeXYWH(0, top_y, BG_W, bottom_y - top_y), fill_p(col, 0.88))
    for i in range(6):
        y = top_y + 26 + i * ((bottom_y - top_y - 40) / 6)
        p = sk.Path()
        p.moveTo(0, y)
        for x in range(0, BG_W + 90, 90):
            p.quadTo(x + 45, y - 14 + (i % 2) * 8, x + 90, y)
        c.drawPath(p, stroke_p(trim, 2.2, 0.34))


def draw_oil_press_wheel(c: sk.Canvas, cx: float, cy: float, r: float):
    """Stylized wooden oil-press (ganuga) wheel behind Vikramaditya's hardship beat."""
    c.drawCircle(cx, cy, r, stroke_p("#1F1410", 20.0, 0.72))
    c.drawCircle(cx, cy, r, stroke_p("#E09F3E", 3.0, 0.55))
    c.drawCircle(cx, cy, r * 0.25, fill_p("#2A1B14", 0.88))
    for i in range(8):
        a = math.radians(i * 45)
        c.drawLine(cx, cy, cx + r * math.cos(a), cy + r * math.sin(a), stroke_p("#2A1B14", 10.0, 0.65))
    draw_filigree_arc(c, cx, cy, r, 0, 360, 24, 3.0, "#F6C453", 0.48)


def draw_bridge_stones(c: sk.Canvas, base_y: float):
    """Stylized Ramasetu boulder chain for Hanuman & Shani conflict scene."""
    boulders = [(180, 74, 52), (350, 96, 60), (540, 108, 66), (760, 92, 58), (950, 88, 54)]
    for bx, rx, ry in boulders:
        c.drawOval(sk.Rect.MakeXYWH(bx - rx, base_y - ry, rx * 2, ry * 2), fill_p("#2B1214", 0.94))
        c.drawOval(sk.Rect.MakeXYWH(bx - rx, base_y - ry, rx * 2, ry * 2), stroke_p("#FF8C24", 2.4, 0.48))


def generate_bg(name: str, mood: str, mode: str, seed: int, night_props: bool = True):
    surf = sk.Surface(BG_W, BG_H)
    c = surf.getCanvas()
    pal = MOOD_PALETTES[mood]
    draw_backlit_screen(c, mood, sun_x=BG_W * 0.5, sun_y=BG_H * 0.38,
                        rays_alpha=0.10 if mood in ("divine", "conflict") else 0.065, seed=seed)
    ground_y = 1495

    if mode == "shani_temple_hook":
        draw_solar_mandala(c, BG_W * 0.5, 680, 310, pal["highlight"], 0.40)
        draw_mountains(c, 1340, 220, "#121E30", 0.68, seed=11, rim_color=pal["trim"])
        draw_gopuram(c, BG_W * 0.5, ground_y + 10, 0.85, "#111A2B", GOLD)
        draw_temple_arch(c, BG_W * 0.5, 290, 860, 1220, "#141D2E", GOLD)

    elif mode == "surya_sky":
        draw_solar_mandala(c, BG_W * 0.5, 610, 380, "#FFF2C2", 0.62)
        draw_mountains(c, 1380, 210, "#2C222A", 0.55, seed=22, rim_color=GOLD)
        # Golden chariot wheel arcs flanking stage
        draw_filigree_arc(c, 220, 1400, 175, 180, 360, 20, 4.0, GOLD, 0.55)
        draw_filigree_arc(c, 968, 1400, 175, 180, 360, 20, 4.0, GOLD, 0.55)
        draw_temple_arch(c, BG_W * 0.5, 290, 900, 1220, "#241914", GOLD)

    elif mode == "chhaya_penance":
        draw_solar_mandala(c, BG_W * 0.5, 560, 290, "#FFD898", 0.46)
        draw_mountains(c, 1310, 290, "#2A1B17", 0.72, seed=33, rim_color="#E09F3E")
        # Sparse sacred banyan silhouette behind left/right
        for tx in (185, 1005):
            c.drawRect(sk.Rect.MakeXYWH(tx - 24, 900, 48, 600), fill_p("#231512", 0.82))
            c.drawOval(sk.Rect.MakeXYWH(tx - 150, 790, 300, 190), fill_p("#231512", 0.78))
        draw_temple_arch(c, BG_W * 0.5, 310, 860, 1190, "#241410", "#E09F3E")

    elif mode == "yama_conflict":
        draw_solar_mandala(c, BG_W * 0.5, 650, 340, "#FF8C24", 0.44)
        draw_mountains(c, 1330, 260, "#280B10", 0.78, seed=44, rim_color="#FF8C24")
        # Jagged lightning filigree glow lines in upper sky
        for bx in (280, 910):
            lp = sk.Path()
            lp.moveTo(bx, 180); lp.lineTo(bx - 30, 390); lp.lineTo(bx + 18, 410); lp.lineTo(bx - 22, 650)
            c.drawPath(lp, stroke_p("#FFD166", 3.5, 0.55))
        draw_temple_arch(c, BG_W * 0.5, 295, 880, 1210, "#240A0E", "#FF8C24")

    elif mode == "kashi_shiva":
        draw_solar_mandala(c, BG_W * 0.5, 620, 330, "#FFF4CE", 0.52)
        draw_mountains(c, 1270, 230, "#1D283E", 0.68, seed=55, rim_color=GOLD)
        draw_gopuram(c, 265, ground_y - 20, 0.68, "#151E32", GOLD)
        draw_gopuram(c, 925, ground_y - 20, 0.68, "#151E32", GOLD)
        draw_waves(c, 1445, 1710, "#1A324C", "#48BFE3", seed=5)
        draw_temple_arch(c, BG_W * 0.5, 285, 880, 1210, "#162034", GOLD)

    elif mode == "wife_curse":
        # Intimate rose-amber palace chamber with flickering lamps
        draw_temple_arch(c, BG_W * 0.5, 290, 840, 1220, "#261116", "#D96B84")
        c.drawCircle(BG_W * 0.5, 690, 320, grad_fill_radial(
            BG_W * 0.5, 690, 320, ["#FFE4C4", "#D96B84", "#D96B84"], [0.0, 0.40, 1.0],
            alphas=[0.36, 0.16, 0.0]
        ))
        draw_filigree_arc(c, BG_W * 0.5, 690, 290, 0, 360, 36, 3.0, "#F5D996", 0.58)
        # Hanging rose petals garlands
        for gx in (260, 928):
            c.drawLine(gx, 160, gx, 640, stroke_p("#D96B84", 2.2, 0.55))
            for gy in range(210, 640, 56):
                c.drawCircle(gx, gy, 9.0, fill_p("#D96B84", 0.85))
                c.drawCircle(gx, gy, 9.0, stroke_p(INK, 1.5))

    elif mode == "hanuman_lanka":
        draw_solar_mandala(c, BG_W * 0.5, 640, 360, "#FF9E3D", 0.48)
        draw_mountains(c, 1290, 260, "#240A0D", 0.82, seed=77, rim_color="#FF8C24")
        draw_gopuram(c, 920, 1340, 0.72, "#2C0E10", "#FFD166")  # Distant Lanka tower
        draw_waves(c, 1460, 1710, "#2B0C10", "#FF8C24", seed=7)
        draw_bridge_stones(c, 1515)
        draw_temple_arch(c, BG_W * 0.5, 290, 900, 1210, "#220A0D", "#FF8C24")

    elif mode == "ujjain_court":
        draw_solar_mandala(c, BG_W * 0.5, 610, 320, "#FFF0C2", 0.48)
        draw_gopuram(c, BG_W * 0.5, ground_y - 10, 0.92, "#291812", GOLD)
        draw_temple_arch(c, BG_W * 0.5, 285, 890, 1225, "#23140E", GOLD)

    elif mode == "oil_press_hardship":
        draw_oil_press_wheel(c, BG_W * 0.5, 860, 290)
        draw_mountains(c, 1340, 190, "#2B1914", 0.75, seed=99, rim_color="#E09F3E")
        draw_temple_arch(c, BG_W * 0.5, 300, 860, 1200, "#21120E", "#E09F3E")

    elif mode == "cosmic_saturn":
        # Deep midnight-blue celestial observatory canvas
        draw_solar_mandala(c, BG_W * 0.5, 660, 410, "#A8D5F0", 0.34)
        for rr in (260, 360, 460):
            draw_filigree_arc(c, BG_W * 0.5, 660, rr, 0, 360, int(rr / 9), 2.4, "#D8E2EC", 0.42)
        draw_mountains(c, 1390, 180, "#0A1320", 0.78, seed=108, rim_color="#4EA8DE")
        draw_temple_arch(c, BG_W * 0.5, 290, 900, 1220, "#0B1522", "#A8D5F0")

    # Stage ground apron above footlight board
    c.drawRect(sk.Rect.MakeXYWH(0, ground_y, BG_W, 1710 - ground_y), fill_p(pal["arch"], 0.88))
    c.drawLine(0, ground_y, BG_W, ground_y, stroke_p(pal["trim"], 2.4, 0.50))
    draw_filigree_line(c, 80, ground_y + 20, BG_W - 80, ground_y + 20, 44, 2.2, pal["highlight"], 0.45)

    draw_vertical_theatre_frame(c, mood, night_props=night_props, seed=seed)
    out = BG_DIR / f"{name}.png"
    save_textured_rgba(surf, out, seed=seed, strength=0.05)
    print(f"  [BG] Saved {out.name} (mood={mood}, mode={mode})")


def main():
    specs = [
        ("bg_01_hook",     "prophecy", "shani_temple_hook", 11, True),
        ("bg_02_surya",    "divine",   "surya_sky",         22, False),
        ("bg_03_chhaya",   "pathos",   "chhaya_penance",    33, True),
        ("bg_04_conflict", "conflict", "yama_conflict",     44, True),
        ("bg_05_kashi",    "divine",   "kashi_shiva",       55, True),
        ("bg_06_curse",    "pathos",   "wife_curse",        66, True),
        ("bg_07_hanuman",  "conflict", "hanuman_lanka",     77, True),
        ("bg_08_ujjain",   "divine",   "ujjain_court",      88, False),
        ("bg_09_hardship", "pathos",   "oil_press_hardship",99, True),
        ("bg_10_cosmic",   "prophecy", "cosmic_saturn",    108, True),
    ]
    for args in specs:
        generate_bg(*args)
    print(f"[DONE] Saved {len(specs)} vertical 9:16 backdrops -> {BG_DIR}")


if __name__ == "__main__":
    main()
