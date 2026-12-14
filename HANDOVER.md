# Surdrone: handover from the planning chat

Written on 15 December 2026 by Claude, in the claude.ai chat where this project started, for whoever continues it in Claude Code. Standing rules are in `CLAUDE.md`. This file is the state of play: keep it current.

## 1. What this is

Ulugbey (Aenigma Consulting, UK) is testing whether online ads can generate enquiries for drone roof and facade surveys of buildings in London, before committing to the business. He has civil engineer friends who would review survey imagery. Nothing is trading yet: no drone operation, no CAA authorisation, no insurance, no company for this venture.

The test has three parts:

1. A landing page (this repo) that explains the service honestly as a pilot programme.
2. An Airtable form that captures enquiries, with the ad source attached to each one.
3. A small paid-search campaign pointing at the page.

Success is judged on qualified enquiries per pound spent (section 10).

## 2. State at a glance

| Item | State |
| --- | --- |
| Landing page | Built. Renders cleanly at desktop and phone widths. |
| Brand | Surdrone, chosen by the owner on 15 Dec 2026 (section 13). |
| Domain | `surdrone.co.uk`: owner intends to register it at Squarespace Domains. Not confirmed as registered. |
| Airtable base, tables, form | Built and published. A test submission landed and parsed correctly. |
| Form access | **Blocked.** A signed-out visitor is asked to sign in to Airtable. Only the owner can change this. |
| Embedded form with hidden reference | **Not verified**, because of the line above. |
| Legal entity, contact email | **Missing.** The page shows a yellow setup bar until both are set in `CONFIG`. |
| Hosting | Not done. The repo is private, which limits GitHub Pages (section 9). |
| Analytics | Not configured. A slot exists for a cookieless script. |
| Ads | Not started. Plan in section 10. |

## 3. Repo map

```
CLAUDE.md             standing rules (loaded every session)
HANDOVER.md           this file
README.md             two-minute orientation
src/index.src.html    the page: HTML, CSS and JS in one file, with %%TOKENS%%
build/build.py        BRAND settings, font inlining, hero SVG; writes docs/index.html
build/check.py        renders and tests the page; writes .checks/
fonts/                six subsetted woff2 files, licences, and how they were made
docs/index.html       GENERATED. The published page.
docs/.nojekyll        tells GitHub Pages to serve the folder as it is
.gitignore
```

`docs/` is the publish folder (the GitHub Pages convention), not documentation. It holds the committed build so any static host can serve it with no build step.

## 4. How the page works

**Build.** `build/build.py` reads `src/index.src.html`, replaces the tokens (`%%BRAND%%`, `%%TAGLINE%%`, `%%TAGLINE_LC%%`, `%%BRAND_NOTE%%`, `%%DOMAIN%%`, `%%MARK%%`, `%%FAVICON%%`, `%%FONT_*%%`), replaces `<!--FIGURE-->` with the hero SVG from `figure()`, and writes `docs/index.html`. The build is deterministic.

**Two places hold settings.**
- `BRAND` in `build/build.py`: name, domain, tagline, footer note, header mark, favicon.
- `CONFIG` at the bottom of `src/index.src.html`: legal entity, company line, contact email, retention period, form URL, form height, page variant, analytics.

**Sections, top to bottom:** setup bar (only while `CONFIG` is incomplete), header, hero with the drawing sheet, `#scope` (what we survey), `#process` (four steps), `#report` (sample defect schedule and the limits box), `.pilot` band, `#enquire` (the form), `#questions` (eight FAQs), `#privacy`, footer, and a sticky action bar on phones (`#dock`).

**Setup bar.** If `CONFIG.legalEntity` or `CONFIG.contactEmail` is empty, a yellow bar at the top says so and the placeholders in the privacy notice and footer are highlighted. It is a deliberate guard against sending ad traffic to an unfinished page.

**Attribution.** On load the page builds one string from the URL and referrer and passes it to the form. Nothing is stored in the browser.

```
src=<source>;med=<medium>;camp=<campaign>;term=<keyword>;content=<ad>;cid=<click id>;lp=<variant>;dev=<mobile|desktop>
```

