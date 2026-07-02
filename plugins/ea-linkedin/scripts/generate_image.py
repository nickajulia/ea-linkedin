#!/usr/bin/env python3
"""
EA image generator for Electrification Academy LinkedIn posts.

Ported and upgraded from the proven `generate_ugly_ad.py` (the version that
produced the approved April posts). Adds: brand-correct colors, EA logo paste
with white-background threshold-out, the "Dr. Veronika Wright" footer
attribution, and the NEW MEMBER partnership card template used by the
ea-membership-post skill.

Two templates, selected by the "template" key in the JSON config:
  - "ugly_ad"    real photo + hand-drawn annotations (default, most posts)
  - "new_member" clean partnership card (no photo, no annotations)

Usage:
    python generate_image.py <config.json> [--source PHOTO] [--logo EA_LOGO_PNG] [--out OUT.png]

The skill (ea-image-generation) downloads inputs from Drive via the Drive MCP,
runs this script locally, then uploads the result back to Drive. This script
only touches local files; it does no network or Notion work.

Config examples:

ugly_ad:
{
  "template": "ugly_ad",
  "hook": "This module was never meant to be reused.",
  "subtitle": "So we rebuilt it.",
  "annotations": [
    {"type": "circle", "center": [0.7, 0.45], "radius": 0.12,
     "color": "cyan", "label": "Custom pouch cell modules\\nw/ compression plates",
     "label_position": "right"},
    {"type": "arrow", "start": [0.3, 0.2], "end": [0.45, 0.4], "color": "pink",
     "label": "reworked busbar"}
  ],
  "footer_tagline": "Read more ↓",
  "bottom_left_text": ""
}

new_member:
{
  "template": "new_member",
  "vendor_name": "Enerlink Systems"
}
(pass the partner logo via --source and the EA logo via --logo)
"""

import argparse
import json
import math
import os
import random
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

# =============================================================================
# STYLE CONSTANTS
# =============================================================================

OUTPUT_SIZE = (1080, 1080)

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

# Brand annotation colors (hex from knowledge/brand_palette.md). Default to
# cyan + purple/pink; reserve red/yellow for genuine safety/warning context.
ANNOTATION_COLORS = {
    "cyan": (0, 212, 224),      # #00D4E0
    "purple": (138, 82, 255),   # #8A52FF
    "pink": (255, 91, 163),     # #FF5BA3  (highlight pop)
    "yellow": (255, 217, 61),   # #FFD93D  (warning / CTA only)
    "white": (255, 255, 255),
    # backward-compatible aliases from the original script
    "red": (255, 91, 163),      # map legacy "red" onto brand pink
    "orange": (255, 165, 0),
}

# NEW MEMBER card palette
NAVY_TOP = (14, 11, 51)         # #0E0B33
NAVY_BOTTOM = (26, 22, 84)      # #1A1654
CARD_YELLOW = (255, 217, 61)    # #FFD93D
OFF_WHITE = (248, 248, 248)     # #F8F8F8

DARK_OVERLAY = (0, 0, 0, 160)
FOOTER_BG = (8, 6, 31, 220)     # #08061F strip

HOOK_FONT_SIZE = 58
SUBTITLE_FONT_SIZE = 36
LABEL_FONT_SIZE = 28
FOOTER_FONT_SIZE = 24
CTA_FONT_SIZE = 26

LINE_WIDTH = 6
FOOTER_ATTRIBUTION = "Dr. Veronika Wright | Electrification Academy"


