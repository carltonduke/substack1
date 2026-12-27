# Methodology: Russia-linked operations against the EU, 2022–2026

Figure: `figures/russian_operations_eu.png` (and `.svg`). Data as of 26 December 2026.

## What the figure claims

135 distinct, publicly reported operations against EU states or their nearby waters since 2022 have been linked to
Russia. 21 of 27 member states were affected. **This is not every hybrid attack.** No public source has that, and NATO told the
EBU there are no public records it can share. "Linked" also does not mean "proven".

## Sources

| Used for | Source | Licence |
|---|---|---|
| 2022–25: 122 operations | B. Schuurman, *Russian Operations Against Europe Dataset, 2022–2025*, v4.0, Leiden University / Harvard Dataverse, [doi:10.7910/DVN/TQ0FMQ](https://doi.org/10.7910/DVN/TQ0FMQ) | CC BY 4.0 |
| 2026: 13 operations | `data/raw/supplement_2026.csv`, compiled for this article; one source link per row | facts only |
| Drone context figure | European Observatory of Drone Incidents (L. Alaniz Pintos), [droneobservatory.eu](https://droneobservatory.eu), via [europe-hybrid-incidents](https://huggingface.co/datasets/sam-bot/europe-hybrid-incidents), commit `eb85b65` | CC BY 4.0 |
| Map | Natural Earth 1:50m | public domain |

Harvard Dataverse blocked scripted downloads, so the Leiden workbook came from a copy on
[GitHub](https://github.com/sarsaeroth/conflict). Its MD5 (`fe709b8e08fcb8835eda7a2b3079b436`) matches the checksum in a
[saved Dataverse API response](https://github.com/tryph0n/hybrid-tracker/blob/main/tests/fixtures/leiden_dataverse_files.json).

## What counts as an operation

**2022–25** follows Leiden's rules. A case is included if (a) authorities or politicians linked it to Russia, (b) it
fits a pattern of similar officially suspected cases, or (c) journalists found hard evidence. Foiled and planned
operations count. Cyberattacks count only with a physical effect. The author calls the data "speculative, likely to be
incomplete ... and subject to change".

**2026** is stricter: an EU state, a physical act or plot, and a named government, minister, service or prosecutor publicly linking it to
Russia. Column `strength` marks two weaker cases as `suspected`: the WB Electronics fire (no evidence
published) and the Vilnius Starlink arson attempt.

## Processing (`scripts/build_data.py`)

| Step | Rows |
|---|---|
| Leiden workbook, dated events | 146 |
| Merge 11 ongoing operations that the workbook repeats each year (e.g. Doppelganger ×4). The author's to-do note flags this double counting | −18 → 128 |
| Drop operations located only in the UK, Norway or Switzerland (`excluded_non_eu.csv`) | −6 → 122 |
| Add 2026 supplement | +13 → **135** |

- Merged operations are dated to their first year. The merge list is hand-made (`REPEATS` in the script).
- Multi-country operations count once in the total and once per EU country on the map, so country numbers add up to more than 135.
- Five Baltic/North Sea operations have no country in the source. They are shown "at sea" and not credited to a state.
- Groups: *Sabotage, arson, vandalism & violence* = Sabotage, Arson, Vandalism, Terrorism, Assassination (including attempts and
  plots); *Drones, spying on sites & airspace disruption* = Reconnaissance, Disruption; *Influence & coercion* = Influence operation, Disruptive
  immigration; *Purpose unclear* = Unknown.

## Limits to keep in mind when writing

1. **Do not claim a fall after 2024.** 2026 uses another method and is partial. By contrast, IISS found sabotage up 16% in the 12
   months to September 2026 ([The Insider](https://theins.press/en/news/300080)).
2. **Counts reflect reporting and openness**, not only Russian activity. No dots does not mean no attacks.
3. **The dots are not equal.** A sticker campaign and a parcel bomb each get one. Without the 34 influence and coercion cases, the total is 101.
4. **Some cases may be reclassified.** Leiden's author expects some of the autumn 2025 drone cases to be debunked.
5. **Source links:** nine Leiden operations have none in the workbook. The 2022–25 links were not re-checked one by one.
6. **The 2026 list relied on web searches in English**, so it surely misses cases. For most rows the cited page was opened; for the
   Riga arson, details also rest on search summaries. Check each link before publishing.
7. Russia denies involvement.

## Considered for 2026 and left out

- **Bulgaria, Starlink arson (9 Oct):** no official attribution to Russia found, only media reports of a German assessment.
- **Galați apartment block (29 May), other stray drones and airspace violations:** treated as spillover or overt military activity.
  Romania blamed Russia, but a Romanian general said it was not an attack on Romania.
- **Killing of Semyon Skrepetsky, Poland (15 Jun):** Tusk called it a "political murder"; no explicit official attribution found.
- **Slovak drone-plant plot, Finnish MPs' break-ins, November bomb threats, Pardubice arson:** suspicion only.
- **Black Sea shipping:** only the sinking of the *Khoryv*, which Romania blamed on Russia, is counted. Reports put the total at 18 ships.

## Why other totals differ

| Source | Count | Scope |
|---|---|---|
| [AP](https://www.adn.com/nation-world/2025/12/18/russia-is-trying-to-overwhelm-europe-with-its-sabotage-campaign-western-officials-say/) | 145 | All Europe to Dec 2025, blamed by Western officials, includes cyber |
| [ACLED](https://acleddata.com/report/testing-waters-suspected-russian-activity-challenges-europes-support-ukraine) | 190 | Jan 2022–Apr 2025, "suspected", includes non-EU |
| [EBU/SVT](https://balticsentinel.eu/8570914/russia-s-hybrid-attacks-in-europe-are-growing-more-dangerous-54-incidents-identified-in-six-months) | 54 | 1 Apr–15 Oct 2026 only, physical attacks and plots |

These overlap, so they must not be added together. ACLED's event data needs an account and EBU's is reserved for its members, so neither was
used. The Commons Library (CBP-12272), CSIS and CRS (R49134) reports blocked automated reading; the Commons timeline is the best
next check for missing 2026 cases.

## Reproduce

```
pip install -r requirements.txt
python scripts/build_data.py
python scripts/make_figure.py
```

`data/processed/operations_eu.csv` has one row per operation, with links and the original workbook row numbers.
In `context_drones_eu.csv`, the 214 are incidents from 2025–26 with `event_status` and `drone_presence` both `confirmed`; 6 of them list `RU` as actor.
