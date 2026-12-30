# 花影亂 PV — first animatic

This repository contains the first-pass timed lyric animatic renderer. It is a technical preview, not the final PV: the current renderer holds each lyric cue on screen and does not yet implement beat detection, fluid transitions, or the approved four-stage “花影亂，滿庭芳” motion treatment.

## Requirements

- Python 3.10+
- Pillow
- ffmpeg with `libx264` and AAC support

Install Pillow:

```bash
python -m pip install Pillow
```

## Build

Provide the approved audio and the three selected font files locally. Example:

```bash
python scripts/build_animatic.py \
  --audio "assets/audio/花影乱(Edit).wav" \
  --regular-font "STT/17694976091079/MoeLI(隸書3.0版1080724上網).ttf" \
  --title-font "STT/EarlySummerSerifSTScreen/EarlySummerSerifST-Screen.ttf" \
  --cursive-font "STT/caoshu/狂草.ttf" \
  --background "assets/visuals/spring.jpg" \
  --output "renders/花影亂_animatic.mp4"
```

The background is optional; without it the renderer uses a restrained dark neutral field. Audio and font files are intentionally not committed here.

## Timing

The lyric cue points in the script follow the vocal timecodes supplied for the 3:40.786 edit. The final lyric begins at 3:21 (201 s); lyrics end at 3:27 (207 s), followed by an instrumental tail through 3:40.786. The fifth, instrumental section has no chapter title.

## Selected typefaces

- Chapter/title: Early Summer Serif ST Screen
- Lyrics: TW-MOE-Li (教育部隸書)
- Refrain accent: 狂草

Check each font's license and preserve its required attribution before distributing a rendered video.
