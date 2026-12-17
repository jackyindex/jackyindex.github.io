# The Jacky Index - definition and methodology

Version 0.6, December 15, 2026.

## Definition

The Jacky Index measures how fast and how substantively an elected official acts when an Asian American is the victim of a serious violent attack in the community they serve.
It is built only from public, sourced records of what the official did.
It is scored per official, per incident, from −45 to 100.

The index is named for Jacky Liang (梁杰财), a chef killed on a Brooklyn subway in November 2026.

## What it measures

Response to specific incidents: did the official act, show up, and speak, and how quickly.

## What it does not measure

- General policy positions, voting records, or ideology outside a tracked incident.
- Party affiliation. Party is hidden by default and never affects the score.
- Whether an attack was legally a hate crime. Incidents qualify on the victim and the harm, not on a prosecutor's charging decision.
- Private conduct, intentions, or anything not on the public record.

## Which incidents are tracked

An incident is tracked when all of these hold:

1. The victim is Asian American or an Asian immigrant.
2. The attack caused death or serious injury.
3. It happened in a tracked jurisdiction (New York City for now).
4. It was reported by at least one accepted news outlet.

Reviewers decide inclusion and record the reason.

## Which officials are scored

**Expected to respond**: officials whose office covers where the incident happened or where the victim lived.
For New York City: the mayor, public advocate, comptroller, borough president, district attorney, the governor, attorney general, both U.S. senators, and the council member, state senator, assembly member and U.S. representative for the place of the attack and for the victim's home.
Districts for the place come from official maps.
The victim's home is usually private, so an official counts as representing it only when an accepted source says so, such as the official calling the victim a constituent.
When a source is unclear, the stricter reading applies, because public officials should be held to it:
- If an accepted source says an official represents the victim's district without saying whether that means the place of the attack or the victim's home, the official is expected.
- If an official publicly claims the victim as a constituent or the case as their own, in their own words on their website, their X account or in an accepted outlet, the official is expected.
Each expected official's record states why they are expected.
An expected official with no verified response is listed under "No public response found."
From day 14, an expected official with no verified action loses points once a reviewer confirms the search (see "No action" below).

**Others who respond** are scored for what they did but are never penalized for silence.

## The clock

Response time is counted in days from the date the incident became public: the date an accepted news outlet first named the victim.
That date is day 0.
An earlier report without the victim's name rarely reaches the community or officials, so the clock starts at the name.
Officials cannot respond to what has not been reported.
For Jacky Liang, day 0 is November 30, 2026, when ABC7 New York first named him.

## The score

Score = Action + Showed up + Words + Raised first − Harm − No action, floored at −45 and capped at 100.
The floor is the lowest score the rules can produce, harm (−30) plus the largest no-action deduction (−15), not a chosen number.

| Part | Maximum | How it is earned |
|---|---|---|
| Action | 70 | Sum of each action's base points × speed × office |
| Showed up | 20 | 10 per appearance × speed |
| Words | 10 | 10 × speed of the first public statement; later statements add nothing |
| Raised first | 10 | The earliest verified public response to the case, by any official |
| Harm | −30 | Applied once if any harmful conduct is verified |
| No action | −5 to −15 | Expected officials with no verified action by day 14, scaled by office, once a reviewer confirms the search |

### Action

An action uses a lever the official holds - the power of their office, a formal process, or their ability to mobilize people and institutions - and leaves something others can check.

| Kind | Base points | Examples |
|---|---|---|
| Outcome | 25 | Charges filed, officers deployed, funding released, a law signed, visas granted |
| Formal step | 15 | A bill introduced, a hearing called, a letter to prosecutors or federal authorities, an official request |
| Organized | 15 | Led a march or rally, or convened agencies and leaders in a public meeting (also counts as showing up) |
| Commitment | 5 | A specific public promise; upgraded to a step or outcome when delivered |

Posting a statement is not an action.
Attending an event someone else organized is not an action; it counts as showing up.
A joint letter is a formal step for its lead author; co-signing someone else's letter counts as words.

