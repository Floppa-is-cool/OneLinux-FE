# OneLinux-FE 0.20 RADV 1 • SM-X520 Wi-Fi

This debug-signed test controller has a separate ID `com.oneos.linux.x520.nativeport.radv1` (28). It shares the Alpha 3 stage and image. Use only one controller at a time. RADV + Zink is selectable **for diagnostics only**. Existing desktop choices, temporary root, installation, home and return behavior are unchanged. No RADV Gala launch is enabled. The normal OneOS desktop switch requests permissive SELinux. **Do not switch desktops for this test.**

## First tablet run

Back up work. Do not run after an unresolved GPU hang. Verify both file hashes. Install as primary user. Use Settings → Check setup to verify the existing 0.20 installation. Supply the separate raw image only if setup needs it. Stop on an unknown or busy stage. Never remove the existing home. Initial setup uses the pinned OneOS download.

Stay on Android with SELinux enforcing. Open Settings → This tablet → Test RADV + Zink → Device only → Run once. Allow temporary root. Keep the report open until the result appears. Share just the RADV section privately, including the first error and exit status. A successful first test must show SGPU node type 2, eligibility failures=0, hardware identity and PASS device. The device test requests no explicit queue submissions.

The other limits include all preceding checks. Proceed in order only after a clean pass and a responsive tablet. The compute test checks an empty submission, fences, mapped uploads and all 64 results. Triangle checks a graphics preamble and 65,536 Vulkan pixels. Zink checks a separate surfaceless GLES triangle. X11 is a later presentation experiment with a private authenticated Xvfb, the static transport grid, 120 delayed swaps and direct GLX shader checks. The sample delays deliberately prevent interpreting this as FPS. No Android display or input takeover occurs. A timeout cannot rescue a kernel hang. Stop after any failure. A failed or interrupted diagnostic blocks another attempt in this app. If frozen, Samsung Side + Volume Down for over seven seconds forces a restart and risks losing unsaved work.

## Rebuild on x86-64 Linux

Use the complete native18-oneos-alpha3 history based at 48acb56a81c5e3fce4a6ea1280b2d1c1834689e8 with the supplied changes. The source bundle contains this history. Install JDK 21, Gradle 9.9.4, Android SDK 35, build-tools 36.0.0, erofs-utils 1.8.6, Python 3.11+ with pip, curl, unzip, dpkg-deb, Git and Bash. Export JAVA_HOME and ANDROID_HOME and add Gradle and Java to PATH. From the project root run the following in a fresh checkout. The raw input is the unchanged [published image](https://github.com/Floppa-is-cool/OneLinux-FE/releases/download/v0.20.0-alpha3/OneLinux-FE-0.20-arm64.raw).

```sh
git clone https://github.com/crisazas/OneOS.git ../upstream
git -C ../upstream checkout b7d466449c9e3e6f40124d1541b2a5a5888d6b57
cd native18
image=/absolute/path/to/OneLinux-FE-0.20-arm64.raw
bash radv/prepare "$image"
source out/radv-input/env
(cd radv && bash build)
(cd app-linux && gradle --no-daemon --max-workers=4 -Pkotlin.incremental=false :app:assembleDebug)
bash radv/verify "$image" ../../upstream
```

The build uses the checked-in 0.20 stage, matching the original signed Alpha 3 assets. The release image is reused. The full image rebuild remains documented in rebuild/HANDOFF.md and needs the RADV preparation environment as well. Generated assets are excluded from Git. Always run the RADV build before Gradle. APK output is app-linux/app/build/outputs/apk/debug/app-debug.apk. Local debug keys and hashes can differ. The image must match exactly.

## Provenance and synchronization

* [JimVulkan RADV](https://github.com/JimVulkan/radv-xclipse/tree/1fb017bd6fd0509b82f08463b89b53d05409b35f) v1.9.5 glibc ZIP SHA-256 `457b19ef3d26a7a8593b798697df6acec7fbaff5039cd6aff9f91c4801f8fef7`. The library is unchanged. The private JSON points to /tmp/radv inside the diagnostic namespace. NOTICE.txt, README.txt and metadata travel with the library. Do not run its system installer.
* The published Noble image already contains Mesa 25.2.8 Zink and Vulkan loader 1.3.275. Package pins are in base-arm64.lock. Their licenses remain in the image. No global ICD, vendor library or Android Vulkan setting is changed.
* Adapted [MIT probes](https://github.com/AlejandroFloresArroyo/radv-xclipse-540/tree/25cb753936cc7fbe01714ac76b88cb6ebab19d6d/tests) and [MIT live EGL test](https://github.com/Floppa-is-cool/RadeonSI-x540-Linux/blob/47a069c1e9fff779f13ed8064c0bee15f478f47e/desktop/live.c). See src/LICENSE, src/live.NOTICE, the project credits and image notices. The RadeonSI research stays intact.
* [Issue 51](https://github.com/JimVulkan/radv-xclipse/issues/51) reports a software WSI dummy object incorrectly batched with DRM timeline objects. A shortcut based on the number of advertised types skips actual object type checks. A zero handle can produce ENOENT and VK_ERROR_UNKNOWN. All three shortcuts are present in the pinned source. mixed-sync.patch removes them for an independent source build. It dry-runs against src/vulkan/runtime/vk_sync.c SHA-256 `5c076d8ee3d02cf961c88f0313ec950d92fdd37699980ef0de8af59f6f8a6aab`. **This patch is not in the APK.** The diagnostic does not force software Vulkan WSI. Disabling Kopper is an experimental X11 compatibility choice and does not establish a sync fix. No mixed-object workload or game was tested.

## Host controls

On a build host without renderD128, add qemu-aarch64 (tested Debian qemu-user 10.0.13) to PATH. From native18 with the prepared environment, run `(cd radv && bash controls)`. This checks the ARM64 dynamic loader, rejects the image's CPU Vulkan implementation with both production probes, and compiles separate, temporary software-only test copies for validating the expected data. The test copies are never packaged. QEMU is only used for build-host checks. The tablet runs ARM64 natively.

With the supplied Git bundle use `git clone OneLinux-FE-radv1.bundle OneLinux-FE` and enter OneLinux-FE before following the rebuild steps. Local dependencies and signing keys are excluded.
