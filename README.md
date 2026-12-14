# Surdrone landing page

A one-page site for a demand test: drone roof and facade surveys in London. Visitors arrive from ads, read the page and send an enquiry through an embedded Airtable form. Each enquiry records which ad brought the visitor.

- `HANDOVER.md`: where the project stands, what is blocked, and what to do next
- `CLAUDE.md`: the rules for working in this repo

## Build

```
python3 build/build.py          # writes docs/index.html
python3 build/build.py --check  # is the committed build current?
```

Python 3.9 or later, standard library only.

## Check

```
pip install playwright
playwright install chromium
python3 build/check.py
```

Renders the page at desktop and phone sizes, tests the visitor-source string, the form address and the phone action bar, and saves a screenshot of every section to `.checks/`.

## Preview

```
python3 -m http.server 8000 --directory docs
```

Then open http://localhost:8000/

## Publish

Serve the `docs/` folder from any static host. There is no build step on the host. Hosting options and DNS records are in `HANDOVER.md`.

## Change the name or the settings

- Name, domain, tagline and logo mark: `BRAND` in `build/build.py`
- Legal entity, contact email, form address, analytics: `CONFIG` at the bottom of `src/index.src.html`

Rebuild after either. Never edit `docs/index.html` by hand.
