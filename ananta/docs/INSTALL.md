# Installing Ananta on a Mac

> **Not yet tested on a Mac.** Ananta, its installer and this guide were written and tested in a Linux container.
> Nothing here has been run on a Mac or an iPhone yet. The steps follow Apple's and Ollama's documented behaviour,
> but expect small surprises on the first install. If something goes wrong, the full log is in
> `~/Library/Logs/Ananta-install.log`; [TROUBLESHOOTING.md](TROUBLESHOOTING.md) explains the common cases.

Ananta is designed to run entirely on your Mac. After it is installed it needs no internet connection (see
[Working offline](#working-offline)). It costs nothing: every component is free.

## 1. Check your Mac

| You need | Why |
|---|---|
| macOS 14 Sonoma or newer | Ollama, the free program that runs the language model, needs it ([docs.ollama.com/macos](https://docs.ollama.com/macos)). The installer stops on older versions. |
| A Mac with Apple Silicon (M1 or newer) | Intel Macs work, but Ollama runs the model on the processor only, so replies are very slow. |
| 8 GB of memory or more; 24–36 GB recommended | Memory decides which language model fits (table below). |
| Free disk space: about 15 GB (8 GB Mac) to about 27 GB (24–36 GB Mac) | The language model, the library and speech models. The installer checks this before downloading. |
| An internet connection, for the installation only | Downloads are listed in [What is downloaded](#what-is-downloaded). |

To see your Mac's chip and memory: Apple menu › **About This Mac**.

**Which language model you get.** The installer reads your Mac's memory and picks the largest model that fits,
from `config/model_tiers.json`. The figures below are **estimates** (from published community measurements and
the model sizes; see `docs/phase2/HARDWARE_REPORT.md`), not measurements on your Mac.

| Memory | Model (balanced profile) | Download | Context | Notes |
|---|---|---|---|---|
| 8–15 GB | Qwen 3.5 4B (`qwen3.5:4b-q4_K_M`) | 3.3 GB | 8k tokens | Works, with simpler replies. Close other large apps. |
| 16–23 GB | Gemma 4 12B (`gemma4:12b-nvfp4`) | 7.7 GB | 16k | The larger 26B model does not fit in this much memory. |
| **24–31 GB** | **Gemma 4 26B-A4B** (`gemma4:26b-a4b-it-qat`) | 16 GB | 16k (quality: 32k) | Estimated peak about 16.2 GB, against a GPU limit of about 17 GB: it fits, with about 1 GB to spare. Keep other large apps closed. Falls back to the 12B if it cannot be used. |
| **32–47 GB** | **Gemma 4 26B-A4B** (`gemma4:26b-a4b-it-qat`) | 16 GB | 32k | Comfortable, with the speech models loaded too. |
| 48 GB and more | See `config/model_tiers.json` | 23–81 GB | 32k | Chosen from published results, not our tests. A 2-bit build of the same 35B model, tested here, invented scripture more often than the 26B (`docs/phase2/EXPERIMENTS.md` E1); the 4-bit build a Mac downloads was not tested. |

The default model may change once the evaluation is finished on a Mac (`docs/phase2/FINISH_EVALUATION.md`). The
26B is the default on 24–47 GB because it is expected to be faster on a Mac, not because it was shown to reply
better: on the one comparison made (Linux CPU, Phase I pipeline, a 3-bit stand-in), it scored the same as the 12B
(56.8 vs 57.3 of 100; EXPERIMENTS E1). The installer always reads the
current table, and it never downloads a model that would not fit your Mac.

## 2. Download Ananta

1. On the project's GitHub page choose **Code › Download ZIP**.
2. Open your **Downloads** folder and double-click the ZIP to unzip it. You get a folder such as `ananta-main`.

The installer copies the program to `~/Library/Application Support/Ananta/app`. Afterwards you may delete the
downloaded folder. Keep it if you want to run **Uninstall Ananta.command** from it later.

## 3a. Install by double-clicking (easiest)

1. Open the unzipped folder and double-click **Install Ananta.command**.
2. macOS blocks it the first time, because it was downloaded from the internet and is not from the App Store:
   - **macOS 15 (Sequoia) or later:** click **Done**. Open **System Settings › Privacy & Security**, scroll down
     to the message about "Install Ananta.command", click **Open Anyway**, and confirm with your password or
     Touch ID. Then double-click the file again and choose **Open**.
   - **macOS 14 (Sonoma):** right-click (or Control-click) the file, choose **Open**, then **Open** again.
3. A Terminal window opens and shows each step. Leave it open. Your Mac may ask:
   - to allow **Ollama** to run (it is signed by Ollama; the installer checks this): allow it;
   - whether **python** may accept incoming network connections. Choose **Allow** only if you want to use Ananta
     on your iPhone; it is not needed on the Mac itself.

## 3b. Install from Terminal (if double-clicking does not work)

1. Open **Terminal** (Applications › Utilities, or Spotlight: type "Terminal").
2. Type `cd ` (with a space after it), drag the unzipped Ananta folder from Finder into the Terminal window, and
   press Return.
3. Type the following and press Return:

   ```
   bash "Install Ananta.command"
   ```

Running the file through `bash` does not trigger the Gatekeeper prompt in step 3a. The installer does the same
work, with the same checks, either way.

## 4. What the installer does

The steps print as they happen:

1. **uv** (a small, free Python manager) is downloaded: a fixed version, checked against its SHA-256 checksum.
2. The program is copied to `~/Library/Application Support/Ananta/app`, and its Python libraries are installed
   at the exact versions and checksums in `uv.lock`.
3. **Hardware check.** It reads your Mac's chip, its performance and efficiency cores, its GPU cores, its memory,
   the macOS version and the free disk space, and prints the model it will use, for example:

   ```
   This Mac: Apple M4 Pro · 24 GB memory · 16 GPU cores · macOS 15.5 · 180 GB free disk
   Language model for this Mac: gemma4:26b-a4b-it-qat (balanced profile, 16384-token context, about 16 GB download).
   ```

   (Example only, not a real run.) If the Mac cannot run Ananta (macOS older than 14, less than 8 GB of memory,
   or not enough disk space), the installer stops here and says why, **before** any large download.
4. **Ollama** is installed if it is not already there: version v0.40.21, checked against its SHA-256 checksum,
   Apple's notarization and Ollama's developer ID. If you already have an Ollama older than 0.40.21, the installer
   stops and tells you how to update it, because older versions may not run Gemma 4.
5. The scripture library is installed, its search index is built, and the language model is downloaded. A model
   that would not fit your Mac's memory or disk is skipped, with the reason shown, and the next one in the tier's
   fallback list is used. The speech models are downloaded too. Downloaded models are checked against their pinned
   checksums.
6. Ananta is set to start when you log in, is added to `~/Applications`, and opens in your browser at
   `http://127.0.0.1:8765`, signed in (see "Opening Ananta" below).
7. Texts that may be read but not redistributed (GRETIL, the Digital Corpus of Sanskrit, Project Madurai) are
   downloaded from their publishers. You can already use Ananta while this runs. Two of them need Apple's
   command-line tools: if the installer says so, run `xcode-select --install` in Terminal, then run the installer
   again.

How long it takes depends mostly on your internet connection. The 16 GB model takes about 45 minutes at
50 Mbit/s, and about 10 minutes at 250 Mbit/s (arithmetic, not a measurement). Running the installer again is
safe: it only does what is still missing.

## 5. Check that it works

- Ananta opens in your default browser, already signed in. Spotlight ("Ananta") or `~/Applications/Ananta.app`
  open it again later. To keep it at
  hand, drag **Ananta** from `~/Applications` to the Dock.
- **Opening Ananta.** Always open it with the Ananta app (or, in Terminal, `.venv/bin/python -m ananta.cli open`).
  The app signs your browser in with a one-time link, using a secret kept in your data folder that only your macOS
  account can read (`owner-secret`, permissions 0600). The browser then keeps a private session cookie for 30 days
  after its last use. This is what stops **other macOS accounts on the same Mac, and programs running under them**,
  from reading or erasing your conversations through Ananta's address `127.0.0.1:8765`: without the sign-in they
  get nothing. Programs running under **your own** account can still read the secret, as they can read your data
  folder (audit PS1, residual). Designed this way; not yet tested on a Mac. A
  bookmark of `http://127.0.0.1:8765` works in the same browser while it is signed in; otherwise the page says
  "Open Ananta from its app". Safari's **File › Add to Dock** web apps keep their own cookies, so they are not
  signed in: use the Ananta app instead. To sign every browser out, delete the `owner-secret` file in the data
  folder (a new one is made at once).
- In Terminal, the doctor command checks everything, including whether the model fits your Mac:

  ```
  cd ~/Library/Application\ Support/Ananta/app
  .venv/bin/python -m ananta.cli doctor
  ```

## 6. Choose a profile (optional)

A profile sets the model, how much of the conversation it can hold (the context size) and whether each reply gets
an extra self-review pass (depth):

| Profile | 24–31 GB Mac | 32–47 GB Mac | Use it when |
|---|---|---|---|
| `quality` | 26B, 32k context, self-review on | 26B, 32k, self-review on | Long, complicated conversations; you do not mind waiting. |
| `balanced` (default) | 26B, 16k, standard | 26B, 32k, standard | Most of the time. |
| `fast` | 26B, 8k, standard | 26B, 16k, standard | Quicker replies; less of a long conversation is kept in view. |

On 24 GB Macs, `fast` keeps the 26B model: it is a "mixture of experts" model that uses only about 4 billion of
its parameters per word, so it is reported to be faster than the smaller 12B model. To change the profile:

```
cd ~/Library/Application\ Support/Ananta/app
.venv/bin/python -m ananta.cli profile quality
launchctl kickstart -k gui/$(id -u)/org.ananta.server
```

The second line restarts Ananta so that it uses the new setting. `ananta profile` with no name shows the current
profile. `ananta hardware` shows what each profile would use on your Mac.

## 7. Measure your Mac (optional, helps the project)

```
bash ~/Library/Application\ Support/Ananta/app/scripts/validate_mac.sh
```

The script measures your Mac for 5–15 minutes; add `--quick` for a 2–5 minute run. It records:

- how long the model takes to load;
- how fast it reads a prompt and writes a reply (tokens per second);
- the peak memory used;
- how long one standard guide turn takes to start replying (the turn uses a private conversation and is not
  saved);
- search speed;
- speech speed.

It writes a report to `~/Library/Application Support/Ananta/reports/` as `.md` and `.json` files. **It sends
nothing anywhere.** The report contains no conversation text, no names, and no folder paths. If you send it to
the maintainers, they can replace the estimates in this guide with real numbers.

## Working offline

Once installed, Ananta needs **no internet connection**:

- The language model runs in Ollama on your Mac, at 127.0.0.1.
- Search uses the library and index on your disk.
- The background service runs with `ANANTA_OFFLINE=1` and `HF_HUB_OFFLINE=1`, so it never downloads a model by
  itself.
- An iPhone connects over your home Wi-Fi, which works even when the router has no internet. Each device must be
  on the same network as the Mac.

This is tested in the Linux container (`tests/test_offline.py` and `tests/test_hardware.py`): with every
connection off the computer blocked, word and meaning search, the API, and a whole guide turn (with a stand-in
for Ollama) still work.

These need the internet, and they run only when you start them:

| What | When |
|---|---|
| `Install Ananta.command` | installing and updating (uv, Python libraries, Ollama, the language, search and speech models, texts) |
| `ananta setup`, `ananta model pull`, `ananta profile <name>` (when the model is not yet downloaded), `ananta voice-setup` | downloading models |
| `ananta fetch-texts`, `ananta ingest` | downloading texts from their publishers |
| The optional external model (Anthropic), if you turn it on in Settings | each reply. It is off by default, and needs your consent and API key. |

The Ollama app may check ollama.com for updates to itself, and may download and install a newer Ollama by itself
(audit PS10; not yet confirmed on a Mac for the version the installer pins). That is Ollama's own behaviour, not
Ananta's. It sends none of your conversations (only what an update check sends: the version, macOS and the chip),
and Ananta works whether or not that check succeeds. An Ollama updated this way is still signed by Ollama, but it
is no longer the exact version the installer checked. If you prefer no update checks, look in the Ollama menu-bar
icon's settings for an automatic-update option and turn it off, or block Ollama's outgoing connections with a
firewall; the language model keeps working without the internet.

Ollama "cloud" models (names ending in `-cloud` or `:cloud`, such as `gpt-oss:120b-cloud`) run on ollama.com, not
on your Mac. Ananta refuses them as the local model wherever the model is chosen (Settings, `ananta model use`,
`ANANTA_LLM_MODEL`) and, before each first request, asks Ollama whether the model runs remotely, so an alias of a
cloud model is refused too. If Ollama cannot answer, nothing is sent.

## What is downloaded

| Item | From | Size (approx.) | Checked by |
|---|---|---|---|
| uv 0.11.32 | github.com/astral-sh/uv | 20 MB | SHA-256 in the installer |
| Python 3.12 and libraries | python-build-standalone, PyPI | 1–2 GB | uv's checksums, `uv.lock` |
| Ollama v0.40.21 (if not installed) | github.com/ollama/ollama | 200 MB | SHA-256, notarization, Team ID 3MU9H2V9Y9 |
| Language model | ollama.com | 3.3–16 GB (24–36 GB Mac: 16 GB) | Ollama's digests |
| Search and speech models | huggingface.co | about 3 GB | `config/model_pins.json` |
| Personal-use texts | their publishers | about 1.5 GB | — |

## Updating and uninstalling

- **Update:** download the new version and run its **Install Ananta.command**. Your conversations and settings
  are kept (see `docs/MAINTENANCE.md › Updating`). When the recommended model for your Mac changes (for example,
  24 GB Macs move from the 12B to the 26B), the update downloads the new one. The old model stays in Ollama until
  you remove it with `ollama rm gemma4:12b-nvfp4`. A model you chose yourself is kept.
- **Uninstall:** double-click **Uninstall Ananta.command**. It asks before deleting your data; when you delete
  it, the installer's log (`~/Library/Logs/Ananta-install.log`) goes too. Ollama and its models are left in place,
  and the uninstaller prints how to remove them.

## Using Ananta on your iPhone

See [IPHONE.md](IPHONE.md).
