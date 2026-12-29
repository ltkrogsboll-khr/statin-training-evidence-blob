# Opus's rows compared with the papers

**2026-12-29.** A Claude agent that had not taken part in the pilot compared Opus's rows with the PDFs, as part of a review of the plan
for the full run. It could see the pilot's results. It is from the same company as the extractor, and no person has checked its work.

**238 rows compared,** by their number in [`rows.csv`](opus-5-6/rows.csv):

| Paper | Rows | About |
|---|---|---|
| pmid-23583255 | f051 to f095 | results, adherence, LDL |
| pmid-34590057 | f086 to f166 | results, LDL, muscle symptoms |
| pmid-31875915 | f081 to f161 | results, LDL |
| pmid-31875915 | 31 others; the report doesn't number them | medication and flow of people |

Values read off a figure were judged by eye.

- **Wrong value, group, time, unit, sign or kind of spread:** none.
- **Debatable:** pmid-34590057-f132 has 37% as the rise within the exercise group. The paper words it against the controls.
- **Format:** pmid-31875915-f014 and f029 hold several values each, and the row added in the second look repeats f029.
- **Left out:** the bar for exercise with statin at baseline in Fig. 3B of pmid-34590057. Table 2 has the same number.
- **The 16 rows sent back:** Opus kept them all, and was right each time.
