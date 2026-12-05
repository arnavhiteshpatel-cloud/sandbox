# Using Ananta on your iPhone

> **Not yet tested on an iPhone or a Mac.** The steps below describe what the code does: the HTTPS server, the
> local certificate, the pairing codes and the home-screen app. They were tested in a Linux container and in a
> desktop browser, not on iOS. Please report any step that does not match what you see.

Your iPhone talks **directly to your Mac over your home Wi-Fi**. Nothing goes through the internet or through any
server of ours. There is no Ananta cloud and no relay. Conversations stay on the Mac. The iPhone shows them. It
keeps only the app's own files (the page, styles and icons), your display preferences and a pairing cookie.

## What you need

- Ananta installed on the Mac ([INSTALL.md](INSTALL.md)), with the Mac awake.
- The iPhone and the Mac on the **same Wi-Fi network**. The network does not need to be connected to the
  internet.
- Safari on the iPhone (iOS 16.4 or later is recommended for home-screen apps).

## Set it up (once, about 5 minutes)

### Step 1: turn on iPhone access (on the Mac)

1. Open Ananta on the Mac and go to **Settings › Use on iPhone**.
2. Turn on **Allow my iPhone on this Wi-Fi**. Ananta restarts itself, which takes a few seconds; then reload the
   page.
3. If macOS asks whether **python** may accept incoming network connections, click **Allow**. Without this, the
   iPhone cannot reach the Mac.

This adds an HTTPS address, for example `https://your-mac.local:8766`, for paired devices only. The Mac itself
keeps using `http://127.0.0.1:8765`.

### Step 2: trust this Mac (on the iPhone)

The iPhone has to trust your Mac's own certificate. Without it, Safari shows a warning and will not let the page
use the microphone. The settings page on the Mac shows a QR code for this step.

1. Point the iPhone **Camera** at the first QR code ("Trust this Mac") and tap the link. Safari opens
   `http://your-mac.local:8767/ca`.
2. Tap **Download the certificate**, then **Allow**.
3. Open **Settings › General › VPN & Device Management**, tap **Ananta local CA**, then **Install** (enter your
   passcode) and **Install** again.
4. **Check the fingerprint before trusting.** In the same screen, tap the certificate, then **More Details**, and
   compare its **SHA-256** fingerprint with the one shown on the Mac (Settings › Use on iPhone, or
   `ananta cert` in Terminal). They must match exactly. If they differ, do not continue: someone on the network
   may have replaced the certificate.
5. Open **Settings › General › About › Certificate Trust Settings** and turn on **Ananta local CA**.

This certificate can vouch only for your Mac's own name and address. It cannot vouch for any website or for any
other device on your network.

### Step 3: pair (on the iPhone)

1. On the Mac, the second QR code ("Pair") holds a one-time pairing link.
2. Point the iPhone Camera at it and tap the link. Safari opens Ananta at the `https://…:8766` address, and the
   iPhone is now paired.

A pairing link works **once** and **expires after 15 minutes**. "Make a new link" on the Mac creates another.
Pair each device separately.

### Step 4: add it to the home screen

In Safari tap **Share › Add to Home Screen**. Ananta then opens full-screen, like an app.

## Everyday use

- The Mac must be awake. To keep a Mac on mains power from sleeping while its screen is off:
  - **MacBook:** System Settings › Battery › Options › turn on "Prevent automatic sleeping on power adapter when
    the display is off".
  - **Desktop Mac:** System Settings › Energy › turn on "Prevent automatic sleeping when the display is off".
  - Turn on "Wake for network access" too.

  The names of these settings vary a little between macOS versions.
- The microphone works only on the `https://` address. On a plain `http://` address you can still type, read and
  listen.
- Export and Erase work only on the Mac itself, never from a phone.

## Offline behaviour

| Situation | What happens on the iPhone |
|---|---|
| Home Wi-Fi works, but the internet is down | Everything works. Ananta never needs the internet. |
| The Mac is asleep, off, or on another network | The app opens from its cached files, but conversations and the library cannot load. It says: "Ananta's local server isn't answering. Is it still running on your Mac?" Nothing is lost: everything is on the Mac. |
| The iPhone is away from home (mobile data, another Wi-Fi) | Ananta is not reachable. It is only on your home network, by design. For an optional way to reach it away from home, see [Away from home](#away-from-home-optional-tailscale) below. |
| The Mac's network address changes (new router) | Keep using the `.local` address, which still works. If you used the numeric address, run `ananta cert --force` on the Mac, remove the old certificate on the iPhone (Settings › General › VPN & Device Management) and repeat step 2. |

## Unpairing and lost phones

- Settings › Use on iPhone › **Unpair all devices** signs every phone out. Each phone then needs a new pairing
  link.
- If you lose a paired phone, unpair it on the Mac. Until you do, the phone can read your conversations while it is
  on your home Wi-Fi. It can never export or erase them.
- To stop iPhone access completely, turn off **Allow my iPhone on this Wi-Fi**. You can also remove the
  certificate from the iPhone under Settings › General › VPN & Device Management.

## Away from home (optional: Tailscale)

Ananta adds **no cloud relay**. If you want to use it away from home, one option you can install yourself is
**Tailscale**. Its free Personal plan connects your own devices to each other over an encrypted, private network
(WireGuard). This is **entirely optional**: Ananta does not install, configure or depend on it, and nothing
changes unless you turn it on.

What to know first:

- **The trade-off.** Tailscale's coordination service learns your devices' names and addresses (not the content
  of your conversations, which is encrypted end to end). You need a Tailscale account. Read its privacy policy
  and decide for yourself.
- **Not tested.** This route has not been tested with Ananta on real devices.

Steps:

1. Install Tailscale on the Mac and on the iPhone (from tailscale.com or the App Store), sign in to the same
   account on both, and connect.
2. In Terminal on the Mac:

   ```
   cd ~/Library/Application\ Support/Ananta/app
   .venv/bin/python -m ananta.cli cert --tailscale on
   launchctl kickstart -k gui/$(id -u)/org.ananta.server
   ```

   The first command adds the Mac's own Tailscale address (one address in `100.64.0.0/10`) to the certificate and
   to the addresses Ananta answers on. Because the certificate changes, it makes a new one. The second command
   restarts Ananta.
3. On the iPhone, remove the old **Ananta local CA** (Settings › General › VPN & Device Management). Then repeat
   steps 2 and 3 above. The QR codes on the Mac now use the Tailscale address, so keep Tailscale connected on the
   iPhone, even at home.
4. To turn this off: `.venv/bin/python -m ananta.cli cert --tailscale off`, then restart Ananta as in step 2 and
   pair again.

**Do not** use `tailscale serve` or **Tailscale Funnel** with Ananta:

- **Funnel** puts a service on the public internet.
- **`tailscale serve`** forwards requests so that they look as if they come from the Mac itself. Ananta trusts
  requests from the Mac itself without pairing.

The method above keeps pairing and the certificate check in place.

## How it is protected (summary)

- **HTTPS** with a certificate made on your Mac. Its certificate authority is limited (by name constraints) to the
  Mac's own names and addresses.
- **Pairing.** Each pairing link works once and lasts 15 minutes. Device cookies are HttpOnly, Secure and
  SameSite=Strict, and are stored hashed. Only paired devices are let in.
- **Requests are checked.** A request naming another host is refused (DNS-rebinding protection), and so is a
  state-changing request from another site (cross-site protection).
- **The only thing served without pairing** is the certificate download, on port 8767. It is a public file.

Details: `docs/phase2/changes/security.md`.
