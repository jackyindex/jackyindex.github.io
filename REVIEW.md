# Jacky Index - review

State as of December 15, 2026, methodology version 0.5.
This file is for reviewers: what changed, what is decided, what is still open, and how to check it.

## At a glance

- 54 officials, 89 records: 86 verified and scored, 2 unverified and 1 claim (not scored).
- Top scores: Zhuang 57 (the only Adequate), Malliotakis 24, Menin 24, Gonzalez 23, Meng 21, Mamdani 18, Trump 11, Chan 11, Marte 10, Hochul 8.
- No action (responded, but the no-action deduction outweighs it): Avilés 0.
  No response: Gillibrand −5, Goldman −5, Mitaynes −5; Chang 0 is not expected.
- All records are in `data/jacky-liang.json`; scores are generated into `data/scores.json`.
- Tests (47) pass, lint is clean, and `python -m pipeline validate` reports no problems.

## Decisions made (Dec 15, methodology 0.5)

- Legislative window: a legislator's bill (pre-filed included), amendment or hearing counts at full speed, and clears the no-action deduction in full, when filed from day 0 through 14 days after the next session opens (NY: through Jan 20, 2027).
  Only members of that legislature qualify.
  Prompted by State Sen. Chan's announced amendment to S9938, which dies with the 2025-2026 session and must be filed again.
- New band, No action, for officials who responded but whose no-action deduction takes them to 0 or below (Avilés).
- Hochul's $350M fare gates (hochul-3) is a commitment, not an outcome, until the money is in the MTA capital plan, matching Menin's funding (menin-3).
  Hochul 9 to 8.
- Office multipliers stay as in 0.4, despite reader objections that the president's actions count too little.
- Opinion pieces are not published on the site; they go to GitHub Discussions (see CONTRIBUTING.md). PR #1, an essay, was closed with an invitation to post it there.
- The name stays "Jacky Index".

## Decisions made (Dec 13, methodology 0.4)

The complaint behind this version: powerful officials earned most of their points from easy gestures, and their unused powers cost nothing.

1. **The office multiplier covers words and showing up, and is stronger.** Mayor, governor, president ×0.33 (was 0.5 on actions only); district attorney, attorney general ×0.5 (was 0.75).
2. **No-action deduction**: an expected official with no verified action by day 14 loses 15 (executive), 10 (prosecutor) or 5 (others). It applies only after a reviewer records a search of their website, X and news on or after day 14 (`confirm-search`), so a gap in our collection is never scored as silence. An action after day 14 lifts half.
3. **Floor −45**, the lowest the rules can produce (harm −30 plus −15), not a chosen number.
4. **Bands.** "Adequate" is defined in words (statement, appearance and formal step within the first week) and computed by the same rules: 27. Chosen before looking at names; faster speed decay was rejected because it mostly hurt the official who responded first.
5. **Powers checklists** per office are drafts, hidden on the page until each list is checked against what the office legally controls. Display only; they never change a score.

Score changes from 0.3: Mamdani 40 → 18, Gonzalez 36 → 23, James 18 → 9, Trump 17 → 8, Hochul 16 → 7, Wu 3 → 2. Legislators are unchanged.

To review: the powers checklists and the power tags on existing actions in `data/jacky-liang.json`; and any action that later lifts half of a deduction.

Searches recorded on Dec 14 (X, own websites, news): no formal action by James, Levine, Williams, Reynoso, Schumer, Gillibrand, Avilés, Goldman, Sutton, Mitaynes or Eichenstein, so the no-action deduction now applies to all 11.
Not recorded: Williams, Levine, Liu and Menin speaking at the Dec 12 National Action Network rally, which only Al Sharpton's X post and News 12 report (neither is an accepted source); and a 24-second clip of Williams there saying "black folks always get the brunt end of discussion", without its full context.

## Decisions made (Dec 12, methodology 0.3)

1. **The clock starts when the victim is first publicly named.**
   That is Nov 30: ABC7 New York named him "Liang Jie Chai" at 5:36 PM ET, confirmed by an archived copy from that evening.
   CBS New York reported the assault on Nov 28 without his name, and no post on X names him before the evening of Nov 30.
   Moving the clock from Dec 1 to Nov 30 lowered most scores: a Dec 4 statement is now day 4 (75%) instead of day 3 (100%).
   Zhuang is unchanged at 57: her Dec 1 post is still within the first three days.
