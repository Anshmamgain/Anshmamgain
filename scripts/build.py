#!/usr/bin/env python3
"""Build the card SVGs for github.com/Anshmamgain.

Look: white cards, near-black text, in light AND dark mode (Ansh, 7 Dec: "white to be the primary
background and black to be the text"). Font: Bricolage Grotesque, the exact file phos.engineering serves (Ansh, 7 Dec).
Light and dark copies differ only in the offset shadow and hairlines, so they stay visible on GitHub's dark page.
Fonts are subset and embedded, the photo is embedded, so each SVG renders the same everywhere.

Run:  python3 scripts/build.py
"""
import base64, io
from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.subset import Subsetter, Options
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
FONTS = ROOT / "scripts" / "fonts"
PHOTO = ROOT / "scripts" / "src" / "photo.jpg"

# ---------- copy: proof only ----------
LABEL = "// 19 · CODING SINCE 13 · DELHI"
NAME = "ANSH MAMGAIN"
STATEMENT = ["EXITED DIGITEA. BUILT SNOWBALL.", "NOW BUILDING PHOSLABS."]
SITE = "anshmamgain.com"
TEXTURE = "$250K ARR · 50M IMPRESSIONS · PHOS.ENGINEERING · CODING SINCE 13 · "

BUTTONS = [  # (file, icon, title, sub)
    ("btn-site", "globe", "SITE", "anshmamgain.com"),
    ("btn-phos", "spark", "PHOSLABS", "phos.engineering"),
    ("btn-x", "x", "X", "@AnshMamgain"),
    ("btn-ig", "ig", "INSTAGRAM", "@ansh.mamgain"),
]
CARDS = [  # (file, label, title, desc lines, result, footer, live)
    ("card-digitea", "// MEDIA + TECH · 2022-24", "DIGITEA", ["Co-founded at 15.", "Team of 25."], "Exited at $250K ARR", "digitea.in", False),
    ("card-snowball", "// LINKEDIN GROWTH · 2024-26", "SNOWBALL", ["Growth system for", "VCs and founders."], "50M impressions", "snowballgtm.com", False),
    ("card-phoslabs", "// AI STUDIO · NOW", "PHOSLABS", ["In-house AI products for", "$100M+ companies."], "Building now", "phos.engineering", True),
]
BIG = [("$", 250, "K", "ARR AT DIGITEA, THEN EXITED"), ("", 50, "M", "IMPRESSIONS AT SNOWBALL")]
SMALL = [("13", "STARTED CODING"), ("15", "FIRST COMPANY"), ("25", "TEAM AT DIGITEA"), ("3RD", "OF 1,300 · HPE CODEWARS")]
HEADERS = [("h-done", "// DONE"), ("h-proof", "// PROOF"), ("h-play", "// CONTRIBUTIONS, UNDER ATTACK")]

THEMES = {
    "light": {"bg": "#ffffff", "ink": "#0a0a0a", "mute": "#6e6e6e", "line": "#0a0a0a", "shadow": "#0a0a0a", "hair": "#d4d4d4", "rule": "#d4d4d4"},
    "dark": {"bg": "#ffffff", "ink": "#0a0a0a", "mute": "#6e6e6e", "line": "#0a0a0a", "shadow": "#8b949e", "hair": "#d4d4d4", "rule": "#3d444d"},
}
W = 840


MISSING = set()  # glyphs the phos.engineering font file lacks; build fails loudly if any are used


def arrow(x, base, size, colour):
    """A drawn north-east arrow (the site font has no ↗ glyph)."""
    x0, y0 = x, base - 1
    x1, y1 = x + size, base - 1 - size
    return (f'<g fill="none" stroke="{colour}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="M{x0:.1f} {y0:.1f} L{x1:.1f} {y1:.1f}"/><path d="M{x1 - size * 0.62:.1f} {y1:.1f} L{x1:.1f} {y1:.1f} L{x1:.1f} {y1 + size * 0.62:.1f}"/></g>')


