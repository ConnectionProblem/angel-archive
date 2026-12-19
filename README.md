# ANGEL//ARCHIVE

An unofficial, fan-maintained documentation site for the **WDP / APS Angel** line of
electropneumatic paintball markers (1997–2011, Birmingham, England).

Plain static HTML/CSS/JS — no build step, no dependencies. Works on GitHub Pages as-is.

## What's inside

| Path | Purpose |
|---|---|
| `index.html` | Home / landing page |
| `history.html` | Company + product timeline (WDP → APS) |
| `models.html` | Full model index with era grouping + comparison table + private-label & custom variants inline per generation (Eclipse, Adrenaline, Ripper, Cobra, Gat…) |
| `boards.html` | Board & electronics library: aftermarket boards/chips filed by generation |
| `notes.html` | Field notes: owner-contributed cross-model notes (grip-frame fitment first entry) |
| `images/` | Photo assets for field notes |
| `models/*.html` | One page per model family (V6, LED, LCD, IR3, Speed, A4, G7, A1, AR:K/SB) |
| `manuals.html` | Manual library — links to the 53 archive copies hosted as GitHub Release assets + community archives |
| `data/specs.json` | Single source for every pressure/timing figure rendered into settings + models |
| `tools/verify_site.py` | Site checks: links, anchors, nav, chrome, tables, headings, images, sitemap |
| `tools/build_chrome.py` | Stamps the shared nav + footer tail into every page |
| `tools/gen_search_index.py` | Rebuilds the search index from page content |
| `tools/gen_specs.py` | Renders the spec tables from `data/specs.json` |
| `.github/workflows/verify.yml` | CI: runs the checks and generated-file drift tests on push/PR |
| `404.html`, `robots.txt`, `sitemap.xml` | Not-found page, crawler policy, page index |
| `images/og-card.png` | Social card used by the OG/Twitter tags |
| `settings.html` | Settings & tuning guide (pressures, dwell, velocity, eyes, modes) |
| `faq.html` | Common questions, built from the manuals' fault-finding sections |
| `maintenance.html` | Maintenance guide summarized from the operator's manuals |
| `css/style.css` | Retro 90s theme |
| `js/search.js` + `js/search-index.js` | Client-side search (no server needed) |

## Publish on GitHub Pages

**Option A — website UI**

1. Create a new repository (e.g. `angel-archive`) on GitHub.
2. Push this folder:
   ```bash
   cd wdp-angel-docs
   git init
   git add -A
   git commit -m "Angel archive site"
   git branch -M main
   git remote add origin https://github.com/<you>/angel-archive.git
   git push -u origin main
   ```
3. Repo → **Settings → Pages** → *Source*: deploy from a branch → `main` / `/ (root)`.
4. The site appears at `https://<you>.github.io/angel-archive/`.

**Option B — GitHub CLI**

```bash
cd wdp-angel-docs
git init && git add -A && git commit -m "Angel archive site"
gh repo create angel-archive --public --source=. --push
gh api -X POST repos/<you>/angel-archive/pages -f source[ref]=main -f source[path]=/
```

## Preview locally

```bash
python -m http.server 8080
# open http://localhost:8080
```

## Contributing

Everything is hand-written HTML — edit a page, commit, push. After edits run:

```bash
python tools/verify_site.py .          # links, anchors, nav, chrome, tables, headings, sitemap
python tools/gen_search_index.py .     # refresh search bodies from page content
python tools/gen_specs.py              # re-render the spec tables from data/specs.json
python tools/build_chrome.py           # re-stamp nav + footer tail
```

Search entries are generated: curated `tags` survive regeneration, bodies come from
the pages. CI (`.github/workflows/verify.yml`) runs all four in `--check` mode and
fails on drift.

## Notes & disclaimers

- Unofficial fan project. Not affiliated with WDP Paintball Ltd, Angel Paintball
  Sports, or any successor company.
- Manufacturer manuals are the property of WDP/APS and their respective aftermarket
  manufacturers. The 53 archive copies live as **release assets** on the
  [manual-library release](https://github.com/ConnectionProblem/angel-archive/releases/tag/manual-library),
  keeping the repository itself small; they were supplied by an archive contributor.
- Numbers shown on `settings.html` and `models.html` are generated from
  `data/specs.json` — edit the JSON, then run `python tools/gen_specs.py`.
- Specs quoted on each page come from the original operator's manuals and period
  sources; page footers list sources. Figures marked “circa” are approximate.