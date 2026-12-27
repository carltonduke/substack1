"""Turn the Leiden workbook + the 1991-2021 and 2026 supplements into one row per operation against the EU."""
import pathlib, re, warnings
import openpyxl, pandas as pd
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[1]
EU = """Austria Belgium Bulgaria Croatia Cyprus Czechia Denmark Estonia Finland France Germany Greece Hungary
Ireland Italy Latvia Lithuania Luxembourg Malta Netherlands Poland Portugal Romania Slovakia Slovenia Spain Sweden""".split()
SEA = {"Baltic Sea", "North Sea"}
GROUP = {"Reconnaissance": "Drones, spying on sites & airspace disruption", "Disruption": "Drones, spying on sites & airspace disruption",
         "Influence operation": "Influence & coercion", "Disruptive immigration": "Influence & coercion", "Unknown": "Purpose unclear"}
PHYS = "Sabotage, arson, vandalism & violence"
# Ongoing operations the workbook repeats once per year. Excel row numbers; the first is kept.
REPEATS = {"North Sea/Baltic seabed mapping": [2, 18, 47], "Doppelganger": [7, 17, 46, 114], "Children of War": [8, 20, 49],
    "German anti-war coalition": [10, 15], "Dam Square demonstrations": [19, 48, 115], "Voice of Europe": [24, 52],
    "Portal Kombat / Pravda": [26, 44, 110], "GPS jamming, Baltic/Black Sea": [28, 50, 116], "Schaffhauser campaign": [30, 41],
    "Wiktor Z. reconnaissance": [55, 113], "Storm-1516": [101, 111]}
canon = {r: rows[0] for rows in REPEATS.values() for r in rows}

ws = openpyxl.load_workbook(R / "data/raw/RussianOps_12JAN26.xlsx")["EventData"]
head = [c.value for c in ws[1]]; ops = {}; n_raw = 0
for i, row in enumerate(ws.iter_rows(min_row=2), 2):
    v = dict(zip(head, [c.value for c in row]))
    if not v["IncidentYear"]: continue
    n_raw += 1
    link = next((c.hyperlink.target for c in row if c.hyperlink and c.hyperlink.target), "")
    places = [p.strip().replace("The Netherlands", "Netherlands") for p in v["Where"].split(";") if p.strip()]
    k = canon.get(i, i); y = int(v["IncidentYear"])
    if k in ops:
        o = ops[k]; o["last_year"] = max(o["last_year"], y); o["workbook_rows"].append(i)
        o["places"] += [p for p in places if p not in o["places"]]; continue
    ops[k] = dict(source="Leiden v4", workbook_rows=[i], year=y, last_year=y, when=v["IncidentMonth"], places=places,
                  category=v["EventCategory"], what=re.sub(r"\s+", " ", v["What"]).strip(), attributed_by="see Leiden inclusion criteria",
                  strength="", source_url=link)
n_unique = len(ops)
for name in ("1991_2021", "2026"):
    for i, s in pd.read_csv(R / f"data/raw/supplement_{name}.csv", dtype=str).iterrows():
        y = int(s.date[:4]); places = s.countries.split(";")
        assert set(places) <= set(EU) and s.strength in ("attributed", "suspected") and s.source_url.startswith("http"), s.what
        ops[f"{name}-{i}"] = dict(source=f"{name.replace('_', '-')} supplement", workbook_rows=[], year=y, last_year=y, when=s.date, places=places,
                                  category=s.category, what=s.what, attributed_by=s.attributed_by, strength=s.strength, source_url=s.source_url)
out, dropped = [], []
for o in ops.values():
    eu = [p for p in o["places"] if p in EU]
    o["eu_countries"] = ";".join(eu); o["at_sea_only"] = not eu and set(o["places"]) <= SEA
    o["group"] = GROUP.get(o["category"], PHYS)
    (out if eu or o["at_sea_only"] else dropped).append(o)
    o["places"] = ";".join(o["places"]); o["workbook_rows"] = ";".join(map(str, o["workbook_rows"]))
d = pd.DataFrame(out).sort_values("year", kind="stable"); d.insert(0, "op_id", range(1, len(d) + 1))
d.to_csv(R / "data/processed/operations_eu.csv", index=False)
pd.DataFrame(dropped).to_csv(R / "data/processed/excluded_non_eu.csv", index=False)
bc = d.assign(country=d.eu_countries.str.split(";")).explode("country").query("country != ''")
bc = bc.groupby(["country", "group"]).size().unstack(fill_value=0); bc["total"] = bc.sum(axis=1)
bc.sort_values("total", ascending=False).to_csv(R / "data/processed/by_country.csv")
print(f"Leiden rows {n_raw} -> unique {n_unique} -> non-EU dropped {len(dropped)}; final {len(d)} ({d.source.value_counts().to_dict()})")
print(d.groupby(["year", "group"]).size().unstack(fill_value=0)); print(bc.sort_values("total", ascending=False))
print("EU states hit", len(bc), "| missing", sorted(set(EU) - set(bc.index)), "| sea only", d.at_sea_only.sum(), "| no url", (d.source_url == "").sum())
print("multi-country", (d.eu_countries.str.count(";") > 0).sum()); print("dropped:", [(o["places"], o["what"][:50]) for o in dropped])