- Only keys with a value are included, in that order, separated by `;`.
- `src`: `utm_source`, else inferred from a click ID (`gclid`, `gbraid`, `wbraid` → google; `msclkid` → microsoft; `fbclid` → meta; `li_fat_id` → linkedin; `ttclid` → tiktok), else the referrer's host, else `direct`.
- `med`: `utm_medium`, else `cpc` when a click ID is present, else empty when `utm_source` was given, else `referral` or `none`.
- `cid`: kept for Google and Microsoft only, prefixed `g:`, `gb:`, `wb:` or `ms:`.
- `lp`: the `?v=` parameter, else `CONFIG.variant`. `dev`: `mobile` at 760px wide or less.
- Values have `;` and line breaks replaced by `,` and are cut at 90 characters (200 for `cid`).

The string goes to Airtable as `?prefill_Reference=<encoded>&hide_Reference=true`. `Reference` is the Airtable **field name**. Three formula fields split it (section 5). `window.__lp` exposes the string and both form URLs for testing.

**Form.** As the top-level page it embeds `https://airtable.com/embed/<base>/<page>/form?...` in an iframe, with a "Form not showing? Open it in a new tab" link underneath. When the page is itself inside a frame (previews), or a content security policy blocks the frame, it shows an "Open the enquiry form" button instead. `CONFIG.formHeight` is `0` for both sizes, meaning the frame fits the screen (`clamp(620px, 86vh, 1500px)`) and scrolls inside; set pixel heights once the real form has been measured.

**Analytics slot.** `CONFIG.analytics.cloudflareToken` loads Cloudflare Web Analytics. `scriptSrc` plus `scriptAttrs` loads any other cookieless script. `track()` sends "CTA click", "Form in view" and "Form opened" to Plausible or Umami if either is present.

**Motion.** The hero drawing animates once with SMIL when it scrolls into view: the flown path draws, the drone follows it, pins pop as it passes. With reduced motion, or without JavaScript, the finished state shows. Hero text fades up with CSS only when motion is allowed.

## 5. Airtable

Workspace "Aenigma" (`wsp7gwvFOZq6mDYgR`), base **Drone building surveys – demand test** (`appsHuDtzMaLWnl0h`). Everything in it was created for this project.

**Form** "Request a pilot survey quote" (page `pagIZRjfeGM1BC3YQ`), published:
- Form: https://airtable.com/appsHuDtzMaLWnl0h/pagIZRjfeGM1BC3YQ/form
- Share settings: https://airtable.com/appsHuDtzMaLWnl0h/pagIZRjfeGM1BC3YQ/form?share=show
- Editor: https://airtable.com/appsHuDtzMaLWnl0h/pagIZRjfeGM1BC3YQ/edit

Questions, in order: What do you need surveyed? · What kind of building is it? (required) · How tall is it? · Building postcode · When do you need it? · then under "Where should we send the quote?": Your name (required) · Work email (required) · Company or organisation · Your role (required) · Phone (optional) · Anything we should know? · I agree to be contacted about this enquiry (required) · Reference ("Filled in automatically. No need to change it.").

**Table Enquiries** (`tbllwysIhArD2vSd1`, view `viwj4TVJWR7lZNNhJ`)

| Field | ID | Type and options |
| --- | --- | --- |
| Name | `fldmUFWBJurdYvEu6` | text, primary |
| Work email | `fldCYMeptB3qtv5f3` | email |
| Company | `fldj01uwTaEkw4pQi` | text |
| Role | `fldsbqtFAVMPF8XeE` | single select: Managing agent, Housing association, Building owner or landlord, Facilities manager, Surveyor or engineer, Contractor, Resident or leaseholder, Other |
| Building postcode | `fldMZ83JJO0BE2Ukf` | text |
| Building type | `fldzcoPFFEOO0CIrk` | single select: Residential block, Commercial, Mixed use, Public or education, Industrial, Other |
| Height | `fldAh4rDZxiU1c8db` | single select: Up to 4 storeys, 5 to 6 storeys, 7 storeys or more (18m+), Not sure |
| Survey needed | `fldjDNOlNKE4pXWOL` | multiple select: Roof condition, Facade or cladding, Thermal (heat loss), Evidence for a building safety case, Pre-purchase or insurance, Not sure yet |
| Timing | `fldYoHtBDRvZ1OvXN` | single select: Within 4 weeks, 1 to 3 months, 3 to 6 months, Just exploring |
| Notes | `fldoaO0JJw46njD4S` | long text |
| Phone | `fldluGhqmheCcIb4y` | phone |
| Consent | `fldwaVLDyjUSvz21m` | checkbox |
| Reference | `fldGTRba48Dxm647T` | text: the attribution string |
| Status | `fldMfEHg4B4Zx2THD` | single select: New, Contacted, Qualified, Not a fit, Test |
| Submitted | `fldIXSEyrsjbhL4u7` | created time |
| Ad source | `fldVuT1HgYPg7TKRb` | formula on `src=` |
| Ad campaign | `fld1pBoVirRvSaWT6` | formula on `camp=` |
| Keyword | `fldXdSv2m3kUjVlyS` | formula on `term=` |

