# OneLinux-FE 0.20 RADV 1.2 • SGPU discovery fix

For SM-X520 Wi-Fi on Android 17 X520XXUBDZJA. This is a full controller with a one-start RADV + Zink desktop option. It uses native ARM64 elementary OS on the Android kernel. Physical desktop startup, safe return and performance are unverified.

## Changes from 1.1

The previous guest could open renderD128 yet RADV skipped it during enumeration. The chroot now includes a validated platform subsystem link and selected SGPU device-tree fields from the actual tablet. No other GPU nodes or full host sysfs tree are mounted. This applies to the full desktop and the separate enforcing test. The OneOS SELinux, takeover and return paths are unchanged.

If /home/pantheon denies writes, the guest tries a separate private folder on the existing ext4 persistence volume, mounted at /run/fe-home for the session. It does not move files, replace the original home or change its permissions. These two homes are separate. If the normal home becomes writable again, it takes priority. Check OE_HOME before saving work. The temporary fallback still disappears on exit.

## Testing

**Risk of a tablet freeze.** The glibc v1.9.5 driver is stock. The separate source patch for [issue 51](https://github.com/JimVulkan/radv-xclipse/issues/51) is not in this binary. Save work first. Do not retry a failed or hung trial. OneOS requests system-wide permissive SELinux during takeover and attempts to restore enforcement on return. Skip switching if enforcement must stay on.

1. Check SHA256SUMS. Install the debug APK as the primary user. It updates RADV 1 and 1.1 and has a separate ID from Alpha 3. They share the installation. Use only this controller after updating the stage.
2. Open Settings → Check setup → **Update files** for a recognized 1.1 stage. Installing the APK alone leaves the old startup scripts in place. Keep the existing matching 0.20 image. For a fresh install use the [unchanged ARM64 runtime](https://github.com/Floppa-is-cool/OneLinux-FE/releases/download/v0.20.0-alpha3/OneLinux-FE-0.20-arm64.raw). Stop if setup reports an unknown or busy installation.
3. Verify a software desktop round trip first. Settings → This tablet still offers enforcing checks without takeover.
4. Open **Settings → Select GPU renderer → RADV + Zink → Enable once**. Start elementary OS normally. The selection expires at dispatch. The guest verifies SGPU, fences, compute, Vulkan and Zink pixels, 120 live EGL/X11/X4FB frames and GLX before launching Gala. Startup can take a minute. A failed gate stops the session. Software, VirGL and experimental RadeonSI remain available.
5. Return through Applications → Switch to One UI. Verify Android and SELinux recovery. Existing recovery shortcuts are both volume buttons for three seconds or, if frozen, Side and Volume Down for over seven seconds to force a restart. Unsaved work may be lost.

Look for `OE_SESSION RADV 1.2 OneOS requested=zink`, `OE_GPU libdrm drmGetDevices2=1 expected=1` and then `OE_GPU PASS device`. Enumeration alone does not prove device creation. The host fixture reproduced the original −3 before a device open and confirmed that the same ARM64 ICD now reaches DRM_IOCTL_VERSION on a dummy file. That file returns ENOTTY as expected. No real GPU ran on the build host.

Keep the first OE_GPU error from Last session → OneLinux-FE logs → Session summary private. Hardware acceleration, frame pacing, black-screen fixes, touch, rotation, audio, Wi-Fi, Bluetooth and thermals require tablet evidence. No FPS claim is made.

This APK uses package `com.oneos.linux.x520.nativeport.radv1`, version code 30. Debug certificate SHA-256 is `f11f3fbc6dd2d04a1516bfc4ab16f450d7d2997114fef64cada764d3405d8a17`. The host verified the signature, alignment, all 49 staged hashes, the paired image, and simulated success and failure paths. See [build instructions and driver provenance](https://github.com/Floppa-is-cool/OneLinux-FE/blob/v0.20.0-radv1.2/native18/radv/README.md).
