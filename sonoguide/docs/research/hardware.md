# SonoGuide: Physical Ultrasound Hardware Integration Options

**Scope:** probes and scanners, SDKs and data access, video capture, pose tracking, phantoms, and collaboration routes for SonoGuide, an experimental AI platform that guides ultrasound acquisition. It is a research tool, not a medical device.
**Constraints assumed:** an undergraduate builder, limited capital, and an Apple Silicon Mac as the main workstation.
**Research date:** 2026-11-27. All "accessed" dates below are 2026-11-27 unless stated.
**Companion table:** `data/tables/hardware.csv`, with one row per product and the same verification flags.

---

## 0. How this was verified (read first)

Every claim was checked against web sources during this session. Confidence levels:

| Tag | Meaning |
|---|---|
| **[V]** | **Verified:** I opened the primary page and read it (manufacturer page, GitHub README or LICENSE file, PLUS docs, store page, or paper). |
| **[S]** | **Search-snippet only:** the figure comes from a search engine's excerpt of the cited page. I did not open the page itself, because it blocked automated fetching, was a JavaScript storefront, or returned 404/429. Treat it as likely but unconfirmed. |
| **[U]** | **Unverified or inferred:** background knowledge or reasoning. No primary source was found in this session. |

Price rules:
- No price was invented. Each price names its source and the date of that source.
- "Quote" means no public price was found.
- Several vendors (Butterfly, GE, Philips) render prices client-side or show them only after login, so their **current** list prices could not be read directly. Confirm in the live store before buying.
- Retailer and distributor prices for the same item often disagree by 10–30%. For example, the Blue Phantom amniocentesis trainer appears at $8,465 in a search snippet but at $9,850.62 on the live page.

---

## 1. Executive summary

1. **Clarius is the strongest fit for a Mac-based researcher.**
   - Its Cast API is BSD-3-licensed and public on GitHub, with builds for macOS, Windows, Linux, iOS and Android. [V]
   - It streams in real time:
     - scan-converted B-mode
     - **pre-scan-converted (polar) B-mode**
     - 9-DoF IMU data
     - interleaved RF, when licensed
   - IQ and RF frames can also be captured while imaging is frozen. [V]
   - PLUS Toolkit has a Clarius device driver, but only for Windows 64-bit. [V]
   - Cost: $3,795 for the L7 HD3 plus $695/yr Essentials (US store). [V] The research licence is quote-only.
2. **The Butterfly SDK is real and public, but gated.**
   - It ships as a binary iOS Swift package (iOS 18+) and an Android "Developer Preview" (Android 13+, ARM64). [V]
   - Access requires an onboarding token, a client key and online re-validation every 30 days. [V]
   - It exposes **scan-converted images only** (B-mode, M-mode, Color Doppler). The Android SDK also lists Multi-Slice, AutoFan and Biplane modes. [V]
   - No RF, IQ, pre-scan or IMU access is documented. [V/U]
   - No licence file is published in the repositories. [V]
   - It is the cheapest SDK-enabled probe: the iQ+ starts at $2,699 [S].
3. **No public SDK was found** for Philips Lumify, EchoNous Kosmos, GE Vscan Air, Exo Iris, Sonosite PX/LX, Healcerion SONON, Konted, SonoQue, or generic Wi-Fi probes. [S]
   - GE runs an Ultrasound Developer Program that offers "low-latency streaming of 2D/3D data" on *some* products. It does not name Vscan Air. [V]
   - For all of these, the realistic integration path is screen capture: mirror the phone or tablet, or use HDMI from a cart system plus a frame grabber.
4. **PLUS Toolkit and Apple Silicon don't mix well.**
   - PLUS ships prebuilt binaries for **Windows only**. On macOS or Linux you must build it yourself. [V]
   - The Clarius, Telemed and Interson device drivers in PLUS are documented as Windows-only. [V]
   - Per Slicer forum posts from 2025–26, 3D Slicer's official macOS build is x86_64, so it runs under Rosetta. [S]
   - **Recommendation:** either use a small Windows PC as the "PLUS box" and stream OpenIGTLink to the Mac, or skip PLUS on the Mac and use native Python (Clarius Cast Python bindings, OpenCV ArUco, `pyigtl`) to publish OpenIGTLink.
5. **Webcam ArUco tracking is not ground truth.**
   - PerkLab's own evaluation of a single ArUco marker on a RealSense SR300 reported **median errors of 20.0 mm and 4.1°**. [S]
   - It is fine for coarse pose priors and demonstrations, but not for supervising navigation at the scale of anatomical planes.
   - Use NDI Polaris or Aurora, Atracsys, or a multi-camera OptiTrack rig for pose labels.
6. **Phantoms are the hidden major cost.**
   - Anatomically realistic fetal phantoms cost about $8.5–10k (Blue Phantom 18-week amniocentesis trainer $9,850.62 [V]; Kyoto Kagaku SPACE FAN-ST ≈ $9,800 [S]).
   - Full-torso TTE trainers cost about $30–47k [S].
   - The cheapest anatomically meaningful cardiac option is the Blue Phantom transparent heart model at $5,281.32 [V].
   - DIY gelatin phantoms cost about **$6.40–8 each** [V], but have no fetal or cardiac anatomy.

---

## 2. Device-by-device findings

### 2.1 Handheld / app-based POCUS probes

#### Butterfly Network: iQ+, iQ3 (Butterfly SDK and Butterfly Garden)

- **Price:**
  - iQ3 launched in Feb 2024 at **$3,899 plus membership** [S, HIT Consultant 2024-02-13].
  - A retailer lists the iQ3 at **$5,449** (regular price, membership required) [S, The Digital Health Store].
  - iQ+ "starts at **$2,699**", with a Core plan at **$299/yr** [S, butterflynetwork.com pricing/offers pages].
  - Butterfly's own pricing page sends buyers to a JavaScript store, so current prices could not be read [V].
  - There is a $200 student/resident discount [S].
- **SDK:** *Butterfly Imaging SDK*.
  - iOS: Swift Package `ButterflyImagingKit` (github.com/ButterflyNetwork/ImagingSDK-iOS). Requires iOS 18+ and Xcode 16.2. [V]
  - Android: "Developer Preview" (ImagingSDK-Android). Requires Android 13 / API 33+ and ARM64-v8a. [V]
  - Capabilities: read B-mode, Color Doppler and M-mode images, and set preset, mode, depth and gain [V]. The Android README also lists Multi-Slice, AutoFan and Biplane modes [V].
  - Images arrive as `UIImage`/`Bitmap` with metadata through a state callback [V].
- **Licence and terms:**
  - No LICENSE file exists in either repository (checked: 404) [V]. The binary target needs a **Butterfly access token issued during onboarding** and a **client key** [V].
  - "Internet connectivity is required … for periodic validation every 30 days" and "basic usage of the SDK is monitored" [V].
  - Apps should run only on Butterfly-supported devices, and beta OS releases are not supported [V].
  - Butterfly classes the SDK as non-medical-device software. The app provider is responsible for any regulatory clearance [V, butterflynetwork.com/ai-developers].
