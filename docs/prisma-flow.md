# PRISMA flow as of 2026-12-26

Drawn by `python pipeline/references.py flow` from the files in [`references/`](../references/). Don't edit by hand.

```mermaid
flowchart TB
  DB["<b>Databases and registers</b><br/>first found here: 182<br/>found again: 36"]
  OT["<b>Other sources</b><br/>first found here: 40<br/>found again: 0"]
  ALL["<b>References</b><br/>222"]
  SW["Awaiting screening<br/>1"]
  SX["Excluded at screening<br/>42"]
  ON["<b>Sent on</b><br/>179<br/>clear includes: 92<br/>unresolved: 87<br/>skipped screening: 0"]
  AB["<b>On the abstract for now</b><br/>179<br/>awaiting full text: 179<br/>full text not retrieved: 0<br/>awaiting eligibility: 0"]
  EL["<b>Assessed for eligibility</b><br/>0"]
  UN["Unresolved<br/>87"]
  EX["Excluded at eligibility<br/>0"]
  RV["Reviews, used for<br/>citation searching<br/>0"]
  IN["<b>Included</b><br/>studies: 91<br/>reports: 92<br/>on the abstract: 92<br/>on the full text: 0"]

  DB --> ALL
  OT --> ALL
  ALL --> SW
  ALL --> SX
  ALL --> ON
  ON --> AB
  ON --> EL
  AB --> UN
  AB --> IN
  EL --> IN
  EL --> EX
  EL --> RV
```

## Reading it
- Each reference is counted once, where it was first found. "Found again" is what PRISMA calls duplicates.
- "Awaiting" is work not done yet.
- A clear include counts as included on its abstract until its full text has been assessed.
- Several reports can be one study. Reports not yet linked to a study count as one each.