2. **Chan did not raise it first, as far as accepted sources show.** Recorded at Dec 3.
   - The statement is dated Nov 26, but it reports arrests on Dec 1 and Dec 2 and is marked "Edited December 03".
   - Its attached PDF sits in the site's December 2026 upload folder and was last modified Dec 3 at 04:10 UTC.
   - It spells the name "Jie Chai Liang", the spelling ABC7 first published on Nov 30; nothing public named him before then.
   - The earliest archived copy is from Dec 5, and his X account (@senstevechan) has no posts in that period.
   - A third-party X post on the evening of Dec 1 says he "just posted this on his page", probably Facebook, which is not an accepted source.
   - Most likely the page was published Dec 1-3 and dated to the day after the attack.
   It would take his office's original Nov 26 text, or a news report from Nov 26-30 quoting it, to change this.
3. **"Expected" covers both the place of the attack and the victim's home.**
   The Fort Hamilton Pkwy D station is in Council District 38 (Avilés), Senate District 22 (Sutton) and NY-10 (Goldman), from the U.S. Census geocoder and NYC Open Data.
   The platform runs along New Utrecht Ave from 44th to 46th St and straddles two Assembly districts: the north end, where MTA places the stop, is in District 51 (Mitaynes), and from about 45th St south it is in District 48 (Eichenstein).
   Where on the platform the attack happened is not public, so both Assembly members are expected.
   For his home: Zhuang (he lived in her Council district, in her words) and Malliotakis (her release calls him her constituent).
   His home's state senator and Assembly member are not known from any accepted source; Chan's statement does not say Liang lived in his district.
   Goldman, Sutton, Mitaynes and Eichenstein were added; Goldman leaves office Jan 3.
   Each expected official now records why they are expected (`expected_why`), and validation requires it.

## How to review

```sh
poetry install --no-root
poetry run python -m pipeline validate   # schema, sources, dates, scores current
poetry run pytest -q                     # includes locked expected scores
poetry run python -m pipeline pending    # candidates waiting for review, flagged ones first
poetry run python -m pipeline audit      # re-check every scored record (weekly in CI)
```

For each record, open its `source` link and check four things:

1. The official named actually did what the summary says.
2. The date is the day it happened, not the day it was reported.
3. The excerpt appears in the source word for word.
4. The kind is right (see `kinds` in the data file and METHODOLOGY.md).

Record anything you change in the record's `review_note`.

## Sources and statuses

- Accepted: the official's own website, the official's own X account, or a news outlet with its own newsroom, left-leaning, right-leaning or center, including major Chinese-language papers.
- Not accepted: opinion pieces, Wikipedia, blogs.
- The allowed outlets are in `source_policy` in the data file; validation rejects any other host.
- `verified`: read in an accepted source. Scored if dated.
- `unverified`: not yet confirmed by an accepted source. Not scored.
- `claim`: the official's own claim of credit. Not scored.

## Changes to review

### Methodology 0.2: Raised first (+10)

- The official with the earliest verified public response to the case earns 10 points; officials who first responded on the same day share it.
- Currently Zhuang alone (X post, Dec 1), which takes her from 47 to 57.
- Check: is there any verified response by another official on or before Dec 1?
- Totals are now capped at 100.

### Sony Hall letter about Azealia Banks (Dec 11), now scored

- Source: the letter itself, as linked by amNY: https://www.amny.com/wp-content/uploads/2026/12/lettertosonyhall.docx.pdf
- Article: https://www.amny.com/politics/lawmakers-cancel-azealia-banks-concert-liang/
- Addressed to Blue Note Entertainment Group and Sony Corporation, urging Sony Hall to cancel Banks's Dec 14 show over her remarks about Liang.
- Rule applied: the lead author's letter is a formal step; co-signing is words.
- Carl Wilson (lead) scores 8 (15 × 0.5 speed); each co-signer scores 5 (10 × 0.5) unless they had already spoken earlier.
- Christopher Marte rose from 5 to 10, because the letter is his first statement; Menin and Zhuang are unchanged.
- 28 signers were added as officials who responded (not expected, so never penalized for silence).
- Check: the letter has 31 signers, but amNY's text says 29; we follow the letter.
- Check: the letter misspells Nadler as "Nalder"; the record notes it.
- Check: all 28 new officials are recorded as Democrats; Phil Wong and Ty Hankerson were confirmed by search.
- Open: Wilson's later X post ("Don't just postpone. Cancel it.") is reported by news but not yet verified on his account.
- Open: the show was postponed; ABC7 and the New York Post report it is unclear whether Banks or the venue decided, so no outcome credit is given.

