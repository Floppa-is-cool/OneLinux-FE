# OneLinux FE

**elementary OS on the Samsung Galaxy Tab S10 FE, with a way back to One UI.**

![Status](https://img.shields.io/badge/Status-Experimental-orange?style=flat-square)
![Version](https://img.shields.io/badge/Version-0.16.1-blue?style=flat-square)
![Device](https://img.shields.io/badge/Device-SM--X520-blue?style=flat-square)

> [!CAUTION]
> This is an engineering build, not for daily use. A takeover stops the Android framework, changes Android properties and attempts to set SELinux to permissive. It can cause data loss or leave the tablet unresponsive. Automatic return is not guaranteed. Back up your data first.

## Overview

OneLinux FE is an independent project based on the [OneOS Linux branch](https://github.com/crisazas/OneOS/tree/b7d466449c9e3e6f40124d1541b2a5a5888d6b57). The Android kernel stays loaded while the Android framework is stopped and a Linux desktop takes over the screen. It does not flash or replace Android.

The app for the first system is called **One Elementary** and runs the Pantheon desktop.

## Status

- **0.14 on a real tablet:** showed a black desktop with only the top bar and pointer. Returning to One UI worked.
- **0.16 / 0.16.1:** adds a fix for the shader errors behind the black screen and an installer lock fix. These are tested in host emulation only.
- **Not yet verified on hardware:** takeover with 0.16.1, return to One UI, volume-key recovery and GPU acceleration.

## Features

- Pantheon desktop on X11
- **Switch to One UI** launcher inside Linux
- VirGL graphics path with a software (llvmpipe) fallback
- Setup checks, preflight checks and logs in the app
- No-root hardware tests (GPU bridge, touch, S Pen, Bluetooth, audio)

## Compatibility

Only this exact configuration is accepted:

| Item | Requirement |
|---|---|
| Model | Galaxy Tab S10 FE Wi-Fi (SM-X520) |
| Firmware | X520XXUBDZJA |
| Android | 17 (API 37), One UI 9 |
| Security patch | September 2026 (2026-09-05) |
| User | Primary user |

The 5G model (SM-X526B) and other devices are not supported.

## Requirements

- Temporary root that you have already set up (the app does not root the tablet)
- BusyBox with namespace tools
- At least 12 GiB of free storage after installing the APK
- Battery at 30% or more, or a charger connected
- An internet connection for first setup (about 25 MB)

## Installation

1. Verify the APK against `SHA256SUMS`, then install it.
2. Open **Settings → Check setup → Check installation**.
3. Choose **Install** (new setup) or **Update files** (earlier version).
4. Run **Preflight**. It does not switch anything, and passing it does not guarantee recovery.
5. Read the risk sheet before choosing **Boot into elementary OS**.

When updating, update the Linux files too. Installing the APK alone may leave old files in place. Do not uninstall the app or clear its storage to fix a setup error.

## Returning to One UI

Save your work, then open **Applications → Switch to One UI**. You can also hold both volume buttons for three seconds.

If the tablet is frozen, hold **Side + Volume Down** for more than seven seconds to force a restart. Unsaved data may be lost.

## Building

The source is in [`native16/`](native16/). See [BUILD.md](native16/BUILD.md) for dependencies and steps. The large Linux image and signing keys are not included in the source.

## Roadmap

- [x] One Elementary app and setup flow
- [x] Pantheon running in ARM64 host emulation
- [ ] Working desktop confirmed on SM-X520
- [ ] Reliable return to One UI confirmed on SM-X520
- [ ] Hardware acceleration confirmed on SM-X520
- [ ] Ubuntu GNOME, Fedora Workstation, Fedora KDE, Debian and Arch Linux ARM as optional downloads
- [ ] Stable release

## Credits

| Project | Contribution |
|---|---|
| [OneOS](https://github.com/fahadalijaved/OneOS) by fahadalijaved | Upstream switching framework |
| [OneOS Linux](https://github.com/crisazas/OneOS) by crisazas | Linux takeover implementation |
| [OneLineage](https://github.com/WeWaffles/OneLineage) by WeWaffles | Container hot-switching foundation |
| [elementary](https://github.com/elementary) | elementary OS and Pantheon |
| [Termux](https://github.com/termux/termux-packages) | virglrenderer packages |

The full list is in [CREDITS.md](native16/CREDITS.md).

## Licence

See [LICENSE](native16/LICENSE) (Apache 2.0) and [NOTICE](native16/NOTICE). Third-party components keep their own licences. OneLineage has no licence, and the permission given to OneOS does not allow others to reuse its OneLineage-derived files.

---

OneLinux FE is unofficial and not affiliated with Samsung, elementary, OneOS or OneLineage. Developed by [Floppa-is-cool](https://github.com/Floppa-is-cool).
