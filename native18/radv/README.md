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

## Optional enforcing diagnostics

Stay on Android with SELinux enforcing. Open Settings → This tablet → Test RADV + Zink → Device only → Run once. Allow temporary root. Keep the report open until the result appears. Share just the RADV section privately, including the first error and exit status. A successful first test must show SGPU node type 2, eligibility failures=0, hardware identity and PASS device. The device test requests no explicit queue submissions.

The other limits include all preceding checks. Proceed in order only after a clean pass and a responsive tablet. The compute test checks an empty submission, fences, mapped uploads and all 64 results. Triangle checks a graphics preamble and 65,536 Vulkan pixels. Zink checks a separate surfaceless GLES triangle. X11 is a later presentation experiment with a private authenticated Xvfb, the static transport grid, 120 delayed swaps and direct GLX shader checks. The sample delays deliberately prevent interpreting this as FPS. No Android display or input takeover occurs. A timeout cannot rescue a kernel hang. Stop after any failure. A failed or interrupted diagnostic blocks another attempt in this app. If frozen, Samsung Side + Volume Down for over seven seconds forces a restart and risks losing unsaved work.

## Rebuild on x86-64 Linux

Use the complete native18-oneos-alpha3 history based at 48acb56a81c5e3fce4a6ea1280b2d1c1834689e8 with the supplied changes. Clone the native18-radv1 branch with full history. Install JDK 21, Gradle 9.9.4, Android SDK 35, build-tools 36.0.0, erofs-utils 1.8.6, Python 3.11+ with pip, curl, unzip, dpkg-deb, Git and Bash. Export JAVA_HOME and ANDROID_HOME and add Gradle and Java to PATH. From the project root run the following in a fresh checkout. The raw input is the unchanged [published image](https://github.com/Floppa-is-cool/OneLinux-FE/releases/download/v0.20.0-alpha3/OneLinux-FE-0.20-arm64.raw).

```sh
git clone https://github.com/crisazas/OneOS.git ../upstream
git -C ../upstream checkout b7d466449c9e3e6f40124d1541b2a5a5888d6b57
cd native18
image=/absolute/path/to/OneLinux-FE-0.20-arm64.raw
bash radv/prepare "$image"
source out/radv-input/env
(cd radv && bash build)
python3 -B gpu/stage.py
bash make-stage ../../upstream
python3 generate.py ../../upstream "$image"
(cd app-linux && gradle --no-daemon --max-workers=4 -Pkotlin.incremental=false :app:assembleDebug)
bash radv/verify "$image" ../../upstream
```

The stage extends Alpha 3 with a verified driver payload and desktop selection. The release image is reused. The full image rebuild remains documented in rebuild/HANDOFF.md and needs the RADV preparation environment as well. Generated assets are excluded from Git. Always run the RADV build before Gradle. APK output is app-linux/app/build/outputs/apk/debug/app-debug.apk. Local debug keys and hashes can differ. The image must match exactly.

## Provenance and synchronization

* [JimVulkan RADV](https://github.com/JimVulkan/radv-xclipse/tree/1fb017bd6fd0509b82f08463b89b53d05409b35f) v1.9.5 glibc ZIP SHA-256 `457b19ef3d26a7a8593b798697df6acec7fbaff5039cd6aff9f91c4801f8fef7`. The library is unchanged. The private JSON points to /tmp/radv inside the diagnostic namespace. NOTICE.txt, README.txt and metadata travel with the library. Do not run its system installer.
* The published Noble image already contains Mesa 25.2.8 Zink and Vulkan loader 1.3.275. Package pins are in base-arm64.lock. Their licenses remain in the image. No global ICD, vendor library or Android Vulkan setting is changed.
* Adapted [MIT probes](https://github.com/AlejandroFloresArroyo/radv-xclipse-540/tree/25cb753936cc7fbe01714ac76b88cb6ebab19d6d/tests) and [MIT live EGL test](https://github.com/Floppa-is-cool/RadeonSI-x540-Linux/blob/47a069c1e9fff779f13ed8064c0bee15f478f47e/desktop/live.c). See src/LICENSE, src/live.NOTICE, the project credits and image notices. The RadeonSI research stays intact.
* [Issue 51](https://github.com/JimVulkan/radv-xclipse/issues/51) reports a software WSI dummy object incorrectly batched with DRM timeline objects. A shortcut based on the number of advertised types skips actual object type checks. A zero handle can produce ENOENT and VK_ERROR_UNKNOWN. All three shortcuts are present in the pinned source. mixed-sync.patch removes them for an independent source build. It dry-runs against src/vulkan/runtime/vk_sync.c SHA-256 `5c076d8ee3d02cf961c88f0313ec950d92fdd37699980ef0de8af59f6f8a6aab`. **This patch is not in the APK.** The diagnostic does not force software Vulkan WSI. Disabling Kopper is an experimental X11 compatibility choice and does not establish a sync fix. No mixed-object workload or game was tested.

## Host controls

On a build host without renderD128, add qemu-aarch64 (tested Debian qemu-user 10.0.13) to PATH. From native18 with the prepared environment, run `(cd radv && bash controls)`. This checks the ARM64 dynamic loader, rejects the image's CPU Vulkan implementation with both production probes, and compiles separate, temporary software-only test copies for validating the expected data. The test copies are never packaged. QEMU is only used for build-host checks. The tablet runs ARM64 natively.

## Discovery regression test

After preparation and building the driver package, run `bash radv/tests/discovery` from native18 with qemu-aarch64 on PATH and no real renderD128 mounted. The test uses an ephemeral fake filesystem and a host-test-only ARM64 stat fixture. It invokes the actual packaged libdrm and RADV ICD. Neither the fixture nor the synthetic identity is bundled in the app. A successful test requires zero devices without the parent metadata, one device after staging, an attempted DRM version query, and rejection of the display driver. The test deliberately does not emulate ioctls.

## ARIEL regression test

From native18 with the prepared build environment, run `bash radv/tests/ariel /path/to/OneLinux-FE-0.20-radv1.2.apk`. Omit the argument to test only the new binaries. The ARM64 fixture replays the reported name and revision, supplies mock queue properties, and stops on entry to vkCreateDevice. It also checks the renderer predicate shared by EGL and GLES. The fixture stays on the build host. The separately run desktop test checks the Python renderer predicate and verifies each startup gate stops on failure.
