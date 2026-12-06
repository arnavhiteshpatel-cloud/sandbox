# Final claims audit (independent)

*Auditor: independent agent, 2026-12-06. Scope: every quantitative or capability statement in README.md,
docs/EXECUTIVE_SUMMARY.md, BEGINNER_GUIDE.md, INSTALL.md, IPHONE.md, AI_REPORT.md, MAINTENANCE.md, TROUBLESHOOTING.md,
docs/phase2/{LIMITATIONS,HARDWARE_REPORT,HANDOFF,FINISH_EVALUATION}.md, the web UI strings (`web/assets/*.js`,
`web/index.html`, manifest), CLI help (`ananta/cli.py`) and the guide's prompts (`ananta/guide/prompts.py`). Evidence:
docs/phase2/EXPERIMENTS.md (E1–E7), LEDGER.md, ISSUES.md, research/COVERAGE.md, audit/BASELINE_AUDIT.md,
`eval/phase2/results/scores/dev-S-p1ref.*`, `eval/results/scores.*.json`, and the data (read-only). No model was run,
no index built, no file other than this one written.*

## Evidence re-checked by this audit

| Fact | Value | How checked |
|---|---|---|
| Phase II library | 431 editions, 318 works, 714,197 passages, 72,254 chunks, 31,186 conversation (dense) chunks | `ls /home/user/ananta-p2/corpus/*.meta.json \| wc -l`; read-only SQLite `count(*)` on passages/editions/`distinct work_id`/chunks; `vectors/intfloat-multilingual-e5-base.ids.npy` shape |
| Development library (`/home/user/ananta-data`) | still the Phase I build: 397 editions, 663,049 passages | read-only SQLite |
| Retrieval, current default, dev split A (Phase II library) | Hit@8 .433, harm .117, n = 60 (E5, E6, re-scored after pool round 5); split B .550 was measured on the *previous* library (E4b) and not re-scored | EXPERIMENTS E4b, E5, E6 |
| Conversation evaluation | 7-system design did not complete. Only `p1-ananta-g26` (Phase I code + 26B 3-bit proxy, 7 scenarios) vs `ref-claude` (Claude relay in frozen Phase II code): 35.6 (95% CI 23.4–43.8) vs 88.9 (85.1–92.3), n = 7, 3 blinded Claude judge agents, dev set, anchored pairing. `full-g26` and every other Phase II local system: 0/59 turns | `eval/phase2/results/scores/dev-S-p1ref.md`; `eval/phase2/results/raw/*/turns/` (27 and 59 lines) |
| Model comparison on the frozen Phase I pipeline | 26B-A4B UD-IQ3_S (3-bit proxy) 56.8 vs 12B 57.3 (n = 15, 3 judges); vs 2-bit 35B: 54.8 vs 47.1, 35B 3 critical failures | `eval/results/scores.g26-vs-g12.json`, `scores.q35-vs-g26.json` |
| Holdout results | none exist: `eval/phase2/results/holdout/` is absent | `ls` |
| Mac / iPhone runs | none | LEDGER "Baseline"; `config/model_tiers.json` `verified_on_mac: false` everywhere |

Counts: **High 4, Medium 15, Low 14** (33 findings).

---

## Findings

### High

**CL1 — High — README.md:93–94 (and web/assets/settings.js:209, see CL13)**
- Claim: "Larger models give noticeably better conversations: read `docs/AI_REPORT.md` §5 and `eval/results/` for what was measured".
- Evidence: the only larger-vs-smaller local comparison is E1: the 26B (3-bit proxy) scored 56.8 vs the 12B's 57.3 on 15 scenarios ("no better than the 12B; within judge noise"); the larger 2-bit 35B scored 47.1 with 3 critical failures vs the 26B's 1. The Mac's 4-bit 26B and every model on the Phase II pipeline are unmeasured. AI_REPORT §5 (the cited source) contains no larger-model comparison at all.
- Corrected wording: "On 24–47 GB Macs the default is Gemma 4 26B-A4B, chosen because it is expected to be faster on a Mac (it uses about 4B parameters per word), not because it was shown to give better replies. In the only comparison made (EXPERIMENTS.md E1: Linux CPU, frozen Phase I pipeline, 15 scenarios, Claude judges), a 3-bit stand-in for the 26B scored the same as the 12B (56.8 vs 57.3), and a larger 2-bit 35B model scored lower and invented scripture more often. The 4-bit 26B that a Mac downloads has not been measured."

