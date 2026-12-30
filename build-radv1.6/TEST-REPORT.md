# OneLinux-FE 0.20 RADV 1.6 desktop verification

Source 6ba8d1761dde67796ea92d0e4e3dc592e14086cf. Full SM-X520 controller paired with the existing 0.20 runtime.

## SM-X520 evidence from 1.5

The supplied log identifies SGPU at 226:128, RADV ARIEL and hardware Zink. Device, synchronization and compute passed, as did both offscreen triangles, 120 live 64×64 swaps, GLX and the panel color test. It reported 2304×1440 with stride 9216, Wingpanel and dock mapping, and the persistent fallback home. The user reported lag and missing connectivity, keyboard and sound. No timed desktop workload was supplied. The live gate checks pixel correctness and cannot measure desktop FPS.

## Build-host results for 1.6

The final APK passed signature, alignment, all 52 staged hashes and pairing checks. Simulated upgrades include RADV 1.5, interrupted writes, resume and preserving the installed image and home. The RADV and Zink payload is byte-identical to 1.5. Neither the OneOS switcher nor Android return was replaced. The staged guest startup changed to launch new session services and use the selected rate.

The ARM64 NEON publisher ran under QEMU user mode with the image's Xvfb. Both requested rates passed synthetic boundary and alpha checks. Software Vulkan was restricted to host controls. The original black swap is a deliberate negative control. The private Mesa XImage stack then passed all 120 swaps, the two pixmap imports, odd-width and full-resolution GLX readbacks and the Gala shader check. Timing lines in these logs are from emulation and carry no tablet performance evidence.

The first WirePlumber configuration exited on this host because it tried to monitor a missing logind seat. That APK was superseded. The final session-only configuration omits the BlueZ monitor. The ARM64 playback control verified an exact 480-frame stereo sample sequence in the private FIFO. The host did not execute Android AudioTrack. The floating keyboard typed into a disposable GTK field on a private ARM64 Xvfb instance, including Shift and Backspace. The physical keyboard and networking checks use synthetic events and a simulated resolver mount.

## Hardware tests outstanding

No tablet was attached for 1.6. Test the actual panel mode and frame intervals during continuous motion, heat, touch and pen, on-screen and external typing, wireless link retention, DNS, a web page, Bluetooth and sound, persistence, Android recovery and SELinux restoration. Compare 60 and 90 Hz using identical 2304×1440 workloads. Rotation stays fixed landscape. Linux cannot reconnect the radios if One UI drops them. Private DNS and VPN configurations do not share resolvers. The stock ICD lacks the separate issue 51 synchronization patch and can hang the tablet.

## Host logs

~~~text
PASS wrong XWD stride rejected before opening output
PASS ARM64 60 Hz request, alpha-only changes ignored, dirty lanes, row boundary and last pixel
PASS ARM64 90 Hz request, alpha-only changes ignored, dirty lanes, row boundary and last pixel
PASS ARM64 PipeWire created fe_output from staged config with an existing private FIFO
PASS ARM64 pactl listing via pipewire-pulse contains fe_output
PASS ARM64 pacat through WirePlumber and PipeWire to FIFO, exact 480-frame stereo sample sequence
PASS floating GTK keyboard on private ARM64 Xvfb, focus, Shift, Space, Backspace, text and close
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
FAIL live X11 swap frame=0 split=8 X11[0]=000000 X4FB[0]=ff000000 seq=3/3/3 wait_ms=2000
PASS reproduced black swap with Kopper disabled
OE_GPU EGL zink Vulkan 1.4(llvmpipe (LLVM 20.1.2, 128 bits) (MESA_LLVMPIPE))
OE_GPU EGL back buffer verified
OE_GPU Zink XImage 64x64 stride=256 format=PIPE_FORMAT_B8G8R8X8_UNORM
OE_GPU live frame=0 seq=4 wait_ms=21 pixels=4096
OE_GPU live frame=30 seq=35 wait_ms=11 pixels=4096
OE_GPU live frame=60 seq=66 wait_ms=22 pixels=4096
OE_GPU live frame=90 seq=96 wait_ms=12 pixels=4096
OE_FRAME changed_fps=37.76 scan_ms=8.28 saving=0
OE_GPU live frame=119 seq=128 wait_ms=20 pixels=4096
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
47a325137d21c8ba6c75ce2157c38b432d1b84e5bdf0ee405d68238e1c1595bd  stage/linux/fe-audio.dex
4339a774eb5dec4654527ab7327f868416ef183855ba4b779f17aef39139cc11  stage/linux/fe-frames
148e75d65b8e17cac049f9ad89a7840d5d0c69688e21f90ff593d05cb9ea6277  stage/linux/radv.payload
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
package: name='com.oneos.linux.x520.nativeport.radv1' versionCode='34' versionName='0.20.0-radv1.6' platformBuildVersionName='15' platformBuildVersionCode='35' compileSdkVersion='35' compileSdkVersionCodename='15'
PASS APK ZIP integrity, no OS images, root helper, external image and 52 stage hashes
PASS mock desktop selection, all eight stops and software GLX rejection
PASS ARIEL, TITAN, Xclipse 540 and negative Zink labels
PASS XImage transfer evidence required
OE_HOME persistent fallback verified at /tmp/tmprc_54tbz/alt
OE_HOME persistent fallback verified at /tmp/tmprc_54tbz/alt
OE_HOME temporary home verified. Session files disappear on exit.
OE_HOME temporary home verified. Session files disappear on exit.
OE_HOME temporary home verified. Session files disappear on exit.
PASS home write probe, simulated persistent reuse, unmounted, permission and link checks
PASS keyboard eligibility, evdev mapping, duplicate/repeat, power/volume exclusion, resync and release
PASS mocked Wi-Fi resolver handoff, IPv4/IPv6, private DNS and VPN exclusions, malformed inputs
PASS selected rate forwarded to Xvfb, publisher and presenter, filtered session summary
PASS temporary Gala animation default compiled against image schemas with memory backend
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
PASS wrong model rejected, clean stage accepted, duplicate refused
PASS unsafe share, wrong image ID and duplicate refused. Correct system.raw accepted
PASS wrong graphics driver, changed keys and non-executable return helper refused
PASS mocked preflight, mismatched touchscreen and missing EROFS rejected, no stage edits or dispatch
PASS active mounts, loop, wrong device, path argument, link, unknown image refused. Removed only system.raw and reinstalled with persistence intact
PASS compiled APK model defaults, options round-trip, 60/90 Hz and eligibility tests
PASS pre-boot battery, temperature, lock, missing readings, cancellation, stale authorization and duplicate dispatch
PASS external desktop, SHA-256, streaming progress, short, oversized and modified images
PASS scoped cache cleanup, idempotency, symlinks, no overwrite and unrelated data preserved
ff9e82a43e25d4f5732204bf94bce4afe98f56ca170a848d481e10756169b20d  /workspace/project/native18/app-linux/app/build/outputs/apk/debug/app-debug.apk
48a206d60e2967be6a55119450d3a674a703994d50b67a63dbae0f12e9a5720e  /workspace/OneLinux-FE-0.20-arm64.raw
~~~