- **Access program:**
  - **Butterfly Garden** (launched Aug 2023) takes SDK applications on a rolling basis [V/S].
  - In Jan 2026 Butterfly announced a **Beam Steering API** (3D, multi-slice) for Garden developers, "expected H1 2026", subject to partner agreements [S]. Its release status on 2026-11-27 is **unverified**.
  - No academic programme or fee schedule was found [S].
- **Streaming level:** scan-converted only (B-mode, M-mode, Doppler) on the same device. No RF, IQ or pre-scan-converted data is documented [V for what is listed; U for absence].
- **Raw export:** not documented. The clinical app exports DICOM and images [U].
- **OS:** iOS and Android in-app only. There is no desktop SDK. Running the iOS SDK on an Apple Silicon Mac as an iPad app is **untested** [U].
- **Tracking:** no IMU is exposed in the SDK [V, not listed]. External optical or EM markers need a 3D-printed clip [U].
- **Fit for SonoGuide:**
  - Good for Level-1 live feedback **inside an iOS or Android app**, if Butterfly approves access.
  - Poor for RF or pre-scan work.
  - The 30-day online validation is a reproducibility risk.

#### Clarius: HD3 scanners (Cast API, Solum API, raw data, research packages)

- **Price (US store, fetched):**
  - **L7 HD3: $3,795**, plus Essentials at **$695/yr**. Alternatives: $1,785 every 3 years or $2,500 one-time [V, store.clarius.com].
  - The same page also shows an unexplained "$2,995" button [V].
  - **C3 HD3** (abdominal/OB) in Canada: **CA$4,750 + CA$785/yr** [S]. No US price was found.
  - **Research NRE** option in Canada: **CA$5,000** scanner plus CA$785/yr [S].
  - The Basic and Advanced research packages are **quote-only** [V, clarius.com/research].
- **SDKs (all on github.com/clariusdev, BSD-3-Clause [V]):**
  - **Cast API.** Needs the Clarius App running and connected to the probe. Works over Wi-Fi LAN or the probe's Wi-Fi Direct network [V].
    - Real-time cartesian (scan-converted) greyscale and Doppler images [V].
    - Real-time **polar, pre-scan-converted "raw images"** [V].
    - Real-time **9-DoF IMU** data [V].
    - **IQ and RF when frozen**, plus **interleaved real-time RF** when enabled in the app [V].
    - Features marked "**" (IMU, raw, RF) "may require separate software licensing" [V].
    - Clients: C API (desktop: Windows 10/11, Ubuntu 22.04/24.04, **macOS 10.15+**), Java/Android, Objective-C/iOS, and Python examples [V].
    - **No backwards or forwards compatibility**: the API version must match the app version [V].
  - **Solum API.** Standalone apps that talk directly to the probe, with no Clarius App needed. It requires **commercial OEM partner status ("purchasing bulk units on a quarterly basis")**, an OEM licence, per-probe certificates, and firmware from Clarius Cloud [V]. Not realistic for an undergraduate.
  - **Mobile API** (Android IPC): **deprecated** [V].
  - **raw** repository: Python/MATLAB readers, scan conversion, and RF/IQ/envelope format documentation [V].
- **Research packages** [V, clarius.com/research]:
  - *Basic*: beamformed RF, Cast API, IMU, GitHub access, support.
  - *Advanced*: channel data, photoacoustic sync, **Texo II** sequencing. It excludes Cast, RF and IMU.
- **PLUS:**
  - `DeviceClarius`: B-mode, RF and IMU ports, **Windows 64-bit only** [V].
  - `DeviceClariusOEM` (Solum) also exists [V].
  - A prebuilt `PlusApp-Clarius-Win64` package is available [V].
- **Tracking:** the built-in IMU gives orientation only, with no translation. For 6-DoF, attach external optical or EM markers [U].
- **Fit:** the best price-to-access ratio for SonoGuide. It is the only handheld found that streams pre-scan and RF data to a Mac through a public, permissively licensed API.

#### Philips Lumify

- **Price:** subscription "**starts at $199/month**", including the transducer and app. Outright purchase is quote-only [S, Philips regional pricing pages; the 2015 subscription agreement allows price changes].
- **SDK:** **no public Lumify SDK or developer programme was found** after several searches [S]. A 2018 Reacts tele-ultrasound integration exists, but it is a partnership, not an open SDK [S].
- **OS:** Lumify app on Android (Google Play) and iOS (App Store app id6446034492) [S].
- **PLUS:** `DevicePhilips` covers **only the iE33 3D cart system**. It needs a "Philips API, which is not available publicly" and runs on Windows 32-bit only [V]. Lumify is not covered.
- **Streaming level:** none for third parties. Screen capture only.
- **Fit:** poor for integration. Usable only through screen mirroring.

#### EchoNous Kosmos (Torso-One / Torso NXT, Lexsa)

- **Price:**
  - No official list price.
  - A third-party comparison site says "$4,995–7,995 per probe + $595/yr" [S, unverified aggregator].
  - "Kosmos Mobile from USD 7,500" and "Kosmos Plus < USD 21,000" [S].
  - The Torso NXT successor was announced 2026-10-19, under 510(k) K212100 [S].
- **SDK:** **none found** [S]. AI features (auto-EF, guidance) run inside EchoNous's own app.
- **OS:** Android (EchoNous/Samsung tablet bundles) [S, Wikipedia].
- **Streaming level:** none for third parties.
- **Fit:** clinically relevant, because it already offers AI cardiac guidance, but closed.

#### GE HealthCare Vscan Air (CL / SL)

- **Price:**
  - **$4,495** base package at the 2021 launch [S, MobiHealthNews].
  - Vscan Air CL "starting at **$4,999**" on GE's US shop [S; the page renders client-side and could not be read].
- **SDK:**
  - No Vscan Air-specific SDK was found.
  - GE's **Ultrasound Developer Program** offers APIs and SDKs, "low latency streaming of 2D/3D ultrasound data … supported by some ultrasound products", and on-device apps. Tracks are "Commercial partner" and "Ultrasound software developer". No product list, fees or academic track are published [V].
  - Data export from the app is DICOMweb to MyImageCloud or third-party clouds [S].
- **OS:** iOS and Android app [S].
- **Fit:** closed, apart from an unclear developer programme. Asking GE whether the programme covers Vscan Air is worth one email.

#### Exo Iris

- **Price:** **$3,500** at the US launch (Sep 2023) [S, Business Wire]. A subscription-free configuration was added later; its price was not found [S].
- **SDK:** none found. Integration is through Exo Works, PACS and VNA only [S].
- **Fit:** closed.

#### FUJIFILM Sonosite (PX, LX, Edge II etc.)

- **Price:** quote only [U]. These are cart or portable systems typically costing tens of thousands of dollars [U].
- **SDK:** none found [S].
- **Video:** PX and LX brochures list a **1080p digital video output**, and Sonosite training covers the PX "HDMI port" [S].
- **Fit:** good **video-output target** for a frame-grabber setup when borrowed from a department. Otherwise closed.

### 2.2 USB / PC-based probes with SDKs

#### Interson (SeeMore, SiMPLi GP-C01, SP-L01)

