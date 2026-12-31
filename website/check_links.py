"""Fails if a built page links to a page, anchor or file that does not exist."""
import html.parser
import os
import pathlib
import sys
import urllib.parse

DIST = pathlib.Path(__file__).resolve().parent / "dist"
BASE = os.environ.get("SITE_BASE", "").rstrip("/")


class Page(html.parser.HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.links, self.ids = [], set()
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        self.links += [attrs[key] for key in ("href", "src") if attrs.get(key)]


pages = {path: Page(path) for path in DIST.rglob("*.html")}
bad = set()
for path, page in pages.items():
    for link in page.links:
        url = urllib.parse.urlsplit(link)
        if url.scheme or url.netloc or (not url.path and not url.fragment):
            continue
        target = path
        if url.path:
            if not url.path.startswith(BASE + "/"):
                bad.add((str(path.relative_to(DIST)), link))
                continue
            target = DIST / urllib.parse.unquote(url.path[len(BASE) + 1:])
            if target.is_dir():
                target /= "index.html"
        anchor = urllib.parse.unquote(url.fragment)
        if not target.exists() or (anchor and anchor != "_top" and target in pages and anchor not in pages[target].ids):
            bad.add((str(path.relative_to(DIST)), link))
for source, link in sorted(bad)[:30]:
    print(f"broken: {link}  (on {source})")
print(f"{len(pages)} pages checked, {len(bad)} broken links")
sys.exit(1 if bad else 0)