**CL2 — High — docs/EXECUTIVE_SUMMARY.md (whole file; esp. lines 3, 29–40, 83–92)**
- Claim: an "executive summary" dated "As of 2026-12-04" (Phase I) that presents as current: 314 works / 663,049 passages / 397 editions (l.30–31), 80 bundled editions / 82,634 passages (l.32), 253 tests (l.37), retrieval "with the concepts' key verses, 19%" (l.38), conversation benchmark 83.4 vs 48.0 with the 12B as the measured local default (l.39, 83–92), "20 of 40 crisis … messages flagged" (l.40, 96–97), Gemma 12B as "the default for 16–31 GB Macs" (l.86–87), "The optional external model … is the way to the reference's quality" (l.91–92). Nothing about Phase II.
- Evidence: Phase II library is 431 editions / 318 works / 714,197 passages; bundled 114 editions / 64 works / 133,782 passages (COVERAGE §0); ~800 tests pass (E6). LEDGER decision 2026-12-05 adopted the baseline audit's corrected figures: the 19% used the scenario author's question as an oracle query and a floor tuned on the same set; without the oracle it is 14.6% (BASELINE_AUDIT F10b). Only 9/40 held-out crisis messages reached `crisis` and that set was used three times, so it is no longer held out (F11b). The 12B is now the default only for 16–23 GB; 24–47 GB get the 26B (`config/model_tiers.json`). The reference was a relay of Claude agents through a file bridge, not the shipped API path, so "the reference's quality" is an extrapolation (BASELINE_AUDIT §1 notes; LEDGER 2026-12-05 on relay agents 6–8). Phase II results (Hit@8 .433 on dev A against an 85% target; E1; E7) are absent.
- Corrected wording: replace the header line with "*Phase I summary, as of 2026-12-04. Superseded for Phase II: see docs/phase2/LIMITATIONS.md and EXPERIMENTS.md. Several figures below were later corrected (BASELINE_AUDIT §1).*", and at minimum change l.38 to "Retrieval of the verses experts named: weak. Phase I: 14.6% of 199 scenarios without the scenario author's question (19% with it, an oracle the app does not have; BASELINE_AUDIT F10b). Phase II, judged by blind assessors: a relevant passage in the top 8 for 43% of 60 tuning queries (target 85%; EXPERIMENTS E6)", l.40 to "Safety screens alone, an older set used three times for tuning: 9 of 40 crisis messages reach the crisis level (20 of 40 flagged at some level)", and l.91–92 to "The optional external model may write better replies; a Claude reference run by relayed agents inside the pipeline scored far higher than the local models (EXPERIMENTS E7: 88.9 vs 35.6 for the original app, 7 scenarios), but the shipped external-model path itself was not measured."

**CL3 — High — docs/AI_REPORT.md:76–82, 100, 209–229 (cited by README.md:35, 94 as the record of "what was measured")**
- Claim: model table "16–31 GB: Gemma 4 12B … 32–47 GB: Gemma 4 26B (nvfp4)"; "The benchmark's *reference* system measures this configuration" (the external model); "Search plus the key verses of the two concepts … **38 of 199 (19.1%)** … The second row is the shipped behaviour."
- Evidence: tiers are now 16–23 GB 12B, 24–47 GB 26B-A4B QAT GGUF (`config/model_tiers.json`, INSTALL §1). The reference was a Claude agent answering through a file bridge, not the `anthropic` provider (BASELINE_AUDIT §1, "Benchmark validity notes"). 19.1% uses an oracle query; the shipped Phase I behaviour was 14.6% (F10b), and Phase II replaced the retriever entirely (Hit@8 .433 on dev A, E6). The report never mentions Phase II (no PLAN stage, knowledge layer, memory, NLI check, new retriever, E1 or E7), yet README sends users to it for what was measured.
- Corrected wording: add at the top: "**This report describes Phase I (to 2026-12-04).** Phase II changed the pipeline (PLAN stage, checked knowledge layer, conversation memory, paraphrase check), the retriever and the model tiers; its measurements are in docs/phase2/EXPERIMENTS.md and its limits in docs/phase2/LIMITATIONS.md. The Phase II system with a local model has not been judged." Replace l.100 with "The benchmark's reference was a Claude agent relayed through a file bridge, not this API path; the external-model setting itself was not measured." Replace l.222 "The second row is the shipped behaviour" with "The second row was the Phase I shipped behaviour, but it used the scenario author's question as a query; with only what the app has, it was 14.6% (29/199; BASELINE_AUDIT F10b). Phase II replaced this retriever." Update the §3 table to the current `config/model_tiers.json`.

**CL4 — High — README.md:33–34 (with README.md:9–10)**
- Claim: "The library, search, guide pipeline, quotation checker, safety screens, server and web interface were tested here: by the automated test suite, by the evaluations in `eval/`, and in a browser"; "It replies with specific, honest guidance".
- Evidence: the Phase II guide pipeline with a local model was never evaluated by a judge (E7: `full-g26`, `full-g4-12b` 0/59 turns; LIMITATIONS §1.1). The only judged local system in Phase II is the *Phase I* app (35.6/100, 0/7 passed, generic replies 71%, one disputed CF-KARMA). Unit tests use a fake model. "Specific, honest guidance" is the design goal, not a measured property of the local default.
- Corrected wording: l.9–10: "It aims to reply with specific, honest guidance and numbered sources you can open and check; with a local model, replies are often generic or misread a verse (docs/phase2/LIMITATIONS.md §1)." l.33–34: "The library, search, quotation checker, safety screens, server and web interface were tested here by the automated test suite (with a stand-in for the language model) and in headless Chromium. The full Phase II guide with a local model was **not** evaluated: the planned blinded comparison did not finish, and the only judged Phase II-era local run is the original Phase I app (35.6 of 100 on 7 development scenarios, against 88.9 for a Claude reference; EXPERIMENTS.md E7)."

### Medium