### Corrections from the outside review (Dec 12)

Each claim below was checked against its source before the data changed.

Score changes below are the net effect under methodology 0.3, including the clock moving to Nov 30.

- Schumer: X post on Dec 4 condemning the attack and saying his office was securing visas; Gothamist confirms the visa work. 0 to 8.
- Reynoso: X post on Dec 4 from @BKBPReynoso, an account earlier searches missed. 0 to 8.
- Hochul: an earlier X post on Dec 2 ("Horrified that a Chinese immigrant and father was brutally beaten..."). 17 to 16 (the earlier post helps, the earlier clock costs more).
- Menin: Gothamist places her at the Dec 5 Cadman Plaza rally. 18 to 24.
- Velázquez: dated Dec 8, the evening of the House moment of silence her post describes; the post itself is timestamped 12:09 AM Dec 9, New York time. Stays at 5.
- Linda Lee, Sandra Ung, Phil Wong: statements in the Council's Dec 9 release, earlier than the letter. Scores unchanged (same speed bracket).
- Chan (new, Republican, Senate District 17): official statement demanding a hate crime investigation. 10. See decision 2.
- `gonzalez-2`: the 13-year-old's Family Court petition was filed by the NYC Law Department, not the DA; the record now credits only the 17-year-old's murder charge. Score unchanged.
- Case facts: the youngest suspect was 12 at the time of the attack, now 13.
- `malliotakis-2`: the excerpt was from her X post; it now quotes the cited press release.
- `zhuang-2`: Fox News reports an NYPD estimate of roughly 10,000, so the crowd figure no longer rests on World Journal alone.
- Gillibrand's press page does load at gillibrand.senate.gov/press-releases/; it is now in the daily watch list, and nothing about Liang was found there.

Code fixes from the same review:

- Harmful conduct can no longer earn "Raised first".
- Validation now rejects opinion URLs, duplicate official ids, and X posts not from the official's own account.
- The page shows Harm in the score breakdown, shows points for statements in the timeline, and counts "no response" days to the data date rather than the visitor's clock.
- The daily job now reads PDF press releases and letters, and picks the right link in Atom feeds that list several.
- METHODOLOGY.md now states the joint-letter rule and that harm never counts as a response.

### Second outside review (Dec 12)

Each claim was checked before anything changed.

- Zhuang: ABC7's first story naming Liang (Nov 30) already reports her call for a hate crime investigation; the Internet Archive copy from 5:57 PM that day has it. Added as `zhuang-0`; her score stays 57 (her Dec 1 post was already in the first bracket), and she keeps Raised first alone.
- Sutton: X post on Dec 1, "Our entire district stands with Liang Jie Chai". He had been listed as silent. 0 to 10.
- Eichenstein (new, Assembly District 48): X post on Dec 5 about the attack "in our neighborhood". 8. See decision 3.
- Lester Chang (new, Republican, Assembly District 49) and Chan: Fox News reported on the morning of Dec 12 that their offices co-hosted the station vigil with the family. Recorded as unverified until a report confirms it took place.
- X accounts: Mitaynes (@marcelaforny), Sutton (@SenatorSutton), Avilés (@CMAlexaAviles and @alexaforcouncil), Reynoso (also @AntonioReynoso). Officials can now have more than one account. Avilés posted nothing about the case.
- Velázquez: the note now cites the Dec 8 event; the earlier "9:09 PM" was the post time in Pacific time.

Code fixes:

- The name check matches whole words, so "Won" no longer matches "won't".
- A checker's "unsupported" overall verdict now flags the claim even when it lists no specific issue.
- The weekly audit fetches each source once (the letter PDF was fetched 31 times), applies the same independence check as the daily run, and does not treat harm as a response.
- An unexpected model stop or unreadable answer is recorded as a failed check instead of stopping the run.
- `promote` rejects an unknown kind, a malformed date, or a date outside the attack-to-found window before writing anything.
- The page marks scores reduced by Harm in the bar, says speed does not apply to Raised first, and labels officials whose only record is their own claim.

### Source policy widened

