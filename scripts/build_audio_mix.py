"""Synthesize the chapter-mapped traditional Indian classical score (tanpura drone,
bansuri flute, veena accents, mridangam/pakhawaj pulses, 04:17.55 impact hit,
pause swells at 00:38/03:13/04:00/04:59, and 1.5s closing fade-out) and mix it
with voice_master_norm.wav (-14 LUFS) using FFmpeg sidechain ducking (-18 to -22 dB).
Outputs compact stereo AAC (shani_project/audio/mixed_audio.m4a, 48kHz, 192kbps).
"""
import subprocess
import wave
from pathlib import Path
import numpy as np
from scipy import signal

ROOT = Path(__file__).resolve().parents[1]
VOICE_NORM = ROOT / "audio" / "voice_master_norm.wav"
OUT_SCORE = ROOT / "shani_project" / "audio" / "score_shani.wav"
OUT_MIX = ROOT / "shani_project" / "audio" / "mixed_audio.m4a"
OUT_SCORE.parent.mkdir(parents=True, exist_ok=True)

SR = 48000
SA = 146.832  # D3 — deep mythic center matching baritone Telugu narration
TOTAL_S = 390.986  # 389.486s voice + 1.5s smooth hold/fade-out
EDIT_CUT_S = 257.55
PAUSE_SWELLS = [38.5, 193.2, 240.2, 299.9]

RATIOS = {
    "S": 1.0, "r": 16 / 15, "R": 9 / 8, "g": 6 / 5, "G": 5 / 4,
    "m": 4 / 3, "M": 45 / 32, "P": 3 / 2, "d": 8 / 5, "D": 5 / 3,
    "n": 9 / 5, "N": 15 / 8, "S'": 2.0, "g'": 2.0 * 6 / 5, "P'": 3.0,
}

CHAPTER_SCORES = [
    (0.0,    48.6,  "prophecy"),  # Hook + Ravana + lonely boy
    (48.6,  107.6,  "divine"),    # Surya + Samjna + Chhaya
    (107.6, 134.5,  "pathos"),    # Chhaya tapas + Shani birth + rejection
    (134.5, 193.8,  "conflict"),  # Yama curse + Vishwakarma + Shani left alone
    (193.8, 240.2,  "divine"),    # Kashi tapas + Shiva grants Nyayadheesha
    (240.2, 257.55, "pathos"),    # Shani's wife's curse up to abrupt edit cut!
    (257.55,289.2,  "conflict"),  # Hanuman tail + bridge stones + healing oil
    (289.2, 314.8,  "divine"),    # King Vikramaditya proud court
    (314.8, 349.6,  "pathos"),    # Exile, oil press, 7.5 yrs, sweet song
    (349.6, 365.0,  "divine"),    # Compassion & restoration
    (365.0, 390.986,"prophecy"),  # Cosmic Saturn finale + 1.5s fade-out
]


def tanpura_drone(dur_s: float, root_hz: float = SA, seed: int = 101) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int(dur_s * SR)
    out = np.zeros(n, dtype=np.float64)
    t = np.arange(n) / SR
    for mult, amp in [(0.5, 0.22), (1.0, 0.30), (1.5, 0.15), (2.0, 0.09)]:
        lfo = 1.0 + 0.06 * np.sin(2 * np.pi * (0.08 + 0.03 * mult) * t + rng.uniform(0, 6.28))
        out += amp * lfo * np.sin(2 * np.pi * root_hz * mult * t)
    pattern = [1.5, 2.0, 2.0, 1.0]
    pluck_len = int(4.0 * SR)
    step = int(1.7 * SR)
    pt = np.arange(pluck_len) / SR
    for k, pos in enumerate(range(0, n, step)):
        freq = root_hz * pattern[k % 4]
        sig = np.zeros(pluck_len, dtype=np.float64)
        for h in range(1, 8):
            decay = np.exp(-pt * (0.45 + 0.26 * h))
            swell = 1.0 - np.exp(-pt * (26.0 / (0.6 + 0.25 * h)))
            sig += (0.25 / (h ** 0.95)) * swell * decay * np.sin(2 * np.pi * freq * h * pt)
        end = min(n, pos + pluck_len)
        out[pos:end] += sig[:end - pos] * 0.28
    return out


def bansuri_note(freq: float, dur_s: float, amp: float = 0.26, rng=None, prev_freq=None) -> np.ndarray:
    if rng is None:
        rng = np.random.default_rng(7)
    n = max(64, int(dur_s * SR))
    t = np.arange(n) / SR
    f_env = np.full(n, freq)
    if prev_freq is not None:
        gn = min(n, int(0.16 * SR))
        f_env[:gn] = prev_freq + (freq - prev_freq) * (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, gn)))
    f_env *= 1.0 + 0.006 * np.clip((t - 0.2) / 0.5, 0, 1) * np.sin(2 * np.pi * 4.7 * t)
    ph = 2 * np.pi * np.cumsum(f_env) / SR
    tone = 0.78 * np.sin(ph) + 0.16 * np.sin(2 * ph) + 0.04 * np.sin(3 * ph)
    b, a = signal.butter(2, [max(80, freq * 0.7) / (SR / 2), min(SR / 2 - 200, freq * 2.1) / (SR / 2)], btype="band")
    air = signal.lfilter(b, a, rng.standard_normal(n)) * 0.04
    env = (np.minimum(1.0, t / 0.24) * np.minimum(1.0, (dur_s - t) / 0.36)).clip(0, 1) ** 1.15
    return (tone + air) * env * amp


