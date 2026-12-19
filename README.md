# The Jacky Index

In memory of Jacky Liang (梁杰财), a 42-year-old chef attacked on a Brooklyn subway train on November 25, 2026, who died on December 4.

The Jacky Index measures how fast and how substantively an elected official acts when an Asian American is the victim of a serious violent attack in the community they serve.
It is built only from public, sourced records, scored up to 100 per incident, regardless of party.

**See the scorecard: <https://jackyindex.github.io>**
It is served by GitHub Pages from the `main` branch, so every merged change to the data goes live.
Visits are counted with [GoatCounter](https://www.goatcounter.com), which sets no cookies and keeps no personal data; the count runs only on that address.

## Credit

The idea comes from Michael Anti ([@mranti](https://x.com/mranti)).
In a [post on December 12, 2026](https://x.com/mranti/status/2131955467656261870), after Jacky Liang's death, he proposed that every politician should have a "Jacky index" measuring their attitude toward Chinese Americans and respect for their values: whether, under that politician's policies, Chinese American children can grow up safe, healthy and equal.
He argued that voters should judge politicians by this rather than only by party, and that the index should be built by Chinese Americans living in the US.
This project is an independent attempt at part of that idea: it scores how officials respond when an Asian American is attacked.
Michael Anti is not responsible for its data or methods.

### Suggestions adopted

Thank you to everyone whose suggestions changed the index.
When we adopt a suggestion, we credit it here.

- [@yuqianyi1001](https://x.com/yuqianyi1001), [@Mona321654987](https://x.com/Mona321654987) and [@NaomiPe45591225](https://x.com/NaomiPe45591225) argued that Trump was scored too low.
  A recheck found his December 10 executive order, added on December 15, 2026.
- [@tweetShanghai](https://x.com/tweetShanghai) suggested covering NGOs with "Asian" branding, and [@GDuckula](https://x.com/GDuckula) asked to add more people and organizations.
  Both shaped the timeline of the case, which includes NGOs and public figures (see "The case timeline").
- Two outside reviews of the code, data and methodology (December 15, 2026) led to methodology 0.5's handling of pre-filed bills and its office checks, the No action band, treating Hochul's fare-gate funding as a commitment, a fix to the daily job's sign-in, and the lead on Council Member Oswald Feliz's hearing.
- A third outside review (December 16, 2026) corrected the date of the Attorney General's letter, and led to the bill text for S9938, crediting United Chinese Americans for National Jacky Liang Day, and several fixes to the timeline checks.
- The public [Jacky Liang tracker](https://justoy.github.io/jacky-liang-tracker) pointed to many responses from members of Congress; each was checked against an accepted source before it counted.

Thanks also to [@mressen](https://x.com/mressen) (艾森 Essen) for sharing the index and bringing readers' feedback to it.

## The score

Score = Action + Showed up + Words + Raised first − Harm − No action − Finger-pointing − Asked, no reply, from −60 to 100.
Action, showing up and words are multiplied by speed and by office power (mayor or governor ×0.33, prosecutor ×0.5, others ×1).
Each score gets a band; "Adequate" (27 or more) is the score of a written minimum response, computed by the same rules.

| Part | Up to | Earned by |
|---|---|---|
| Action | 70 | Outcomes (25), formal steps (15), organizing (15), commitments (5) |
| Showed up | 20 | Vigils, rallies, meetings, visiting the family (10 each) |
| Words | 10 | The first public statement |
| Raised first | 10 | The earliest verified public response to the case, by any official |
| Harm | −30 | Blaming the victim, downplaying the attack, scapegoating the community |
| No action | −5 to −15 | Expected to respond, but no verified action by day 14 and a reviewer confirmed the search; more for bigger offices |

Talk is cheap: 70 of 100 points can only be earned by doing something.
Every part except Raised first is multiplied by speed, counted from the day the victim was first publicly named.
Everything except Raised first and Harm is also scaled by office power, so a mayor or governor must do more for the same points.
Once reviewed, each expected official's page lists the powers of their office and which ones they used.
The full definition is in [METHODOLOGY.md](METHODOLOGY.md).

## Sources

A record counts only if it cites one of these:

- the official's own government website,
- the official's own managed account on X, Bluesky, Facebook, Instagram, Threads or YouTube, once it is on record as theirs,
- a news outlet with its own newsroom, left-leaning, right-leaning or center, including major Chinese-language papers.

Opinion pieces, Wikipedia and blogs are not evidence.
The allowed outlets are listed in `source_policy` in the data file.

## How records are made

1. **Collect.** A daily job reads officials' press pages and the RSS feeds of news outlets across the political spectrum, and keeps a copy of every article it reads.
   Since December 19, 2026 it also keeps every feed and press page, so later days can be searched again; earlier feeds and press pages were not kept.
2. **Extract.** Claude Opus drafts candidate records from those pages.
3. **Verify.** Plain-code checks confirm the quote is in the source word for word, the official's name appears in it, and the date is possible.
   A second model, Claude Sonnet, then checks each draft on its own: it reads only the source and the claim, never the first model's reasoning, and answers separately whether it is the right person, whether it happened as described, on that date, and of that kind.
   Its evidence must also appear in the source word for word.
4. **Review.** A named reviewer, a person or an AI, checks each candidate against its source, then promotes it or rejects it with a reason.
   Flagged drafts are listed first, and promoting one requires a written reason.
   Each record's `review` field says who checked it, whether the second model ran, and any independent source.
   When the reviewer is an AI (`promote --ai`), a person signs off later: `python -m pipeline sign-off` lists what is waiting, and `python -m pipeline sign-off --by "Your Name" <record> ...` records it.
5. **Score.** Scores are computed from reviewed records only and written to `data/scores.json`, which the page displays.

Every week, an audit re-checks every scored record against its source with the same checks, lists expected officials with no response along with whether anything was actually watching them, and lists officials the model saw acting who are not tracked yet.
The audit changes nothing by itself; it opens a pull request for a person to act on.

The checks are advisory.
Two models from the same family can share blind spots, so a pass is not proof.
The second model needs an API key that is not set up yet, so it has not run so far.

Nothing a visitor does changes the data.
Anyone can suggest a source with the "Suggest a source" button on the page, which opens a short form; a reviewer checks every suggestion.

## Who is covered

The index covers any elected official who responded to the case, in New York or elsewhere.
Officials outside New York are not expected to respond, so they earn credit for what they did and never lose points for silence.

- **Office and place.** Every official has an `occupation` (the office), `elect: true` if not yet sworn in, and a `place`: `level` (federal, state, county or city), `state` (postal code), `county`, `city` and `district`, as far as each applies.
  `validate` refuses an official without them.
- **Own accounts.** X handles are in `x` and `x_also`; accounts elsewhere are in `accounts` as `host/handle`, such as `bsky.app/kim.senate.gov`.
  A post from an account not listed there is refused.

- **Drafts by hand.** The daily job reads only watched pages, so responses elsewhere are found by searching.
  Save each source with `save-source`, then add drafts with `draft FILE`, a JSON file with `candidates` and, for people not tracked yet, `officials`.
  A draft is refused unless its quote is in the saved copy word for word and its source is accepted.
- **New officials.** A proposed official stays in the candidate file and joins the index only when a reviewer promotes one of their drafts.
  A party listed as "To confirm" must be filled in before promoting.
- **Asked, no reply.** `data/inquiries.json` lists people whom an accepted outlet asked about the case and reported no reply from, or who were publicly called out for silence.
  Each entry also says what the person has said, because "did not respond" only describes what that outlet had heard by publication.
  Entries start as `draft` and need a named reviewer; reviewed ones are shown on the page.
  An unanswered question costs an official in office 5 points once; `answered` records how they did reply, which lifts it. Being called out is never scored.
- **Finger-pointing.** Kind `b`: a statement that only blames others. It costs 10 points once, unless the official also acted on the case; the test is in `METHODOLOGY.md`.
- **Score over time.** `scores.json` holds each official's `history`: the total at the end of every day it changed, from the same scoring code. The page's chart draws it and never computes a score itself.
- **Leads.** `data/leads.json` lists possible responses that could not be drafted: outlets outside the source policy, and pages that have to be opened in a browser. Posts that were read and add nothing are marked `closed`.
  Nothing in it is verified.
- **X.** X does not allow automated reading of posts, so the pipeline never fetches one.
  Each post is opened in a browser, and what was read is stored with `save-x` as a transcript: the account, the full text, the date (from the post's id), and who read it and when.
  Bluesky allows it, and `save-source` can save a Bluesky post.

## The case timeline

Besides the scores, the project keeps a timeline of the case from the attack onward: court dates, agencies, rallies and vigils, fundraising, NGOs, public figures, and media events that led to an action.
It is on the page under "Timeline of the case", with filters by category.
Officials appear there automatically from their verified records: each action and appearance, and each official's first statement, grouped by day.
Other events join the timeline once a reviewer has verified them.
Until then they are listed under "Awaiting review", where anyone can confirm or correct one with the "Confirm or correct" button (a GitHub form).
Nothing on the timeline outside officials' records is scored.
The rules are in `METHODOLOGY.md`, "Timeline".

- **Officials** appear on the timeline from their scored records, so the timeline and the scores never disagree.
- **Everything else** is an event in `data/timeline.json`, made by an actor (an agency, NGO, public figure, the family or the community).
- **Sources.** The accepted sources above, plus an NGO's or public figure's own website or X account for their own events.
  Each event aims for one English-language and one Chinese-language source.
  Every source carries an excerpt copied word for word, and a Chinese excerpt also carries our English translation.
- **Evidence.** Each source is saved to the evidence repo with `save-source`, and `timeline-check` confirms every excerpt is in its saved copy.
- **Review.** Events start as `draft`, shown under "Awaiting review" for anyone to confirm or correct.
  A named reviewer marks each one `verified` (`reviewer`), with summaries in English and Chinese.
  Events marked `sensitive` need a second, different reviewer (`second_reviewer`).
  Public reviews inform the decision; they never publish an event by themselves.

## English and Chinese

The whole page is in English and Chinese, with one English/中文 switch in the header (and one on the timeline).
The choice is remembered in the visitor's browser, and `?lang=zh` or `?lang=en` in a link opens the page in that language.
Chinese-language browsers open in Chinese by default.
The interface, the methodology, office titles and dates are translated in `index.html`.
Officials' record summaries, quotes and notes are still in English only, and the Chinese page says so; timeline events carry their own Chinese summaries.

## Repository layout

| Path | What it is |
|---|---|
| `index.html` | The page. It reads the two data files below. |
| `data/jacky-liang.json` | The evidence: incident, officials, records, scoring rules, source policy. Edited only through review. |
| `data/scores.json` | Generated scores. Never edit by hand. |
| `data/timeline.json` | The case timeline: events and the people and groups behind them, not scored. |
| `data/inquiries.json` | People asked about the case who, an outlet reported, did not answer. An unanswered question costs an official in office 5 points once, unless they answered later. |
| `data/leads.json` | Possible responses still to check by hand. Not verified. |
| `data/sources/manifest.json` | Pages saved by hand for timeline events, drafts and inquiries (`python -m pipeline save-source URL`); the copies are in the evidence repo. |
| `data/watch.json` | What the daily job reads: press pages, outlet feeds, model settings. |
| `data/runs/<date>/manifest.json` | What each daily run fetched. |
| `data/raw/` | Copies of source pages, by content hash. Not in this repository: see "Evidence copies". |
| `data/candidates/<date>.json` | Drafts from each run, with review decisions. |
| `data/audits/<date>.json` | Weekly audit reports. |
| `data/llm-cache/` | Every model response, keyed by a hash of its request. |
| `img/` | Official photos and the memorial portrait. Credits are in the data file. |
| `pipeline/` | The Python pipeline. |
| `tests/` | Tests, including locked expected scores. |
| `LICENSE`, `LICENSE-DATA.md` | Licenses for the code, and for the data and documentation. |
| `METHODOLOGY.md` | The definition of the index. |
| `TODO.md` | Open work, decisions waiting and rubric questions. |

## Running it

Requires Python 3.12 or later and [Poetry](https://python-poetry.org/).

```sh
poetry install --no-root
poetry run python -m pipeline daily            # collect, extract, verify, score, validate (today, New York time)
poetry run python -m pipeline pending          # candidates waiting for review, flagged ones first
poetry run python -m pipeline promote <id> --by "Your Name"
poetry run python -m pipeline promote <id> --by "Your Name" --override "why the flag is wrong"
poetry run python -m pipeline promote <id> --by "Your Name" --powers police,convene   # an action, tagged with the office powers it used
poetry run python -m pipeline confirm-search <official> --by "Your Name"   # searched website, X and news: no action found
poetry run python -m pipeline reject <id> --by "Your Name" --reason "why"
poetry run python -m pipeline score            # recompute data/scores.json
poetry run python -m pipeline validate         # check data, sources and scores
poetry run python -m pipeline audit            # weekly re-check of every scored record
poetry run python -m pipeline save-source <url> [<url> ...]  # save pages or Bluesky posts to the evidence repo
poetry run python -m pipeline save-x <file> --by "Your Name"  # store X posts read in a browser, as transcripts
poetry run python -m pipeline draft <file>     # add hand-made drafts, each citing a saved source
poetry run python -m pipeline timeline-check   # every timeline and inquiry excerpt against its saved page; notes events missing a language
```

Extraction calls the Claude API.
Locally, sign in with `ant auth login` or set `ANTHROPIC_API_KEY`; in GitHub Actions, the workflows sign in by Workload Identity Federation, so no key is stored.
Set it up in the Console under API keys, Connect workload, GitHub Actions, for this repository's `main` branch, then save the IDs it shows as repository variables `ANTHROPIC_FEDERATION_RULE_ID`, `ANTHROPIC_ORGANIZATION_ID`, `ANTHROPIC_SERVICE_ACCOUNT_ID` and, if the rule covers more than one workspace, `ANTHROPIC_WORKSPACE_ID`.

To view the page locally, serve the folder, for example with `python3 -m http.server`, and open `http://localhost:8000`.
Opening `index.html` as a file does not work, because the page loads its data with `fetch`.

## Reproducibility

- Every page the pipeline read is stored by its content hash (a fingerprint), so any day can be re-extracted from exactly what was fetched.
- Model responses are cached by request hash; `python -m pipeline extract --date <day> --offline` reproduces a past day without calling the API.
- Scores depend only on the reviewed records and the scoring rules in the data file, never on the clock.
- The model, prompt version and effort are recorded with every candidate file.
- `poetry.lock` pins every dependency.

## Evidence copies

The pages the pipeline reads belong to their publishers, so the copies are not published here.
This repository keeps each page's fingerprint (SHA-256) in `data/runs/<date>/manifest.json`; the copies themselves live in a private repository, `jk-index-evidence`.
Anyone given a copy can confirm it is the exact page that was read: the pipeline refuses a copy whose fingerprint does not match.

To work with the copies locally, clone the private repository into `data/raw/`:

```sh
git clone git@github.com:jackyindex/jk-index-evidence.git data/raw
```

Without it, scoring, validation and tests still work; re-extracting or re-verifying a past day does not, and says so.
The private repository also keeps the working files of large reviews in `reviews/<date>/`, so a review can be repeated or re-analyzed.
Feeds and press index pages are only fingerprinted, not kept; every article and post that mentions the case is kept.

The workflows check the private repository out into `data/raw/` and push new copies to it after each run.
They need a repository secret, `EVIDENCE_TOKEN`: a fine-grained token with read and write access to the contents of `jk-index-evidence` only.
Reviewers who need to see a source as it was read can be given read access to it.

## Development

```sh
poetry run pytest -q
poetry run ruff check . && poetry run ruff format --check .
```

`.github/workflows/ci.yml` runs these on every change, and `.github/workflows/daily.yml` runs the daily job and opens a pull request for review.

## Photos

Official photos come from each official's own website where possible.
Members of Congress use their official portraits, which are in the public domain, from [unitedstates/images](https://github.com/unitedstates/images).
Photos are cropped to a 240 × 240 square around the face.
Where a site blocks automated requests or has no usable portrait, the photo comes from Wikimedia Commons, credited with its author and license on the page.
The memorial portrait of Jacky Liang is used in his memory; it will be removed at the family's request.

## Contact and contributing

The Jacky Index is an open-source project, and we are happy to collaborate.
For questions, corrections, or to help, email [jackyliangindex@gmail.com](mailto:jackyliangindex@gmail.com).
To suggest a source, use the "Suggest a source" button on the page.
Pull requests are welcome; every change to a record goes through the same review as the daily pipeline.
To propose a scoring change or share a view, use [Discussions](https://github.com/jackyindex/jackyindex.github.io/discussions); posts there are their authors' own.
See [CONTRIBUTING.md](CONTRIBUTING.md) for what the site accepts.

## License

- Code (`pipeline/`, `tests/`, `index.html`, `.github/`): MIT, in [LICENSE](LICENSE).
- Data and documentation: CC BY 4.0, in [LICENSE-DATA.md](LICENSE-DATA.md).
- Not covered: officials' photos (each keeps its own license, listed in the data file), the memorial portrait of Jacky Liang, quoted excerpts, and the copies of source pages, which belong to their publishers and are kept privately.
