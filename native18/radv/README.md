# OneLinux-FE 0.20 RADV 1.6 • SM-X520 desktop

Full controller update for the Galaxy Tab S10 FE Wi-Fi, Android 17 X520XXUBDZJA. **Install over 1.5 and open Settings → Check setup → Update files.** Keep the existing 0.20 image and home. A fresh installation uses the same [ARM64 runtime](https://github.com/Floppa-is-cool/OneLinux-FE/releases/download/v0.20.0-alpha3/OneLinux-FE-0.20-arm64.raw).

## Changes from 1.5

The submitted SM-X520 log reached Gala, Wingpanel and the dock using RADV ARIEL and Zink. Both triangles passed. All 120 small live frames reached X11 and X4FB. This establishes a working GPU path but gives no full-desktop frame rate. The RADV and Mesa 26.1 Zink XImage payload is unchanged. The CPU still transfers images at 2304×1440. VirGL, llvmpipe and experimental RadeonSI remain selectable.

* **Refresh rate** now reaches Xvfb and the X4FB publisher as well as the Android presenter. The publisher uses ARM64 NEON to compare pixels and skips writes to unchanged 64-byte blocks. It reduces polling when idle. Zink gives Gala a session-only default to skip window animations. The 90 Hz option is a request. Sustained FPS and physical refresh need tablet testing.
* **Keyboard** opens a floating US-layout keyboard in the Pantheon session window. Tap a text field after opening it. One full physical keyboard attached before switching can also work if its Linux input device survives takeover. No exclusive grab or keystroke logging. Reconnects require a new session.
* **Wi-Fi and Bluetooth** open One UI settings before launch. The desktop can reuse a surviving Wi-Fi link. A validated non-VPN WLAN with no active Private DNS supplies up to three IPv4 or IPv6 resolvers and Android's internet group to the unprivileged session. After startup the guest tries a DNS lookup for elementary.io. No exported Wi-Fi passwords, public fallback DNS, route changes or radio takeover. No independent Linux pairing or Wi-Fi reconnection. Android framework shutdown can drop either connection.
* **Playback** uses the guest PipeWire, WirePlumber and PulseAudio compatibility server. A session FIFO feeds 48 kHz stereo PCM to Android AudioTrack. The bridge leaves system volume and Samsung routing alone. No microphone. Output can still be silent if the framework drops audio policy or routing.

The guest startup scripts changed. The OneOS switch, temporary permissive SELinux transition, Android return and Samsung libraries are unchanged. The private ext4 fallback at /run/fe-home remains separate from /home/pantheon. Check OE_HOME before saving files. Temporary home contents disappear on exit.

## Testing

**Stock RADV v1.9.5 can freeze the tablet.** The separate [issue 51](https://github.com/JimVulkan/radv-xclipse/issues/51) synchronization patch is absent. Save work first. Stop after a failure or hang. OneOS requests system-wide permissive SELinux during takeover and attempts to restore enforcement on return.

1. Verify the SHA-256 files, install as primary user, then run **Settings → Check setup → Update files**. Stop on unknown or busy stages. Use only this controller with the updated stage. Verify a software desktop round trip first.
2. Connect Wi-Fi and any keyboard in One UI. Select **Settings → Refresh rate → 90 Hz** and **Select GPU renderer → RADV + Zink → Enable once**. Start elementary OS. Startup checks still run before Gala. Most of the screen may stay black until the desktop appears.
3. Keep Save power off. Move a window continuously and scroll the same local document for 20 seconds each. Compare with 60 Hz at the same resolution and brightness. Check touch, pen, typing, audio at low volume, a web page, Bluetooth connection, heat and stability. The desktop is fixed landscape. Automatic rotation remains unsupported.
4. Choose **Switch to One UI**. Verify Android recovery and enforcing SELinux. Existing recovery shortcuts are both volume buttons for three seconds or, if frozen, Side and Volume Down for over seven seconds to force restart. Unsaved work may be lost.
5. In **Last session → OneLinux-FE logs → Session summary**, check OE_SESSION RADV 1.6, OE_NET, OE_AUDIO, OE_INPUT, OE_FRAME and X520_TIMING. The publisher measures consecutive changes, resetting after 250 ms gaps. The presenter reports 120 changed-frame submission intervals including idle gaps, median, p95 and copy time. Use continuous motion and skip the first sample window. Neither metric measures physical scanout. A ready sink or submitted PCM does not establish audible output.

Package code 34 uses the existing com.oneos.linux.x520.nativeport.radv1 debug signing identity. Certificate SHA-256 is f11f3fbc6dd2d04a1516bfc4ab16f450d7d2997114fef64cada764d3405d8a17. See [source and build instructions](https://github.com/Floppa-is-cool/OneLinux-FE/blob/v0.20.0-radv1.6/native18/radv/README.md).

## Optional enforcing diagnostics

Stay on Android with SELinux enforcing. Open Settings → This tablet → Test RADV + Zink → Device only → Run once. Allow temporary root. Keep the report open until the result appears. Share just the RADV section privately, including the first error and exit status. A successful first test must show SGPU node type 2, eligibility failures=0, hardware identity and PASS device. The device test requests no explicit queue submissions.

The other limits include all preceding checks. Proceed in order only after a clean pass and a responsive tablet. The compute test checks an empty submission, fences, mapped uploads and all 64 results. Triangle checks a graphics preamble and 65,536 Vulkan pixels. Zink checks a separate surfaceless GLES triangle. X11 is a later presentation experiment with a private authenticated Xvfb, the static transport grid, 120 individually verified swaps and direct GLX shader checks. Readbacks and polling affect timings. This is not a benchmark. No Android display or input takeover occurs. A timeout cannot rescue a kernel hang. Stop after any failure. A failed or interrupted diagnostic blocks another attempt in this app. If frozen, Samsung Side + Volume Down for over seven seconds forces a restart and risks losing unsaved work.

## Rebuild on x86-64 Linux

Use the complete native18-oneos-alpha3 history based at 48acb56a81c5e3fce4a6ea1280b2d1c1834689e8 with the supplied changes. Clone the native18-radv1 branch with full history and check out tag v0.20.0-radv1.6. Install JDK 21, Gradle 9.9.4, Android SDK 35, build-tools 36.0.0, erofs-utils 1.8.6, Python 3.11+ with pip, curl, unzip, dpkg-deb, patch, pkg-config, binutils, a native C/C++ toolchain, Git and Bash. Export JAVA_HOME and ANDROID_HOME and add Gradle and Java to PATH. From the project root run the following in a fresh checkout. The raw input is the unchanged [published image](https://github.com/Floppa-is-cool/OneLinux-FE/releases/download/v0.20.0-alpha3/OneLinux-FE-0.20-arm64.raw).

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
bash rebuild/services
python3 -B gpu/stage.py
bash make-stage ../../upstream
python3 generate.py ../../upstream "$image"
(cd app-linux && gradle --no-daemon --max-workers=4 -Pkotlin.incremental=false :app:assembleDebug)
bash radv/verify "$image" ../../upstream
```

The stage extends Alpha 3 with a verified driver payload and desktop selection. The release image is reused. The full image rebuild remains documented in rebuild/HANDOFF.md and needs the RADV preparation environment as well. The driver build generates assets excluded from Git. Always run the RADV build before Gradle. APK output is app-linux/app/build/outputs/apk/debug/app-debug.apk. Local debug keys and hashes can differ. The image must match exactly.

## Provenance and synchronization

* [JimVulkan RADV](https://github.com/JimVulkan/radv-xclipse/tree/1fb017bd6fd0509b82f08463b89b53d05409b35f) v1.9.5 glibc ZIP SHA-256 `457b19ef3d26a7a8593b798697df6acec7fbaff5039cd6aff9f91c4801f8fef7`. The library is unchanged. The private JSON points to /tmp/radv inside the diagnostic namespace. NOTICE.txt, README.txt and metadata travel with the library. Do not run its system installer.
* The published Noble image already contains Mesa 25.2.8 Zink and Vulkan loader 1.3.275. Package pins are in base-arm64.lock. Their licenses remain in the image. No global ICD, vendor library or Android Vulkan setting is changed.
* The private X11 libraries use Mesa 26.1.0 source SHA-256 `a5095e6dc2986c78f0cef4c5555dc803e93b6bfe5670e991f9e8bd49395bae19` from the [pinned Noble kit](https://github.com/Floppa-is-cool/RadeonSI-x540-Linux/tree/47a069c1e9fff779f13ed8064c0bee15f478f47e/exp1.1/noble-kit). Its Debian and Ubuntu package locks, cross-file and Python pins supply the toolchain. The build applies only [the XImage patch](x11/zink-ximage.patch). Mesa-X11.txt includes license and attribution information. The APK includes hashes in assets/radv/out/SHA256SUMS. The image's libgbm and Vulkan loader stay in use.
* The private EGL loader selects its XImage interface internally through ForceSoftware. Zink still selects the Vulkan GPU. LIBGL_ALWAYS_SOFTWARE stays unset during real Zink sessions. The build contains neither llvmpipe nor softpipe, and each live gate also checks the hardware renderer string. The tablet user session alone receives the private library path following the offscreen gates. Other renderer choices keep their previous setup.
* Adapted [MIT probes](https://github.com/AlejandroFloresArroyo/radv-xclipse-540/tree/25cb753936cc7fbe01714ac76b88cb6ebab19d6d/tests) and [MIT live EGL test](https://github.com/Floppa-is-cool/RadeonSI-x540-Linux/blob/47a069c1e9fff779f13ed8064c0bee15f478f47e/desktop/live.c). See src/LICENSE, src/live.NOTICE, the project credits and image notices. The RadeonSI research stays intact.
* [Issue 51](https://github.com/JimVulkan/radv-xclipse/issues/51) reports a software WSI dummy object incorrectly batched with DRM timeline objects. A shortcut based on the number of advertised types skips actual object type checks. A zero handle can produce ENOENT and VK_ERROR_UNKNOWN. All three shortcuts are present in the pinned source. mixed-sync.patch removes them for an independent source build. It dry-runs against src/vulkan/runtime/vk_sync.c SHA-256 `5c076d8ee3d02cf961c88f0313ec950d92fdd37699980ef0de8af59f6f8a6aab`. **This patch is not in the APK.** The diagnostic does not force software Vulkan WSI. The new Zink XImage path avoids a Vulkan window swapchain for these X11 draws. Direct Vulkan applications may still use the affected path. No mixed-object workload or game was tested.

## Host controls

The verification script also runs the keyboard, resolver, session log and Gala schema tests. Install GLib utilities including gsettings. Run the following non-root controls from native18 with the prepared root and QEMU. The frame test checks both rate settings and synthetic XWD edges. The keyboard test uses the host's /usr/bin/python3 with GTK 3 and PyGObject, xauth, xdpyinfo and the image's Xvfb on unused display 183. The audio test needs dbus-run-session. It sends a constant stereo test buffer through the image's ARM64 playback stack into a private FIFO. Android AudioTrack and the speakers require testing on the tablet.

```sh
python3 -B radv/tests/frames.py
bash radv/tests/keyboard
dbus-run-session -- bash radv/tests/audio
```


On a build host without renderD128, add qemu-aarch64 (tested Debian qemu-user 10.0.13) to PATH. From native18 with the prepared environment, run `(cd radv && bash controls)`. This checks the ARM64 dynamic loader, rejects the image's CPU Vulkan implementation with both production probes, and compiles separate, temporary software-only test copies for validating the expected data. The test copies are never packaged. QEMU is only used for build-host checks. The tablet runs ARM64 natively.

## Presentation regression test

From native18 with the same prepared environment, qemu-aarch64, xdpyinfo, xkbcomp, XKB data and an available local X socket directory, run `bash radv/tests/presentation` as a non-root user on a CPU-only host. Leave display :179 unused. The test starts the image’s ARM64 Xvfb with cookie authentication and MIT-SHM disabled, runs the staged ARM64 publisher with FE_HZ=90, checks the static grid, reproduces the black window on the system stack with Kopper disabled and requires all 120 swaps through the private XImage build. It also checks a 257×113 GLX window, two texture-from-pixmap updates, a 2304×1440 resize and direct GLX with the staged Gala shaders. Only temporary host copies point at software rendering, a private frame file and the checkout’s shader directory. The negative control prints an expected FAIL line.

## Discovery regression test

After preparation and building the driver package, run `bash radv/tests/discovery` from native18 with qemu-aarch64 on PATH and no real renderD128 mounted. The test uses an ephemeral fake filesystem and a host-test-only ARM64 stat fixture. It invokes the actual packaged libdrm and RADV ICD. Neither the fixture nor the synthetic identity is bundled in the app. A successful test requires zero devices without the parent metadata, one device after staging, an attempted DRM version query, and rejection of the display driver. The test deliberately does not emulate ioctls.

## ARIEL regression test

From native18 with the prepared build environment, run `bash radv/tests/ariel /path/to/OneLinux-FE-0.20-radv1.2.apk`. Omit the argument to test only the new binaries. The ARM64 fixture replays the reported name and revision, supplies mock queue properties, and stops on entry to vkCreateDevice. It also checks the renderer predicate shared by EGL and GLES. The fixture stays on the build host. The separately run desktop test checks the Python renderer predicate and verifies each startup gate stops on failure.
