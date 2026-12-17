# Handover: NGOs on the timeline, and the page in English and Chinese (Dec 16, 2026)

Branch `ngo-timeline`, pushed to GitHub; not merged, so the live site is unchanged.
This file is for review only; remove it before merging.
Everything lasting is in `README.md` ("The case timeline", "English and Chinese") and `METHODOLOGY.md`.

## Changes after the fifth outside review

- Timeline section no longer declares `lang="en"`, so it follows the page language.
- Methodology (Chinese): 合格 is now "基本达标回应的分数", so it no longer repeats 最低限度.
- Party names show as 民主党 / 共和党 in Chinese; the score bar's tooltip and screen-reader label are translated; harm shows with a typographic minus, like no action.
- A draft without `summary_zh` is marked English only in Chinese mode.
- Scope, as recommended: national groups plus New York City and State groups. `ev-icaa` (Riverside, California) and its actor were removed; out-of-state vigils are covered by `ev-national-day`. Westchester (`ev-oca-whv`) stays as a New York State group.
- New draft `ev-oca-national` (Dec 8): OCA's national release, with OCA-NY's statement; so OCA New York is no longer on the not-found list.
- `ev-oca-whv`: co-host named CSA, as OCA's own page has it.
- `ev-civil-rights-coalition`: now says what "militarization" meant (opposing more police and troops on the subway, favoring transit ambassadors), with that sentence as a second excerpt.
- UCA's Chinese name: the reviewer suggests 美国华人联合会; it is not in ucausa.org's page text, so it stays unconfirmed in `TODO.md`.
- `TODO.md`: language counts corrected (12 both, 13 English only, 3 Chinese only).

## How to review

1. Read this file, then the decisions at the end of section 1.
2. See the page as it will look: from the repo, `git checkout ngo-timeline && python3 -m http.server 8765`, then open http://127.0.0.1:8765/ and http://127.0.0.1:8765/?lang=zh.
   "Timeline of the case" shows "Awaiting review (28)"; the new NGO drafts are in that list.
3. Open the 4 X posts in section 1 and confirm each quote.
4. When it is right: remove this file, merge, and the site updates in about a minute.
   Drafts stay under "Awaiting review" until a named reviewer verifies them; merging does not verify them.

## What changed, by file

| File | Change |
|---|---|
| `index.html` | The whole page in English and Chinese (section 2). |
| `data/timeline.json` | 13 NGO and community drafts and 11 actors, with X handles. |
| `data/sources/manifest.json` | The saved NGO pages (copies in the evidence repo, pushed). |
| `pipeline/timeline.py` | `timeline-check` lists X sources for a hand check instead of failing. |
| `tests/test_pipeline.py` | A test for that. |
| `README.md` | New section "English and Chinese". |
| `TODO.md` | NGO progress, groups not found, the X list, the daily routine. |

## 1. NGOs on the timeline

NGOs go on the timeline first, unscored; a scored NGO view comes later, with its own rules (`TODO.md`, step 5).

- Our daily news sources had almost nothing on NGOs, so these come from a web search, in English and Chinese.
- Each NGO's own statement on its own website is accepted for its own event, as the methodology allows; the rest come from accepted outlets (mostly World Journal).
- Every page was saved to the evidence repo, and every quote matches its saved copy (`timeline-check`).
- 13 new drafts and 11 new actors: 9 from websites and news, 4 from the groups' own X posts (after review 5: `ev-icaa` out, `ev-oca-national` in).
  They join the 15 earlier drafts under "Awaiting review" on the page, with a "Confirm or correct" button.

| Date | Id | Group | Summary | Sources | Languages |
|---|---|---|---|---|---|
| 2026-12-04 | `ev-taaf` | The Asian American Foundation (TAAF) | TAAF mourned Liang and said it had connected his family to pro bono legal counsel through Jennifer Wu, co-chair of its legal network. | TAAF statement | en |
| 2026-12-07 | `ev-stop-aapi-hate` | Stop AAPI Hate | Stop AAPI Hate mourned Liang and called for a full investigation of the attack and justice for his family. | Stop AAPI Hate statement | en |
| 2026-12-08 | `ev-chinatown-presser` | Chinatown community leaders | At a Chinatown press conference titled "No longer silent", community groups and Democratic district leaders called for bail and juvenile justice reform and more police, and criticized government-funded nonprofits as out of touch with the community. | World Journal | zh |
| 2026-12-08 | `ev-enping` | Enping hometown associations | Enping hometown associations in New York raised more than $30,000 for Liang's family from members in the US and abroad. | World Journal | zh |
| 2026-12-09 | `ev-civil-rights-coalition` | Asian American Legal Defense and Education Fund (AALDEF) | AALDEF, Advancing Justice \| AAJC, the Asian Law Caucus and the Legal Defense Fund jointly mourned Liang, called for unity between Asian and Black communities, and condemned violence and militarization. | AALDEF press release | en |
| 2026-12-11 | `ev-aft` | American Federation of Teachers (AFT) | The American Federation of Teachers and its Asian American, Native Hawaiian and Pacific Islander Task Force mourned Liang and urged the community to come together. | AFT press release | en |
| 2026-12-12 | `ev-oca-whv` | OCA Westchester Hudson Valley | OCA Westchester Hudson Valley and a partner group held a vigil for Liang in Scarsdale, N.Y.; nearly all local elected officials attended and spoke, and several state legislators said they would look at changes to the law. | OCA-WHV event page, World Journal | en+zh |
| 2026-12-08 | `ev-oca-national` | OCA - Asian Pacific American Advocates | OCA mourned Liang; OCA-NY called for accountability, in-language support and violence prevention. | OCA press release | en |
| ~~2026-12-13~~ | ~~`ev-icaa`~~ (removed) | Inland Chinese American Association (ICAA) | The Inland Chinese American Association led a rally for Liang in Riverside, California, joined by Rep. Mark Takano and Black community members, calling for public safety and accountability for violent crime by young offenders. | World Journal | zh |
| 2026-12-16 | `ev-physicians` | Chinese American Independent Practice Association (CAIPA) and partners | Three physicians' groups, led by CAIPA, said their members had donated $73,500 to Liang's family, and called for treating Asian Americans' safety as a public health issue. | World Journal | zh |

