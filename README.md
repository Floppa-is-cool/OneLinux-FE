<div align="center">

# OneLinux FE

**One tablet. Multiple operating systems.**

![Status](https://img.shields.io/badge/Status-Beta-orange?style=flat-square)
![Device](https://img.shields.io/badge/Device-Galaxy%20Tab%20S10%20FE-blue?style=flat-square)
![Linux](https://img.shields.io/badge/Linux-FCC624?style=flat-square&logo=linux&logoColor=black)
[![KernelSU Next](https://img.shields.io/badge/KernelSU-Next-2196F3?style=flat-square)](https://github.com/KernelSU-Next/KernelSU-Next)
[![Root My Galaxy Next](https://img.shields.io/badge/Root%20My%20Galaxy-Next-green?style=flat-square)](https://github.com/rushiranpise/Root-My-Galaxy-Next)

</div>

> [!IMPORTANT]
> OneLinux FE has been tested, but it is **not stable yet**. Read the [warning](#warning--disclaimer) before using it.

## Overview

OneLinux FE is an experimental project bringing GNU/Linux desktop environments to the Samsung Galaxy Tab S10 FE.

Based on OneOS and its Linux fork, OneLinux FE aims to deliver a desktop Linux experience while retaining the ability to switch back to Samsung One UI.

Instead of completely replacing Android, OneLinux FE utilizes the existing Android kernel and a Linux desktop takeover mechanism.

## Features

- Native Linux userspace and desktop environments
- Switching between Linux and Samsung One UI
- Dedicated Android controller
- Device-specific integration
- Pantheon desktop integration
- Multiple Linux distributions (planned)

## Supported distributions

| Distribution | Desktop environment | Status |
|---|---|---|
| elementary OS | Pantheon | Beta |
| Additional distributions | TBD | Planned |

### elementary OS

elementary OS is the first Linux distribution implementation in OneLinux FE, featuring the Pantheon desktop environment.

**Current development version:** 0.16.1

## Device compatibility

| Device | Model | Status |
|---|---|---|
| Galaxy Tab S10 FE Wi-Fi | SM-X520 | Development target |
| Galaxy Tab S10 FE 5G | SM-X526 | untested but probably works|
| Other Samsung devices | — | Untested |

## Requirements

- Samsung Galaxy Tab S10 FE
- Temporary root access
- Compatible firmware and kernel
- Sufficient available storage
- Basic knowledge of Android and Linux
- A complete backup of your important data

## Root access

OneLinux FE requires temporary root access to perform privileged system operations and Linux desktop takeover.

### Recommended root resources

- [Root My Galaxy Next](https://github.com/rushiranpise/Root-My-Galaxy-Next)
- [KernelSU Next](https://github.com/KernelSU-Next/KernelSU-Next)
- [Original Root My Galaxy](https://github.com/BuSung-dev/Root-My-Galaxy)

Always verify compatibility with your exact device model, firmware and kernel before attempting to obtain root access.

Temporary root may need to be reapplied after rebooting.

## Installation

Installation instructions and downloadable releases will be provided as development progresses.

Do not attempt to install builds intended for other devices.

## Screenshots

Coming soon.

## Development roadmap

- [x] One Elementary development
- [x] Pantheon desktop integration
- [ ] Stable Linux desktop takeover
- [ ] Reliable switching back to One UI
- [ ] Hardware acceleration improvements
- [ ] Additional Linux distributions
- [ ] Simplified installation
- [ ] Stable release

## Credits & acknowledgements

OneLinux FE builds upon the work of several independent developers and open-source projects.

| Project | Developer | Contribution |
|---|---|---|
| [OneOS](https://github.com/fahadalijaved/OneOS) | fahadalijaved | Upstream switching framework |
| [OneOS Linux](https://github.com/crisazas/OneOS) | crisazas | Linux takeover implementation |
| [OneLineage](https://github.com/WeWaffles/OneLineage) | WeWaffles | Foundational hot-switching technology |
| [elementary OS](https://github.com/elementary) | elementary | Linux distribution and Pantheon desktop |
| [Root My Galaxy Next](https://github.com/rushiranpise/Root-My-Galaxy-Next) | rushiranpise | Rooting implementation |
| [Root My Galaxy](https://github.com/BuSung-dev/Root-My-Galaxy) | BuSung-dev | Original rooting project |
| [KernelSU Next](https://github.com/KernelSU-Next/KernelSU-Next) | KernelSU Next contributors | Kernel-based root solution |

Special thanks to all upstream developers, maintainers and contributors.

OneLinux FE is a derivative project and does not claim ownership of the original upstream implementations.

## Licensing

Original copyright notices and applicable upstream licenses must be preserved.

Third-party components remain subject to their respective licenses. Restricted upstream code must not be redistributed without appropriate permission.

## Warning & disclaimer

> [!CAUTION]
> OneLinux FE is currently in BETA. Use it entirely at your own risk.
>
> This project is experimental. It has been tested but is not stable yet, and it is not recommended for daily use.
>
> Running this software may result in:
>
> - Data loss
> - System instability
> - Bootloops
> - An unresponsive device
> - Loss of device functionality
>
> Returning to Samsung One UI is experimental and is not guaranteed to work.
>
> The developer and contributors provide this software as-is, without warranties or guarantees, to the extent permitted by applicable law. You are responsible for your decision to install, modify or run this software.
>
> Always back up your data before proceeding.

OneLinux FE is an independent, unofficial project and is not affiliated with Samsung, elementary, OneOS, OneLineage, Root My Galaxy or KernelSU Next.

All trademarks and copyrights belong to their respective owners.

---

Developed by [Floppa-is-cool](https://github.com/Floppa-is-cool)

One tablet. Endless possibilities.
