# Phase II changes: data privacy and security

Team: data privacy and security. Defects fixed: D10, D11, D13, D15, D16 (lock part) of
`docs/phase2/audit/BASELINE_AUDIT.md`, plus a new review of the server. Everything here was built and tested in the
Linux container. **macOS-only parts (the Keychain through `security`, the launchd `Umask`, the installer's uv,
Ollama and codesign steps, iOS name-constraint enforcement) have not been run on a Mac or an iPhone.** They are
unit-tested with fakes where possible and are labelled "untested on macOS" below.

Tests: `tests/test_security.py` (41 tests). Run `PYTHONPATH=. python -m pytest -q tests/test_security.py`.

## 1. What changed

### D10: erase and export

- **What.** `POST /api/erase` now takes `scope`. The default is `"everything"`, which removes:
  - all content, including any table added later (for example the conversation-memory tables);
  - every paired device, and the current pairing link;
  - the external API key, also from the Keychain;
  - the consent record and all personal settings (region, tradition, external provider/host/model, memory switch,
    UI preferences, onboarding);
  - private in-memory sessions;
  - Ananta's own log files, which are truncated.

  It keeps the scripture library and the machine settings (`MACHINE_SETTINGS`: local model, context size, embedding
  and speech backends, iPhone-access switch). `"scope": "content"` keeps the old behaviour. **Export and erase now
  work only from the Mac itself (loopback).** A paired phone gets 403.
- **Why.** Audit D10: after erase, `settings.external_api_key = "sk-test-SECRET"`, and any paired phone could
  export or erase everything. Before this change, a lost phone could take every conversation away, or destroy them,
  in one request.
