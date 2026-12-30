"""Builds the site's pages from the repository, so each fact has one source.

Guide text lives in pages/*.md; everything else comes from the README, docs/, the agent
guide, the examples and the /// comments in the source. Run: python3 -I generate.py
"""
import os
import pathlib
import re
import shutil

WEB = pathlib.Path(__file__).resolve().parent
ROOT = WEB.parent
OUT = WEB / "src/content/docs"
BASE = os.environ.get("SITE_BASE", "").rstrip("/")
REPO = "https://github.com/amragaey/blust"
SITE = os.environ.get("SITE_URL", "https://blust.dev")
# Links between repository files that have a page of their own.
PAGES = {
    "docs/cells.md": "cells/overview", "docs/writing-cells.md": "cells/write-a-cell", "docs/production.md": "production/deploy",
    "docs/limitations.md": "production/limitations", "template/AGENTS.md": "project/ai-agents", "docs/compare.md": "project/compare", "docs/events.md": "guide/events", "examples/https": "examples/https", "examples/events": "examples/events", "docs/faq.md": "project/faq",
    "CONTRIBUTING.md": "project/contributing", "SECURITY.md": "production/security",
    "examples/shell": "examples/shell", "examples/server": "examples/server",
    **{f"cells/{p.name}": f"cells/{p.name}" for p in (ROOT / "cells").iterdir()},
}


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def relink(text, source):
    """Repository-relative links become site pages or GitHub links."""
    def target(match):
        url, _, anchor = match.group(1).partition("#")
        path = os.path.normpath(os.path.join(os.path.dirname(source), url))
        if path in PAGES:
            return f"]({BASE}/{PAGES[path]}/{'#' + anchor if anchor else ''})"
        return f"]({REPO}/blob/main/{path}{'#' + anchor if anchor else ''})"

    text = re.sub(r"\]\((?!https?:|#|\{\{|/)([^)]+)\)", target, text)
    # README pictures follow the system theme; the site has its own theme switch.
    return re.sub(
        r'<picture>\s*<source[^>]*srcset="docs/assets/([^"]+)">\s*<img alt="([^"]*)" src="docs/assets/([^"]+)"[^>]*>\s*</picture>',
        lambda m: f'<img class="chart light:sl-hidden" alt="{m[2]}" src="{BASE}/assets/{m[1]}">\n'
                  f'<img class="chart dark:sl-hidden" alt="{m[2]}" src="{BASE}/assets/{m[3]}">',
        text)


def page(slug, title, body, description="", order=None, label=""):
    head = ["---", f'title: "{title}"']
    if description:
        head.append(f'description: "{description}"')
    if order is not None:
        head += ["sidebar:", f"  order: {order}"]
        if label:
            head.append(f"  label: {label}")
    path = OUT / f"{slug}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(head + ["---", "", body.strip(), ""]), encoding="utf-8")
    written.append((slug, title, body.strip()))


def section(path, heading):
    """The text under `heading`, up to the next heading of the same or a higher level."""
    lines, out, level, fence = read(path).split("\n"), [], 0, False
    for line in lines:
        fence ^= line.startswith("```")
        match = None if fence else re.match(r"(#+) (.*)", line)
        if match and level and len(match[1]) <= level:
            break
        if level:
            out.append(line)
        elif match and match[2].startswith(heading):
            level = len(match[1])
    assert level, f"no heading {heading!r} in {path}"
    return relink("\n".join(out), path)



def whole(path):
    """A Markdown file without its title line."""
    return relink(read(path).split("\n", 1)[1], path)


def region(path, name):
    match = re.search(rf"// region: {name}\n(.*?)// endregion", read(path), re.S)
    assert match, f"no region {name} in {path}"
    return f"```blood\n{match[1].rstrip()}\n```"


def code(path, lang="blood"):
    return f'```{lang} title="{path}"\n{read(path).rstrip()}\n```'


def bars():
    """The README's JSON results as an HTML list, readable at any width."""
    rows = re.findall(r"^\| \**(\w+)\** \| \w+ \|[^|]*\| \**([\d,]+)\** \|", section("README.md", "Benchmarks"), re.M)
    assert len(rows) == 7, rows
    rows = [(name, int(value.replace(",", ""))) for name, value in rows]
    top = max(value for _, value in rows)
    return '<ul class="bars">\n' + "\n".join(
        f'<li>{name}<span><i style="--v:{value / top:.3f}"></i>{value / 1000:.0f}k</span></li>' for name, value in rows) + "\n</ul>"


