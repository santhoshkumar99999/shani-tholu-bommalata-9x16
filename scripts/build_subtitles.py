"""Generate exact Telugu word-paced ASS & SRT subtitles in 3-6 word chunks
placed in the 9:16 vertical safe zone (65%-72% height, MarginV=420 on 1080x1920),
with 1 emotional keyword per chunk highlighted in warm gold (#FFD166) or soft cyan (#4EA8DE).
Uses Noto Serif Telugu on Linux/GitHub Actions (or Nirmala UI fallback on Windows preview).
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEG_JSON = ROOT / "audio" / "telugu_transcript_segments.json"
OUT_DIR = ROOT / "shani_project" / "final"
OUT_DIR.mkdir(parents=True, exist_ok=True)

GOLD_ASS = r"{\c&H0066D1FF&}"   # #FFD166 warm gold in BGR ASS
CYAN_ASS = r"{\c&H00DEA84E&}"   # #4EA8DE soft cyan in BGR ASS
RESET_ASS = r"{\c&H00F0EFF6&}"  # crisp warm-ivory #F6EFF0

GOLD_KEYWORDS = {
    "శని", "శనికి", "శనిని", "శనిదేవుడు", "శనైశ్చరుడు", "సూర్యదేవుడు", "సూర్యుడు",
    "సూర్యుడి", "సూర్యుడికి", "విక్రమాదిత్యుడు", "విక్రమాదిత్యుడి", "హనుమంతుడు",
    "హనుమంతుడికి", "హనుమంతుడిని", "రావణాసురుడు", "పరమేశ్వరుడు", "శివుడి", "విష్ణువు",
    "బంగారు", "దీపం", "నూనె", "న్యాయాన్ని", "న్యాయదేవతగా", "న్యాయాధీశుడిగౌతావు",
    "కర్మఫల", "కర్మలకు", "వరం", "వరమిచ్చాడు", "సుదర్శన", "త్రిశూలం", "శూలం",
    "రాజ్యాన్ని", "ప్రసాదించాడు", "మధురంగా", "దీపాలన్నీ", "వెలిగాయి", "నవగ్రహాలలో",
    "నవగ్రహాలలో", "మహాచక్రవర్తి", "గుర్రం", "వెలిగించి", "నమస్కరిస్తారు",
}
CYAN_KEYWORDS = {
    "ఛాయ", "ఛాయాదేవి", "సంజ్ఞాదేవి", "నీడకు", "నీడ", "అమావాస్య", "నల్లగా", "నల్లని",
    "నలుపు", "ముదురు", "శాపమిచ్చింది", "శాపం", "భయపడ్డాడు", "వణికిపోయారు", "భార్య",
    "ఆగ్రహించిన", "గాయాలతో", "రక్తమోడుతూ", "దొంగతనం", "నరికివేశారు", "కష్టాలు",
    "ఆకాశంలో", "రాత్రి", "శనిగ్రహం", "గ్రహం", "భారతీయ", "ఖగోళ", "శాస్త్రవేత్తలు",
    "నిజం", "సందేహం", "రహస్యం", "తలకిందులైంది", "కాకి", "కాశీలో", "తపస్సు",
    "యమరాజు", "యమధర్మరాజు", "యమునాదేవి", "దూరంగా", "తప్పించుకున్నారు", "తగ్గించాడు",
}


def fmt_ass(t: float) -> str:
    t = max(0.0, t)
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def fmt_srt(t: float) -> str:
    t = max(0.0, t)
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = int(t % 60)
    ms = int(round((t - int(t)) * 1000))
    if ms == 1000:
        ms = 999
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def chunk_words(words: list[str]) -> list[list[str]]:
    """Split Telugu sentence into punchy 3-6 word readable Shorts chunks."""
    n = len(words)
    if n <= 5:
        return [words]
    chunks = []
    i = 0
    while i < n:
        rem = n - i
        if rem <= 5:
            chunks.append(words[i:])
            break
        elif rem == 6:
            chunks.append(words[i:i + 3])
            chunks.append(words[i + 3:])
            break
        elif rem == 7:
            chunks.append(words[i:i + 4])
            chunks.append(words[i + 4:])
            break
        else:
            chunks.append(words[i:i + 4])
            i += 4
    return chunks


def highlight_chunk(words: list[str], use_cyan_bias: bool = False) -> str:
    """Highlight exactly 1 emotional keyword per caption chunk."""
    clean = [w.strip(".,?!'\"…") for w in words]
    chosen = -1
    col = GOLD_ASS
    for i, cw in enumerate(clean):
        if cw in (CYAN_KEYWORDS if use_cyan_bias else GOLD_KEYWORDS):
            chosen = i
            col = CYAN_ASS if use_cyan_bias else GOLD_ASS
            break
    if chosen == -1:
        for i, cw in enumerate(clean):
            if cw in (GOLD_KEYWORDS if use_cyan_bias else CYAN_KEYWORDS):
                chosen = i
                col = GOLD_ASS if use_cyan_bias else CYAN_ASS
                break
    if chosen == -1:
        # Highlight longest meaningful word as subtle focus word
        chosen = max(range(len(clean)), key=lambda idx: len(clean[idx]))
        col = CYAN_ASS if use_cyan_bias else GOLD_ASS

    out = []
    for i, w in enumerate(words):
        if i == chosen:
            out.append(f"{col}{w}{RESET_ASS}")
        else:
            out.append(w)
    return " ".join(out)


def main():
    data = json.loads(SEG_JSON.read_text(encoding="utf-8"))
    segs = data["segments"]
    events = []
    srt_lines = []
    idx = 1
    for seg in segs:
        s0, s1 = seg["start"], seg["end"]
        txt = seg["text"].strip()
        words = txt.split()
        chunks = chunk_words(words)
        # Allocate duration proportionally to character length (natural Telugu syllable pace)
        weights = [max(4, sum(len(w) for w in ch)) for ch in chunks]
        total_w = sum(weights)
        # Alternate cyan highlight in night/prophecy sections
        cyan_bias = (s0 < 48.6) or (s0 >= 365.0)
        cur = s0
        for ci, ch in enumerate(chunks):
            dur = (s1 - s0) * (weights[ci] / total_w)
            c0 = cur
            c1 = min(s1, cur + dur) if ci < len(chunks) - 1 else s1
            styled = highlight_chunk(ch, cyan_bias)
            plain = " ".join(ch)
            events.append(f"Dialogue: 0,{fmt_ass(c0)},{fmt_ass(c1)},ShaniDefault,,0,0,0,,{{\\fad(90,90)}}{styled}")
            srt_lines.append(f"{idx}\n{fmt_srt(c0)} --> {fmt_srt(c1)}\n{plain}\n")
            cur = c1
            idx += 1

    # Write ASS with exact 9:16 vertical safe zone (MarginV=420 on 1080x1920 -> ~68%-72% height!)
    ass_header = """[Script Info]
Title: Lord Shani - Tholu Bommalata 9:16 (Telugu)
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: ShaniDefault,Noto Serif Telugu,56,&H00F0EFF6,&H0066D1FF,&H00120C16,&H9008050A,-1,0,0,0,100,100,0,0,3,10,2,2,72,72,420,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    (OUT_DIR / "captions.ass").write_text(ass_header + "\n".join(events) + "\n", encoding="utf-8")
    (OUT_DIR / "captions.srt").write_text("\n".join(srt_lines), encoding="utf-8")
    # Windows-preview copy using Nirmala UI (already installed locally)
    win_ass = ass_header.replace("Noto Serif Telugu", "Nirmala UI") + "\n".join(events) + "\n"
    (OUT_DIR / "captions_win.ass").write_text(win_ass, encoding="utf-8")
    print(f"[SUBS] Wrote {len(events)} Telugu caption chunks -> {OUT_DIR / 'captions.ass'} & captions.srt")


if __name__ == "__main__":
    main()
