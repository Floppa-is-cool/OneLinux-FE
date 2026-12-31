# OneLinux-FE 0.20 RADV 1.8 • Experimental Wi-Fi and Bluetooth

**Install over 1.7, then run Settings → Check setup → Update files.** Keep your installed 0.20 ARM64 image. This is the full Pantheon controller for the Galaxy Tab S10 FE Wi-Fi, SM-X520, Android 17 X520XXUBDZJA. [Fresh-install image](https://github.com/Floppa-is-cool/OneLinux-FE/releases/download/v0.20.0-alpha3/OneLinux-FE-0.20-arm64.raw) · [Previous release](https://github.com/Floppa-is-cool/OneLinux-FE/releases/tag/v0.20.0-radv1.7)

## Try the radios on your tablet

1. Save your work. Enable Wi-Fi and Bluetooth in One UI before switching. Connect to Wi-Fi there first. For the first test use the software renderer to separate network problems from GPU problems.
2. Open **Wi-Fi & Bluetooth** in Applications or the Pantheon session window. If the existing Android link survived, choose **Check internet access via elementary.io**. This optional check tries DNS and TCP port 443. Also open a page in the browser to check HTTPS.
3. When Linux sees an idle wlan0, select **Scan**. Choose a WPA2 Personal network or type its name, enter the password and select **Connect**. The Linux client needs IPv4 DHCP with a gateway and DNS. It keeps the password in memory for the session. Disconnect affects only a Linux connection. A protected or unvalidated Android network, an active Android supplicant, missing firmware or missing kernel support can prevent joining.
4. On **Bluetooth**, select **Scan**, put your accessory into pairing mode, choose it and select **Pair**, then **Connect**. Confirm any code on both devices. Only pair your own accessories. Pairing is temporary here and can replace a pairing stored on the accessory. Linux Bluetooth audio profiles and hot-plug keyboard input are outside this build. A connection alone does not establish profile support.
5. Disconnect, select **Stop Linux Bluetooth** and use **Switch to One UI**. Confirm both radios still work on Android. A forced exit can interrupt Linux route cleanup. Restart Android if connectivity fails to recover.

**Hardware status** — The packaged tools loaded against the ARM64 image. Simulated radio and window tests passed. Actual Samsung radio availability, Wi-Fi association, internet access and Bluetooth pairing still need an SM-X520 test. Disabled controls indicate that no eligible interface was detected. Please share only the OE_NET lines from Last session → OneLinux-FE logs and the message shown in the window. Keep network names, passwords and pairing codes private.

The GPU choices and OneOS SELinux behavior are unchanged from 1.7. The guest launcher now starts a session radio service and requests cleanup before returning to Android.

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

Controller package com.oneos.linux.x520.nativeport.radv1, version code 36. Debug certificate SHA-256 f11f3fbc6dd2d04a1516bfc4ab16f450d7d2997114fef64cada764d3405d8a17. [Source and build instructions](https://github.com/Floppa-is-cool/OneLinux-FE/blob/v0.20.0-radv1.8/native18/radv/README.md)
