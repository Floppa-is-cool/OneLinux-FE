# OneLinux-FE 0.20 RADV 1.7 • SM-X520 desktop

**Install over 1.6 and run Settings → Check setup → Update files.** Keep your installed 0.20 ARM64 image. This is the full experimental Pantheon controller for the Galaxy Tab S10 FE Wi-Fi, Android 17 X520XXUBDZJA. [Fresh-install image](https://github.com/Floppa-is-cool/OneLinux-FE/releases/download/v0.20.0-alpha3/OneLinux-FE-0.20-arm64.raw) · [Previous 1.6 release](https://github.com/Floppa-is-cool/OneLinux-FE/releases/tag/v0.20.0-radv1.6)

## Two drivers, one Zink stack

In **Settings → Select GPU renderer**, choose a driver and press **Enable once**.

| Desktop choice | Private ARM64 glibc ICD | Session summary |
| --- | --- | --- |
| RADV 2.0.0 + Zink · Experimental | JimVulkan 27c7d7c | requested=zink2 |
| RADV 1.9.5 + Zink · 1.6 fallback | Original 1.6 payload, 1fb017b | requested=zink |

Only the chosen payload is extracted. The 1.6 option works inside this APK without an Android downgrade. An unused 1.6 selection keeps the older driver. A failed gate ends the session without trying another driver. The optional enforcing diagnostic tests 2.0.0. Software, VirGL and RadeonSI are unchanged.

The [upstream release](https://github.com/JimVulkan/radv-xclipse/releases/tag/v2.0.0) reports Xclipse 540 improvements, fixes for shader corruption and event hangs, and a dual-source blending fix for missing text. Its A56 and Tab S10 FE+ results cover most changes. The author had not tested this glibc package on a phone. Neither those results nor host tests establish an SM-X520 FPS change. Upstream disabled VK_EXT_external_memory_host on Xclipse 540. The pinned Zink implementation treats the feature as optional.

**Both drivers can freeze the tablet.** The three synchronization shortcuts from [issue 51](https://github.com/JimVulkan/radv-xclipse/issues/51) remain in both source revisions. No local synchronization patch is applied. Save work first and stop after any failure or hang. OneOS still requests temporary system-wide permissive SELinux during takeover and attempts to restore enforcement on return. No flashing or Samsung library replacement.

## Tablet comparison

1. Verify SHA256SUMS. Use the same primary Android user. Install and update files as above. Stop if setup reports an unknown or busy stage. Verify a software desktop round trip first.
2. Choose 90 Hz with Save power off. Hold 2304×1440, brightness, charge state and starting temperature constant. Use the same local document, application and scroll motion for both choices. Start each in a fresh session. The driver line must agree with the selection. Verify hardware Zink, both triangles, 120 live X11/X4FB swaps, GLX and the panel colors before comparing.
3. Check text in GTK and Firefox where installed. Watch for missing glyphs, corruption and stalls. Scroll continuously for 30 seconds after warm-up. In **Last session → OneLinux-FE logs → Session summary**, keep the OE_GPU driver line, OE_FRAME and X520_TIMING. Compare steady-motion submit_fps, median_ms, p95_ms and cpu_copy_mean_ms over multiple complete 120-interval windows. Discard startup and idle windows. These are presenter submissions, not physical scanout. Fixed-resolution CPU image transfers can still limit performance.
4. Return with **Switch to One UI**. Verify Android recovery and enforcing SELinux. Existing recovery shortcuts are both volume buttons for three seconds or, if frozen, Side and Volume Down for over seven seconds to force restart. Unsaved work may be lost.

No changes to the 1.6 input, audio, home, networking, display presenter or Android return path. The earlier limitations still apply, including radio connections that may drop during takeover and fixed landscape orientation. No new device results are claimed.

Controller package com.oneos.linux.x520.nativeport.radv1, version code 35. Debug certificate SHA-256 f11f3fbc6dd2d04a1516bfc4ab16f450d7d2997114fef64cada764d3405d8a17. [Source and build instructions](https://github.com/Floppa-is-cool/OneLinux-FE/blob/v0.20.0-radv1.7/native18/radv/README.md)