### Speed

Action, showing up and words are multiplied by how soon they happened after the victim was first named.
Raised first and harm are not.

| Days after first named | Multiplier |
|---|---|
| 0 to 3 | 1 |
| 4 to 7 | 0.75 |
| 8 to 14 | 0.5 |
| 15 or more | 0.25 |

#### Legislative window

A legislator can only file or amend a bill, or hold a hearing, when the legislature is in session.
The speed table above would score a bill filed on the first day of session at ×0.25 even when it was the fastest step the lawmaker could take.
So a legislator's formal step in the legislature itself (a bill introduced, pre-filed or amended, or a hearing held) counts at ×1 when it is dated from day 0 through 14 days after the legislature's first session day.
Bills pre-filed for the coming session count, since pre-filing is the earliest step available.
If the legislature is already in session on day 0, the normal speed table applies.

- What counts: a bill or amendment that is filed and public on the legislature's website, with a sponsor memo or bill text that names the incident or is reported by an accepted source as a response to it.
- What does not: a bill filed before day 0 and left unchanged (in New York a bill also dies at the end of the two-year session, so it must be filed again), co-sponsoring someone else's bill (a commitment, 5 points), or announcing a bill that is not yet filed (a commitment, upgraded when it is filed).
- A legislator whose qualifying step lands in the window clears the no-action deduction in full, not by half: waiting for the session is not inaction.
- The window is set per legislature, from its published calendar, and recorded in the case file.
  For the New York State Legislature in this case it runs from day 0 (November 30, 2026) through January 20, 2027, 14 days after its first session day on January 6, 2027 (the first Wednesday after the first Monday in January, NY Constitution Article XIII, Section 4).
- A reviewer marks such a record with the legislature it was filed in (`"legislative": "ny_state_legislature"` in the case file); validation checks that it is a formal step by a member of that legislature (state senators and Assembly members for New York).
- Expected state legislators still face the day-14 no-action deduction, since they can act outside the legislature (a letter, a hearing request, an event); the official's page says that a bill filed in the window lifts it in full.

### Office power

Officials with bigger levers must do more for the same points.
This multiplier applies to actions, showing up and words.
A visit or a post costs a mayor no more than it costs a council member, so it should not earn a mayor as much.

| Office | Multiplier |
|---|---|
| Executive: mayor, governor, president | 0.33 |
| Prosecutor: district attorney, attorney general | 0.5 |
| Everyone else | 1 |

### No action

Officials with power are expected to use it.
An official expected to respond who has no verified action (an outcome, a formal step, or an organized event) dated on or before day 14 loses points:

| Office | Deduction |
|---|---|
| Executive: mayor, governor, president | −15 |
| Prosecutor: district attorney, attorney general | −10 |
| Everyone else | −5 |

- Statements, appearances and commitments do not count as action.
- An action after day 14 lifts half the deduction, not all of it, so a late token letter does not erase it.
- It applies only after a reviewer has searched the official's website, official X account and news on or after day 14, found no action, and recorded the search with `python -m pipeline confirm-search <official> --by "Name"`.
  The daily pipeline does not read X and can miss in-person or community-outlet responses, so a gap in our own collection must never be scored as the official's silence.
- Until then the deduction is shown as pending.
- Officials who are not expected to respond are never deducted.

The deductions are deliberately smaller than one statement is worth for most offices, so the deduction marks inaction without swamping everything else.
Being expected to respond is a higher bar by design: an expected legislator who only posted can score below an unexpected one who posted and showed up.

### Powers of the office

Each expected official's page can list the main powers of their office that bear on responding to a violent attack, and which of them their verified actions used.
The lists are kept in `powers` in the data file, one per kind of office, not per person.
A list is shown only after a reviewer has checked it against the office's legal authority and set `reviewed` to true; until then it is a draft.
Lists differ in length, so the counts are not comparable across offices.
A reviewer tags an action with the power it used when promoting it (`--powers`); only actions can use a power.
The checklist does not change the score.

