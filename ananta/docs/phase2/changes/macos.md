# Phase II changes: macOS deployment (24–36 GB Apple Silicon, degrading to 8–16 GB)

Team: macOS deployment.

**Nothing in this change has been run on a Mac or an iPhone.** It was written and tested in a Linux container
(4 CPU cores, no GPU):

- Mac command output (`sysctl`, `vm_stat`, `system_profiler`, `memory_pressure`, `ps`, `ifconfig`) is represented
  by **illustrative fixtures** written from the documented formats. They are not recordings.
- Ollama and Ananta are stood in for by fake HTTP servers on 127.0.0.1.
- `shellcheck` was not available here. The shell scripts pass `bash -n` only.

Every user-facing document added here says the same.

Tests: `tests/test_hardware.py` (21 tests, about 5 s). Run `PYTHONPATH=. python -m pytest -q tests/test_hardware.py`.

## 1. Model tiers and profiles (`config/model_tiers.json`, schema 2)

- **What.** The tier table was restructured and updated to `docs/phase2/research/MODELS.md` (2026-12-05).
  - **`models`**: a catalog keyed by Ollama tag. Each entry has:
    - `download_gb`, with `approx_ram_gb` kept for the web UI;
    - `format` (gguf/mlx) and `apple_silicon_only`;
    - KV-cache estimates `kv_fixed_gb_est` and `kv_gb_per_1k_tokens_est`;
    - the cited community figures `peak_gb_reported`, `speed_reported` and `quality_reported`;
    - `verified_on_mac: false`.
  - **`llm_tiers`**: each tier names a `default_model`, a `fallback_chain`, `evaluate` candidates and `profiles`.
    The profiles are quality, balanced and fast, each giving model, `num_ctx` and `depth`.
  - **Changing a tier's default is one field (`default_model`).** The fit data come from the catalog entry, so
    they stay right. Tested: `test_the_default_model_is_one_field`.
  - **24–31 GB:**
    - default `gemma4:26b-a4b-it-qat` (GGUF, so Ollama enforces JSON schemas with a grammar);
    - balanced 16k context, quality 32k with deep, fast 8k;
    - fallback `gemma4:12b-nvfp4` → `gemma4:12b-it-qat`;
    - evaluate `gemma4:26b-nvfp4` (MLX schema enforcement is undocumented [U]) and MiniCPM5.
  - **32–47 GB:**
    - the same 26B, balanced 32k, quality 32k with deep, fast 16k;
    - evaluate Gemma 4 31B (only with measured prefill ≥ 400 tok/s), Qwen4 via oMLX (the Ollama tag is
      36–37 GB) and Sarvam-30B.
  - **16–23 GB:** the 12B stays the default. The 26B is refused here, with its reason. 8–15 GB is unchanged.
  - **48 GB and up:** carried over and labelled "not re-researched in Phase II".
  - `runtime_default.min_version` is `0.40.21`: the version MODELS.md names and the one the installer pins
    (tested to match).
  - `memory_model` holds the GPU-budget fractions (71% of RAM up to 31 GB, 75% above), the runtime overhead,
    the OS reserve and the disk margin, all labelled as estimates.
  - Every entry, including embedding, reranker, STT and TTS, carries `verified_on_mac: false`.
- **Why.** MODELS.md §0 and §1.6:
  - The 26B-A4B peaked at 15.2 GB at 16k and 16.0 GB at 32k on a 24 GB M4 Pro (oMLX), against a reported Metal
    limit of about 17.2–17.8 GiB.
  - Its prefill was 590 tok/s against 212–235 tok/s for the 12B, and it scores higher on MMMLU and EQ-Bench.
  - The 2026-12-04 table's claim that the 26B "would fill the whole GPU budget" on 24 GB was contradicted.
- **Integrator note.** The final default awaits the integrator's benchmarks. If they pick another model, change
  `default_model` in the 24–31 and 32–47 GB tiers. If the model is new, add a catalog entry with `download_gb` and
  the KV fields.

## 2. Hardware detection, fit checks, profiles (`ananta/hardware.py`, `ananta/cli.py`)

- **Detection.** `hardware.detect` reads:
  - `sysctl` (`machdep.cpu.brand_string`, `hw.memsize`, `hw.ncpu`, `hw.perflevel0/1.physicalcpu`,
    `hw.optional.arm64`, which catches Rosetta);
  - `system_profiler SPDisplaysDataType -json` (GPU cores, via `sppci_cores`; the text form is parsed too);
  - `sw_vers`;
  - free disk;
  - Ollama's `/api/version`.

  The parsers are pure functions tested with fixtures.
