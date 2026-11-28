#!/usr/bin/env python3
"""matrix-header: cmatrix-style animated SVG banners for GitHub profiles.

The output is a single self-contained SVG. GitHub strips JavaScript from
READMEs, but it keeps CSS and SMIL animations inside an SVG served as an
<img>. That gap is what makes a "live" banner possible.

Usage:
    python3 matrix_header.py --name "YOUR NAME" --subtitle "what you do"
"""

from __future__ import annotations

import argparse
import html
import random
import string
from dataclasses import dataclass

CHARSETS = {
    "ascii": string.ascii_letters + string.digits + "@#$%&*+=<>?/\\|{}[]",
    "katakana": "ｱｲｳｴｵｶｷｸｹｺｻｼｽｾｿﾀﾁﾂﾃﾄﾅﾆﾇﾈﾉﾊﾋﾌﾍﾎﾏﾐﾑﾒﾓﾔﾕﾖﾗﾘﾙﾚﾛﾜﾝ"
                + string.digits,
    "binary": "01",
}

FONT = ("ui-monospace, SFMono-Regular, Menlo, Consolas, "
        "'DejaVu Sans Mono', 'Liberation Mono', monospace")

# Tail -> head brightness steps (index 0 is the faintest).
SHADES = ["#03300f", "#05501a", "#087a28", "#0aa636", "#16d44a", "#5cff7f"]
HEAD = "#e6ffe9"
BAR_H = 28


@dataclass
class Config:
    """Everything the generator needs, filled from the command line."""

    name: str
    subtitle: str
    title: str
    width: int
    height: int
    charset: str
    font_size: int
    density: float
    speed: float
    seed: int | None


def parse_args() -> tuple[Config, str]:
    """Read command line options into a Config."""
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--name", default="NEO", help="big text in the middle")
    p.add_argument("--subtitle", default="wake up...", help="typed line")
    p.add_argument("--title", default="", help="terminal title bar text "
                   "(empty = no bar)")
    p.add_argument("--width", type=int, default=1000)
    p.add_argument("--height", type=int, default=300)
    p.add_argument("--charset", default="ascii",
                   help="ascii | katakana | binary | any custom string")
    p.add_argument("--font-size", type=int, default=15)
    p.add_argument("--density", type=float, default=1.4,
                   help="drops per column (0.3 sparse .. 2 dense)")
    p.add_argument("--speed", type=float, default=1.0, help="rain speed")
    p.add_argument("--seed", type=int, default=None,
                   help="same seed = same banner")
    p.add_argument("-o", "--out", default="matrix.svg")
    a = p.parse_args()
    cfg = Config(a.name, a.subtitle, a.title, a.width, a.height,
                 CHARSETS.get(a.charset, a.charset), a.font_size,
                 a.density, a.speed, a.seed)
    return cfg, a.out


def esc(text: str) -> str:
    """Escape text so it is safe inside SVG markup."""
    return html.escape(text, quote=True)


# --------------------------------------------------------------------------
# Rain
# --------------------------------------------------------------------------

