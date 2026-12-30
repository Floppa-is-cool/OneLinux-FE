# OneLinux-FE 0.20 RADV 1.4 desktop verification

Source fbad9eb7ffee50e50c3850226a92aa697b8d3319. Full controller for SM-X520 Wi-Fi. The paired 0.20 runtime is unchanged.

## Tablet evidence from 1.3

The supplied log reports SGPU at 226:128, RADV ARIEL, queue family 1, successful logical device creation, empty submissions and compute. Both triangles had zero incorrect pixels out of 65,536. The live EGL renderer was Zink on RADV. The shared frame sequence check stopped startup before Gala and the user saw a black screen. The separate persistent home at /run/fe-home had already passed its write check.

## Host results for 1.4

The presentation test runs the image’s ARM64 Mesa, Xvfb and X4FB producer via QEMU user mode with software Vulkan. It uses a disposable live test copy that accepts only software Zink. The production probes continue to reject software. With Kopper disabled, even a correct GL back buffer left the X11 and X4FB pixels black. The original 1.3 probe also reproduced the sequence failure. With Kopper enabled, the old one-shot image could still be black. Reading fresh images and waiting for the matching published pixels passed all 120 swaps. The static grid and direct GLX shader test passed. This checks transport to the shared buffer and does not measure Samsung screen output or FPS.

The main 1.4 APK uses the same glibc v1.9.5 ICD as 1.3. The mixed-sync patch from issue 51 is absent and the risk of a freeze remains. The guest_start.sh diff is a session label change. The selector, GPU payload and GLX checker change for presentation. The OneOS switch, SELinux transition, Android return and home handling are unchanged.

No physical SM-X520 was attached for 1.4. Hardware presentation, Gala and Pantheon startup, touch, rotation, audio, Wi-Fi, Bluetooth, thermals, responsiveness, frame times, persistence across reboot and Android recovery remain unverified.

## Logs

The first offscreen CPU triangle control reached its five-second fence timeout during concurrent host compilation and presentation testing. The rerun below uses the same timeout. Expected failures include the missing render node, rejected CPU devices and the deliberately disabled Kopper control.

