# OneLinux-FE 0.20 RADV 1.7 experimental desktop verification

Source d1be969db01e2dd88e140faaa7bca804482c6a72. Full SM-X520 controller paired with the existing 0.20 runtime.

## Package comparison

The upstream v2.0.0 tag points to 27c7d7cb80bbba45b195c83b0cf7065bb415f9f7. The downloaded glibc ZIP matches the upstream release digest. The new library is an unmodified AArch64 Linux ELF with a maximum required GLIBC symbol version of 2.29. The fallback is the byte-identical complete payload extracted from the published 1.6 APK. Both use the same path inside separate temporary sessions. The APK audit found three differing members, libvulkan_radeon.so, radeon_xclipse_icd.aarch64.json and meta.json. All Zink, EGL, GLX and GLES binaries, license files and probes matched.

The 2.0.0 source still reports chip_rev for Xclipse 540. The 1.9.5 and 2.0.0 vk_sync.c files both hash to 5c076d8ee3d02cf961c88f0313ec950d92fdd37699980ef0de8af59f6f8a6aab. The issue 51 shortcuts remain at lines 175, 245 and 380. The separate patch dry-run succeeded against the new source. Neither packaged binary contains that patch. Vulkan event fixes in the release notes do not establish that mixed waits are safe. The removed VK_EXT_external_memory_host feature is optional in the pinned Mesa 26.1 Zink source.

## Host results

ARM64 QEMU user-mode controls loaded both drivers with the paired image loader. Both reached Vulkan instance creation and stopped at device enumeration without SGPU. The new driver reached DRM_IOCTL_VERSION on a disposable dummy file after the SGPU metadata fixture was installed. No real GPU ioctl succeeded. Production probes rejected CPU Vulkan. Temporary software controls passed compute, Vulkan and Zink triangle readbacks. The initial black swap in the presentation control is deliberate. The private XImage path passed all 120 swaps, GLX pixel and pixmap checks and Gala shaders. Host timing values in the raw log have no predictive value for the tablet.

The APK signature and alignment, 53 staged hashes and pinned runtime were checked. Upgrade simulations include the published 1.6 stage, interruption, resume, home and base preservation. No new SELinux, Samsung library or Android return changes.

## Device results

The earlier SM-X520 controller 1.5 log establishes RADV 1.9.5 hardware rendering, Zink XImage, Wingpanel and dock visibility in the presenter buffer. There is no physical test of this 1.7 build here. No hardware FPS gain, text correction, stability or mixed-sync result is claimed. Follow BUILD-AND-TEST.md for same-resolution comparison, GTK text, sustained motion and recovery checks. Radios, audio, thermals, input, actual scanout and return to Android still need the tablet.

## Build-host logs

The missing-device, software rejection and intentional black-window controls include expected FAIL lines.

