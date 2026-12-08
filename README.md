# AI Antivirus — site

Source of the website of [AI Antivirus](https://github.com/aiantivirus/ai-antivirus). A static site: no trackers,
no third-party scripts, fonts or images, no forms. The only cookie is `lang`, set when a visitor clicks the language switch.

## Build

```
python build.py    # generates every page, 404.html and sitemap.xml
python check.py    # checks the generated files; exit code 1 on any problem
```

Python 3 standard library only. The generated files are committed, so the host needs no build step.
`build.py` holds one shared layout (header, footer, language switch) and, for every page, one dictionary per language.
Russian and English are always generated together; the build stops if their structure differs.

## Pages

| Address | Content |
| --- | --- |
| `/` | Picks a language (see below). |
| `/ru/`, `/en/` | Home. |
| `/<lang>/download/` | How to get the program today; requirements, SHA-256 check, SmartScreen note. Shows a release if `releases/stable.json` exists. |
| `/<lang>/how-it-works/` | Three processes, the path of a finding, what the program does not do. |
| `/<lang>/privacy/` | Privacy: the website and the program. |
| `/404.html` | Bilingual "not found" page. |

To add a page: add its slug to `PAGE_ORDER` in `build.py`, its nav title to `C[lang]["nav"]`, and its texts for both languages.

`/` picks a language: the visitor's own choice (cookie) → browser language → country. On Cloudflare Pages this is
`functions/index.js` (it handles only `/`); on static hosting `assets/root.js` does the same without the country step.

## Publishing a release on the download page

Add `releases/stable.json`, run `python build.py` and `python check.py`, commit and push. Delete the file to go back to
the "no installer yet" state.

```json
{
  "version": "0.3.0",
  "published": "2027-01-15T10:00:00Z",
  "setup":  { "urls": ["https://github.com/.../Setup.exe"], "sha256": "<64 hex characters>", "size": 52428800 },
  "bundle": { "urls": ["https://github.com/.../bundle.zip"], "sha256": "<64 hex characters>", "size": 31457280 },
  "notes": { "ru": "Что нового", "en": "What is new" },
  "sig": "Signed by <publisher>"
}
```

- `version`, `published` (ISO date or date-time; only the date is shown) and `setup` are required.
- `setup.urls` and `bundle.urls`: non-empty lists of `https://` links. The first is "Download", the rest are "Mirror N".
- `sha256`: 64 hex characters. `size`: bytes (optional).
- `bundle`, `notes` (per language, falls back to `en`) and `sig` are optional. `sig` is shown as text next to the release;
  leave it out while the files are unsigned.
- The build fails on a missing required field, a non-`https` link or a malformed hash.

## Hosting

Cloudflare Pages (deployed on every push; `_headers` sets a strict Content-Security-Policy: no inline scripts) and a
GitHub Pages copy of the same repository.