Formula pattern (swap the key):

```
IF(FIND("src=", {Reference}), REGEX_REPLACE({Reference}, ".*src=([^;]*).*", "$1"), "")
```

`med`, `content`, `cid`, `lp` and `dev` are in the string but not yet split into fields.

**Table Ad stats** (`tblBd8OhYubi7275F`, view `viwt7bDxpIMlrCMS5`), one row per day and campaign, filled by hand or from an export: Date `fldCz6KXeXE3HFecN`, Platform `fldyysnlCCwAd70zZ` (Google Search, LinkedIn, Meta, Microsoft, Other), Campaign `fldUBafDsvu3KB9jW`, Impressions `fldAdIoVDZL6C1DVR`, Clicks `fld7mlT2K9vhNr02u`, Spend `fldtYn8m6O9Y43r7t` (£), Page views `fld0FXrbMMylnviDI`, Notes `fldQBh9Ol3vwnzahj`.

**Test record.** `recMDN4eGIYTJNHsp` in Enquiries, name "TEST - safe to delete", Status "Test". Exclude Status = Test from any analysis.

**Reaching Airtable from Claude Code.** Use an Airtable MCP server if the owner has connected one, or the REST API with a personal access token in an environment variable. Ask the owner for either. Never write a token to a file.

## 6. What was checked, and what was not

**Checked in the planning session**
- The page at 1440×900 and 390×844 in headless Chrome: no script errors, no sideways overflow, all six fonts load, the phone action bar shows only mid-page. `build/check.py` repeats all of this.
- The attribution string for: UTM plus `gclid`; `gclid` alone; LinkedIn UTM; `fbclid`; a semicolon inside a value; the `?v=` variant; no parameters.
- Framed mode shows the button, not the embedded form.
- Reduced motion shows the finished drawing.
- One submission made through the Airtable connector (not the public form UI) landed in Enquiries, and Ad source, Ad campaign and Keyword parsed correctly.

**Not verified: treat as open questions**
- The form as a signed-out visitor sees it. Today that visitor gets "Please sign in to fill out the form". So nobody has yet seen: the form embedded in the page, `prefill_Reference` filling the field, `hide_Reference=true` hiding it, or the form's real height. Airtable's help pages describe prefill and hide for form views and say standalone forms generally work the same way.
- Any browser other than headless Chrome. Safari and real phones matter most, including the SMIL animation.
- The analytics slot with a real script, and the fallback that reacts to a blocked frame.
- Whether `surdrone.co.uk` has been registered. No trade mark search was done.
- The privacy notice is a draft written by Claude, not legal advice.
- Every number in the ad plan (section 10) is an assumption.

## 7. Waiting on the owner

1. **Open the form.** In the form's share settings, allow anyone with the link to fill it in.
2. **Register `surdrone.co.uk`** at Squarespace Domains.
3. **Supply the legal entity name and a contact email** for `CONFIG`, plus the company registration line if the entity is a limited company. `hello@surdrone.co.uk` needs a mailbox or forwarding before it is used.
4. **Confirm the promises the page makes:** a civil engineer reviews every report; no flight without CAA authorisation and insurance; residents get notice; people and number plates caught incidentally are blurred; every enquiry gets a reply; quotes are fixed.
5. **Decide hosting** (section 9) and say which GitHub plan the account is on.
6. **Confirm the ad budget** and who creates the Google Ads account.
7. **Read the privacy notice** and the 12-month retention period.

## 8. Next steps for Claude Code, in order

