#!/usr/bin/env python3
"""Regenerate js/search-index.js from the pages themselves.

Usage:  python tools/gen_search_index.py [site-root] [--check]

For every page (404 excluded) the script writes one entry:

    { t: <title>, u: <path>, tags: <existing tags, preserved>, b: <page text> }

* `tags` are hand-curated keywords; an existing entry's tags are carried over so
  curation survives regeneration. Unknown pages start with tags taken from their
  <title> and meta description.
* `b` (search body) is now derived from the page: meta description + headings +
  visible prose, so editing a page can never leave search stale again.

--check reports whether the file on disk is up to date (exit 1 if not).
"""
import html as htmllib
import os
import re
import sys

EXCLUDE_DIRS = {".git", "tools", "node_modules", "manuals"}
SKIP = {"404.html"}


def collect(root):
    pages = []
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
        for name in sorted(files):
            if name.endswith(".html"):
                rel = os.path.relpath(os.path.join(dirpath, name), root).replace(os.sep, "/")
                if rel not in SKIP:
                    pages.append(rel)
    return sorted(pages)


def text_of(html):
    """Visible text: drop script/style/nav/footer, strip tags, collapse space."""
    body = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html, flags=re.S | re.I)
    body = re.sub(r"<nav[^>]*>.*?</nav>", " ", body, flags=re.S | re.I)
    body = re.sub(r"<footer[^>]*>.*?</footer>", " ", body, flags=re.S | re.I)
    body = re.sub(r"<!--.*?-->", " ", body, flags=re.S)
    body = re.sub(r"<[^>]+>", " ", body)
    body = htmllib.unescape(body)
    return re.sub(r"\s+", " ", body).strip()


def meta(html, name):
    m = re.search(r'<meta name="%s" content="([^"]*)"' % name, html)
    return htmllib.unescape(m.group(1)) if m else ""


def existing_tags(index_path):
    tags = {}
    if os.path.exists(index_path):
        src = open(index_path, encoding="utf-8").read()
        for m in re.finditer(r'u:\s*"([^"]+)"[^}]*?tags:\s*"([^"]*)"', src, re.S):
            tags[m.group(1)] = m.group(2)
    return tags


def js_string(s, limit=None):
    s = s.replace("\\", "\\\\").replace('"', '\\"')
    s = re.sub(r"\s+", " ", s).strip()
    if limit and len(s) > limit:
        s = s[:limit].rsplit(" ", 1)[0] + "…"
    return s


def build(root):
    index_path = os.path.join(root, "js", "search-index.js")
    known = existing_tags(index_path)
    entries = []
    for rel in collect(root):
        html = open(os.path.join(root, rel), encoding="utf-8").read()
        title = re.search(r"<title>(.*?)</title>", html, re.S)
        title = htmllib.unescape(title.group(1)).strip() if title else rel
        desc = meta(html, "description")
        body = text_of(html)
        if desc and desc not in body:
            body = desc + " " + body
        tags = known.get(rel)
        if not tags:
            words = re.findall(r"[a-z0-9']+", (title + " " + desc).lower())
            tags = " ".join(dict.fromkeys(w for w in words if len(w) > 2))
        entries.append(
            "  {\n"
            f'    t: "{js_string(title)}",\n'
            f'    u: "{rel}",\n'
            f'    tags: "{js_string(tags)}",\n'
            f'    b: "{js_string(body, 2600)}"\n'
            "  }")
    return ("window.SEARCH_INDEX = [\n" + ",\n".join(entries) + "\n];\n")


def main():
    check = "--check" in sys.argv
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    root = os.path.abspath(args[0] if args else os.path.join(os.path.dirname(__file__), ".."))
    out = build(root)
    path = os.path.join(root, "js", "search-index.js")
    current = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
    if check:
        print("search index up to date" if out == current else "search index is stale — run gen_search_index.py")
        return 0 if out == current else 1
    open(path, "w", encoding="utf-8").write(out)
    n = out.count("u: ")
    print(f"search-index.js regenerated: {n} entries, {len(out)} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