# ---------------------------------------------------------------- API reference
def items(path):
    """(name, signature, doc) for each public item of one source file."""
    lines, doc, i, out = read(path).split("\n"), [], 0, []
    while i < len(lines):
        line = lines[i]
        if line.startswith("///"):
            doc.append(line[3:].removeprefix(" "))
        elif match := re.match(r"pub (fn|struct|trait) ([A-Za-z_]+(?:\.[A-Za-z_]+)?)", line):
            signature = [line]
            if match[1] == "fn":
                while not signature[-1].rstrip().endswith("{"):
                    i += 1
                    signature.append(lines[i])
                signature[-1] = signature[-1].rstrip()[:-1].rstrip()
            elif not line.rstrip().endswith("}"):
                comments = []  # a field's comment is shown only if the field is public
                while lines[i] != "}":
                    i += 1
                    if lines[i].lstrip().startswith("///"):
                        comments.append(lines[i])
                        continue
                    if not lines[i].lstrip().startswith("priv "):
                        signature += comments + [lines[i]]
                    comments = []
            if match[1] == "struct" and signature[1:] == ["}"]:
                signature = [signature[0] + " /* private fields */ }"]
            out.append((match[2], "\n".join(signature), "\n".join(doc)))
            doc = []
        else:
            doc = []
        i += 1
    return out


def reference(paths):
    blocks = []
    for path in paths:
        for name, signature, doc in items(path):
            assert doc, f"{path}: {name} has no /// comment"
            blocks.append(f"## `{name}`\n\n```blood\n{signature}\n```\n\n{doc}\n\n"
                          f"[Source]({REPO}/blob/main/{path})")
    return "\n\n".join(blocks)


def module_doc(path):
    lines = []
    for line in read(path).split("\n"):
        if not line.startswith("///"):
            break
        lines.append(line[3:].removeprefix(" "))
    return "\n".join(lines)


# ---------------------------------------------------------------- build
shutil.rmtree(OUT, ignore_errors=True)
OUT.mkdir(parents=True)
written = []

# Hand-written pages: front matter is in the file; {{...}} pulls in real code.
for source in sorted((WEB / "pages").rglob("*.md*")):
    text = source.read_text(encoding="utf-8").replace("{{base}}", BASE)
    text = re.sub(r"\{\{region:([a-z]+)\}\}", lambda m: region("examples/guide/main.blood", m[1]), text)
    text = re.sub(r"\{\{test:([a-z]+)\}\}", lambda m: region("examples/guide/guide_tests.blood", m[1]), text)
    text = re.sub(r"\{\{section:([^#}]+)#([^}]+)\}\}", lambda m: section(m[1], m[2]), text)
    text = re.sub(r"\{\{file:([^}]+)\}\}", lambda m: code(m[1]), text).replace("{{bars}}", bars())
    target = OUT / source.relative_to(WEB / "pages")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")
    title = re.search(r"^title: (.*)$", text, re.M)[1].strip('"')
    written.append((str(target.relative_to(OUT).with_suffix("")), title, text.split("---", 2)[2].strip()))

# Cells: one page each, from the package's own comments and public items.
page("cells/overview", "Cells", whole("docs/cells.md"), "Optional packages you plug into the core.", 0, "Overview")
page("cells/write-a-cell", "Write a cell", whole("docs/writing-cells.md"), "Add your own cell to Blust.", 1)
for folder in sorted((ROOT / "cells").iterdir()):
    if not (folder / "package.blood").exists():
        continue
    name = folder.name
    sources = [str(p.relative_to(ROOT)) for p in sorted(folder.glob("*.blood"))
               if p.name != "package.blood" and not p.name.endswith("_tests.blood")]
    tag = re.search(r'tag: "(v[\d.]+)"', read("template/package.blood"))[1]
    install = (f'```blood title="package.blood, in deps"\nDep {{ name: "blust.{name}", source: .Git {{ url: "{REPO}.git", '
               f'tag: "{tag}", path: "cells/{name}" }}, caps: [.Clock, .Fs, .Net, .Process, .Random, .Scheduler] }}\n```')
    page(f"cells/{name}", f"blust.{name}",
         f"{module_doc(sources[0])}\n\n## Install\n\n{install}\n\nThen run `blood pkg lock`.\n\n"
         f"{reference(sources)}")

