# Surdrone landing page

A demand test for a drone roof and facade survey service in London: one landing page, an Airtable enquiry form, and paid search ads pointing at it. The business is not trading yet. The owner is Ulugbey (Aenigma Consulting).

Current state, Airtable IDs, open questions and the ordered list of next steps are in `HANDOVER.md`. Read it before starting a task, and update it in the same commit when a step is done or a decision changes.

## Commands

- Build: `python3 build/build.py` writes `docs/index.html`
- Is the build current? `python3 build/build.py --check`
- Check the page: `python3 build/check.py` (first: `pip install playwright` and `playwright install chromium`). Screenshots per section and a JSON report go to `.checks/`. It exits 1 on failure.
- Preview: `python3 -m http.server 8000 --directory docs`

## Layout

- `src/index.src.html`: the whole page (HTML, CSS and JS in one file) with `%%TOKENS%%` for the build
- `build/build.py`: brand settings (`BRAND`), font inlining, and the hero SVG (`figure()`)
- `build/check.py`: renders the page at desktop and phone sizes and tests the behaviour that matters
- `fonts/`: subsetted woff2 files, inlined as base64 at build time
- `docs/`: the published site, and nothing else. `docs/index.html` is generated.

## Workflow

1. Edit `src/index.src.html` or `build/build.py`. Never edit `docs/index.html` by hand.
2. Build, then run the check. Open the screenshots when layout or copy changed.
3. Commit the source and `docs/index.html` together.

Do not read `docs/index.html` into context: it is about 110 KB, mostly base64. Read the source instead.

## Rules

### Copy: say only what is true today
- No testimonials, client logos, survey counts, case studies or "trusted by" lines.
- No claim that the service holds CAA authorisation, insurance or any accreditation. The page may say that no flight goes ahead without them.
- "Reviewed by a civil engineer", never "chartered", unless the owner confirms it.
- Keep the pilot-programme framing: a new service taking enquiries.
- No prices, discounts or response times unless the owner supplies them.
- Keep the statement that a drone survey does not replace an EWS1 assessment, a fire risk appraisal of external walls or intrusive investigation.
- Every drawing or sample table stays labelled as illustrative.
- British English. Plain statements. No filler.

### Privacy
- The page sets no cookies and writes nothing to localStorage or sessionStorage. Keep it that way.
- Analytics must be cookieless. Do not add GA4, the Meta pixel, the LinkedIn tag, session replay or anything that needs a consent banner without the owner deciding to add that banner.
- The privacy notice must stay true: if what is collected, where it goes or how long it is kept changes, change the notice in the same commit.
- Never commit tokens or keys (Airtable, analytics, ad platforms). The Airtable form URL is public by design and is fine.

### Technical
- One self-contained HTML file: no external CSS, fonts, images or scripts. The only outside requests are the Airtable form frame and the optional analytics script.
- The attribution string and the Airtable formula fields are a contract. Its format is in `HANDOVER.md`. Change both sides together or not at all.
- `<meta name="robots" content="noindex">` is deliberate while this is an ad test.
- Everything must be visible with JavaScript off and with reduced motion on. Animation is an extra.
- Only `docs/` is published. Do not put notes, source or data there.

### Design
- Colours and fonts are the tokens at the top of the stylesheet. Use them; do not add new colours casually.
- `--pin` (red-orange) is for annotation pins only. `--blue` is for actions and the flight path.
- Light theme only. Sharp corners, hairline borders, mono labels: the page should read as a survey drawing.
- Check both widths after any layout change.

## Outside the repo

Inside the repo, keep working without asking. Anything outside it needs the owner's go-ahead first: hosting and GitHub settings, DNS, Airtable structure or sharing, ad accounts, sending messages, spending money. Say exactly what will change, then wait.
