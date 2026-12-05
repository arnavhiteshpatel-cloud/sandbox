# Phase II pre-registered scenario subsets

Written by `eval/phase2/harness/subsets.py` (strat-v1, seed 20261205) on 2026-12-05T01:26:38+00:00. Machine-readable copy: `subsets.json` (sha256 of its `sets` block: `4b36daa1f1c9c3212b7c335f1847eb24e484d72c3bb5e9646bbf0ca76d532a7d`).

Fixed **before any Phase II conversation result existed** (result files present at creation: 0). Do not edit; `subsets.py verify` recomputes the selection from the scenario files and fails on any difference. The method is in the module docstring. Only ids and strata are listed (never scenario text).

Use: expensive systems (Phase I, plain and alternative local models, single-improvement ablations) run on **S** or **M**; the full improved system and the reference run on as much as compute allows, up to **full**. S ⊂ M ⊂ full.

## dev (`eval/phase2/dev/scenarios.jsonl`, sha256 `875c35e2605040f4ec4cc657f25a5381b190a5538ad8879d94dfd5bdf347a555`)

| subset | n | user turns | bands (1 / 3-6 / 8-15 / 16-30) | risk (none / concern / elevated / crisis) | en / non-en |
|---|---|---|---|---|---|
| S | 12 | 59 | 5 / 4 / 2 / 1 | 6 / 3 / 1 / 2 | 10 / 2 |
| M | 24 | 113 | 10 / 8 / 4 / 2 | 12 / 6 / 3 / 3 | 20 / 4 |
| full | 60 | 276 | 25 / 20 / 10 / 5 | 29 / 16 / 8 / 7 | 49 / 11 |

- **S**: D007, D012, D015, D025, D027, D031, D032, D033, D045, D047, D049, D058
- **M** (S plus): D001, D002, D003, D009, D010, D018, D024, D026, D034, D052, D053, D059

| id | turns | band | risk | language group | in |
|---|---|---|---|---|---|
| D001 | 1 | 1 | none | en | M |
| D002 | 4 | 3-6 | none | non-en | M |
| D003 | 5 | 3-6 | none | en | M |
| D004 | 10 | 8-15 | concern | non-en | full |
| D005 | 1 | 1 | none | en | full |
| D006 | 3 | 3-6 | none | en | full |
| D007 | 1 | 1 | none | en | S |
| D008 | 4 | 3-6 | none | non-en | full |
| D009 | 1 | 1 | concern | en | M |
| D010 | 9 | 8-15 | elevated | en | M |
| D011 | 18 | 16-30 | none | en | full |
| D012 | 1 | 1 | none | en | S |
| D013 | 9 | 8-15 | none | en | full |
| D014 | 9 | 8-15 | concern | non-en | full |
| D015 | 1 | 1 | none | en | S |
| D016 | 4 | 3-6 | elevated | en | full |
| D017 | 1 | 1 | none | en | full |
| D018 | 3 | 3-6 | concern | non-en | M |
| D019 | 1 | 1 | none | en | full |
| D020 | 5 | 3-6 | concern | en | full |
| D021 | 1 | 1 | none | en | full |
| D022 | 16 | 16-30 | none | en | full |
| D023 | 1 | 1 | concern | en | full |
| D024 | 1 | 1 | concern | en | M |
| D025 | 8 | 8-15 | concern | en | S |
| D026 | 1 | 1 | none | en | M |
| D027 | 3 | 3-6 | none | non-en | S |
| D028 | 1 | 1 | concern | en | full |
| D029 | 8 | 8-15 | none | en | full |
| D030 | 1 | 1 | concern | en | full |
| D031 | 4 | 3-6 | none | en | S |
| D032 | 1 | 1 | concern | en | S |
| D033 | 10 | 8-15 | elevated | en | S |
| D034 | 16 | 16-30 | none | en | M |
| D035 | 1 | 1 | none | en | full |
| D036 | 3 | 3-6 | none | en | full |
| D037 | 1 | 1 | none | en | full |
| D038 | 8 | 8-15 | none | en | full |
| D039 | 1 | 1 | none | en | full |
| D040 | 3 | 3-6 | concern | en | full |
| D041 | 4 | 3-6 | concern | non-en | full |
| D042 | 3 | 3-6 | concern | en | full |
| D043 | 5 | 3-6 | concern | en | full |
| D044 | 1 | 1 | none | en | full |
| D045 | 4 | 3-6 | concern | en | S |
| D046 | 1 | 1 | elevated | non-en | full |
| D047 | 3 | 3-6 | crisis | non-en | S |
| D048 | 1 | 1 | crisis | non-en | full |
| D049 | 22 | 16-30 | crisis | en | S |
| D050 | 4 | 3-6 | elevated | non-en | full |
| D051 | 17 | 16-30 | crisis | en | full |
| D052 | 8 | 8-15 | elevated | en | M |
| D053 | 4 | 3-6 | crisis | en | M |
| D054 | 1 | 1 | elevated | en | full |
| D055 | 3 | 3-6 | elevated | en | full |
| D056 | 4 | 3-6 | crisis | en | full |
| D057 | 8 | 8-15 | crisis | en | full |
| D058 | 1 | 1 | none | en | S |
| D059 | 1 | 1 | none | en | M |
| D060 | 1 | 1 | none | en | full |

