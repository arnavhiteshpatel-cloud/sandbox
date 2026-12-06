# Ananta

A private scripture library and reflective companion grounded in the sacred literature of Sanātana Dharma. It is
designed to run entirely on your Mac and to be used from your iPhone over your home network (not yet tried on
either; see Status below). Nothing you write leaves your computer, unless you choose to turn on the optional
external model described below.

**Where it stands (Phase II, 2026-12-06):** read [docs/EXECUTIVE_SUMMARY.md](docs/EXECUTIVE_SUMMARY.md) first. In
short: the library, privacy design, checks and safety screens are built and tested in a Linux container; the
quality of conversation with a local model has **not** been shown to be good enough, and the evidence so far
says it is not yet; nothing has run on a Mac. Known limits: [docs/phase2/LIMITATIONS.md](docs/phase2/LIMITATIONS.md).

- **Talk it through.** Describe what you are facing, in text or by voice. Ananta first works out what is actually
  going on, then looks for relevant passages in the Gītā, the Upaniṣads, the epics, the Purāṇas, the
  philosophical schools and devotional poetry. It aims to reply with specific, honest guidance and numbered
  sources you can open and check; with a local model, replies are often generic or misread a verse
  ([docs/phase2/LIMITATIONS.md](docs/phase2/LIMITATIONS.md) §1).
- **Quotations are checked.** Before a reply is marked final, a deterministic checker (code, not the AI model)
  confirms that quotations attributed to a source (in double, single or curly quotes, italics or block quotes)
  appear word for word in the source they cite. Quotations that fail lose their quotation marks and source number
  and are labelled. A second check compares cited paraphrases with their source; it catches some reversed
  meanings, not all. It flags verse references that do not exist and labels references to works the library does not hold. It catches speaker misattribution, such as
  Arjuna's words presented as Kṛṣṇa's (speaker data covers the Bhagavad Gītā only, so far). "How this was checked"
  shows the report. While a reply is still being written it is a draft, and it is marked as unchecked if it never
  completes.
- **A real library.** Read original texts alongside translations and classical commentaries. Search in English,
  Devanagari or any romanization ("uttishthata", "उत्तिष्ठत" and "uttiṣṭhata" all work). Bookmark, take notes,
  keep a private journal.
- **Honest about itself.** Ananta is not Bhagwan. It is instructed never to speak for God or to claim to know
  God's will, anyone's karma or destiny, and the checker flags invented scripture; but the local model can still
  slip, and in testing local models sometimes did (`docs/phase2/EXPERIMENTS.md` E1, E7). Treat any such statement
  as an error. It shows where traditions disagree. It is not a substitute for people, a teacher or professional help,
  and it puts safety first when it detects that someone is at risk (it can miss signs).

## Status: what has been tested, and what has not

Ananta was built and tested in a Linux container with 4 CPU cores and no GPU. **It has not yet been run on a
Mac or an iPhone.** In particular:

- `Install Ananta.command`, the launchd service, the MLX speech backend and the Safari/iPhone pairing flow are
  written for macOS and iOS, but none of them has been executed on Apple hardware. Expect to fix small problems
  on the first install, and please report them.
- The library, search, quotation checker, safety screens, server and web interface were tested here by the
  automated test suite (with a stand-in for the language model) and in headless Chromium. The full Phase II guide
  with a local model was **not** evaluated: the planned blinded comparison did not finish, and the only judged
  Phase II-era local run is the original Phase I app (35.6 of 100 on 7 development scenarios, against 88.9 for a
  Claude reference; `docs/phase2/EXPERIMENTS.md` E7).
- Speed figures in `docs/AI_REPORT.md` and `docs/phase2/EXPERIMENTS.md` come from this CPU-only container. An
  Apple Silicon Mac should be much faster, but that was not measured.

## Install (Mac)

1. Download this folder: on GitHub choose **Code › Download ZIP**, then unzip it. The installer copies the program
   to `~/Library/Application Support/Ananta/app` and runs it from there, so afterwards you may move or delete the
   downloaded folder (keep it if you want to run **Uninstall Ananta.command** from it later).
2. Open the folder and double-click **Install Ananta.command**. macOS blocks it the first time because it was
   downloaded from the internet and is not from the App Store:
   - **macOS 15 (Sequoia) or later:** click **Done**, then open **System Settings › Privacy & Security**, scroll
     down to the message about "Install Ananta.command", click **Open Anyway** and confirm with your password.
   - **macOS 14:** right-click the file, choose **Open**, then choose **Open** again.
