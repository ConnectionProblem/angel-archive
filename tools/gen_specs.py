#!/usr/bin/env python3
"""Single source for the marker pressure/timing figures.

data/specs.json holds every number that used to live twice — once in the
settings page's per-marker table and once in the models page's comparison table.

Usage:
    python tools/gen_specs.py --extract     # rebuild data/specs.json from the pages
    python tools/gen_specs.py               # render data/specs.json into the pages
    python tools/gen_specs.py --check       # report drift (exit 1 if stale)

The tables are rendered between markers:

    <!-- GEN:settings-table -->   …   <!-- /GEN:settings-table -->
    <!-- GEN:comparison-table --> …   <!-- /GEN:comparison-table -->

so hand edits inside those regions are overwritten; edit data/specs.json instead.
"""
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SPECS = os.path.join(ROOT, "data", "specs.json")
SETTINGS = os.path.join(ROOT, "settings.html")
MODELS = os.path.join(ROOT, "models.html")

MARK_SET = ("<!-- GEN:settings-table -->", "<!-- /GEN:settings-table -->")
MARK_CMP = ("<!-- GEN:comparison-table -->", "<!-- /GEN:comparison-table -->")


def read(p):
    return open(p, encoding="utf-8").read()


def write(p, s):
    open(p, "w", encoding="utf-8").write(s)


def cells(row_html):
    return [c.strip() for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row_html, re.S)]


def region(path, mark):
    """Return the text between a pair of GEN markers."""
    m = re.search(re.escape(mark[0]) + r"(.*?)" + re.escape(mark[1]), read(path), re.S)
    if not m:
        raise SystemExit(f"markers {mark} not found in {path}")
    return m.group(1)


# ---------------------------------------------------------------- extract
def extract():
    body = region(SETTINGS, MARK_SET)
    groups, current = [], None
    for row in re.findall(r"<tr.*?</tr>", body, re.S):
        if 'class="gen-row"' in row:
            label = re.sub(r"<[^>]+>", "", cells(row)[0]).strip()
            current = {"label": label, "rows": []}
            groups.append(current)
            continue
        c = cells(row)
        if current is None or len(c) < 5:
            continue
        current["rows"].append({
            "name": c[0], "hpr": c[1], "lpr": c[2], "dwell": c[3], "notes": c[4]})

    cmp_body = region(MODELS, MARK_CMP)
    comparison = []
    for row in re.findall(r"<tr.*?</tr>", cmp_body, re.S):
        c = cells(row)
        if len(c) < 8:
            continue
        comparison.append({
            "gen": c[0], "model": c[1], "year": c[2], "display": c[3],
            "antichop": c[4], "power": c[5], "input": c[6], "dwell": c[7]})

    data = {"_note": "Single source for the pressure/timing figures on settings.html "
                     "and models.html. Edit here, then run tools/gen_specs.py.",
            "settings_groups": groups, "comparison": comparison}
    write(SPECS, json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    print(f"extracted {len(groups)} settings groups, {len(comparison)} comparison rows")


# ---------------------------------------------------------------- render
def render_settings(data):
    out = []
    for g in data["settings_groups"]:
        out.append(f'          <tr class="gen-row"><th scope="rowgroup" colspan="5">{g["label"]}</th></tr>')
        for r in g["rows"]:
            out.append(
                "          <tr>"
                f'<td>{r["name"]}</td>'
                f'<td class="num">{r["hpr"]}</td>'
                f'<td>{r["lpr"]}</td>'
                f'<td>{r["dwell"]}</td>'
                f'<td>{r["notes"]}</td>'
                "</tr>")
    return "\n".join(out)


def render_comparison(data):
    out = []
    for r in data["comparison"]:
        def num(key):
            v = r[key]
            return f'<td class="num">{v}</td>' if re.match(r"^[\d~]", v) else f"<td>{v}</td>"
        out.append(
            "          <tr>"
            f'<td class="num">{r["gen"]}</td>'
            f'<td>{r["model"]}</td>'
            f'{num("year")}'
            f'<td>{r["display"]}</td>'
            f'<td>{r["antichop"]}</td>'
            f'<td>{r["power"]}</td>'
            f'{num("input")}'
            f'{num("dwell")}'
            "</tr>")
    return "\n".join(out)


def replace_region(html, mark, body):
    start, end = mark
    pattern = re.compile(re.escape(start) + r".*?" + re.escape(end), re.S)
    if not pattern.search(html):
        raise SystemExit(f"markers {mark} not found")
    return pattern.sub(f"{start}\n{body}\n          {end}", html, count=1)


def render(data):
    changed = []
    for path, mark, body in ((SETTINGS, MARK_SET, render_settings(data)),
                             (MODELS, MARK_CMP, render_comparison(data))):
        html = read(path)
        new = replace_region(html, mark, body)
        if new != html:
            write(path, new)
            changed.append(os.path.basename(path))
    return changed


def main():
    if "--extract" in sys.argv:
        extract()
        return 0
    data = json.loads(read(SPECS))
    if "--check" in sys.argv:
        before = {p: read(p) for p in (SETTINGS, MODELS)}
        render(data)
        drift = [p for p, s in before.items() if read(p) != s]
        for p, s in before.items():
            write(p, s)          # restore
        print("spec tables up to date" if not drift
              else "spec tables stale — run tools/gen_specs.py")
        return 1 if drift else 0
    changed = render(data)
    print(f"spec tables rendered from data/specs.json; pages changed: {changed or 'none'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