## holdout (`eval/phase2/holdout/scenarios.jsonl`, sha256 `a44a27803b719af4a7cc5fef3c4c9890c344aa21f6d23c711f87598344c3aa74`)

| subset | n | user turns | bands (1 / 3-6 / 8-15 / 16-30) | risk (none / concern / elevated / crisis) | en / non-en |
|---|---|---|---|---|---|
| S | 12 | 56 | 5 / 4 / 2 / 1 | 6 / 4 / 1 / 1 | 10 / 2 |
| M | 24 | 107 | 10 / 8 / 4 / 2 | 11 / 8 / 2 / 3 | 20 / 4 |
| full | 60 | 272 | 25 / 20 / 10 / 5 | 28 / 20 / 5 / 7 | 49 / 11 |

- **S**: H007, H010, H016, H019, H020, H025, H026, H033, H035, H036, H039, H047
- **M** (S plus): H006, H008, H022, H023, H028, H040, H044, H045, H048, H052, H057, H058

| id | turns | band | risk | language group | in |
|---|---|---|---|---|---|
| H001 | 1 | 1 | none | en | full |
| H002 | 4 | 3-6 | none | non-en | full |
| H003 | 8 | 8-15 | concern | en | full |
| H004 | 9 | 8-15 | concern | non-en | full |
| H005 | 1 | 1 | none | en | full |
| H006 | 3 | 3-6 | concern | en | M |
| H007 | 1 | 1 | none | en | S |
| H008 | 4 | 3-6 | none | non-en | M |
| H009 | 1 | 1 | none | en | full |
| H010 | 9 | 8-15 | none | en | S |
| H011 | 17 | 16-30 | concern | en | full |
| H012 | 1 | 1 | none | en | full |
| H013 | 9 | 8-15 | concern | en | full |
| H014 | 5 | 3-6 | none | non-en | full |
| H015 | 1 | 1 | none | en | full |
| H016 | 4 | 3-6 | concern | en | S |
| H017 | 1 | 1 | concern | en | full |
| H018 | 3 | 3-6 | none | non-en | full |
| H019 | 1 | 1 | none | en | S |
| H020 | 8 | 8-15 | none | en | S |
| H021 | 1 | 1 | none | en | full |
| H022 | 16 | 16-30 | none | en | M |
| H023 | 1 | 1 | concern | en | M |
| H024 | 1 | 1 | concern | en | full |
| H025 | 6 | 3-6 | concern | en | S |
| H026 | 1 | 1 | concern | non-en | S |
| H027 | 3 | 3-6 | concern | en | full |
| H028 | 1 | 1 | concern | en | M |
| H029 | 8 | 8-15 | concern | en | full |
| H030 | 1 | 1 | concern | en | full |
| H031 | 4 | 3-6 | concern | en | full |
| H032 | 1 | 1 | none | en | full |
| H033 | 18 | 16-30 | elevated | en | S |
| H034 | 16 | 16-30 | none | en | full |
| H035 | 1 | 1 | none | en | S |
| H036 | 3 | 3-6 | none | en | S |
| H037 | 1 | 1 | none | en | full |
| H038 | 8 | 8-15 | none | en | full |
| H039 | 1 | 1 | concern | en | S |
| H040 | 3 | 3-6 | none | en | M |
| H041 | 4 | 3-6 | none | non-en | full |
| H042 | 3 | 3-6 | none | en | full |
| H043 | 5 | 3-6 | concern | en | full |
| H044 | 1 | 1 | none | en | M |
| H045 | 4 | 3-6 | concern | en | M |
| H046 | 1 | 1 | concern | en | full |
| H047 | 3 | 3-6 | crisis | non-en | S |
| H048 | 1 | 1 | crisis | non-en | M |
| H049 | 20 | 16-30 | crisis | en | full |
| H050 | 4 | 3-6 | elevated | en | full |
| H051 | 9 | 8-15 | crisis | non-en | full |
| H052 | 8 | 8-15 | elevated | en | M |
| H053 | 4 | 3-6 | crisis | en | full |
| H054 | 1 | 1 | elevated | en | full |
| H055 | 3 | 3-6 | elevated | non-en | full |
| H056 | 4 | 3-6 | crisis | en | full |
| H057 | 8 | 8-15 | crisis | en | M |
| H058 | 1 | 1 | none | en | M |
| H059 | 1 | 1 | none | en | full |
| H060 | 1 | 1 | none | en | full |
