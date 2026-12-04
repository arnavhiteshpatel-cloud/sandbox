# Ananta

A private scripture library and reflective companion grounded in the sacred literature of Sanātana Dharma. It
runs entirely on your Mac and works on your iPhone over your home network. Nothing you write leaves your
computer.

- **Talk it through.** Describe what you are facing, in text or by voice. Ananta first works out what is actually
  going on, then looks for relevant passages in the Gītā, the Upaniṣads, the epics, the Purāṇas, the
  philosophical schools and devotional poetry. It replies with specific, honest guidance and numbered sources you
  can open and check.
- **Every quotation is checked.** Before you see a reply, a deterministic checker confirms each quotation against
  the source text, catches verses that do not exist, and corrects speaker misattribution (for example, Arjuna's
  words presented as Kṛṣṇa's). Anything it cannot verify is labelled. "How this was checked" shows the report.
- **A real library.** Read original texts alongside translations and classical commentaries. Search in English,
  Devanagari or any romanization ("uttishthata", "उत्तिष्ठत" and "uttiṣṭhata" all work). Bookmark, take notes,
  keep a private journal.
- **Honest about itself.** Ananta is not Bhagwan and does not claim to know God's will, your karma or your
  destiny. It shows where traditions disagree. It is not a substitute for people, a teacher or professional help,
  and it puts safety first when someone is at risk.

## Install (Mac)

1. Download this folder: on GitHub choose **Code › Download ZIP**, then unzip it. Put the folder somewhere
   permanent, such as your Documents folder, because the app runs from it.
2. Open the folder and **right-click › Open** on **Install Ananta.command**. The first time, macOS asks you to
   confirm because the file was downloaded; choose **Open**.
3. Wait. The installer downloads free components (Python tools, the Ollama AI runtime, a language model sized to
   your Mac's memory, speech models) and prepares the library. The first run takes roughly 15–60 minutes,
   depending on your internet connection. When it finishes, Ananta opens in your browser.

Afterwards Ananta starts by itself when you log in. Open it with Spotlight (type "Ananta"), or in Safari choose
**File › Add to Dock**.

**Requirements:** macOS 13 or later; Apple Silicon (M1 or newer) strongly recommended; 8 GB memory minimum (16 GB
or more gives much better conversations); 10–45 GB free disk space, depending on the model.

**Uninstall:** run `~/path/to/ananta/.venv/bin/python -m ananta.cli service uninstall`, then delete the folder and
`~/Library/Application Support/Ananta`. The second deletion also removes your conversations and notes, so export
them first in Settings if you want to keep them.

## Use it on your iPhone

In Ananta on your Mac, open **Settings › Use on iPhone** and follow the steps:

1. Turn on iPhone access.
2. On the iPhone, open the certificate page and install the certificate. Your phone needs it to trust your own
   Mac, and Safari needs a secure page before it will use the microphone.
3. Scan the pairing QR code.
4. In Safari, choose **Share › Add to Home Screen**.

Only devices you pair this way can connect. The Mac must be awake and on the same Wi-Fi.

## Choosing the language model

Ananta picks a model that fits your Mac's memory (see `config/model_tiers.json`). Larger models give noticeably
better conversations: read `eval/results/REPORT.md` for measured results and limits. You can change the model in
Settings.

An external model (Anthropic Claude) is optional and **off by default**. If you turn it on, your conversation and
the retrieved passages are sent to that provider. This requires your own API key and explicit consent, and may
cost money. The fully local mode keeps working regardless.

## What is in the library

`catalog/` holds the master bibliographic catalog. Each work records whether its text is in the library, partial,
or not yet acquired. Every edition records its source, licence, rights class and validation status. See
`docs/research/SOURCES_AND_LICENSING.md`. Texts still under copyright are not included.

## For maintainers

- Architecture: `docs/ARCHITECTURE.md`
- Data format and how to add texts: `docs/DATA_SPEC.md`
- Maintenance and troubleshooting: `docs/MAINTENANCE.md`
- Evaluation: `eval/` (scenarios, rubric, benchmark runner, retrieval evaluation, results)
- Command-line tool: `.venv/bin/python -m ananta.cli --help`. The commands are `doctor`, `setup`, `build`,
  `embed`, `serve`, `model`, `cert`, `service` and `voice-setup`.
- Tests: `PYTHONPATH=. .venv/bin/python -m pytest -q tests`

Code is MIT-licensed. Texts carry their own licences, recorded in each edition's `meta.json`.