- **UI.** In `web/assets/settings.js` (outside this team's files, kept minimal): the erase button sends
  `scope: 'everything'`, the confirmation says that settings, the API key and paired iPhones go too, and a line says
  export and erase work only on the Mac.
- **Tests.**
  - `test_erase_everything_removes_key_devices_settings_and_logs`: also checks that no canary text or key is left
    in any `user.db*` file.
  - `test_erase_everything_removes_the_keychain_item`
  - `test_erase_content_keeps_settings_and_devices`
  - `test_paired_phone_cannot_export_or_erase`
  - `test_export_has_no_device_tokens_and_includes_new_tables`

### D11: data at rest

- **File permissions.**
  - `UserData` makes `user/` 0700. It creates `user.db` 0600 before SQLite opens it (SQLite gives `-wal` and
    `-shm` the database's mode), and it tightens existing files on every start.
  - `ananta serve` sets `umask 077` and makes `logs/` 0700 and its files 0600.
  - The launchd plist carries `Umask = 0o077` (untested on macOS), and the server log is pre-created 0600.
  - `tls/` is 0700. `ca.key` and `server.key` are written 0600 from the start: `os.open(…, 0o600)`, then a rename.
    Before, the file was written and only then chmod-ed.
  - Tests: `test_user_data_files_are_owner_only`, `test_existing_loose_permissions_are_tightened`,
    `test_login_service_is_owner_only`, `test_ca_vouches_only_for_this_mac`.
- **API key in the Keychain** (new `ananta/keychain.py`; untested on macOS).
  - On macOS the key is stored as a generic password (service `org.ananta.external-api-key`) through
    `/usr/bin/security`. `user.db` keeps only the marker `<in macOS Keychain>`.
  - The key is never on a command line. It goes to `security -i` on stdin, so `ps` cannot show it. Values that do
    not look like an API key (quotes, spaces, newlines) are refused rather than passed to that parser.
  - A plaintext key from an older version is moved to the Keychain at start-up, and its old pages are scrubbed.
  - If the Keychain fails, or on Linux, the key stays in the 0600 `user.db`. `ananta doctor` says where it is.
  - The uninstaller deletes the Keychain item when the person deletes their data. `ANANTA_KEYCHAIN=0` turns the
    Keychain off.
  - Tests (with a fake `security`): `test_keychain_round_trip_never_puts_the_key_on_a_command_line`,
    `test_keychain_refuses_values_that_could_break_out_of_the_command`, `test_keychain_is_off_outside_macos`,
    `test_api_key_lives_in_the_keychain_not_in_user_db`, `test_plaintext_key_from_an_older_version_moves_to_the_keychain`,
    `test_key_stays_in_user_db_when_the_keychain_fails`.
- **Neutral conversation titles.**
  - The first message no longer becomes the title. The title is now `Conversation · 5 Dec, 14:32` (`neutral_title`).
  - A one-time migration replaces titles that older versions derived automatically. It recognises them as exactly
    the first 60 characters of the first message (plus "…"), and keeps titles the person chose.
  - Why: audit D11, where a title read "I want to end my life tonight, I have the pills." Titles show in lists, in
    the browser tab and history, and in exports.
  - Tests: `test_conversation_title_does_not_repeat_the_first_message`,
    `test_old_automatic_titles_are_replaced_but_chosen_titles_kept`.
- **Not done.** `user.db` is not encrypted (SQLCipher would add a native dependency and a key that would have to
  live in the Keychain anyway). The docs now recommend FileVault.

### D13: supply chain and updates

- **Lock file.**
  - `uv.lock` lists 103 packages, each file with its SHA-256. It was generated with uv 0.11.32 for macOS and Linux
    (`[tool.uv] environments`).
  - Versions were chosen to match the ones the test suite runs with here. One known difference: pillow is
    13.0.0 in the lock, 13.0.0.post1 here.
  - `requires-python` is now `>=3.12`. The installer has always used 3.12. Dropping 3.11 removed a split resolution.
  - The installer uses `uv sync --locked --python 3.12 --extra …`, which installs exactly the locked files and stops
    if `uv.lock` and `pyproject.toml` disagree.
  - Verified here: `uv lock --check` passes, and `uv sync --locked --python 3.12 --extra voice --extra ingest` into
    a scratch copy installs and imports the server. `--extra voice-mac` was not run (MLX has macOS-only wheels).
- **uv pinned.** `curl https://astral.sh/uv/install.sh | sh` is gone. The installer downloads
  `uv-<arch>-apple-darwin.tar.gz` 0.11.32 from the GitHub release with `--proto '=https'`, and compares its SHA-256
  with the value in the installer. I checked both values against the release's published `.sha256` files and against
  my own download. uv lives in `Ananta/tools/uv-0.11.32/`. Untested on macOS.
- **Ollama.**
  - The installer downloads a fixed version (v0.40.21) from the GitHub release and compares its SHA-256
    (`b5e12ce9…`). It also requires codesign verification, a passing `spctl` notarization assessment, and
    `TeamIdentifier=3MU9H2V9Y9`.
  - I established that Team ID here by parsing the Mach-O code signature of `Ollama.app/Contents/MacOS/Ollama` in
    that zip: CodeDirectory team ID `3MU9H2V9Y9`, signed by "Developer ID Application: Infra Technologies, Inc
    (3MU9H2V9Y9)". Script: scratchpad `sec_scripts/macho_sig.py`.
  - An Ollama that is already installed but has another Team ID gets a warning, not a refusal.
  - Untested on macOS.
- **Models.**
  - `config/model_pins.json` pins the revision and the file SHA-256s of 10 Hugging Face models.
  - Seven were hashed from the files used here; three (the MLX Whisper models for Apple Silicon) come from Hugging
    Face LFS metadata. The pinned revisions of the embedding model and whisper-tiny-mlx equal the revisions already
    in the cache.
  - `ananta verify-models` (re-hashes everything) and `ananta doctor` (remembers the hash of each file by size and
    modification time) compare downloaded files with the pins. The installer runs `verify-models` after setup and
    warns on a mismatch. Kokoro TTS files were already SHA-256 checked.
- **Installed program.** The installer runs `ananta verify-install --record`, which stores the SHA-256 of every
  program file in `<app>/.install-record.json`. `ananta verify-install` and `ananta doctor` report files changed
  or removed since.
- **Updates.** There is still no automatic update check: it would mean contacting a server, against the "nothing
  leaves the Mac" default. The update procedure, what it verifies, and how maintainers bump each pin are documented
  in `docs/MAINTENANCE.md › Updating`.
- **Tests.** `test_installer_pins_and_checks_its_downloads` (no `curl | sh`, pins present, `sync --locked`,
  https-only), `test_lock_file_covers_every_dependency` (every dependency locked, every file hashed),
  `test_model_pins_detect_changed_files`, `test_model_pins_accept_the_pinned_bytes`,
  `test_install_record_detects_changed_program_files`.

### D15: local certificate authority

- **What changed.**
  - Name constraints are now this Mac's own DNS names (exactly), plus each of its current IP addresses as a /32 (or
    /128), plus `localhost` and 127.0.0.1. Before, they allowed all of 10/8, 172.16/12, 192.168/16, 100.64/10,
    169.254/16, fc00::/7 and every `.local` name.
  - When the Mac's address changes, `make_cert` leaves addresses the CA does not cover out of the server
    certificate, so the whole chain is not rejected, and it says so. The `.local` name keeps working;
    `ananta cert --force` makes a new CA.
  - `ananta doctor` flags a CA made by an older version (`ca_scope_too_broad`).
  - The CA is still fetched over plain http, because the phone trusts nothing yet. The download page, the Mac's
    Settings › Use on iPhone (via `lan_urls.ca_fingerprint`, shown only on the Mac) and `ananta doctor` all show the
    SHA-256 fingerprint, and the page tells the person to compare it on the iPhone before turning trust on.
  - The CA page now sends no-frame, CSP and no-store headers.
  - `ananta serve` no longer prints the pairing link with its token: that output goes to `server.log`.
- **Tests.** `test_ca_vouches_only_for_this_mac` (router, NAS and other private addresses refused),
  `test_new_address_is_left_out_of_the_server_certificate`, `test_old_broad_ca_is_detected`,
  `test_ca_download_page_shows_the_fingerprint`, `test_mac_status_shows_the_fingerprint_to_compare`,
  `test_pairing_link_is_not_written_to_the_server_log`.
- **Untested.** Whether iOS enforces IP and DNS name constraints exactly as RFC 5280 says has not been checked on an
  iPhone.

### D16: one turn at a time per conversation

- **What.** `POST /api/conversations/{cid}/messages` first claims the conversation (`State.begin_turn`). A second
  message while a reply is being written gets **409** and saves nothing. Other conversations are not blocked.
  - The claim is released when the response stream ends, including when the client disconnects (an async wrapper
    around the stream with `finally`), and on any error before streaming.
  - A claim older than 30 minutes is treated as abandoned.
  - The original handler is now `_send_message`, unchanged apart from the title line.
- **Coordination.** The message-size limit belongs to the conversation-engine team. When this was written they had
  not touched `app.py` and had no lock, so this team added the lock as the brief allowed. If they add their own, keep
  one.
- **Test.** `test_turns_are_one_at_a_time_per_conversation`.

### Server review: further findings fixed

| Finding | Fix | Test |
|---|---|---|
| No anti-framing header. A cross-site page could frame `http://127.0.0.1:8765` (the Host check passes) and click-jack Settings, for example the external-model consent or erase. | `X-Frame-Options: DENY` and CSP `frame-ancestors 'none'` on every response. | `test_security_headers_on_pages_and_api` |
| No Content-Security-Policy. Replies are escaped before rendering (`render.js`), but nothing stopped an escaping slip from running a script or sending data elsewhere. | `script-src 'self'` plus the SHA-256 of the one inline theme script, computed from `index.html` at start-up so editing it cannot break the page. Also `connect-src 'self'`, `object-src 'none'`, `base-uri 'none'`, `form-action 'self'`, plus COOP/CORP same-origin and a Permissions-Policy. Checked in headless Chromium: home, settings, library, conversations and study load with no CSP violations. | `test_csp_allows_exactly_the_inline_theme_script` |
| The model client would send to any host given to it. Consent was checked only in `State.llm`; any other code path that built an `LLM` (a script, a future feature) could send the conversation off the Mac. | `LLM.__init__` raises `ExternalNotAllowed` for the anthropic provider or any non-loopback host unless `LLMConfig.external_consented=True`. The server sets that only when `Settings.consent_valid()`. Requests never follow redirects. | `test_llm_refuses_to_leave_this_computer_without_consent`, `test_server_marks_only_consented_destinations` |
| Model output in error messages and logs. `parse_json_loose` put 200 characters of model output, which can quote the person, into an exception that is printed to `server.log` and shown in the UI. | The message now gives only the length. | `test_model_output_is_not_repeated_in_errors` |
| Pairing token in the log. | Removed (see D15). | as above |
| Path traversal in the static and reader routes. | None needed. Probes (`/assets/../…`, `%2e%2e`, `..%2f`, `....//`) return 404 or the app shell, and passage ids are database keys. | `test_static_routes_do_not_serve_files_outside_web`, `test_passage_ids_are_never_paths` |

Reviewed and found sound (no change):
- Host/DNS-rebinding guard and Origin/`Sec-Fetch-Site` CSRF guard (existing tests).
- Pairing: single-use 15-minute token compared in constant time; device cookie HttpOnly, SameSite=Strict, Secure
  over https, stored hashed.
- Loopback-only settings for anything that changes where conversations go.
- No CORS headers.
- `/api/pair-qr.svg`, `/api/ca-qr.svg` and `/api/devices` are Mac-only.
- Uvicorn access logging is off (warning level).
- Default: no inference leaves the Mac without consent, recorded with the digest of the exact disclosure, for that
  exact destination, and checked at inference time. The service runs with `ANANTA_OFFLINE=1` and
  `HF_HUB_OFFLINE=1`.
- Prompt injection to action: the model has no tools. Its text is escaped, then rendered, with no links. Memory
  suggestions need the person's approval. The remaining injection risk (case file and memory content) belongs to
  the conversation-engine team (D9).

## 2. Threat model

Assets: **C** = conversations, case files, memory, journal, notes (the most sensitive: may contain crisis or abuse
disclosures); **K** = the external API key; **D** = paired-device tokens; **CA** = the local CA key;
**P** = the program and its dependencies.

| Asset | Threat | Mitigation | Residual risk | Tested how |
|---|---|---|---|---|
| C | Another account on the same Mac reads `user.db` or the logs | `user/` and `logs/` 0700, files 0600 (pre-created; umask 077 for the server and the launchd job); doctor checks | **Another account on the same Mac can still reach the loopback server (127.0.0.1:8765) while it runs, and loopback is trusted.** Shared Macs need a per-user secret for loopback, not done. Root and admin can read everything. | `test_user_data_files_are_owner_only`, `test_existing_loose_permissions_are_tightened`, `test_login_service_is_owner_only` (launchd untested on macOS) |
| C | Disk or backup stolen | — (plaintext SQLite) | Readable without FileVault or an encrypted Time Machine disk; docs recommend both | — |
| C | A title or list view reveals a disclosure (shoulder-surfing, browser history, export) | Neutral dated titles; old automatic titles migrated | Message previews elsewhere in the UI (if any are added later) would reintroduce it | `test_conversation_title_does_not_repeat_the_first_message`, `test_old_automatic_titles_are_replaced_but_chosen_titles_kept` |
| C | A lost or stolen paired phone exports or erases everything | Export and erase only on the Mac; erase-everything unpairs all devices | The phone can still read conversations one by one until it is unpaired (cookie valid for a year) | `test_paired_phone_cannot_export_or_erase` |
| C | "Erase" leaves data behind | Generic erase over all tables (future ones too), secure_delete, VACUUM, WAL truncate, logs truncated, private sessions cleared | Time Machine snapshots and SSD wear-levelling keep old blocks; Ollama's own logs (outside Ananta) are not touched | `test_erase_everything_removes_key_devices_settings_and_logs` (scans every `user.db*` file for canaries) |
| C | Sent off the Mac without consent | Consent gate at settings and inference time; `LLM` itself refuses non-local destinations without `external_consented`; no redirects | A person who consents sends C to the provider (disclosed) | `test_llm_refuses_to_leave_this_computer_without_consent`, `test_server_marks_only_consented_destinations`, existing consent tests, `tests/test_offline.py` |
| C | Content in logs | Model output no longer in error messages; pairing link not logged; access log off; logs 0600 and erased with "everything" | Tracebacks from other errors may still name file paths | `test_model_output_is_not_repeated_in_errors`, `test_pairing_link_is_not_written_to_the_server_log` |
| C | Cross-site page drives the API (CSRF), DNS rebinding, click-jacking | Host check, Origin/Sec-Fetch-Site check, X-Frame-Options/CSP frame-ancestors, CORP | Browsers that send neither Origin nor Sec-Fetch-Site on a cross-site POST (very old ones) | existing Host/Origin tests, `test_security_headers_on_pages_and_api` |
| C | Script injection through a model reply (XSS → exfiltration) | HTML escaped before light markdown; CSP `script-src 'self'` + hash, `connect-src 'self'`, no remote images | `style-src 'unsafe-inline'` (needed by the UI) allows CSS-only tricks, no script | `test_csp_allows_exactly_the_inline_theme_script`; headless Chromium check |
| C | Two concurrent turns interleave and overwrite the case file | One turn per conversation (409) | A disconnect mid-stream still drops the reply (conversation-engine team, D16) | `test_turns_are_one_at_a_time_per_conversation` |
| C | Path traversal through static or reader routes | StaticFiles, a fixed index route, DB lookups | — | `test_static_routes_do_not_serve_files_outside_web`, `test_passage_ids_are_never_paths` |
| K | Key read from `user.db`, an export or a backup | macOS Keychain (marker in `user.db`); masked in exports; never returned by the API; never on a command line | Any process running as the user can ask `security` for it (the item's access list trusts `/usr/bin/security`); on Linux, or when the Keychain fails, it is in the 0600 `user.db` | `test_api_key_lives_in_the_keychain_not_in_user_db`, `test_keychain_round_trip_never_puts_the_key_on_a_command_line`, `test_plaintext_key_from_an_older_version_moves_to_the_keychain` (fake `security`; **untested on macOS**) |
| K | Key survives "erase" or uninstall | Erase-everything deletes it (Keychain too); the uninstaller deletes the item with the data | Keeping the data while uninstalling keeps the key | `test_erase_everything_removes_the_keychain_item` |
| D | Pairing token or device cookie stolen | Single-use 15-minute token (not logged); cookie HttpOnly, Secure, SameSite=Strict, stored hashed; unpair on the Mac | No expiry shorter than a year; no "last used" shown | existing pairing tests, `test_paired_phone_cannot_export_or_erase` |
| CA | CA key leaks and impersonates other LAN devices to the phone | Name constraints limited to this Mac's names and addresses; key 0600 in a 0700 folder, written without a world-readable moment | Until the person re-issues, a CA from an older version keeps the broad scope (doctor flags it). iOS enforcement of name constraints not verified on a device. | `test_ca_vouches_only_for_this_mac`, `test_old_broad_ca_is_detected` |
| CA | CA replaced in transit (served over http) | Fingerprint on the Mac (Settings, doctor, `ananta cert`) and on the page, with instructions to compare before trusting | Relies on the person comparing a 64-hex-digit fingerprint | `test_ca_download_page_shows_the_fingerprint`, `test_mac_status_shows_the_fingerprint_to_compare` |
| P | Compromised or changed dependency on PyPI | `uv.lock` with SHA-256 for every file; `uv sync --locked` | Trust in the versions locked today; the lock must be refreshed deliberately | `test_lock_file_covers_every_dependency`; `uv lock --check`; `uv sync --locked` into a scratch copy (Linux, `voice` extra) |
| P | Compromised uv installer script | Fixed uv release, SHA-256 compared, https only | Trust in GitHub release hosting at pin time | `test_installer_pins_and_checks_its_downloads` (static); download and hash checked here; **untested on macOS** |
| P | A fake Ollama signed with some other Developer ID | Fixed version, SHA-256, codesign, notarization, Team ID `3MU9H2V9Y9` | An already-installed Ollama with another Team ID only warns | Team ID read from the real zip's signature here; installer step **untested on macOS** |
| P | Model weights swapped on Hugging Face | Revision and file hashes pinned; `verify-models` and doctor | Downloads themselves are not yet forced to the pinned revision (fastembed and `huggingface_hub` calls live in `search/embed.py` and `voice/stt.py`, owned by other teams); a mismatch is reported, not blocked | `test_model_pins_detect_changed_files`, `test_model_pins_accept_the_pinned_bytes`; real cache verified `ok` for 7 models |
| P | Ananta's own download tampered with; no updates | Install record and `verify-install`; documented manual update | **Ananta's own release is not signed** and there is no update notification; a tampered download is not detected (its record is written from what was downloaded) | `test_install_record_detects_changed_program_files` |

## 3. Files touched

Own:
- `ananta/userdata.py`: permissions, Keychain-backed secrets, title migration, generic export and erase. SCHEMA is
  not changed.
- `ananta/keychain.py` (new) and `ananta/integrity.py` (new).
- `ananta/llm/client.py`
- `ananta/server/app.py`:
  - headers and CSP
  - erase and export
  - turn lock
  - consent flag
  - CA fingerprint in status
  - title line
- `ananta/cli.py`:
  - CA constraints and private key writes
  - CA page
  - serve: no token, umask, logs
  - service: Umask, log permissions
  - doctor checks
  - `verify-models` and `verify-install`
- `Install Ananta.command`, `Uninstall Ananta.command`, `pyproject.toml` (`requires-python >=3.12`,
  `[tool.uv] environments`), `uv.lock` (new), `config/model_pins.json` (new), `tests/test_security.py` (new).

Outside this team's list, kept minimal:
- `web/assets/settings.js`: the erase request and its wording, and the CA fingerprint line.
- `README.md`, `docs/MAINTENANCE.md`, `docs/ARCHITECTURE.md`: privacy and update wording.

## 4. What remains

- Run on a Mac and an iPhone:
  - the Keychain path;
  - the installer's uv, Ollama, Team ID and `uv sync --locked --extra voice-mac` steps;
  - the launchd Umask;
  - the iOS profile with the narrower name constraints.
- The loopback server trusts every local account. Shared Macs need a per-user secret (for example a cookie issued
  through a launch URL whose token is in a 0600 file). **Done after the final audit (PS1):** see
  `audit/FINAL_PRIVACY_SECURITY_AUDIT.md › Remediation`.
- Force the pinned revisions at download time: pass `revision=` in `voice/stt.py`, and pre-fetch the fastembed
  models by revision. Those files belong to other teams.
- A signed release (for example a minisign signature of a release manifest) and an opt-in update check.
- A shorter device-cookie lifetime, and "last used" in the device list.
- Encryption at rest beyond FileVault (SQLCipher with the key in the Keychain), if wanted.