# ---------- fonts ----------
class Face:
    def __init__(self, path, family, axes=None):
        self.family = family
        f = TTFont(path)
        if axes and "fvar" in f:
            f = instantiateVariableFont(f, axes, inplace=False)
        self.font = f
        self.upm = f["head"].unitsPerEm
        self.cmap = f.getBestCmap()
        self.hmtx = f["hmtx"]
        self.used = set()

    def width(self, text, size, spacing=0.0):
        self.used.update(text)
        total = 0
        for ch in text:
            g = self.cmap.get(ord(ch))
            if not g:
                MISSING.add(ch)
            total += self.hmtx[g][0] if g else self.upm * 0.5
        return total * size / self.upm + spacing * len(text)

    def css(self):
        opts = Options()
        opts.flavor = "woff2"
        opts.layout_features = ["kern", "liga", "tnum"]
        sub = Subsetter(opts)
        sub.populate(text="".join(sorted(self.used)) + " ")
        buf = io.BytesIO()
        self.font.save(buf)
        buf.seek(0)
        f = TTFont(buf)
        sub.subset(f)
        f.flavor = "woff2"
        out = io.BytesIO()
        f.save(out)
        b64 = base64.b64encode(out.getvalue()).decode()
        return f"@font-face{{font-family:'{self.family}';src:url(data:font/woff2;base64,{b64}) format('woff2');}}"


BRIC = FONTS / "bricolage.woff2"  # the exact file phos.engineering serves


def faces():
    return {
        "x": Face(BRIC, "AMx", {"wght": 600, "opsz": 96, "wdth": 100}),  # headlines (site titles use 600)
        "s": Face(BRIC, "AMs", {"wght": 600, "opsz": 24, "wdth": 100}),  # result lines
        "b": Face(BRIC, "AMb", {"wght": 400, "opsz": 14, "wdth": 100}),  # body
        "o": Face(BRIC, "AMo", {"wght": 500, "opsz": 12, "wdth": 100}),  # small caps labels
    }


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def svg(w, h, body, fx, title, extra_css=""):
    styles = "".join(f.css() for f in fx.values() if f.used)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{esc(title)}"><title>{esc(title)}</title>'
        f"<style>{styles}.tn{{font-feature-settings:'tnum'}}{extra_css}</style>{body}</svg>\n"
    )


def fade(begin, dur=0.5, dy=0):
    """Wrap helper: a group that fades (and optionally rises) in."""
    rise = ""
    if dy:
        rise = (
            f'<animateTransform attributeName="transform" type="translate" from="0 {dy}" to="0 0" begin="{begin:.2f}s" '
            f'dur="{dur}s" fill="freeze" calcMode="spline" keySplines="0.2 0.8 0.2 1" keyTimes="0;1"/>'
        )
    move = f' transform="translate(0 {dy})"' if dy else ""
    start = f'<g opacity="0"{move}>'
    anim = f'<animate attributeName="opacity" from="0" to="1" begin="{begin:.2f}s" dur="{dur}s" fill="freeze"/>{rise}'
    return start + anim, "</g>"


def framed(t, x, y, w, h, rx=14, sh=6):
    """Neo-brutalist frame: offset solid shadow + bordered panel."""
    return (
        f'<rect x="{x + sh}" y="{y + sh}" width="{w}" height="{h}" rx="{rx}" fill="{t["shadow"]}"/>'
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{t["bg"]}" stroke="{t["line"]}" stroke-width="2"/>'
    )