- **Price:** GP-C01 (99-7903) **$5,190** at MDMaxx [S]. SP-L01 is "Pro pricing" or quote [S].
- **SDK:**
  - Windows SDK for Visual Studio (C++ and .NET generations) [S].
  - PLUS supports `DeviceIntersonSDKCxx` (newer .NET SDK) and `DeviceIntersonArray`, and offers a prebuilt `PlusApp-Interson-MTC-3.7-Win32` [V].
  - SDK licence terms were not found [U].
- **Streaming level:** B-mode is documented. Older Interson SDK versions were reported to expose RF, but this is **unverified** [U].
- **OS:** Windows only (USB 2.0). No Linux or macOS driver was found [S].
- **Fit:** one of the few probes with a long PLUS track record. Needs a Windows host.

#### Telemed (MicrUs EXT-1H, ArtUs, SmartUs)

- **Price:** quote only [S].
- **SDK:**
  - **Usgfw2 SDK**, "distributed for free after signing an NDA" according to an older Telemed page [S]. A current MedicalExpo listing says "SDK available on request" [S].
  - ArtUs exposes beamformed RF at several pipeline stages (optional RF module). The ArtUs USS-2H variant reportedly gives 64-channel raw RF [S, manuals.plus copy of the Telemed manual].
  - PLUS `DeviceTelemed` is Windows 32/64-bit, "tested only with MicrUs" [V]. Prebuilt `PlusApp-Telemed-Win32/Win64` and `spryTrack-Telemed` packages exist [V].
- **Streaming level:** B-mode through PLUS; RF through the SDK on ArtUs [S].
- **OS:** Windows (Echo Wave II); an Echo Wave Android app also exists [S].
- **Fit:** a reasonable intermediate option if a quote comes in under about $10k. Windows host required.

### 2.3 Research (open) platforms

#### us4us: us4R-lite

- **Price:** quote only (sales@us4us.eu) [V].
- **Hardware:**
  - 32/64 RX and 128/256 TX channels; probes with up to 256 elements [V].
  - Current model RL-2024-PCIe; the Thunderbolt RL-2020 model is end-of-life [S, us4us docs].
  - Always needs a host PC [S].
- **Software:**
  - **ARRUS SDK, MIT licence** [V, GitHub LICENSE].
  - APIs in C++, C#, Python and MATLAB [V].
  - Host: **Ubuntu 20.04+ recommended, Windows 10/11 supported, no macOS**, plus an **NVIDIA GPU (CC ≥ 5.2) and CUDA** [V].
- **Data:** **channel RF** (full raw) [V].
- **Fit:**
  - The cheapest true channel-data platform.
  - Needs a Linux/NVIDIA workstation, which the Mac cannot provide.
  - Needs probes and adapters bought separately.

#### Verasonics Vantage / Vantage NXT (incl. Vantage 32 LE)

- **Price:**
  - No public list price [S].
  - Vantage 32 LE is "priced to be competitive with custom systems" [S].
  - Academic rental from core facilities: **CCNY Vantage 256 at $11/h federal and $17/h non-federal** [V]; **BU at $88/h for internal users** [S].
- **Software:** MATLAB scripting environment with hundreds of example scripts. An Acquisition SDK is an optional extra [S].
- **Data:** channel RF, full sequence control [S].
- **Fit:** access through collaboration (Section 7) rather than purchase.

#### Cephasonics (cQuest)

- **Status:**
  - In 2012–2013: cQuest API (C++ with a MATLAB front end); Firebird 64-channel at **$60,000 (2013)**; Griffin from **$1M (2013)** [S].
  - **No 2025–26 information found.** Treat as probably unavailable or OEM-only [U].

#### Ultrasonix and BK Medical (now part of GE HealthCare)

- **Ultrasonix** SonixTouch/RP with the Texo/Porta/Ulterius SDKs is legacy and runs on Windows XP Embedded [V, PLUS SupportedPlatforms and download page]. Units turn up on the used market and in older labs [U].
- **Clarius now sells "Texo II"** in its Advanced Research Package [V].
- **BK:**
  - PLUS `DeviceBkProFocus` supports the OEM interface (TCP/IP) and CameraLink RF capture [V/S].
  - According to a 2025–26 Slicer forum thread:
    - the OEM interface works without a research agreement at a few frames per second;
    - continuous streaming needs an **extra licence**;
    - RF needs the research interface plus a CameraLink grabber and a **research agreement**, probably only on older ProFocus systems [S].
  - BK systems are now hosted under gehealthcare.com [S].
- **Fit:** available only through a hospital or university partner that owns a BK system.

### 2.4 Low-cost wireless probes and other names in the brief

| Product | Price found | SDK | Notes |
|---|---|---|---|
| **Healcerion SONON 300C** | **$6,000** suggested retail (Engineering for Change, updated Feb 2024) [S] | None found [S] | Android/iOS app; FDA K151339 / K211665 [S] |
| **Konted (Beijing Konted) C10 series** | Marketplace listings **$1,150–1,640** (C10XL/C10RL, MadeInChina); eBay C10RL **$2,280** [S] | None public [S] | Wi-Fi (C10CW also USB-C); iOS/Android/Windows apps ("MY USG", "WirelessKUS"); FDA K231354, K261081 [S] |
| **Generic "Wuhan-style" Wi-Fi probes** (e.g. SIFULTRAS, unbranded) | eBay listing **≈$950** [S]; Wifiultras 3-in-1 **$3,995** [S] | None public [S] | iOS/Android/Windows viewer apps; 802.11 at 5 GHz; certification and warranty unclear [S] |
| **SonoQue** (O2 Lifecare) | Not found | None found [S] | Real company: US trademark (O2 Lifecare, 2020), iOS app "SonoQue" / "SonoQue Pro" [S] |
| **Lithoz** | n/a | n/a | **Not an ultrasound imaging vendor.** No ultrasound product was found; it is known for ceramic 3D printing [U]. Excluded. |

**Limits of low-cost Wi-Fi probes** (general, mostly [U]):
- Closed viewer apps, so the only image path is screen mirroring.
- Few elements (64–128 [S]), so lateral resolution is lower.
- Sparse or absent regulatory documentation and support.
- Wi-Fi latency and jitter.
- Fragile app availability: apps disappear from stores.
- Firmware may change without notice.

Several third-party reverse-engineering attempts exist [U]. They carry legal and ToS risk and are not recommended.

---

## 3. Streaming / SDK capability matrix

Legend: ✅ documented · ⚠️ licence/approval/partner needed · ❌ not available or not found · ? unknown

