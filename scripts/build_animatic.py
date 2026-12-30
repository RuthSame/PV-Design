#!/usr/bin/env python3
"""Build a timed lyric animatic for 花影亂.

Requires Python 3.10+, Pillow, and ffmpeg on PATH.
This is an animatic renderer (timed lyric cards), not the final animated PV.
"""
from __future__ import annotations

import argparse
import subprocess
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1280, 720, 30
DURATION = 220.786

# User-supplied vocal cue points; seconds are kept as provided.
LYRICS = [
    (0, "應是春來花事好"), (7, "綠重紅重"), (11, "庶有青梅繞"),
    (18, "笑語笙歌盈遠道"), (23, "催詩稿"), (25, "生涯竟日芳心渺"),
    (32, "久盼音書人自惱"), (38, "紛郁無情"), (43, "遠夢幽波繞"),
    (48, "舊恨新愁都付杳"), (55, "風華皎"), (59, "緣籌過盡方知曉"),
    (68, "東風吹醒燕成雙"), (75, "霽新涼，碎萍香"), (80, "幾樹桃夭"),
    (83, "兀自點紅妝"), (91, "正是時年春好處"), (97, "花影亂，滿庭芳"),
    (103, "行人歌短雁聲長"), (109, "繞回廊，轉柔腸"), (114, "欲遣相思，和淚作詞章"),
    (122, "且趁年華尋好夢，身外事"), (129, "付尋常"),
    (135, "別緒總難分"), (138, "孤苦違離恨"), (141, "各立天涯路渺茫"),
    (144, "寂寞人愁悶"), (147, "擬問重逢時"), (149, "又怕風期窘"),
    (152, "便遣寒雲寄相思"), (155, "化雨兼風吻"),
    (161, "浪去伴潮聲"), (163, "愁蹇隨波意未平"), (167, "嘹唳暮風情緒亂，鳴鳴"),
    (173, "長夜難眠"), (178, "數晚星"), (183, "霜露暗香盈"),
    (187, "淚濺瀟湘楚客驚"), (193, "伏枕放歌空寂寞，惺惺"),
    (201, "莫對殘花嘆落英"),
]
CHAPTERS = [(0, "漁家傲"), (68, "江城子"), (135, "卜算子"), (161, "南鄉子")]

def load_font(path: Path, size: int):
    if not path.is_file():
        raise FileNotFoundError(f"Font not found: {path}")
    return ImageFont.truetype(str(path), size)

def fit_background(path: Path | None) -> Image.Image:
    if path and path.is_file():
        im = Image.open(path).convert("RGB")
        scale = max(W / im.width, H / im.height)
        im = im.resize((round(im.width * scale), round(im.height * scale)), Image.Resampling.LANCZOS)
        x, y = (im.width - W) // 2, (im.height - H) // 2
        im = im.crop((x, y, x + W, y + H)).filter(ImageFilter.GaussianBlur(1.2))
        overlay = Image.new("RGB", (W, H), (18, 20, 23))
        return Image.blend(im, overlay, 0.26)
    return Image.new("RGB", (W, H), (35, 39, 43))

def centered(draw, xy, text, font, fill, anchor="mm", stroke_width=0, stroke_fill=(0,0,0)):
    draw.text(xy, text, font=font, fill=fill, anchor=anchor,
              stroke_width=stroke_width, stroke_fill=stroke_fill)

def render_frame(t: float, bg: Image.Image, lyric_font, title_font) -> Image.Image:
    im = bg.copy()
    draw = ImageDraw.Draw(im, "RGBA")
    # restrained vignette and lower text field
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    sd.rectangle((0, 430, W, H), fill=(8, 12, 16, 90))
    im = Image.alpha_composite(im.convert("RGBA"), shade)
    draw = ImageDraw.Draw(im, "RGBA")

    chapter = next((name for start, name in reversed(CHAPTERS) if t >= start), "") if t < 207 else ""
    if chapter:
        centered(draw, (W//2, 92), chapter, title_font, (238, 222, 190, 220))

    if t < 207:
        idx = max(i for i, (start, _) in enumerate(LYRICS) if start <= t)
        line = LYRICS[idx][1]
        centered(draw, (W//2, 560), line, lyric_font, (250, 244, 226, 255),
                 stroke_width=1, stroke_fill=(20, 24, 26, 160))
    # cue marker: the second major refrain gets a simple scale emphasis
    if 97 <= t < 103:
        emphasis = load_font(args.cursive_font, 88) if args.cursive_font else lyric_font
        centered(draw, (W//2, 635), "亂", emphasis, (231, 188, 139, 230))
    return im.convert("RGB")

def main():
    global args
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--audio", type=Path, required=True)
    p.add_argument("--regular-font", type=Path, required=True, help="MOE Li font")
    p.add_argument("--title-font", type=Path, required=True, help="Early Summer Serif Screen")
    p.add_argument("--cursive-font", type=Path, help="Optional cursive font for the refrain accent")
    p.add_argument("--background", type=Path, help="Optional still background image")
    p.add_argument("--output", type=Path, default=Path("花影亂_animatic.mp4"))
    p.add_argument("--size", default="1280x720", help="Output size, default 1280x720")
    args = p.parse_args()
    if not args.audio.is_file():
        p.error(f"Audio not found: {args.audio}")
    global W, H
    W, H = map(int, args.size.lower().split("x"))
    bg = fit_background(args.background)
    regular = load_font(args.regular_font, 48)
    title = load_font(args.title_font, 40)

    with tempfile.TemporaryDirectory(prefix="huaying_animatic_") as tmp:
        tmpdir = Path(tmp)
        for frame_no in range(round(DURATION * FPS)):
            t = frame_no / FPS
            render_frame(t, bg, regular, title).save(tmpdir / f"{frame_no:06d}.png")
        silent = tmpdir / "silent.mp4"
        subprocess.run([
            "ffmpeg", "-y", "-framerate", str(FPS), "-i", str(tmpdir / "%06d.png"),
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", str(silent)
        ], check=True)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run([
            "ffmpeg", "-y", "-i", str(silent), "-i", str(args.audio),
            "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac",
            "-b:a", "256k", "-shortest", "-movflags", "+faststart", str(args.output)
        ], check=True)

if __name__ == "__main__":
    main()
