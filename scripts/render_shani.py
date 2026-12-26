"""Render the Lord Shani vertical 9:16 (1080x1920, 30fps) Tholu Bommalata shadow-puppet
film using Skia (skia-python) + FFmpeg.
Features:
  - Authentic 2-layer articulated puppet rigs (body + hinged front arm rotating at brass shoulder pin!)
  - Thin vertical puppetry control rods rising to the top valance
  - Gentle 1-2 deg pendulum sway, breathing bob, & horizontal entrance slide
  - Slow parallax push-in / pull-out (1.0x -> 1.075x) over 1188x2112 backlit cotton backdrops
  - Live oil-lamp flicker, dust motes, golden embers, petals, mist, shockwaves
  - Exact 04:17.55 (257.55s) crisp lightning-flash hard cut (jagged bolt + bloom + shake!)
  - Crimson velvet side curtains closing smoothly during the final 1.5s hold (06:29.49 -> 06:30.99)
  - Parallel GitHub Actions matrix support (--shot S01,S02,... and --assemble-only)
  - Preview frame exporter (--preview-shots) for visual QA before cloud render!
"""
import argparse
import concurrent.futures as cf
import json
import math
import os
import random
import subprocess
import time
from pathlib import Path
from PIL import Image
import skia as sk

ROOT = Path(__file__).resolve().parents[1]
PROJ = ROOT / "shani_project"
ART = PROJ / "art"
CACHE = PROJ / "cache"
FINAL = PROJ / "final"
PREVIEW = PROJ / "preview"
for d in (CACHE, FINAL, PREVIEW):
    d.mkdir(parents=True, exist_ok=True)

BASE_W, BASE_H = 1080, 1920


