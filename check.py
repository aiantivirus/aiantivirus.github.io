"""Checks the generated site. Run after `python build.py`: python check.py (exit code 1 on any problem)."""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).parent
LANGS = ("ru", "en")
problems = []


def bad(msg):
    problems.append(msg)
    print("FAIL", msg)


class P(HTMLParser):
    def __init__(self):
        super().__init__()
        self.h1 = 0
        self.inline_scripts = 0
        self.links = []      # (tag, attr, value, attrs dict)
        self.lang_links = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "h1":
            self.h1 += 1
        if tag == "script" and "src" not in a:
            self.inline_scripts += 1
        for k in ("href", "src"):
            if k in a:
                self.links.append((tag, k, a[k], a))
        if tag == "a" and "data-lang" in a:
            self.lang_links.append(a)
        for k in a:
            if k.startswith("on"):
                bad(f"inline event handler {k} on <{tag}>")


def exists(href):
    path = href.split("#")[0].split("?")[0]
    if not path:
        return True
    f = ROOT / path.lstrip("/")
    if path.endswith("/"):
        f = f / "index.html"
    return f.is_file()


def pages(lang):
    base = ROOT / lang
    return {str(p.parent.relative_to(base).as_posix()).replace(".", "") for p in base.rglob("index.html")}


ru, en = pages("ru"), pages("en")
if ru != en:
    bad(f"page sets differ: ru-only {ru - en}, en-only {en - ru}")
print("pages per language:", sorted(p or "(home)" for p in ru))

files = [(lang, slug, ROOT / lang / slug / "index.html") for lang in LANGS for slug in sorted(ru | en)]
files.append((None, None, ROOT / "404.html"))
for lang, slug, f in files:
    name = f.relative_to(ROOT).as_posix()
    if not f.is_file():
        bad(f"{name}: missing")
        continue
    text = f.read_text(encoding="utf-8")
    p = P()
    p.feed(text)
    if p.h1 != 1:
        bad(f"{name}: {p.h1} h1 (need exactly 1)")
    if p.inline_scripts:
        bad(f"{name}: {p.inline_scripts} inline <script>")
    if "http://" in text:
        bad(f"{name}: contains http://")
    if not re.search(r'<html lang="(ru|en)"', text):
        bad(f"{name}: no lang on <html>")
    for tag, k, v, a in p.links:
        if v.startswith("/") and not v.startswith("//"):
            if not exists(v):
                bad(f"{name}: broken internal link {v}")
        elif v.startswith(("http://", "https://", "//")):
            loads = k == "src" or (tag == "link" and a.get("rel") in ("stylesheet", "icon", "preload"))
            if loads:
                bad(f"{name}: external resource {v}")
    if lang:
        want = f"/{lang}/" + (slug + "/" if slug else "")
        for a in p.lang_links:
            code = a["data-lang"]
            exp = f"/{code}/" + (slug + "/" if slug else "")
            if a.get("href") != exp:
                bad(f"{name}: language switch {code} -> {a.get('href')} (expected {exp})")
        if sorted(a["data-lang"] for a in p.lang_links) != ["en", "ru"]:
            bad(f"{name}: language switch must have ru and en")
        canon = re.search(r'rel="canonical" href="([^"]+)"', text)
        if not canon or not canon.group(1).endswith(want):
            bad(f"{name}: canonical mismatch")
        for h in ("ru", "en", "x-default"):
            if f'hreflang="{h}" href=' not in text:
                bad(f"{name}: missing hreflang {h}")
        for need in ('name="description"', 'property="og:title"', 'property="og:url"'):
            if need not in text:
                bad(f"{name}: missing {need}")

for loc in re.findall(r"<loc>https://[^/]+(/[^<]*)</loc>", (ROOT / "sitemap.xml").read_text(encoding="utf-8")):
    if not exists(loc):
        bad(f"sitemap.xml: {loc} does not exist")

print(f"checked {len(files)} files")
if problems:
    print(f"{len(problems)} problem(s)")
    sys.exit(1)
print("OK")