- **Fit.** `check_fit` estimates the peak as weights (download GB converted to GiB) + KV cache + 0.8 GiB. It
  returns one of:
  - **no**: the peak exceeds the GPU budget; peak plus Ananta's own memory exceeds RAM; an MLX tag on an Intel Mac;
    or the download plus 5 GB does not fit the disk. The reason is given in plain words.
  - **tight**: it fits but leaves less than 2.5 GB for macOS.
  - **unknown**: a tag not in the catalog.

  `plan` tries the profile's model, then the tier default, then its fallback chain. Before skipping a model it
  halves the context, down to 8k.
- **Refusing downloads.** Ananta never pulls a model that does not fit:
  - `ananta setup` and `ananta profile` both use `choose_model`;
  - `ananta model pull TAG` exits with code 2 and a message;
  - `ananta model use TAG` warns.

  Tests: `test_a_model_that_does_not_fit_is_refused_with_a_reason`,
  `test_nothing_is_pulled_that_does_not_fit_or_with_an_old_ollama`.
- **Setup behaviour change** (`choose_model`, replacing the inline chain in `cmd_setup`):
  - The first candidate that is installed, or that downloads successfully, is used. Before, any installed
    candidate won, which would have kept 24 GB Macs on the 12B forever.
  - The profile's `llm_model`, `llm_num_ctx` and `hw_profile` are saved.
  - `depth` is set only when no depth is stored yet, or when a profile is chosen explicitly.
  - A model the person chose themselves (an installed tag that is not in the catalog) is kept, and nothing is
    downloaded.
  - With Ollama older than 0.40.21, nothing is pulled.

  Tests: `test_setup_downloads_the_fitting_model_and_saves_the_profile`,
  `test_setup_falls_back_when_the_download_fails_and_keeps_a_personal_choice`.
- **New commands:**
  - `ananta hardware [--json | --preflight | --check-ollama]`;
  - `ananta profile [quality|balanced|fast|auto] [--no-pull]`;
  - `ananta setup --profile P`;
  - `ananta validate-hardware`.
- **`ananta doctor`** gains:
  - the macOS version (≥ 14), the chip and cores, free disk, and the Ollama version (≥ 0.40.21);
  - the recommended plan, and whether the model in use fits (estimate);
  - from `/api/ps`, whether the loaded model is 100% on the GPU (MODELS.md §1.4 asks the installer to check this).
