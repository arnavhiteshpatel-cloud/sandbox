# Troubleshooting

> **Not yet tested on a Mac.** This guide is based on the code and on Apple's and Ollama's documentation. It is not
> based on problems seen on real Macs, because Ananta has not been run on one yet. If you hit something not
> listed here, please send `~/Library/Logs/Ananta-install.log` and, if you can, a hardware report (see the end of
> this page).

Most commands below run from Ananta's program folder. Open Terminal and type:

```
cd ~/Library/Application\ Support/Ananta/app
```

Then `ananta …` below means `.venv/bin/python -m ananta.cli …`.

**Start with `ananta doctor`.** It checks every part of Ananta and says what to do about any failure: the library,
the search index, Ollama and its version, whether the model fits this Mac (an estimate), whether the model is
fully on the GPU, voice, the iPhone certificate, file permissions, and checksums.

## During installation

| What you see | What it means and what to do |
|---|---|
| "Install Ananta.command cannot be opened because it is from an unidentified developer" / "Apple could not verify…" | Normal for a downloaded script. On macOS 15 or later, go to System Settings › Privacy & Security › Open Anyway. On macOS 14, right-click the file › Open. Or use the Terminal route in [INSTALL.md](INSTALL.md#3b-install-from-terminal-if-double-clicking-does-not-work). |
| "macOS 13.x is too old: Ananta's AI runtime needs macOS 14 Sonoma or newer" | Ollama requires macOS 14 or later. Update in System Settings › General › Software Update, then run the installer again. |
| "this Mac has N GB of memory; Ananta needs at least 8 GB" | Ananta cannot run a local language model with less memory. |
| "only N GB of disk space is free" or "Problem: Not enough free disk space" | Free up space: you need about 15 GB on an 8 GB Mac and about 27 GB on a 24–36 GB Mac. Then run the installer again; it continues where it stopped. |
| "The installed Ollama is version X; Ananta needs 0.40.21 or newer" | Your existing Ollama is too old for Gemma 4. Click the Ollama icon in the menu bar › Check for Updates (or download it from ollama.com). Or quit Ollama, delete it from Applications, and run the installer again, which then installs a checked copy. |
| "skipped gemma4:26b-a4b-it-qat: … needs about 16.2 GB of GPU memory (estimate), more than the about 11.4 GB …" | This model does not fit your Mac's memory, so it was not downloaded. A smaller one was used instead. This is expected on 16 GB Macs. |
| "downloading … needs about N GB of free disk space" | Not enough disk space for that model. A smaller model was used, or none (then free up space and run again). |
| "the downloaded uv/Ollama does not match its expected checksum" | The download was damaged or changed. Run the installer again. If it happens again, do not work around it; report it. |
| "Ollama did not start" | Open the Ollama app once by hand (Applications or ~/Applications), allow it if macOS asks, then run the installer again. |
| "Voice libraries could not be installed" | Text conversation still works. Run the installer again later to retry. |
| "… skipped (needs git …)" | Run `xcode-select --install`, then run the installer again. Ananta works without these texts, with a smaller library. |
| "No language model could be downloaded" | Check the internet connection and run the installer again. |

## Using Ananta

| What you see | What it means and what to do |
|---|---|
| "Open Ananta from its app" | The browser is not signed in (a bookmark in another browser, a Safari "Add to Dock" web app, or a session unused for 30 days). Open the Ananta app (Applications or Spotlight), or run `.venv/bin/python -m ananta.cli open` in the app folder. It signs this browser in with a one-time link. |
| "This link has expired or was already used" | An opening link works once, within two minutes. Open the Ananta app again (or run `.venv/bin/python -m ananta.cli open`). |
| "Ananta is not running on this Mac" (from `ananta open`) | The background service is not up. Run `ananta service install` (or `ananta serve` in a separate Terminal window), then open Ananta again. |
| "… is an Ollama cloud model … Ananta only uses models that run on this Mac" | The model chosen (in Settings, with `ananta model use`, or in `ANANTA_LLM_MODEL`) runs on ollama.com, so Ananta refuses it. Choose a local model: `ananta model recommend`, then `ananta model use TAG`. |
| "Ollama is not reachable" / "could not check where model … runs" | Before the first reply Ananta asks Ollama whether the model runs on this Mac; if Ollama cannot answer, nothing is sent. Open the Ollama app, check `ananta doctor`. |
| The browser cannot connect to 127.0.0.1:8765 | Run `ananta service status`. To restart Ananta: `launchctl kickstart -k gui/$(id -u)/org.ananta.server`, or `ananta service install`. The log is `~/Library/Application Support/Ananta/logs/server.log`. |
| "The language model is not available" / "not reachable — is Ollama running?" | Open the Ollama app. Check: `curl http://127.0.0.1:11434/api/version`. If the model is missing: `ananta model pull`. |
| Replies are very slow | 1) Run `ananta doctor`. If "model loaded on the GPU" says only part of the model is on the GPU, the rest runs on the CPU, which is many times slower. 2) Close large apps (browsers with many tabs, video editors, virtual machines). 3) Try the fast profile: `ananta profile fast`, then restart Ananta. 4) On 8–16 GB Macs, a smaller model is the honest answer. Each reply normally makes three model calls (understand, plan, write), more in long conversations or with Deeper reflection; how long that takes on a Mac has not been measured. |
| The Mac becomes sluggish or the fans run constantly while Ananta replies | Expected while a reply is being written: the model uses the GPU fully. If the Mac is sluggish even when idle, check Activity Monitor › Memory › Memory Pressure. Yellow or red means memory is short: use `ananta profile fast` or a smaller model. |
| The first reply after a while is slow | Ollama unloads the model after 30 minutes without use (`keep_alive`), so loading it takes a moment the next time. |
| Search by meaning finds nothing, but word search works | The index is missing or out of date. Run `ananta embed`. |
| Voice says it is unavailable | Run `ananta voice-setup` while online, then read the messages. Text conversation still works. On 24 GB Macs, memory is tight next to the 26B model: the speech model loads the first time you use the microphone and then stays in memory. If the Mac slows down, use the fast profile. |
| I changed the profile but nothing changed | Restart Ananta: `launchctl kickstart -k gui/$(id -u)/org.ananta.server`. |
| I want a different model | `ananta model recommend` shows what fits. `ananta model pull TAG` downloads one (it refuses a model that would not fit). `ananta model use TAG` switches to it. Settings › Model does the same in the app. |

