#!/usr/bin/env python3
"""Generate print.png and demo.gif (PIL only, offline, deterministic).

Mirrors the real UI: black background, yellow (#FFFF00) high-contrast text,
very large type, big buttons, a text-size slider and EN/PT/ES pills.
The animation grows the sample text as the slider moves.
"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
YELLOW = (255, 255, 0)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)


def font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    path = "/usr/share/fonts/truetype/dejavu/" + name
    if os.path.exists(path):
        return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def frame(t=0.0):
    W, H = 1200, 750
    img = Image.new("RGB", (W, H), BLACK)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 10], fill=YELLOW)
    d.text((48, 36), "ARA 1138 · Vision Support", font=font(44, True), fill=YELLOW)
    for i, lab in enumerate(["EN", "PT", "ES"]):
        x = 900 + i * 92
        d.rounded_rectangle([x, 32, x + 80, 96], 16, fill=YELLOW if i == 0 else BLACK,
                            outline=YELLOW, width=4)
        d.text((x + 18, 48), lab, font=font(28, True), fill=BLACK if i == 0 else YELLOW)
    d.text((48, 108), "Large text. High contrast. Your plan.", font=font(30), fill=WHITE)
    # text-size slider card
    d.rounded_rectangle([48, 170, 1152, 300], 24, outline=YELLOW, width=5)
    d.text((80, 192), "Text size", font=font(32, True), fill=YELLOW)
    pct = 100 + int(100 * t)
    d.text((980, 192), f"{pct}%", font=font(32, True), fill=YELLOW)
    d.line([(80, 262), (1120, 262)], fill=WHITE, width=8)
    kx = 80 + int(1040 * t)
    d.ellipse([kx - 26, 236, kx + 26, 288], fill=YELLOW, outline=WHITE, width=4)
    # growing sample text
    size = int(34 + 30 * t)
    d.text((48, 330), "Aa — read this easily", font=font(size, True), fill=YELLOW)
    # stat cards
    cards = [("CONTRAST", "19.56:1"), ("VERDICT", "AAA"), ("TEXT", "28 pt")]
    for i, (lab, val) in enumerate(cards):
        x = 48 + i * 376
        d.rounded_rectangle([x, 450, x + 352, 600], 24, outline=YELLOW, width=4)
        d.text((x + 28, 472), lab, font=font(24, True), fill=YELLOW)
        d.text((x + 28, 510), val, font=font(56, True), fill=WHITE)
    # big primary button
    d.rounded_rectangle([48, 632, 640, 716], 20, fill=YELLOW)
    d.text((110, 652), "Build my plan", font=font(36, True), fill=BLACK)
    d.rounded_rectangle([672, 632, 1152, 716], 20, outline=YELLOW, width=5)
    d.text((760, 652), "Load example", font=font(36, True), fill=YELLOW)
    return img


def main():
    os.makedirs(os.path.join(ROOT, "assets"), exist_ok=True)
    frame(0.6).save(os.path.join(ROOT, "assets", "print.png"))
    frames = [frame(i / 11) for i in range(12)]
    frames[0].save(os.path.join(ROOT, "assets", "demo.gif"), save_all=True,
                   append_images=frames[1:], duration=140, loop=0)
    print("assets ok")


if __name__ == "__main__":
    main()