def veena_pluck(freq: float, dur_s: float = 2.6, amp: float = 0.22) -> np.ndarray:
    n = int(dur_s * SR)
    t = np.arange(n) / SR
    f_env = freq * (1.0 - 0.007 * np.exp(-t * 16.0))
    ph = 2 * np.pi * np.cumsum(f_env) / SR
    sig = sum(w * np.exp(-t * d) * np.sin(h * ph)
              for h, w, d in [(1, 1.0, 1.1), (2, 0.45, 1.9), (3, 0.24, 2.8), (4, 0.12, 3.8)])
    return sig * np.minimum(1.0, t / 0.009) * amp


def drum_hit(kind: str, amp: float = 0.48) -> np.ndarray:
    if kind == "impact":
        # Deep crisp cinematic pakhawaj + distant thunder crack for 04:17.55 edit cut!
        dur = 1.65
        t = np.arange(int(dur * SR)) / SR
        f = 95.0 * np.exp(-t * 3.8) + 42.0
        sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.6)
        rng = np.random.default_rng(417)
        b, a = signal.butter(2, [140 / (SR / 2), 1800 / (SR / 2)], "band")
        crack = signal.lfilter(b, a, rng.standard_normal(len(t))) * np.exp(-t * 6.5) * 0.55
        return (sub * 0.85 + crack) * amp * np.minimum(1.0, t / 0.003)
    if kind == "dha":
        dur = 0.62
        t = np.arange(int(dur * SR)) / SR
        f = 80.0 + 52.0 * np.exp(-t * 28.0)
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6.5)
                + 0.20 * np.sin(2 * np.pi * 240.0 * t) * np.exp(-t * 16.0)) * amp * np.minimum(1.0, t / 0.004)
    dur = 0.20
    t = np.arange(int(dur * SR)) / SR
    rng = np.random.default_rng(19)
    ring = np.sin(2 * np.pi * SA * 2.5 * t) * np.exp(-t * 24.0)
    b, a = signal.butter(2, [900 / (SR / 2), 3400 / (SR / 2)], "band")
    slap = signal.lfilter(b, a, rng.standard_normal(len(t))) * np.exp(-t * 34.0) * 0.42
    return (ring * 0.68 + slap) * amp * np.minimum(1.0, t / 0.002)


def build_melody(dur_s, notes, inst, mult, nd_range, p_range, amp, seed):
    rng = np.random.default_rng(seed)
    n = int(dur_s * SR)
    out = np.zeros(n, dtype=np.float64)
    cur = rng.uniform(0.4, 1.4)
    prev = None
    idx = 0
    while cur < dur_s - 1.5:
        sym = notes[idx % len(notes)] if rng.random() > 0.25 else rng.choice(notes)
        freq = SA * mult * RATIOS[sym]
        nd = rng.uniform(*nd_range)
        sig = bansuri_note(freq, nd, amp, rng, prev) if inst == "bansuri" else veena_pluck(freq, nd + 1.1, amp)
        i0 = int(cur * SR)
        i1 = min(n, i0 + len(sig))
        out[i0:i1] += sig[:i1 - i0]
        prev = freq
        cur += nd * 0.80 + rng.uniform(*p_range)
        idx += 1
    return out


def temple_reverb(x: np.ndarray) -> np.ndarray:
    out = x.copy()
    for d_s, g in [(0.09, 0.22), (0.18, 0.16), (0.31, 0.12), (0.49, 0.085), (0.76, 0.055)]:
        d = int(d_s * SR)
        if d < len(x):
            out[d:] += x[:-d] * g
    b, a = signal.butter(2, 4200 / (SR / 2), "low")
    return 0.72 * out + 0.28 * signal.lfilter(b, a, out)


