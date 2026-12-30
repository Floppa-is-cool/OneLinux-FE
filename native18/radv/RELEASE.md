# OneLinux-FE 0.20 RADV 1.5 • SM-X520 Zink XImage desktop

Full controller for the Galaxy Tab S10 FE Wi-Fi on Android 17 X520XXUBDZJA. It runs the existing native ARM64 elementary OS image on the Android kernel. **Install over 1.4 and run Settings → Check setup → Update files.** Keep your existing 0.20 image.

## Changes from 1.4

The SM-X520 passed RADV compute, both 65,536-pixel offscreen triangles and the first live GL back buffer. After two seconds, X11 and the X4FB shared buffer were still black and the sequence was stuck at 1. Pantheon never started. The 1.4 software Vulkan control passed that same stage, so that control alone could not establish hardware presentation.

1.5 keeps the existing RADV driver and offscreen tests. For X11 it adds an isolated ARM64 build of Mesa 26.1.0 with Zink as the only Gallium renderer. Instead of asking Kopper to present to Xvfb, Mesa maps the GPU-rendered color texture and uploads it through the X11 image loader using its actual stride. The compositor can also import X pixmaps through a mapped texture. This adds CPU copying and can affect frame times.

The same library set serves live EGL, GLX and the desktop. Both probes must report a transfer from the private build. All renderer and pixel gates remain in place. The physical screen and desktop on 1.5 still need testing. The OneOS switch, SELinux handling, Samsung display presenter and Android return are unchanged. Only the version label changed in guest_start.sh.

If /home/pantheon denies writes, the guest tries a separate private folder on the existing ext4 persistence volume, mounted at /run/fe-home for the session. It does not move files, replace the original home or change its permissions. These two homes are separate. If the normal home becomes writable again, it takes priority. Check OE_HOME before saving work. The temporary fallback still disappears on exit.

## Testing

**Risk of a tablet freeze.** The glibc v1.9.5 driver is stock. The separate source patch for [issue 51](https://github.com/JimVulkan/radv-xclipse/issues/51) is not in this binary. Save work first. Do not retry a failed or hung trial. OneOS requests system-wide permissive SELinux during takeover and attempts to restore enforcement on return. Skip switching if enforcement must stay on.

1. Check SHA256SUMS. Install the debug APK as the primary user. It updates RADV 1 through 1.4 and has a separate ID from Alpha 3. They share the installation. Use only this controller after updating the stage.
2. Open Settings → Check setup → **Update files** for a recognized earlier stage. Installing the APK alone leaves the old startup scripts in place. Keep the existing matching 0.20 image. For a fresh install use the [unchanged ARM64 runtime](https://github.com/Floppa-is-cool/OneLinux-FE/releases/download/v0.20.0-alpha3/OneLinux-FE-0.20-arm64.raw). Stop if setup reports an unknown or busy installation.
3. Verify a software desktop round trip first. Settings → This tablet still offers enforcing checks without takeover.
4. Open **Settings → Select GPU renderer → RADV + Zink → Enable once**. Start elementary OS normally. The selection expires at dispatch. The guest verifies SGPU, fences, compute, Vulkan and Zink pixels, 120 live EGL/X11/X4FB frames and GLX before launching Gala. Startup can take a minute. A failed gate stops the session. Software, VirGL and experimental RadeonSI remain available.
5. Return through Applications → Switch to One UI. Verify Android and SELinux recovery. Existing recovery shortcuts are both volume buttons for three seconds or, if frozen, Side and Volume Down for over seven seconds to force a restart. Unsaved work may be lost.

Look for `OE_SESSION RADV 1.5 OneOS requested=zink`, `Zink XImage 64x64 stride=`, then `PASS live EGL X11 X4FB 491520 pixels`, the GLX result and a visible desktop. The live test uses a small red and blue window in the upper left. Most of the display can remain black until the desktop starts. If it stops, keep the first failure and nearby OE_GPU lines privately from Last session → OneLinux-FE logs → Session summary. Even a live pass cannot establish physical display visibility.

The tablet still needs testing for sustained presentation, responsiveness, touch, rotation, audio, Wi-Fi, Bluetooth, thermals and Android recovery. No FPS claim is made.

This APK uses package `com.oneos.linux.x520.nativeport.radv1`, version code 33. Debug certificate SHA-256 is `f11f3fbc6dd2d04a1516bfc4ab16f450d7d2997114fef64cada764d3405d8a17`. The host verified the signature, alignment, all 49 staged hashes, the paired image, and simulated success and failure paths. See [build instructions and driver provenance](https://github.com/Floppa-is-cool/OneLinux-FE/blob/v0.20.0-radv1.5/native18/radv/README.md).