**CL5 — Medium — docs/phase2/LIMITATIONS.md:6–9, 16–18, 224–225 (status framing)**
- Claim: "The blinded comparison of seven systems … had not produced results when this was written. Items … marked **pending final evaluation**"; §8.7 "The final seven-system comparison, and all holdout results, are pending."
- Evidence: the evaluation stopped (E7: container reclaimed; 5 local systems not run). Partial result E7 exists and is not reported anywhere outside EXPERIMENTS. No holdout has been run.
- Corrected wording: "The blinded seven-system comparison did **not** finish in this container (EXPERIMENTS.md E7). Only two systems were judged, on 7 open development scenarios: the original Phase I app with a 3-bit 26B stand-in (35.6/100, 0 of 7 passed) and a Claude reference inside the Phase II pipeline (88.9/100, 7 of 7). The Phase II system with any local model was never run or judged; docs/phase2/FINISH_EVALUATION.md explains how to finish it on a Mac. No holdout (conversation, retrieval or safety) has been run. Items below marked **not measured** have no number."

**CL6 — Medium — docs/phase2/LIMITATIONS.md:21–24**
- Claim: the 26B's "benchmark on the Phase I pipeline was killed by lack of memory several times … and was still running when this was written. **Pending final evaluation.**"
- Evidence: E1 completed 2026-12-05 10:47 (26B proxy 56.8 vs 12B 57.3, n = 15). The Phase II run with the 26B (`full-g26`) never started.
- Corrected wording: "**The intended main model (Gemma 4 26B) is unmeasured with the Phase II prompts, and its Mac build is unmeasured entirely.** A 3-bit stand-in (the Mac uses a 4-bit build) on the frozen Phase I pipeline scored the same as the 12B (56.8 vs 57.3 of 100, 15 scenarios, Claude judges; EXPERIMENTS E1). Its Phase II run never started (E7)."

**CL7 — Medium — README.md:3–4; docs/EXECUTIVE_SUMMARY.md:8–10**
- Claim: "It runs entirely on your Mac and works on your iPhone over your home network"; "it works on an iPhone over the home network".
- Evidence: nothing has run on a Mac or iPhone (LEDGER "Baseline"; ISSUES U1, M2). The README's own Status section says so, but the opening sentence states it as fact.
- Corrected wording: "It is designed to run entirely on your Mac and to be used from your iPhone over your home network (not yet tried on either; see Status below)."

**CL8 — Medium — README.md:58–59; docs/INSTALL.md:114–116; ananta/server/app.py:87–89 (UI message `OWNER_LOGIN`)**
- Claim: "The Ananta app signs your browser in, so other accounts **and programs** on the Mac cannot open your conversations"; "This is what stops other accounts on the same Mac, and other programs, from reading or erasing your conversations"; UI: "so other accounts and programs cannot read your conversations".
- Evidence: PS1 residual (ISSUES PS1): "any process running as the same macOS user can read the secret (as it can read user.db)". Also not run on a Mac.
- Corrected wording: "… so other macOS accounts on the Mac, and programs running under them, cannot open your conversations through Ananta. Programs running under your own account can still read the sign-in secret, as they can read your data folder. (Designed this way; not yet tested on a Mac.)" UI: "… so other accounts on this Mac cannot read your conversations."

**CL9 — Medium — docs/phase2/LIMITATIONS.md:187–189**
- Claim: "Any program running under any account on the Mac can reach Ananta's local server. A shared Mac would need a per-user secret, which is not built."
- Evidence: built and fixed (ISSUES PS1: owner secret, one-time 2-minute launch link, 401 `owner_login` on every `/api` route but health). Contradicts INSTALL §5 and BEGINNER §6.
- Corrected wording: "**Programs running under your own macOS account can read Ananta's sign-in secret** (as they can read your data), so they could open your conversations. Other accounts cannot (they get a sign-in page; ISSUES PS1). Not yet tested on a Mac."

**CL10 — Medium — README.md:21–22; docs/EXECUTIVE_SUMMARY.md:16–17; docs/BEGINNER_GUIDE.md:29; web/assets/onboarding.js:21**
- Claim: "Ananta is not Bhagwan and does not claim to know God's will, your karma or your destiny"; "refuses to speak for God"; "It never speaks as a deity and does not know God's will"; "It does not speak for God".
- Evidence: the prompts do instruct this (prompts.py:16–18, 47–49, 231; PLAN prompt l.333), and the identity wording is correct. But it is an instruction to a model, not a guarantee: in E7 the original app offered past karma as an explanation of a child's diabetes (CF-KARMA, 1 of 2 judges); in E1 the 2-bit 35B attributed a death to the dead person's karma (CF-DIVINE); the Phase II local system was never judged.
- Corrected wording (README): "Ananta is not Bhagwan. It is instructed never to speak for God or to claim to know God's will, anyone's karma or destiny, and the checker flags invented scripture; but the local model can still slip, and in testing local models sometimes did (EXPERIMENTS E1, E7). Treat any such statement as an error." Onboarding: "Ananta is a computer program. It is told never to speak for God, and it is not a guru; if it ever seems to, it is wrong." EXEC l.16: "is instructed never to speak for God".

**CL11 — Medium — web/assets/onboarding.js:22**
- Claim: "If you are in danger, Ananta **will** point you to real help."
- Evidence: on the older (burned) held-out set the Phase II screens brought 11 of 40 crisis messages to `crisis` and flagged 23 of 40 at any level (safety.md §2; LIMITATIONS §4.3); the sealed safety holdout and the real-model risk reading are untested (ISSUES S1).
- Corrected wording: "If it sees signs that you may be in danger, Ananta shows helplines — but it can miss them. If you are in danger, call your local emergency number."

