# OneLinux-FE 0.20 RADV 1.4 • SM-X520 Zink window presentation

Full desktop controller for the Galaxy Tab S10 FE Wi-Fi on Android 17 X520XXUBDZJA. It runs the existing native ARM64 elementary OS image on the Android kernel. **Install over 1.3 and run Settings → Check setup → Update files.** Keep your existing 0.20 image.

## Changes from 1.3

The tablet reported correct RADV compute and both offscreen triangles, including all 65,536 pixels in each. The screen stayed black. The live test stopped before Gala when the shared framebuffer sequence did not advance.

On the build host, a software Vulkan control with the same ARM64 Mesa and Xvfb reproduced the failure. With Kopper disabled, the GL back buffer was correct while X11 and X4FB stayed black. With Kopper enabled, the first X11 snapshot could still precede the swap.

1.4 enables Mesa Kopper for Zink on Xvfb without DRI3. It reads a fresh X11 image while waiting for presentation, requires an advancing X4FB sequence and checks all 4,096 pixels in both buffers for each of 120 frames. The first draw also checks the GL back buffer. GLX waits for both expected colors. A mismatch stops startup with the failing step. Pixel polling has a two-second deadline per swap. The live process also has a 65-second timeout.

The software control passed 491,520 live pixel checks per buffer, the 2304×1440 transport grid and direct GLX with Gala shaders. Production still requires hardware RADV and Zink. **The physical screen and desktop on 1.4 remain unverified.** The Samsung display presenter, OneOS switch, SELinux handling, Android return and home handling are unchanged. The guest startup script changes only the session version label.

If /home/pantheon denies writes, the guest tries a separate private folder on the existing ext4 persistence volume, mounted at /run/fe-home for the session. It does not move files, replace the original home or change its permissions. These two homes are separate. If the normal home becomes writable again, it takes priority. Check OE_HOME before saving work. The temporary fallback still disappears on exit.

## Testing

**Risk of a tablet freeze.** The glibc v1.9.5 driver is stock. The separate source patch for [issue 51](https://github.com/JimVulkan/radv-xclipse/issues/51) is not in this binary. Save work first. Do not retry a failed or hung trial. OneOS requests system-wide permissive SELinux during takeover and attempts to restore enforcement on return. Skip switching if enforcement must stay on.

1. Check SHA256SUMS. Install the debug APK as the primary user. It updates RADV 1, 1.1, 1.2 and 1.3 and has a separate ID from Alpha 3. They share the installation. Use only this controller after updating the stage.
2. Open Settings → Check setup → **Update files** for a recognized earlier stage. Installing the APK alone leaves the old startup scripts in place. Keep the existing matching 0.20 image. For a fresh install use the [unchanged ARM64 runtime](https://github.com/Floppa-is-cool/OneLinux-FE/releases/download/v0.20.0-alpha3/OneLinux-FE-0.20-arm64.raw). Stop if setup reports an unknown or busy installation.
3. Verify a software desktop round trip first. Settings → This tablet still offers enforcing checks without takeover.
4. Open **Settings → Select GPU renderer → RADV + Zink → Enable once**. Start elementary OS normally. The selection expires at dispatch. The guest verifies SGPU, fences, compute, Vulkan and Zink pixels, 120 live EGL/X11/X4FB frames and GLX before launching Gala. Startup can take a minute. A failed gate stops the session. Software, VirGL and experimental RadeonSI remain available.
5. Return through Applications → Switch to One UI. Verify Android and SELinux recovery. Existing recovery shortcuts are both volume buttons for three seconds or, if frozen, Side and Volume Down for over seven seconds to force a restart. Unsaved work may be lost.

Look for `OE_SESSION RADV 1.4 OneOS requested=zink`, then `PASS live EGL X11 X4FB 491520 pixels`, the GLX result and a visible desktop. The live test uses a small red and blue window in the upper left. Most of the display can remain black until the desktop starts. If it stops, keep the first failure and nearby OE_GPU lines privately from Last session → OneLinux-FE logs → Session summary. Even a live pass cannot establish physical display visibility.

The tablet still needs testing for sustained presentation, responsiveness, touch, rotation, audio, Wi-Fi, Bluetooth, thermals and Android recovery. No FPS claim is made.

This APK uses package `com.oneos.linux.x520.nativeport.radv1`, version code 32. Debug certificate SHA-256 is `f11f3fbc6dd2d04a1516bfc4ab16f450d7d2997114fef64cada764d3405d8a17`. The host verified the signature, alignment, all 49 staged hashes, the paired image, and simulated success and failure paths. See [build instructions and driver provenance](https://github.com/Floppa-is-cool/OneLinux-FE/blob/v0.20.0-radv1.4/native18/radv/README.md).