def load_font(size, bold=False):
    """Load a clean sans-serif font, fall back to Pillow default."""
    candidates = [
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/Library/Fonts/Arial Bold.ttf" if bold else "/Library/Fonts/Arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except (OSError, IOError):
                continue
    return ImageFont.load_default()


# ---------------------------------------------------------------------------
# Annotation helpers (hand-drawn aesthetic for ugly ads)
# ---------------------------------------------------------------------------

def draw_wobbly_line(draw, p1, p2, color, segments=8, jitter_px=4, width=LINE_WIDTH):
    """Hand-drawn-looking line: N segments with jittered interior points.
    Replaces ImageDraw.line() for annotation strokes so they don't read as CAD."""
    (x1, y1), (x2, y2) = p1, p2
    pts = []
    for i in range(segments + 1):
        t = i / segments
        x = x1 + (x2 - x1) * t
        y = y1 + (y2 - y1) * t
        if 0 < i < segments:
            x += random.uniform(-jitter_px, jitter_px)
            y += random.uniform(-jitter_px, jitter_px)
        pts.append((x, y))
    for i in range(len(pts) - 1):
        w = max(2, int(width + random.uniform(-1.5, 1.5)))
        draw.line([pts[i], pts[i + 1]], fill=color, width=w)


def draw_wobbly_arrow(draw, p1, p2, color, head_length=22, width=LINE_WIDTH):
    """Arrow stem via draw_wobbly_line; head is two off-angle wobbly stubs
    (not a closed triangle), each angle randomized ~+/-10 degrees."""
    draw_wobbly_line(draw, p1, p2, color, width=width)
    angle = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
    for base in (angle - 0.5, angle + 0.5):
        jitter = math.radians(random.uniform(-10, 10))
        a = base + jitter
        stub_end = (p2[0] - head_length * math.cos(a), p2[1] - head_length * math.sin(a))
        draw_wobbly_line(draw, p2, stub_end, color, segments=3, jitter_px=2, width=width)


def draw_circle(draw, center, radius, color, width=LINE_WIDTH, wobble=True):
    """Circular annotation. Uses ImageDraw.ellipse (polygon rule removed 2026-05-28).
    Optional slight multi-pass offset gives a hand-drawn feel without polygons."""
    cx, cy = center
    passes = [(0, 0), (2, -1), (-1, 2)] if wobble else [(0, 0)]
    for dx, dy in passes:
        bbox = [cx - radius + dx, cy - radius + dy, cx + radius + dx, cy + radius + dy]
        draw.ellipse(bbox, outline=color, width=max(2, width - 2))


def draw_text_with_halo(draw, position, text, font, fill, halo=(0, 0, 0)):
    """Legibility halo (thin outline) rather than a decorative drop shadow.
    Brand rule bans drop shadows; a 1px outline keeps text readable on photos."""
    x, y = position
    for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        draw.text((x + ox, y + oy), text, font=font, fill=halo)
    draw.text((x, y), text, font=font, fill=fill)


def wrap_text(text, font, max_width, draw):
    words = text.split()
    lines, current = [], []
    for word in words:
        test = " ".join(current + [word])
        bbox = draw.textbbox((0, 0), test, font=font)
        if bbox[2] - bbox[0] <= max_width:
            current.append(word)
        else:
            if current:
                lines.append(" ".join(current))
            current = [word]
    if current:
        lines.append(" ".join(current))
    return lines


def place_label(draw, ref_x, ref_y, off, lines, font, position, cw, ch, pad, footer_y):
    """Return an (lx, ly) origin for a multi-line annotation label that keeps the
    whole label on-canvas. If the requested side would push text off the edge it
    flips to the opposite side; a final clamp guarantees text stays inside the
    padding margins and above the footer strip. Labels well inside the canvas are
    unaffected (the flips and clamps are no-ops there)."""
    line_h = LABEL_FONT_SIZE + 4
    total_h = len(lines) * line_h
    max_w = max((draw.textbbox((0, 0), ln, font=font)[2] - draw.textbbox((0, 0), ln, font=font)[0]
                 for ln in lines), default=0)

    if position in ("right", "left"):
        ly = ref_y - total_h // 2
        if position == "right":
            lx = ref_x + off + 15
            if lx + max_w > cw - pad:            # overflow right -> flip to left
                lx = ref_x - off - 15 - max_w
        else:
            lx = ref_x - off - 15 - max_w
            if lx < pad:                         # overflow left -> flip to right
                lx = ref_x + off + 15
    else:  # above / below
        lx = ref_x - max_w // 2
        if position == "above":
            ly = ref_y - off - total_h - 10
            if ly < pad:                         # overflow top -> flip below
                ly = ref_y + off + 10
        else:  # below
            ly = ref_y + off + 10
            if ly + total_h > footer_y:          # overflow bottom -> flip above
                ly = ref_y - off - total_h - 10

    # Final clamp so text never leaves the canvas or hides under the footer.
    lx = min(max(lx, pad), max(pad, cw - pad - max_w))
    ly = min(max(ly, pad), max(pad, footer_y - total_h))
    return lx, ly


# ---------------------------------------------------------------------------
# Logo handling
# ---------------------------------------------------------------------------

def load_logo_thresholded(logo_path, target_h):
    """Load EA logo, threshold-out near-white background (alpha=0 where R,G,B all
    > 240), scale to target height. Returns an RGBA image or None.

    Vectorized with Pillow band ops so it stays fast on full-resolution logos
    (the previous per-pixel Python loop was ~0.4s on the bundled ~1100px logo
    and scaled quadratically with size)."""
    if not logo_path or not os.path.exists(logo_path):
        return None
    logo = Image.open(logo_path).convert("RGBA")
    r, g, b, a = logo.split()
    # Per-band mask: 255 where the channel is near-white ( > 240 ), else 0.
    rt = r.point(lambda v: 255 if v > 240 else 0)
    gt = g.point(lambda v: 255 if v > 240 else 0)
    bt = b.point(lambda v: 255 if v > 240 else 0)
    # near_white = R AND G AND B all near-white.
    near_white = ImageChops.multiply(ImageChops.multiply(rt, gt), bt)
    # Zero the alpha wherever near_white is 255 (a - 255 clamps to 0), keep it
    # elsewhere. This matches the old "alpha=0 where R,G,B all > 240" rule.
    new_a = ImageChops.subtract(a, near_white)
    logo.putalpha(new_a)
    w, h = logo.size
    ratio = target_h / h
    return logo.resize((max(1, int(w * ratio)), max(1, target_h)), Image.LANCZOS)


def paste_logo_top_right(base, logo_img, pad=24):
    if logo_img is None:
        return
    bw, _ = base.size
    lw, lh = logo_img.size
    base.alpha_composite(logo_img, (bw - lw - pad, pad))


# =============================================================================
# TEMPLATE: ugly ad
# =============================================================================

def generate_ugly_ad(config, source_path, logo_path=None, output_path=None):
    if not source_path or not os.path.exists(source_path):
        raise SystemExit("ugly_ad requires --source <photo>; file not found: %r" % source_path)

    # Optional, config-driven determinism. The hand-drawn wobble uses random by
    # design; set "seed" in the config to reproduce an exact render. Absent a
    # seed, wobble stays random (unchanged default behavior).
    seed = config.get("seed")
    if seed is not None:
        random.seed(seed)

    img = Image.open(source_path).convert("RGBA")
    w, h = img.size
    if w != h:
        side = min(w, h)
        img = img.crop(((w - side) // 2, (h - side) // 2,
                        (w - side) // 2 + side, (h - side) // 2 + side))
    img = img.resize(OUTPUT_SIZE, Image.LANCZOS)

    overlay = Image.new("RGBA", OUTPUT_SIZE, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    cw, ch = OUTPUT_SIZE
    pad = 40

    hook_font = load_font(HOOK_FONT_SIZE, bold=True)
    subtitle_font = load_font(SUBTITLE_FONT_SIZE)
    label_font = load_font(LABEL_FONT_SIZE, bold=True)
    footer_font = load_font(FOOTER_FONT_SIZE)
    cta_font = load_font(CTA_FONT_SIZE, bold=True)

    # 1. Hook strip
    hook_text = config.get("hook", "")
    subtitle_text = config.get("subtitle", "")
    if hook_text:
        hook_lines = wrap_text(hook_text, hook_font, cw - pad * 2, draw)
        line_h = HOOK_FONT_SIZE + 8
        block_h = len(hook_lines) * line_h + 20
        sub_h = SUBTITLE_FONT_SIZE + 20 if subtitle_text else 0
        draw.rectangle([(0, 0), (cw, block_h + sub_h + pad)], fill=DARK_OVERLAY)
        y = pad // 2 + 5
        for line in hook_lines:
            draw_text_with_halo(draw, (pad, y), line, hook_font, WHITE)
            y += line_h
        if subtitle_text:
            draw_text_with_halo(draw, (pad, y + 5), subtitle_text, subtitle_font, CARD_YELLOW)

    # 2. Annotations
    footer_y = ch - 55  # top of the footer strip; labels must stay above it
    for idx, ann in enumerate(config.get("annotations", [])):
        color = ANNOTATION_COLORS.get(ann.get("color", "cyan"), ANNOTATION_COLORS["cyan"])
        ann_type = ann.get("type", "circle")
        if ann_type == "circle":
            if "center" not in ann:
                raise SystemExit("annotation %d (circle) is missing required key 'center'" % idx)
            cx = int(ann["center"][0] * cw)
            cy = int(ann["center"][1] * ch)
            radius = int(ann.get("radius", 0.1) * cw)
            draw_circle(draw, (cx, cy), radius, color)
            ref_x, ref_y, off = cx, cy, radius
        else:  # arrow
            if "start" not in ann or "end" not in ann:
                raise SystemExit("annotation %d (arrow) requires both 'start' and 'end'" % idx)
            sx, sy = int(ann["start"][0] * cw), int(ann["start"][1] * ch)
            ex, ey = int(ann["end"][0] * cw), int(ann["end"][1] * ch)
            draw_wobbly_arrow(draw, (sx, sy), (ex, ey), color)
            ref_x, ref_y, off = ex, ey, 15

        label = ann.get("label", "")
        if label:
            pos = ann.get("label_position", "right")
            lines = label.split("\\n")
            lx, ly = place_label(draw, ref_x, ref_y, off, lines, label_font, pos,
                                 cw, ch, pad, footer_y)
            for i, line in enumerate(lines):
                draw_text_with_halo(draw, (lx, ly + i * (LABEL_FONT_SIZE + 4)), line, label_font, color)

    # 3. Optional bottom-left text
    bottom_text = config.get("bottom_left_text", "")
    if bottom_text:
        draw_text_with_halo(draw, (pad, ch - 120), bottom_text, label_font, CARD_YELLOW)

    # 4. Footer strip + attribution
    footer_h = 55
    fy = ch - footer_h
    draw.rectangle([(0, fy), (cw, ch)], fill=FOOTER_BG)
    draw.text((pad, fy + 15), FOOTER_ATTRIBUTION, font=footer_font, fill=WHITE)
    tagline = config.get("footer_tagline", "Read more ↓")
    show_arrow = "↓" in tagline
    tagline = tagline.replace("↓", "").strip()
    tb = draw.textbbox((0, 0), tagline, font=cta_font)
    tw = tb[2] - tb[0]
    arrow_w = 22 if show_arrow else 0
    tx = cw - pad - tw - arrow_w
    draw.text((tx, fy + 13), tagline, font=cta_font, fill=CARD_YELLOW)
    if show_arrow:
        ax, ay = tx + tw + 12, fy + footer_h // 2
        draw.polygon([(ax - 7, ay - 6), (ax + 7, ay - 6), (ax, ay + 7)], fill=CARD_YELLOW)

    result = Image.alpha_composite(img, overlay)

    # 5. EA logo top-right (over composite so it stays crisp)
    paste_logo_top_right(result, load_logo_thresholded(logo_path, target_h=96))

    return _save(result.convert("RGB"), source_path, output_path, "ugly_ad")


# =============================================================================
# TEMPLATE: NEW MEMBER card
# =============================================================================

def generate_new_member(config, partner_logo_path, ea_logo_path=None, output_path=None):
    vendor_name = config.get("vendor_name", "").strip()
    cw, ch = OUTPUT_SIZE
    card = Image.new("RGBA", OUTPUT_SIZE, (255, 255, 255, 255))
    draw = ImageDraw.Draw(card)

    left_w = int(cw * 0.55)

    # Left panel: vertical navy gradient
    for y in range(ch):
        t = y / ch
        r = int(NAVY_TOP[0] + (NAVY_BOTTOM[0] - NAVY_TOP[0]) * t)
        g = int(NAVY_TOP[1] + (NAVY_BOTTOM[1] - NAVY_TOP[1]) * t)
        b = int(NAVY_TOP[2] + (NAVY_BOTTOM[2] - NAVY_TOP[2]) * t)
        draw.line([(0, y), (left_w, y)], fill=(r, g, b, 255))

    # Right panel: off-white
    draw.rectangle([(left_w, 0), (cw, ch)], fill=OFF_WHITE + (255,))

    # Yellow divider
    draw.rectangle([(left_w - 2, 0), (left_w + 2, ch)], fill=CARD_YELLOW + (255,))

    # Left text block
    nm = "NEW MEMBER"
    title_size = 88
    title_font = load_font(title_size, bold=True)
    tb = draw.textbbox((0, 0), nm, font=title_font)
    while (tb[2] - tb[0]) > left_w - 60 and title_size > 40:
        title_size -= 4
        title_font = load_font(title_size, bold=True)
        tb = draw.textbbox((0, 0), nm, font=title_font)
    url_font = load_font(28)
    tag_font = load_font(22, bold=True)
    draw.text(((left_w - (tb[2] - tb[0])) // 2, int(ch * 0.34)), nm, font=title_font, fill=WHITE)
    url = "www.electrification-academy.com"
    ub = draw.textbbox((0, 0), url, font=url_font)
    draw.text(((left_w - (ub[2] - ub[0])) // 2, int(ch * 0.34) + 110), url, font=url_font, fill=WHITE)
    tag = "DISCOVER  ·  LEARN  ·  INNOVATE"
    gb = draw.textbbox((0, 0), tag, font=tag_font)
    draw.text(((left_w - (gb[2] - gb[0])) // 2, int(ch * 0.34) + 160), tag, font=tag_font, fill=CARD_YELLOW)

    # EA logo top-left of the left panel
    ea_logo = load_logo_thresholded(ea_logo_path, target_h=84)
    if ea_logo is not None:
        card.alpha_composite(ea_logo, (28, 28))

    # Right panel: partner logo centered
    if partner_logo_path and os.path.exists(partner_logo_path):
        plogo = Image.open(partner_logo_path).convert("RGBA")
        right_w = cw - left_w
        max_w, max_h = right_w - 120, ch - 240
        ratio = min(max_w / plogo.width, max_h / plogo.height)
        plogo = plogo.resize((int(plogo.width * ratio), int(plogo.height * ratio)), Image.LANCZOS)
        px = left_w + (right_w - plogo.width) // 2
        py = (ch - plogo.height) // 2
        card.alpha_composite(plogo, (px, py))
    else:
        raise SystemExit("new_member requires a partner logo via --source; not found: %r" % partner_logo_path)

    # Vendor name under the logo (optional)
    if vendor_name:
        name_font = load_font(24, bold=True)
        nb = draw.textbbox((0, 0), vendor_name, font=name_font)
        nx = left_w + (cw - left_w - (nb[2] - nb[0])) // 2
        draw.text((nx, int(ch * 0.80)), vendor_name, font=name_font, fill=BLACK)

    stem = "new_member_card"
    return _save(card.convert("RGB"), partner_logo_path, output_path, stem)


def _save(result, source_path, output_path, stem_hint):
    if output_path is None:
        stem = Path(source_path).stem if source_path else stem_hint
        output_path = f"{stem}_{stem_hint}.png"
    result.save(output_path, "PNG")
    print(f"OK saved: {output_path} ({os.path.getsize(output_path) / 1024:.0f} KB)")
    return output_path


# =============================================================================
# CLI
# =============================================================================

def main():
    ap = argparse.ArgumentParser(description="EA LinkedIn image generator")
    ap.add_argument("config", help="Path to JSON config (must contain a 'template' key)")
    ap.add_argument("--source", help="Source photo (ugly_ad) or partner logo (new_member)")
    ap.add_argument("--logo", help="EA logo PNG (defaults to bundled assets/EA_logo_circle_whitefont.png)")
    ap.add_argument("--out", help="Output PNG path")
    args = ap.parse_args()

    with open(args.config) as f:
        cfg = json.load(f)

    ea_logo = args.logo
    if not ea_logo:
        bundled = Path(__file__).resolve().parent.parent / "assets" / "EA_logo_circle_whitefont.png"
        ea_logo = str(bundled) if bundled.exists() else None

    template = cfg.get("template", "ugly_ad")
    if template == "ugly_ad":
        generate_ugly_ad(cfg, args.source, logo_path=ea_logo, output_path=args.out)
    elif template == "new_member":
        generate_new_member(cfg, args.source, ea_logo_path=ea_logo, output_path=args.out)
    else:
        sys.exit(f"Unknown template: {template!r} (expected 'ugly_ad' or 'new_member')")


if __name__ == "__main__":
    main()
