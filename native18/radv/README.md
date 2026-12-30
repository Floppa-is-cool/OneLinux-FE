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

## Optional enforcing diagnostics

Stay on Android with SELinux enforcing. Open Settings → This tablet → Test RADV + Zink → Device only → Run once. Allow temporary root. Keep the report open until the result appears. Share just the RADV section privately, including the first error and exit status. A successful first test must show SGPU node type 2, eligibility failures=0, hardware identity and PASS device. The device test requests no explicit queue submissions.

The other limits include all preceding checks. Proceed in order only after a clean pass and a responsive tablet. The compute test checks an empty submission, fences, mapped uploads and all 64 results. Triangle checks a graphics preamble and 65,536 Vulkan pixels. Zink checks a separate surfaceless GLES triangle. X11 is a later presentation experiment with a private authenticated Xvfb, the static transport grid, 120 individually verified swaps and direct GLX shader checks. Readbacks and polling affect timings. This is not a benchmark. No Android display or input takeover occurs. A timeout cannot rescue a kernel hang. Stop after any failure. A failed or interrupted diagnostic blocks another attempt in this app. If frozen, Samsung Side + Volume Down for over seven seconds forces a restart and risks losing unsaved work.

## Rebuild on x86-64 Linux

Use the complete native18-oneos-alpha3 history based at 48acb56a81c5e3fce4a6ea1280b2d1c1834689e8 with the supplied changes. Clone the native18-radv1 branch with full history. Install JDK 21, Gradle 9.9.4, Android SDK 35, build-tools 36.0.0, erofs-utils 1.8.6, Python 3.11+ with pip, curl, unzip, dpkg-deb, patch, pkg-config, binutils, a native C/C++ toolchain, Git and Bash. Export JAVA_HOME and ANDROID_HOME and add Gradle and Java to PATH. From the project root run the following in a fresh checkout. The raw input is the unchanged [published image](https://github.com/Floppa-is-cool/OneLinux-FE/releases/download/v0.20.0-alpha3/OneLinux-FE-0.20-arm64.raw).

```sh
git clone https://github.com/crisazas/OneOS.git ../upstream
git -C ../upstream checkout b7d466449c9e3e6f40124d1541b2a5a5888d6b57
git clone https://github.com/Floppa-is-cool/RadeonSI-x540-Linux.git ../x540-source
git -C ../x540-source checkout 47a069c1e9fff779f13ed8064c0bee15f478f47e
cd native18
image=/absolute/path/to/OneLinux-FE-0.20-arm64.raw
bash radv/prepare "$image"
export ZINK_BUILD="$PWD/out/zink-noble"
bash radv/x11/build ../../x540-source "$ZINK_BUILD"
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
* The private X11 libraries use Mesa 26.1.0 source SHA-256 `a5095e6dc2986c78f0cef4c5555dc803e93b6bfe5670e991f9e8bd49395bae19` from the [pinned Noble kit](https://github.com/Floppa-is-cool/RadeonSI-x540-Linux/tree/47a069c1e9fff779f13ed8064c0bee15f478f47e/exp1.1/noble-kit). Its Debian and Ubuntu package locks, cross-file and Python pins supply the toolchain. The build applies only [the XImage patch](x11/zink-ximage.patch). Mesa-X11.txt includes license and attribution information. The APK includes hashes in assets/radv/out/SHA256SUMS. The image's libgbm and Vulkan loader stay in use.
* The private EGL loader selects its XImage interface internally through ForceSoftware. Zink still selects the Vulkan GPU. LIBGL_ALWAYS_SOFTWARE stays unset during real Zink sessions. The build contains neither llvmpipe nor softpipe, and each live gate also checks the hardware renderer string. The tablet user session alone receives the private library path following the offscreen gates. Other renderer choices keep their previous setup.
* Adapted [MIT probes](https://github.com/AlejandroFloresArroyo/radv-xclipse-540/tree/25cb753936cc7fbe01714ac76b88cb6ebab19d6d/tests) and [MIT live EGL test](https://github.com/Floppa-is-cool/RadeonSI-x540-Linux/blob/47a069c1e9fff779f13ed8064c0bee15f478f47e/desktop/live.c). See src/LICENSE, src/live.NOTICE, the project credits and image notices. The RadeonSI research stays intact.
* [Issue 51](https://github.com/JimVulkan/radv-xclipse/issues/51) reports a software WSI dummy object incorrectly batched with DRM timeline objects. A shortcut based on the number of advertised types skips actual object type checks. A zero handle can produce ENOENT and VK_ERROR_UNKNOWN. All three shortcuts are present in the pinned source. mixed-sync.patch removes them for an independent source build. It dry-runs against src/vulkan/runtime/vk_sync.c SHA-256 `5c076d8ee3d02cf961c88f0313ec950d92fdd37699980ef0de8af59f6f8a6aab`. **This patch is not in the APK.** The diagnostic does not force software Vulkan WSI. The new Zink XImage path avoids a Vulkan window swapchain for these X11 draws. Direct Vulkan applications may still use the affected path. No mixed-object workload or game was tested.

## Host controls

On a build host without renderD128, add qemu-aarch64 (tested Debian qemu-user 10.0.13) to PATH. From native18 with the prepared environment, run `(cd radv && bash controls)`. This checks the ARM64 dynamic loader, rejects the image's CPU Vulkan implementation with both production probes, and compiles separate, temporary software-only test copies for validating the expected data. The test copies are never packaged. QEMU is only used for build-host checks. The tablet runs ARM64 natively.

## Presentation regression test

From native18 with the same prepared environment, qemu-aarch64, xdpyinfo, xkbcomp, XKB data and an available local X socket directory, run `bash radv/tests/presentation` as a non-root user on a CPU-only host. Leave display :179 unused. The test starts the image’s ARM64 Xvfb with cookie authentication and MIT-SHM disabled, runs its frame publisher, checks the static grid, reproduces the black window on the system stack with Kopper disabled and requires all 120 swaps through the private XImage build. It also checks a 257×113 GLX window, two texture-from-pixmap updates, a 2304×1440 resize and direct GLX with the staged Gala shaders. Only temporary host copies point at software rendering, a private frame file and the checkout’s shader directory. The negative control prints an expected FAIL line.

## Discovery regression test

After preparation and building the driver package, run `bash radv/tests/discovery` from native18 with qemu-aarch64 on PATH and no real renderD128 mounted. The test uses an ephemeral fake filesystem and a host-test-only ARM64 stat fixture. It invokes the actual packaged libdrm and RADV ICD. Neither the fixture nor the synthetic identity is bundled in the app. A successful test requires zero devices without the parent metadata, one device after staging, an attempted DRM version query, and rejection of the display driver. The test deliberately does not emulate ioctls.

## ARIEL regression test

From native18 with the prepared build environment, run `bash radv/tests/ariel /path/to/OneLinux-FE-0.20-radv1.2.apk`. Omit the argument to test only the new binaries. The ARM64 fixture replays the reported name and revision, supplies mock queue properties, and stops on entry to vkCreateDevice. It also checks the renderer predicate shared by EGL and GLES. The fixture stays on the build host. The separately run desktop test checks the Python renderer predicate and verifies each startup gate stops on failure.
