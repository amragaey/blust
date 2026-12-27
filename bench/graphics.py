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
# "blust" in Space Grotesk Bold (700), SIL Open Font License, as outlines: an SVG shown as an
# image cannot load a web font.
WORDMARK = ("M239.3 113.3Q232.9 113.3 229.4 111.1Q226 108.9 224.4 106.2H222.6V112H210.7V44.8H222.8V69.9H224.5Q225.6 68.1 227.4 66.6Q229.2 65.1 232.1 64Q235 63 239.3 63Q245.1 63 250 65.9Q254.9 68.7 257.9 74.2Q260.8 79.6 260.8 87.4V89Q260.8 96.7 257.9 102.2Q254.9 107.7 250 110.5Q245.1 113.3 239.3 113.3ZM235.7 102.8Q241.2 102.8 245 99.2Q248.7 95.6 248.7 88.7V87.7Q248.7 80.8 245 77.2Q241.3 73.6 235.7 73.6Q230.1 73.6 226.4 77.2Q222.6 80.8 222.6 87.7V88.7Q222.6 95.6 226.4 99.2Q230.1 102.8 235.7 102.8ZM272 112V44.8H284.1V112ZM315.6 112.8Q310.1 112.8 305.9 110.2Q301.7 107.7 299.4 103.2Q297.1 98.7 297.1 92.8V64.4H309.2V91.8Q309.2 97.2 311.9 99.9Q314.5 102.6 319.4 102.6Q325 102.6 328 98.9Q331.1 95.2 331.1 88.6V64.4H343.2V112H331.3V105.8H329.6Q328.4 108.2 325.2 110.5Q322.1 112.8 315.6 112.8ZM376.4 113.3Q367.1 113.3 361.2 109.3Q355.2 105.3 354 97.8L365.1 94.9Q365.8 98.3 367.3 100.2Q368.9 102.1 371.3 102.9Q373.6 103.7 376.4 103.7Q380.6 103.7 382.7 102.3Q384.7 100.8 384.7 98.6Q384.7 96.4 382.8 95.2Q380.8 94 376.6 93.2L373.9 92.7Q368.9 91.7 364.8 90.1Q360.7 88.4 358.2 85.4Q355.7 82.4 355.7 77.7Q355.7 70.6 360.9 66.8Q366 63 374.5 63Q382.5 63 387.7 66.6Q393 70.1 394.7 75.9L383.4 79.4Q382.7 75.7 380.3 74.2Q378 72.6 374.5 72.6Q371 72.6 369.2 73.8Q367.4 75 367.4 77.2Q367.4 79.5 369.3 80.6Q371.2 81.7 374.5 82.2L377.2 82.7Q382.6 83.7 386.9 85.3Q391.3 86.8 393.8 89.8Q396.4 92.7 396.4 97.7Q396.4 105.2 391 109.3Q385.5 113.3 376.4 113.3ZM425.2 112Q420.5 112 417.6 109.1Q414.6 106.1 414.6 101.2V74.4H402.7V64.4H414.6V49.6H426.7V64.4H439.8V74.4H426.7V99.1Q426.7 102 429.4 102H438.6V112Z")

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
                                      (400, "Time to first response", "startup_ms", "ms", "{:,.0f}")):
        data = sorted((med(s, key), s) for s in names)
        top = data[-1][0]
        out += [text(x0, 24, title, 18, c["ink"], 800), text(x0, 45, f"{unit} · lower is better", 13, c["muted"])]
        for i, (v, s) in enumerate(data):
            y, w, ours = 64 + i * 30, max(4, 190 * v / top), s == "Blust"
            out += [text(x0 + 66, y + 14, s, 13, c["ink"], 800 if ours else 500, "end"),
                    bar(x0 + 76, y, w, 18, c["red"] if ours else c["rest"], i * 0.06),
                    text(f"{x0 + 76 + w + 8:.0f}", y + 14, fmt.format(v), 12,
                         c["ink"] if ours else c["muted"], 800 if ours else 500, font=MONO)]
    return "".join(out)

svg("footprint", 760, 64 + 30 * len(names), "Memory and startup",
    "; ".join(f"{s}: {med(s, 'rss_mib'):.1f} MiB, {med(s, 'startup_ms'):.0f} ms" for s in names), footprint)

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
svg("logo", 452, 150, "blust", "An outlined drop of blood with a spark inside and speed lines behind", logo)
svg("pipeline", 760, 104, "How a request flows", "request, router, middleware, handler, response", pipeline)