def render_section(mood: str, dur_s: float, seed: int) -> np.ndarray:
    n = int(dur_s * SR)
    bed = tanpura_drone(dur_s, SA * (0.94 if mood == "conflict" else 1.0), seed) * 0.48
    if mood == "prophecy":
        bed += build_melody(dur_s, ["S", "g", "m", "P", "d", "P", "g", "S"], "bansuri", 2.0, (2.8, 4.8), (1.0, 2.4), 0.30, seed)
        bed += build_melody(dur_s, ["S'", "P'", "g'", "S'"], "veena", 2.0, (1.5, 2.6), (3.0, 5.5), 0.14, seed + 3)
    elif mood == "divine":
        bed += build_melody(dur_s, ["S", "R", "G", "P", "D", "S'", "D", "P", "G", "S"], "veena", 2.0, (1.2, 2.3), (0.5, 1.3), 0.28, seed)
        bed += build_melody(dur_s, ["G", "P", "D", "P", "G", "R", "S"], "bansuri", 2.0, (2.6, 4.5), (1.1, 2.5), 0.26, seed + 5)
    elif mood == "pathos":
        bed += build_melody(dur_s, ["S", "R", "g", "P", "D", "P", "g", "r", "S"], "bansuri", 2.0, (3.0, 5.0), (0.9, 2.3), 0.38, seed)
    elif mood == "conflict":
        t = np.arange(n) / SR
        bed += 0.22 * np.sin(2 * np.pi * (SA * 0.5) * t) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.2 * t))
        tala = ["dha", "ta", "dha", "ta", "dha", "dha", "ta", "ta"]
        step = 0.55
        pos, k = 0.2, 0
        while pos < dur_s - 0.5:
            hit = drum_hit(tala[k % len(tala)], 0.38 if tala[k % len(tala)] == "dha" else 0.24)
            i0 = int(pos * SR)
            i1 = min(n, i0 + len(hit))
            bed[i0:i1] += hit[:i1 - i0]
            pos += step
            k += 1
        bed += build_melody(dur_s, ["S", "r", "S", "d", "P", "r", "S"], "bansuri", 1.0, (2.4, 3.8), (1.4, 2.6), 0.20, seed)
    fade_n = min(n // 4, int(1.4 * SR))
    r = np.linspace(0, 1, fade_n)
    bed[:fade_n] *= r
    bed[-fade_n:] *= r[::-1]
    return temple_reverb(bed)


def main():
    total_n = int(round(TOTAL_S * SR))
    full = np.zeros(total_n, dtype=np.float64)
    print(f"[BGM] Composing {TOTAL_S:.2f}s classical score for Lord Shani...", flush=True)
    for idx, (s0, s1, mood) in enumerate(CHAPTER_SCORES):
        pad = 1.4 if idx < len(CHAPTER_SCORES) - 1 else 0.0
        seg = render_section(mood, (s1 - s0) + pad, seed=700 + idx * 41)
        i0 = int(round(s0 * SR))
        i1 = min(total_n, i0 + len(seg))
        full[i0:i1] += seg[:i1 - i0]

    # Subtle gentle swells at narrator's natural sighs/pauses
    t_all = np.arange(total_n) / SR
    swell_env = np.ones(total_n, dtype=np.float64)
    for ps in PAUSE_SWELLS:
        swell_env += 0.38 * np.exp(-((t_all - ps) / 1.15) ** 2)
    full *= swell_env

    # Normalize score cleanly before adding exact 04:17.55 percussion impact
    peak = max(1e-6, np.max(np.abs(full)))
    full = full / peak * 0.66

    # Crisp thunder/pakhawaj impact locked to the abrupt 04:17.55 edit cut!
    imp = drum_hit("impact", 0.90)
    ci = int(round(EDIT_CUT_S * SR))
    ci_end = min(total_n, ci + len(imp))
    full[ci:ci_end] += imp[:ci_end - ci]

    # Smooth 1.5-second ending fade-out (06:29.49 -> 06:30.99)
    fade_start = int(round(389.0 * SR))
    fn = total_n - fade_start
    if fn > 0:
        full[fade_start:] *= np.linspace(1.0, 0.0, fn) ** 1.6

    peak2 = max(1e-6, np.max(np.abs(full)))
    full = full / peak2 * 0.85
    pcm = (np.clip(full, -1.0, 1.0) * 32767).astype("<i2")
    with wave.open(str(OUT_SCORE), "wb") as wf:
        wf.setparams((1, 2, SR, 0, "NONE", ""))
        wf.writeframes(pcm.tobytes())
    print(f"[BGM] Saved score -> {OUT_SCORE} ({len(pcm)/SR:.2f}s)", flush=True)

    # Mix voice_master_norm.wav (-14 LUFS) + sidechain-ducked score (-18 to -22 dB under voice)
    print("[MIX] Applying sidechain ducking and mastering stereo AAC...", flush=True)
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(VOICE_NORM), "-i", str(OUT_SCORE),
        "-filter_complex",
        "[0:a]aresample=48000,asplit=2[vo_sc][vo_mix];"
        "[1:a]aresample=48000,pan=stereo|c0=c0|c1=c0,volume=0.34[bgm_raw];"
        "[bgm_raw][vo_sc]sidechaincompress=threshold=0.018:ratio=8:attack=35:release=380:makeup=1[bgm_duck];"
        "[vo_mix][bgm_duck]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95",
        "-c:a", "aac", "-ar", "48000", "-b:a", "192k", "-t", f"{TOTAL_S:.3f}",
        str(OUT_MIX)
    ], check=True)
    print(f"[DONE] Master audio mix -> {OUT_MIX} ({OUT_MIX.stat().st_size/1e6:.2f} MB)", flush=True)


if __name__ == "__main__":
    main()