# ---------- banner: white poster, black type ----------
def banner(t):
    fx = faces()
    H = 306
    px, py, pw, ph = 2, 2, W - 10, H - 10
    photo = base64.b64encode(PHOTO.read_bytes()).decode()
    body = [framed(t, px, py, pw, ph, rx=16, sh=6)]
    # drifting texture of proof, very faint
    tsize, rows = 15, 11
    tw = fx["o"].width(TEXTURE, tsize, 2)
    line = esc(TEXTURE * 4)
    tex = []
    for r in range(rows):
        dx = -(r * 97) % int(tw)
        tex.append(f'<text x="{-dx}" y="{26 + r * 27}" font-family="AMo" font-size="{tsize}" letter-spacing="2" fill="{t["ink"]}">{line}</text>')
    body.append(
        f'<clipPath id="pc"><rect x="{px + 1}" y="{py + 1}" width="{pw - 2}" height="{ph - 2}" rx="15"/></clipPath>'
        f'<g clip-path="url(#pc)"><g opacity="0.032">'
        f'<animateTransform attributeName="transform" type="translate" from="0 0" to="{-tw:.1f} 0" dur="60s" repeatCount="indefinite"/>'
        + "".join(tex) + "</g>"
    )
    yb = py + ph
    stripes = "".join(
        f'<path d="M{x} {yb} L{x + 12} {yb - 12} L{x + 24} {yb - 12} L{x + 12} {yb} Z" fill="{t["ink"]}"/>' for x in range(-48, W + 48, 24)
    )
    body.append(
        f'<line x1="0" y1="{yb - 12}" x2="{W}" y2="{yb - 12}" stroke="{t["ink"]}" stroke-width="2"/>'
        f'<g><animateTransform attributeName="transform" type="translate" from="0 0" to="24 0" dur="1.2s" repeatCount="indefinite"/>{stripes}</g></g>'
    )
    fx["o"].width(LABEL, 13, 2)
    a, z = fade(0.2)
    body.append(f'{a}<text x="44" y="56" font-family="AMo" font-size="13" letter-spacing="2" fill="{t["mute"]}">{esc(LABEL)}</text>{z}')
    size = 76
    while fx["x"].width(NAME, size, -2) > 530:
        size -= 1
    fx["x"].width(NAME, size, -2)
    a, z = fade(0.35, 0.7, 14)
    body.append(f'{a}<text x="40" y="130" font-family="AMx" font-size="{size}" letter-spacing="-2" fill="{t["ink"]}">{esc(NAME)}</text>{z}')
    for i, st in enumerate(STATEMENT):
        fs = 29
        while fx["x"].width(st, fs, -0.6) > 540:
            fs -= 1
        fx["x"].width(st, fs, -0.6)
        a, z = fade(0.8 + i * 0.25, 0.6, 10)
        body.append(f'{a}<text x="42" y="{184 + i * 38}" font-family="AMx" font-size="{fs}" letter-spacing="-0.6" fill="{t["ink"]}">{esc(st)}</text>{z}')
    sw = fx["o"].width(SITE, 13, 1)
    a, z = fade(1.4)
    body.append(f'{a}<text x="44" y="262" font-family="AMo" font-size="13" letter-spacing="1" fill="{t["mute"]}">{esc(SITE)}</text>{arrow(44 + sw + 6, 262, 9, t["mute"])}{z}')
    cx, cy, r = 700, 144, 104
    a, z = fade(0.5, 0.8)
    body.append(
        f'{a}<clipPath id="ph"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>'
        f'<image href="data:image/jpeg;base64,{photo}" x="{cx - r}" y="{cy - r}" width="{2 * r}" height="{2 * r}" clip-path="url(#ph)" preserveAspectRatio="xMidYMid slice"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{t["ink"]}" stroke-width="3"/>{z}'
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{t["ink"]}" stroke-width="1.5" opacity="0">'
        f'<animate attributeName="r" values="{r};{r + 22}" begin="1.4s" dur="2.6s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0.45;0" begin="1.4s" dur="2.6s" repeatCount="indefinite"/></circle>'
    )
    return svg(W, H, "".join(body), fx, f"{NAME}. 19, coding since 13, Delhi. Exited Digitea. Built Snowball. Now building Phoslabs.")


# ---------- buttons ----------
def icon(kind, x, y, c):
    if kind == "globe":
        return (f'<g fill="none" stroke="{c}" stroke-width="2"><circle cx="{x}" cy="{y}" r="10"/><ellipse cx="{x}" cy="{y}" rx="4.5" ry="10"/>'
                f'<line x1="{x - 10}" y1="{y}" x2="{x + 10}" y2="{y}"/></g>')
    if kind == "spark":
        return (f'<g stroke="{c}" stroke-width="2.4" stroke-linecap="round"><line x1="{x}" y1="{y - 11}" x2="{x}" y2="{y + 11}"/>'
                f'<line x1="{x - 11}" y1="{y}" x2="{x + 11}" y2="{y}"/><line x1="{x - 7}" y1="{y - 7}" x2="{x + 7}" y2="{y + 7}"/>'
                f'<line x1="{x - 7}" y1="{y + 7}" x2="{x + 7}" y2="{y - 7}"/></g><circle cx="{x}" cy="{y}" r="3.5" fill="{c}"/>')
    if kind == "x":
        return (f'<g stroke="{c}" stroke-width="2.6" stroke-linecap="round"><line x1="{x - 9}" y1="{y - 10}" x2="{x + 9}" y2="{y + 10}"/>'
                f'<line x1="{x + 9}" y1="{y - 10}" x2="{x - 9}" y2="{y + 10}"/></g>')
    if kind == "ig":
        return (f'<g fill="none" stroke="{c}" stroke-width="2"><rect x="{x - 10}" y="{y - 10}" width="20" height="20" rx="6"/>'
                f'<circle cx="{x}" cy="{y}" r="4.6"/></g><circle cx="{x + 5.6}" cy="{y - 5.6}" r="1.4" fill="{c}"/>')
    return ""


