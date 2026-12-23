"""VK Frames video maker.

Turns a JSON spec (scenes with narration, photo, headline) into a finished MP4:
neural voiceover (edge-tts), photo scenes with a slow zoom, headline text,
optional stamp, and word-timed captions burned in.

Usage:
    python make_video.py ../videos/short1.json
Output goes to vkframes/output/<id>/ : <id>.mp4, plus a cover frame.
"""
import asyncio, json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps
import edge_tts

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMAGES = os.path.join(ROOT, "assets", "images")
FONTS = "C:/Windows/Fonts"
BUNDLED = os.path.join(ROOT, "assets", "fonts")


def pick(*paths):
    """First font file that exists (Windows fonts locally, open fonts in the cloud)."""
    return next((p for p in paths if os.path.exists(p)), paths[-1])


HEAD_FONT = pick(os.path.join(FONTS, "impact.ttf"), os.path.join(BUNDLED, "Anton-Regular.ttf"))
BODY_FONT = pick(os.path.join(FONTS, "arialbd.ttf"),
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                 os.path.join(BUNDLED, "Anton-Regular.ttf"))
FPS = 30
GAP = 0.25          # silence after each scene, seconds
ZOOM = 0.08         # total zoom over one scene

FORMATS = {"short": (1080, 1920), "long": (1920, 1080)}


def run(cmd, cwd=None):
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd)
    if r.returncode != 0:
        sys.exit("command failed:\n" + " ".join(cmd) + "\n" + r.stderr[-2000:])
    return r.stdout


def duration(path):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                      "-of", "default=nw=1:nk=1", path]).strip())


# ---------- voice ----------
async def tts(text, voice, rate, mp3):
    words = []
    com = edge_tts.Communicate(text, voice, rate=rate, boundary="WordBoundary")
    with open(mp3, "wb") as f:
        async for chunk in com.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                words.append((chunk["offset"] / 1e7, (chunk["offset"] + chunk["duration"]) / 1e7, chunk["text"]))
    return words


# ---------- pictures ----------
def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            lines.append(cur); cur = w
    lines.append(cur)
    return lines


def text_block(draw, text, fnt, cx, y, max_w, fill, stroke=8, spacing=1.05):
    for line in wrap(draw, text, fnt, max_w):
        w = draw.textlength(line, font=fnt)
        draw.text((cx - w / 2, y), line, font=fnt, fill=fill, stroke_width=stroke, stroke_fill="black")
        y += int(fnt.size * spacing)
    return y