1. Commit and push this folder to the owner's private repo if that has not happened.
2. Baseline: `python3 build/build.py --check`, then `python3 build/check.py`. Look at the screenshots.
3. Hosting: establish what the owner's GitHub plan allows, recommend a route from section 9, and set it up once he agrees. Goal: a live HTTPS address.
4. When the owner supplies them, set `legalEntity`, `companyLine` and `contactEmail` in `CONFIG`. Rebuild. The setup bar must disappear.
5. When the owner has opened the form, verify the embed end to end:
   1. Serve `docs/` locally and open `http://localhost:8000/?utm_source=test&utm_medium=cpc&utm_campaign=handover-check&utm_term=embed%20test` in a private window that is not signed in to Airtable.
   2. The form must render inside the page with no sign-in prompt and no visible "Reference" field.
   3. Submit it with the name "TEST - safe to delete".
   4. The new Enquiries record must carry `src=test;med=cpc;camp=handover-check;term=embed test;lp=main;dev=desktop` in Reference, with the three formula fields filled. Set its Status to Test.
   5. If the Reference field is visible or arrives empty, the URL parameters are not honoured on this form type. Options: leave the field visible (its label is already neutral), rebuild the form in Fillout, which the owner already uses and which supports hidden fields from URL parameters, or build a native HTML form that posts to a Make or n8n webhook writing to Airtable.
   6. Measure the form's full height at 1440 and 390 wide, set `CONFIG.formHeight` so no inner scrollbar shows, rebuild, check.
6. Domain: once registered and hosting is chosen, add the DNS records, attach the domain, switch on HTTPS, and confirm both `surdrone.co.uk` and `www.surdrone.co.uk` resolve.
7. Analytics: add a cookieless page-view counter (section 9). Confirm it loads and that the privacy notice still describes it truthfully.
8. Pre-launch review with the owner: every item in section 7 closed, page read top to bottom on a real phone.
9. Ads: prepare the campaign from section 10 for the owner to launch. Do not create accounts or spend money without his go-ahead.
10. While the test runs: record daily clicks and spend in Ad stats, and report cost per click, page-to-enquiry conversion, cost per enquiry, and the mix of enquiries by role, building type, height, survey need and timing.

## 9. Hosting notes

The publish folder is `docs/`. There is no build step on the host.

**GitHub Pages.** GitHub account: `ulugbey-aenigma`. GitHub's documentation says Pages is available for public repositories on GitHub Free, and for public and private repositories on GitHub Pro, Team and Enterprise. With a private repo on the Free plan, Pages will not publish. A Pages site is public on the internet even when its repo is private. Set-up: Settings → Pages → Source "Deploy from a branch" → `main` → `/docs`. Also note GitHub's usage limits: Pages is not meant as free hosting for an online business or a site aimed mainly at commercial transactions. A one-page enquiry form for a pilot is a grey area; the owner has been told.

DNS for a custom apex domain on Pages, checked against GitHub's documentation on 15 Dec 2026:

```
A      @     185.199.108.153
A      @     185.199.109.153
A      @     185.199.110.153
A      @     185.199.111.153
AAAA   @     2606:50c0:8000::153      (optional, with ::8001, ::8002, ::8003)
CNAME  www   ulugbey-aenigma.github.io
```

Then enter `surdrone.co.uk` under Settings → Pages → Custom domain (GitHub commits a `CNAME` file into the publish folder) and tick Enforce HTTPS when offered. Do not add a `CNAME` file before DNS is in place, or the github.io address redirects to a domain that does not resolve.

**Cloudflare Pages or Netlify.** Both can connect to a private GitHub repo and serve a folder with no build command (output directory `docs`). Cloudflare also offers cookieless Web Analytics. Check their current free-plan terms before recommending one. Custom-domain steps differ from the Pages records above.

**Squarespace DNS.** Records are under the domain's DNS → DNS Settings → Custom Records. Squarespace's own default records must be deleted first, or the domain keeps pointing at Squarespace. Changes can take a day or more to spread.

**Analytics.** Cookieless only. Cloudflare Web Analytics works on any host through `CONFIG.analytics.cloudflareToken`. The page has no conversion event from inside the Airtable frame; submissions are counted in Airtable.

## 10. Ad test plan (suggested; every number is an assumption)