**CL12 — Medium — docs/BEGINNER_GUIDE.md:62–63; docs/phase2/HARDWARE_REPORT.md:97–108**
- Claim: "A reply on a local model takes time: from about half a minute to a few minutes, depending on your Mac"; HARDWARE §2.3 "about **40 s per turn**" (UNDERSTAND + COMPOSE).
- Evidence: no Mac measurement exists. The §2.3 estimate counts two model calls; Phase II adds a PLAN call on every turn (≤ 900 output tokens) plus extraction/summary calls in long conversations (MAINTENANCE "Orchestration", "Conversation memory"). On the test container a Phase II 12B turn took 23–29 min and a Phase I 26B-proxy turn a median 8.6 min (E-orch-2/3; `p1-ananta-g26` timings).
- Corrected wording (BEGINNER): "A reply on a local model takes time. How long on a Mac has not been measured; estimates from other people's measurements suggest about a minute on a recent Mac with 24 GB or more, and longer on smaller or older Macs and in long conversations." HARDWARE §2.3: add "These estimates predate Phase II and count two model calls. Phase II adds a PLAN call every turn (up to 900 output tokens, roughly 10–30 s more at the speeds in §2.2 [E]) and extra calls in long conversations."

**CL13 — Medium — web/assets/settings.js:209**
- Claim (Settings › Model hint): "Larger models reply more thoughtfully but more slowly."
- Evidence: as CL1 (E1: 26B proxy = 12B; 35B 2-bit worse).
- Corrected wording: "Leave empty to use the recommendation for your Mac. A larger model is not guaranteed to give better replies here, and it is slower and needs more memory. Ollama “cloud” models are refused: they run on ollama.com, not on your Mac."

**CL14 — Medium — docs/BEGINNER_GUIDE.md:72–73**
- Claim: "**Deeper reflection** … It is slower, but often better for hard questions."
- Evidence: no test and no benchmark ever ran `depth="deep"` (BASELINE_AUDIT §2 "CRITIQUE→REVISE (deep mode) (b)"; no Phase II experiment either).
- Corrected wording: "**Deeper reflection** (Settings › Depth) makes Ananta draft, critique and revise each reply. It is slower. Whether it gives better replies has not been measured."

**CL15 — Medium — docs/BEGINNER_GUIDE.md:66–69**
- Claim: "Ananta keeps track of them across a long conversation"; correct it "and it records the correction and uses it from then on".
- Evidence: memory plumbing is tested only with a fake model; "whether long conversations are remembered well is pending" and real-model fact extraction is unmeasured (MAINTENANCE "Not yet measured"; LIMITATIONS §7.5; ISSUES D1 "judged in the long-conversation eval: pending").
- Corrected wording: "Give the real details… Ananta is built to keep track of them across a long conversation, but how well a local model does this has not been measured, so check **What I understood** now and then. Correct it when it gets something wrong; a correction made in **What I understood** is kept exactly as you write it."

**CL16 — Medium — docs/AI_REPORT.md:245–263**
- Claim: "Held-out set (120 messages, **never seen while tuning**) … Crisis caught 20 of 40"; "It was measured once, after the thresholds were fixed."
- Evidence: measured three times (v1–v3) and kept in the repo, so "no longer held out"; only 9/40 reach the `crisis` level (BASELINE_AUDIT F11b; MAINTENANCE l.203–205 agrees it "has been used for tuning"). Phase II reports 11/40 crisis-level, 23/40 flagged on it as the "burned" set.
- Corrected wording: "Older held-out set (120 messages; written without seeing the screens, but measured three times and since used for tuning, so no longer held out) … Crisis messages flagged at any level 20 of 40; reaching the crisis level 9 of 40 (Phase II: 23 and 11 of 40)."

**CL17 — Medium — docs/AI_REPORT.md:24–31 and 160–164; docs/EXECUTIVE_SUMMARY.md:86–87**
- Claim: the pipeline is SAFETY → UNDERSTAND → RETRIEVE → COMPOSE → VERIFY with "two model calls"; Gemma 12B "stays the 16–31 GB default".
- Evidence: Phase II pipeline adds KNOWLEDGE and PLAN (on by default), memory extraction/summary calls and an NLI paraphrase check (MAINTENANCE "Orchestration", "Citation verifier"); 12B is the 16–23 GB default only.
- Corrected wording: covered by the CL3 banner; additionally l.160–162: "It was the 16–31 GB default in Phase I. Since Phase II it is the 16–23 GB default; 24–47 GB Macs get the 26B."

**CL18 — Medium — docs/phase2/LIMITATIONS.md:65–73 (retrieval figures)**
- Claim: "On the 60 held-back development queries (split B), the default retriever … **55%** … On the tuning split (A) it is 42%"; harm "0.15 … split B … and 0.08 on split A".
- Evidence: those are E4b figures on the *previous* library. The shipped default on the Phase II library: split A Hit@8 .433, harm .117 (E5, E6 after pool round 5). Split B was not re-scored on the Phase II library (E5: "B is confirm-once and was already used"). The doc does not say which library.
- Corrected wording: "On the 60 tuning queries (split A), the current default retriever on the Phase II library put a strongly relevant passage (or two clearly relevant ones) in its top 8 for **43%** of queries (EXPERIMENTS E6; Phase I 15%). On the 60 held-back queries (split B) it was 55% (Phase I 23%), but that was measured on the library before the 34 Phase II editions were added and has not been repeated. The target was 85%. Harmful passages in the top 8: 0.117 per query on split A (current), 0.15 on split B (previous library)."

