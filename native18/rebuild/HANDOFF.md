# OneLinux-FE 0.20 alpha 2 · SM-X520

This branch builds on native18-frame-audit baf3c2e10f2a80093b9d0c04f2e875f021161669. Keep the two projects separate. The [driver](https://github.com/Floppa-is-cool/RadeonSI-x540-Linux/tree/47a069c1e9fff779f13ed8064c0bee15f478f47e/desktop) is exp1.6 with experimental XImage transport. Alpha 11.1 validated native D24 offscreen and saved-frame CPU replay on the owner's tablet. No live hardware desktop was verified. The unavailable 0.19 image and original 0.16.1 APK are unnecessary for this reconstruction.

## Test this pair

See [SHA256SUMS](SHA256SUMS). The debug APK is version code 26, package com.oneos.linux.x520.nativeport. Its signing certificate SHA-256 is 6e0e492cbabd9e32fd5cad099cb5e915e7d2cd45c52f2643c26816e17dfb7c7b. Stop on a signature conflict or an unrecognized installation. Do not remove existing data to get past a mismatch. Back up work before testing. The external ARM64 EROFS file is 593342464 bytes. Select it from setup. Never flash it.

1. Use the primary user on the supported Wi-Fi SM-X520, Android 17 X520XXUBDZJA, September 2026 patch. Keep the existing temporary-root arrangement. Initial setup fetches the pinned OneOS ZIP from GitHub. Stock switch and return scripts request permissive SELinux during takeover and attempt to restore the previous enforcing state. No policy or vendor partition changes were added. Android recovery and restoration still need physical testing.
2. Start in software first. Check the entire screen, pointer, panel, Applications, Dock, input and an ordinary window. Return via Applications → Switch to One UI and confirm. Existing recovery shortcuts are both volume buttons for three seconds, or Side and Volume Down for over seven seconds for forced restart if frozen. Forced restart can lose data. Verify Android and SELinux state before continuing. Stop after any failure.
3. Only after a clean software round trip, open settings → This tablet → Try RadeonSI · next desktop start. Confirm and start elementary OS. The selection is consumed at dispatch. This supplies the driver environment to Gala and inheriting clients. Bundled libraries and CPU drawing paths may ignore it. VirGL remains separate. Enabling the trial clears VirGL, leaving software for the following ordinary start.
4. Save the first failure and nearby OE_GPU lines privately from Last session. Never repeat a hung trial. The native18 controller checks the image, stage and private guest. The non-root selector checks the driver manifest, eligible SGPU, BO copy, offscreen shader pixels, four live EGL frames against X11 and X4FB, and direct GLX shader/window pixels in order. Any failed native gate aborts before Gala. User-space timeouts cannot guarantee recovery from a GPU hang.

## Rebuild

Use a fresh non-root x86-64 Linux checkout with Python 3.11+, Bash, Git, curl, dpkg-deb, GNU tar, xz, sha256sum, erofs-utils 1.8.6, GTK 3 icon cache tools, GLib schema compiler, shared-mime-info, desktop-file-utils and qemu-aarch64. Use JDK 21, Gradle 9.9.4 and Android SDK platform 35 with build-tools 36.0.0. Set JAVA_HOME, ANDROID_HOME and PATH. Use the driver's locked Noble compiler/sysroot and Mesa prerequisites. From a directory containing this OneLinux-FE checkout run

    git clone -b x540-onelinux https://github.com/Floppa-is-cool/RadeonSI-x540-Linux driver
    git -C driver checkout --detach 47a069c1e9fff779f13ed8064c0bee15f478f47e
    git clone https://github.com/crisazas/OneOS upstream
    git -C upstream checkout --detach b7d466449c9e3e6f40124d1541b2a5a5888d6b57
    curl -fL https://cdimage.ubuntu.com/ubuntu-base/releases/24.04/release/ubuntu-base-24.04.5-base-arm64.tar.gz -o base.gz
    B=$(mktemp -d)
    bash driver/desktop/build "$B"
    cd OneLinux-FE/native18
    bash rebuild/build ../../driver "$B" ../../upstream ../../base.gz

The build checks the base SHA (the delivered image used the same base recovered from the Lab kit), verifies 625 original packages and 14 extra packages and extracts without executing maintainer scripts. Caches are out/debs and out/extra. The matched driver archive is used so the selector pin stays exact. Keep upstream licenses and notices. No signing key is supplied. Compiler output, generated caches and debug signing can vary. Always regenerate the controller against the resulting image. Keep out/OneLinux-FE-0.20-alpha2.apk and out/OneLinux-FE-0.20-arm64.raw together. The original controller consumes 48 stage hashes. The upstream files oneos_switch.sh and return_to_oneui.sh come from the pinned ZIP and are unchanged. Only FE's own guest adapter and controller handle the new mode.

## Validation and remaining work

    python3 -B tests/recovery.py
    python3 -B tests/upgrade-backups.py
    QEMU_LD_PREFIX="$B/sys" python3 -B tests/frames.py
    python3 -B rebuild/check-trial.py out/trial/x540
    fsck.erofs --extract=out/disposable out/OneLinux-FE-0.20-arm64.raw
    bash ../../driver/X540-Lab/validation/loader-check out/disposable out/disposable/opt/x540
    bash rebuild/host out/disposable out/trial/live-control

Use PRoot 25dc6a3134891f98a79f57ce1c2c1b23ff15cad1 with libtalloc for guest faccessat2 support. The host command needs an unused :47. It prints a temporary directory. Touch runtime/stop inside that directory to end the test before 420 seconds. Use a disposable extraction, never the source tree used to build the image.

The EROFS image was rebuilt from the package caches and archived driver and compared byte for byte with the delivered image. Preserve archived file modes on extraction.

The APK passed v2 signature, alignment, pairing, manifest, model, image import and preboot tests. Simulated recovery, backup, evdev, corrupt frame and native gate tests passed. ARM64 glibc loader checks passed, including expected failures without a GPU. The host harness substitutes input and uses llvmpipe under QEMU. It passed GLX shader/window checks, four live EGL frames with changing sequences 4–7, and all 3,317,760 grid pixels across 48 tiles. Gala, Wingpanel, Dock, wallpaper, session controls and Applications opened. The host session exited on stop. Pantheon-host.png records this software run.

This is a reconstruction with minimal accounts and session registration services. Account settings writes, logind, portals, Flatpak and AppCenter are incomplete. GTK WebKit, GStreamer media and Champlain Maps launchers plus elementary Code are included. Network, media and app functionality require testing. Do not assume the runtime is a complete package-managed elementary installation.

The presenter copies X11 frames through CPU memory. There is no DRI3 or direct scanout. Follow [GRID](../gpu/GRID.md) if a stable desktop has a partial display. Run /usr/local/bin/static-grid --show-30s and python3 /opt/fe/frame-audit.py --pattern during the pattern. Compare XWD, X4FB, Android capture and physical edges before changing resolution, stride, damage or format. A correct guest grid alone cannot clear SurfaceFlinger. Record application timing separately from posted frames, CPU/GPU utilization, temperatures and power at fixed resolution and refresh rate after correctness. If RadeonSI proves unreliable, preserve it and evaluate native glibc RADV issue 51 with the sync fix verified before Zink. No performance or stability claim yet.

## Alpha 2 controller update

Install over Alpha 1 (73e6014), accept Update files and retain the same 593342464-byte runtime. The previous manifest is pinned in compat/v201.sha256. No upstream switch or return script changed. Only the FE guest adapter, selector, supervisor and panel change in the stage.

The owner's Alpha 1 run passed eligibility but amdgpu_get_auth failed before BO allocation. In libdrm 2.4.124 xf86drm.c checks /sys/dev/char/MAJOR:MINOR/device/drm and the device name. If classification fails, amdgpu/amdgpu_device.c uses GET_CLIENT. FE's empty sysfs hid the former. Alpha 2 verifies the SGPU sysfs object and binds only its renderD128 directory read-only into the private guest at the DRM lookup location. The non-root selector now calls the packaged drmGetNodeTypeFromFd before buffers. Expect OE_GPU libdrm 226:128 node_type=2 and only then the guarded copy check. No extra privileges for the desktop. The X11 unauthorized-client diagnostic is expected.

Run python3 -B rebuild/check-alpha2.py and bash rebuild/check-node out/disposable. The ARM64 libdrm classification fixture used /dev/null in PRoot and returned -1 without metadata and 2 with it. This tests lookup only. Physical classification, initialization and desktop still need verification. The separate home write error remains unexplained. A denied probe now selects a private temporary HOME for this session and warns on the panel. Files there disappear on exit. The original home stays in place. The fallback passed a simulated denial. Inspect OE_HOME and OE_GPU in Last session after the next test. Stop after the first failure.
