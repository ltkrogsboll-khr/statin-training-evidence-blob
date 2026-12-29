# How deeply each paper has been read

Drawn by `python pipeline/update.py`. Don't edit by hand.

![One square per paper, by how deeply it has been read](reading-depth.svg)

101 papers. Not shown: 120 references that are out of scope or have no data of their own, and 1 waiting for screening. The papers come from 1 database search and other sources, so there can be more that have not been found.

- **Abstract:** no means that only the title was found.
- **PDF:** the author has it. The files are not in the repository; [`fulltext.csv`](../../data/04_retrieve/fulltext.csv) lists them.
- **From the abstract:** what was extracted from it, [in detail or in short form](../../pipeline/06_extract/methods.md).
- **From the full text:** in a pilot means that the values are in [`data/pilot/`](../../data/pilot/), and not yet among the blob's own. [How precise that extraction is](../full-text-precision.md).

## Direct: 11

| Paper | Abstract | PDF | From the abstract | From the full text |
|---|---|---|---|---|
| [Mikus 2013](https://pubmed.ncbi.nlm.nih.gov/23583255/) | yes | yes | in detail | in a pilot |
| [Morales-Palomo 2020](https://pubmed.ncbi.nlm.nih.gov/31875915/) | yes | yes | in detail | in a pilot |
| [Slade 2021](https://pubmed.ncbi.nlm.nih.gov/34590057/) | yes | yes | in detail | in a pilot |
| [Wittke 1999](https://pubmed.ncbi.nlm.nih.gov/10368879/) | yes | no | in detail | no |
| [Kelly 2016](https://pubmed.ncbi.nlm.nih.gov/27395348/) | yes | no | in detail | no |
| [Singla 2017](https://pubmed.ncbi.nlm.nih.gov/28233459/) | yes | no | in detail | no |
| [Zanetti 2020](https://pubmed.ncbi.nlm.nih.gov/31834252/) | yes | no | in detail | no |
| [Allard 2021](https://pubmed.ncbi.nlm.nih.gov/34794683/) | yes | no | in detail | no |
| [Kuhlman 2022](https://pubmed.ncbi.nlm.nih.gov/34891216/) | yes | no | in detail | no |
| [Alvarez-Jimenez 2023](https://pubmed.ncbi.nlm.nih.gov/36394519/) | yes | no | in detail | no |
| [Baptista 2026](https://pubmed.ncbi.nlm.nih.gov/42347439/) | yes | no | in detail | no |

## Provisionally direct: 7

| Paper | Abstract | PDF | From the abstract | From the full text |
|---|---|---|---|---|
| [König 2005](https://pubmed.ncbi.nlm.nih.gov/16385847/) | yes | no | in detail | no |
| [Shin 2006](https://pubmed.ncbi.nlm.nih.gov/17106138/) | yes | no | in detail | no |
| [Jiang 2014](https://pubmed.ncbi.nlm.nih.gov/25151031/) | yes | no | in detail | no |
| [Baptista 2018](https://pubmed.ncbi.nlm.nih.gov/30137683/) | yes | no | in detail | no |
| [Zanetti 2020](https://pubmed.ncbi.nlm.nih.gov/33124791/) | yes | no | in detail | no |
| [Saillant 2021](https://pubmed.ncbi.nlm.nih.gov/33600874/) | yes | no | in detail | no |
| [Costa 2021](https://pubmed.ncbi.nlm.nih.gov/34495217/) | yes | no | in detail | no |

## Unresolved: 5

| Paper | Abstract | PDF | From the abstract | From the full text |
|---|---|---|---|---|
| [Ur 2001](https://pubmed.ncbi.nlm.nih.gov/11705835/) | **no** | no | no | no |
| [Rengo 2014](https://pubmed.ncbi.nlm.nih.gov/24657681/) | **no** | no | no | no |
| [Qureshi 2015](https://pubmed.ncbi.nlm.nih.gov/26126054/) | **no** | no | no | no |
| [Wu 2020](https://pubmed.ncbi.nlm.nih.gov/32941236/) | **no** | no | no | no |
| [Allard 2023](https://pubmed.ncbi.nlm.nih.gov/38205350/) | **no** | no | no | no |

## Listed separately: 5

| Paper | Abstract | PDF | From the abstract | From the full text |
|---|---|---|---|---|
| [Allemann 2005](https://pubmed.ncbi.nlm.nih.gov/16079640/) | yes | no | in detail | no |
| [West 2011](https://pubmed.ncbi.nlm.nih.gov/21867844/) | yes | no | in detail | no |
| [Hiatt 2010](https://pubmed.ncbi.nlm.nih.gov/20212073/) | yes | no | no | no |
| [Toyama 2012](https://pubmed.ncbi.nlm.nih.gov/22829944/) | yes | no | no | no |
| [Liu 2020](https://pubmed.ncbi.nlm.nih.gov/32173640/) | yes | no | no | no |

## Indirect: 73

| Paper | Abstract | PDF | From the abstract | From the full text |
|---|---|---|---|---|
| [Nugent 1993](https://pubmed.ncbi.nlm.nih.gov/12959299/) | yes | no | in detail | no |
| [Phillips 2004](https://pubmed.ncbi.nlm.nih.gov/15488882/) | yes | no | in detail | no |
| [Guazzi 2007](https://pubmed.ncbi.nlm.nih.gov/17537152/) | yes | no | in detail | no |
| [Chung 2008](https://pubmed.ncbi.nlm.nih.gov/17554242/) | yes | no | in detail | no |
| [Traustadóttir 2008](https://pubmed.ncbi.nlm.nih.gov/19424852/) | yes | no | in detail | no |
| [Parker 2013](https://pubmed.ncbi.nlm.nih.gov/23183941/) | yes | no | in detail | no |
| [Ye 2014](https://pubmed.ncbi.nlm.nih.gov/24998653/) | yes | no | in detail | no |
| [Taylor 2015](https://pubmed.ncbi.nlm.nih.gov/25545331/) | yes | no | in detail | no |
| [Ballard 2016](https://pubmed.ncbi.nlm.nih.gov/26738560/) | yes | no | in detail | no |
| [Asping 2017](https://pubmed.ncbi.nlm.nih.gov/28246888/) | yes | no | in detail | no |
| [Bahls 2017](https://pubmed.ncbi.nlm.nih.gov/28617869/) | yes | no | in detail | no |
| [Allard 2018](https://pubmed.ncbi.nlm.nih.gov/29040646/) | yes | no | in detail | no |
| [Morville 2019](https://pubmed.ncbi.nlm.nih.gov/31210648/) | yes | no | in detail | no |
| [Liu 2020](https://pubmed.ncbi.nlm.nih.gov/32571108/) | yes | no | in detail | no |
| [Ryan 2024](https://pubmed.ncbi.nlm.nih.gov/38385748/) | yes | no | in detail | no |
| [Novaes 2024](https://pubmed.ncbi.nlm.nih.gov/39149614/) | yes | no | in detail | no |
| [Eagles 1996](https://pubmed.ncbi.nlm.nih.gov/8735678/) | yes | no | short form | no |
| [Riegger 1999](https://pubmed.ncbi.nlm.nih.gov/10381299/) | yes | no | short form | no |
| [Mital 2000](https://pubmed.ncbi.nlm.nih.gov/10942168/) | yes | no | short form | no |
| [Mital 2000](https://pubmed.ncbi.nlm.nih.gov/11087217/) | yes | no | short form | no |
| [Trochu 2003](https://pubmed.ncbi.nlm.nih.gov/14613854/) | yes | no | short form | no |
| [Laufs 2004](https://pubmed.ncbi.nlm.nih.gov/14963675/) | yes | no | short form | no |
| [Yamada 2006](https://pubmed.ncbi.nlm.nih.gov/17170629/) | yes | no | short form | no |
| [Fisher 2007](https://pubmed.ncbi.nlm.nih.gov/17410478/) | yes | no | short form | no |
| [Lee 2008](https://pubmed.ncbi.nlm.nih.gov/18312772/) | yes | no | short form | no |
| [Castro 2008](https://pubmed.ncbi.nlm.nih.gov/18374881/) | yes | no | short form | no |
| [Lee 2009](https://pubmed.ncbi.nlm.nih.gov/18831711/) | yes | no | short form | no |
| [Liu 2009](https://pubmed.ncbi.nlm.nih.gov/19636689/) | yes | no | short form | no |
| [Bielecka-Dabrowa 2009](https://pubmed.ncbi.nlm.nih.gov/19946241/) | yes | no | short form | no |
| [Meex 2010](https://pubmed.ncbi.nlm.nih.gov/20465545/) | yes | no | short form | no |
| [Kerimkulova 2011](https://pubmed.ncbi.nlm.nih.gov/21183418/) | yes | no | short form | no |
| [Toyama 2011](https://pubmed.ncbi.nlm.nih.gov/21458815/) | yes | no | short form | no |
| [Bouitbir 2011](https://pubmed.ncbi.nlm.nih.gov/21852406/) | yes | no | short form | no |
| [Kwak 2012](https://pubmed.ncbi.nlm.nih.gov/22080086/) | yes | no | short form | no |
| [Kato 2012](https://pubmed.ncbi.nlm.nih.gov/22595892/) | yes | no | short form | no |
| [Muraki 2012](https://pubmed.ncbi.nlm.nih.gov/22653988/) | yes | no | short form | no |
| [Limprasertkul 2012](https://pubmed.ncbi.nlm.nih.gov/22661624/) | yes | no | short form | no |
| [Bouitbir 2012](https://pubmed.ncbi.nlm.nih.gov/22907227/) | yes | no | short form | no |
| [Kokkinos 2013](https://pubmed.ncbi.nlm.nih.gov/23199849/) | yes | no | short form | no |
| [Schroll 2013](https://pubmed.ncbi.nlm.nih.gov/23527830/) | yes | no | short form | no |
| [Ballard 2013](https://pubmed.ncbi.nlm.nih.gov/23958263/) | yes | no | short form | no |
| [Zhang 2014](https://pubmed.ncbi.nlm.nih.gov/24256699/) | yes | no | short form | no |
| [Kokkinos 2014](https://pubmed.ncbi.nlm.nih.gov/24436326/) | yes | no | short form | no |
| [Lee 2014](https://pubmed.ncbi.nlm.nih.gov/25378974/) | yes | no | short form | no |
| [Bonifacio 2016](https://pubmed.ncbi.nlm.nih.gov/25300705/) | yes | no | short form | no |
| [Henderson 2016](https://pubmed.ncbi.nlm.nih.gov/26988662/) | yes | no | short form | no |
| [D'Antona 2016](https://pubmed.ncbi.nlm.nih.gov/27245589/) | yes | no | short form | no |
| [Wong 2016](https://pubmed.ncbi.nlm.nih.gov/27694473/) | yes | no | short form | no |
| [Chogtu 2016](https://pubmed.ncbi.nlm.nih.gov/27721534/) | yes | no | short form | no |
| [Morel 2017](https://pubmed.ncbi.nlm.nih.gov/28202686/) | yes | no | short form | no |
| [Southern 2017](https://pubmed.ncbi.nlm.nih.gov/28207880/) | yes | no | short form | no |
| [Toyama 2017](https://pubmed.ncbi.nlm.nih.gov/28321063/) | yes | no | short form | no |
| [Arao 2017](https://pubmed.ncbi.nlm.nih.gov/28466409/) | yes | no | short form | no |
| [Shaya 2017](https://pubmed.ncbi.nlm.nih.gov/28716336/) | yes | no | short form | no |
| [Song 2018](https://pubmed.ncbi.nlm.nih.gov/29152896/) | yes | no | short form | no |
| [Tissier 2018](https://pubmed.ncbi.nlm.nih.gov/30011375/) | yes | no | short form | no |
| [Zou 2018](https://pubmed.ncbi.nlm.nih.gov/30203770/) | yes | no | short form | no |
| [Song 2018](https://pubmed.ncbi.nlm.nih.gov/30203771/) | yes | no | short form | no |
| [Godoy 2019](https://pubmed.ncbi.nlm.nih.gov/30169110/) | yes | no | short form | no |
| [Nonaka 2019](https://pubmed.ncbi.nlm.nih.gov/30536041/) | yes | no | short form | no |
| [Huang 2019](https://pubmed.ncbi.nlm.nih.gov/31201144/) | yes | no | short form | no |
| [Panajatovic 2020](https://pubmed.ncbi.nlm.nih.gov/31605661/) | yes | no | short form | no |
| [Seo 2020](https://pubmed.ncbi.nlm.nih.gov/32707695/) | yes | no | short form | no |
| [Mäkinen 2020](https://pubmed.ncbi.nlm.nih.gov/33295884/) | yes | no | short form | no |
| [Alturki 2021](https://pubmed.ncbi.nlm.nih.gov/33543410/) | yes | no | short form | no |
| [Fu 2021](https://pubmed.ncbi.nlm.nih.gov/33864447/) | yes | no | short form | no |
| [Zheng 2021](https://pubmed.ncbi.nlm.nih.gov/33891707/) | yes | no | short form | no |
| [Sanvee 2021](https://pubmed.ncbi.nlm.nih.gov/34111424/) | yes | no | short form | no |
| [Moschetti 2021](https://pubmed.ncbi.nlm.nih.gov/34256063/) | yes | no | short form | no |
| [Alvarez-Jimenez 2023](https://pubmed.ncbi.nlm.nih.gov/36809770/) | yes | no | short form | no |
| [Yu 2024](https://pubmed.ncbi.nlm.nih.gov/38582266/) | yes | no | short form | no |
| [Sakas 2026](https://pubmed.ncbi.nlm.nih.gov/41271519/) | yes | no | short form | no |
| [Jurišić 2026](https://pubmed.ncbi.nlm.nih.gov/42512884/) | yes | no | short form | no |