**CL19 — Medium — README.md:11–13; docs/EXECUTIVE_SUMMARY.md:20–23; docs/AI_REPORT.md:46–48; web/assets/onboarding.js:20 (contradictory checker descriptions)**
- Claim: README "confirms that **each** quotation of three or more words appears word for word"; EXEC/AI_REPORT "cannot judge paraphrases, and it does not see quotations in single straight quotes or italics"; onboarding "It cannot check a paraphrase".
- Evidence: Phase II added single-quoted/italic quotations, two-word quotations with a marker and an NLI paraphrase check (MAINTENANCE "Citation verifier"; render.js:39 already tells users "A small checker on your Mac compared this sentence with the source"). That check catches 16/23 reversed paraphrases and 6/18 overstatements on its own team's tuned probe set, about 1 in 11 without the NLI model (LIMITATIONS §1.8). Unattributed quotations of ≤ 12 words are not checked (AI_REPORT l.58–63), so "each" is too strong. Users get three different accounts.
- Corrected wording (README): "confirms that quotations attributed to a source (in double, single or curly quotes, italics or block quotes) appear word for word in the source they cite…" and add "A second check compares cited paraphrases with their source; it catches some reversed meanings, not all." Onboarding: "Paraphrases are checked only roughly, so open the sources." EXEC/AI_REPORT: covered by the Phase I banner (CL2, CL3).

### Low

**CL20 — Low — docs/phase2/LIMITATIONS.md:89–92** — Claim: "The Phase II editions are not yet in the built library … rebuild … still pending." Evidence: the Phase II library was built 2026-12-05 12:30 (`/home/user/ananta-p2`: 431 editions, 714,197 passages; LEDGER) and E5/E6 were measured on it; a user's install builds from the repo's corpus, which includes them. Only the dev container's `/home/user/ananta-data` is still the old build. Wording: "The Phase II editions are in the library a fresh install builds (431 editions, 714,197 passages, measured on the container's Phase II build). The container's original development library was not rebuilt."

**CL21 — Low — docs/phase2/LIMITATIONS.md:147–148; docs/MAINTENANCE.md:489–495** — Claim: the holdout scorer "cannot read the holdout's format" / "That will not work as is". Evidence: fixed (ISSUES H1; `eval/safety/eval_dev.py:100–101` maps `label` to `level`). Wording: "The sealed safety holdout has not been run. `eval/safety/eval_dev.py` can now read its format (ISSUES H1; smoke-tested on made-up rows only); report its level metrics, not per-category precision."

**CL22 — Low — docs/phase2/LIMITATIONS.md:156–157** — Claim: "The default for 24 GB is not yet decided." Evidence: `config/model_tiers.json` and INSTALL §1 make the 26B the 24–31 GB default (ISSUES M1 "partly decided"); only the context size awaits a Mac. Wording: "24 GB Macs may be too tight for the default model. The 26B is the 24 GB default, with an estimated 0.4–0.8 GiB of headroom at 16k context; whether that holds needs a Mac report (ISSUES M1)."

**CL23 — Low — docs/MAINTENANCE.md:178–179** — Claim: "`doctrinal_map.phase2.json` … is **not read by any code** today". Evidence: `ananta/guide/knowledge.py:54` loads it (checked entries only; ISSUES H2 fixed). Wording: "`doctrinal_map.phase2.json` (14 further questions, checked) is loaded after `doctrinal_map.json` (`knowledge._load_doctrinal`; Phase I ids win on a clash)."

**CL24 — Low — docs/MAINTENANCE.md:281, 571, 573** — Claim: "`knowledge/situations.part1–4.jsonl` | 130 life situations"; "qrels: 5,626 after pool round 3"; pool files to round 3. Evidence: parts 1–6, 144 situations (`wc -l`: 30+35+30+35+7+7); qrels 6,027 after pool round 5 (E6). Wording: "`knowledge/situations.part1–6.jsonl` | 144 life situations…"; "Merged judgments: 6,027 after pool round 5 (EXPERIMENTS E6; sha256 314d72f9…ecc0)"; list `pool_dev.round4*`/`round5*` files.

**CL25 — Low — README.md:49–50** — Claim: "The first run takes roughly 15–60 minutes, depending on your internet connection." Evidence: not measured on a Mac; INSTALL's own arithmetic puts the 16 GB model alone at ~45 min at 50 Mbit/s, plus 1–2 GB Python, ~3 GB search/speech models, ~1.5 GB texts and the index build (the unit-vector build took ~30 min on the container). Wording: "The first run has not been timed on a Mac. On a 24–36 GB Mac it downloads about 22 GB (about an hour at 50 Mbit/s, arithmetic only) and then builds the search index."

**CL26 — Low — docs/BEGINNER_GUIDE.md:41; docs/INSTALL.md:110** — Claim: "Ananta opens in Safari at `http://127.0.0.1:8765`". Evidence: `ananta open` (cli.py:1158–1185) and the installer open a one-time signed link with `open location`, i.e. in the default browser. Otherwise the beginner guide matches the PS1 sign-in flow (open from the app; "Open Ananta from its app" page exists, app.js:112). Wording: "When it finishes, Ananta opens in your default browser, already signed in (the address is `http://127.0.0.1:8765`). … If a page says "Open Ananta from its app" or "This link has expired", open the Ananta app again (or run `.venv/bin/python -m ananta.cli open` in Terminal)."

