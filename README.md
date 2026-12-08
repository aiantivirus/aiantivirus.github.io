# AI Antivirus — site

Source of the landing page of [AI Antivirus](https://github.com/aiantivirus/ai-antivirus).

- `build.py` generates `ru/index.html` and `en/index.html` from one template and two dictionaries: `python build.py`.
- `/` picks a language: the visitor's own choice (cookie) → browser language → country. On Cloudflare Pages this is
  `functions/index.js`; on static hosting `assets/root.js` does the same without the country step.
- No trackers, no third-party scripts, no forms.
