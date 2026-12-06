#!/usr/bin/env python3
"""Build the animated SVGs for github.com/Anshmamgain.

Look: the a90-style site. White page, near-black ink, Inter, Obel Mono for numbers.
Every SVG comes in a light and a dark copy; README.md picks one with <picture>.
Fonts are subset and embedded, so the SVGs render the same for every viewer.

Run:  python3 scripts/build.py
No network, no tokens: every number is a fixed proof point.
"""
import base64, io
from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.subset import Subsetter, Options
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
FONTS = ROOT / "scripts" / "fonts"
# ---------- copy (brand v3, proof only: swap here) ----------
LINE = "Ansh Mamgain"
SUB = [
    [("19, coding since 13. Exited ", 0), ("Digitea", 1), (" at $250K ARR, built ", 0), ("Snowball", 1)],
    [("to 50M impressions and now building ", 0), ("phos.engineering", 1), (".", 0)],
]
TAGS = [
    ("DO", ["Strategy", "Product", "GTM"]),
    ("BUILD", ["Python", "TypeScript", "Next.js", "Node.js", "AWS Lambda", "Claude Code", "WebRTC", "ESP32"]),
    ("GROW", ["Meta Ads", "Cold email", "AI content", "Instagram", "LinkedIn"]),
]
# proof strip: (label, prefix, number, suffix, caption). number=None means a word, not a count.
PROOF = [
    ("DIGITEA", "$", 250, "K", "ARR, bootstrapped, then exited"),
    ("SNOWBALL", "", 50, "M", "impressions built"),
    ("PHOSLABS", "Now", None, "", "bespoke AI studio"),
]

THEMES = {
    "light": {"ink": "#0a0a0a", "mute": "#787878", "soft": "#585858", "line": "#d9d9d9", "pill": "#f4f4f4"},
    "dark": {"ink": "#e6edf3", "mute": "#8b949e", "soft": "#b1bac4", "line": "#30363d", "pill": "#161b22"},
}
W = 840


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

    def width(self, text, size):
        self.used.update(text)
        total = 0
        for ch in text:
            g = self.cmap.get(ord(ch))
            total += self.hmtx[g][0] if g else self.upm * 0.5
        return total * size / self.upm

    def css(self):
        opts = Options()
        opts.flavor = "woff2"
        opts.layout_features = ["kern", "liga", "tnum"]
        sub = Subsetter(opts)
        sub.populate(text="".join(sorted(self.used)) + " ")
        f = TTFont()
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


INTER = FONTS / "inter.woff2"
OBEL = FONTS / "obel-mono.woff2"


def faces():
    return {
        "h": Face(INTER, "AMh", {"wght": 620, "opsz": 32}),
        "b": Face(INTER, "AMb", {"wght": 400, "opsz": 14}),
        "m": Face(INTER, "AMm", {"wght": 520, "opsz": 14}),
        "o": Face(OBEL, "AMo"),
    }


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def svg(w, h, body, fx, title):
    styles = "".join(f.css() for f in fx.values() if f.used)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{esc(title)}"><title>{esc(title)}</title>'
        f"<style>{styles}</style>{body}</svg>\n"
    )