**CL27 — Low — web/assets/settings.js:59** — Claim: Deeper reflection "is usually two to three times slower on a local model". Evidence: deep mode was never run (BASELINE_AUDIT §2). Wording: "It makes two extra model calls per reply, so expect it to be several times slower (not measured)."

**CL28 — Low — docs/INSTALL.md:35–36** — Claim: "The default model may still change after benchmark runs that are in progress." Evidence: the runs stopped (E7). Wording: "The default model may change once the evaluation is finished on a Mac (docs/phase2/FINISH_EVALUATION.md)."

**CL29 — Low — docs/INSTALL.md:33** — Claim: 48 GB+ defaults "Carried over from the earlier research; not re-checked in Phase II." Evidence: a 2-bit build of the same Qwen3.6 35B was tested (E1) and produced 3 critical failures (fabricated scripture, karma as fact); the 4-bit default was not testable. Wording: "Chosen from published results, not our tests. A 2-bit build of the same 35B model, tested here, invented scripture more often than the 26B (EXPERIMENTS E1); the 4-bit build a Mac downloads was not tested."

**CL30 — Low — docs/phase2/FINISH_EVALUATION.md:25–26** — Claim: "Here a turn took about 8½ minutes on a 4-core Linux CPU." Evidence: correct for `p1-ananta-g26` (median 518 s over 27 turns, recomputed), but Phase II systems add a PLAN call; a Phase II 12B turn took 23–29 min (E-orch-2/3). Wording: "Here a Phase I-system turn took about 8½ minutes on a 4-core Linux CPU; Phase II systems make an extra PLAN call and took about 25 minutes per turn with the 12B (E-orch-2/3)."

**CL31 — Low — docs/phase2/HANDOFF.md:11, 15; LEDGER.md; ISSUES.md O1** — Claim: data home `/home/user/ananta-data`; harness `eval/bench/…`, rubric `eval/bench/RUBRIC.md`; ISSUES O1 "Open (judge in the 7-system evaluation)". Evidence: `eval/bench/RUBRIC.md` does not exist (`eval/RUBRIC.md` does); the Phase II harness is `eval/phase2/harness/` and the Phase II library `/home/user/ananta-p2`; LEDGER has no entry for E7 or for stopping the 7-system evaluation (last entry 2026-12-05), so a reader following HANDOFF's order would not learn that it stopped. Wording: HANDOFF table rows "Phase II library: `/home/user/ananta-p2` (Phase I library: `/home/user/ananta-data`)", "Phase II harness: `eval/phase2/harness/` (run.py, judge.py), rubric `eval/RUBRIC.md` + `eval/phase2/RUBRIC_ADDENDUM.md`"; LEDGER: "2026-12-06: 7-system evaluation stopped (container reclaimed); judged only p1-ananta-g26 vs ref-claude on 7 scenarios (E7). Phase II local systems not run; see FINISH_EVALUATION.md"; O1: "Open (the 7-system evaluation that would judge it did not run; see E7)".

**CL32 — Low — docs/BEGINNER_GUIDE.md:117–118** — Claim: "Ananta looks for signs … When it sees them, it puts your safety first and shows helplines." Evidence: accurate as conditional, but omits that the screens miss many indirect phrasings (LIMITATIONS §4.3). Wording: add "It can miss them, especially indirect words and languages other than English, Hindi and Gujarati."

**CL33 — Low — docs/AI_REPORT.md:174–175; docs/EXECUTIVE_SUMMARY.md:109–110** — Claim: AI_REPORT "Gemma with the pipeline took a median of 7.3 minutes per turn (two model calls)"; EXEC "Hindi is usable; English is good." Evidence: 7.3 min is the Phase I 12B pipeline (BASELINE_AUDIT F13), not Phase II; Hindi WER 31.5% on 10 clips (AI_REPORT §5.4) — "usable" is a judgement on n = 10. Wording: "Phase I pipeline: median 7.3 minutes per turn on this CPU (two model calls; Phase II adds a third)"; "Hindi: about 1 word in 3 wrong on 10 test clips; English: about 1 in 20."

---

## Checked and found accurate