| Device | Public SDK | SDK licence | Live scan-converted B-mode | Live pre-scan (polar) | RF/IQ | IMU | macOS | iOS | Android | Windows | Linux | PLUS driver |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Clarius HD3 (Cast) | ✅ | BSD-3 | ✅ | ✅ | ⚠️ frozen; ⚠️ interleaved live RF | ⚠️ 9-DoF | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ Win64 |
| Clarius (Solum) | ⚠️ OEM partners | BSD-3 code + OEM licence | ✅ | ? | ⚠️ "raw data capture" | ? | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ (ClariusOEM) |
| Butterfly iQ+/iQ3 | ⚠️ application | Proprietary binary, token + 30-day check | ✅ (+M-mode, Doppler) | ❌ | ❌ | ❌ | ❌ (?) | ✅ iOS 18+ | ✅ preview, Android 13+ | ❌ | ❌ | ❌ |
| Philips Lumify | ❌ | — | ❌ (screen only) | ❌ | ❌ | ❌ | ❌ | app | app | ❌ | ❌ | ❌ (iE33 only) |
| EchoNous Kosmos | ❌ | — | ❌ | ❌ | ❌ | ❌ | ❌ | ? | app | ❌ | ❌ | ❌ |
| GE Vscan Air | ⚠️ Dev Program (scope unclear) | ? | ? | ? | ? | ? | ❌ | app | app | ❌ | ❌ | ❌ |
| Exo Iris | ❌ | — | ❌ | ❌ | ❌ | ❌ | ❌ | app | ? | ❌ | ❌ | ❌ |
| Sonosite PX/LX | ❌ | — | via 1080p video out | ❌ | ❌ | ❌ | — | — | — | — | — | via frame grabber |
| Interson USB | ✅ (vendor) | ? | ✅ | ? | ? | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ | ✅ Win32 |
| Telemed MicrUs/ArtUs | ⚠️ NDA | NDA, free [S] | ✅ | ? | ✅ ArtUs (RF module) | ❌ | ❌ | ❌ | app | ✅ | ❌ | ✅ Win32/64 |
| us4R-lite | ✅ | MIT (ARRUS) | ✅ (DIY beamforming) | ✅ | ✅ channel RF | ❌ | ❌ | ❌ | ❌ | ✅ | ✅ | ❌ (not listed) |
| Verasonics Vantage | ✅ (with system) | Proprietary | ✅ | ✅ | ✅ channel RF | ❌ | ❌ | ❌ | ❌ | ? | ? | community configs [S] |
| BK (ProFocus/bk3000/5000) | ⚠️ OEM i/f | Agreement | ✅ OEM (slow without licence) | ? | ⚠️ CameraLink + agreement | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ | ✅ (on request) |
| Ultrasonix (legacy) | ✅ Texo/Ulterius | Proprietary | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ | ✅ XP | ❌ | ✅ |
| Konted / SONON / generic Wi-Fi | ❌ | — | screen only | ❌ | ❌ | ❌ | ❌ | app | app | some | ❌ | ❌ |

---

## 4. Video-output path (frame grabbers)

When a scanner has no SDK, capture its display.

- **Cart systems with HDMI/DVI out** (e.g. Sonosite PX/LX 1080p out [S]): connect a USB frame grabber. Most modern grabbers are UVC devices, so the Mac sees them as webcams. Read them with OpenCV or AVFoundation, crop the ultrasound sector, and read depth from on-screen OCR or a fixed preset.
- **Magewell USB Capture HDMI Gen 2:**
  - Max input 2048×1080 at 60 fps [S, Magewell spec].
  - Retailers list Windows, Linux and Mac support, and UVC [S].
  - Price **$249.99** (eBay) to **$319** (Camcor) [S].
- **Epiphan DVI2USB 3.0:**
  - This is PLUS's recommended model (`DeviceEpiphan`; Windows, macOS, Linux) [V].
  - It is **discontinued** [S, Epiphan forum and retailer]. Look for it used.
  - PLUS says its `DeviceEpiphan` driver does not support Epiphan AV.io; use Media Foundation or OpenCV video instead [V].
- **App-based probes (Butterfly, Lumify, Kosmos, Vscan, Wi-Fi probes):**
  - iPhone/iPad: mirror the screen to the Mac over USB with QuickTime/AVFoundation (iOS screen capture).
  - Android: use `scrcpy`.
  - This gives **display-level B-mode with UI overlays and compression** [U].
  - Check each vendor's EULA before redistributing captured data.
- **Limits of this path:**
  - 8-bit display images after post-processing.
  - Depth and gain unknown unless parsed from the screen.
  - About 1–3 frames of added latency [U].
  - Needs temporal calibration against the tracker (PLUS provides temporal calibration [U]).

---

## 5. Pose tracking

### 5.1 Hardware

| Tracker | Type | Accuracy (vendor) | Price | PLUS device | Notes |
|---|---|---|---|---|---|
| **NDI Polaris Vega XT/VT/ST** | Optical (IR, passive/active) | 0.12–0.15 mm RMS; XT up to 400 Hz, <3 ms latency [V] | Quote [S] | `DeviceNDI` (Win/macOS/Linux; Vega over network) [V] | Gold standard in IGT labs |
| **NDI Polaris Lyra** | Optical, compact | 0.20–0.25 mm RMS, 125 Hz [V] | Quote | `DeviceNDI` "any NDI device using the common API" [V]; Lyra not named [V] | Cheaper NDI tier [U] |
| **NDI Aurora** | Electromagnetic | (not fetched) | Quote [S] | `DeviceNDI` [V] | No line of sight needed; sensitive to metal [U] |
| **Polhemus Patriot / Viper** | Electromagnetic | — | Patriot DB **$2,920 (2010 press release)** [S]; Viper ≈ $6k (2024, community wiki) [S]; current price by quote | Not listed in PLUS devices index [V] (needs custom bridge) | — |
| **Ascension 3D Guidance** | EM | — | Discontinued / used [U] | `DeviceAscension3DG` [V] | — |
| **OptiTrack Flex 13** | Optical motion capture | — | **$1,199 per camera** [S, OptiTrack buy page; older page $1,099]; Motive licence extra [U] | `DeviceOptiTrack` [V] | Needs ≥ 3 cameras for robust 6-DoF; Motive runs on Windows [U] |
| **Atracsys spryTrack / fusionTrack** | Optical | — | Quote [S] | `DeviceAtracsys`; prebuilt `spryTrack-…-Win64`, `fusionTrack-Win64` [V] | Has an SDK [S] |
| **Claron MicronTracker** | Optical (visible) | — | Legacy [U] | `DeviceMicronTracker` [V] | — |
| **Webcam + ArUco/AprilTag** | Monocular optical | Single ArUco on SR300: **median 20.0 mm / 4.1°** [S, Asselin 2018] | Webcam (price not verified) + printed markers | `DeviceOpticalMarkerTracker` (OpenCV/ArUco, any PLUS video source) [V] | Fine for coarse priors and demos, not ground truth |
| **Intel RealSense / Azure Kinect** | RGB-D | — | — | `DeviceIntelRealSense`, `DeviceAzureKinect` [V] | Depth fusion helps somewhat [S] |
| **Clarius built-in IMU** | 9-DoF IMU (orientation) | — | Included; may need licence [V] | Through `DeviceClarius` (Windows) [V] | Orientation only; drifts in yaw near metal [U] |
| **Adafruit BNO085** | 9-DoF fusion IMU | — | **$29.50** (Adafruit 4754, in stock) [V] | Not native. Use `DeviceOpenIGTLinkTracker` fed by a Python/pyigtl bridge [U] | Needs a microcontroller (price not verified) |
| **Xsens MTi-3 dev kit (Movella)** | Industrial AHRS | — | **$417.06** (Arrow, MTi-3-5A-DK) [S] | Not native; bridge as above [U] | Better drift and timestamps than BNO085 [U] |
| **PhidgetSpatial / CH Robotics / Microchip / WitMotion** | IMUs | — | — | Native PLUS devices [V] | Easiest IMUs to integrate with PLUS |