def ease(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return u * u * (3.0 - 2.0 * u)


def detect_encoder(preset: str = "veryfast", crf: str = "19") -> list[str]:
    return ["-c:v", "libx264", "-preset", preset, "-crf", crf, "-threads", "4"]


def load_img(path: Path) -> sk.Image:
    data = sk.Data.MakeWithCopy(path.read_bytes())
    im = sk.Image.MakeFromEncoded(data)
    if im is None:
        raise RuntimeError(f"Failed to decode: {path}")
    return im


def load_cast() -> dict:
    locks = json.loads((PROJ / "identity.lock").read_text(encoding="utf-8"))
    cast = {}
    for cid, rel in locks.items():
        cast[cid] = json.loads((PROJ / rel).read_text(encoding="utf-8"))
    return cast


def draw_particles(canvas: sk.Canvas, effects: list[dict], t: float, seed: int):
    rng = random.Random(seed)
    for ef in effects:
        name = ef["name"]
        ex = ef.get("x", BASE_W * 0.5)
        ey = ef.get("y", BASE_H * 0.5)
        cnt = min(ef.get("count", 24), 40)
        if name in ("gold", "sparks", "fire"):
            col = sk.ColorSetARGB(205, 255, 209, 102) if name == "gold" else (
                sk.ColorSetARGB(215, 255, 118, 36) if name == "fire" else sk.ColorSetARGB(225, 255, 232, 140)
            )
            glow = sk.Paint(Color=sk.ColorSetARGB(72, 255, 185, 65), AntiAlias=True)
            p = sk.Paint(Color=col, AntiAlias=True)
            for i in range(cnt):
                phase = (t * rng.uniform(0.08, 0.22) + i / cnt + rng.random() * 0.2) % 1.0
                px = ex + rng.uniform(-420, 420) + 24 * math.sin(t * 1.15 + i)
                py = ey + 340 - phase * 760
                r = rng.uniform(2.2, 5.2) * math.sin(math.pi * phase)
                if r > 0.6:
                    canvas.drawCircle(px, py, r * 2.8, glow)
                    canvas.drawCircle(px, py, r, p)
        elif name == "petals":
            p = sk.Paint(Color=sk.ColorSetARGB(195, 244, 138, 152), AntiAlias=True)
            for i in range(cnt):
                phase = (t * rng.uniform(0.08, 0.16) + i / cnt) % 1.0
                px = ex + rng.uniform(-440, 440) + 38 * math.sin(t * 0.9 + i * 1.7)
                py = 140 + phase * 1450
                canvas.save()
                canvas.translate(px, py)
                canvas.rotate((t * 42 + i * 35) % 360)
                canvas.drawOval(sk.Rect.MakeXYWH(-7, -3.5, 14, 7), p)
                canvas.restore()
        elif name == "mist":
            p = sk.Paint(Color=sk.ColorSetARGB(22, 225, 238, 255), AntiAlias=True)
            for i in range(min(cnt, 10)):
                px = ((i * 220 + t * 20) % (BASE_W + 460)) - 230
                py = ey + 30 * math.sin(t * 0.35 + i)
                canvas.drawOval(sk.Rect.MakeXYWH(px - 220, py - 48, 440, 96), p)
        elif name == "dust":
            p = sk.Paint(Color=sk.ColorSetARGB(105, 255, 236, 182), AntiAlias=True)
            for i in range(cnt):
                phase = (t * rng.uniform(0.035, 0.08) + i / cnt) % 1.0
                px = rng.uniform(70, BASE_W - 70) + 18 * math.sin(t * 0.6 + i)
                py = 1580 - phase * 1380
                canvas.drawCircle(px, py, rng.uniform(1.8, 3.8), p)
        elif name == "lightning":
            pulse = max(0.0, math.sin(t * 3.9) * math.sin(t * 10.7))
            if pulse > 0.78:
                canvas.drawRect(sk.Rect.MakeWH(BASE_W, BASE_H),
                                sk.Paint(Color=sk.ColorSetARGB(int(65 * (pulse - 0.78) / 0.22), 235, 245, 255)))
        elif name == "shockwave":
            phase = (t * 0.42) % 1.0
            rad = 60 + phase * 520
            alpha = int(155 * (1.0 - phase))
            p = sk.Paint(Color=sk.ColorSetARGB(alpha, 255, 212, 110), AntiAlias=True,
                         Style=sk.Paint.kStroke_Style, StrokeWidth=5.0)
            canvas.drawCircle(ex, ey, rad, p)


def draw_lightning_cut_bolt(canvas: sk.Canvas, strength: float):
    """Crisp white-cyan jagged bolt + screen bloom flash at exact 04:17.55 edit cut!"""
    if strength <= 0.01:
        return
    canvas.drawRect(sk.Rect.MakeWH(BASE_W, BASE_H),
                    sk.Paint(Color=sk.ColorSetARGB(int(215 * strength), 235, 248, 255)))
    bolt = sk.Path()
    pts = [(580, 120), (490, 440), (610, 620), (430, 960), (575, 1180), (465, 1520)]
    bolt.moveTo(*pts[0])
    for x, y in pts[1:]:
        bolt.lineTo(x, y)
    glow = sk.Paint(Color=sk.ColorSetARGB(int(255 * strength), 78, 168, 222), AntiAlias=True,
                    Style=sk.Paint.kStroke_Style, StrokeWidth=26.0)
    core = sk.Paint(Color=sk.ColorSetARGB(int(255 * strength), 255, 255, 255), AntiAlias=True,
                    Style=sk.Paint.kStroke_Style, StrokeWidth=9.0)
    canvas.drawPath(bolt, glow)
    canvas.drawPath(bolt, core)


def draw_closing_curtains(canvas: sk.Canvas, close_u: float):
    """Crimson velvet side curtains sweeping smoothly inward across the final 1.5s hold."""
    if close_u <= 0.002:
        return
    cu = ease(close_u)
    panel_w = BASE_W * 0.52 * cu
    for side in (-1, 1):
        x0 = 0.0 if side == -1 else BASE_W - panel_w
        p = sk.Paint(AntiAlias=True, Color=sk.ColorSetARGB(252, 112, 22, 24))
        canvas.drawRect(sk.Rect.MakeXYWH(x0, 0, panel_w, BASE_H), p)
        # Rich darker velvet fold stripes
        fold_p = sk.Paint(AntiAlias=True, Color=sk.ColorSetARGB(120, 48, 8, 12))
        n_folds = 5
        fw = panel_w / n_folds
        for i in range(n_folds):
            fx = x0 + i * fw + fw * 0.45
            canvas.drawRect(sk.Rect.MakeXYWH(fx, 0, fw * 0.35, BASE_H), fold_p)
        # Gold fringe border on inner edge
        edge_x = x0 + panel_w if side == -1 else x0
        canvas.drawLine(edge_x, 0, edge_x, BASE_H,
                        sk.Paint(Color=sk.ColorSetARGB(245, 246, 196, 83),
                                 Style=sk.Paint.kStroke_Style, StrokeWidth=6.5, AntiAlias=True))


def render_frame(canvas: sk.Canvas, shot: dict, bg_img: sk.Image, pup_imgs: dict,
                 cast_meta: dict, t_local: float, t_abs: float, dur: float,
                 w: int, h: int, vig_paint: sk.Paint, samp: sk.SamplingOptions):
    sx, sy = w / BASE_W, h / BASE_H
    u = t_local / max(0.001, dur)
    v = ease(u)
    c_from = shot["camera"]["from"]
    c_to = shot["camera"]["to"]
    cx = c_from[0] + (c_to[0] - c_from[0]) * v
    cy = c_from[1] + (c_to[1] - c_from[1]) * v
    cz = c_from[2] + (c_to[2] - c_from[2]) * v

    # Micro camera shake right after the 04:17.55 lightning hard cut
    shake_x = shake_y = 0.0
    if shot["transition_in"] == "lightning_flash" and t_local < 0.35:
        damp = (1.0 - t_local / 0.35) ** 2
        shake_x = 18.0 * damp * math.sin(t_local * 72.0)
        shake_y = 11.0 * damp * math.cos(t_local * 84.0)

    canvas.clear(sk.ColorSetARGB(255, 16, 11, 20))
    canvas.save()
    canvas.scale(sx, sy)
    canvas.translate(shake_x, shake_y)

    # 1) Backlit stretched-cotton vertical backdrop with gentle parallax
    bg_w, bg_h = bg_img.width(), bg_img.height()
    bg_z = 1.0 + (cz - 1.0) * 0.45
    canvas.save()
    canvas.translate(BASE_W * 0.5 + (BASE_W * 0.5 - cx) * 0.2,
                     BASE_H * 0.5 + (BASE_H * 0.5 - cy) * 0.18)
    canvas.scale(bg_z * (BASE_W / bg_w) * 1.05, bg_z * (BASE_H / bg_h) * 1.05)
    canvas.drawImage(bg_img, -bg_w * 0.5, -bg_h * 0.5, samp)
    canvas.restore()

    # 2) Subtle live oil-lamp screen flicker
    flick = max(0.0, min(0.14, 0.045 + 0.025 * math.sin(t_abs * 7.1) + 0.018 * math.cos(t_abs * 12.7)))
    canvas.drawCircle(BASE_W * 0.5, BASE_H * 0.42, 520,
                      sk.Paint(Color=sk.ColorSetARGB(int(flick * 255), 255, 224, 150),
                               BlendMode=sk.BlendMode.kPlus, AntiAlias=True))

    # 3) Articulated shadow-puppet stage layer
    canvas.save()
    canvas.translate(BASE_W * 0.5, BASE_H * 0.5)
    canvas.scale(cz, cz)
    canvas.translate(-cx, -cy)

    rod_paint = sk.Paint(Color=sk.ColorSetARGB(155, 14, 10, 18), AntiAlias=True,
                         Style=sk.Paint.kStroke_Style, StrokeWidth=1.8)
    for idx, cid in enumerate(shot["characters"]):
        cfg = shot["blocking"][cid]
        meta = cast_meta[cid]
        body_piv = meta["layers"][0]["pivot"]
        sc = meta.get("scale", 1.0) * cfg.get("scale", 1.0)
        facing = cfg.get("facing", 1)
        x, y = cfg["x"], cfg["y"]

        sway_deg = 1.35 * math.sin(t_abs * 1.45 + idx * 1.85)
        bob_y = 5.0 * math.sin(t_abs * 1.25 + idx * 1.3)
        if cid == "crow":
            bob_y = 14.0 * math.sin(t_abs * 2.1)
        elif cid == "saturn_planet":
            sway_deg = 1.8 * math.sin(t_abs * 0.55)
            bob_y = 9.0 * math.sin(t_abs * 0.7)

        # Horizontal rod entrance slide (smooth over first 0.72s)
        slide_u = ease(t_local / 0.72) if shot["transition_in"] != "lightning_flash" else 1.0
        slide_x = (1.0 - slide_u) * (-42 if facing == 1 else 42)

        canvas.save()
        canvas.translate(x + slide_x, y + bob_y)
        canvas.rotate(sway_deg)
        canvas.scale(facing * sc, sc)

        # Thin vertical control rod rising from crown up to top theatre valance!
        rhx, rhy = meta.get("rod_head", [body_piv[0], 160])
        canvas.drawLine(rhx - body_piv[0], rhy - body_piv[1],
                        rhx - body_piv[0], -1450, rod_paint)

        # Draw main stained-goatskin puppet body
        canvas.drawImage(pup_imgs[cid]["body"], -body_piv[0], -body_piv[1], samp)

        # Draw hinged articulated front arm rotating around its visible brass shoulder pin!
        if "front_arm" in pup_imgs[cid]:
            shx, shy = meta["shoulder_attach"]
            apiv = meta["layers"][1]["pivot"]
            arm_rot = 7.5 * math.sin(t_abs * 1.55 + idx * 2.2)
            canvas.save()
            canvas.translate(shx - body_piv[0], shy - body_piv[1])
            canvas.rotate(arm_rot)
            canvas.drawImage(pup_imgs[cid]["front_arm"], -apiv[0], -apiv[1], samp)
            canvas.restore()

        canvas.restore()

    # 4) Animated particles
    draw_particles(canvas, shot["effects"], t_abs, seed=int(shot["shot_id"][1:]) * 97)
    canvas.restore()

    # 5) Crisp lightning flash cut at 04:17.55 (end of S19 + start of S20)
    if shot["transition_out"] == "lightning_hard_cut" and t_local > dur - 0.14:
        draw_lightning_cut_bolt(canvas, ease((t_local - (dur - 0.14)) / 0.14))
    if shot["transition_in"] == "lightning_flash" and t_local < 0.28:
        draw_lightning_cut_bolt(canvas, 1.0 - ease(t_local / 0.28))

    # 6) Smooth dissolve-style dip between shots (skip on hard lightning cut!)
    fade_a = 0.0
    if shot["transition_in"] != "lightning_flash" and t_local < 0.35:
        fade_a = max(fade_a, 1.0 - ease(t_local / 0.35))
    if shot["transition_out"] not in ("lightning_hard_cut", "curtain_close") and t_local > dur - 0.35:
        fade_a = max(fade_a, ease((t_local - (dur - 0.35)) / 0.35))
    if fade_a > 0.005:
        canvas.drawRect(sk.Rect.MakeWH(BASE_W, BASE_H),
                        sk.Paint(Color=sk.ColorSetARGB(int(fade_a * 255), 14, 9, 18)))

    # 7) Closing crimson velvet curtains over final 1.5s hold (06:29.49 -> 06:30.99)
    if shot["transition_out"] == "curtain_close" and t_local > dur - 1.55:
        draw_closing_curtains(canvas, (t_local - (dur - 1.55)) / 1.55)

    canvas.restore()

    # 8) Final radial theatre vignette
    canvas.drawRect(sk.Rect.MakeWH(w, h), vig_paint)


def load_shot_assets(shot: dict, cast_meta: dict) -> tuple[sk.Image, dict]:
    bg_img = load_img(ART / shot["bg_file"])
    pup_imgs = {}
    for cid in shot["characters"]:
        d = {}
        for lyr in cast_meta[cid]["layers"]:
            d[lyr["id"]] = load_img(ART / lyr["file"])
        pup_imgs[cid] = d
    return bg_img, pup_imgs


def make_vignette(w: int, h: int) -> sk.Paint:
    vp = sk.Paint()
    vp.setShader(sk.GradientShader.MakeRadial(
        (w * 0.5, h * 0.44), math.hypot(w, h) * 0.54,
        [sk.ColorSetARGB(0, 0, 0, 0), sk.ColorSetARGB(0, 0, 0, 0), sk.ColorSetARGB(130, 12, 8, 18)],
        [0.0, 0.50, 1.0]
    ))
    return vp


def render_shot_worker(args):
    shot, cast_meta, fps, enc_opt, w, h, force = args
    sid = shot["shot_id"]
    out_mp4 = CACHE / f"{sid}_{w}x{h}_{fps}.mp4"
    dur = shot["duration"]
    n_frames = max(1, int(round(shot["end"] * fps)) - int(round(shot["start"] * fps)))
    if not force and out_mp4.exists() and out_mp4.stat().st_size > 10_000:
        return (sid, str(out_mp4), n_frames, True)

    bg_img, pup_imgs = load_shot_assets(shot, cast_meta)
    surf = sk.Surface(w, h)
    canvas = surf.getCanvas()
    vig = make_vignette(w, h)
    samp = sk.SamplingOptions(sk.FilterMode.kLinear)
    tmp = out_mp4.with_suffix(".tmp.mp4")

    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
        "-vf", "scale=out_color_matrix=bt709,format=yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        *enc_opt, str(tmp)
    ]
    t0 = time.time()
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for i in range(n_frames):
            tl = i / fps
            render_frame(canvas, shot, bg_img, pup_imgs, cast_meta, tl, shot["start"] + tl,
                         dur, w, h, vig, samp)
            arr = surf.toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)
            proc.stdin.write(arr.tobytes())
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"FFmpeg failed on {sid}")
    tmp.replace(out_mp4)
    print(f"  [RENDER] {sid}: {n_frames} frames in {time.time()-t0:.1f}s", flush=True)
    return (sid, str(out_mp4), n_frames, False)


