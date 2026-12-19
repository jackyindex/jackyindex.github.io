# To do

When a suggestion is adopted, credit it in README.md under "Suggestions adopted".

Open work for the Jacky Index, newest ideas first.
Decisions already made are recorded in `METHODOLOGY.md` ("Version history") and in the commit log.

## Next feature: a timeline of the case

A single timeline of how the case unfolded and who joined when, from the attack on November 25, 2026 onward.
Rules are in `METHODOLOGY.md`, "Timeline".
Decided Dec 16: unelected officials are included (not scored); NGOs and public figures may be cited from their own website or X account; media events only when they led to an action; the timeline is in English and Chinese.

1. [x] Data format and checks: `data/timeline.json` (actors and events), checked by `validate`; `python -m pipeline timeline-check` matches every excerpt to its saved source.
2. [ ] Backfill: 28 draft events so far (status "draft"), for review under "Awaiting review" on the page.
   12 have English and Chinese sources, 13 English only, 3 Chinese only (`timeline-check` lists them).
   Find UCA's Chinese name in a source (a reviewer suggests 美国华人联合会; not on ucausa.org's text); add UCA's own site or X account as an actor source.
   Still to draft: the Dec 10 Council hearing (amNY), the Dec 5 Brooklyn Bridge march, the SoHo mural, Trump's remarks, the funeral (Dec 18), the Family Court rulings, act4us.org.
   Eddie Thomas: named in the owner's request; an outside review also found no link to the case. Check the original notes.
3. [x] Page: a "Timeline of the case" section with filters and an English/中文 switch; drafts listed under "Awaiting review" with a "Confirm or correct" form.
4. [ ] Daily routine: look for new events as well as new records.
   Include the X accounts of timeline actors (the `x` field), searched for "Liang", as the project owner does by hand on X.
   The project owner keeps a private X list, "Jacky Index: NGOs", of 12 NGO accounts; add new NGO actors to it.
4b. [ ] NGOs on the timeline (before any scoring): 13 NGO and community drafts so far, 4 of them from the groups' own X posts.
   Scope (decided Dec 16): national groups and New York City and State groups; vigils elsewhere are covered by UCA's National Jacky Liang Day (`ev-national-day`).
   Not found yet: Chinese-American Planning Council, AAFE, CCBA, Brooklyn Chinese-American Association. OCA New York spoke through OCA's national release (`ev-oca-national`).
   Searched on X (Dec 16) with no post about Liang found: Chinese-American Planning Council (@cpc_nyc), Coalition for Asian American Children and Families (@cacf), Homecrest Community Services (@HCS_Homecrest), United Chinese Americans (@UcaUnited, @united_chinese; handle not confirmed).
   X search can miss posts; check their websites before treating any of them as silent.
5. [ ] Later, as its own methodology: a scored accountability view for NGOs (where funds go, what they did), suggested by @tweetShanghai.

## Officials nationwide (added Dec 18, reviewed Dec 19)

The 73 drafts and 7 no-reply entries were reviewed on December 19 by Claude and checked by a second agent; the findings are in the evidence repo, `reviews/2026-12-19/`.

- [x] X posts: all 56 read on December 19 in Chrome; transcripts are in the evidence repo.
- [ ] The office multiplier for mayors and attorneys general elsewhere follows the same tiers as New York; confirm that is intended.
- [ ] Open leads are in `data/leads.json`, among them San Francisco Supervisor Bilal Mahmood, Irvine Council Member William Go and Rep. Wesley Bell; also check San Francisco District Attorney Brooke Jenkins and Shaun Abreu's condolences at the Dec 10 hearing.
- [ ] In January 2027, remove `elect` for Sairitupac, El-Sayed, Xie, He and Patrick Martinez once sworn in; the page then drops its "not yet in office" note.
- [ ] In January 2027 update offices: He and Xie replace Chan and Chang; Wiener, El-Sayed, Ma and Sairitupac take office; Mayer becomes Majority Leader; Green and Thanedar leave.

## Decisions waiting

