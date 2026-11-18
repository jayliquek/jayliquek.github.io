"""Generates images/meadow.webp — the gouache meadow shown at the bottom of the home page.
Run:  python3 tools/generate_meadow.py
"""
from PIL import Image, ImageDraw, ImageFilter
import random, numpy as np, math

W, H = 2400, 900   # wide so it spans large screens; the page crops it with object-fit: cover
NUM_BANDS = 4  # <- change this for more / fewer meadows
random.seed(7)
np.random.seed(7)

# Palette matched to your reference:
# muted sage, olive, yellow-green, deep shadow green
PALETTE = [
    (168, 184, 138), (139, 154, 107), (110, 127, 78), (74, 90, 58),
    (194, 201, 138), (154, 166, 110), (96, 110, 66), (122, 138, 90),
    (186, 176, 118), (88, 102, 60), (170, 178, 120),
]

img = Image.new("RGB", (W, H), (140, 155, 108))
draw = ImageDraw.Draw(img, "RGBA")

# Meadows only: bands fill the full height, receding top -> foreground
for b in range(NUM_BANDS):
    y_top = int(H * (b / NUM_BANDS))
    y_bot = int(H * ((b + 1) / NUM_BANDS) + 40)

    # Wavy top edge like rolling hills
    pts = []
    for x in range(0, W + 1, 20):
        wave = math.sin(x * 0.004 + b * 1.7) * 18 + math.sin(x * 0.011 + b) * 8
        pts.append((x, y_top + wave))
    pts += [(W, y_bot), (0, y_bot)]

    base = PALETTE[b % len(PALETTE)]
    shade = 1.0 - (b / max(1, NUM_BANDS)) * 0.12
    base_shaded = tuple(int(c * shade) for c in base)
    draw.polygon(pts, fill=base_shaded + (255,))

    # Loose gouache strokes in this band (scaled with canvas area so density matches the 1600x1000 original)
    scale = (W * H) / (1600 * 1000)
    strokes = int((9000 if b == NUM_BANDS - 1 else 6000) * scale)
    for _ in range(strokes):
        x = random.uniform(0, W)
        y = random.uniform(y_top, y_bot)
        length = random.uniform(8, 34) * (0.6 + b * 0.25)  # foreground strokes longer
        angle = random.uniform(-0.35, 0.35) + (0.12 if b == NUM_BANDS - 1 else 0)
        x2 = x + math.cos(angle) * length
        y2 = y + math.sin(angle) * length * 0.35
        col = random.choice(PALETTE)
        alpha = random.randint(28, 90)
        width = random.randint(1, 4)
        draw.line([(x, y), (x2, y2)], fill=col + (alpha,), width=width)

        # Occasional tuft / dab
        if random.random() < 0.08:
            r = random.randint(3, 10)
            draw.ellipse([x - r, y - r, x + r, y + r * 0.6], fill=col + (alpha,))

# Paper grain + matte gouache finish
arr = np.array(img).astype(np.float32)
grain = np.random.normal(0, 9, arr.shape[:2])[..., None]
arr = np.clip(arr + grain, 0, 255).astype(np.uint8)
img = Image.fromarray(arr)
img = img.filter(ImageFilter.GaussianBlur(0.4))
img.save("images/meadow.webp", quality=82, method=6)