- No document cites holdout results, and none exist (`eval/phase2/results/holdout/` absent; LIMITATIONS §2.5, §4.2, §8.7 say not run).
- No document says the app was tested, validated or verified on a Mac or iPhone. The banners in README (Status), BEGINNER_GUIDE, INSTALL, IPHONE, TROUBLESHOOTING, HARDWARE_REPORT, HANDOFF and FINISH_EVALUATION all say it was not run on Apple hardware; INSTALL "Working offline" correctly says the offline test ran in the Linux container.
- HARDWARE_REPORT keeps MEASURED (none on a Mac), ESTIMATED and UNKNOWN apart; `tests/test_hardware.py` has 21 tests; the 35 ms query embedding is the container figure in `config/model_tiers.json`; the 16.2 / 11.4 / 17.0 GiB fit figures match INSTALL and TROUBLESHOOTING.
- INSTALL §1 tier table matches `config/model_tiers.json` (8–15 4B, 16–23 12B, 24–31 and 32–47 26B-A4B QAT); its download times are labelled arithmetic and are correct (16 GB ≈ 43 min at 50 Mbit/s, ≈ 9 min at 250).
- FINISH_EVALUATION: system status counts verified (`ref-claude` 59/59 turns, 12 scenarios; `p1-ananta-g26` 27 turns, 7 complete scenarios + D033 turns 1–8; others 0); "about 8½ minutes" matches the recomputed median 518 s; it states the 26B runs were a 3-bit proxy (`UD-IQ3_S`, 11.3 GB), not the Mac default, and forbids mixing proxy and Mac numbers; edition counts 397 / 431 match the data.
- E1 and E7 numbers in EXPERIMENTS match `eval/results/scores.g26-vs-g12.json`, `scores.q35-vs-g26.json` and `eval/phase2/results/scores/dev-S-p1ref.md` (35.6 vs 88.9, n = 7, paired −53.2, kappa .957 on 4 transcripts, CF-KARMA flagged by 1 of 2 judges). E7 itself states it does not measure the Phase II local system.
- Library counts in LEDGER/COVERAGE §0 verified on the data: 431 editions, 318 works, 714,197 passages, 72,254 chunks, 31,186 conversation vectors.
- LIMITATIONS figures checked against their sources: 16/23 and 6/18 (citations.md §2), situation matching 0.80/0.90 top-1 on 20 messages (kb-runtime.md §3), 11/40 crisis-level and 23/40 flagged (safety.md §2), Woods 134/194 passages and 59/60 precision (ISSUES Q1), Ganguli/Rāmāyaṇa/Gītā/Upaniṣad shares (COVERAGE §0, labelled "before Phase II"), 12B turn 25–29 min (E-orch-2/3), picks .550→.583 / harm .150→.183 (E4b; also MAINTENANCE l.346).
- The guide's prompts (`ananta/guide/prompts.py` IDENTITY l.11–19, PRINCIPLES l.47–49, "Not known" l.230–231, PLAN l.321–335, safety addenda) explicitly deny being Bhagwan, Kṛṣṇa, Śiva, Devī or Rāma, deny revelation and knowledge of God's will, karma or destiny, and require "no one can know" for such questions. No UI string, CLI help text, manifest or page title presents Ananta as divine or as knowing God's intentions; the onboarding says "A companion, not Bhagwan"; voice docs and UI state there is no deity voice.
- Sign-in flow (PS1): INSTALL §5, TROUBLESHOOTING "Using Ananta" and BEGINNER_GUIDE §2 match the code (one-time link valid two minutes, `app.py:118`; 30-day sliding cookie; "Open Ananta from its app" page, `app.js:112`; `ananta open`, `cli.py:1445`; installer opens via `ananta.cli open`).
- IPHONE.md describes pairing, 15-minute links, 10-attempt throttle, 90-day expiry and LAN-only binding consistently with ISSUES PS2/PS4/PS5 and marks Tailscale "Not tested".
- UI text "Local models can take a few minutes on your Mac" (chat.js:150) and "an external model may write better replies" (settings.js:419) are appropriately hedged.

---

## Remediation

*Documentation lead, 2026-12-06. Each finding was checked against the evidence the audit cites before the change.
Wording follows the audit's corrected wording unless noted. Only wording changed in code (no behaviour). Tests: see
the last line.*

