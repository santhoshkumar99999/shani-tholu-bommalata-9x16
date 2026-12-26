"""Build the complete vertical 9:16 (1080x1920, 30fps) storyboard story.json
for the Lord Shani Tholu Bommalata shadow-puppet video, locked to exact audio timestamps:
  - Total duration: 390.986s (389.486s narration + 1.5s hold & curtain fade-out)
  - Abrupt edit cut at 257.55s (04:17.55): crisp lightning-flash hard cut from
    Shani's wife's curse (S22) straight into Hanuman's scene (S23)!
  - Every puppet face kept cleanly inside central 1080x1350 safe frame (y ~ 480..1240).
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "shani_project" / "story.json"

# (shot_id, start, end, bg_file, mood, cast_dict, effects, trans_in, trans_out, note)
# cast_dict: {cid: {x, y, facing, scale, arm_amp}}
SHOT_SPECS = [
    # --- ACT 1: HOOK & MYSTERY (00:00 -> 00:48.6) ---
    ("S01", 0.0,   10.2,  "bg/bg_01_hook.png",    "prophecy",
     {"shani_shila": {"x": 540, "y": 1170, "facing": 1, "scale": 1.05}},
     [{"name": "gold", "x": 540, "y": 900, "count": 28}, {"name": "dust", "count": 24}],
     "fade", "dissolve", "Opening hook: black stone shrine with oil pouring & glowing diya"),
    ("S02", 10.2,  22.9,  "bg/bg_01_hook.png",    "prophecy",
     {"shani": {"x": 540, "y": 1175, "facing": 1, "scale": 1.02},
      "crow":  {"x": 270, "y": 640,  "facing": 1, "scale": 0.65}},
     [{"name": "mist", "x": 540, "y": 1080, "count": 10}, {"name": "dust", "count": 26}],
     "dissolve", "dissolve", "The one deity people pray to keep away — His name is Shani"),
    ("S03", 22.9,  35.6,  "bg/bg_04_conflict.png","conflict",
     {"ravana": {"x": 310, "y": 1185, "facing": 1,  "scale": 0.88},
      "shani":  {"x": 775, "y": 1180, "facing": -1, "scale": 0.96}},
     [{"name": "sparks", "x": 540, "y": 820, "count": 26}, {"name": "lightning", "count": 1}],
     "dissolve", "dissolve", "Even Ravana who conquered heaven feared Shani's gaze"),
    ("S04", 35.6,  48.6,  "bg/bg_03_chhaya.png",  "pathos",
     {"shani_child": {"x": 540, "y": 1185, "facing": 1, "scale": 1.04}},
     [{"name": "dust", "count": 30}, {"name": "mist", "x": 540, "y": 1100, "count": 8}],
     "dissolve", "dissolve", "Pause at 00:38.5 -> lonely child even his own father rejected"),

    # --- ACT 2: SURYA, SAMJNA & CHHAYA (00:48.6 -> 01:47.6) ---
    ("S05", 48.6,  64.2,  "bg/bg_02_surya.png",   "divine",
     {"surya":  {"x": 360, "y": 1180, "facing": 1,  "scale": 0.94},
      "samjna": {"x": 745, "y": 1185, "facing": -1, "scale": 0.92}},
     [{"name": "gold", "x": 540, "y": 760, "count": 32}],
     "dissolve", "dissolve", "Lord Surya radiant in gold & goddess Samjna"),
    ("S06", 64.2,  80.5,  "bg/bg_02_surya.png",   "conflict",
     {"surya":  {"x": 350, "y": 1180, "facing": 1,  "scale": 0.98},
      "samjna": {"x": 765, "y": 1185, "facing": -1, "scale": 0.88}},
     [{"name": "fire", "x": 350, "y": 760, "count": 30}, {"name": "sparks", "x": 540, "y": 720, "count": 20}],
     "dissolve", "dissolve", "Surya's blazing heat burns Samjna's eyes and skin"),
    ("S07", 80.5,  94.3,  "bg/bg_03_chhaya.png",  "prophecy",
     {"samjna": {"x": 335, "y": 1185, "facing": 1,  "scale": 0.92},
      "chhaya": {"x": 755, "y": 1185, "facing": -1, "scale": 0.92}},
     [{"name": "mist", "x": 540, "y": 980, "count": 12}, {"name": "dust", "count": 28}],
     "dissolve", "dissolve", "Samjna breathes life into her own shadow — Chhaya"),
    ("S08", 94.3,  107.6, "bg/bg_02_surya.png",   "divine",
     {"surya":  {"x": 355, "y": 1180, "facing": 1,  "scale": 0.94},
      "chhaya": {"x": 745, "y": 1185, "facing": -1, "scale": 0.92}},
     [{"name": "gold", "x": 540, "y": 780, "count": 26}],
     "dissolve", "dissolve", "Even Surya who sees all cannot recognize the swap"),

    # --- ACT 3: BIRTH & REJECTION OF SHANI (01:47.6 -> 02:14.5) ---
    ("S09", 107.6, 123.0, "bg/bg_03_chhaya.png",  "pathos",
     {"chhaya":      {"x": 450, "y": 1185, "facing": 1,  "scale": 0.94},
      "shani_child": {"x": 725, "y": 1190, "facing": -1, "scale": 0.78}},
     [{"name": "dust", "count": 28}, {"name": "gold", "x": 725, "y": 880, "count": 16}],
     "dissolve", "dissolve", "Harsh tapas in blazing sun; child Shani born dark as Amavasya"),
    ("S10", 123.0, 134.5, "bg/bg_03_chhaya.png",  "pathos",
     {"surya":       {"x": 325, "y": 1180, "facing": 1,  "scale": 0.96},
      "shani_child": {"x": 730, "y": 1190, "facing": -1, "scale": 0.84}},
     [{"name": "mist", "x": 540, "y": 1060, "count": 10}, {"name": "dust", "count": 24}],
     "dissolve", "dissolve", "Surya rejects the newborn son — 'He is not my child!'"),

    # --- ACT 4: YAMA CONFLICT, REVELATION & LONELINESS (02:14.5 -> 03:13.8) ---
    ("S11", 134.5, 150.0, "bg/bg_04_conflict.png","conflict",
     {"yama":   {"x": 315, "y": 1180, "facing": 1,  "scale": 0.94},
      "chhaya": {"x": 765, "y": 1185, "facing": -1, "scale": 0.92}},
     [{"name": "lightning", "count": 1}, {"name": "sparks", "x": 540, "y": 780, "count": 28}],
     "dissolve", "dissolve", "Yama raises his foot in anger; Chhaya curses him"),
    ("S12", 150.0, 163.5, "bg/bg_02_surya.png",   "conflict",
     {"surya":  {"x": 335, "y": 1180, "facing": 1,  "scale": 0.96},
      "chhaya": {"x": 755, "y": 1185, "facing": -1, "scale": 0.90}},
     [{"name": "fire", "x": 335, "y": 760, "count": 20}],
     "dissolve", "dissolve", "Surya confronts Chhaya; the truth emerges"),
    ("S13", 163.5, 182.6, "bg/bg_02_surya.png",   "divine",
     {"surya":  {"x": 360, "y": 1180, "facing": 1,  "scale": 0.96},
      "samjna": {"x": 745, "y": 1185, "facing": -1, "scale": 0.92}},
     [{"name": "gold", "x": 540, "y": 720, "count": 38}, {"name": "shockwave", "x": 360, "y": 640, "count": 1}],
     "dissolve", "dissolve", "Vishwakarma trims Surya's heat into Chakra, Trishul & Shula"),
    ("S14", 182.6, 193.8, "bg/bg_03_chhaya.png",  "pathos",
     {"shani_child": {"x": 540, "y": 1188, "facing": 1, "scale": 0.96}},
     [{"name": "dust", "count": 30}, {"name": "mist", "x": 540, "y": 1100, "count": 10}],
     "dissolve", "dissolve", "Happy ending for all — except Shani (sigh pause at 03:13.2)"),

    # --- ACT 5: KASHI TAPAS & LORD SHIVA'S BOON (03:13.8 -> 04:00.2) ---
    ("S15", 193.8, 208.9, "bg/bg_05_kashi.png",   "divine",
     {"shani": {"x": 350, "y": 1185, "facing": 1,  "scale": 0.92},
      "shiva": {"x": 745, "y": 1175, "facing": -1, "scale": 1.00}},
     [{"name": "gold", "x": 745, "y": 680, "count": 34}, {"name": "petals", "x": 540, "y": 240, "count": 20}],
     "dissolve", "dissolve", "Shani meditates in Kashi; Lord Shiva appears before him"),
    ("S16", 208.9, 221.8, "bg/bg_05_kashi.png",   "divine",
     {"shiva": {"x": 360, "y": 1175, "facing": 1,  "scale": 0.98},
      "shani": {"x": 745, "y": 1180, "facing": -1, "scale": 0.98}},
     [{"name": "shockwave", "x": 540, "y": 720, "count": 1}, {"name": "gold", "x": 540, "y": 760, "count": 36}],
     "dissolve", "dissolve", "Shiva grants justice: Karma Phala Nyayadheesha"),
    ("S17", 221.8, 240.2, "bg/bg_01_hook.png",    "prophecy",
     {"shani": {"x": 540, "y": 1180, "facing": 1, "scale": 1.04},
      "crow":  {"x": 270, "y": 635,  "facing": 1, "scale": 0.72}},
     [{"name": "gold", "x": 540, "y": 720, "count": 28}, {"name": "dust", "count": 28}],
     "dissolve", "dissolve", "Elevated to Navagrahas on crow vahana — Shanaishchara (pause 04:00)"),

    # --- ACT 6: SHANI'S WIFE'S CURSE (04:00.2 -> 04:17.55 EXACT HARD CUT!) ---
    ("S18", 240.2, 249.6, "bg/bg_06_curse.png",   "pathos",
     {"shani":      {"x": 335, "y": 1185, "facing": 1,  "scale": 0.94},
      "shani_wife": {"x": 755, "y": 1185, "facing": -1, "scale": 0.94}},
     [{"name": "petals", "x": 540, "y": 240, "count": 22}, {"name": "dust", "count": 20}],
     "dissolve", "dissolve", "Shani deep in meditation; his adorned wife approaches"),
    ("S19", 249.6, 257.55,"bg/bg_06_curse.png",   "conflict",
     {"shani":      {"x": 325, "y": 1185, "facing": 1,  "scale": 0.94},
      "shani_wife": {"x": 735, "y": 1185, "facing": -1, "scale": 0.98}},
     [{"name": "sparks", "x": 700, "y": 720, "count": 26}, {"name": "lightning", "count": 1}],
     "dissolve", "lightning_hard_cut", "Wife's curse! EXACT lightning-flash hard cut at 04:17.55"),

    # --- ACT 7: HANUMAN & SHANI (04:17.55 -> 04:49.2) ---
    ("S20", 257.55,270.9, "bg/bg_07_hanuman.png", "conflict",
     {"hanuman": {"x": 350, "y": 1175, "facing": 1,  "scale": 1.00},
      "shani":   {"x": 775, "y": 1190, "facing": -1, "scale": 0.90}},
     [{"name": "lightning", "count": 1}, {"name": "fire", "x": 540, "y": 820, "count": 32},
      {"name": "shockwave", "x": 540, "y": 820, "count": 1}],
     "lightning_flash", "dissolve", "Hanuman binds Shani with tail across Ramasetu stones!"),
    ("S21", 270.9, 281.8, "bg/bg_07_hanuman.png", "divine",
     {"hanuman": {"x": 355, "y": 1175, "facing": 1,  "scale": 0.98},
      "shani":   {"x": 745, "y": 1185, "facing": -1, "scale": 0.94}},
     [{"name": "gold", "x": 540, "y": 780, "count": 30}],
     "dissolve", "dissolve", "Hanuman offers soothing oil; Shani gives eternal vow"),
    ("S22", 281.8, 289.2, "bg/bg_01_hook.png",    "divine",
     {"shani_shila": {"x": 360, "y": 1185, "facing": 1,  "scale": 0.88},
      "hanuman":     {"x": 760, "y": 1178, "facing": -1, "scale": 0.90}},
     [{"name": "gold", "x": 360, "y": 860, "count": 24}],
     "dissolve", "dissolve", "Saturday oil offering & Hanuman worship for protection"),

    # --- ACT 8: KING VIKRAMADITYA OF UJJAIN (04:49.2 -> 06:05.0) ---
    ("S23", 289.2, 305.4, "bg/bg_08_ujjain.png",  "divine",
     {"vikramaditya": {"x": 540, "y": 1180, "facing": 1, "scale": 1.02}},
     [{"name": "gold", "x": 540, "y": 740, "count": 28}],
     "dissolve", "dissolve", "Proud King Vikramaditya in Ujjain court (pause 04:59.9)"),
    ("S24", 305.4, 320.2, "bg/bg_08_ujjain.png",  "conflict",
     {"vikramaditya": {"x": 330, "y": 1180, "facing": 1,  "scale": 0.94},
      "shani":        {"x": 755, "y": 1180, "facing": -1, "scale": 0.96}},
     [{"name": "sparks", "x": 540, "y": 760, "count": 24}],
     "dissolve", "dissolve", "Vikramaditya mocks Shani; fortune turns upside down"),
    ("S25", 320.2, 338.3, "bg/bg_09_hardship.png","pathos",
     {"vikramaditya": {"x": 540, "y": 1190, "facing": 1, "scale": 0.94}},
     [{"name": "dust", "count": 30}, {"name": "mist", "x": 540, "y": 1100, "count": 10}],
     "dissolve", "dissolve", "Falsely accused; 7.5 years turning the oil press (Sade Sati)"),
    ("S26", 338.3, 349.6, "bg/bg_09_hardship.png","divine",
     {"vikramaditya": {"x": 540, "y": 1185, "facing": 1, "scale": 0.98}},
     [{"name": "gold", "x": 540, "y": 780, "count": 38}, {"name": "petals", "x": 540, "y": 280, "count": 22}],
     "dissolve", "dissolve", "Sings so sweetly city lamps light themselves!"),
    ("S27", 349.6, 365.0, "bg/bg_08_ujjain.png",  "divine",
     {"vikramaditya": {"x": 335, "y": 1180, "facing": 1,  "scale": 0.94},
      "shani":        {"x": 755, "y": 1180, "facing": -1, "scale": 0.96}},
     [{"name": "gold", "x": 540, "y": 740, "count": 36}, {"name": "shockwave", "x": 540, "y": 740, "count": 1}],
     "dissolve", "dissolve", "Selfless prayer moves Shani; limbs & kingdom restored"),

    # --- ACT 9: COSMIC SATURN FINALE + 1.5s HOLD (06:05.0 -> 06:30.986) ---
    ("S28", 365.0, 380.6, "bg/bg_10_cosmic.png",  "prophecy",
     {"saturn_planet": {"x": 540, "y": 820, "facing": 1, "scale": 1.08}},
     [{"name": "gold", "x": 540, "y": 820, "count": 26}, {"name": "dust", "count": 28}],
     "dissolve", "dissolve", "Faint golden star Saturn — slowest planet, 29.5 yrs orbit"),
    ("S29", 380.6, 390.986,"bg/bg_10_cosmic.png", "prophecy",
     {"saturn_planet": {"x": 540, "y": 700, "facing": 1, "scale": 0.86},
      "shani":         {"x": 540, "y": 1225,"facing": 1, "scale": 0.88}},
     [{"name": "gold", "x": 540, "y": 720, "count": 32}, {"name": "dust", "count": 30}],
     "dissolve", "curtain_close", "Shanaishchara finale + 1.5s hold & crimson curtain close!"),
]


def main():
    shots = []
    for sid, s0, s1, bg, mood, cast, effs, tin, tout, note in SHOT_SPECS:
        # Ground standing puppets cleanly onto the ornate theatre stage apron (~1350)
        grounded_cast = {}
        for cid, cfg in cast.items():
            ncfg = dict(cfg)
            if cid not in ("crow", "saturn_planet") and ncfg["y"] >= 1150:
                ncfg["y"] = 1345 if cid == "shani_shila" else 1350
            grounded_cast[cid] = ncfg
        # Gentle parallax push-in 1.00 -> 1.07x (or alternate slight pull-out for variety)
        idx = int(sid[1:])
        z0, z1 = (1.00, 1.07) if idx % 2 == 1 else (1.055, 1.00)
        shots.append({
            "shot_id": sid,
            "start": round(s0, 3),
            "end": round(s1, 3),
            "duration": round(s1 - s0, 3),
            "bg_file": bg,
            "mood": mood,
            "characters": list(grounded_cast.keys()),
            "blocking": grounded_cast,
            "camera": {"from": [540, 960, z0], "to": [540, 948, z1]},
            "effects": effs,
            "transition_in": tin,
            "transition_out": tout,
            "note": note,
        })
    story = {
        "title": "Lord Shani — Telugu Tholu Bommalata 9:16",
        "width": 1080,
        "height": 1920,
        "fps": 30,
        "duration": 390.986,
        "edit_flash_sec": 257.55,
        "shots": shots,
    }
    OUT.write_text(json.dumps(story, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[STORY] Saved {len(shots)} shots covering 0.0 -> {shots[-1]['end']:.3f}s -> {OUT}")


if __name__ == "__main__":
    main()
