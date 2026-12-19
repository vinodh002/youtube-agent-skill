"""Thumbnail maker (1280x720).

Usage:
    python make_thumb.py <photo in assets/images> "<LINE 1>" "<LINE 2>" <out.png> [inset photo]
The photo's white studio background is cut out so the console floats on the dark backdrop.
"""
import os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMAGES = os.path.join(ROOT, "assets", "images")
IMPACT = next((p for p in ("C:/Windows/Fonts/impact.ttf", os.path.join(ROOT, "assets", "fonts", "Anton-Regular.ttf")) if os.path.exists(p)))
W, H = 1280, 720


def cutout(path, size):
    """Make near-white pixels connected to the border transparent."""
    im = Image.open(path).convert("RGB")
    im = ImageOps.contain(im, size)
    mask = Image.new("L", im.size, 255)
    # flood fill from the corners over near-white pixels
    work = im.copy()
    for xy in [(0, 0), (im.width - 1, 0), (0, im.height - 1), (im.width - 1, im.height - 1)]:
        ImageDraw.floodfill(work, xy, (255, 0, 255), thresh=40)
    px, mp = work.load(), mask.load()
    for y in range(im.height):
        for x in range(im.width):
            if px[x, y] == (255, 0, 255):
                mp[x, y] = 0
    mask = mask.filter(ImageFilter.GaussianBlur(1.2))
    out = im.convert("RGBA")
    out.putalpha(mask)
    return out


def main(photo, line1, line2, out, inset=None):
    # backdrop: dark with a red glow on the right
    bg = Image.new("RGB", (W, H), (10, 10, 26))
    glow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(glow).ellipse([W * 0.45, -H * 0.1, W * 1.15, H * 1.1], fill=170)
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    bg = Image.composite(Image.new("RGB", (W, H), (200, 20, 30)), bg, glow)

    obj = cutout(os.path.join(IMAGES, photo), (700, 760)).rotate(-6, expand=True, resample=Image.BICUBIC)
    shadow = Image.new("RGBA", obj.size, (0, 0, 0, 0))
    shadow.putalpha(obj.getchannel("A").filter(ImageFilter.GaussianBlur(18)))
    ox, oy = W - obj.width + 40, (H - obj.height) // 2 + 30
    bg.paste((0, 0, 0), (ox + 18, oy + 18), shadow)
    bg.paste(obj, (ox, oy), obj)

    if inset:   # a round close-up, like a magnifier
        r = 150
        ins = ImageOps.fit(Image.open(os.path.join(IMAGES, inset)).convert("RGB"), (2 * r, 2 * r),
                           centering=(0.5, 0.5))
        m = Image.new("L", (2 * r, 2 * r), 0)
        ImageDraw.Draw(m).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255)
        cx, cy = int(W * 0.53), int(H * 0.68)
        d = ImageDraw.Draw(bg)
        d.ellipse([cx - r - 10, cy - r - 10, cx + r + 10, cy + r + 10], fill=(230, 30, 30))
        bg.paste(ins, (cx - r, cy - r), m)

    d = ImageDraw.Draw(bg)
    def big(text, y, size, fill):
        f = ImageFont.truetype(IMPACT, size)
        while d.textlength(text, font=f) > W * 0.52 and size > 60:
            size -= 6; f = ImageFont.truetype(IMPACT, size)
        d.text((48, y), text, font=f, fill=fill, stroke_width=12, stroke_fill="black")
        return y + int(size * 1.02)
    y = big(line1, 120, 200, (255, 255, 255))
    big(line2, y, 200, (255, 214, 0))
    bg.save(out)
    # phone-size preview: if it reads here, it reads in the feed
    bg.resize((210, 118), Image.LANCZOS).save(out.replace(".png", "_small.png"))
    print("saved", out)


if __name__ == "__main__":
    main(*sys.argv[1:])
