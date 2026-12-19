#!/usr/bin/env python3
"""Stamp the shared chrome (topbar nav + footer tail) into every page.

Usage:  python tools/build_chrome.py [site-root]        (default: repo root)
        python tools/build_chrome.py --check            (report drift, write nothing)

The site deliberately has no build step for publishing: this script exists so the
eight-link nav and the footer CTA/disclaimer block have a single source of truth
instead of 19 hand-copied variants. Run it after adding or renaming a page.

What it rewrites:
  * <nav class="mainnav"> … </nav>   — canonical order, correct ../ prefix for
    pages inside models/, aria-current on the page's own nav item.
  * the footer tail (CTA, disclaimer, meta line) — inserted/refreshed in place,
    leaving each page's own <div class="sources"> block untouched.
"""
import os
import re
import sys

NAV = [
    ("history.html", "History"),
    ("models.html", "Models"),
    ("boards.html", "Boards"),
    ("manuals.html", "Manuals"),
    ("settings.html", "Settings"),
    ("faq.html", "FAQ"),
    ("maintenance.html", "Maintenance"),
    ("notes.html", "Notes"),
]

CTA = ('    <p class="footer-cta">Spotted a fix, a manual, a field note or a mistake? '
       '<a href="https://github.com/ConnectionProblem/angel-archive/issues">Open an issue or '
       'pull request</a> — contributions keep the archive honest.</p>')

DISCLAIMER = ('    <p>An unofficial, fan-maintained documentation project for the WDP / APS Angel '
              'paintball markers. Not affiliated with WDP Paintball Ltd, Angel Paintball Sports, or any '
              'successor company. Manuals remain the property of WDP/APS and their respective aftermarket '
              'manufacturers; the copies linked here were supplied by an archive contributor and are '
              'hosted as release assets on the project\'s GitHub repository.</p>')

META = ('    <p class="footer-meta">STATIC SITE · NO BUILD STEP · GITHUB PAGES READY · '
        'LAST RESEARCH PASS: DEC 2026</p>')


def collect(root):
    out = []
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in {".git", "tools", "node_modules"}]
        for name in sorted(files):
            if name.endswith(".html"):
                out.append(os.path.join(dirpath, name))
    return out


def nav_markup(page_name, prefix):
    lines = ['    <nav class="mainnav" aria-label="Main">']
    for href, label in NAV:
        current = ' aria-current="page"' if href == page_name else ""
        lines.append(f'      <a href="{prefix}{href}"{current}>{label}</a>')
    lines.append("    </nav>")
    return "\n".join(lines)


def stamp(html, page_name, prefix, root_absolute=False):
    # 1) nav
    p = "/angel-archive/" if root_absolute else prefix
    new_nav = nav_markup(page_name, p)
    html, n1 = re.subn(r'    <nav class="mainnav"[^>]*>.*?</nav>', new_nav, html,
                       count=1, flags=re.S)
    # 2) footer tail
    tail = "\n".join([CTA, DISCLAIMER, META])
    html, n2 = re.subn(
        r'    <p class="footer-cta">.*?</p>\n    <p>An unofficial.*?</p>\n'
        r'    <p class="footer-meta">.*?</p>',
        tail, html, count=1, flags=re.S)
    if n2 == 0:  # first stamp: insert before the closing </div></footer>
        html, n2 = re.subn(r'(</footer>)', tail + r"\n\1", html, count=1)
    return html, n1, n2


def main():
    check_only = "--check" in sys.argv
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    root = os.path.abspath(args[0] if args else os.path.join(os.path.dirname(__file__), ".."))
    changed = []
    for page in collect(root):
        rel = os.path.relpath(page, root)
        if rel == "404.html":
            prefix, root_absolute = "/angel-archive/", True
            name = ""
        else:
            in_models = os.path.dirname(rel) == "models"
            prefix, root_absolute = ("../", False) if in_models else ("", False)
            name = os.path.basename(rel)
        html = open(page, encoding="utf-8").read()
        stamped, n1, n2 = stamp(html, name, prefix, root_absolute)
        if stamped != html:
            changed.append(rel)
            if not check_only:
                open(page, "w", encoding="utf-8").write(stamped)
    if check_only:
        print("chrome drift in:", changed or "none")
        return 1 if changed else 0
    print(f"chrome stamped; pages changed: {len(changed)}")
    for rel in changed:
        print("  -", rel)
    return 0


if __name__ == "__main__":
    sys.exit(main())
