# Lord Shani — Voice-Synced Tholu Bommalata 9:16 Shadow-Puppet Video

Vertical **9:16 (1080×1920, 30 fps)** Andhra *Tholu Bommalata* translucent stained-goatskin shadow-puppet storytelling film in Telugu, built on the [`epic-mythology-animation`](https://github.com/santhoshkumar99999/chatgpt_skills) Skia + FFmpeg architecture and rendered in parallel via GitHub Actions.

## Sync & Mastering Highlights
- **Master Audio Clock:** Original Telugu narration (`audio/video_1.mpeg`, `06:29.49`), normalized to `-14 LUFS`, padded by `+1.5s` smooth closing hold (`06:30.99`, `11,730` frames at 30 fps).
- **Audio Score:** Synthesized traditional Indian classical score (tanpura drone, bansuri flute, veena, mridangam/pakhawaj pulses) sidechain-ducked `-18 to -22 dB` under the voice with gentle swells at natural pauses (`00:38.5`, `03:13.2`, `04:00.2`, `04:59.9`) and a smooth `1.5s` fade-out.
- **`04:17.55` Edit Cut:** Crisp white-cyan jagged lightning-flash hard cut + micro camera shake + thunder/pakhawaj percussion impact bridging Shani's wife's curse (`S19`) directly into Hanuman's scene (`S20`).
- **Subtitles:** 180 Telugu 3–6 word chunks positioned in the **65%–72% safe zone (`MarginV=420`)** with translucent dark pill (`BorderStyle=3`) and 1 emotional keyword highlighted in warm gold (`#FFD166`) or soft cyan (`#4EA8DE`).
- **Custom Puppets:** 14 articulated leather-puppet designs (`shani`, `shani_child`, `surya`, `samjna`, `chhaya`, `shani_wife`, `shiva`, `hanuman`, `ravana`, `yama`, `vikramaditya`, `crow`, `shani_shila`, `saturn_planet`) with visible brass pin-joints, perforated filigree, and vertical control rods across 10 mood-graded backlit backdrops (`divine`, `pathos`, `conflict`, `prophecy`).

## Cloud Rendering (GitHub Actions)
Push to `main` (or trigger **Actions → Render Lord Shani 9:16 Tholu Bommalata → Run workflow**). Ten parallel Ubuntu runners render all 29 shots, then `assemble-final` concatenates the segments, muxes `mixed_audio.m4a`, burns Telugu `Noto Serif Telugu` captions, runs `ffprobe` QC, and uploads `shani-shadow-puppet-9x16-final`.
