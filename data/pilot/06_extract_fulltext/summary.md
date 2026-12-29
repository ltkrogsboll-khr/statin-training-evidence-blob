# Pilot: extraction from full texts

Written by `extract_full_text.py`. What it means is for whoever reads the files.

| Model | Paper | Rows | Looked up | Sent back | Gaps | Quotes not found |
|---|---|---|---|---|---|---|
| opus-5-6 | pmid-23583255 | 114 | 65 | 1 | 0 | 0 |
| opus-5-6 | pmid-34590057 | 194 | 136 | 0 | 20 | 25 |
| opus-5-6 | pmid-31875915 | 182 | 135 | 15 | 1 | 31 |
| fable-5-2 | pmid-23583255 | 110 | 62 | 0 | 2 | 0 |
| fable-5-2 | pmid-34590057 | 186 | 133 | 4 | 10 | 61 |
| fable-5-2 | pmid-31875915 | 172 | 132 | 16 | 0 | 53 |

## Errors put in

| Kind | Put in | Caught |
|---|---|---|
| wrong number | 9 | 8 |
| groups swapped | 9 | 8 |
| times swapped | 9 | 7 |
| wrong kind of spread | 9 | 8 |
| wrong sign | 9 | 8 |
| wrong tag | 9 | 9 |
| row removed | 6 | 4 |

## Where opus-5-6 and fable-5-2 differ

| In | Places |
|---|---|
| only one has it | 45 |
| time | 13 |
| spread | 10 |
| field | 1 |
| arm | 1 |

## Right answers

| List by | Model | As expected | Of |
|---|---|---|---|
| gpt-6-3-astra | opus-5-6 | 62 | 63 |
| gpt-6-3-astra | fable-5-2 | 61 | 63 |
| opus-5-6 | opus-5-6 | 46 | 46 |
| opus-5-6 | fable-5-2 | 46 | 46 |

## Cost

At list prices, from the tokens used.

| Step | Model | Calls | Cost |
|---|---|---|---|
| extract | opus-5-6 | 3 | $1.06 |
| extract | fable-5-2 | 3 | $2.12 |
| look up | haiku-5-5 | 27 | $0.19 |
| look up | gpt-6-luna | 27 | $0.11 |
| gaps | haiku-5-5 | 27 | $0.12 |
| gaps | gpt-6-luna | 27 | $0.07 |
| second look | opus-5-6 | 3 | $0.30 |
| **All** | | 117 | **$3.98** |