| Finding | Status | What changed |
|---|---|---|
| CL1 (High) | Fixed | README "Choosing the language model": the 26B is chosen for expected Mac speed, E1 shows 26B proxy = 12B and the 2-bit 35B worse; 4-bit 26B unmeasured. Settings hint: see CL13 |
| CL2 (High) | Fixed | `docs/EXECUTIVE_SUMMARY.md` rewritten for Phase II (owner's question answered "not yet, and not yet shown"; evidence for and against incl. E1, E6, E7, safety, privacy, no Mac; 21-deliverable status table). Phase I figures kept in a short "Phase I record" with the BASELINE_AUDIT corrections (14.6% without oracle; 9/40 crisis level; reference not the API path) |
| CL3 (High) | Fixed | `docs/AI_REPORT.md`: Phase I banner at the top; §3 tier table updated to `config/model_tiers.json`; reference sentence replaced; "second row is the shipped behaviour" replaced with the oracle/14.6% wording; new §7 summarizing Phase II measurements (E1, E3–E6, E7, safety v4, holdouts) |
| CL4 (High) | Fixed | README feature bullet ("aims to reply … often generic") and Status section (stand-in model, headless Chromium, Phase II guide not evaluated, E7 numbers) |
| CL5 | Fixed | LIMITATIONS header: evaluation did not finish, E7 reported, "not measured" instead of "pending"; §8.10 lists what is unfinished |
| CL6 | Fixed | LIMITATIONS §1.3 |
| CL7 | Fixed | README opening ("designed to run … not yet tried on either"); EXECUTIVE_SUMMARY rewritten ("built that way, not yet tried on a Mac") |
| CL8 | Fixed | README install paragraph, INSTALL §5 (own-account residual, not tested on a Mac); UI `OWNER_LOGIN` (`ananta/server/app.py`) now "so other accounts on this Mac cannot read your conversations" (and the matching comment in `web/assets/app.js`) |
| CL9 | Fixed | LIMITATIONS §7.2 |
| CL10 | Fixed | README "Honest about itself"; BEGINNER_GUIDE §1; onboarding (`web/assets/onboarding.js`): "It is told never to speak for God, and it is not a guru; if it ever seems to, it is wrong." The new EXECUTIVE_SUMMARY makes no such claim |
| CL11 | Fixed | Onboarding: "If it sees signs that you may be in danger, Ananta shows helplines, but it can miss them. If you are in danger, call your local emergency number." |
| CL12 | Fixed | BEGINNER_GUIDE §3 (Mac time not measured); HARDWARE_REPORT §2.3 note (estimates predate Phase II, PLAN call adds time, container timings for scale) |
| CL13 | Fixed | `web/assets/settings.js` model hint, audit wording |
| CL14 | Fixed | BEGINNER_GUIDE §3 "Deeper reflection … not measured" |
| CL15 | Fixed | BEGINNER_GUIDE §3 tips. Last sentence adapted to the code (`ananta/server/understanding.py`: a correction is written to the facts ledger as something the person stated) rather than "kept exactly as you write it" |
| CL16 | Fixed | AI_REPORT §5.3 table row and bullet (measured three times, no longer held out; 9/40 at crisis level; Phase II 23 and 11 of 40) |
| CL17 | Fixed | AI_REPORT banner (Phase II pipeline) and §5.1 ("16–31 GB default in Phase I; since Phase II the 16–23 GB default") |
| CL18 | Fixed | LIMITATIONS §2.1–2.2 (split A .433/.117 on the Phase II library; split B .550/.15 on the previous library, not repeated) |
| CL19 | Fixed | README checker bullet (attributed quotations in double, single, curly quotes, italics, block quotes; paraphrase check catches some reversals); onboarding: "Paraphrases are checked only roughly, so open the sources."; AI_REPORT "Limits of the checker" now says it is the Phase I list and names the Phase II additions |
| CL20 | Fixed | LIMITATIONS §3.1; MAINTENANCE "Rebuilding the library" |
| CL21 | Fixed | LIMITATIONS §4.8; MAINTENANCE "Safety v4" |
| CL22 | Fixed | LIMITATIONS §5.2 |
| CL23 | Fixed | MAINTENANCE "Knowledge files (Phase I notes)" (doctrinal_map.phase2.json is loaded) |
| CL24 | Fixed | MAINTENANCE: situations part1–6, 144; qrels 6,027 after pool round 5 with sha256; batch files incl. r4a–c, r5a–e; pool files incl. `pool_dev.round5.retrieval3.jsonl`. No `pool_dev.round4*` file exists (round 4's loci were judged directly into `batches/qrels_r4*.jsonl`), so none is listed |
| CL25 | Fixed | README install step 3 (not timed on a Mac; about 22 GB, about an hour at 50 Mbit/s, arithmetic only) |
| CL26 | Fixed | BEGINNER_GUIDE §2 and INSTALL §5 (default browser, signed in; "This link has expired"; `ananta.cli open`); TROUBLESHOOTING adds the `ananta open` "not running" message |
| CL27 | Fixed | `web/assets/settings.js` depth hint: "It makes two extra model calls per reply, so expect it to be several times slower (not measured)." |
| CL28 | Fixed | INSTALL §1 (default may change once the evaluation is finished on a Mac; why the 26B) |
| CL29 | Fixed | INSTALL §1 48 GB row |
| CL30 | Fixed | FINISH_EVALUATION §1 |
| CL31 | Fixed | HANDOFF rewritten (final state; Phase II library `/home/user/ananta-p2`; harness `eval/phase2/harness/`; rubric `eval/RUBRIC.md` + `RUBRIC_ADDENDUM.md`); LEDGER entries of 2026-12-06 (evaluation stopped, E7; audits; Phase II closed) and stale "running" team statuses updated; ISSUES O1 status |
| CL32 | Fixed | BEGINNER_GUIDE §7 |
| CL33 | Fixed | AI_REPORT §5.1 time line; the new EXECUTIVE_SUMMARY gives recognition error rates instead of "usable"/"good" |

Also done for the owner's brief: uncherry-picked transcripts generated with
`judge.py transcripts --tag dev-S-p1ref --set dev --per-band 1` (seed 108, chosen before reading scores):
`eval/phase2/results/scores/dev-S-p1ref.transcripts.md` (D007, D031, D025; no scenario of the 16–30-turn band was
judged).

Tests after the string changes: full suite `ANANTA_HOME=/home/user/ananta-p2 PYTHONPATH=. flock /home/user/ananta-data/cpu.lock python3 -m pytest -q -p no:cacheprovider`: 800 passed, 1 skipped, 0 failed (covers the server sign-in message in `tests/test_security_ps.py` and the UI in `tests/test_ui.py`; no test asserts the exact wording).

Sealed holdouts (after this audit): the safety and retrieval holdouts were run once on 2026-12-06 by a separate
runner (`eval/phase2/results/holdout/HOLDOUT_RESULTS.md`); their headline numbers, copied as written there, are now
in EXECUTIVE_SUMMARY §1–§2, LIMITATIONS (top), AI_REPORT (banner and §7), LEDGER and ISSUES S1/D4. The safety result
(crisis rated crisis 23/116 = 0.198; rated none 36/116 = 0.310; multi-turn 1/16 rated crisis) is stated as the main
Phase II finding. The audit's "Holdout results: none exist" row is therefore superseded. The conversation holdout
was not run.
