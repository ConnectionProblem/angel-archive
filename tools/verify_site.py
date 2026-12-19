#!/usr/bin/env python3
"""ANGEL//ARCHIVE static site verifier.

Usage:  python tools/verify_site.py [site-root]     (default: repo root)

Checks
  1. Internal href/src references resolve to files on disk.
  2. URL fragments (#anchor) resolve to an id= or name= in the target page.
  3. Topbar nav: every page carries each site nav label exactly once.
  4. Footer chrome identical everywhere: CTA block, disclaimer, meta line,
     sources heading, favicon, font links, canonical + OG tags.
  5. js/search-index.js: entries resolve, and every page has an entry.
  6. Table semantics: every <th> has scope, every <table> has a label.
  7. Heading order: exactly one h1 per page, no skipped levels.
  8. Images declare width/height (layout stability).
  9. sitemap.xml lists every published page (404 excluded).

Exit code 0 = clean, 1 = problems, 2 = usage/empty-site error. Stdlib only.
"""
import os
import re
import sys

EXCLUDE_DIRS = {".git", "tools", "node_modules"}
SKIP_SITEMAP = {"404.html"}


def collect_pages(root):
    pages = []
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
        for name in sorted(files):
            if name.endswith(".html"):
                pages.append(os.path.join(dirpath, name))
    return sorted(pages)


def read(path):
    return open(path, encoding="utf-8", errors="ignore").read()


def ids_in(html):
    return set(re.findall(r'(?:id|name)="([^"]+)"', html))


def check_refs(root, pages):
    problems, checked = [], 0
    id_cache = {}
    for page in pages:
        rel = os.path.relpath(page, root)
        html = read(page)
        for m in re.finditer(r'(?:href|src)="([^"]+)"', html):
            url = m.group(1)
            if url.startswith(("http", "data:", "mailto:", "javascript:")):
                continue
            raw = url.strip()
            path_part, _, frag = raw.partition("#")
            path_part = path_part.split("?")[0].strip()
            if not path_part and not frag:
                continue
            if path_part.startswith("/angel-archive/"):
                # site-root-absolute link (404 page): resolve against the repo root
                target = os.path.normpath(
                    os.path.join(root, path_part[len("/angel-archive/"):]))
            else:
                target = page if not path_part else os.path.normpath(
                    os.path.join(os.path.dirname(page), path_part))
            checked += 1
            if not os.path.exists(target):
                problems.append(f"{rel}: broken reference {url}")
                continue
            if frag and target.endswith(".html"):
                ids = id_cache.setdefault(target, ids_in(read(target)))
                if frag not in ids:
                    problems.append(f"{rel}: reference {url} — no id '{frag}' in "
                                    f"{os.path.relpath(target, root)}")
    return problems, checked


def nav_block(html):
    m = re.search(r'<nav class="mainnav"[^>]*>(.*?)</nav>', html, re.S)
    return m.group(1) if m else None


def check_nav(root, pages):
    problems, per_page = [], {}
    for page in pages:
        block = nav_block(read(page))
        if block:
            per_page[os.path.relpath(page, root)] = [
                a.group(1).strip() for a in re.finditer(r"<a[^>]*>([^<]+)</a>", block)]
    if not per_page:
        return problems
    all_labels = sorted({lab for labels in per_page.values() for lab in labels})
    for rel, labels in per_page.items():
        for lab in all_labels:
            if labels.count(lab) != 1:
                problems.append(f"{rel}: nav label {lab!r} appears {labels.count(lab)}x")
    # nav link order must match across pages
    orders = {tuple(v) for v in per_page.values()}
    if len(orders) > 1:
        problems.append(f"nav link order differs between pages: {sorted(orders)}")
    return problems


FOOTER_REQUIRED = [
    ('footer CTA', r'class="footer-cta"'),
    ('CTA issue link', r'github\.com/ConnectionProblem/angel-archive/issues'),
    ('disclaimer', r'An unofficial, fan-maintained documentation project'),
    ('meta line', r'class="footer-meta"'),
    ('sources heading', r'class="sources-title"'),
]