### Raised first

The official whose verified public response to the case came first, before any other official's, earns 10 points.
Officials whose first responses fall on the same earliest day share the credit; times of day are not compared.
Any kind of verified record counts: a statement, an appearance or an action.
Harmful conduct never counts as a response.
Unverified reports and the official's own claims do not count toward it.
It is not multiplied by speed or office: being first is the point.
If an earlier verified response is found later, the credit moves to that official.

### Bands

Each score is labeled with a band.
The bar for "Adequate" is defined in words first and then computed by the same rules as every score, so it cannot be set by looking at where officials land.

The minimum adequate response: within the first week, a public statement, one appearance (a vigil, rally or meeting with the family), and one formal step (a letter, hearing, bill or official request).
Scored on day 7 for an office with factor 1, that is 8 + 8 + 11 = 27 points.
A mayor or governor needs to use real powers to reach it, because the same package earns them about a third as much.

| Band | Score |
|---|---|
| Adequate | 27 or more |
| Minimal | 1 to 26 |
| No action | 0 or below: responded, but an expected official's no-action deduction outweighs it |
| No response | 0 or below: nothing verified, or harm |
| Not yet checked | An expected official with no verified response, before a reviewer has confirmed the search |

If the scoring rules change, the bar is recomputed from the same definition; the definition itself changes only with a new methodology version.

### Harm

Blaming the victim, downplaying the attack, or scapegoating the Asian American community.
Harsh words about a suspect are not harm toward the community.
Criticizing another official's or government's policy is not harm either.

## Evidence

### Accepted sources

1. The official's own government website.
2. The official's own X account.
   A post from any other account, including the official's staff or party, does not count.
3. Major news outlets with their own newsrooms, from across the political spectrum: left-leaning, right-leaning and center alike, including major Chinese-language papers.

Outlets are included regardless of political lean, so that no side's coverage is filtered out.
Only news reporting of what an official did counts as evidence; opinion columns and editorials do not.
A fact is scored on what happened (who did what, when), never on an outlet's framing of it.
Wikipedia and blogs are not accepted.
The accepted list is kept in `source_policy` in the data file.

### Record status

- **Verified**: confirmed in an accepted source. Scored.
- **Unverified**: not yet confirmed. Not scored.
- **Claim**: the official's own claim of credit for an outcome. Not scored unless an independent accepted source agrees.

A record without a date is not scored.

## Review

- A daily pipeline reads official press pages and the feeds of news outlets from across the political spectrum.
- It drafts candidate records with an AI model; a draft is never scored.
- Each draft is then checked by plain code (quote, name, date) and by a second, different AI model that sees only the source and the claim.
- A named reviewer checks each candidate against its source, then promotes it to a record or rejects it with a reason.
- Promoting a draft the checks flagged requires the reviewer's written reason, which is kept with the record.
- Every week, every scored record is checked again against its source, and expected officials with no response are reviewed to confirm someone was actually watching them.
- A second reviewer approves the change before it is published, so every scored record has two reviewers.
- Rejected candidates are kept with the reason.
- Anyone can suggest a source through the form linked on the page; a reviewer checks every suggestion the same way.
- Records found by hand go through the same checks: an accepted source, a date, and a quote copied word for word.
- Any official may submit a response, shown beside the records about them, by emailing jackyliangindex@gmail.com.
- Every change to a record or score is logged publicly with a date and reason.

## Timeline

The site also keeps a timeline of the case: every dated event from the attack onward, including people and groups the score does not cover.
Nothing on the timeline outside officials' records is scored.

- Officials' records appear on the timeline straight from the scored records, so the two never disagree.
- Other events are recorded in `data/timeline.json`: the case itself (charges, court dates, the funeral), agencies and officials who are not elected (police, transit, prosecutors, the U.S. Attorney General), community action (rallies, vigils, fundraising), NGOs and public figures.
- Media events are included only when they led to an action, such as a cancelled show or a letter from officials.
- Sources: the same accepted sources as for records.
  An NGO's or public figure's own website or X account is also accepted for that group's or person's own events, as an official's own website or X account is for theirs.
  An X post is accepted only from the account of the event's own actor.