- News outlets are now accepted regardless of political lean; the list includes Fox News, the New York Post, the Daily Wire and the Washington Examiner alongside MSNBC, HuffPost and The Guardian.
- Check: no existing record changes score from this.

## Open items

- `zhuang-5` (claim): Zhuang credits the march with the NYPD and National Guard deployments. Score only if independent reporting agrees.
- `menin-3`: Liang-named AAPI funding has no stated amount. Upgrade to an outcome when the allocation is published.
- `meng`: she says her Dec 5 remarks were taken out of context. The outside review quotes her blaming federal cuts to youth violence prevention, law enforcement and translation services, but gave no source; find it. Policy criticism is not harm under the methodology.
- `mamdani-6`: re-check in March 2027 whether the quarterly meetings happened.
- `gillibrand`: nothing found on X, in news coverage, or on her press page.
- Mayor's office news archive for Nov 25 to Dec 7 did not render; re-check nyc.gov for an official statement.
- Removed Dec 12: a Wikipedia-only report of visa help from Jeffries. Re-add only if an accepted source confirms it. (Schumer and Reynoso are now confirmed and scored.)
- `jeffries`: Meng's Dec 8 release says he joined the House moment of silence. Not recorded, because joining adds no points beyond his Dec 4 statement; decide whether it should appear in his timeline.
- `chan-2`, `chang-1`: confirm the Dec 12 vigil took place with their participation, from a news report after the event. Chang also reportedly plans to rename a public safety bill for Liang ("Jacky's Safety Bill"); find the bill and an accepted source.
- Liang's home: Chang's remarks (in a Chinese-language X post) describe him as the Assembly member for the district where Liang lived. If an accepted source confirms it, mark Chang expected.
- New York Post (Dec 12) reports Mamdani rejected Menin's request to hire more NYPD officers. Found by the first collection run; not yet reviewed.

## Rubric questions

- `gonzalez-2`: does doing the office's core duty (prosecuting) earn full outcome credit?
- `trump-1` and `mamdani-3`: the same visa result is credited to both. How should credit be shared?
- Should "Raised first" also apply within a later part of a story, for example to Wilson for being first to push back on Banks?
- Should commitments lose points if they lapse?
- Should scores be judged against what each office can actually do, beyond the current office multiplier?

## Daily pipeline

- The first collection ran on Dec 12: 27 case articles from outlets across the spectrum and 7 official press releases; 1 opinion piece was filtered out.
- Extraction has not run yet; it needs an Anthropic API key. Until then there are no candidates to review.
- X is not read by the pipeline yet; X posts come in through reviewers.
- Not covered by feeds: the Daily News and The Guardian block automated feed reads, World Journal has no public feed, and the NY Senate site blocks automated requests.

## Photos

- Portraits are 240 px squares in `img/`; each official's `photo` field records the source page and license.
- From official websites (35): most Council members, the mayor, DA, AG, comptroller, Brooklyn BP, members of Congress with usable portraits, Assembly members, Trump and Wu.
- From Wikimedia Commons (13), credited with author and license: Hochul, Meng, Velázquez, Williams, Gillibrand, Ocasio-Cortez, Krishnan, Nadler, Hoylman-Sigal, Kristen Gonzalez, Bottcher, Liu, Chan.
- Reasons for Wikimedia among the new ones: the NY Senate site blocks automated requests (Gonzalez, Bottcher, Liu); Hoylman-Sigal's official image has no portrait; Krishnan's Council photo is centered on someone else; Nadler's official image has banner text.
- Group-photo crops for Wilson, Ung and Hankerson were checked against their Wikimedia portraits to confirm identity.
- No photo yet: Sairitupac (member-elect, no official page or Wikimedia portrait).
- Malliotakis's official photo includes her dog; swap for a formal portrait if preferred.
- The memorial portrait of Jacky Liang (`img/jacky-liang.jpg`) needs the family's permission before the site is public.

## Still to set up

The site is live at https://jackyindex.github.io, with GitHub Pages, GoatCounter and the private evidence repository in place.

- Set up Claude API sign-in for the daily job (Workload Identity Federation, see README) and save its IDs as repository variables.
- Add the `EVIDENCE_TOKEN` secret (a fine-grained token with contents read and write on `jk-index-evidence` only).
  The daily and weekly jobs fail without it, so copies are never silently lost.
- Require one approving review on pull requests, so every promoted record has a second reviewer.
