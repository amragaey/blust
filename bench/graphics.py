#!/usr/bin/env python3
"""Draws everything in docs/assets: logo, request pipeline, and charts from bench/results/runs.tsv."""
import csv, os, statistics as st

B = os.path.dirname(os.path.abspath(__file__))
OUT = f"{B}/../docs/assets"
FONT = "ui-sans-serif,system-ui,-apple-system,Segoe UI,Helvetica,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
THEMES = {
    "light": dict(ink="#0b0b0b", muted="#5f5e58", rest="#c9c7c0", red="#e11d48", hot="#fb7185", line="#0b0b0b"),
    "dark": dict(ink="#f5f5f4", muted="#a8a7a0", rest="#44443f", red="#fb3b63", hot="#ff8fa3", line="#f5f5f4"),
}
MOTION = ("<style>.g{transform-box:fill-box;transform-origin:left;animation:g .9s cubic-bezier(.2,.9,.2,1) both}"
          "@keyframes g{from{transform:scaleX(.8)}}"
          ".s{stroke-dasharray:40 14;animation:s 1.1s linear infinite}@keyframes s{to{stroke-dashoffset:-54}}"
          "@media (prefers-reduced-motion:reduce){.g,.s{animation:none}}</style>")

def svg(name, w, h, title, desc, body):
    for mode, c in THEMES.items():
        with open(f"{OUT}/{name}-{mode}.svg", "w") as f:
            f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
                    f'role="img" font-family="{FONT}"><title>{title}</title><desc>{desc}</desc>{MOTION}'
                    f'{body(c)}</svg>\n')

def text(x, y, s, size, fill, weight=400, anchor="start", font=None):
    extra = f' font-family="{font}"' if font else ""
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}"{extra}>{s}</text>')

def bar(x, y, w, h, fill, delay):
    r = min(5, w / 2)
    return (f'<path class="g" style="animation-delay:{delay:.2f}s" d="M{x} {y}h{w - r:.1f}a{r} {r} 0 0 1 {r} {r}'
            f'v{h - 2 * r}a{r} {r} 0 0 1-{r} {r}h-{w - r:.1f}z" fill="{fill}"/>')

# ---- logo: an outlined drop, a spark inside, speed lines behind ------------------------------
# "Blust" in Space Grotesk Bold (700), SIL Open Font License, as outlines: an SVG shown as an
# image cannot load a web font.
WORDMARK = ("M208.4 112V100.9H217.2V55.9H208.4V44.8H243Q249.1 44.8 253.7 46.9Q258.2 48.9 260.8 52.7Q263.3 56.5 263.3 61.8V62.8Q263.3 67.4 261.6 70.3Q259.9 73.2 257.5 74.8Q255.2 76.4 253.1 77.1V78.8Q255.2 79.4 257.7 80.9Q260.2 82.5 261.9 85.5Q263.7 88.5 263.7 93.3V94.2Q263.7 99.8 261.1 103.8Q258.5 107.8 254 109.9Q249.4 112 243.4 112ZM229.9 100.5H241.8Q246 100.5 248.5 98.5Q251 96.4 251 92.7V91.7Q251 88 248.5 86Q246 84 241.8 84H229.9ZM229.9 72.4H241.6Q245.6 72.4 248.1 70.4Q250.7 68.4 250.7 64.9V63.9Q250.7 60.3 248.2 58.3Q245.7 56.3 241.6 56.3H229.9ZM274.5 112V44.8H286.6V112ZM318.1 112.8Q312.6 112.8 308.4 110.2Q304.2 107.7 301.9 103.2Q299.6 98.7 299.6 92.8V64.4H311.7V91.8Q311.7 97.2 314.4 99.9Q317 102.6 321.9 102.6Q327.5 102.6 330.5 98.9Q333.6 95.2 333.6 88.6V64.4H345.7V112H333.8V105.8H332.1Q330.9 108.2 327.7 110.5Q324.6 112.8 318.1 112.8ZM378.9 113.3Q369.6 113.3 363.6 109.3Q357.7 105.3 356.4 97.8L367.6 94.9Q368.3 98.3 369.8 100.2Q371.4 102.1 373.8 102.9Q376.1 103.7 378.9 103.7Q383.1 103.7 385.2 102.3Q387.2 100.8 387.2 98.6Q387.2 96.4 385.2 95.2Q383.3 94 379.1 93.2L376.4 92.7Q371.4 91.7 367.3 90.1Q363.2 88.4 360.7 85.4Q358.2 82.4 358.2 77.7Q358.2 70.6 363.4 66.8Q368.5 63 377 63Q385 63 390.2 66.6Q395.5 70.1 397.2 75.9L385.9 79.4Q385.2 75.7 382.8 74.2Q380.4 72.6 377 72.6Q373.5 72.6 371.7 73.8Q369.9 75 369.9 77.2Q369.9 79.5 371.8 80.6Q373.7 81.7 377 82.2L379.7 82.7Q385.1 83.7 389.4 85.3Q393.8 86.8 396.3 89.8Q398.9 92.7 398.9 97.7Q398.9 105.2 393.5 109.3Q388 113.3 378.9 113.3ZM427.7 112Q423 112 420 109.1Q417.1 106.1 417.1 101.2V74.4H405.2V64.4H417.1V49.6H429.2V64.4H442.3V74.4H429.2V99.1Q429.2 102 431.9 102H441.1V112Z")

