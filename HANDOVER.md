# Handover: case timeline, steps 1 and 2 (Dec 16, 2026)

Branch `timeline-draft`, not pushed.
Remove this file before merging, as with earlier handovers.

## What changed

- A new data file, `data/timeline.json`, holds the case timeline: actors (agencies, NGOs, public figures, the family, community) and dated events.
  Nothing in it is scored.
  Officials' scored records will be merged into the timeline when the page shows it (step 3), so the timeline and the scores cannot disagree.
- Each event has one or more sources.
  A source has its URL, outlet, language (`en` or `zh`), a word-for-word excerpt and, for Chinese, our English translation.
- `pipeline/timeline.py` checks the file as part of `validate`:
  - unique ids, known categories, actors and statuses;
  - verified events need a reviewer and a Chinese summary;
  - only background events may be dated before the attack;
  - every source must be allowed by the source policy, or be the actor's own website or X account;
  - a Chinese excerpt needs an English translation.
- `python -m pipeline timeline-check` matches each excerpt against the saved copy of its source (exit 1 on a mismatch or a missing copy), and notes events that lack an English or a Chinese source (exit 0).
- `python -m pipeline save-source URL` saves one page into the evidence repo and records it in `data/sources/manifest.json`.
  Daily runs are unchanged.
- `METHODOLOGY.md` has a new "Timeline" section with the four decisions from Dec 16 and the language rule.
- `TODO.md` tracks the remaining timeline steps and two scoring decisions (Gonzalez's Dec 14 indictment, NYPD at 300).
- Tests: 52 pass, including the timeline rules; ruff is clean; `validate` is ok.

## Events to review

All 15 are drafts.
`ev-national-day` uses UCA's English name in the Chinese summary until a source gives its Chinese name.
To approve one, set `status` to `verified` and add `reviewer`.
The quotes are in `data/timeline.json`; every one matches its saved source.

| Date | Id | Category | Summary | Sources | Languages |
|---|---|---|---|---|---|
| 2026-04-16 | `ev-s9938` | background | State Sen. Stephen Chan introduced S9938, which treats specified crimes on public transportation as one degree more serious and creates a Class A-I felony for shoving or striking someone so they fall onto the tracks. After Liang's killing he said he would amend it. | NY Senate | en |
| 2026-12-09 | `ev-blanche-letter` | agency | U.S. Attorney General Todd Blanche wrote to Mayor Mamdani calling the added patrols insufficient and offering a surge of federal law enforcement. | The Daily Wire, NBC New York | en |
| 2026-12-10 | `ev-lawdept-girl` | agency | In Family Court, city prosecutors said the 15-year-old girl's actions instigated the assault. | Gothamist, World Journal | en+zh |
| 2026-12-10 | `ev-court-rally` | community | About a hundred people rallied outside Brooklyn Family Court as the two younger suspects appeared, calling for justice for Liang and attention to Asian Americans' rights. | Fox News, World Journal | en+zh |
| 2026-12-10 | `ev-jake-lang` | public_figure | Jake Lang, a far-right activist and pardoned January 6 defendant, spoke at the Family Court rally and held signs disparaging Black people; opponents confronted him, and some Chinese American supporters said he used the case for his own politics and drowned out their voices. | Fox News, World Journal | en+zh |
| 2026-12-11 | `ev-family-arrives` | case | Liang's family arrived in New York from China after expedited visas were approved. | Fox News, World Journal | en+zh |
| 2026-12-12 | `ev-gofundme` | community | The GoFundMe for Liang's family, started by his cousin Jiming Wu, passed $12 million, the platform's largest fundraiser of the year. | Washington Examiner, World Journal | en+zh |
| 2026-12-12 | `ev-national-day` | ngo | National Jacky Liang Day, coordinated by United Chinese Americans: rallies and vigils in more than 100 cities, including about 1,000 people at Los Angeles City Hall. | New York Post, New York Post, Sing Tao Daily | en+zh |
| 2026-12-12 | `ev-nan` | ngo | Rev. Al Sharpton and the National Action Network held a memorial for Liang with elected officials and called for unity. | Rep. Grace Meng press release, World Journal | en+zh |
| 2026-12-12 | `ev-vigil` | community | Thousands joined a candlelight vigil with Liang's family at the Fort Hamilton Parkway station, where he was attacked. | ABC7 New York, Sing Tao Daily | en+zh |
| 2026-12-12 | `ev-banks-postponed` | media | Sony Hall postponed Azealia Banks' Dec 14 show after backlash over her remarks about Liang's killing, following a letter from 31 elected officials. | ABC7 New York, amNY, World Journal | en+zh |
| 2026-12-13 | `ev-family-juvenile-law` | case | Liang's family called for changes to New York's juvenile justice laws, saying the 18-month maximum for the youngest defendant is not enough. | ABC7 New York, World Journal | en+zh |
| 2026-12-14 | `ev-family-lawyer` | case | After the 17-year-old's arraignment on murder charges in adult court, the family's lawyer Hugh Mo said they are not seeking vengeance but want changes on juvenile violence and public safety. | NBC New York | en |
| 2026-12-16 | `ev-nypd-300` | agency | The NYPD's extra subway deployment rose from 100 to 300 officers, the MTA chair said. | NBC New York | en |
| 2026-12-16 | `ev-safe-passage` | agency | Federal prosecutors and the FBI, with Police Commissioner Tisch, announced "Operation Safe Passage" to bring federal charges for subway attacks, framed as a response to Liang's killing. | amNY, World Journal | en+zh |

Points to check:

- `ev-jake-lang`: the Dec 10 Family Court rally speaker is Jake Lang, a far-right activist and pardoned January 6 defendant (Fox News; World Journal).
  World Journal reports that some Chinese American supporters said he used the case for his own politics and drowned them out.
  The summary describes his signs rather than repeating them; Fox News quotes them.
- `ev-banks-postponed`: sources differ on whether the show was postponed or cancelled; we say postponed, as ABC7 and World Journal do. The date is approximate.
- `ev-family-arrives`: the Chinese source is about Trump's remarks on Xi helping the relatives come; the English one is Mamdani's announcement.
- Four events have no Chinese source yet: `ev-s9938`, `ev-blanche-letter`, `ev-family-lawyer`, `ev-nypd-300`.

## Third outside review (Dec 16), addressed

- `ev-blanche-letter` was dated Dec 14, after the Dec 13 NBC story that reports it; now Dec 9, from The Daily Wire's report of the letter (published Dec 9).
- Decided Dec 16 by the project owner: people charged in the case are named as the news names them, so the planned rule against naming minors was dropped, with its check.
- `ev-s9938` now cites the bill's PDF, with the full text, instead of the script-rendered Senate page.
- `ev-nypd-300` actor changed from the MTA to the NYPD.
- `ev-national-day` is now an NGO event by United Chinese Americans, which organized it (New York Post, ABC7, Fox News).
- `timeline-check` no longer fails on language gaps alone.
- Empty strings are rejected in every timeline field.
- Officials' X posts are no longer accepted as sources for other actors' events; the methodology now says so.
- `save-source` no longer records failed fetches, and a repeat replaces the earlier entry.
- `TODO.md`: removed the stale Chan item; the Gonzalez and Mamdani decisions now carry the review's framing.
- The reviewer is credited in `README.md`.

## Open questions

- Eddie Thomas was named in the request for public figures; we found nothing linking him to the case. Who is he?
- Still to draft: the Dec 5 Brooklyn Bridge march, the Dec 10 Council hearing, the SoHo mural, Trump's remarks, the Family Court rulings, the funeral (Dec 18), act4us.org.

## Next steps

3. Page: a Timeline section with filters and an English/Chinese switch.
4. Daily routine: look for new events as well as new records.
5. Later: a separate, scored accountability view for NGOs.