- **`config.recommended_llm`** (outside this team's files, a 3-line change) now delegates to
  `hardware.recommended_llm`. It returns the same shape (`ollama_tag`, `alternates`, `params`, `approx_ram_gb`,
  `tier_min_ram_gb`), so `/api/status` and Settings › Model are unchanged.
- **Settings keys.** `hw_profile` is a new settings key in `user.db`, read only by the CLI. It is not in
  `MACHINE_SETTINGS`, so "Erase everything" removes it, and the next setup then treats the profile as unset.
  `Settings` (`config.py`) was not changed.

## 3. Installer and uninstaller

- **`Install Ananta.command`:**
  - It stops early, before any download, on macOS older than 14 (Ollama's documented minimum), on less than 8 GB
    of RAM, or on less than 12 GB of free disk.
  - After the Python environment is ready it runs `ananta hardware --preflight`. This prints the chip, memory, GPU
    cores, macOS and disk, and the chosen model, profile, context and download size. It stops (exit 2) when nothing
    fits or the disk is too small for the chosen model plus about 11 GB.
  - Once Ollama is up it runs `ananta hardware --check-ollama`. An Ollama older than 0.40.21 stops the install,
    with update instructions.
  - At the end it prints how to run `scripts/validate_mac.sh`.
  - The security team's pins, checksums, Team ID check, `verify-install --record` and `verify-models` are
    unchanged (`test_installer_pins_and_checks_its_downloads` is unaffected).
- **`Uninstall Ananta.command`** also says how to remove the downloaded model (`ollama rm`), and that Ananta did not
  install Tailscale.

## 4. Hardware validation (`scripts/validate_mac.sh` → `ananta validate-hardware`)

- **What it measures:**
  - cold load time (Ollama `load_duration`, after `keep_alive: 0` unloads the model);
  - prompt-processing and generation tok/s at about 1k, 4k, 8k and 16k tokens (`--quick`: 1k and 4k). Each prompt
    starts with a fresh nonce, so a prompt cache cannot flatter the numbers;
  - the GPU share from `/api/ps`;
  - JSON-schema validity of one structured call;
  - peak memory, sampled every 0.5 s: Ollama RSS from `ps`, system memory in use from `vm_stat`, swap-outs, and
    the free percentage from `memory_pressure`;
  - time to the first word and total time of one standard guide turn, in a private conversation that is never
    saved, through the running app;
  - word, embedding and hybrid search latency;
  - TTS and STT latency, with a TTS → STT round trip and word recall.
- **Output.** A JSON and a Markdown report in `ANANTA_HOME/reports/`.
- **Privacy:**
  - Every URL is checked by `_local_url`, which refuses any non-loopback host.
  - `HF_HUB_OFFLINE`/`ANANTA_OFFLINE` are set, so the search test cannot download.
  - The turn is skipped when an external model is on, so the test text is never sent off the Mac.
  - The report holds no conversation text, and the home folder is written as `~`.
- **Tests:**
  - `test_validation_measures_and_writes_a_report_without_network`: fake Ollama and Ananta, all other connections
    blocked, and no non-loopback attempt recorded;
  - `test_validation_never_contacts_another_host_and_skips_an_external_model`;
  - `test_report_redacts_the_home_folder`.

## 5. iPhone access

- **What exists, read in the code:**
  - LAN HTTPS (port 8766), with a local CA limited by name constraints to this Mac;
  - a plain-http CA download page (8767) that shows the fingerprint;
  - one-time 15-minute pairing links;
  - QR codes for both the CA page and pairing, shown on the Mac only;
  - a PWA manifest and a service worker that caches only the app shell, never `/api`.

  Nothing was missing for home use, so no UI was added.
- **Added: an optional Tailscale route, off by default.** `ananta cert --tailscale on|off` writes a flag in
  `tls/`. When the flag is on:
  - `lan_names()` adds the Mac's own Tailscale IPv4 address (`ifconfig`, 100.64.0.0/10) to the certificate, the
    CA's name constraints and the allowed hosts;
  - the QR codes use that address.

  This adds no relay and no new trust: pairing and the certificate check stay in place, and the CA still vouches
  for no other address in the range. Test: `test_tailscale_address_is_added_only_when_turned_on`.
  `docs/IPHONE.md` warns against `tailscale serve` (requests would look local, and loopback is trusted) and
  against Funnel (the public internet).
- **Docs.** `docs/IPHONE.md`: exact steps, the fingerprint check, offline behaviour, unpairing, the optional
  Tailscale route.

## 6. Offline use

- **By reading the code:**
  - The service runs with `ANANTA_OFFLINE=1` and `HF_HUB_OFFLINE=1`.
  - The LLM is the local Ollama, and non-loopback destinations need consent (security team).
  - The embedder loads from the local cache.
  - The web UI loads nothing from other origins (CSP `connect-src 'self'`).
  - Only explicit commands download: setup, model pull, voice-setup, fetch-texts, ingest, and the faithfulness
    model's `download`.
- **By test.** `test_a_guide_turn_runs_with_the_network_blocked` blocks every non-loopback connection and DNS
  lookup. It then runs a full turn through the API, using the real library, retrieval, prompts and verifier, with
  a stand-in for Ollama on 127.0.0.1 that answers any JSON schema with a minimal valid object. The stream contains
  `sources`, `delta` and `final`, and no `error`. `tests/test_offline.py` (existing) covers search and the API.
- **Docs.** `docs/INSTALL.md › Working offline` lists what needs the network: install and updates only, plus the
  explicit download commands and the optional external model.

## 7. Documents

- New: `docs/INSTALL.md`, `docs/TROUBLESHOOTING.md`, `docs/IPHONE.md` and `docs/phase2/HARDWARE_REPORT.md`. The
  last keeps MEASURED (none on a Mac), ESTIMATED (cited) and UNKNOWN apart.
- `README.md`, outside this team's files and kept minimal:
  - macOS 14 instead of 13 (Ollama requires 14, per docs.ollama.com/macos);
  - the disk range;
  - links to the new documents;
  - one sentence on profiles.

## 8. What remains

- **Run everything on a Mac:**
  - the installer on macOS 14 and 15;
  - `system_profiler -json` field names;
  - `validate_mac.sh` on 24, 32 and 36 GB machines.

  Then replace the estimates in `HARDWARE_REPORT.md` §2 and `memory_model` with measurements.
- **Confirm on a 24 GB Mac:**
  - that the 26B GGUF is 100% on the GPU next to the embedder and speech models, at 16k and 32k;
  - that the 71% GPU-budget figure is not too optimistic. The estimated headroom is about 0.4–0.8 GiB.
- **iPhone:** iOS name-constraint enforcement, the PWA, the microphone over the LAN, and the Tailscale route.
- **Run `shellcheck`** on the three scripts. It could not be run here.
- **Profile switching from the web UI.** The web UI has no profile switch: Settings › Model still sets only the
  model. This would be a small change in `web/assets/settings.js` (another team's file).
