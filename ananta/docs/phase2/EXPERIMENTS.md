# Phase II experiment log

Every experiment: id, date, question, setup (code commit, model, data), result with the file it is in, and the
decision it led to. Failed experiments stay here.

## E1 — Gemma 4 26B-A4B (UD-IQ3_S) on the frozen Phase I pipeline, 15 scenarios
- 2026-12-05 00:58: the first attempt was OOM-killed in the 15 GB container (llama-server anon-rss 12.4 GB at load: Ollama repacks
  weights into anonymous memory for CPU). Restarted 01:05 with the runner option `use_mmap: true`, passed through a
  benchmark-only env hook (`ANANTA_OLLAMA_OPTIONS`) added to the frozen worktree's `llm/client.py`. The hook changes memory
  handling only, not prompts or sampling. This container is not a Mac; speeds here say nothing about Apple Silicon.

## E2 — How often Claude-drafted knowledge was wrong (independent checking)
Checkers re-read every cited passage in the library. Corrections per file so far:
Gītā 1–6: 39/111 corrected, 2 fabricated Śaṅkara readings removed (he has no comment on 1.26); Gītā 7–12: 11/83 entries corrected; Gītā 13–18: 40/88 corrected (16.17–18 Madhva reading inverted);
Yoga Sūtra/Brahmasūtra: 32/63 corrected (7 BS loci not in Śaṅkara's numbering; BS 2.1.23 merged opposite readings);
Rāmāyaṇa/Kuṟaḷ/Viṣṇu Purāṇa/Kabir: 29/90 corrected (Rām 6.111 invented a hesitation not in Griffith; missing cautions on suicide-threat passages); Mahābhārata Śānti/Anuśāsana: 40/60 corrected, 4 readings removed (e.g. 12.130
omitted Bhīṣma's permission for a distressed king to oppress subjects; 12.259 presented a non-existent quotation);
Upaniṣads: 22/70 corrected (Chāndogya 4.2 hid the king offering his daughter; three misquotations);
situations part 3: 14/30 corrected; doctrinal map phase 2: 11/14 corrected (Śabarī cited at the wrong canto; Rāmānuja credited with later Śrīvaiṣṇava teaching);
Mahābhārata other books: 58/72 corrected (Yakṣa answers not in the critical edition presented as text; Uśīnara/Śibi confused; self-harm unflagged);
Mārkaṇḍeya/Harivaṃśa/Yājñavalkya/Vivekananda/Sarvadarśana: 32/50 corrected (Vivekananda 7.p7: draft falsely said he later withdrew the past-deeds claim);
situations part 4: 28/35 corrected (suicide/self-sacrifice stories without cautions; MBh 12.105 lists fraud schemes yet was offered as 'a path to rebuild');
new concepts: 12/12 corrected (a Gandhi quotation removed);
situations part 2: 28/35 corrected (51 loci; weak cautions on suicide-method and 'better death' passages; ~15 paraphrases in quotation marks);
situations part 1: 29/30 corrected (Pūjanī story inverted; suicide-planning episodes used as primary loci);
concept graph: 23/423 corrected (#258 misstated Rāmānuja on śūdras). Conclusion: unchecked drafts are not fit to ship;
only `status: checked` entries are used at runtime, and the draft→checked step is mandatory for every new file.
- 01:30 the restarted run was OOM-killed again after 27 min (llama-server anon-rss ~8 GB from weight repacking, while
  other teams' test runs and vector builds used ~6 GB). With repacking disabled (`LLAMA_ARG_REPACK=false`) anon memory
  fell to ~2.1 GB, but the weights then compete for page cache (RssFile stayed ~6 GB of 11 GB) and a 3.6k-token prompt
  did not finish within 25 min (with repacking: 182 s). Conclusion: this 15 GB, 4-core container cannot benchmark a
  12 GB model while the implementation teams are active. Decision: model benchmarks run in a quiet window after the
  implementation wave, with repacking on (default) and no other heavy jobs. None of this predicts Mac performance.