~~~text
PASS reproduced exit 4 with earlier stage2_compute
PASS both Vulkan probes reject ARIEL with a different revision, CPU type or other driver
OE_GPU AMD Radeon Graphics (RADV ARIEL) device=0x02300100 vendor=0x144d type=1 driver=radv id=3 Mesa 27.0.0-devel-lto (git-1fb017bd6f)
OE_GPU step=device compute queue family=1 flags=0x2
MOCK vkCreateDevice queue=1
MOCK vkCreateDevice queue=0
MOCK vkCreateDevice queue=0
PASS SM-X520 identity reached mocked device creation, dedicated and shared queue selection, Zink label checks
PASS old layout reproduced -3 before device open, drmGetDevices2=0
PASS new layout drmGetDevices2=1, actual ICD reached DRM_IOCTL_VERSION on dummy fd (ENOTTY expected)
PASS display driver rejected
triangle: vkWaitForFences -> 2 (TIMEOUT: GPU did not finish in 5 s)
Resolved out/stage2_compute
Resolved out/stage3_graphics
Resolved out/stage4_zink
Resolved out/live
Resolved out/libvulkan_radeon.so
Resolved /tmp/root/usr/lib/aarch64-linux-gnu/dri/zink_dri.so
Resolved /tmp/root/usr/lib/aarch64-linux-gnu/libgallium-25.2.8-0ubuntu0.24.04.5.so
FAIL no physical device (-3)
OE_GPU llvmpipe (LLVM 20.1.2, 128 bits) device=0x00000000 vendor=0x10005 type=4 driver=llvmpipe id=13 Mesa 25.2.8-0ubuntu0.24.04.5 (LLVM 20.1.2)
FAIL expected hardware RADV on Xclipse 540
OE_GPU step=compute compute queue family=0 flags=0xf
vkCreateDevice: ok
buffer: 256 bytes, memory type 0 (flags 0xf)
compute pipeline: compiled
compute dispatch: vkWaitForFences -> 0 (ok)
readback: 64/64 correct (first values: 64 67 70 ... last 253)
PASS compute
step=triangle graphics queue family=0
graphics pipeline: compiled
triangle: vkWaitForFences -> 0 (ok)
pixels: orange 18432, blue 47104, other 0 (a correct triangle covers about 28%)
center(128,160) = 255,128,0,255   corner(4,4) = 0,0,255,255
wrote stage3.ppm
OE_GPU wrong positions or colors 0/65536
PASS triangle
EGL 1.5 vendor=Mesa Project
GL_RENDERER = zink Vulkan 1.4(llvmpipe (LLVM 20.1.2, 128 bits) (MESA_LLVMPIPE))
GL_VERSION  = OpenGL ES 3.2 Mesa 25.2.8-0ubuntu0.24.04.5
FAIL expected Zink on hardware RADV
EGL 1.5 vendor=Mesa Project
GL_RENDERER = zink Vulkan 1.4(llvmpipe (LLVM 20.1.2, 128 bits) (MESA_LLVMPIPE))
GL_VERSION  = OpenGL ES 3.2 Mesa 25.2.8-0ubuntu0.24.04.5
pixels: orange 18432, blue 47104, other 0 (a correct triangle covers about 28%)
wrote stage4.ppm
OE_GPU wrong positions or colors 0/65536
PASS zink
Host-only controls complete.
Grid mapped for 30 seconds
2304x1440 BGRA pitch=9216 seq= 2
########
########
########
########
########
########
Matching nonblack #   matching black .   different !   channel errors 0
X4FB grid mismatched tile rows 0 of 11520   ? means matching transport with wrong content
OE_GPU EGL back buffer verified
FAIL live X11 swap frame=0 split=8 X11[0]=000000 X4FB[0]=ff000000 seq=4/4/4 wait_ms=2017
PASS reproduced black swap with Kopper disabled
OE_GPU EGL zink Vulkan 1.4(llvmpipe (LLVM 20.1.2, 128 bits) (MESA_LLVMPIPE))
OE_GPU EGL back buffer verified
OE_GPU live frame=0 seq=5 wait_ms=194 pixels=4096
OE_GPU live frame=30 seq=35 wait_ms=39 pixels=4096
OE_GPU live frame=60 seq=66 wait_ms=109 pixels=4096
OE_GPU live frame=90 seq=96 wait_ms=84 pixels=4096
OE_GPU live frame=119 seq=126 wait_ms=37 pixels=4096
PASS live EGL X11 X4FB 491520 pixels
OE_RENDER zink Vulkan 1.4(llvmpipe (LLVM 20.1.2, 128 bits) (MESA_LLVMPIPE))
PASS Zink software control, direct GLX, Gala shaders and X11 pixels
Published 129 X4FB frames
Verifies
Verified using v1 scheme (JAR signing): false
Verified using v2 scheme (APK Signature Scheme v2): true
Verified using v3 scheme (APK Signature Scheme v3): false
Verified using v3.1 scheme (APK Signature Scheme v3.1): false
Verified using v4 scheme (APK Signature Scheme v4): false
Verified for SourceStamp: false
Number of signers: 1
Signer #1 certificate DN: C=US, O=Android, CN=Android Debug
Signer #1 certificate SHA-256 digest: f11f3fbc6dd2d04a1516bfc4ab16f450d7d2997114fef64cada764d3405d8a17
Signer #1 certificate SHA-1 digest: 103bb4fca470e18ef3069c1bb55402457ffd52bc
Signer #1 certificate MD5 digest: 7475198cc2a2cc69f5cd79677e495d46
Signer #1 key algorithm: RSA
Signer #1 key size (bits): 2048
Signer #1 public key SHA-256 digest: 919efa16428668e1786873391ffa4dcd366cd93cf5e78045a247d6783f2ca435
Signer #1 public key SHA-1 digest: 88ee5130f707a8c4c84a7f4d2df123ae9558def1
Signer #1 public key MD5 digest: 0427dfd6176b3984b00da813d19da725
package: name='com.oneos.linux.x520.nativeport.radv1' versionCode='32' versionName='0.20.0-radv1.4' platformBuildVersionName='15' platformBuildVersionCode='35' compileSdkVersion='35' compileSdkVersionCodename='15'
PASS APK ZIP integrity, no OS images, root helper, external image and 49 stage hashes
PASS mock desktop selection, all eight stops and software GLX rejection
PASS ARIEL, TITAN, Xclipse 540 and negative Zink labels
OE_HOME persistent fallback verified at /tmp/tmpj5a59gok/alt
OE_HOME persistent fallback verified at /tmp/tmpj5a59gok/alt
OE_HOME temporary home verified. Session files disappear on exit.
OE_HOME temporary home verified. Session files disappear on exit.
OE_HOME temporary home verified. Session files disappear on exit.
PASS home write probe, simulated persistent reuse, unmounted, permission and link checks
PASS matching desktop and diagnostic probes, selector and ICD
PASS APK, AArch64 probes, isolated ICD, environment and mocked first-error stop
PASS stage transition 201 ['guest_start.sh', 'linux/fe-desktop.py', 'linux/fe-panel.py', 'linux/fe-pantheon.sh', 'linux/fe-session.py', 'linux/render_check.py', 'linux/selector.py']
PASS stage transition 202 ['guest_start.sh', 'linux/fe-desktop.py', 'linux/fe-panel.py', 'linux/fe-pantheon.sh', 'linux/fe-session.py', 'linux/render_check.py', 'linux/selector.py']
PASS stage transition 203 ['guest_start.sh', 'linux/fe-panel.py', 'linux/fe-pantheon.sh', 'linux/fe-session.py', 'linux/render_check.py', 'linux/selector.py']
PASS stage transition 204 ['guest_start.sh', 'linux/fe-panel.py', 'linux/fe-session.py', 'linux/radv.payload', 'linux/render_check.py', 'linux/selector.py']
PASS stage transition 205 ['guest_start.sh', 'linux/radv.payload', 'linux/render_check.py', 'linux/selector.py']
PASS stage transition 206 ['guest_start.sh', 'linux/radv.payload', 'linux/render_check.py', 'linux/selector.py']
PASS injected authentication failure, retained cause, no rendering
PASS visible full-width panel, hidden helper and unmapped panel
PASS layout activity and included layout IDs
PASS layout-w600dp-h480dp activity and included layout IDs
PASS packaged DEX includes all activities, private splash component matches, preflight precedes dispatch
PASS APK home bytes and native bridge match project
PASS APK GPU code and all local stage components match manifest
PASS AArch64 PIE and shared library identities, server hash pins, stage launcher
PASS mock GPU gate accepts paired libraries, rejects mismatches, traversal and corruption, skips software
PASS APK, upstream ZIP, manifest, EROFS identity
PASS absent, unknown, missing manifest and symlink cases
PASS LEGACY-201 read-only check, integrity and mount gates, bad payload rejected, backup, interruption, resume, home and base preserved
PASS LEGACY-202 read-only check, integrity and mount gates, bad payload rejected, backup, interruption, resume, home and base preserved
PASS LEGACY-203 read-only check, integrity and mount gates, bad payload rejected, backup, interruption, resume, home and base preserved
PASS LEGACY-204 read-only check, integrity and mount gates, bad payload rejected, backup, interruption, resume, home and base preserved
PASS LEGACY-205 read-only check, integrity and mount gates, bad payload rejected, backup, interruption, resume, home and base preserved
PASS LEGACY-206 read-only check, integrity and mount gates, bad payload rejected, backup, interruption, resume, home and base preserved
PASS wrong model rejected, clean stage accepted, duplicate refused
PASS unsafe share, wrong image ID and duplicate refused. Correct system.raw accepted
PASS wrong graphics driver, changed keys and non-executable return helper refused
PASS mocked preflight, mismatched touchscreen and missing EROFS rejected, no stage edits or dispatch
PASS active mounts, loop, wrong device, path argument, link, unknown image refused. Removed only system.raw and reinstalled with persistence intact
PASS compiled APK model defaults, options round-trip, 60/90 Hz and eligibility tests
PASS pre-boot battery, temperature, lock, missing readings, cancellation, stale authorization and duplicate dispatch
PASS external desktop, SHA-256, streaming progress, short, oversized and modified images
PASS scoped cache cleanup, idempotency, symlinks, no overwrite and unrelated data preserved
6cf40c23591d0efa95961be39a6acf41081761df3f53d970bd0a41340996b995  /workspace/project/native18/app-linux/app/build/outputs/apk/debug/app-debug.apk
48a206d60e2967be6a55119450d3a674a703994d50b67a63dbae0f12e9a5720e  /workspace/OneLinux-FE-0.20-arm64.raw
~~~
