# To do

When a suggestion is adopted, credit it in README.md under "Suggestions adopted".

Open work for the Jacky Index, newest ideas first.
Decisions already made are recorded in `METHODOLOGY.md` ("Version history") and in the commit log.

## Next feature: a timeline of the case

A single timeline of how the case unfolded and who joined when, from the attack on November 25, 2026 onward.

- [ ] Show every dated event on one line: the attack, the victim first named, his death, charges and court dates, rallies, vigils, the funeral, and each official's first response.
- [ ] Include people and groups the score does not cover: NGOs and community groups (for example act4us.org, National Action Network) and public figures (for example Eddie Thomas).
  They appear on the timeline only; they are not scored, because they hold no public office.
- [ ] Decide the source rules for non-officials: the same accepted sources as for officials, or also the group's or person's own account.
- [ ] Decide whether NGOs that raise money under an "Asian" banner get a separate, scored accountability view (suggested by @tweetShanghai on X), with its own rules for fundraising and actions.
- [ ] Reuse the existing records for officials, so the timeline and the scores never disagree.

## Decisions waiting

- [ ] Add Council Member Oswald Feliz (D-Bronx, Public Safety chair).
  On December 10 he chaired a joint Council hearing on subway safety that cited Liang's killing ([amNY](https://www.amny.com/news/city-council-hearing-on-subway-safety/)); that is a formal step.
  Before adding, check the Legistar notice for the Transportation co-chair (possibly Brooks-Powers), so a joint hearing credits both chairs, and whether the agenda names Liang (amNY reports it as a response, which meets the bar).
- [ ] Accept News 12 (news12.com) as a news source.
  It is the only accepted-outlet candidate placing Williams, and NAN's own post placing Levine, Liu and Menin, at the December 12 National Action Network rally.
- [ ] Mark Chan as expected only when his office or a second outlet says Liang lived in his district.
  Fox News (December 15) says he "represents the victim's district", which may mean the attack site, in Sutton's district.
- [ ] Mark Chang as expected if an accepted source confirms Liang lived in Assembly District 49.
- [ ] Revisit the ×0.33 executive multiplier.
  A governor's outcome in week 2 (25 × 0.5 × 0.33 ≈ 4) earns less than a council member's co-signed letter (5), which is the main reader objection on X.

## Watch

- [ ] Through January 20, 2027: any state legislator's bill (pre-filed included), amendment or hearing in the NY Legislature counts in full under methodology 0.5.
  Promote it with `--legislative ny_state_legislature`.
  Chan has said he will amend S9938; that bill dies with the 2025-2026 session, so look for a new 2027 bill number.
- [ ] Liang's funeral, Friday, December 18, 2026: expect officials to attend.
- [ ] `hochul-3`: upgrade to an outcome when the $350M is added to the MTA capital plan.
- [ ] `menin-3`: upgrade to an outcome when the Liang-named AAPI funding amount is published.
- [ ] `mamdani-6`: re-check in March 2027 whether the quarterly meetings with Asian American leaders happened.
- [ ] Any of the 11 officials deducted on December 14 who acts later gets half the deduction back.

## Records to check

- [ ] `zhuang-5` (claim): score only if independent reporting agrees that the march led to the NYPD and National Guard deployments.
- [ ] `chan-2`, `chang-1`: confirm the December 12 vigil and their part in it from a news report after the event.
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
- [ ] Photos still missing: Sairitupac, Eichenstein, Chang.
- [ ] Malliotakis's official photo includes her dog; swap for a formal portrait if preferred.
- [ ] A Chinese version of the page: most engagement on X is in Chinese.
- [ ] A per-official "why this score" line in plain words.
