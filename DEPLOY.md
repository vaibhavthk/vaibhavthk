# Deployment — Team Dexter profile

This repository powers three things at once:

1. **The GitHub profile README** — because the repo is named exactly
   `vaibhavthk/vaibhavthk` (your username), GitHub renders `README.md`
   on your profile page.
2. **The 3D portfolio site** — `site/` is a fully static Three.js
   experience, published with GitHub Pages.
3. **The daily evidence refresh** — a GitHub Action re-renders the
   contribution heatmap SVG + snapshot every night from your real
   public commit data.

---

## 1. Put this online (one-time, ~2 minutes)

```bash
# create the profile repo (name must equal your username, PUBLIC)
gh repo create vaibhavthk --public

# from inside this folder
git init
git add .
git commit -m "dexter: profile + 3D portfolio"
git remote add origin https://github.com/vaibhavthk/vaibhavthk.git
git branch -M main
git push -u origin main
```

If the repo already exists, just copy these files into it and force-push
or merge as you prefer.

## 2. Turn on the 3D site (GitHub Pages)

Settings → Pages →
- Source: **Deploy from a branch**
- Branch: **main**, folder **/ (root)** → Save

The site will live at:

```
https://vaibhavthk.github.io/vaibhavthk/
```

Everything in `site/` is self-contained (three.js is vendored, no
external fonts or CDNs), so it works offline-first and never breaks
from a third-party outage.

## 3. The daily evidence sweep

`.github/workflows/refresh-evidence.yml` runs at 05:30 UTC daily:

- `scripts/fetch-contributions.mjs` → rewrites `site/data/contributions.json`
- `scripts/build-blade-heatmap.mjs` → rewrites `assets/contribution-blade.svg`
- commits both if anything changed

Run it manually once after the first push (Actions → "Refresh evidence"
→ Run workflow) so the heatmap starts from your freshest data. The
committed snapshot already contains a working baseline.

## 4. Restyling everything

Every README graphic is code, not a picture:

```bash
python3 scripts/generate_assets.py     # 18 SVGs, one design system
node scripts/build-blade-heatmap.mjs   # animated heatmap (SMIL, no JS)
```

Palette, type, spacing live at the top of `scripts/generate_assets.py`
(`INK / BLOOD / TEAL / BONE / SERIF / MONO`). Change a hex, re-run,
commit — the whole profile re-skins in one pass. The site palette is in
`site/assets/css/tokens.css`.
