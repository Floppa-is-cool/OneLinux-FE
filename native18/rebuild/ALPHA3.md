# OneLinux-FE 0.20 Alpha 3 for SM-X520

This is the full controller for the Wi-Fi Galaxy Tab S10 FE on Android 17, X520XXUBDZJA. It uses the original [OneOS](https://github.com/crisazas/OneOS/tree/b7d466449c9e3e6f40124d1541b2a5a5888d6b57) switch and in-place return scripts, temporary root and the existing Linux chroot on the Android kernel. The desktop runs outside the controller. No X540 Lab app is needed.

## Before switching

Back up work first. The upstream switch requests **temporary permissive SELinux** and the return script attempts to restore enforcement if previously enabled. This affects the whole device. Restoration, input and recovery remain unverified on this build. Skip takeover if enforcement must stay on or a previous GPU trial hung. No flash, vendor replacement or persistent root setup is part of this release.

1. Check [SHA-256](SHA256SUMS-alpha3). Install the debug-signed APK as the primary user. Its separate ID is `com.oneos.linux.x520.nativeport.alpha3` (version code 27). The signing certificate SHA-256 is `5a5f96daf67b27226debbef59835e88f42dfb57ebd0ed986de6b5f723105e45f`. The old app can stay installed. Both use **the same** /data/local/tmp/oneos files. Use only OneLinux-FE α3 after updating them. Uninstalling the APK does not revert those files.
2. Open Settings → Check setup. Allow temporary root. Use **Update files** when offered for a recognized earlier installation. Keep the existing 0.20 image when recognized. Only supply the separate 593,342,464-byte ARM64 .raw on a new install or when the matching image is required. Initial setup needs the pinned OneOS download. Stop on unknown, damaged or busy stages. Do not delete the home or force a downgrade.
3. Start elementary OS with software selected first. Check Wingpanel → Applications, the dock, touch, rotation and a window. Use Applications → Switch to One UI. Confirm Android is back and check the original enforcement state before proceeding. Existing recovery shortcuts are both volume buttons for three seconds or, if frozen, Side and Volume Down for over seven seconds for forced restart. A forced restart can lose data.
4. Only after a clean round trip, use Settings → **Enable RadeonSI** → **Enable once** and start elementary OS. Arming clears VirGL. The choice expires on dispatch. A failed trial stops the session. Software remains the default on a later ordinary start.
5. On failure, stop. Do not repeat a hung trial. Keep the first error and nearby OE_GPU lines privately from Last session → OneLinux-FE logs → Session summary. If a temporary home was selected, its contents are disposable.

## What changed

The controller can upgrade recognized 0.20 Alpha 1 and 2 files. The renderer summary includes early mount progress, the libdrm node classification, probe failures and exit status or timeout. An old message naming the expected COPY_DATA pass marker only indicated a failed check. It cannot establish that the copy succeeded or identify why the probe stopped. The missing DRM metadata seen with the older stage is a candidate explanation. Alpha 2's narrowly scoped read-only render metadata mount is retained.

The [native RadeonSI payload](https://github.com/Floppa-is-cool/RadeonSI-x540-Linux/tree/47a069c1e9fff779f13ed8064c0bee15f478f47e/desktop) and 0.20 image are unchanged. The native path requires SGPU eligibility, libdrm render node type 2 for 226:128, guarded GFX copy and fence, offscreen shader pixels, four live EGL frames checked through X11 and X4FB, and direct GLX checks before Gala. Presentation uses CPU copying. There is no DRI3 or zero-copy claim. This path does not substitute a software renderer or VirGL.

The session checks for a mapped full-width Wingpanel. A backup Applications strip is available if the panel stays missing after startup and hides when the normal panel returns. Session shortcuts expose the existing lightweight Web, Maps, Music and Videos clients. The image does not include every elementary application.

## Evidence and limits

- Host checks passed for the APK signature, alignment, all 48 staged hashes, APK and image pairing, preboot guards, backup handling, mock upgrades, failure reporting and portrait and landscape controller layouts.
- The ARM64 libdrm fixture returned −1 without metadata and 2 with it. An injected authentication failure stopped before rendering and retained the underlying error.
- The extracted ARM64 guest ran under QEMU user mode with a **software** control on the build host. Four live EGL frames matched 16,384 pixels in total. The 2304×1440 transport grid had zero mismatched tile rows out of 11,520. Gala, Wingpanel, Applications and Dock appeared. The host session exited on request. Portal, account and settings service warnings remain. Individual client functionality is unverified.
- The earlier tablet Lab 11.1 result covered offscreen depth rendering and replay of saved frames through private X11. No physical Alpha 3 run has established native desktop rendering, a fix for black areas, return to Android, or performance. The controller and Lab version numbers are independent.

## Reproduce

Apply the patch at OneLinux-FE commit `9a1c095db570f1446bb11441a975115f611c0f1f`. Follow the [build dependencies, pins and commands](HANDOFF.md#rebuild) from a clean checkout. Use this branch's rebuild/build, which emits the Alpha 3 APK. Local debug keys and APK hashes can differ. The image hash matches Alpha 2. Keep the upstream OneOS, driver and distribution licenses and credits with redistributions.

From native18 after building, run these additional checks as a non-root user with the pinned OneOS checkout at ../../upstream. The migration test needs the repository history for 73e6014 and ca6e92b.

```sh
python3 -B rebuild/check-alpha3.py
python3 -B tests/screens.py
python3 -B tests/package13.py
git -C ../../upstream archive --format=zip --prefix=OneOS-b7d466449c9e3e6f40124d1541b2a5a5888d6b57/ HEAD switcher/assets > out/mock.zip
python3 -B tests/staging20.py out/mock.zip
```