- Each event aims for at least one English-language and one Chinese-language source, so readers of either language can check it.
  An event covered in only one language is still recorded, and the gap is listed until a source in the other language is found.
- Each source carries an excerpt copied word for word from it.
  A Chinese excerpt also carries an English translation, marked as ours.
- Each event has a date, a summary in English and Chinese, and a named reviewer before it joins the timeline.
  Sensitive events, such as claims about people charged as minors or about a public figure's conduct, need two different reviewers.
- Drafts are shown publicly as awaiting review, so anyone can confirm or correct them, or add a source.
  Public reviews inform the reviewers' decision; there is no vote, and a review does not publish an event by itself.
- A person is named only for what they did in public, such as speaking at a rally.
  Slurs and racist slogans are described, not repeated.
- Rumors and unsourced claims are not recorded.
- People charged in the case are named as the accepted sources name them.
  Liang's family appears only through what they or their lawyers have said publicly.

## Overall index

An official's overall index is the average of their scores across all tracked incidents where they were expected to respond or did respond.

## Known limitations

- The "became public" date is set by reviewers from the earliest accepted report naming the victim, and may be off by a day.
- Searches cover official websites, official X accounts and major news; a response made only in person or in a community outlet can be missed until someone submits it.
- The daily pipeline does not read X yet; X posts come in through reviewers.
- The victim's home address is usually private, so officials for the victim's home are known only when a source says so; some may be missing.
- The automatic checker is an AI model from the same family as the drafter and can share its blind spots.
  Its checks are advisory; a person decides every record.
- The pipeline reads each outlet's feed once a day, so a story that appears and leaves a feed within a day can be missed.
- The multipliers, point values and powers checklists are judgment calls, published here so they can be debated and changed.
- Version changes to this methodology will be logged, and past scores recalculated under the current version.

## Contact

Questions about the methodology, corrections, and offers to help: jackyliangindex@gmail.com.

## Version history

- 0.6, December 15, 2026:
  - Unclear sources are read strictly: an official whom an accepted source says represents the victim's district is expected, even when it does not say which place it means.
  - An official who publicly claims the victim as a constituent, or the case as their own, is expected on their own word.
- 0.5, December 15, 2026:
  - Legislative window: a legislator's bill (pre-filed bills included), amendment or hearing counts at full speed, and clears the no-action deduction in full, when filed from day 0 through 14 days after the legislature's first session day.
  - New band, No action: an official who responded but whose no-action deduction takes the score to 0 or below, so they are not labeled No response.

- 0.4, December 13, 2026:
  - The office multiplier applies to showing up and words as well as actions, and is stronger: mayor, governor and president ×0.33 (was 0.5), district attorney and attorney general ×0.5 (was 0.75).
  - Expected officials with no verified action by day 14 lose 5 to 15 points, scaled by office, once a reviewer has confirmed the search; a later action lifts half. Scores can go below 0, down to −45, the lowest the rules allow.
  - Bands: Adequate, Minimal, No response and Not yet checked, with the Adequate bar computed from a written minimum response.
  - Draft checklists of each office's powers, shown once reviewed against the office's legal authority.

- 0.3, December 12, 2026:
  - The clock starts when the victim is first publicly named (was: the first report of any kind).
  - "Expected to respond" covers both the place of the attack and the victim's home.
  - A joint letter is a formal step for its lead author and words for co-signers.
  - Harmful conduct never earns "Raised first".
  - Drafts are checked automatically and by a second AI model before review, and every scored record is re-checked weekly.
- 0.2, December 12, 2026:
  - Added 10 points for the first official to raise the case.
  - Score totals are capped at 100.
  - Scores are computed by the pipeline and published in data/scores.json.
- 0.1, December 12, 2026: first version.
