# OneLinux-FE 0.19 alpha1 • RadeonSI

The native experimental selector is implemented for a separately prepared local X11 lab session. The normal OneOS Linux takeover still uses its existing Xvfb presenter and selects llvmpipe or VirGL. The paired Ubuntu Noble ARM64 runtime is the byte-identical verified 0.18 image. New selector code travels in the APK compatibility stage. App branding, home layout, and Android return are unchanged.

## Research and compatibility

- JimVulkan RadeonSI v2.3.0 reports pixel readback, Wave32 and DCC changes for Xclipse 920, and prior results for 530. The release explicitly excludes other GPUs. Keep compression and scheduling changes out until a 540 baseline renders reliably. [Release](https://github.com/JimVulkan/radeonsi-xclipse/releases/tag/v2.3.0)
- The unified tree is the source reference for the ports. RADV addresses Vulkan, so its SGPU handling can guide investigation of kernel ABI behavior. A working RADV or Android ANGLE result cannot select native desktop RadeonSI. [Unified sources](https://github.com/JimVulkan/mesa-unified-drivers) · [RADV](https://github.com/JimVulkan/radv-xclipse)
- OneiOS documents the A56 translation and renderer path. Issue #98 reports RadeonSI failing to create a screen. Reuse shared GPU lessons such as checking register mapping against the tablet's Samsung sources. The Linux backend does not need Metal, XNU or virtual GPU transport. [A56 notes](https://github.com/akshaynexus/OneiOS/blob/main/docs/a56-gpu.md) · [Issue #98](https://github.com/akshaynexus/OneiOS/issues/98)
- The supplied exp1.1 uses Ubuntu Noble glibc and an experimental Rembrandt profile. Its report ties the revision handling to X520XXU1AYC5 sources. Our target reports X520XXUBDZJA, so firmware compatibility needs a physical test at every stage. No additional GPU patches were imported on the strength of other models' results.

## Install and test

Check the APK, raw image and validation archive against SHA256SUMS. The APK pairs with the existing raw image. For known 0.18 installs, Check setup can offer a compatibility update. No replacement image is required when the image already matches.

The separately supplied validation ZIP contains the exact exp1.1 payload and original MIT-licensed validation scripts. Read its README. Use only a disposable guest with authorized temporary root and SELinux enforcing. Start with **info**. Confirm firmware and SGPU node first, then inspect each result before authorizing **buffers**, **offscreen**, and **x11** individually. The kit records an interruption or failure and refuses to repeat it. Physical GPU tests were not run in Cloud. A GPU hang can affect Android as well as the guest.

The stock Xvfb path lacks a configured SGPU DRI3 provider. Do not select native on that path. The lab launcher is for an independently verified local DRI3/Present X server, explicit access to the selected render node and an authenticated X session. It expects staged scripts in /tmp, a private runtime directory and a root-prepared /run/one-elementary/x540-host with the verified model, display build and SELinux mode on separate lines. The validator directory must contain the same boot and node identity, four successful exit records, the pinned driver tree and logs/display recording the display used in the successful X11 test. The lab launcher accepts that directory as its only argument. It does a separate Gala shader and X11 pixel gate once before selecting native. Future automatic attempts are blocked by its trial marker. Keep the validation directory and logs together. Normal app launches do not opt in.

## Presentation and measurement

DRI3 shares client render buffers with the X server. It does not remove this port's Xvfb-to-framebuffer copy and SurfaceFlinger upload. A donor path would require an X server that exports the actual SGPU buffers, format and modifier negotiation, and an Android importer that honors acquire and release fences. Verify the surface's pixels after buffer reuse and rotation before removing the copy. Existing presenter FPS logs count submitted frames and include idle posts. They cannot establish GPU frame pacing or physical scanout.

Capture the same fixed animation, resolution, refresh rate and temperature sensor with each backend. Start at comparable temperatures and keep charging conditions fixed. Store actual frame timestamps in nanoseconds and optional temperature samples in Celsius as CSV columns present_ns,temp_c. Leave a field blank for a row that only samples the other signal. Run python3 gpu/compare.py with the resulting captures. The tool reports FPS, median and p95 frame time, and starting, ending and peak temperatures. Real SM-X520 comparison data is still unavailable.

The follow-up source checks the actual descriptor returned by DRI3 Open on the default X screen. It requires the same device number as the validated SGPU render node before the Pantheon trial. The rejection path was exercised against a disposable host Xvfb server. The published alpha1 APK predates this check.

Alpha2 packages the DRI3 descriptor check and recognizes alpha1 installations for a compatibility update. It pairs with the same ARM64 image. The separate validation kit remains the entry point for native GPU testing. Use `python3 tablet.py info` first and `python3 tablet.py logs` to collect x540-logs.txt.

Alpha3 fixes “Existing backup conflicts” on successive updates. It keeps older snapshots and creates a separate rollback directory for each source and target manifest pair. The existing alpha2 runtime and GPU behavior are unchanged. Install the APK over the existing Android app and choose Check setup, then Update files if offered. Do not delete the existing Linux image, writable layer or backups.

## Alpha4 presenter timing

Alpha4 preserves the exp1.1 validation requirements and the existing desktop fallbacks. For a tightly packed Android surface, its file-backed presenter copies the frame in a single call. Padded surfaces still copy row by row. This is still a full CPU copy. The imported-buffer path stays unchanged.

In the fixed-workload test, collect the `X520_TIMING` lines from the display log. Each summarizes 120 intervals between successful submissions of changed framebuffer sequences. Idle heartbeat posts do not count as frames. The intervals include idle gaps if the workload stops producing updates. The median and p95 describe submit cadence, while cpu_copy_mean_ms measures time spent in the copy itself. These timestamps cannot measure GPU rendering time, physical scanout or temperature. Record the renderer line and the same temperature sensor before and after each run. Use the same refresh rate, resolution and workload for llvmpipe, VirGL and an eventually validated native path.

The driver sources from the uploaded Noble kit already gate the exp1.1 profile on DRM 3.49, the raw 0x0230xxxx chip and external revision match, and GB_ADDR_CONFIG 0x142. The linked OneiOS material documents a virtio transport and an A56 failure report. JimVulkan's unified and RADV repos describe Android userspace and presentation code. The native Linux build avoids importing Android gralloc assumptions or optimization flags from the 530 and 920 ports. Use the standalone kit's info stage to establish the actual SM-X520 ABI before editing the profile. A successful info report still needs separate buffer, synchronization, offscreen and DRI3 results.

## Alpha 3 standalone lab companion • native18 source branch

Base dcc94652951cfa4994c215e00ecbaf8b73baaa44 (OneLinux alpha4). Standalone X540 Lab and OneLinux version numbers are independent. This branch changes lab source only. The existing packaged assets, release manifests, touch, rotation, power and Android recovery are unchanged. Stage the source using the normal BUILD.md pipeline after physical validation. Do not copy root test directories into the user session. Keep the existing takeover on VirGL or llvmpipe. No Vulkan backend has passed validation.

The isolated non-root launcher gpu/run-lab-pantheon accepts the directory of a separately validated guest kit. The selector pins the exp1.2 manifest from RadeonSI-x540-Linux branch x540-lab-alpha3. It requires same boot, node, firmware, a matching DRI3 provider, both zero exit files, markers for info, buffers, offscreen, threads and X11 and a new trial marker. Keep GL threading disabled for that trial. A timeout or crash during the native probe propagates to the supervisor. No automatic alternate hardware attempt. Rebuilding the driver can change the manifest digest. Review new results before changing the pin.

## Investigate the partial black surface

The regular guest/session.py starts Xvfb :47. guest/frames.c reads its fixed 2304 by 1440 24-bit TrueColor XWD at byte 3232, 32 bits per pixel, 9216 bytes per row. It compares all pixels, sets opaque alpha and publishes seq after changes. display/jni.c acquires seq and posts the full BGRA image with Android stride in pixels. No XDamage clipping or DMA-BUF import is used on this route. One shared mutable image can still change while copied. The old fe_ink threshold accepts 24 sampled colored pixels, so a partially black screen can pass. A visible pointer alone cannot locate a fault.

As the session user, leave a bright static full-screen test image with colored edges and corners visible. Run:

    python3 gpu/frame-audit.py /run/user/12000/Xvfb_screen0 /tmp/fb/fb.bin

It compares two stable reads and prints an 8 by 6 tile map and counts only. Avoid animations and cursor movement. Different samples can also indicate normal producer lag. Compare a static scene after a heartbeat and repeat with the same scene under llvmpipe. A matching black region upstream suggests checking xrandr --current, xdpyinfo, Gala damage, client size, root contents and shader logs. Mismatches suggest XWD masks/stride, publication or stale shared data. Matching complete frames with a partial panel suggest checking ANativeWindow geometry, BGRA format, padded stride, layer crop, transform, rotation, and SurfaceFlinger latency. On a descriptor-based path check offset, pitch, modifier, acquire/release and buffer reuse separately. Do not infer the cause or change geometry before collecting evidence.

Measure application frame intervals separately from X520_TIMING submit_fps and SurfaceFlinger presentation timestamps. Use gpu/compare.py only with actual presentation samples in present_ns. Record CPU utilization, available SGPU busy counters and a named thermal sensor on the same workload, resolution, refresh and power state. No tablet data has been collected here.

Tests from native18 with Python 3 and a static ARM64 build of guest/frames.c in out/frames-arm64 and qemu-aarch64 on PATH:

    python3 -B tests/native-selector.py
    python3 -B tests/frames.py

Cloud passed selector mocks, missing worker evidence and timeout refusal, XWD validation, frame copy and injected final pixel mismatch, touch and stylus fixtures. No Android takeover or physical presentation was attempted.

## Optional known-color control

See [the static grid runbook](gpu/GRID.md) for a bounded, unprivileged X11 pattern and independent Android PNG comparison. A matched transport can still carry black content. This test remains separate from the native backend and changes no launcher pins.