def button(t, kind, title, sub, i):
    fx = faces()
    w, h = 210, 78
    a, z = fade(0.1 + i * 0.12, 0.45, 6)
    fx["x"].width(title, 17)
    fx["o"].width(sub, 11)
    body = (
        a + framed(t, 6, 8, 190, 58, rx=29, sh=5)
        + icon(kind, 38, 37, t["ink"])
        + f'<text x="62" y="35" font-family="AMx" font-size="17" letter-spacing="0.4" fill="{t["ink"]}">{esc(title)}</text>'
        + f'<text x="62" y="52" font-family="AMo" font-size="11" fill="{t["mute"]}">{esc(sub)}</text>' + z
    )
    return svg(w, h, body, fx, f"{title}: {sub}")


# ---------- section headers: a white tag, then a rule ----------
def header(t, text):
    fx = faces()
    tw = fx["x"].width(text, 22, -0.3)
    tag_w = tw + 32
    x0 = tag_w + 22
    body = (
        framed(t, 2, 6, tag_w, 40, rx=10, sh=4)
        + f'<text x="18" y="34" font-family="AMx" font-size="22" letter-spacing="-0.3" fill="{t["ink"]}">{esc(text)}</text>'
        + f'<line x1="{x0:.1f}" y1="27" x2="{W - 4}" y2="27" stroke="{t["rule"]}" stroke-width="2" '
        f'stroke-dasharray="{W}" stroke-dashoffset="{W}"><animate attributeName="stroke-dashoffset" from="{W}" to="0" '
        f'begin="0.2s" dur="1.2s" fill="freeze" calcMode="spline" keySplines="0.3 0 0.2 1" keyTimes="0;1"/></line>'
    )
    return svg(W, 56, body, fx, text.replace("// ", ""))


# ---------- company cards ----------
def card(t, label, title, desc, result, footer, live, i):
    fx = faces()
    w, h = 280, 330
    x0, y0, cw, ch = 8, 8, 258, 306
    b = 0.15 + i * 0.18
    parts = [framed(t, x0, y0, cw, ch)]
    fx["o"].width(label, 11, 1)
    parts.append(f'<text x="30" y="46" font-family="AMo" font-size="11" letter-spacing="1" fill="{t["mute"]}">{esc(label)}</text>')
    if live:
        lw = fx["o"].width(label, 11, 1)
        parts.append(
            f'<circle cx="{30 + lw + 10:.1f}" cy="42" r="4" fill="{t["ink"]}"><animate attributeName="opacity" values="1;0.2;1" dur="1.6s" repeatCount="indefinite"/></circle>'
        )
    fs = 36
    while fx["x"].width(title, fs, -1) > 220:
        fs -= 1
    fx["x"].width(title, fs, -1)
    parts.append(f'<text x="28" y="96" font-family="AMx" font-size="{fs}" letter-spacing="-1" fill="{t["ink"]}">{esc(title)}</text>')
    for k, d in enumerate(desc):
        fx["b"].width(d, 15)
        parts.append(f'<text x="30" y="{132 + k * 22}" font-family="AMb" font-size="15" fill="{t["mute"]}">{esc(d)}</text>')
    parts.append(f'<line x1="30" y1="196" x2="{x0 + cw - 22}" y2="196" stroke="{t["hair"]}" stroke-width="1.5"/>')
    rs = 21
    while fx["s"].width(result, rs) > 214:
        rs -= 1
    rw = fx["s"].width(result, rs)
    parts.append(f'<text x="30" y="234" font-family="AMs" font-size="{rs}" fill="{t["ink"]}">{esc(result)}</text>')
    parts.append(
        f'<line x1="30" y1="246" x2="{30 + rw:.1f}" y2="246" stroke="{t["ink"]}" stroke-width="3" stroke-dasharray="{rw:.0f}" stroke-dashoffset="{rw:.0f}">'
        f'<animate attributeName="stroke-dashoffset" from="{rw:.0f}" to="0" begin="{b + 0.6:.2f}s" dur="0.8s" fill="freeze" calcMode="spline" keySplines="0.3 0 0.2 1" keyTimes="0;1"/></line>'
    )
    fw = fx["o"].width(footer, 12)
    parts.append(f'<text x="30" y="288" font-family="AMo" font-size="12" fill="{t["mute"]}">{esc(footer)}</text>{arrow(30 + fw + 6, 288, 8, t["mute"])}')
    a, z = fade(b, 0.55, 10)
    return svg(w, h, a + "".join(parts) + z, fx, f"{title}: {' '.join(desc)} {result}. {footer}")


# ---------- the proof card: giant numbers count up ----------
def ease_counts(n, frames=16):
    out = []
    for k in range(1, frames + 1):
        v = round(n * (1 - (1 - k / frames) ** 3))
        if not out or v != out[-1]:
            out.append(v)
    out[-1] = n
    return out


