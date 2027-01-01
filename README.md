# IAMWhosWho

Co-authorship among seven integrated assessment modelling teams.

A circular co-authorship chart of seven integrated assessment model (IAM) teams, built from OpenAlex, 2016-2026:
GCAM, IMAGE, MESSAGE, REMIND, WITCH, COFFEE and AIM. Each arc is one team, each dot an author; links
inside an arc are within-team co-authorships, links through the centre are across-team co-authorships.

## Run

```
python -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python src/fetch.py      # OpenAlex -> data/works_final.json (about 20 requests)
.venv/bin/python src/analyse.py    # author assignment and links -> data/net.json
.venv/bin/python src/chart.py      # output/iam_coauthorship.pdf and .png
```

Without an API key OpenAlex shares a small free daily budget per IP address; `MAX_REQUESTS` caps the
calls, and `OPENALEX_API_KEY` uses your own key.

## Which papers count

All search strings are in `config.json`. A work counts for a team if:

1. one of its authors has the team's home institute in the affiliation (`raw_affiliation_strings.search`), and
2. its title or abstract mentions "integrated assessment", "IAM" or "IAMs" (`title_and_abstract.search`), or
   OpenAlex has no abstract for it and its full text names the model (`fulltext.search`, `has_abstract:false`).

Works counted per team (run of 2027-01-01):

| Team | "integrated assessment"/IAM in title or abstract | no abstract, model named in full text | kept |
|---|---|---|---|
| GCAM | 221 | 50 | 271 |
| IMAGE | 206 | 23 | 229 |
| MESSAGE | 434 | 27 | 461 |
| REMIND | 246 | 25 | 271 |
| WITCH | 186 | 19 | 205 |
| COFFEE | 112 | 4 | 116 |
| AIM | 177 | 24 | 201 |

1,227 different works in total.

What the rule leaves out: works that name the model in the title or full text but do not say
"integrated assessment" in the abstract (for example 337 GCAM, 117 IMAGE and 119 MESSAGE works). Searching
for the model name alone is not usable: "IMAGE" and "COFFEE" match thousands of unrelated works, and
"IAM" on its own also matches other uses of the abbreviation, which the affiliation filter only partly removes.

## Which authors belong to a team

qualifies for two teams goes to the one with more works. The chart shows a set total of authors around the
ring (`IAM_TOTAL`, default 240: the largest total whose names stay near full size and do not collide), shared
out in proportion to each team's member count; within a team, those with the most works at the home institute
are shown. Links need at least 2 shared works; the numbers cover all authors.
team, those with the most works at the home institute. Links need at least 2 shared works; the numbers cover all authors.

## Limits

- Affiliation strings stand in for team membership: large institutes (for example UFRJ, Kyoto University,
  PNNL, IIASA) include people who are not part of the modelling team.
- OpenAlex can split one person into several author records, or merge two people; no merging is done here.
- Full text is available for only part of the works in OpenAlex.
- Most across-team links come from multi-model papers with authors from four or more teams (about 80%).