### From the groups' own X accounts (searched from @HenryYsQ, read only)

| Date | Id | Group | What the post says |
|---|---|---|---|
| 2026-12-04 | `ev-aaf-statement` | Asian American Federation (@AAFederation) | Mourned Liang the day he died; called for resources to keep the community safe. |
| 2026-12-05 | `ev-aaf-march` | Asian American Federation | Joined the Brooklyn Bridge march (posted Dec 6, "yesterday"). |
| 2026-12-08 | `ev-asian-law-caucus` | Asian Law Caucus (@AsianLawCaucus) | Statement mourning Liang. |
| 2026-12-14 | `ev-taaf-letter` | TAAF (@taaforg) | Co-founder Peng Zhao's open letter. |

- X posts cannot be saved automatically, as with officials' records, so `timeline-check` now lists them as "check the excerpt by hand" instead of failing; please open each link and confirm the quote.
- I added the groups' X handles to their actors (`x`), so their own posts count as sources for their own events, and so a daily search can follow them later (`TODO.md`, step 4).
- 亚美联盟 is my Chinese rendering of the Asian American Federation; confirm it.
- Searched on X with no post about Liang found: Chinese-American Planning Council (@cpc_nyc), CACF (@cacf), Homecrest Community Services (@HCS_Homecrest), OCA New York (@OCANewYork), United Chinese Americans (handle not confirmed).
  X search can miss posts, so none of them is treated as silent; this is listed in `TODO.md`.

Already on the timeline from before: National Action Network (`ev-nan`) and United Chinese Americans (`ev-national-day`).

### Points to check

- `ev-physicians` is dated by the World Journal report (Dec 16); the statement itself is only described as recent.
- `ev-chinatown-presser` also reports a proposed "Jackie's Law" from Wai Wah Chin; it may overlap with officials' bills.
- New since the list was made: the Asian American Federation reposted a Dec 16 interview with its CEO, Catherine Chen, on why the killing struck a nerve; a candidate for one more draft.
- Chinese names: I left out names I could not confirm from a source (AALDEF, UCA, Stop AAPI Hate keep their English names in the Chinese summaries).

### Decisions for you

1. **Scope.** Applied the reviewer's recommendation: national groups plus New York City and State groups. Say if you want local groups elsewhere back.
2. **Who to look for next.** Not found yet: Chinese-American Planning Council, AAFE, CCBA, Brooklyn Chinese-American Association (the reviewer agrees these are the priorities).
   Their silence would only matter once NGOs are scored, so for now they are listed in `TODO.md`.
3. **X list.** Done: a private list "Jacky Index: NGOs" on @HenryYsQ with 12 accounts (the 7 groups found posting, plus the 5 not found). Private, so no one is notified.

## 2. The whole page in English and Chinese

- One English/中文 switch in the header; the timeline's switch stays in step with it.
- The choice is remembered in the browser; `?lang=zh` or `?lang=en` in a link opens that language; Chinese-language browsers open in Chinese.
- Translated: the interface, the methodology, office titles (for example 纽约市议员（第43选区）), bands, dates, notes about the no-action deduction, the scoring details on each record.
- Still English only: officials' record summaries and quotes, the notes under each official, and the powers checklist; the Chinese page says so.
- Checked in Chrome on desktop and at phone width, in both languages, with no console errors; checked again with the NGO drafts (28 drafts listed, Chinese summaries shown, no errors).
- In Chinese, English-language quotes are shown as they are, without a translation; Chinese quotes get an English translation in English mode.

### Points to check

- Read the Chinese methodology section on the page; it is my translation of the English one.
- Wording choices (the reviewer found them fine after the 最低限度 fix): 合格 (Adequate), 最低限度 (Minimal), 未采取行动 (No action), 尚未核查 (Not yet checked), 率先发声 (Raised first).

## Checks

`validate` ok, `timeline-check` ok (4 X posts listed for a hand check), 54 tests pass, ruff clean; page rechecked in Chrome after the review fixes.