def logo(c):
    stroke = f'fill="none" stroke-linecap="round" stroke-linejoin="round"'
    return (
        f'<g {stroke} stroke="{c["line"]}" stroke-width="5">'
        f'<path class="s" d="M14 74H74"/><path class="s" style="animation-delay:-.4s" d="M34 96H80"/>'
        f'<path class="s" style="animation-delay:-.7s" d="M30 52H68"/></g>'
        f'<path {stroke} stroke="{c["red"]}" stroke-width="7" '
        f'd="M134 12C134 12 90 62 90 92a44 44 0 0 0 88 0C178 62 134 12 134 12Z"/>'
        f'<path fill="{c["red"]}" d="M143 52l-30 44h19l-9 34 33-48h-20z"/>'
        + f'<path fill="{c["ink"]}" d="{WORDMARK}"/>')

# ---- throughput ------------------------------------------------------------------------------
rows = list(csv.DictReader(open(f"{B}/results/runs.tsv"), delimiter="\t"))
BASELINES = {"Blood http (no framework)", "Node http (no framework)", "Go net/http"}
names = sorted({r["server"] for r in rows} - BASELINES)
lang = {r["server"]: r["lang"] for r in rows}

def med(server, key, route="json"):
    return st.median(float(r[key]) for r in rows if r["server"] == server and r["route"] == route)

def throughput(route, title, sub):
    data = sorted(((med(s, "rps", route), s) for s in names), reverse=True)
    top = data[0][0]

    def body(c):
        out = [text(0, 30, title, 24, c["ink"], 800), text(0, 54, sub, 14, c["muted"])]
        for i, (v, s) in enumerate(data):
            y, w, ours = 76 + i * 44, 520 * v / top, s == "Blust"
            out += [text(132, y + 20, s, 16, c["ink"], 800 if ours else 500, "end"),
                    text(132, y + 33, lang[s], 11, c["muted"], 400, "end"),
                    bar(148, y + 4, w, 30, c["red"] if ours else c["rest"], i * 0.08),
                    text(f"{148 + w + 12:.0f}", y + 25, f"{v / 1000:,.0f}k", 18 if ours else 15,
                         c["ink"] if ours else c["muted"], 800 if ours else 500, font=MONO)]
        return "".join(out)

    svg(f"throughput-{route}", 760, 76 + 44 * len(data), title,
        "; ".join(f"{s}: {v:,.0f} requests per second" for v, s in data), body)

throughput("json", "JSON requests per second", "one core · higher is better")
throughput("plaintext", "Plaintext requests per second", "one core · higher is better")

# ---- memory and startup, two small panels ----------------------------------------------------
def footprint(c):
    out = []
    for x0, title, key, unit, fmt in ((0, "Memory under load", "rss_mib", "MiB", "{:,.1f}"),
                                      (400, "Time to first response", "startup_ms", "ms", None)):
        data = sorted((med(s, key), s) for s in names)
        top = data[-1][0]
        out += [text(x0, 24, title, 18, c["ink"], 800), text(x0, 45, f"{unit} · lower is better", 13, c["muted"])]
        for i, (v, s) in enumerate(data):
            y, w, ours = 64 + i * 30, max(4, 190 * v / top), s == "Blust"
            out += [text(x0 + 66, y + 14, s, 13, c["ink"], 800 if ours else 500, "end"),
                    bar(x0 + 76, y, w, 18, c["red"] if ours else c["rest"], i * 0.06),
                    text(f"{x0 + 76 + w + 8:.0f}", y + 14, fmt.format(v) if fmt else f"{v:,.1f}" if v < 10 else f"{v:,.0f}", 12,
                         c["ink"] if ours else c["muted"], 800 if ours else 500, font=MONO)]
    return "".join(out)

svg("footprint", 760, 64 + 30 * len(names), "Memory and startup",
    "; ".join(f"{s}: {med(s, 'rss_mib'):.1f} MiB, {med(s, 'startup_ms'):.1f} ms" for s in names), footprint)

# ---- the request pipeline --------------------------------------------------------------------
def pipeline(c):
    out, steps = [], [("request", "bytes in"), ("router", "404 / 405"), ("use()", "middleware"),
                      ("handler", "your code"), ("response", "bytes out")]
    for i, (name, note) in enumerate(steps):
        x = 4 + i * 158
        edge = c["red"] if name == "handler" else c["line"]
        out += [f'<rect x="{x}" y="14" width="120" height="58" rx="14" fill="none" stroke="{edge}" stroke-width="2.5"/>',
                text(x + 60, 48, name, 16, c["ink"], 700, "middle", MONO),
                text(x + 60, 94, note, 12, c["muted"], 400, "middle")]
        if i < len(steps) - 1:
            out.append(f'<path class="s" d="M{x + 124} 43H{x + 154}" fill="none" stroke="{c["red"]}" '
                       'stroke-width="3" stroke-linecap="round"/>')
    return "".join(out)

os.makedirs(OUT, exist_ok=True)
svg("logo", 452, 150, "Blust", "An outlined drop of blood with a spark inside and speed lines behind", logo)
svg("pipeline", 760, 104, "How a request flows", "request, router, middleware, handler, response", pipeline)
