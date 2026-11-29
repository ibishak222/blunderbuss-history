"""Cut a vertical 1080x1920 Short from a 16:9 Blunderbuss episode.
usage: overlay(title, part_label, out_png, fonts_dir, icon_path); cut(ffmpeg, src, start, end, overlay_png, out_mp4)
"""
import subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920
CREAM, GOLD, RED, NAVY = (241, 228, 200), (201, 160, 74), (217, 72, 43), (20, 32, 46)
FG_W = 1080            # foreground width in the short
CROP_W = 1920          # full source width: nothing at the frame edge gets cut
FG_H = round(1080 * FG_W / CROP_W)   # 926
FG_Y = 700


def _wrap(draw, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def overlay(title, part_label, out_png, anton, montserrat, icon_path):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # title: largest size that fits in 3 lines
    for size in range(112, 54, -4):
        f = ImageFont.truetype(anton, size)
        lines = _wrap(d, title.upper(), f, W - 120)
        if len(lines) <= 3:
            break
    mw = W - 120
    while mw > 300 and len(_wrap(d, title.upper(), f, mw - 10)) == len(lines):
        mw -= 10
    lines = _wrap(d, title.upper(), f, mw)
    lh = int(size * 1.12)
    block = lh * len(lines)
    y = FG_Y - 60 - block
    for i, ln in enumerate(lines):
        col = GOLD if i == len(lines) - 1 and len(lines) > 1 else CREAM
        tw = d.textlength(ln, font=f)
        d.text(((W - tw) / 2, y + i * lh), ln, font=f, fill=col,
               stroke_width=7, stroke_fill=(12, 18, 26))
    # part pill under the picture
    pf = ImageFont.truetype(montserrat, 40)
    try:
        pf.set_variation_by_name("Bold")
    except Exception:
        pass
    pw = d.textlength(part_label, font=pf) + 64
    py = FG_Y + FG_H + 48
    d.rounded_rectangle(((W - pw) / 2, py, (W + pw) / 2, py + 72), radius=36,
                        fill=(20, 32, 46, 235), outline=GOLD, width=3)
    d.text((W / 2, py + 36), part_label, font=pf, fill=CREAM, anchor="mm")
    # brand row
    icon = Image.open(icon_path).convert("RGBA").resize((96, 96), Image.LANCZOS)
    mask = Image.new("L", (96, 96), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 95, 95), fill=255)
    bf = ImageFont.truetype(anton, 46)
    label = "BLUNDERBUSS HISTORY"
    bw = d.textlength(label, font=bf)
    total = 96 + 20 + bw
    bx, by = (W - total) / 2, H - 250
    im.paste(icon, (int(bx), int(by)), mask)
    d.text((bx + 116, by + 48), label, font=bf, fill=CREAM, anchor="lm",
           stroke_width=3, stroke_fill=(12, 18, 26))
    im.save(out_png)


def cut(ffmpeg, src, start, end, ov, out, crf=21):
    dur = end - start
    fc = (
        f"[0:v]split=2[a][b];"
        f"[a]scale=-2:480,crop=270:480:(iw-270)/2:0,boxblur=12:2,scale={W}:{H},eq=brightness=-0.12:saturation=0.9[bg];"
        f"[b]crop={CROP_W}:1080:(iw-{CROP_W})/2:0,scale={FG_W}:{FG_H}[fg];"
        f"[bg][fg]overlay=0:{FG_Y}[v1];[v1][1:v]overlay=0:0:eof_action=repeat,"
        f"fade=t=in:st=0:d=0.25,fade=t=out:st={dur-0.35:.2f}:d=0.35,format=yuv420p[v]"
    )
    af = f"afade=t=in:st=0:d=0.2,afade=t=out:st={dur-0.4:.2f}:d=0.4,loudnorm=I=-14:TP=-1.5:LRA=11"
    cmd = [ffmpeg, "-v", "error", "-y", "-threads", "1", "-ss", f"{start:.2f}", "-t", f"{dur:.2f}", "-i", src,
           "-i", ov, "-filter_complex", fc, "-map", "[v]", "-map", "0:a",
           "-af", af, "-r", "30", "-filter_threads", "1", "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf),
           "-x264-params", "rc-lookahead=8:threads=1:sync-lookahead=0",
           "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-movflags", "+faststart",
           "-shortest", out]
    subprocess.run(cmd, check=True)