### 5.2 Software stack: PLUS, OpenIGTLink, 3D Slicer and SlicerIGT

- **PLUS Toolkit:**
  - BSD-style licence [V]. Stable 2.8.0; 2.9.0 nightly [V].
  - Handles acquisition, synchronisation, spatial and temporal calibration, and volume reconstruction.
  - Broadcasts over **OpenIGTLink** (BSD-3 [V]) to 3D Slicer with SlicerIGT (BSD-3 [V]).
  - Supported ultrasound devices: BK ProFocus, Clarius, ClariusOEM, Interson (two drivers), Philips (iE33), Ultrasonix (SonixVideo), Telemed, Capistrano Labs, and a simulator [V].
  - Video capture: Epiphan, IC Capturing, Media Foundation, OpenCV video, VFW, Spinnaker, Blackmagic DeckLink [V].
- **Apple Silicon reality:**
  - Prebuilt PLUS is **Windows-only**. macOS and Linux need source builds [V].
  - The Clarius, Telemed and Interson PLUS drivers are **Windows-only** [V].
  - 3D Slicer's official macOS build reportedly runs as **x86_64 under Rosetta**; a native arm64 build is work in progress [S].
- **Recommended architecture for a Mac user:**
  - **(a)** Mac-native acquisition in Python:
    - Clarius Cast Python/C API on macOS [V], **arm64 support to be confirmed** [U];
    - OpenCV ArUco or pyigtl for the tracker;
    - `pyigtl` (supports IMAGE, TRANSFORM, STRING and POINT [S]) publishes to Slicer.
  - **(b)** A small Windows PC (price not verified) runs PlusServer with the vendor drivers and streams OpenIGTLink to the Mac over Ethernet.
  - Option (b) is the path best supported by the community for tracked ultrasound with NDI, OptiTrack or Atracsys.

---

## 6. Phantoms for the target views