- [ ] `gonzalez`: on Dec 14 the 17-year-old was arraigned on a murder indictment and the judge kept the case in adult court ([Brooklyn DA](https://www.brooklynda.org/2026/12/14/brooklyn-teenager-to-be-prosecuted-as-an-adult-for-murder-and-other-charges-in-fatal-beating-of-subway-passenger/)).
  First decide a general rule for prosecutions that move through stages (complaint, indictment, conviction), so one case cannot stack three or four outcomes.
  Options: the indictment goes on the timeline only; or it scores once more, as f (about 27) or o (about 29, Adequate), with nothing further until conviction or sentencing.
- [ ] `mamdani`: NYPD's extra subway deployment rose from 100 to 300 officers (NBC, Dec 16); decide whether the increase is a second outcome.
  NBC attributes the figure to MTA Chair Lieber, and Commissioner Tisch appeared with federal officials that day without Mamdani: first confirm the increase was ordered by the mayor's office, beyond the Dec 9 rollout in `mamdani-5`.
- [ ] Accept News 12 (news12.com) as a news source.
  It is the only accepted-outlet candidate placing Williams, and NAN's own post placing Levine, Liu and Menin, at the December 12 National Action Network rally.
- [ ] Mark Chang as expected if an accepted source confirms Liang lived in Assembly District 49.
- [ ] Revisit the ×0.33 executive multiplier.
  A governor's outcome in week 2 (25 × 0.5 × 0.33 ≈ 4) earns less than a council member's co-signed letter (5), which is the main reader objection on X.

## Watch

- [ ] Through January 20, 2027: any state legislator's bill (pre-filed included), amendment or hearing in the NY Legislature counts in full under methodology 0.5.
  Promote it with `--legislative ny_state_legislature`.
  Chan has said he will amend S9938; that bill dies with the 2025-2026 session, so look for a new 2027 bill number.
- [ ] `hochul-3`: upgrade to an outcome when the $350M is added to the MTA capital plan.
- [ ] `menin-3`: upgrade to an outcome when the Liang-named AAPI funding amount is published.
- [ ] `mamdani-6`: re-check in March 2027 whether the quarterly meetings with Asian American leaders happened.
- [ ] Any of the 11 officials deducted on December 14 who acts later gets half the deduction back.

## Records to check

- [ ] `zhuang-5` (claim): score only if independent reporting agrees that the march led to the NYPD and National Guard deployments.
- [ ] Chang's "Jacky's Safety Bill": find the bill and an accepted source.
- [ ] `meng`: find the source for her Dec 5 remarks on federal cuts; policy criticism is not harm.
- [ ] Re-check nyc.gov for a mayor's statement between November 25 and December 7; the news archive did not render.
- [ ] Jeffries joined the House moment of silence on December 8 (Meng's release); decide whether it belongs on his timeline.
- [ ] New York Post (December 12): Mamdani rejected Menin's request to hire more NYPD officers; review and close (likely a policy disagreement, not harm).
- [ ] Check act4us.org for leads (suggested by @firstpaper on X).

## Rubric questions

- [ ] `gonzalez-2`: does doing the office's core duty (prosecuting) earn full outcome credit?
- [ ] `trump-1` and `mamdani-3`: the same visa result is credited to both; how should credit be shared?
- [ ] Should "Raised first" also apply within a later part of the story, for example to Wilson for being first to push back on Banks?
- [ ] Should commitments lose points if they lapse?
- [ ] Should scores be judged against what each office can do, beyond the office multiplier?
- [ ] Powers checklists and the power tags on actions need review against each office's legal authority before they are shown.

## Setup

- [ ] Claude API sign-in for the daily job: finish the Console's GitHub Actions workload setup, then set the repository variables `ANTHROPIC_FEDERATION_RULE_ID`, `ANTHROPIC_SERVICE_ACCOUNT_ID`, `ANTHROPIC_ORGANIZATION_ID`, and `ANTHROPIC_WORKSPACE_ID` if the rule covers several workspaces (see README).
  The Console organization needs credits before the job can call the API.
- [ ] Add the `EVIDENCE_TOKEN` secret: a fine-grained token with contents read and write on `jk-index-evidence` only.
- [ ] Require one approving review on pull requests, so every promoted record has a second reviewer.
- [ ] Local machine: remove the placeholder `ANTHROPIC_API_KEY` line from `~/.zshrc` before signing in with `ant auth login`.

## Site and photos

- [ ] Priority: get the family's permission for the memorial portrait (`img/jacky-liang.jpg`); the site is live.
- [ ] Photos still missing: Sairitupac, Xie, He and Patrick Martinez (not sworn in until January 2027, so no official portrait yet), and Arest (no individual portrait on the village site).
- [ ] A better photo of Stephanie Chang; the free one shows her in profile.
- [ ] Malliotakis's official photo includes her dog; swap for a formal portrait if preferred.
- [ ] A Chinese version of the page: most engagement on X is in Chinese.
- [ ] A per-official "why this score" line in plain words.

## From the outside review (Dec 19)

- [ ] A person signs off the 139 records reviewed by AI: `python -m pipeline sign-off` lists them, deductions first.
- [ ] Regional outlets with no working feed are not read daily: KQED, NBC Los Angeles, Boston Globe, Boston 25, WFAE and others.
