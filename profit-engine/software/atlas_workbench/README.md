# Atlas Workbench

A single offline HTML page for an equipment-finance broker. Open `dist/atlas_workbench.html` in any browser. It
makes no network requests, needs no server and no install, and saves the pipeline in the browser's localStorage only.

## Tabs
| Tab | What it does |
|---|---|
| **Calculator** | Monthly payment for a lease or loan. Handles advance payments (first, or first and last), $1-out / 10% PUT / FMV residuals, and the down payment. **Residuals are computed on equipment cost** (audit AW-04). Compares structures side by side. |
| **Commission** | From the buy rate (funder) and sell rate (customer), it works out the spread commission: the present value of payments at the sell rate, discounted at the buy rate, minus the amount financed. Plus points. It can also find the sell rate needed for a target number of points. Impossible targets show "not achievable". |
| **Funder match** | Filters the **36 real funders** in `research/L_atlas/funders.csv` by state, ticket size, time in business, FICO, start-up acceptance and equipment type. State rules ("nationwide except AK, HI, LA", "US only", "continental US") are parsed into explicit sets. Anything ambiguous shows amber **check**, never a false ✓ (audit AW-01). |
| **Simulator** | Deal-structuring practice on **generated** cases (labelled as teaching data, deterministic seeds). Grades your tier, structure, funder category, red flags and documents against teaching rules. |
| **Objections** | Scripts for common dealer and customer objections. |
| **Pipeline** | A simple deal list stored in this browser only. CSV export is formula-safe; CSV import rejects bad rows and lists them (audit AW-02/03). Weighted pipeline value. |

The finance maths was independently re-derived to 1e-6 (audit 09). Funder data is published criteria only: "null" means the funder does not publish it. Each row carries its retrieval date and evidence label. **Re-check funders quarterly.**

## Rebuild after editing funders or code
```bash
python3 build.py          # embeds src/*.js and the funders CSV -> dist/atlas_workbench.html
node --test tests/*.test.js
```
`build.py` reads `data/funders.csv` if present, otherwise `../../research/L_atlas/funders.csv`. It stops with an error if neither yields any funders (audit N-7). Write states as
two-letter codes, or as "nationwide except XX, YY". Write `null` for unknown values.

## Files
- `src/finance.js`: payment, present value, implied rate (wide search, reports out-of-range), spread commission, structures, amortization
- `src/funders.js`: state, equipment and URL matching
- `src/pipeline.js`: CSV parse, import validation, safe export
- `src/simulator.js`: case generator and grader
- `src/app.html`: the UI
- `tests/`: 33 node tests

## Limits
- Payment quotes are estimates. Funders set the real rates.
- The simulator's rules are simplified teaching rules, not any funder's credit policy.
- Back up the pipeline with Export CSV. Clearing browser data deletes it.