- Channel: Google Search, London only, people in the area rather than interested in it.
- Budget: £300 cap, about £15 a day. The owner has not confirmed a budget for this test.
- Keywords, phrase match: drone roof survey, drone roof inspection, drone building survey, facade survey London, roof condition survey London, thermal drone survey.
- Negatives: jobs, course, training, licence, pilot, hire, buy, wedding.
- Final URL: the page root. Final URL suffix: `utm_source=google&utm_medium=cpc&utm_campaign=drone-survey-test&utm_term={keyword}&utm_content={creative}`
- Decision rule: 5 or more qualified enquiries, pursue; 1 to 4, rework the page or keywords; none after about 150 clicks, rethink the channel.
- With this little volume, bid for clicks with a cap. There will not be enough conversions for automated bidding.
- Keep "surveys" beside the brand name in ad copy (section 13).

## 11. Decisions already made, and why

1. **One static file.** Hosts anywhere, loads fast, nothing to maintain during a short test.
2. **Airtable's own form, embedded.** No secrets and no server code. Posting from the browser to an Airtable automation webhook was rejected because its cross-origin behaviour could not be verified.
3. **One hidden attribution field plus formula columns.** Someone opening the bare form sees a single harmless field.
4. **No cookies or browser storage.** No consent banner. The cost: attribution is rebuilt from the URL on each page view, so it is lost if a visitor leaves and returns without the parameters.
5. **`noindex`** while this is an ad test.
6. **Pilot-programme framing.** The business does not exist yet, so the page claims nothing it cannot back.
7. **Committed build in `docs/`.** Any static host works with no build step.
8. **Fonts subsetted and inlined.** No third-party requests; about 44 KB before encoding.

## 12. Background research from the planning chat

Gathered in December 2026 while choosing the idea. Sources were not carried into this file, so re-check anything before it goes on the page or into a decision.

Regulation
- UK CAA Open category: drones under 250 g (or class UK0/UK1) may fly over people (A1). A3 means staying 150 m from built-up areas.
- PDRA01 authorisation covers 250 g to 25 kg in built-up areas within visual line of sight, 50 m from uninvolved people; about £524 a year.
- A UK SORA operational authorisation costs from about £2,422 (SAIL 1) to £17,300 (SAIL 5/6) and lasts 12 months.
- Flyer ID (free test) and Operator ID (£12.34 a year) are needed. Remote pilot certificates: GVC or RPC-L1; the GVC stops being issued on 31 Dec 2027.
- The CAA does not recognise overseas remote-pilot qualifications, including a Turkish commercial certificate.
- London has restricted airspace around Heathrow and City airports, Canary Wharf, the City and much of Westminster.

Market
- The Building Safety Act regime applies at 18 m or 7 storeys. Those buildings need a safety case covering fire spread and structural failure.
- The Building Safety Regulator had called in nearly 2,000 buildings for assessment certificates since April 2024, with a 66% refusal rate in 2026.
- EWS1 sign-off needs suitably qualified fire and facade professionals. Stay out of fire sign-off.
- Price points seen: drone roof survey £200 to £350; London roof condition report £450 to £720; commercial roof inspection £300 to £950; infrastructure inspection £1,000 to £5,000 or more.
- Hammer Missions (London) sells AI inspection software: buy, do not build. Checkatrade Labs is moving into cheap drone roof surveys.

## 13. Brand notes

- Working names before Surdrone: Parapet (domain taken) and Upstand (Claude's suggestion, superseded).
- Checked on 15 Dec 2026: `surdrone.co.uk` and `surdrone.uk` were available at Squarespace Domains; `surdrone.com` is taken and shows an empty holding page; Companies House returned no company named Surdrone.
- Said aloud the name can be heard as "Sir Drone" or "sure drone". A web search for the bare name returns pages about surveillance drones. Residents' privacy is a sensitive point for this service, so keep "surveys" beside the name.
- A private preview of the page exists as a claude.ai artifact (https://claude.ai/artifact/NVJXwENP5wgkrGcPkidodb). This repo is now the source of truth.

## 14. Ideas not started

- A native HTML form posting to a Make or n8n webhook, for better conversion than an embedded third-party form.
- A conversion signal for Google Ads: have the Airtable form redirect to a thanks page on this domain after submission.
- Formula fields for `med`, `content`, `cid`, `lp` and `dev`.
- An Airtable interface showing the funnel; a daily results summary.
- A second page variant through `?v=` and `CONFIG.variant`.
- A LinkedIn test aimed at managing agents and housing associations.
- A share image for link previews; a 404 page.
