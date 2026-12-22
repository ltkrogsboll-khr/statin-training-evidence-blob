# PRISMA flow as of 2026-12-22

Drawn by `python pipeline/references.py flow` from the files in [`references/`](../references/). Don't edit by hand.

```mermaid
flowchart TB
  DB["<b>Databases and registers</b><br/>first found here: 0<br/>found again: 0"]
  OT["<b>Other sources</b><br/>first found here: 40<br/>found again: 0"]
  ALL["<b>References</b><br/>40"]
  SW["Awaiting screening<br/>40"]
  SX["Excluded at screening<br/>0"]
  FT["<b>Full text sought</b><br/>0<br/>of these, skipped screening: 0"]
  FW["Awaiting full text<br/>0"]
  FX["Full text not retrieved<br/>0"]
  EL["<b>Ready for eligibility</b><br/>0<br/>of these, without full text: 0"]
  EW["Awaiting eligibility<br/>0"]
  EX["Excluded at eligibility<br/>0"]
  RV["Reviews, used for<br/>citation searching<br/>0"]
  IN["<b>Included</b><br/>studies: 0<br/>reports: 0"]

  DB --> ALL
  OT --> ALL
  ALL --> SW
  ALL --> SX
  ALL --> FT
  FT --> FW
  FT --> FX
  FT --> EL
  EL --> EW
  EL --> EX
  EL --> RV
  EL --> IN
```

## Reading it
- Each reference is counted once, where it was first found. "Found again" is what PRISMA calls duplicates.
- The boxes below each bold box add up to it. "Awaiting" boxes are work not done yet.
- Several reports can be one study.