def check_chrome(root, pages):
    problems = []
    for page in pages:
        rel = os.path.relpath(page, root)
        html = read(page)
        if rel == "404.html":
            continue
        for name, pattern in FOOTER_REQUIRED:
            if not re.search(pattern, html):
                problems.append(f"{rel}: missing {name}")
        for name, pattern in (("favicon", r'rel="icon"'),
                              ("canonical", r'rel="canonical"'),
                              ("og:title", r'property="og:title"'),
                              ("twitter:card", r'name="twitter:card"'),
                              ("theme-color", r'name="theme-color"'),
                              ("fonts", r"fonts\.googleapis\.com")):
            if not re.search(pattern, html):
                problems.append(f"{rel}: missing {name}")
    return problems


def check_search_index(root, pages):
    idx = os.path.join(root, "js", "search-index.js")
    if not os.path.exists(idx):
        return ["js/search-index.js not found"]
    src = read(idx)
    entries = re.findall(r'u:\s*"([^"]+)"', src)
    problems = []
    if not entries:
        problems.append("search-index.js contains no u: entries")
    for u in entries:
        if not os.path.exists(os.path.join(root, u.replace("/", os.sep))):
            problems.append(f"search-index: entry {u} has no file")
    indexed = {u.strip("/") for u in entries}
    for page in pages:
        rel = os.path.relpath(page, root).replace(os.sep, "/")
        if rel in SKIP_SITEMAP:          # 404 is chrome, not a content page
            continue
        if rel not in indexed:
            problems.append(f"page {rel} has no search-index entry")
    return problems


def check_tables(root, pages):
    problems = []
    for page in pages:
        rel = os.path.relpath(page, root)
        html = read(page)
        for i, t in enumerate(re.findall(r"<table[^>]*>.*?</table>", html, re.S), 1):
            ths = re.findall(r"<th(?=[\s>])[^>]*>", t)
            if not re.match(r"<table[^>]*aria-label=", t):
                problems.append(f"{rel}: table {i} has no aria-label")
            for th in ths:
                if "scope=" not in th:
                    problems.append(f"{rel}: table {i} has a <th> without scope")
    return problems


def check_headings(root, pages):
    problems = []
    for page in pages:
        rel = os.path.relpath(page, root)
        html = read(page)
        levels = [int(h) for h in re.findall(r"<h([1-6])[ >]", html)]
        if not levels:
            continue
        if levels.count(1) != 1:
            problems.append(f"{rel}: {levels.count(1)} h1 headings (expected 1)")
        if levels[0] != 1:
            problems.append(f"{rel}: first heading is h{levels[0]}, expected h1")
        for prev, cur in zip(levels, levels[1:]):
            if cur - prev > 1:
                problems.append(f"{rel}: heading jump h{prev} -> h{cur}")
    return problems


def check_images(root, pages):
    problems = []
    for page in pages:
        rel = os.path.relpath(page, root)
        html = read(page)
        for img in re.findall(r"<img[^>]*>", html):
            if "width=" not in img or "height=" not in img:
                problems.append(f"{rel}: <img> without width/height: {img[:60]}…")
            if "alt=" not in img:
                problems.append(f"{rel}: <img> without alt: {img[:60]}…")
    return problems


def check_sitemap(root, pages):
    path = os.path.join(root, "sitemap.xml")
    if not os.path.exists(path):
        return ["sitemap.xml not found"]
    sm = read(path)
    problems = []
    for page in pages:
        rel = os.path.relpath(page, root).replace(os.sep, "/")
        if rel in SKIP_SITEMAP:
            continue
        if f"/{rel}<" not in sm and not (rel == "index.html" and sm.count("/</loc>") >= 1):
            problems.append(f"sitemap.xml missing {rel}")
    return problems


def main():
    root = os.path.abspath(sys.argv[1] if len(sys.argv) > 1
                           else os.path.join(os.path.dirname(__file__), ".."))
    pages = collect_pages(root)
    if not pages:
        print(f"no HTML pages under {root}")
        return 2
    problems, checked = check_refs(root, pages)
    for fn in (check_nav, check_chrome, check_search_index, check_tables,
               check_headings, check_images, check_sitemap):
        problems += fn(root, pages)
    print(f"pages: {len(pages)}  internal refs checked: {checked}")
    if problems:
        print(f"PROBLEMS ({len(problems)}):")
        for p in problems:
            print("  -", p)
        return 1
    print("clean: links, anchors, nav, chrome, search index, tables, "
          "headings, images and sitemap all pass")
    return 0


if __name__ == "__main__":
    sys.exit(main())
