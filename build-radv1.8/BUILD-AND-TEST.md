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

## Optional enforcing diagnostics

Stay on Android with SELinux enforcing. Open Settings → This tablet → Test RADV + Zink → Device only → Run once. Allow temporary root. Keep the report open until the result appears. Share just the RADV section privately, including the first error and exit status. A successful first test must show SGPU node type 2, eligibility failures=0, hardware identity and PASS device. The device test requests no explicit queue submissions.

The other limits include all preceding checks. Proceed in order only after a clean pass and a responsive tablet. The compute test checks an empty submission, fences, mapped uploads and all 64 results. Triangle checks a graphics preamble and 65,536 Vulkan pixels. Zink checks a separate surfaceless GLES triangle. X11 is a later presentation experiment with a private authenticated Xvfb, the static transport grid, 120 individually verified swaps and direct GLX shader checks. Readbacks and polling affect timings. This is not a benchmark. No Android display or input takeover occurs. A timeout cannot rescue a kernel hang. Stop after any failure. A failed or interrupted diagnostic blocks another attempt in this app. If frozen, Samsung Side + Volume Down for over seven seconds forces a restart and risks losing unsaved work.

## Rebuild on x86-64 Linux

Use the complete native18-oneos-alpha3 history based at 48acb56a81c5e3fce4a6ea1280b2d1c1834689e8 with the supplied changes. Clone the native18-radv1 branch with full history and check out tag v0.20.0-radv1.8. Install JDK 21, Gradle 9.9.4, Android SDK 35, build-tools 36.0.0, erofs-utils 1.8.6, Python 3.11+ with pip, curl, unzip, dpkg-deb, patch, pkg-config, binutils, a native C/C++ toolchain, Git and Bash. Export JAVA_HOME and ANDROID_HOME and add Gradle and Java to PATH. From the project root run the following in a fresh checkout. The raw input is the unchanged [published image](https://github.com/Floppa-is-cool/OneLinux-FE/releases/download/v0.20.0-alpha3/OneLinux-FE-0.20-arm64.raw).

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
bash radio/build out/radio-packages ../../upstream
python3 -B gpu/stage.py
bash make-stage ../../upstream
python3 generate.py ../../upstream "$image"
(cd app-linux && gradle --no-daemon --max-workers=4 -Pkotlin.incremental=false :app:assembleDebug)
bash radv/verify "$image" ../../upstream
```

The stage extends Alpha 3 with a verified driver payload and desktop selection. The release image is reused. The full image rebuild remains documented in rebuild/HANDOFF.md and needs the RADV preparation environment as well. The driver build generates assets excluded from Git. Always run the RADV build before Gradle. APK output is app-linux/app/build/outputs/apk/debug/app-debug.apk. Local debug keys and hashes can differ. The image must match exactly.

## Radio build and tests

The radio build checks the Ubuntu Noble ARM64 archives in radio/packages.lock by SHA-256, extracts the programs and libraries without running package scripts, then packs them with their copyright files and notices. Use a Debian or Ubuntu build host with common license texts, GNU tar and dpkg-deb. The H4 relay comes from the same pinned OneOS checkout used by the switcher. Radio-sources.tar in the release contains the corresponding Ubuntu source files pinned in radio/sources.lock. To verify that archive after extraction, run the following from native18 with the extracted directory in RADIO_SOURCES.

~~~sh
awk '{n=split($2,p,"/"); print $1 "  " p[n]}' radio/sources.lock | (cd "$RADIO_SOURCES" && sha256sum -c -)
python3 -B radio/test.py
bash radio/host-test
# ROOT is the extracted 0.20 image. Install qemu-user, python3-gi,
# gir1.2-gtk-3.0, xauth, x11-utils and dbus-daemon for these checks.
bash radio/arm-test
bash radio/control
~~~

The Android side detects interfaces and reports availability without importing Android keys, saved profiles or pairing records. A root service with a reduced capability set accepts only fixed operations from UID 12000 through a private socket. It starts wpa_supplicant or BlueZ on request. With no active Android network the Wi-Fi path also checks airplane mode, Wi-Fi state, always-on VPN and Private DNS policy. The existing active-network handoff requires validated Wi-Fi and excludes VPN and active Private DNS.

The Linux DHCP client adds a temporary IPv4 address with noprefixroute and routes in table 10520 for an otherwise unaddressed interface. It adds a UID 12000 rule at priority 31990 after ordinary Android rules. Normal shutdown removes its changes and restores the session resolver. Android and Linux share the kernel network namespace. The address and routes are kernel state, so an abrupt interruption can leave changes behind. There is no global default route replacement. A successful DHCP negotiation alone cannot guarantee internet access.

Bluetooth needs a single available kernel hci0 or a compatible idle Samsung SCSC H4 device with HCI UART and an already configured address. A private D-Bus instance carries the BlueZ requests. The launcher leaves the Samsung libraries, firmware and Android pairing database in place. The tests simulate device discovery and actions. They do not prove that the Samsung transport is available on this firmware.

## Provenance and synchronization

* [JimVulkan RADV 2.0.0 source](https://github.com/JimVulkan/radv-xclipse/tree/27c7d7cb80bbba45b195c83b0cf7065bb415f9f7) and [ARM64 glibc ZIP](https://github.com/JimVulkan/radv-xclipse/releases/download/v2.0.0/radv-xclipse-glibc-27.0.0-devel-27c7d7c.zip). ZIP SHA-256 `920c09dd89168ee51ca81251fc7ee86abac3b2732d957369d01b9b73135e2ff6`. Unmodified library SHA-256 `778d2f1ee8e2113e554b8fb8e4105563f3d587385ddcbd64cc1d7d03ca24af5b`. The two packaged copies serve the optional diagnostic and the experimental desktop. The private ICD JSON points at /tmp/radv. Both include NOTICE.txt, README.txt and metadata. No system installer runs.
* [1.6 fallback](https://github.com/Floppa-is-cool/OneLinux-FE/blob/6ba8d1761dde67796ea92d0e4e3dc592e14086cf/native18/stage/linux/radv.payload) SHA-256 `148e75d65b8e17cac049f9ad89a7840d5d0c69688e21f90ff593d05cb9ea6277` is tracked in Git. Its [1.9.5 source](https://github.com/JimVulkan/radv-xclipse/tree/1fb017bd6fd0509b82f08463b89b53d05409b35f) corresponds to glibc ZIP SHA-256 `457b19ef3d26a7a8593b798697df6acec7fbaff5039cd6aff9f91c4801f8fef7`. The release audit compares each member. Only the driver, ICD JSON and meta.json differ between the archives.
* The published Noble image already contains Mesa 25.2.8 Zink and Vulkan loader 1.3.275. Package pins are in base-arm64.lock. Their licenses remain in the image. No global ICD, vendor library or Android Vulkan setting is changed.
* The private X11 libraries use Mesa 26.1.0 source SHA-256 `a5095e6dc2986c78f0cef4c5555dc803e93b6bfe5670e991f9e8bd49395bae19` from the [pinned Noble kit](https://github.com/Floppa-is-cool/RadeonSI-x540-Linux/tree/47a069c1e9fff779f13ed8064c0bee15f478f47e/exp1.1/noble-kit). Its Debian and Ubuntu package locks, cross-file and Python pins supply the toolchain. The build applies only [the XImage patch](x11/zink-ximage.patch). Mesa-X11.txt includes license and attribution information. The APK includes hashes in assets/radv/out/SHA256SUMS. The image's libgbm and Vulkan loader stay in use.
* The private EGL loader selects its XImage interface internally through ForceSoftware. Zink still selects the Vulkan GPU. LIBGL_ALWAYS_SOFTWARE stays unset during real Zink sessions. The build contains neither llvmpipe nor softpipe, and each live gate also checks the hardware renderer string. The tablet user session alone receives the private library path following the offscreen gates. Other renderer choices keep their previous setup.
* Adapted [MIT probes](https://github.com/AlejandroFloresArroyo/radv-xclipse-540/tree/25cb753936cc7fbe01714ac76b88cb6ebab19d6d/tests) and [MIT live EGL test](https://github.com/Floppa-is-cool/RadeonSI-x540-Linux/blob/47a069c1e9fff779f13ed8064c0bee15f478f47e/desktop/live.c). See src/LICENSE, src/live.NOTICE, the project credits and image notices. The RadeonSI research stays intact.
* [Issue 51](https://github.com/JimVulkan/radv-xclipse/issues/51) reports a software WSI dummy object incorrectly batched with DRM timeline objects. A shortcut based on the number of advertised types skips actual object type checks. A zero handle can produce ENOENT and VK_ERROR_UNKNOWN. Both pinned vk_sync.c files are byte-identical with all three shortcuts present. mixed-sync.patch removes them for an independent source build. It dry-runs against src/vulkan/runtime/vk_sync.c SHA-256 `5c076d8ee3d02cf961c88f0313ec950d92fdd37699980ef0de8af59f6f8a6aab`. **This patch is not in the APK.** The diagnostic does not force software Vulkan WSI. The Zink XImage path avoids a Vulkan window swapchain for these X11 draws. Direct Vulkan applications may still use the affected path. No mixed-object workload or game was tested.

## Host controls

From native18 with the prepared environment and qemu-aarch64, run `bash radv/tests/compare`. It loads both real ARM64 drivers against the image userspace, checks instance creation and verifies the no-device stop without SGPU. It compares all five private GL libraries and all four probes byte for byte. Run `bash radv/tests/discovery` to exercise the 2.0.0 ICD with a disposable SGPU metadata fixture. No fake node or software Vulkan control is packaged.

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