# ---------- hero: the line types itself, the sentence settles in ----------
def hero(t):
    fx = faces()
    size, x0, y0 = 50, 0, 70
    widths, acc = [], 0.0
    for ch in LINE:
        acc += fx["h"].width(ch, size) - 1  # letter-spacing -1
        widths.append(round(acc, 1))
    per = 0.07  # seconds per character
    start = 0.35
    n = len(LINE)
    vals = ";".join(["0"] + [str(w) for w in widths])
    keys = ";".join(f"{i / n:.4f}" for i in range(n + 1))
    dur = per * n
    caret_vals = ";".join(str(round(x0 + v + 5, 1)) for v in [0] + widths)
    body = []
    body.append(
        f'<defs><clipPath id="type"><rect x="{x0}" y="0" width="0" height="100">'
        f'<animate attributeName="width" values="{vals}" keyTimes="{keys}" calcMode="discrete" '
        f'begin="{start}s" dur="{dur:.2f}s" fill="freeze"/></rect></clipPath></defs>'
    )
    body.append(
        f'<text x="{x0}" y="{y0}" clip-path="url(#type)" font-family="AMh" font-size="{size}" '
        f'fill="{t["ink"]}" letter-spacing="-1" style="font-kerning:none;font-feature-settings:&quot;kern&quot; 0">{esc(LINE)}</text>'
    )
    # caret: walks with the typing, then blinks forever
    body.append(
        f'<rect x="{x0 + 4}" y="{y0 - 40}" width="4" height="48" fill="{t["ink"]}">'
        f'<animate attributeName="x" values="{caret_vals}" keyTimes="{keys}" calcMode="discrete" '
        f'begin="{start}s" dur="{dur:.2f}s" fill="freeze"/>'
        f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1.05s" '
        f'begin="{start + dur:.2f}s" repeatCount="indefinite"/></rect>'
    )
    # the sentence: two lines, names in ink, rest in grey, each line rises in
    bsize = 23
    t0 = start + dur + 0.15
    for i, parts in enumerate(SUB):
        y = 128 + i * 34
        spans = []
        for txt, strong in parts:
            face = fx["m"] if strong else fx["b"]
            face.width(txt, bsize)
            fam = face.family
            col = t["ink"] if strong else t["mute"]
            spans.append(f'<tspan font-family="{fam}" fill="{col}">{esc(txt)}</tspan>')
        b = t0 + i * 0.14
        body.append(
            f'<g opacity="0" transform="translate(0 8)">'
            f'<animate attributeName="opacity" from="0" to="1" begin="{b:.2f}s" dur="0.5s" fill="freeze"/>'
            f'<animateTransform attributeName="transform" type="translate" from="0 8" to="0 0" '
            f'begin="{b:.2f}s" dur="0.5s" fill="freeze" calcMode="spline" keySplines="0.2 0.8 0.2 1" keyTimes="0;1"/>'
            f'<text x="{x0}" y="{y}" font-size="{bsize}">{"".join(spans)}</text></g>'
        )
    return svg(W, 190, "".join(body), fx, f"{LINE}. 19, coding since 13. Exited Digitea at $250K ARR, built Snowball to 50M impressions and now building phos.engineering.")


# ---------- tags: monochrome pills, dealt in one by one ----------
def tags(t):
    fx = faces()
    body, y, k = [], 6, 0
    label_w = 92
    for label, items in TAGS:
        fx["o"].width(label, 15)
        body.append(
            f'<text x="0" y="{y + 25}" font-family="AMo" font-size="15" fill="{t["mute"]}" letter-spacing="1">{label}</text>'
        )
        x = label_w
        for it in items:
            tw = fx["m"].width(it, 16)
            pw = tw + 28
            if x + pw > W:
                y += 46
                x = label_w
            b = 0.15 + k * 0.05
            body.append(
                f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{b:.2f}s" dur="0.35s" fill="freeze"/>'
                f'<rect x="{x}" y="{y}" width="{pw:.1f}" height="36" rx="18" fill="{t["pill"]}" stroke="{t["line"]}"/>'
                f'<text x="{x + 14}" y="{y + 24}" font-family="AMm" font-size="16" fill="{t["ink"]}">{esc(it)}</text></g>'
            )
            x += pw + 10
            k += 1
        y += 50
    return svg(W, y, "".join(body), fx, "Strategy, product and GTM. Python, TypeScript, Next.js, Node.js, AWS Lambda, Claude Code, WebRTC, ESP32. Meta Ads, cold email, AI content.")