~~~text
148e75d65b8e17cac049f9ad89a7840d5d0c69688e21f90ff593d05cb9ea6277  stage/linux/radv.payload
af007e4c404133cb1d363b88e1934c4bd6a7c2f26cc132a10a2f9004669ab321  stage/linux/radv2.payload
Checking radv
e48b7e67923c4a0f22ccdca75c3bb8dc832333604758afaf2946ab6466d28c94  libvulkan_radeon.so
e58b97a221043e92f02336d9646e27c15d2b4e28e53aecb80fcb97ffa2b69d02  libgallium-26.1.0.so
PASS resolved private GL stack and ICD, Vulkan instance created, stopped without SGPU
Checking radv2
778d2f1ee8e2113e554b8fb8e4105563f3d587385ddcbd64cc1d7d03ca24af5b  libvulkan_radeon.so
e58b97a221043e92f02336d9646e27c15d2b4e28e53aecb80fcb97ffa2b69d02  libgallium-26.1.0.so
PASS resolved private GL stack and ICD, Vulkan instance created, stopped without SGPU
PASS identical Zink XImage, EGL, GLX, GLES and desktop probes
PASS old layout reproduced -3 before device open, drmGetDevices2=0
PASS new layout drmGetDevices2=1, actual ICD reached DRM_IOCTL_VERSION on dummy fd (ENOTTY expected)
PASS display driver rejected
PASS both Vulkan probes reject ARIEL with a different revision, CPU type or other driver
OE_GPU AMD Radeon Graphics (RADV ARIEL) device=0x02300100 vendor=0x144d type=1 driver=radv id=3 Mesa 27.0.0-devel-lto (git-1fb017bd6f)
OE_GPU step=device compute queue family=1 flags=0x2
MOCK vkCreateDevice queue=1
MOCK vkCreateDevice queue=0
MOCK vkCreateDevice queue=0
PASS SM-X520 identity reached mocked device creation, dedicated and shared queue selection, Zink label checks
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
OE_FRAME publisher target_hz=90 size=2304x1440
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
FAIL live X11 swap frame=0 split=8 X11[0]=000000 X4FB[0]=ff000000 seq=3/3/3 wait_ms=2002
PASS reproduced black swap with Kopper disabled
OE_GPU EGL zink Vulkan 1.4(llvmpipe (LLVM 20.1.2, 128 bits) (MESA_LLVMPIPE))
OE_GPU EGL back buffer verified
OE_GPU Zink XImage 64x64 stride=256 format=PIPE_FORMAT_B8G8R8X8_UNORM
OE_GPU live frame=0 seq=4 wait_ms=34 pixels=4096
OE_GPU live frame=30 seq=35 wait_ms=18 pixels=4096
OE_GPU live frame=60 seq=65 wait_ms=20 pixels=4096
OE_GPU live frame=90 seq=96 wait_ms=23 pixels=4096
OE_FRAME changed_fps=40.61 scan_ms=6.87 saving=0
OE_GPU live frame=119 seq=128 wait_ms=22 pixels=4096
PASS live EGL X11 X4FB 491520 pixels
OE_GPU Zink XImage 257x113 stride=1028 format=PIPE_FORMAT_B8G8R8A8_UNORM
PASS GLX swap 257x113 all pixels
PASS texture from X pixmap 257x113 update=0
PASS texture from X pixmap 257x113 update=1
PASS GLX swap 2304x1440 all pixels
OE_GPU Zink XImage 32x32 stride=128 format=PIPE_FORMAT_B8G8R8A8_UNORM
OE_RENDER zink Vulkan 1.4(llvmpipe (LLVM 20.1.2, 128 bits) (MESA_LLVMPIPE))
PASS Zink software control, direct GLX, Gala shaders and X11 pixels
Published 136 X4FB frames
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
package: name='com.oneos.linux.x520.nativeport.radv1' versionCode='35' versionName='0.20.0-radv1.7' platformBuildVersionName='15' platformBuildVersionCode='35' compileSdkVersion='35' compileSdkVersionCodename='15'
PASS APK ZIP integrity, no OS images, root helper, external image and 53 stage hashes
PASS mock desktop selection, all eight stops and software GLX rejection
PASS ARIEL, TITAN, Xclipse 540 and negative Zink labels
PASS XImage transfer evidence required
OE_HOME persistent fallback verified at /tmp/tmpcisx1qb_/alt
OE_HOME persistent fallback verified at /tmp/tmpcisx1qb_/alt
OE_HOME temporary home verified. Session files disappear on exit.
OE_HOME temporary home verified. Session files disappear on exit.
OE_HOME temporary home verified. Session files disappear on exit.
PASS home write probe, simulated persistent reuse, unmounted, permission and link checks
PASS keyboard eligibility, evdev mapping, duplicate/repeat, power/volume exclusion, resync and release
PASS mocked Wi-Fi resolver handoff, IPv4/IPv6, private DNS and VPN exclusions, malformed inputs
PASS selected rate forwarded to Xvfb, publisher and presenter, filtered session summary
PASS temporary Gala animation default compiled against image schemas with memory backend
PASS 1.6 fallback hash, identical Zink, EGL, GLX, GLES, notices and probes
PASS both desktop selections choose the expected isolated payload
PASS matching desktop and diagnostic probes, selector and ICD
PASS APK, AArch64 probes, isolated ICD, environment and mocked first-error stop
PASS stage transition 201 ['guest_start.sh', 'linux/fe-desktop.py', 'linux/fe-panel.py', 'linux/fe-pantheon.sh', 'linux/fe-session.py', 'linux/render_check.py', 'linux/selector.py', 'linux/session-inner.sh']
PASS stage transition 202 ['guest_start.sh', 'linux/fe-desktop.py', 'linux/fe-panel.py', 'linux/fe-pantheon.sh', 'linux/fe-session.py', 'linux/render_check.py', 'linux/selector.py', 'linux/session-inner.sh']
PASS stage transition 203 ['guest_start.sh', 'linux/fe-desktop.py', 'linux/fe-panel.py', 'linux/fe-pantheon.sh', 'linux/fe-session.py', 'linux/render_check.py', 'linux/selector.py', 'linux/session-inner.sh']
PASS stage transition 204 ['guest_start.sh', 'linux/fe-desktop.py', 'linux/fe-panel.py', 'linux/fe-session.py', 'linux/radv.payload', 'linux/render_check.py', 'linux/selector.py', 'linux/session-inner.sh']
PASS stage transition 205 ['guest_start.sh', 'linux/fe-desktop.py', 'linux/fe-panel.py', 'linux/fe-session.py', 'linux/radv.payload', 'linux/render_check.py', 'linux/selector.py', 'linux/session-inner.sh']
PASS stage transition 206 ['guest_start.sh', 'linux/fe-desktop.py', 'linux/fe-panel.py', 'linux/fe-session.py', 'linux/radv.payload', 'linux/render_check.py', 'linux/selector.py', 'linux/session-inner.sh']
PASS stage transition 207 ['guest_start.sh', 'linux/fe-desktop.py', 'linux/fe-panel.py', 'linux/fe-session.py', 'linux/radv.payload', 'linux/selector.py', 'linux/session-inner.sh']
PASS stage transition 208 ['guest_start.sh', 'linux/fe-desktop.py', 'linux/fe-panel.py', 'linux/fe-session.py', 'linux/session-inner.sh']
PASS stage transition 209 ['guest_start.sh']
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
PASS LEGACY-207 read-only check, integrity and mount gates, bad payload rejected, backup, interruption, resume, home and base preserved
PASS LEGACY-208 read-only check, integrity and mount gates, bad payload rejected, backup, interruption, resume, home and base preserved
PASS LEGACY-209 read-only check, integrity and mount gates, bad payload rejected, backup, interruption, resume, home and base preserved
PASS wrong model rejected, clean stage accepted, duplicate refused
PASS unsafe share, wrong image ID and duplicate refused. Correct system.raw accepted
PASS wrong graphics driver, changed keys and non-executable return helper refused
PASS mocked preflight, mismatched touchscreen and missing EROFS rejected, no stage edits or dispatch
PASS active mounts, loop, wrong device, path argument, link, unknown image refused. Removed only system.raw and reinstalled with persistence intact
PASS compiled APK model defaults, options round-trip, 60/90 Hz and eligibility tests
PASS pre-boot battery, temperature, lock, missing readings, cancellation, stale authorization and duplicate dispatch
PASS external desktop, SHA-256, streaming progress, short, oversized and modified images
PASS scoped cache cleanup, idempotency, symlinks, no overwrite and unrelated data preserved
d723473053abe1ae220a68241607522f5f03942a0286cdd8ce5a19a10bee40e7  /workspace/project/native18/app-linux/app/build/outputs/apk/debug/app-debug.apk
48a206d60e2967be6a55119450d3a674a703994d50b67a63dbae0f12e9a5720e  /workspace/OneLinux-FE-0.20-arm64.raw
~~~