def stamp(text, size):
    fnt = font(HEAD_FONT, size)
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    w = int(tmp.textlength(text, font=fnt)) + size
    h = int(size * 1.5)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([4, 4, w - 5, h - 5], outline=(230, 30, 30, 255), width=max(6, size // 10))
    d.text((size / 2, size * 0.2), text, font=fnt, fill=(230, 30, 30, 255))
    return im.rotate(-8, expand=True, resample=Image.BICUBIC)


def background(W, H):
    """Deep navy-to-purple gradient with a soft glow behind the photo."""
    top, bottom = (10, 14, 40), (48, 12, 64)
    g = Image.new("RGB", (1, H))
    for y in range(H):
        k = y / (H - 1)
        g.putpixel((0, y), tuple(int(top[i] + (bottom[i] - top[i]) * k) for i in range(3)))
    bg = g.resize((W, H))
    glow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(glow).ellipse([W * 0.05, H * 0.2, W * 0.95, H * 0.75], fill=90)
    glow = glow.filter(ImageFilter.GaussianBlur(160))
    return Image.composite(Image.new("RGB", (W, H), (70, 110, 255)), bg, glow)


def card_image(sc, W, H, out):
    """A text-only scene: an off-white 'newspaper' card with a big line on it."""
    canvas = background(W, H)
    d = ImageDraw.Draw(canvas)
    vertical = H > W
    cw, ch = int(W * (0.86 if vertical else 0.6)), int(H * (0.34 if vertical else 0.56))
    cx, cy = (W - cw) // 2, int(H * 0.25) if vertical else int(H * 0.22)
    d.rectangle([cx, cy, cx + cw, cy + ch], fill=(240, 234, 220))
    d.rectangle([cx + 30, cy + 30, cx + cw - 30, cy + 44], fill=(30, 30, 30))
    d.rectangle([cx + 30, cy + ch - 44, cx + cw - 30, cy + ch - 30], fill=(30, 30, 30))
    fnt = font(HEAD_FONT, 104 if vertical else 96)
    lines = wrap(d, sc["card"].upper(), fnt, cw - 100)
    y = cy + (ch - len(lines) * int(fnt.size * 1.08)) // 2
    for line in lines:
        w = d.textlength(line, font=fnt)
        d.text(((W - w) / 2, y), line, font=fnt, fill=(25, 25, 25))
        y += int(fnt.size * 1.08)
    if sc.get("headline"):
        text_block(d, sc["headline"].upper(), font(HEAD_FONT, 118 if vertical else 96), W / 2,
                   int(H * (0.09 if vertical else 0.055)), W * 0.88, (255, 214, 0))
    if sc.get("stamp"):
        st = stamp(sc["stamp"].upper(), 130)
        canvas.paste(st, (cx + cw - st.width + 20, cy + ch - st.height + 60), st)
    tag = font(BODY_FONT, 34)
    d.text((110, 70) if not vertical else (70, 130), "VK FRAMES", font=tag, fill=(255, 255, 255))
    canvas.save(out, quality=95)


# ---------- dark style (spec "style": "dark") ----------
def dark_background(W, H):
    """Near-black with a red haze behind the subject, like the channel's best Shorts."""
    bg = Image.new("RGB", (W, H), (6, 6, 12))
    glow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(glow).ellipse([-W * 0.2, H * 0.22, W * 1.2, H * 0.7], fill=150)
    glow = glow.filter(ImageFilter.GaussianBlur(220))
    return Image.composite(Image.new("RGB", (W, H), (150, 12, 22)), bg, glow)


def white_backdrop(photo):
    """True when the photo is a studio shot on white (corners are near-white)."""
    px = photo.convert("RGB").load()
    w, h = photo.size
    corners = [px[2, 2], px[w - 3, 2], px[2, h - 3], px[w - 3, h - 3]]
    return sum(min(c) > 225 for c in corners) >= 3


def dark_top(d, W, H, sc):
    """Top bar ('● VK FRAMES' pill and 'GAMING FILES' tag) plus the yellow headline."""
    vertical = H > W
    s = 1 if vertical else 0.8
    pill = font(BODY_FONT, int(34 * s))
    y0 = int(H * 0.085)
    d.rounded_rectangle([50, y0, 50 + int(250 * s), y0 + int(60 * s)], radius=30, fill=(0, 0, 0), outline=(230, 30, 40), width=3)
    d.ellipse([72, y0 + int(22 * s), 72 + int(16 * s), y0 + int(38 * s)], fill=(230, 30, 40))
    d.text((100, y0 + int(11 * s)), "VK FRAMES", font=pill, fill="white")
    tag = "GAMING FILES"
    tw = d.textlength(tag, font=pill)
    d.rectangle([W - 70 - tw - 30, y0, W - 70, y0 + int(60 * s)], fill=(255, 200, 0))
    d.text((W - 70 - tw - 15, y0 + int(11 * s)), tag, font=pill, fill="black")
    if sc.get("headline"):
        text_block(d, sc["headline"].upper(), font(HEAD_FONT, 112 if vertical else 92), W / 2,
                   int(H * (0.145 if vertical else 0.19)), W * 0.86, (255, 214, 0), stroke=9)


def dark_scene(sc, W, H, out):
    vertical = H > W
    canvas = dark_background(W, H)
    if sc.get("image"):
        path = os.path.join(IMAGES, sc["image"])
        photo = Image.open(path).convert("RGB")
        if sc.get("crop"):
            l, t, r, b = sc["crop"]
            pw, ph = photo.size
            photo = photo.crop((int(l * pw), int(t * ph), int(r * pw), int(b * ph)))
        box = (int(W * 0.96), int(H * (0.46 if vertical else 0.62)))
        cy = int(H * (0.47 if vertical else 0.56))
        if sc.get("framed"):
            # white object on white: show the photo itself in a red-edged frame
            fg = ImageOps.contain(photo, (box[0] - 60, box[1] - 60))
            frame = Image.new("RGB", (fg.width + 16, fg.height + 16), (200, 25, 35))
            frame.paste(fg, (8, 8))
            canvas.paste(frame, ((W - frame.width) // 2, cy - frame.height // 2))
        elif white_backdrop(photo):
            from make_thumb import cutout
            tmp = os.path.join(os.path.dirname(out), "_crop.png")
            photo.save(tmp)
            obj = cutout(tmp, box)
            rim = Image.new("RGBA", obj.size, (255, 40, 50, 0))
            rim.putalpha(obj.getchannel("A").filter(ImageFilter.GaussianBlur(28)).point(lambda a: int(a * 0.8)))
            pad = 60
            layer = Image.new("RGBA", (obj.width + pad * 2, obj.height + pad * 2), (0, 0, 0, 0))
            layer.paste(rim, (pad, pad), rim)
            layer.paste(obj, (pad, pad), obj)
            canvas.paste(layer, ((W - layer.width) // 2, cy - layer.height // 2), layer)
        else:
            # a real-world photo: full width, darkened, edges fading to black
            fg = ImageOps.fit(photo, box, method=Image.LANCZOS)
            fg = ImageEnhance.Brightness(ImageEnhance.Color(fg).enhance(0.75)).enhance(0.8)
            mask = Image.new("L", fg.size, 0)
            ImageDraw.Draw(mask).rounded_rectangle([30, 30, fg.width - 30, fg.height - 30], radius=40, fill=255)
            mask = mask.filter(ImageFilter.GaussianBlur(30))
            canvas.paste(fg, ((W - fg.width) // 2, cy - fg.height // 2), mask)
    else:
        # text card: black panel, red rules, big yellow line
        d = ImageDraw.Draw(canvas)
        cw, ch = int(W * 0.9), int(H * (0.3 if vertical else 0.5))
        cx, top = (W - cw) // 2, int(H * (0.33 if vertical else 0.3))
        d.rectangle([cx, top, cx + cw, top + ch], fill=(8, 8, 10), outline=(200, 25, 35), width=6)
        fnt = font(HEAD_FONT, 130 if vertical else 110)
        lines = wrap(d, sc["card"].upper(), fnt, cw - 100)
        y = top + (ch - len(lines) * int(fnt.size * 1.08)) // 2
        for line in lines:
            w = d.textlength(line, font=fnt)
            d.text(((W - w) / 2, y), line, font=fnt, fill=(255, 214, 0))
            y += int(fnt.size * 1.08)
    d = ImageDraw.Draw(canvas)
    dark_top(d, W, H, sc)
    if sc.get("stamp"):
        st = stamp(sc["stamp"].upper(), 140 if vertical else 110)
        canvas.paste(st, (int(W - st.width - 60), int(H * (0.6 if vertical else 0.7))), st)
    canvas.save(out, quality=95)


def scene_image(sc, W, H, out, style="classic"):
    """Composite a slightly oversized frame so the zoom never shows an edge."""
    if style == "dark":
        return dark_scene(sc, W, H, out)
    if not sc.get("image"):
        return card_image(sc, W, H, out)
    photo = Image.open(os.path.join(IMAGES, sc["image"])).convert("RGB")
    if sc.get("crop"):                       # [left, top, right, bottom] as 0..1
        l, t, r, b = sc["crop"]
        pw, ph = photo.size
        photo = photo.crop((int(l * pw), int(t * ph), int(r * pw), int(b * ph)))
    canvas = background(W, H)
    d = ImageDraw.Draw(canvas)
    vertical = H > W

    # the photo itself, on a white card like a product shot
    box_w = int(W * (0.92 if vertical else 0.8))
    box_h = int(H * (0.38 if vertical else 0.6))
    fg = ImageOps.contain(photo, (box_w, box_h))
    card = Image.new("RGB", (fg.width + 24, fg.height + 24), "white")
    card.paste(fg, (12, 12))
    px = (W - card.width) // 2
    py = int(H * 0.23) if vertical else int(H * 0.2) + (int(H * 0.6) - card.height) // 2
    canvas.paste(card, (px, py))

    if sc.get("headline"):
        fnt = font(HEAD_FONT, 118 if vertical else 110)
        if vertical:
            text_block(d, sc["headline"].upper(), fnt, W / 2, int(H * 0.09), W * 0.88, (255, 214, 0))
        else:
            text_block(d, sc["headline"].upper(), font(HEAD_FONT, 96), W / 2, int(H * 0.055), W * 0.8, (255, 214, 0))
    if sc.get("stamp"):
        st = stamp(sc["stamp"].upper(), 120 if vertical else 110)
        sx = px + card.width - st.width + 30
        sy = py + card.height - st.height + 40
        canvas.paste(st, (int(sx), int(sy)), st)
    # small channel tag
    tag = font(BODY_FONT, 34)
    d.text((110, 70) if not vertical else (70, 130), "VK FRAMES", font=tag, fill=(255, 255, 255, 180))
    canvas.save(out, quality=95)


# ---------- captions ----------
def ass_time(t):
    h, t = divmod(t, 3600); m, s = divmod(t, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def captions(all_words, W, H, path, style="classic"):
    vertical = H > W
    size = (104 if style == "dark" else 92) if vertical else 60
    margin_v = int(H * (0.2 if style == "dark" else 0.27)) if vertical else 55
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Arial,{size},&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,7,3,2,60,60,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    chunks, chunk = [], []
    for i, w in enumerate(all_words):
        if chunk and (len(chunk) == 3 or w[0] - chunk[-1][1] > 0.22):
            chunks.append(chunk); chunk = []
        chunk.append(w)
    if chunk:
        chunks.append(chunk)
    lines = []
    for c in chunks:
        for j, w in enumerate(c):
            start = w[0]
            end = c[j + 1][0] if j + 1 < len(c) else c[-1][1] + 0.08
            txt = " ".join(("{\\c&H00D6FF&}" + x[2].upper() + "{\\c&HFFFFFF&}") if k == j else x[2].upper()
                           for k, x in enumerate(c))
            lines.append([start, end, txt])
    # never let two caption events overlap, or libass stacks them
    for k in range(len(lines) - 1):
        lines[k][1] = min(lines[k][1], lines[k + 1][0])
    lines = [f"Dialogue: 0,{ass_time(a)},{ass_time(b)},Cap,,0,0,0,,{t}" for a, b, t in lines]
    with open(path, "w", encoding="utf-8") as f:
        f.write(head + "\n".join(lines) + "\n")


# ---------- main ----------
def main(spec_path):
    spec = json.load(open(spec_path, encoding="utf-8"))
    W, H = FORMATS[spec.get("format", "short")]
    vid = spec["id"]
    out = os.path.join(ROOT, "output", vid)
    work = os.path.join(out, "work")
    os.makedirs(work, exist_ok=True)

    segs, all_words, t0, chapters = [], [], 0.0, []
    for i, sc in enumerate(spec["scenes"]):
        if sc.get("chapter"):
            chapters.append((t0, sc["chapter"]))
        mp3 = os.path.join(work, f"s{i:02d}.mp3")
        # A scene may switch voice: "voice" is a role from spec["cast"] or a full voice name.
        cast = spec.get("cast", {})
        voice = sc.get("voice", "narrator")
        voice = cast.get(voice, voice if "Neural" in voice else spec.get("voice", "en-US-AndrewNeural"))
        rate = sc.get("rate", spec.get("rate", "+0%"))
        words = asyncio.run(tts(sc["say"], voice, rate, mp3))
        dur = duration(mp3) + GAP
        all_words += [(a + t0, b + t0, w) for a, b, w in words]

        png = os.path.join(work, f"s{i:02d}.jpg")
        style = spec.get("style", "classic")
        scene_image(sc, W, H, png, style)
        zoom = 0.14 if style == "dark" else ZOOM
        z = zoom / dur
        grow = f"(1+{z:.5f}*t)" if sc.get("zoom", "in") == "in" else f"max(1.002,1+{zoom:.3f}-{z:.5f}*t)"
        vf = (f"scale=w='trunc({W}*{grow}/2)*2':h='trunc({H}*{grow}/2)*2':eval=frame:flags=bicubic,"
              f"crop={W}:{H},setsar=1,format=yuv420p")
        if style == "dark":   # film grain, light flicker and a vignette
            vf += ",noise=alls=4:allf=t,eq=brightness='0.015*sin(9*t)',vignette=PI/4.5"
        seg = os.path.join(work, f"s{i:02d}.mp4")
        run(["ffmpeg", "-y", "-loop", "1", "-framerate", str(FPS), "-i", png, "-i", mp3,
             "-filter_complex", f"[0:v]{vf}[v];[1:a]apad=pad_dur={GAP},aresample=48000[a]",
             "-map", "[v]", "-map", "[a]", "-t", f"{dur:.3f}", "-r", str(FPS),
             "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-maxrate", "12M", "-bufsize", "24M",
             "-c:a", "aac", "-b:a", "192k", seg])
        segs.append(seg)
        t0 += duration(seg)
        print(f"scene {i + 1}/{len(spec['scenes'])}: {dur:.1f}s")

    lst = os.path.join(work, "list.txt")
    with open(lst, "w") as f:
        f.write("".join(f"file '{s.replace(os.sep, '/')}'\n" for s in segs))
    joined = os.path.join(work, "joined.mp4")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", joined])

    ass = os.path.join(work, "captions.ass")
    captions(all_words, W, H, ass, spec.get("style", "classic"))
    final = os.path.join(out, f"{vid}.mp4")
    # run from the work dir so the ass filter gets a plain relative path
    run(["ffmpeg", "-y", "-i", "joined.mp4", "-vf", "ass=captions.ass", "-c:v", "libx264", "-preset",
         "medium", "-crf", "21", "-maxrate", "8M", "-bufsize", "16M", "-c:a", "copy", "-movflags", "+faststart", os.path.abspath(final)], cwd=work)
    if chapters:
        with open(os.path.join(out, "chapters.txt"), "w", encoding="utf-8") as f:
            for t, name in chapters:
                f.write(f"{int(t // 60):02d}:{int(t % 60):02d} {name}\n")
    print(f"done: {final}  ({duration(final):.1f}s)")


if __name__ == "__main__":
    main(sys.argv[1])
