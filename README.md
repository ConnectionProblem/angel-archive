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
| `manuals.html` | Manual library (archive copies hosted in `manuals/`) + community archives |
| `manuals/` | WDP/APS operator's manuals + G7 Fly insert, supplied by an archive contributor |
| `manuals/boards/` | Aftermarket board, chip & programming manuals (Predator, Virtue, Musashi/Tadao, MOJO, Hyperdrive, Lucky Ace) |
| `manuals/service/` | Troubleshooting & service docs (A1 leak diagnosis, lube card, air flow, LED FAQ, battery build, step-by-step, gas paths) |
| `manuals/aftermarket/` | Aftermarket parts docs (Evolve valves, Eclipse blade frame, A.I.R. regulator, cheek template) |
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

Everything is hand-written HTML — edit a page, commit, push. To add a page to search,
append an entry to `js/search-index.js` (`t` = title, `u` = URL relative to site root,
`tags` = keywords, `b` = searchable body text).

## Notes & disclaimers

- Unofficial fan project. Not affiliated with WDP Paintball Ltd, Angel Paintball
  Sports, or any successor company.
- Manufacturer manuals are the property of WDP/APS; the copies in `manuals/` were
  supplied by an archive contributor for preservation and remain their property.
- Specs quoted on each page come from the original operator's manuals and period
  sources; page footers list sources. Figures marked “circa” are approximate.