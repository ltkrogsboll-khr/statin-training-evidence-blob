# 01 Search

**Status, 2026-12-25:** the focused search is run and its hits are in [`references/`](../../references/), waiting for screening. The
full search is a draft: its hits have been counted, nothing is imported.

Finds references that combine a statin with exercise, training or fitness. There is no limit on species, language, date
or publication type.

## First step: a focused search
A small first batch, so that a problem in screening shows up before the full search is paid for. PubMed only, with a
statin in the **title** and a training or fitness term in the title or abstract. It leaves out MeSH terms, the general word
"exercise" and physical activity.

- **218 hits on 2026-12-25**: 182 new to the blob and 36 found again. All are also in the full search below.
- It finds 36 of the 39 known references that have a PMID. It misses West 2011 (title says "low-density lipoprotein
  lowering"), and Katsiki 2020 and Miller 2020 (no training or fitness term it looks for).
- Because the statin must be in the title, it favours studies about statins over those where statin use is a side
  finding. The full search picks those up.

`python pipeline/01_search/search.py focused` runs it, without calling a model. A row for each run goes to
[`searches.csv`](../../data/01_search/searches.csv) and its hits to [`hits.csv`](../../data/01_search/hits.csv). The query is
`focused` under `search` in [`config/default.yaml`](../../config/default.yaml).

# The full search

## Hits on 2026-12-25

| Source | What it adds | Hits |
|---|---|---|
| PubMed | main source | 2,938 |
| Europe PMC, without PubMed records | preprints (46), theses and others | 90 |
| ClinicalTrials.gov | registered trials with a statin as an intervention | 83 |

Not deduplicated between sources.

## Checks
- **Known references:** the PubMed search finds all 39 references in the blob that have a PMID. This is a weak test, since
  many of them came from a similar PubMed search.
- **Reference lists:** 8 reviews in the blob had a reference list in Europe PMC (Gadowski 2019 had none). Of the papers they
  cite with a statin or "reductase" in the title, an almost identical, slightly narrower version of the PubMed search missed 188.
  Judged by title only, by Claude, these are about muscle symptoms, mitochondria, coenzyme Q10, vitamin D and statin
  safety, not exercise or fitness. Cited papers without a statin in the title were not checked.

## PubMed
The lines after `AND` are exercise, training, fitness, oxygen uptake and physical activity.

```
(statin[tiab] OR statins[tiab] OR atorvastatin[tiab] OR simvastatin[tiab] OR rosuvastatin[tiab] OR pravastatin[tiab] OR fluvastatin[tiab] OR lovastatin[tiab] OR pitavastatin[tiab] OR cerivastatin[tiab] OR mevastatin[tiab] OR compactin[tiab] OR "HMG-CoA reductase inhibitor*"[tiab] OR "hydroxymethylglutaryl-CoA reductase inhibitor*"[tiab] OR "Hydroxymethylglutaryl-CoA Reductase Inhibitors"[Mesh] OR "Hydroxymethylglutaryl-CoA Reductase Inhibitors"[Pharmacological Action])
AND (
  exercis*[tiab] OR "Exercise"[Mesh] OR "Exercise Therapy"[Mesh] OR "Exercise Test"[Mesh] OR "Physical Conditioning, Animal"[Mesh]
  OR "physical training"[tiab] OR "endurance training"[tiab] OR "aerobic training"[tiab] OR "interval training"[tiab] OR "training adaptation*"[tiab] OR "training response*"[tiab] OR "cardiac rehabilitation"[tiab] OR "Cardiac Rehabilitation"[Mesh] OR treadmill*[tiab] OR "forced running"[tiab] OR swimming[tiab] OR "wheel running"[tiab] OR athlet*[tiab] OR "Athletes"[Mesh]
  OR "cardiorespiratory fitness"[tiab] OR "physical fitness"[tiab] OR "aerobic fitness"[tiab] OR "Physical Fitness"[Mesh] OR "aerobic capacity"[tiab] OR "functional capacity"[tiab] OR "running capacity"[tiab] OR "endurance capacity"[tiab] OR "physical performance"[tiab] OR "walking distance"[tiab] OR "walk test"[tiab]
  OR VO2[tiab] OR VO2max[tiab] OR VO2peak[tiab] OR "V O2"[tiab] OR "oxygen uptake"[tiab] OR "oxygen consumption"[tiab] OR "oxygen pulse"[tiab] OR "Oxygen Consumption"[Mesh]
  OR "physical activity"[tiab] OR "physically active"[tiab]
)
```

## Europe PMC
Every term is searched in title and abstract (`TITLE:x OR ABSTRACT:x`), with `NOT SRC:MED` to leave out PubMed records.

```
(statin OR statins OR atorvastatin OR simvastatin OR rosuvastatin OR pravastatin OR fluvastatin OR lovastatin OR pitavastatin OR cerivastatin)
AND (exercise OR exercising OR "physical training" OR "endurance training" OR "aerobic training" OR "interval training" OR "cardiac rehabilitation" OR treadmill OR "wheel running" OR athletes OR "cardiorespiratory fitness" OR "physical fitness" OR "aerobic capacity" OR "functional capacity" OR "exercise capacity" OR VO2max OR VO2peak OR "oxygen uptake" OR "oxygen consumption" OR "physical activity" OR VO2 OR "physical performance" OR "walking distance" OR "walk test" OR swimming OR "running capacity" OR "endurance capacity" OR "forced running")
```

## ClinicalTrials.gov
```
AREA[InterventionName](statin OR statins OR atorvastatin OR simvastatin OR rosuvastatin OR pravastatin OR fluvastatin OR lovastatin OR pitavastatin OR cerivastatin)
AND (exercise OR "aerobic training" OR "physical training" OR "cardiorespiratory fitness" OR "oxygen uptake" OR VO2max OR "aerobic capacity")
```

## Not covered
- **Statins and muscle or mitochondria, without exercise or fitness terms:** 5,798 more in PubMed. Some bear on the claim
  through its proposed mechanism.
- **Embase, SPORTDiscus and other subscription databases**, and other trial registries.
- **Studies where the statin is only in the full text**, for example a training trial that reports statin users as a
  subgroup.

## To decide
1. **Physical activity terms.** They alone bring in 457 of the PubMed hits, and none of 20 drawn at random looked relevant by
   title. All 39 known references are found without them.
2. **Statins and muscle or mitochondria:** as a second search, or not at all.