# ---------- proof strip: numbers count up, the hairline draws, "Now" stays live ----------
def ease_counts(n, frames=14):
    out = []
    for i in range(1, frames + 1):
        t = i / frames
        v = round(n * (1 - (1 - t) ** 3))
        if not out or v != out[-1]:
            out.append(v)
    out[-1] = n
    return out


def strip(t):
    fx = faces()
    body = []
    col = 280
    for i, (label, pre, num, suf, cap) in enumerate(PROOF):
        x = i * col
        b0 = 1.45 + i * 0.3
        fx["o"].width(label, 13)
        fx["b"].width(cap, 17)
        # label
        body.append(
            f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{b0:.2f}s" dur="0.4s" fill="freeze"/>'
            f'<text x="{x}" y="16" font-family="AMo" font-size="13" fill="{t["mute"]}" letter-spacing="1.5">{label}</text></g>'
        )
        # big number: count-up frames, or a word with a live dot
        if num is None:
            fx["o"].width(pre, 44)
            wpre = fx["o"].width(pre, 44)
            body.append(
                f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{b0 + 0.1:.2f}s" dur="0.5s" fill="freeze"/>'
                f'<text x="{x}" y="66" font-family="AMo" font-size="44" fill="{t["ink"]}">{esc(pre)}</text></g>'
            )
            cx, cy = x + wpre + 16, 52
            bd = b0 + 0.6
            body.append(
                f'<circle cx="{cx:.1f}" cy="{cy}" r="5" fill="{t["ink"]}" opacity="0">'
                f'<animate attributeName="opacity" from="0" to="1" begin="{bd:.2f}s" dur="0.3s" fill="freeze"/></circle>'
                f'<circle cx="{cx:.1f}" cy="{cy}" r="5" fill="none" stroke="{t["ink"]}" opacity="0">'
                f'<animate attributeName="r" values="5;15" begin="{bd + 0.2:.2f}s" dur="1.8s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="0.7;0" begin="{bd + 0.2:.2f}s" dur="1.8s" repeatCount="indefinite"/></circle>'
            )
        else:
            vals = ease_counts(num)
            step = 0.9 / len(vals)
            for k, v in enumerate(vals):
                txt = f"{pre}{v}{suf}"
                fx["o"].width(txt, 44)
                on = b0 + 0.1 + k * step
                sets = f'<set attributeName="opacity" to="1" begin="{on:.3f}s"/>'
                if k < len(vals) - 1:
                    sets += f'<set attributeName="opacity" to="0" begin="{on + step:.3f}s"/>'
                body.append(
                    f'<text x="{x}" y="66" font-family="AMo" font-size="44" fill="{t["ink"]}" opacity="0">{sets}{esc(txt)}</text>'
                )
        # caption
        body.append(
            f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{b0 + 0.5:.2f}s" dur="0.5s" fill="freeze"/>'
            f'<text x="{x}" y="96" font-family="AMb" font-size="17" fill="{t["mute"]}">{esc(cap)}</text></g>'
        )
    # hairline under the strip, drawn left to right
    body.append(
        f'<line x1="0" y1="122" x2="{W}" y2="122" stroke="{t["line"]}" stroke-dasharray="{W}" stroke-dashoffset="{W}">'
        f'<animate attributeName="stroke-dashoffset" from="{W}" to="0" begin="1.35s" dur="1.6s" fill="freeze" '
        f'calcMode="spline" keySplines="0.3 0 0.2 1" keyTimes="0;1"/></line>'
    )
    return svg(W, 128, "".join(body), fx, "Digitea: $250K ARR, bootstrapped, then exited. Snowball: 50M impressions built. Phoslabs: building now, a bespoke AI studio.")


def main():
    for name, t in THEMES.items():
        (ASSETS / f"hero-{name}.svg").write_text(hero(t))
        (ASSETS / f"proof-{name}.svg").write_text(strip(t))
        (ASSETS / f"tags-{name}.svg").write_text(tags(t))
    print("built", sorted(p.name for p in ASSETS.glob("*.svg")))


if __name__ == "__main__":
    main()