def drop_svg(rng: random.Random, cfg: Config, x: float, top: int) -> str:
    """One falling column of characters, head at the bottom.

    Every drop shares one keyframe ('fall'). Its text is drawn *above* the
    visible area, so moving it down by the same distance works for drops
    of any length. Only duration and a negative delay differ, which is
    why the screen is already full of rain on the first frame.
    """
    lh = cfg.font_size * 1.08
    rows = int((cfg.height - top) / lh)
    length = rng.randint(max(4, rows // 3), rows + 4)
    tspans = []
    for i in range(length):
        level = i * len(SHADES) // length
        cls = "h" if i == length - 1 else f"s{level}"
        dy = 0 if i == 0 else round(lh, 2)
        ch = esc(rng.choice(cfg.charset))
        tspans.append(f'<tspan x="{x:.1f}" dy="{dy}" class="{cls}">'
                      f'{ch}</tspan>')
    y0 = round(top - (length - 1) * lh, 1)
    dur = rng.uniform(3.5, 9.0) / cfg.speed
    delay = -rng.uniform(0, dur)
    style = f"animation-duration:{dur:.2f}s;animation-delay:{delay:.2f}s"
    return (f'<text class="drop" y="{y0}" style="{style}">'
            + "".join(tspans) + "</text>")


def rain_svg(rng: random.Random, cfg: Config, top: int) -> str:
    """Fill every column with one or more drops."""
    col_w = cfg.font_size * 1.0
    cols = int(cfg.width / col_w)
    parts = []
    for c in range(cols):
        x = c * col_w + col_w / 2
        count = int(cfg.density) + (rng.random() < cfg.density % 1)
        for _ in range(max(1, count)):
            parts.append(drop_svg(rng, cfg, x, top))
    return "\n".join(parts)


# --------------------------------------------------------------------------
# Name block ("decoding" effect) and typed subtitle
# --------------------------------------------------------------------------

def letter_svg(rng: random.Random, cfg: Config, ch: str, x: float,
               y: float, start: float) -> str:
    """One letter that flickers through random glyphs, then locks in."""
    step, flips = 0.07, rng.randint(5, 9)
    out = []
    for k in range(flips):
        g = esc(rng.choice(cfg.charset))
        out.append(f'<text x="{x:.1f}" y="{y}" class="nm flip" style="'
                   f'animation-delay:{start + k * step:.2f}s;'
                   f'animation-duration:{step}s">{g}</text>')
    out.append(f'<text x="{x:.1f}" y="{y}" class="nm lock" style="'
               f'animation-delay:{start + flips * step:.2f}s">'
               f'{esc(ch)}</text>')
    return "".join(out)


def name_svg(rng: random.Random, cfg: Config, cx: float, cy: float) -> str:
    """The big name, letter by letter, centred on (cx, cy)."""
    size = min(64, int(cfg.width * 0.82 / max(1, len(cfg.name)) / 0.62))
    cw = size * 0.62
    x0 = cx - cw * (len(cfg.name) - 1) / 2
    parts = [f'<g filter="url(#glow)" style="font-size:{size}px">']
    for i, ch in enumerate(cfg.name):
        if ch != " ":
            parts.append(letter_svg(rng, cfg, ch, x0 + i * cw, cy,
                                    0.6 + i * 0.12))
    parts.append("</g>")
    return "".join(parts), size


def subtitle_svg(cfg: Config, cx: float, y: float, begin: float) -> str:
    """A '> subtitle' line typed character by character, plus a cursor."""
    text = "> " + cfg.subtitle
    fs = 18
    cw = fs * 0.61
    full = len(text) * cw * 1.15
    x0 = cx - len(text) * cw / 2
    n = len(text)
    widths = ";".join(f"{full * i / n:.1f}" for i in range(n + 1))
    dur = 0.055 * n
    cur_x = x0 + len(text) * cw + 4
    return f'''<clipPath id="type"><rect x="{x0 - 2:.1f}" y="{y - fs}"
 height="{fs * 1.6}" width="0"><animate attributeName="width"
 values="{widths}" calcMode="discrete" begin="{begin:.2f}s" dur="{dur:.2f}s"
 fill="freeze"/></rect></clipPath>
<text x="{x0:.1f}" y="{y}" class="sub"
 clip-path="url(#type)">{esc(text)}</text>
<rect x="{cur_x:.1f}" y="{y - fs + 3}" width="{fs * 0.55:.1f}" height="{fs}"
 class="cur" opacity="0"><animate attributeName="opacity" values="1;0"
 calcMode="discrete" dur="1s" begin="{begin + dur:.2f}s"
 repeatCount="indefinite"/></rect>'''


def center_svg(rng: random.Random, cfg: Config, top: int) -> str:
    """Dark panel in the middle holding the name and subtitle."""
    if not cfg.name and not cfg.subtitle:
        return ""
    cx = cfg.width / 2
    cy = top + (cfg.height - top) / 2
    name, size = name_svg(rng, cfg, cx, cy + size_offset(cfg))
    box_w = max(len(cfg.name) * size * 0.62,
                (len(cfg.subtitle) + 2) * 11.2) + 70
    box_h = size + (48 if cfg.subtitle else 0) + 40
    begin = 0.6 + len(cfg.name) * 0.12 + 0.8
    sub = subtitle_svg(cfg, cx, cy + size * 0.35 + 44, begin) \
        if cfg.subtitle else ""
    box_y = cy - size * 0.72 - 6
    return (f'<rect x="{cx - box_w / 2:.1f}" y="{box_y:.1f}" '
            f'width="{box_w:.1f}" height="{box_h:.1f}" rx="10" class="box"/>'
            + name + sub)


def size_offset(cfg: Config) -> float:
    """Push the name up a little when a subtitle sits under it."""
    return -10 if cfg.subtitle else 18


# --------------------------------------------------------------------------
# Frame
# --------------------------------------------------------------------------

def title_bar(cfg: Config) -> str:
    """Optional macOS-like terminal title bar."""
    if not cfg.title:
        return ""
    dots = "".join(f'<circle cx="{18 + i * 20}" cy="{BAR_H / 2}" r="6" '
                   f'fill="{c}"/>' for i, c in
                   enumerate(["#ff5f57", "#febc2e", "#28c840"]))
    return (f'<rect width="{cfg.width}" height="{BAR_H}" fill="#1b1f1c"/>'
            + dots + f'<text x="{cfg.width / 2}" y="{BAR_H / 2 + 4.5}" '
            f'class="ttl">{esc(cfg.title)}</text>')


def style_block(cfg: Config, top: int) -> str:
    """All CSS lives here; drops only carry duration and delay."""
    lh = cfg.font_size * 1.08
    travel = cfg.height - top + (cfg.height / lh + 6) * lh
    shades = "".join(f".s{i}{{fill:{c}}}" for i, c in enumerate(SHADES))
    return f'''<style>
text{{font-family:{FONT};text-anchor:middle}}
.drop{{font-size:{cfg.font_size}px;animation-name:fall;
animation-timing-function:linear;animation-iteration-count:infinite}}
@keyframes fall{{from{{transform:translateY(0)}}
to{{transform:translateY({travel:.0f}px)}}}}
{shades}.h{{fill:{HEAD}}}
.nm{{fill:#d4ffd9;font-weight:700;opacity:0}}
.flip{{animation-name:on;animation-fill-mode:none}}
.lock{{animation:on .01s forwards}}
@keyframes on{{from,to{{opacity:1}}}}
.box{{fill:#010802;fill-opacity:.86;stroke:#16d44a;stroke-opacity:.35}}
.sub{{fill:#5cff7f;font-size:18px;text-anchor:start}}
.cur{{fill:#5cff7f}}
.ttl{{fill:#9aa59c;font-size:12px}}
@media (prefers-reduced-motion:reduce){{
*{{animation-duration:0s!important;animation-delay:0s!important}}}}
</style>'''


def build(cfg: Config) -> str:
    """Assemble the whole SVG document."""
    rng = random.Random(cfg.seed)
    top = BAR_H if cfg.title else 0
    w, h = cfg.width, cfg.height
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}"
 height="{h}" viewBox="0 0 {w} {h}" role="img">
<title>{esc(cfg.name)} - {esc(cfg.subtitle)}</title>
{style_block(cfg, top)}
<defs><filter id="glow" x="-20%" y="-40%" width="140%" height="180%">
<feGaussianBlur stdDeviation="3.5" result="b"/><feMerge><feMergeNode in="b"/>
<feMergeNode in="SourceGraphic"/></feMerge></filter>
<clipPath id="screen"><rect y="{top}" width="{w}" height="{h - top}"/>
</clipPath><clipPath id="frame"><rect width="{w}" height="{h}" rx="10"/>
</clipPath></defs>
<g clip-path="url(#frame)">
<rect width="{w}" height="{h}" fill="#000"/>
<g clip-path="url(#screen)">
{rain_svg(rng, cfg, top)}
</g>
{center_svg(rng, cfg, top)}
{title_bar(cfg)}
</g>
</svg>
'''


def main() -> None:
    """Entry point: parse, build, write."""
    cfg, out = parse_args()
    svg = build(cfg)
    with open(out, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"wrote {out} ({len(svg.encode()) // 1024} KB)")


if __name__ == "__main__":
    main()