| Phantom | Target views | Price | Source / date | Notes |
|---|---|---|---|---|
| **DIY gelatin (Knox) 1:8 / 1:10** | Probe-handling practice, needle targets; **no fetal or cardiac anatomy** | **$8 / $6.40 per phantom** | Zhao et al., J Am Soc Cytopathol 2023 (Table 1) [V] | Keeps about 1 week at 4 °C [V]; add psyllium or flour for speckle [V mentions recipes]; agar variant possible |
| **CIRS / Sun Nuclear Model 065-20 / 065-36** | Fetal training, 20-week / 36-week fetus | Quote | Sun Nuclear datasheet [S] | Zerdine; includes probe cover |
| **CIRS / Sun Nuclear Model 068 (Fetal Ultrasound Biometrics)** | **CRL, BPD, FL, AC** biometry planes; ~21-week fetus | Quote | Sun Nuclear 068 datasheet [S] | Best match for **standard fetal biometry planes** |
| **Kyoto Kagaku US-7A SPACE FAN-ST** | Mid-trimester fetal screening (~23 wk), full torso | **≈ $9,800** (earlier listing $9,000) | GT Simulators listing [S] | Ships in 8–10 weeks [S] |
| **Kyoto Kagaku US-7B SPACE FAN-ST Heart** | Adds **fetal echocardiography** planes | Quote ("available upon request") | KK page [V], GT Simulators [S] | Only fetal-heart phantom found |
| **CAE Blue Phantom BP1610 Amniocentesis (18-week fetus)** | Fetal anatomy in amniotic fluid | **$9,850.62** (Anatomy Warehouse, page fetched); other resellers $8,256–10,701 [S] | [V]/[S] | 2–3 month lead time [V] |
| **CAE Blue Phantom BPH700-C Transparent Cardiac Echo** | Transthoracic echo views (vendor: "standard and advanced TTE views") | **$5,281.32** | Anatomy Warehouse page [V] | Cheapest anatomical cardiac option found |
| **CAE Blue Phantom TTE (+/- TEE) full torso** | Full TTE windows (PLAX/PSAX/A4C/subcostal [U]) | **$30,340.80** (Elevate Health) – **$46,766.59** (Ward's) | [S] | Research-grade |
| **True Phantom Solutions newborn torso** | Neonatal (not fetal) | **$4,312–5,530** | GT Simulators / Anatomy Warehouse [S] | Prices disagree between pages |
| **Dynamic cardiac phantoms** (e.g. pulsatile heart simulators) | Moving myocardium | Quote [U] | — | Only through a lab collaboration |

**Phantom risk:** commercial phantoms are static (except dynamic ones) and few in number. A model trained on them will overfit to one fetus or heart geometry. Use them to **validate the pipeline and pose labels**, not to claim clinical generalisation.

---

## 7. Research-collaboration routes

1. **University IGT and ultrasound labs that run PLUS and Slicer.** Examples: PerkLab (Queen's University), the developers of PLUS and SlicerIGT [V, Asselin 2018 PDF hosted by PerkLab]. Labs like this typically own NDI Polaris or Aurora and BK or Telemed systems.
2. **Core facilities that rent Verasonics time:**
   - CCNY's Vantage 256 core: **$11/h federal, $17/h non-federal, available 24/7** [V].
   - BU's Biomedical Imaging Center: **$88/h, internal users** [S].
   - Rental gives channel-RF experiments without buying a system.
3. **Vendor research programmes:**
   - Clarius research packages (quote) [V].
   - Butterfly Garden SDK application [V].
   - GE Ultrasound Developer Program ("Ultrasound software developer" track) [V].
   - Telemed SDK under NDA [S].
   - us4us quotes for academic users [V].
4. **Hospital POCUS or sonography education departments.** These often own Sonosite or GE carts with HDMI out, plus fetal and echo phantoms. A supervised, phantom-only data-collection agreement is the cheapest way to get cart-quality video and expensive phantoms.
5. **Human-subject scanning (especially pregnant volunteers) needs IRB/REC approval** and supervision by qualified sonographers or clinicians [U]. Plan phantom-only work unless you are embedded in such a lab.

---

## 8. Three proposed configurations

### Configuration A: Low-cost (< ~$3k)

Goal: **Level-1 feedback on live video** (view classification, plane-quality score, simple "tilt or slide" cues), using coarse pose priors only.

| Item | Choice | Price | Status |
|---|---|---|---|
| Probe | **Butterfly iQ+** (apply for the Butterfly SDK); fallback is a screen-mirrored closed probe | $2,699 + Core $299/yr | [S] |
| Alternative probe | Konted C10-series or generic Wi-Fi probe (screen mirroring only) | $950–1,640 (marketplace) | [S] |
| Image path | Butterfly SDK in an iOS app on iPhone/iPad, **or** QuickTime/AVFoundation iOS screen capture to the Mac | $0 (needs an iPhone or iPad you own) | [V]/[U] |
| Coarse orientation | Adafruit BNO085 + microcontroller, timestamps bridged with `pyigtl` | $29.50 + MCU (price not verified) | [V]/[U] |
| Coarse position | Mac or USB webcam + ArUco/AprilTag cube on the probe, OpenCV on macOS | Webcam price not verified; markers ≈ printing cost | [U] |
| Phantoms | DIY gelatin/agar phantoms with embedded objects; borrow anatomical phantoms where possible | ~$6.40–8 each | [V] |
| Software | Python, OpenCV, pyigtl, 3D Slicer (Rosetta) | Free (BSD/MIT) | [V]/[S] |
| **Approximate first-year total** | | **≈ $3.0–3.1k** (Butterfly route) or **≈ $1.0–1.7k** (Wi-Fi probe route) | |

- **Experiments enabled:**
  - Real-time view and quality inference on display-level B-mode.
  - UI and feedback-loop studies.
  - Latency measurement.
  - Orientation-conditioned guidance using the IMU.
  - Simulated "pose-labelled" sweeps on a DIY phantom with ±cm accuracy.
- **Not enabled:** reliable pose supervision, raw or pre-scan data, or realistic fetal and cardiac anatomy.
- **Key risks:**
  - Butterfly may decline or delay SDK access.
  - The 30-day online validation.
  - Screen-captured frames include UI overlays and compression.
  - ArUco error of about 20 mm makes the pose labels weak.

### Configuration B: Intermediate (~$5–20k)

Goal: **tracked acquisitions** for pose-supervised navigation on realistic phantoms, plus access to pre-scan and RF data.

| Item | Choice | Price | Status |
|---|---|---|---|
| Probe | **Clarius C3 HD3** (OB/abdominal) or **L7 HD3**; PA HD3 for cardiac (price not verified) | L7: $3,795 + $695/yr [V]; C3: CA$4,750 + CA$785/yr [S] | — |
| Research licence | Clarius Basic Research Package (Cast, beamformed RF, IMU) | Quote (CA "Research NRE" CA$5,000 [S]) | — |
| Acquisition | Clarius Cast C/Python API on the Mac (pre-scan B-mode + IMU + RF), **or** PlusServer on a Windows mini-PC (`DeviceClarius`) | Windows PC price not verified | [V] |
| Tracker (choose one) | (i) **3–4× OptiTrack Flex 13** + Motive; (ii) **NDI Polaris Lyra** (quote); (iii) **Atracsys spryTrack** (quote) | (i) $3,597–4,796 cameras [S] + Motive (not verified) | [S] |
| Probe marker | 3D-printed clip with passive spheres or rigid body; pivot and stylus calibration in SlicerIGT / PLUS fCal | Spheres from tracker vendor (quote) | [U] |
| Phantom (choose 1–2) | **CIRS 068** biometry (quote); **Kyoto Kagaku SPACE FAN-ST** ≈ $9,800 [S]; **Blue Phantom BPH700-C** transparent cardiac $5,281.32 [V] | $5.3–15k | — |
| **Approximate total** | | **≈ $10k (Clarius + OptiTrack + cardiac phantom) to ≈ $20k (+ fetal phantom)**, excluding quote-only items | |

- **Experiments enabled:**
  - 6-DoF tracked sweeps (OptiTrack and Lyra give sub-millimetre to millimetre accuracy [V for Lyra]) synchronised with pre-scan frames.
  - Pose-supervised plane-finding models: image → relative pose to the standard plane.
  - 3D volume reconstruction (PLUS) to generate synthetic slices for training.
  - Comparison of IMU-only and optical pose.
  - RF and pre-scan ablations.
- **Key risks:**
  - Clarius app/API version lock ("no backwards compatibility").
  - Wi-Fi latency and jitter, so temporal calibration is mandatory.
  - The PLUS Clarius driver is Windows-only.
  - Quote-only items can push the cost past $20k.
  - The phantoms take 2–3 months to arrive.
  - Optical line-of-sight occlusion by the hand.

### Configuration C: Research-grade (institutional / collaboration)

Goal: **ground-truth-quality pose plus channel-level data**, cart-quality imaging, and realistic dynamic anatomy.

| Item | Choice | Price | Status |
|---|---|---|---|
| Scanner | **Verasonics Vantage** (rented core time, $11–17/h at CCNY [V]) **or** us4R-lite (quote [V]) on Linux/NVIDIA; plus a clinical cart (GE, Sonosite, BK) with HDMI out or BK OEM streaming | Quote / rental | — |
| Handheld | Clarius HD3 with Basic + Advanced research packages (channel data, Texo II) | Quote [V] | — |
| Tracking | **NDI Polaris Vega XT** (0.12 mm, 400 Hz [V]) and/or **NDI Aurora** EM | Quote | — |
| Video | Magewell USB Capture HDMI Gen 2 ($249.99–319 [S]) or Epiphan DVI2USB 3.0 (used) | — | — |
| Phantoms | Blue Phantom full-torso TTE ($30–47k [S]); Kyoto Kagaku US-7B fetal heart (quote); CIRS 065/068 (quote); dynamic cardiac phantom (quote) | $30k+ | — |
| Compute | Windows or Linux workstation with NVIDIA GPU for PLUS and ARRUS; the Mac for model development | Not priced | — |

- **Experiments enabled:**
  - Sub-millimetre pose labels for navigation policies.
  - Beamforming-aware perception (RF and IQ inputs).
  - Closed-loop guidance with ground-truth plane error.
  - Domain-shift studies (handheld vs cart vs research beamformer).
  - Robot-held probe studies, which PLUS supports for KUKA [V features list].
- **Key risks:**
  - Dependence on a host lab: scheduling, IP, and data-sharing agreements.
  - Long lead times.
  - EM distortion near metal.
  - Human-subject protocols (IRB) are required for any volunteer scanning.
  - Funding is needed for consumables and service.

---

## 9. Cross-cutting risks and mitigations

| Risk | Detail | Mitigation |
|---|---|---|
| **SDK access and ToS** | Butterfly SDK needs onboarding, a token, monitoring and 30-day re-validation [V]. Solum is OEM-only [V]. Lumify, Kosmos, Iris and Vscan Air have no SDK [S]. | Base the design on Clarius Cast (BSD-3). Keep a screen-capture fallback. Read each EULA before publishing data. |
| **Version lock** | Cast must match the Clarius App version exactly [V]. | Pin the app and firmware version. Archive the matching Cast release. Disable auto-update during studies. |
| **Apple Silicon** | PLUS binaries are Windows-only. PLUS ultrasound drivers are Windows-only. Slicer runs under Rosetta [V/S]. | Use a Windows PLUS box, or a Python-native pipeline that publishes OpenIGTLink. |
| **Pose accuracy** | Single-marker webcam ArUco: median 20 mm / 4.1° [S]. IMU yaw drift [U]. | Use ArUco only for priors. Use NDI, OptiTrack or Atracsys for labels. Report calibration error (pivot RMS, PLUS fCal). |
| **Temporal sync** | Wireless probes add variable latency [U]. | PLUS temporal calibration, or a hardware sync pulse (the Clarius raw repo documents an in-app "hardware sync pulse" [V]). |
| **Data level** | Screen capture = post-processed 8-bit display data. Butterfly = scan-converted only. | Record acquisition metadata (preset, depth, gain). Prefer pre-scan data (Clarius) for learning. |
| **Phantom realism and cost** | Few static geometries; $5–47k; 2–3 month lead times [V/S]. | Mix DIY phantoms (pipeline testing) with borrowed anatomical phantoms. Never claim clinical validity from phantom-only data. |
| **Regulatory and ethics** | SonoGuide is research software. Vendors state their SDKs are non-medical [V]. Volunteer scans need IRB approval [U]. | Phantom-first. Run human studies only under an institutional protocol with qualified supervision. |
| **Price volatility** | Stores render prices client-side; retailers disagree by up to about 30% [V]. | Re-confirm every price at purchase. Request written academic quotes. |

---

## 10. Open questions to send to vendors

1. **Clarius:**
   - Academic price for the Basic Research Package.
   - Whether the Cast macOS binaries are **arm64-native**.
   - Whether interleaved RF streaming works at a usable frame rate on the C3 HD3 and PA HD3.
2. **Butterfly:**
   - Academic eligibility and fees for the SDK.
   - Whether the 2026 Beam Steering / AutoFan API is live.
   - Whether any pre-scan or IMU data is exposed.
3. **GE HealthCare:** whether the Ultrasound Developer Program covers Vscan Air streaming.
4. **Telemed:** current SDK terms (NDA), and MicrUs EXT-1H and ArtUs academic prices.
5. **NDI:** academic pricing for Polaris Lyra versus Vega ST, and Aurora tabletop field generator pricing.
6. **Sun Nuclear (CIRS):** quotes for the 065-20 and 068.

---

## 11. References

All accessed 2026-11-27 unless noted. [V], [S] and [U] as defined in Section 0.

1. Butterfly Network, *ImagingSDK-iOS* README and Docs/AccessToken.md. https://github.com/ButterflyNetwork/ImagingSDK-iOS [V]
2. Butterfly Network, *ImagingSDK-Android* README (Developer Preview). https://github.com/ButterflyNetwork/ImagingSDK-Android [V, raw README]
3. Butterfly Network, AI developers / SDK page. https://butterflynetwork.com/ai-developers [V]
4. Butterfly Network press release, "Butterfly Garden AI Marketplace" (2023-08-03). https://www.butterflynetwork.com/press-releases/butterfly-network-launches-butterfly-garden-ai-marketplace-for-custom-ai-applications [S]
5. Butterfly Network, "Extend 3D imaging capabilities to Butterfly Garden developers" (2026-01-06). https://www.nasdaq.com/press-release/butterfly-network-extend-its-proprietary-3d-imaging-capabilities-butterfly-garden [S]
6. HIT Consultant, "Butterfly launches iQ3" (2024-02-13). https://hitconsultant.net/2024/02/13/butterfly-launches-iq3-a-next-generation-point-of-care-ultrasound-system [S]
7. The Digital Health Store, Butterfly iQ3 listing. https://thedigitalhealthstore.com/products/butterfly-iq3%e2%84%a2-portable-ultrasound-device-1-or-2-probes [S]
8. Butterfly Network pricing page. https://www.butterflynetwork.com/pricing [V: no prices shown]; iQ+ $2,699 and Core $299/yr from butterflynetwork.com pricing/offers snippets [S]
9. Clarius, *Cast API* README and LICENSE (BSD-3). https://github.com/clariusdev/cast [V]
10. Clarius, *Solum API* README and LICENSE. https://github.com/clariusdev/solum [V]
11. Clarius, *raw* research tools. https://github.com/clariusdev/raw [V]
12. Clarius, *mobileapi* (deprecation notice). https://github.com/clariusdev/mobileapi [V]
13. Clarius, Research Toolkits / research packages. https://clarius.com/research/ [V]
14. Clarius US store, L7 HD3 package. https://store.clarius.com/products/package-l7-scanner-hd3 [V]
15. Clarius Canada, C3 HD3 package. https://ca.clarius.com/products/package-c3-scanner-hd3 [S]
16. Clarius Canada, Research – NRE. https://ca.clarius.com/products/research-nre [S]
17. PLUS Toolkit, DeviceClarius. https://pluslib.readthedocs.io/en/latest/devices/DeviceClarius.html [V]
18. Philips Lumify pricing (regional). https://www.philips.sa/healthcare/sites/lumify/lumify-pricing [S]
19. Philips, Lumify Subscription Agreement. https://www.documents.philips.com/doclib/enc/11386820/Lumify_Subscription_Agreement.pdf [S]
20. Lumify Handheld Ultrasound (iOS App Store). https://apps.apple.com/us/app/lumify-handheld-ultrasound/id6446034492 [S]
21. PLUS Toolkit, DevicePhilips (iE33). https://pluslib.readthedocs.io/en/latest/devices/DevicePhilips.html [V]
22. EchoNous (Wikipedia). https://en.wikipedia.org/wiki/EchoNous [S]
23. EchoNous Torso NXT announcement (2026-10-19). https://www.webull.com/news/15775136563801089 [S]
24. MobiHealthNews, GE Vscan Air launch (2021). https://www.mobihealthnews.com/news/ge-healthcare-announces-its-first-wireless-portable-ultrasound-device [S]
25. GE HealthCare, Vscan Air CL shop. https://www.gehealthcare.com/en-us/shop/equipment/vscan-air-cl [S; page renders client-side]
26. GE HealthCare, Ultrasound Developer Program. https://www.gehealthcare.com/en/products/ultrasound-developer-program [V]
27. GE HealthCare, Vscan Air CL datasheet. https://www.gehealthcare.com/-/jssmedia/GEHC/US/Files/Products/Ultrasound/Vscan-Air-CL-datasheet [S]
28. Business Wire, "Exo introduces Exo Iris" (2023-09-26). https://www.businesswire.com/news/home/20230926600687/en [S]
29. AuntMinnie, Exo subscription-free option. https://www.auntminnie.com/clinical-news/ultrasound/news/15831624/exo-imaging-exo-expands-iris-handheld-ultrasound-with-subscriptionfree-option [S]
30. Sonosite LX brochure. https://www.sonosite.com/sites/default/files/Sonosite_LX_product_brochure_MKT03597_US_rev_C.pdf [S]; Sonosite PX brochure. https://www.sonosite.com/sites/default/files/Sonosite_PX_product_brochure_MKT03426_US_rev_H.pdf [S]
31. PLUS Toolkit, DeviceIntersonSDKCxx. https://pluslib.readthedocs.io/en/latest/devices/DeviceIntersonSDKCxx.html [S]
32. MDMaxx, Interson GP-C01 listing. https://mdmaxx.com/products/interson-99-7903-simplivue-gp-c01-point-of-care-usb-ultrasound-for-general-purpose-imaging [S]
33. PLUS Toolkit, DeviceTelemed. https://pluslib.readthedocs.io/en/latest/devices/DeviceTelemed.html [V]
34. Telemed ArtUs RF Data Control manual (copy). https://manuals.plus/telemed/artus-rf-data-control-manual [S]
35. MedicalExpo, Telemed product (SDK on request). https://medicalexpo.com/prod/telemed/product-4580389-1127156.html [S]
36. us4us, us4R-lite product page. https://us4us.eu/product/us4r-lite/ [V]
37. us4us, ARRUS installation docs. https://us4useu.github.io/arrus-toolkit/content/installation/index.html [V]; ARRUS LICENSE (MIT). https://github.com/us4useu/arrus [V]
38. us4us, us4R-lite hardware docs. https://us4useu.github.io/us4r-lite-user-docs/content/2_hardware.html [S]
39. Verasonics, Vantage 32 LE. https://verasonics.com/vantage-32-le/ [S]
40. CCNY Core Facilities, Verasonics Vantage 256. https://www.ccny.cuny.edu/corefacilities/verasonics-vantage-256-ultrasound-system [V]
41. Boston University BIC, Verasonics Vantage 256. https://www.bumc.bu.edu/camed/research-impact/cores/biomedical-imaging-center/verasonics-vantage-256-ultrasound-system/ [S]
42. AuntMinnie, "Cephasonics debuts new US research systems" (2013). https://www.auntminnie.com/clinical-news/ultrasound/article/15605520/cephasonics-debuts-new-us-research-systems [S]
43. PLUS Toolkit, DeviceBkProFocus. https://pluslib.readthedocs.io/en/latest/devices/DeviceBkProFocus.html [S]
44. 3D Slicer forum, "RF data streaming from the BK Activ". https://discourse.slicer.org/t/rf-data-streaming-from-the-bk-activ/48025 [S]
45. Engineering for Change, Healcerion SONON 300C. https://www.engineeringforchange.org/solutions/product/healcerion-sonon-300c/ [S]
46. FDA 510(k) K231354 (Beijing Konted). https://fda.innolitics.com/device/K231354 [S]; MadeInChina Konted listings. https://www.madeinchina.com/mall/show-Portable-Wireless-Ultrasound-Scanner-with-128-Elements-Probe_1026530.html [S]
47. eBay generic Wi-Fi probe listing. https://www.ebay.de/itm/145425931169 [S]
48. SonoQue app (App Store). https://apps.apple.com/us/app/id1550030450 [S]; SONOQUE trademark. https://trademarkdir.com/trademark/sonoque-88805941 [S]
49. PLUS Toolkit, DeviceEpiphan. https://pluslib.readthedocs.io/en/latest/devices/DeviceEpiphan.html [V]
50. Epiphan forum, DVI2USB discontinued. https://epiphan.com/forum/t/epiphan-streaming-to-plus-server-dvi2usb-discontinued/4316 [S]
51. Magewell, USB Capture HDMI Gen 2 specifications. https://magewell.com/tech-specs/usb-capture-hdmi-gen-2 [S]; Camcor listing. https://www.camcor.com/cgi-bin/cat/id=1559322994&cmd=print [S]
52. PLUS Toolkit, Download page. https://plustoolkit.github.io/download [V]
53. PLUS Toolkit, Supported devices index. https://pluslib.readthedocs.io/en/latest/devices/index.html [V]; Features. https://plustoolkit.github.io/features [V]; Supported platforms. https://pluslib.readthedocs.io/en/latest/SupportedPlatforms.html [V]
54. PLUS licence. https://github.com/PlusToolkit/PlusLib/blob/master/License.txt [V]; Lasso A. et al., "PLUS: Open-source toolkit for ultrasound-guided intervention systems", IEEE TBME 61(10):2527–37, 2014. doi:10.1109/TBME.2014.2322864
55. OpenIGTLink licence. https://github.com/openigtlink/OpenIGTLink [V]; SlicerIGT licence. https://github.com/SlicerIGT/SlicerIGT [V]; pyigtl. https://github.com/lassoan/pyigtl [S]
56. 3D Slicer forum, "Apple Silicon 3D Slicer build". https://discourse.slicer.org/t/apple-silicon-3d-slicer-build/44552 [S]; Slicer macOS build docs. https://slicer.readthedocs.io/en/latest/developer_guide/build_instructions/macos.html [S]
57. NDI, Polaris family. https://www.ndigital.com/polaris/ [V]
58. PLUS Toolkit, DeviceNDI. https://pluslib.readthedocs.io/en/latest/devices/DeviceNDI.html [V]
59. OptiTrack, Flex 13 buy page. https://optitrack.com/cameras/flex-13/buy [S; HTTP 429 on fetch]
60. Surgical Robotics Technology, Atracsys spryTrack. https://www.surgicalroboticstechnology.com/company/atracsys-llc/sprytrack/ [S]
61. Polhemus, Patriot DB announcement (2010, via CGW). https://www.cgw.com/Press-Center/News/2010/Polhemus-Announces-Patriot-DB-Tracking-Product.aspx [S]; XVRWiki, Viper 4. https://xvrwiki.org/wiki/Viper_4 [S]
62. Adafruit, BNO085 breakout (product 4754). https://www.adafruit.com/product/4754 [V]
63. Arrow, Xsens MTi-3 development kit. https://www.arrow.com/en/products/mti-3-0i-dk/xsens-technologies-bv [S; HTTP 503 on fetch]
64. Asselin M., Lasso A., Ungi T., Fichtinger G., "Towards webcam-based tracking for interventional navigation", Proc. SPIE 10576, 2018. https://labs.cs.queensu.ca/perklab/wp-content/uploads/sites/3/2024/02/Asselin2018a.pdf [S]
65. PLUS Toolkit, DeviceOpticalMarkerTracker. https://pluslib.readthedocs.io/en/latest/devices/DeviceOpticalMarkerTracker.html [V]
66. Sun Nuclear, Model 065 datasheet. https://www.sunnuclear.com/uploads/documents/datasheets/065-DS-121720.pdf [S]; Model 068 datasheet. https://www.sunnuclear.com/uploads/documents/datasheets/068-DS-072120.pdf [S; 404 on fetch]
67. Kyoto Kagaku, recommended ultrasound phantoms (US-7B). https://www.kyotokagaku.com/en/event/sdms_echo.html [V]; US-7 product page. https://www.kyotokagaku.com/en/products_introduction/us-7/ [S]
68. GT Simulators, SPACE FAN-ST (KK-US-7A). https://gtsimulators.com/products/fetus-ultrasound-exam-phantom-space-fan-st-kkus-7a [S]
69. Anatomy Warehouse, Blue Phantom Transparent Cardiac Echo (BPH700-C). https://anatomywarehouse.com/cardiac-echo-ultrasound-training-model-transparent-a-108464 [V]
70. Anatomy Warehouse, Blue Phantom Amniocentesis (BP1610). https://anatomywarehouse.com/Amniocentesis-Ultrasound-Training-Model-A-108331 [V]
71. Elevate Health, Blue Phantom TTE/TEE trainer. https://elevatehealth.net/shop/product/echocardiography-and-pericardiocentesis-ultrasound-training-model-transthoracic-and-transesophageal [S; 404 on fetch]; Ward's Science TTE trainer. https://www.wardsci.com/us/en/product/NA4942227/blue-phantom-tte-and-peri-cardiocentesis-ultrasound-trainer [S]
72. GT Simulators, True Phantom newborn torso. https://gtsimulators.com/products/newborn-torso-for-ultrasound-training-tps-us-no1 [S]
73. Zhao X., Ersoy E., Ng D.L., "Comparison of low-cost phantoms for ultrasound guided fine needle aspiration biopsy training", J Am Soc Cytopathol 12(4):275–283, 2023. https://pmc.ncbi.nlm.nih.gov/articles/PMC10330098 [V]
