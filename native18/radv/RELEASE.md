# OneLinux-FE 0.20 RADV 1.3 • SM-X520 ARIEL identity fix

For SM-X520 Wi-Fi on Android 17 X520XXUBDZJA. This is a full controller with a one-start RADV + Zink desktop option. It uses native ARM64 elementary OS on the Android kernel. Physical desktop startup, safe return and performance are unverified.

## Changes from 1.2

An SM-X520 session confirmed that libdrm found one device, RADV opened renderD128 and the alternate home accepted writes. The probe then stopped with exit 4 before it called vkCreateDevice. Its name check omitted the string reported by this tablet.

Vulkan compute and graphics probes now accept `AMD Radeon Graphics (RADV ARIEL)` with revision `0x02300100` after SGPU eligibility and RADV identity checks. The [pinned driver's device-ID function](https://github.com/JimVulkan/radv-xclipse/blob/1fb017bd6fd0509b82f08463b89b53d05409b35f/src/amd/vulkan/radv_physical_device.c#L2159-L2165) reports the chip revision for this Xclipse model. The probe prefers a dedicated compute queue and can select a graphics queue with compute support when necessary, before submitting work. The offscreen, live EGL and GLX checks now recognize ARIEL and still reject software renderers. The OneOS SELinux, takeover and return paths are unchanged.

If /home/pantheon denies writes, the guest tries a separate private folder on the existing ext4 persistence volume, mounted at /run/fe-home for the session. It does not move files, replace the original home or change its permissions. These two homes are separate. If the normal home becomes writable again, it takes priority. Check OE_HOME before saving work. The temporary fallback still disappears on exit.

## Testing

**Risk of a tablet freeze.** The glibc v1.9.5 driver is stock. The separate source patch for [issue 51](https://github.com/JimVulkan/radv-xclipse/issues/51) is not in this binary. Save work first. Do not retry a failed or hung trial. OneOS requests system-wide permissive SELinux during takeover and attempts to restore enforcement on return. Skip switching if enforcement must stay on.

1. Check SHA256SUMS. Install the debug APK as the primary user. It updates RADV 1, 1.1 and 1.2 and has a separate ID from Alpha 3. They share the installation. Use only this controller after updating the stage.
2. Open Settings → Check setup → **Update files** for a recognized earlier stage. Installing the APK alone leaves the old startup scripts in place. Keep the existing matching 0.20 image. For a fresh install use the [unchanged ARM64 runtime](https://github.com/Floppa-is-cool/OneLinux-FE/releases/download/v0.20.0-alpha3/OneLinux-FE-0.20-arm64.raw). Stop if setup reports an unknown or busy installation.
3. Verify a software desktop round trip first. Settings → This tablet still offers enforcing checks without takeover.
4. Open **Settings → Select GPU renderer → RADV + Zink → Enable once**. Start elementary OS normally. The selection expires at dispatch. The guest verifies SGPU, fences, compute, Vulkan and Zink pixels, 120 live EGL/X11/X4FB frames and GLX before launching Gala. Startup can take a minute. A failed gate stops the session. Software, VirGL and experimental RadeonSI remain available.
5. Return through Applications → Switch to One UI. Verify Android and SELinux recovery. Existing recovery shortcuts are both volume buttons for three seconds or, if frozen, Side and Volume Down for over seven seconds to force a restart. Unsaved work may be lost.

Look for `OE_SESSION RADV 1.3 OneOS requested=zink`, then `OE_GPU PASS device`. The latter requires successful logical device creation and cleanup. An ARM64 host fixture reproduced exit 4 with the earlier APK. Both new Vulkan probes reached a mocked vkCreateDevice. Real GPU execution is still unverified.

Keep the first OE_GPU error from Last session → OneLinux-FE logs → Session summary private. Hardware acceleration, frame pacing, black-screen fixes, touch, rotation, audio, Wi-Fi, Bluetooth and thermals require tablet evidence. No FPS claim is made.

This APK uses package `com.oneos.linux.x520.nativeport.radv1`, version code 31. Debug certificate SHA-256 is `f11f3fbc6dd2d04a1516bfc4ab16f450d7d2997114fef64cada764d3405d8a17`. The host verified the signature, alignment, all 49 staged hashes, the paired image, and simulated success and failure paths. See [build instructions and driver provenance](https://github.com/Floppa-is-cool/OneLinux-FE/blob/v0.20.0-radv1.3/native18/radv/README.md).
