# PRISMA flow as of 2026-12-26

Drawn by `python pipeline/references.py flow` from the files in [`references/`](../references/). Don't edit by hand.

```mermaid
flowchart TB
  DB["<b>Databases and registers</b><br/>first found here: 182<br/>found again: 36"]
  OT["<b>Other sources</b><br/>first found here: 40<br/>found again: 0"]
  ALL["<b>References</b><br/>222"]
  SW["Awaiting screening<br/>1"]
  SX["Out of scope<br/>(excluded at screening)<br/>77"]
  SS["Listed separately: the groups<br/>differ in more than the exposure<br/>5"]
  SR["No own data, used for<br/>finding missed studies<br/>42"]
  ON["<b>Sent on</b><br/>97<br/>direct: 12<br/>provisionally direct: 8<br/>indirect: 72<br/>unresolved: 5<br/>skipped screening: 0"]
  AB["<b>On the abstract for now</b><br/>97<br/>awaiting full text: 97<br/>full text not retrieved: 0<br/>awaiting eligibility: 0"]
  EL["<b>Assessed for eligibility</b><br/>0"]
  UN["Unresolved<br/>5"]
  EX["Out of scope<br/>(excluded at eligibility)<br/>0"]
  RV["Found to have no own data<br/>0"]
  IN["<b>Included</b><br/>studies: 91<br/>reports: 92<br/>on the abstract: 92<br/>on the full text: 0"]

  DB --> ALL
  OT --> ALL
  ALL --> SW
  ALL --> SX
  ALL --> SS
  ALL --> SR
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
- "Out of scope" is what PRISMA calls excluded. The references stay here with their descriptions and the reason, and can
  come back if [what counts](../config/claim.yaml) is changed.
- Direct, provisionally direct and indirect are [defined here](../RULES.md). All three count as included on the abstract
  until the full text has been assessed. Direct does not mean good evidence.
- Several reports can be one study. Reports not yet linked to a study count as one each.
