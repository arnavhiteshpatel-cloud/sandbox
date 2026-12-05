# Ananta

A private scripture library and reflective companion grounded in the sacred literature of Sanātana Dharma. It
runs entirely on your Mac and works on your iPhone over your home network. Nothing you write leaves your
computer, unless you choose to turn on the optional external model described below.

- **Talk it through.** Describe what you are facing, in text or by voice. Ananta first works out what is actually
  going on, then looks for relevant passages in the Gītā, the Upaniṣads, the epics, the Purāṇas, the
  philosophical schools and devotional poetry. It replies with specific, honest guidance and numbered sources you
  can open and check.
- **Quotations are checked.** Before a reply is marked final, a deterministic checker (code, not the AI model)
  confirms that each quotation of three or more words appears word for word in the source it cites. Quotations
  that fail lose their quotation marks and source number and are labelled. It flags verse references that do not
  exist and labels references to works the library does not hold. It catches speaker misattribution, such as
  Arjuna's words presented as Kṛṣṇa's (speaker data covers the Bhagavad Gītā only, so far). "How this was checked"
  shows the report. While a reply is still being written it is a draft, and it is marked as unchecked if it never
  completes.
- **A real library.** Read original texts alongside translations and classical commentaries. Search in English,
  Devanagari or any romanization ("uttishthata", "उत्तिष्ठत" and "uttiṣṭhata" all work). Bookmark, take notes,
  keep a private journal.
- **Honest about itself.** Ananta is not Bhagwan and does not claim to know God's will, your karma or your
  destiny. It shows where traditions disagree. It is not a substitute for people, a teacher or professional help,
  and it puts safety first when someone is at risk.

## Status: what has been tested, and what has not

Ananta was built and tested in a Linux container with 4 CPU cores and no GPU. **It has not yet been run on a
Mac or an iPhone.** In particular:

- `Install Ananta.command`, the launchd service, the MLX speech backend and the Safari/iPhone pairing flow are
  written for macOS and iOS, but none of them has been executed on Apple hardware. Expect to fix small problems
  on the first install, and please report them.
- The library, search, guide pipeline, quotation checker, safety screens, server and web interface were tested
  here: by the automated test suite, by the evaluations in `eval/`, and in a browser.
- Speed figures in `docs/AI_REPORT.md` come from this CPU-only container. An Apple Silicon Mac should be much
  faster, but that was not measured.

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
   your Mac's memory, speech models) and prepares the library. The first run takes roughly 15–60 minutes,
   depending on your internet connection. When it finishes, Ananta opens in your browser.
4. In the background, the installer then downloads the texts that are free to read but may not be redistributed
   (GRETIL, the Digital Corpus of Sanskrit, Project Madurai, and the parts of the Gītā dataset that are not openly
   licensed) directly from their publishers. The openly licensed parts are already bundled in `corpus/`.
   Two of these need Apple's command-line tools: if the installer says so, run `xcode-select --install` in
   Terminal and open the installer again. Ananta works without them, with a smaller library.

Afterwards Ananta starts by itself when you log in. Open it with Spotlight (type "Ananta") or from Applications;
drag it to the Dock to keep it at hand. The Ananta app signs your browser in, so other accounts and programs on the
Mac cannot open your conversations.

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
your Mac (see [docs/phase2/HARDWARE_REPORT.md](docs/phase2/HARDWARE_REPORT.md)). Larger models give noticeably
better conversations: read `docs/AI_REPORT.md` §5 and `eval/results/` for what was measured, and its limits. You
can change the model in Settings.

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
- Independent audit and the fixes made since: `docs/AUDIT.md`
- Command-line tool (in `~/Library/Application Support/Ananta/app`): `.venv/bin/python -m ananta.cli --help`. The commands include `doctor`, `setup`, `build`,
  `embed`, `serve`, `model`, `cert`, `service`, `voice-setup`, `fetch-texts` and `corpus-export`.
- Tests: `PYTHONPATH=. .venv/bin/python -m pytest -q tests`

Code is MIT-licensed. Texts carry their own licences, recorded in each edition's `meta.json`.
