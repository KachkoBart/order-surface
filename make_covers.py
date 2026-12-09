"""Render the Order Surface covers from data in the study packages."""

import csv
import json
from collections import Counter
from pathlib import Path

from matplotlib import get_data_path
from PIL import Image, ImageColor, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
STUDIES = ROOT / "studies"
CLOCK = STUDIES / "clock-aggregation-v1"
FONT_DIR = Path(get_data_path()) / "fonts/ttf"
BACKGROUND = "#13292B"
PANEL = "#1C3637"
MINT = "#BFDDC3"
LIGHT = "#E8F2E5"
ACCENT = "#DA956D"
MUTED = "#AFCBC4"
GRID = "#345050"

CARDS = {
    "stale-rfq-v2": (
        ("Stale RFQ", "inventory snapshots"),
        "Share of all snapshots missing a breach",
        ("lag 30, persistence 0", "lag 30, persistence 0.75"),
        ("30 events · no persistence", "30 events · persistence 0.75"),
        True,
    ),
    "metamorphic-boundaries-v3": (
        ("Boundary testing", "at a fixed budget"),
        "Defect detected across 80 test suites",
        ("endpoint / 16", "interior / 16"),
        ("Exact-zero defect", "Interior defect"),
        True,
    ),
    "selection-budget-v3": (
        ("Searching", "noise features"),
        "Average absolute train-to-holdout IC gap",
        ("128 trials / correlation 0", "128 trials / correlation 0.95"),
        ("128 features · correlation 0", "128 features · correlation 0.95"),
        False,
    ),
    "normalization-sensitivity-v3": (
        ("When order sizes", "change the answer"),
        "Sessions with opposite rankings",
        ("dispersion 0.9, coupling 0", "dispersion 0.9, coupling 0.25"),
        ("Dispersion 0.9 · coupling 0", "Dispersion 0.9 · coupling 0.25"),
        True,
    ),
}


def font(size, family="DejaVuSans"):
    return ImageFont.truetype(str(FONT_DIR / f"{family}.ttf"), size)


def label(draw, point, text, *, size=17, color=MUTED):
    draw.text(point, text, font=font(size, "DejaVuSansMono"), anchor="lt", fill=color)


def surface(width, height):
    image = Image.new("RGB", (width, height), BACKGROUND)
    draw = ImageDraw.Draw(image)
    split = round(width * 0.52)
    draw.rectangle((split, 0, width, height), fill=PANEL)
    for x in range(split, width, 38):
        draw.line((x, 0, x, height), fill="#294444")
    return image, draw, split


def burst(draw, x, y, w):
    with (CLOCK / "event-sample.csv").open(encoding="utf-8", newline="") as source:
        counts = Counter(
            (row["stream"], int(row["time_ms"]) // 250)
            for row in csv.DictReader(source)
            if row["regime"] == "shared-intensity"
        )
    largest = max(counts.values())
    label(draw, (x, y - 50), "EVENTS PER 250 MS WINDOW", color=MINT)
    dark = ImageColor.getrgb(GRID)
    for i, (stream, color) in enumerate(zip("AB", (MINT, ACCENT))):
        row_y = y + 72 * i
        label(draw, (x - 26, row_y + 17), stream, color=LIGHT)
        bright = ImageColor.getrgb(color)
        for j in range(32):
            weight = 0.12 + 0.88 * counts[stream, j] / largest
            fill = tuple(round(a + (b - a) * weight) for a, b in zip(dark, bright))
            draw.rectangle((round(x + w * j / 32), row_y, round(x + w * (j + 1) / 32) - 2, row_y + 52), fill=fill)
    for second, tick in ((0, "0 s"), (3, "3"), (5, "5"), (8, "8 s")):
        position = round(x + w * second / 8)
        draw.line((position, y + 134, position, y + 151), fill=MUTED)
        draw.text((position, y + 162), tick, font=font(16, "DejaVuSansMono"), anchor="mt", fill=LIGHT)


def repository_cover(path, width, height):
    canvas, draw, split = surface(width, height)
    top = height // 2 - 100
    label(draw, (72, top), "INDEPENDENT QUANTITATIVE RESEARCH", color=MINT)
    draw.text((66, top + 55), "Order Surface", font=font(72, "DejaVuSans-Bold"), anchor="lt", fill=LIGHT)
    draw.text((71, top + 157), "Exploring the mechanics of financial markets.", font=font(21), anchor="lt", fill=MINT)
    burst(draw, split + 74, height // 2 - 50, width - split - 150)
    canvas.save(path, optimize=True)


def study_cover(directory, title, measure, factors=None, captions=None, percentages=False):
    canvas, draw, split = surface(1280, 510)
    label(draw, (72, 104), "ORDER SURFACE  /  SYNTHETIC STUDY", color=MINT)
    for index, line in enumerate(title):
        draw.text((68, 176 + 70 * index), line, font=font(45, "DejaVuSans-Bold"), anchor="lt", fill=LIGHT)
    if factors is None:
        burst(draw, split + 67, 172, 467)
    else:
        summary = json.loads((directory / "summary.json").read_text(encoding="utf-8"))
        by_factor = {row["factor"]: row["metric"] for row in summary}
        x = split + 58
        label(draw, (x, 133), measure, color=MINT)
        for index, (factor, caption, color) in enumerate(zip(factors, captions, (MINT, ACCENT))):
            y = 205 + 86 * index
            value = by_factor[factor]
            display = f"{100 * value:.1f}%" if percentages else f"{value:.4f}"
            label(draw, (x, y), caption)
            draw.text((1199, y - 7), display, font=font(34, "DejaVuSans-Bold"), anchor="rt", fill=color)
            draw.line((x, y + 45, 1198, y + 45), fill=GRID, width=4)
    canvas.save(directory / "cover.png", optimize=True)


def main():
    assets = ROOT / "assets"
    assets.mkdir(exist_ok=True)
    repository_cover(assets / "order-surface-banner.png", 1440, 430)
    repository_cover(assets / "order-surface-social-preview.png", 1280, 640)
    study_cover(CLOCK, ("A common burst", "in two streams"), "Events per 250 ms window")
    for study, card in CARDS.items():
        study_cover(STUDIES / study, *card)


if __name__ == "__main__":
    main()
