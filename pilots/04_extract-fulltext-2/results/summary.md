# Pilot: extraction from full texts

Written by `extract_full_text.py`. What it means is for whoever reads the files.

| Paper | Rows | Looked up blind | Sent back | Changed | Removed | Kept, disputed |
|---|---|---|---|---|---|---|
| pmid-23583255 | 136 | 72 | 1 | 0 | 0 | 1 |
| pmid-34590057 | 207 | 126 | 0 | 0 | 0 | 0 |
| pmid-31875915 | 196 | 130 | 6 | 0 | 0 | 6 |

## Errors put in

| Kind | Put in | Caught by the checks | Corrected by the second look |
|---|---|---|---|
| wrong number | 9 | 9 | 9 |
| groups swapped | 9 | 9 | 8 |
| times swapped | 9 | 8 | 7 |
| wrong kind of spread | 9 | 9 | 9 |
| wrong sign | 9 | 7 | 7 |
| wrong tag | 9 | 8 | 7 |

## Differences from the earlier extraction

Rows with a number: 336 then, 345 now.

| In | Places |
|---|---|
| only one has it | 65 |
| time | 16 |
| spread | 5 |
| field | 5 |
| arm | 1 |
| field, arm | 1 |

## Right answers

| List by | As expected | Of |
|---|---|---|
| gpt-6-3-astra | 62 | 63 |
| opus-5-6 | 45 | 46 |

## Cost

At list prices, from the tokens used.

| Step | Model | Calls | Cost |
|---|---|---|---|
| extract | opus-5-6 | 3 | $1.11 |
| look up | gpt-6-luna | 18 | $0.07 |
| second look | opus-5-6 | 5 | $0.63 |
| **All** | | 26 | **$1.82** |