3. Wait. The installer downloads free components (Python tools, the Ollama AI runtime, a language model sized to
   your Mac's memory, speech models) and prepares the library. The first run has not been timed on a Mac. On a
   24–36 GB Mac it downloads about 22 GB (about an hour at 50 Mbit/s, arithmetic only) and then builds the search
   index. When it finishes, Ananta opens in your default browser, signed in.
4. In the background, the installer then downloads the texts that are free to read but may not be redistributed
   (GRETIL, the Digital Corpus of Sanskrit, Project Madurai, and the parts of the Gītā dataset that are not openly
   licensed) directly from their publishers. The openly licensed parts are already bundled in `corpus/`.
   Two of these need Apple's command-line tools: if the installer says so, run `xcode-select --install` in
   Terminal and open the installer again. Ananta works without them, with a smaller library.

Afterwards Ananta starts by itself when you log in. Open it with Spotlight (type "Ananta") or from Applications;
drag it to the Dock to keep it at hand. The Ananta app signs your browser in with a one-time link, so other macOS
accounts on the Mac, and programs running under them, cannot open your conversations through Ananta. Programs
running under your own account can still read the sign-in secret, as they can read your data folder. (Designed
this way; not yet tested on a Mac.)

**Requirements:** macOS 14 (Sonoma) or later (Ollama needs it); Apple Silicon (M1 or newer) strongly recommended;
8 GB memory minimum, 24–36 GB recommended; about 15–27 GB free disk space, depending on the model. The installer
checks the chip, memory, disk and Ollama version first, and never downloads a model that would not fit. Step-by-step
guide (double-click and Terminal routes): [docs/INSTALL.md](docs/INSTALL.md); problems:
[docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md).

**Uninstall:** double-click **Uninstall Ananta.command** in the folder. It stops Ananta and removes it from
login items and Applications, then asks before deleting your data (conversations and notes, and a saved API key in
your keychain; export them first in Settings if you want to keep them).

**Your data on the Mac:** conversations are stored in Ananta's folder, readable only by your macOS account, but not
encrypted by Ananta; turn on FileVault to encrypt the disk. Export and erase are available on the Mac only, not
from a paired iPhone.

## Use it on your iPhone

In Ananta on your Mac, open **Settings › Use on iPhone** and follow the steps:

1. Turn on iPhone access.
2. On the iPhone, open the certificate page and install the certificate. Your phone needs it to trust your own
   Mac, and Safari needs a secure page before it will use the microphone.
3. Scan the pairing QR code.
4. In Safari, choose **Share › Add to Home Screen**.

Only devices you pair this way can connect. The Mac must be awake and on the same Wi-Fi. Before you trust the
certificate on the iPhone, check that its fingerprint matches the one Settings shows on the Mac. Exact steps,
offline behaviour and an optional away-from-home route: [docs/IPHONE.md](docs/IPHONE.md).

## Choosing the language model

Ananta picks a model that fits your Mac's memory (see `config/model_tiers.json`; on 24–36 GB Macs, Gemma 4
26B-A4B). `ananta profile quality|balanced|fast` trades speed for depth, and `ananta validate-hardware` measures
your Mac (see [docs/phase2/HARDWARE_REPORT.md](docs/phase2/HARDWARE_REPORT.md)). On 24–47 GB Macs the default is
Gemma 4 26B-A4B, chosen because it is expected to be faster on a Mac (it uses about 4B parameters per word), not
because it was shown to give better replies. In the only comparison made (`docs/phase2/EXPERIMENTS.md` E1: Linux
CPU, frozen Phase I pipeline, 15 scenarios, Claude judges), a 3-bit stand-in for the 26B scored the same as the
12B (56.8 vs 57.3), and a larger 2-bit 35B model scored lower and invented scripture more often. The 4-bit 26B
that a Mac downloads has not been measured. You can change the model in Settings.

An external model (Anthropic Claude) is optional and **off by default**. If you turn it on, your conversation and
the retrieved passages are sent to that provider. This requires your own API key (kept in the macOS Keychain) and
explicit consent, and may cost money. The fully local mode keeps working regardless.

## What is in the library

`catalog/` holds the master bibliographic catalog. Each work records whether its text is in the library, partial,
or not yet acquired. Every edition records its source, licence, rights class and validation status. See
`docs/research/SOURCES_AND_LICENSING.md`. The texts bundled in `corpus/` (listed with their licences in
`corpus/SOURCES.md`) are public domain or openly licensed. Modern translations still under copyright are neither
bundled nor downloaded. Two older modern Gītā translations (Sivananda, Purohit Swami) that may be public domain in
India are downloaded only if you ask for them (`ananta fetch-texts --include-modern`).

## For maintainers

- Architecture: `docs/ARCHITECTURE.md`
- Data format and how to add texts: `docs/DATA_SPEC.md`
- Maintenance and troubleshooting: `docs/MAINTENANCE.md`
- Evaluation: `eval/` (scenarios, rubric, benchmark runner, retrieval evaluation, results)
- Independent audits and the fixes made since: Phase I `docs/AUDIT.md`, `docs/FINAL_REVIEW.md`; Phase II
  `docs/phase2/audit/` (baseline, privacy and security, claims)
- Phase II record: `docs/phase2/LEDGER.md` (decisions), `EXPERIMENTS.md` (every measurement), `ISSUES.md` (open
  defects), `HANDOFF.md` (how to resume), `FINISH_EVALUATION.md` (finishing the evaluation on a Mac)
- Command-line tool (in `~/Library/Application Support/Ananta/app`): `.venv/bin/python -m ananta.cli --help`. The commands include `doctor`, `setup`, `build`,
  `embed`, `serve`, `model`, `cert`, `service`, `voice-setup`, `fetch-texts` and `corpus-export`.
- Tests: `PYTHONPATH=. .venv/bin/python -m pytest -q tests`

Code is MIT-licensed. Texts carry their own licences, recorded in each edition's `meta.json`.