def render_previews(story: dict, cast_meta: dict, wanted_ids: list[str]):
    samp = sk.SamplingOptions(sk.FilterMode.kLinear)
    w, h = 540, 960
    vig = make_vignette(w, h)
    surf = sk.Surface(w, h)
    c = surf.getCanvas()
    for s in story["shots"]:
        if s["shot_id"] not in wanted_ids:
            continue
        bg_img, pup_imgs = load_shot_assets(s, cast_meta)
        tl = s["duration"] * 0.48
        if s["shot_id"] == "S19":
            tl = s["duration"] - 0.05  # capture lightning flash cut!
        render_frame(c, s, bg_img, pup_imgs, cast_meta, tl, s["start"] + tl,
                     s["duration"], w, h, vig, samp)
        arr = surf.toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)
        out = PREVIEW / f"{s['shot_id']}.png"
        Image.fromarray(arr, mode="RGBA").convert("RGB").save(out)
        print(f"  [PREVIEW] {out}")


def build_storyboard_sheet(story: dict, cast_meta: dict):
    shots = story["shots"]
    tw, th = 270, 480
    cols = 6
    rows = (len(shots) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * th), (16, 11, 20))
    vig = make_vignette(tw, th)
    samp = sk.SamplingOptions(sk.FilterMode.kLinear)
    surf = sk.Surface(tw, th)
    c = surf.getCanvas()
    for i, s in enumerate(shots):
        bg_img, pup_imgs = load_shot_assets(s, cast_meta)
        tl = s["duration"] * 0.5
        render_frame(c, s, bg_img, pup_imgs, cast_meta, tl, s["start"] + tl,
                     s["duration"], tw, th, vig, samp)
        arr = surf.toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)
        tile = Image.fromarray(arr, mode="RGBA").convert("RGB")
        sheet.paste(tile, ((i % cols) * tw, (i // cols) * th))
    out = FINAL / "storyboard.jpg"
    sheet.save(out, quality=92)
    print(f"[QA] Saved storyboard contact sheet -> {out}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--width", type=int, default=1080)
    ap.add_argument("--height", type=int, default=1920)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--preset", type=str, default="veryfast")
    ap.add_argument("--crf", type=str, default="18")
    ap.add_argument("--shot", type=str, default="")
    ap.add_argument("--assemble-only", action="store_true")
    ap.add_argument("--storyboard-only", action="store_true")
    ap.add_argument("--preview-shots", type=str, default="")
    ap.add_argument("--mix-file", type=str, default=str(PROJ / "audio" / "mixed_audio.m4a"))
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    story = json.loads((PROJ / "story.json").read_text(encoding="utf-8"))
    cast_meta = load_cast()

    if args.preview_shots:
        render_previews(story, cast_meta, [x.strip() for x in args.preview_shots.split(",") if x.strip()])
        return
    if args.storyboard_only:
        build_storyboard_sheet(story, cast_meta)
        return

    enc_opt = detect_encoder(args.preset, args.crf)
    if args.shot:
        wanted = {x.strip() for x in args.shot.split(",") if x.strip()}
        shots = [s for s in story["shots"] if s["shot_id"] in wanted]
        if not shots:
            raise ValueError(f"No matching shots for {args.shot}")
        for s in shots:
            render_shot_worker((s, cast_meta, args.fps, enc_opt, args.width, args.height, args.force))
        return

    shots = story["shots"]
    if args.assemble_only:
        build_storyboard_sheet(story, cast_meta)
        order_map = {}
        for s in shots:
            sid = s["shot_id"]
            p = CACHE / f"{sid}_{args.width}x{args.height}_{args.fps}.mp4"
            if not p.exists():
                raise FileNotFoundError(f"Missing segment: {p}")
            nf = max(1, int(round(s["end"] * args.fps)) - int(round(s["start"] * args.fps)))
            order_map[sid] = (sid, str(p), nf, True)
    else:
        tasks = [(s, cast_meta, args.fps, enc_opt, args.width, args.height, args.force) for s in shots]
        with cf.ProcessPoolExecutor(max_workers=max(1, min(4, os.cpu_count() or 2))) as ex:
            results = list(ex.map(render_shot_worker, tasks))
        order_map = {r[0]: r for r in results}

    seg_list = FINAL / "segments.txt"
    total_frames = 0
    lines = []
    for s in shots:
        sid, path, nf, _ = order_map[s["shot_id"]]
        lines.append(f"file '{Path(path).resolve().as_posix()}'")
        total_frames += nf
    seg_list.write_text("\n".join(lines), encoding="utf-8")

    raw_film = FINAL / "raw_puppet_video.mp4"
    mix_file = Path(args.mix_file)
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
        "-i", str(seg_list), "-i", str(mix_file),
        "-c:v", "copy", "-c:a", "copy", "-shortest", "-movflags", "+faststart",
        str(raw_film)
    ], check=True)
    print(f"[DONE] Clean master -> {raw_film} ({total_frames} frames)", flush=True)

    ass_path = (FINAL / "captions.ass").as_posix().replace(":", r"\:")
    sub_film = FINAL / "shani_shadow_puppet_9x16.mp4"
    print("[SUBS] Burning Telugu Noto Serif Telugu ASS subtitles (MarginV=420 safe zone)...", flush=True)
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", str(raw_film),
        "-vf", f"ass='{ass_path}'",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:v", "libx264", "-crf", "18", "-preset", args.preset,
        "-c:a", "copy", "-movflags", "+faststart",
        str(sub_film)
    ], check=True)

    probe = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(sub_film)
    ]).decode())
    vs = next(x for x in probe["streams"] if x["codec_type"] == "video")
    aus = next(x for x in probe["streams"] if x["codec_type"] == "audio")
    qc = {
        "file": sub_film.name,
        "width": vs["width"],
        "height": vs["height"],
        "fps": vs["avg_frame_rate"],
        "frames": total_frames,
        "duration_s": round(float(probe["format"]["duration"]), 3),
        "size_mb": round(sub_film.stat().st_size / (1024 * 1024), 2),
        "video_codec": vs["codec_name"],
        "pix_fmt": vs["pix_fmt"],
        "audio_codec": aus["codec_name"],
        "audio_sample_rate": aus["sample_rate"],
    }
    (FINAL / "film.qc.json").write_text(json.dumps(qc, indent=2), encoding="utf-8")
    print(f"[QC] {json.dumps(qc)}", flush=True)


if __name__ == "__main__":
    main()