def proof(t):
    fx = faces()
    w, h = W, 344
    x0, y0, cw, ch = 4, 4, W - 14, h - 14
    parts = [framed(t, x0, y0, cw, ch, rx=16, sh=7)]
    fx["o"].width("// IN NUMBERS", 12, 2)
    parts.append(f'<text x="34" y="44" font-family="AMo" font-size="12" letter-spacing="2" fill="{t["mute"]}">// IN NUMBERS</text>')
    col = (cw - 40) / 2
    for i, (pre, num, suf, cap) in enumerate(BIG):
        x = 32 + i * col
        b = 0.3 + i * 0.35
        vals = ease_counts(num)
        step = 1.1 / len(vals)
        for k, v in enumerate(vals):
            txt = f"{pre}{v}{suf}"
            fx["x"].width(txt, 112, -4)
            on = b + k * step
            sets = f'<set attributeName="opacity" to="1" begin="{on:.3f}s"/>'
            if k < len(vals) - 1:
                sets += f'<set attributeName="opacity" to="0" begin="{on + step:.3f}s"/>'
            parts.append(f'<text class="tn" x="{x}" y="150" font-family="AMx" font-size="112" letter-spacing="-4" fill="{t["ink"]}" opacity="0">{sets}{esc(txt)}</text>')
        fx["o"].width(cap, 12, 2)
        a, z = fade(b + 0.9)
        parts.append(f'{a}<text x="{x + 4}" y="184" font-family="AMo" font-size="12" letter-spacing="2" fill="{t["ink"]}">{esc(cap)}</text>{z}')
    parts.append(f'<line x1="34" y1="214" x2="{x0 + cw - 30}" y2="214" stroke="{t["hair"]}" stroke-width="1.5"/>')
    scol = (cw - 60) / 4
    for i, (big, cap) in enumerate(SMALL):
        x = 34 + i * scol
        fx["x"].width(big, 40, -1)
        fx["o"].width(cap, 10, 1.5)
        a, z = fade(1.6 + i * 0.12, 0.5, 6)
        sep = f'<line x1="{x - 16:.1f}" y1="236" x2="{x - 16:.1f}" y2="304" stroke="{t["hair"]}" stroke-width="1.5"/>' if i else ""
        parts.append(
            f'{sep}{a}<text x="{x:.1f}" y="276" font-family="AMx" font-size="40" letter-spacing="-1" fill="{t["ink"]}">{esc(big)}</text>'
            f'<text x="{x + 2:.1f}" y="300" font-family="AMo" font-size="10" letter-spacing="1.5" fill="{t["mute"]}">{esc(cap)}</text>{z}'
        )
    return svg(w, h, "".join(parts), fx, "$250K ARR at Digitea, then exited. 50M impressions at Snowball. Started coding at 13, first company at 15, team of 25 at Digitea, 3rd of 1,300 at HPE CodeWars.")


# ---------- footer: white strip ----------
def footer(t):
    fx = faces()
    left, right = "ANSH MAMGAIN · DELHI", "anshmamgain.com"
    fx["o"].width(left, 12, 2)
    rw = fx["o"].width(right, 12, 1)
    body = (
        framed(t, 2, 6, W - 10, 46, rx=12, sh=4)
        + f'<text x="22" y="35" font-family="AMo" font-size="12" letter-spacing="2" fill="{t["ink"]}">{esc(left)}</text>'
        + f'<text x="{W - 40 - rw:.1f}" y="35" font-family="AMo" font-size="12" letter-spacing="1" fill="{t["ink"]}">{esc(right)}</text>'
        + arrow(W - 34, 35, 8, t["ink"])
    )
    return svg(W, 60, body, fx, "Ansh Mamgain, Delhi. anshmamgain.com")


def main():
    ASSETS.mkdir(exist_ok=True)
    for name, t in THEMES.items():
        (ASSETS / f"banner-{name}.svg").write_text(banner(t))
        for i, (f, kind, title, sub) in enumerate(BUTTONS):
            (ASSETS / f"{f}-{name}.svg").write_text(button(t, kind, title, sub, i))
        for f, text in HEADERS:
            (ASSETS / f"{f}-{name}.svg").write_text(header(t, text))
        for i, c in enumerate(CARDS):
            (ASSETS / f"{c[0]}-{name}.svg").write_text(card(t, *c[1:], i))
        (ASSETS / f"proof-{name}.svg").write_text(proof(t))
        (ASSETS / f"footer-{name}.svg").write_text(footer(t))
    if MISSING:
        raise SystemExit(f"glyphs missing from the font: {sorted(MISSING)}")
    print("built", len(list(ASSETS.glob("*.svg"))), "svgs")


if __name__ == "__main__":
    main()