for slug, title, files in [
    ("app", "App", ["blust/app.blood", "blust/methods.blood", "blust/not_found.blood", "blust/docs.blood"]),
    ("router", "Router", ["blust/router.blood"]),
    ("request", "Request", ["blust/request.blood"]),
    ("response", "Response", ["blust/response.blood"]),
    ("serving", "Serving, layers and testing", ["blust/serve.blood", "blust/layer.blood"]),
]:
    page(f"reference/{slug}", title, reference(files), f"Public API: {title}.")

page("recipes/database", "Database and other I/O", section("template/AGENTS.md", "Databases, files, logging"))
page("recipes/small-things", "Small things you will need", section("template/AGENTS.md", "Small things you will need"))
page("recipes/rules", "Rules that are easy to break", section("template/AGENTS.md", "Rules that are easy to break"))

page("guide/events", "Server-sent events", whole("docs/events.md"), "Push live updates from Blust with the blust.sse cell.", 10)
page("production/deploy", "Deploying", whole("docs/production.md"), order=1)
page("production/docker", "Docker", "The starter template ships this Dockerfile.\n\n"
     + code("template/Dockerfile", "dockerfile"), order=2)
page("production/security", "Security", whole("SECURITY.md"), order=3)
page("production/limitations", "Known limits", whole("docs/limitations.md"), order=4)

page("examples/template", "Starter template", f"[On GitHub]({REPO}/tree/main/template).\n\n"
     + code("template/main.blood") + "\n\n" + code("template/main_tests.blood"), order=0)
for name in ["hello", "users", "greet", "server", "shell", "https", "events"]:
    files = [str(p.relative_to(ROOT)) for p in sorted((ROOT / "examples" / name).glob("*.blood"))
             if p.name != "package.blood" and not p.name.endswith("_tests.blood")]
    page(f"examples/{name}", name.capitalize(),
         f"[On GitHub]({REPO}/tree/main/examples/{name}).\n\n" + "\n\n".join(code(f) for f in files))

page("project/benchmarks", "Benchmarks", section("README.md", "Benchmarks"), order=1)
page("project/compare", "Compare: Express, Axum, FastAPI", whole("docs/compare.md"),
     "Blust vs Express, Axum and FastAPI: benchmarks and limits for a tiny web framework in Blood.", 0)
page("project/faq", "FAQ", whole("docs/faq.md"),
     "Fast web framework for Blood, REST APIs, OpenAPI, CORS and JWT: answers about Blust.", 6)
page("project/express", "Coming from Express", section("README.md", "Coming from Express"), order=2)
page("project/ai-agents", "Build with an AI agent", section("README.md", "Build with an AI agent")
     + f"\n\n## For tools\n\n- [llms.txt]({BASE}/llms.txt)\n- [llms-full.txt]({BASE}/llms-full.txt)\n\n"
     "## The agent guide\n\nThis ships with the starter template.\n\n" + whole("template/AGENTS.md"), order=3)
page("project/changelog", "Changelog", whole("CHANGELOG.md"), order=4)
page("project/contributing", "Contributing", whole("CONTRIBUTING.md"), order=5)

# Assets: charts and logo come from docs/assets, drawn by bench/graphics.py.
public, assets = WEB / "public", WEB / "src/assets"
(public / "assets").mkdir(parents=True, exist_ok=True)
assets.mkdir(parents=True, exist_ok=True)
for svg in (ROOT / "docs/assets").glob("*.svg"):
    shutil.copy(svg, public / "assets" / svg.name)
    if svg.name.startswith("logo-"):
        # The header logo is on every page: its lines settle instead of moving while you read.
        (assets / svg.name).write_text(svg.read_text(encoding="utf-8").replace("linear infinite", "linear 3"), encoding="utf-8")

(public / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}{BASE}/sitemap-index.xml\n", encoding="utf-8")
pages = [(s, t, b) for s, t, b in written if s != "index"]
(public / "llms.txt").write_text(
    "# Blust\n\n> A tiny, fast web framework for the Blood programming language (bloodlang), for REST and JSON APIs. "
    "A small core and pluggable cells. Pre-alpha.\n\n## Docs\n\n"
    + "".join(f"- [{t}]({SITE}{BASE}/{s}/)\n" for s, t, _ in pages), encoding="utf-8")
(public / "llms-full.txt").write_text("\n\n".join(f"# {t}\n\n{b}" for _, t, b in pages) + "\n", encoding="utf-8")
print(f"{len(written)} pages")