## iPhone

See [IPHONE.md](IPHONE.md). The usual causes:

| What you see | What to do |
|---|---|
| The iPhone cannot reach the Mac | Both must be on the same Wi-Fi, and the Mac must be awake. Allow "python" in the macOS firewall prompt (or System Settings › Network › Firewall › Options). Use the `.local` address. |
| Safari warns the connection is not private | The certificate is not trusted yet: do IPHONE.md step 2, including Certificate Trust Settings. |
| "This device is not paired" | Scan a new pairing code on the Mac. Links work once and expire after 15 minutes. A device unused for 90 days is unpaired by itself. |
| "Open Ananta on your Mac first" (certificate page) | The certificate is offered only while the Mac shows Settings › Use on iPhone, and for 15 minutes after. Open that page on the Mac, then reload on the iPhone. |
| "Too many failed attempts from this device" | After 10 failed pairing attempts in 15 minutes a device is refused for a while. Wait 15 minutes and use a new pairing link. The Mac shows how many attempts failed. |
| "Ananta only answers devices on this Mac's local network" | The iPhone is on another network (mobile data, guest Wi-Fi, a VPN). Join the same Wi-Fi as the Mac. |
| The iPhone stopped reaching the Mac after the Mac changed network | Ananta listens only on the Mac's current Wi-Fi/Ethernet address and follows changes within about 30 seconds. Use the `.local` address; if the numeric one changed, see IPHONE.md › Offline behaviour. |
| No microphone on the iPhone | Use the `https://` address, and make sure the certificate is trusted. |
| It worked, then stopped after a router change | Use the `.local` address, or run `ananta cert --force` and install the new certificate on the iPhone. |

## Offline

Ananta needs no internet after installation. If something fails only when you are offline, that is a bug: please
report it. Only installing, updating and the download commands need a connection (list in
[INSTALL.md › Working offline](INSTALL.md#working-offline)).

## Commands for diagnosis

| Command | What it shows |
|---|---|
| `ananta doctor` | Every check, with the fix for each problem |
| `ananta hardware` | Chip, cores, GPU cores, memory, macOS, disk, Ollama, and what each profile would use (estimates) |
| `ananta hardware --json` | The same, as JSON |
| `ananta profile` | The current profile, model, context size and depth |
| `ananta model recommend` | The model for each profile on this Mac |
| `ollama ps` | Which model is loaded and how much is on the GPU ("100% GPU" is what you want) |
| `ananta verify-models`, `ananta verify-install` | Checksums of the models and of the program files |

## Sending a hardware report

```
bash ~/Library/Application\ Support/Ananta/app/scripts/validate_mac.sh --quick
```

This measures load time, speed, memory, the time to the first word of a reply, and search and speech latency. It
writes `hardware-report-<date>.md` and `.json` to `~/Library/Application Support/Ananta/reports/`. It contacts
nothing but Ollama and Ananta on your own Mac, and sends nothing. Read the file before you share it: it holds
hardware facts and timings only.
