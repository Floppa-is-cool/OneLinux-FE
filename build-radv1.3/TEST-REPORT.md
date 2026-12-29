# RADV 1.3 desktop verification

Source 0a919d29a31a679f5fe1bf5d99abac17df42f9d2. The supplied SM-X520 1.2 log reached physical-device enumeration on renderD128 and confirmed that the alternate ext4 home accepted writes. Exit 4 came from the identity check before any vkCreateDevice call. The printed device ID 2300100 was hexadecimal.

On the build host, a QEMU user-mode ARM64 fixture supplied the recorded device name and revision and synthetic driver and queue properties to the actual probes. It reproduced exit 4 in 1.2. Both 1.3 probes reached a mock that exits on entry to vkCreateDevice. Incorrect revisions, CPU devices and an unrelated Vulkan driver were rejected. These tests do not create a real Vulkan device. The mock, software-control binaries and QEMU are excluded from the APK.

The independent software controls returned 64/64 expected compute words. Vulkan and Zink triangles each matched all 65,536 pixels. The shipped probes rejected the software Vulkan and Zink devices. Both APK paths have matching binaries. The image, stock v1.9.5 ICD, home handling, SELinux behavior, switch and return scripts are unchanged. The reported mixed synchronization issue remains unpatched.

No tablet was connected for 1.3. Physical device creation, hardware rendering, presentation, desktop startup, frame time, input, audio, connectivity, thermals, home persistence across reboots and successful Android return remain unverified.

## Host regression and packaging logs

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
package: name='com.oneos.linux.x520.nativeport.radv1' versionCode='31' versionName='0.20.0-radv1.3' platformBuildVersionName='15' platformBuildVersionCode='35' compileSdkVersion='35' compileSdkVersionCodename='15'
PASS APK ZIP integrity, no OS images, root helper, external image and 49 stage hashes
PASS mock desktop selection, all eight stops and software GLX rejection
PASS ARIEL, TITAN, Xclipse 540 and negative Zink labels
OE_HOME persistent fallback verified at <test-directory>/alt
OE_HOME persistent fallback verified at <test-directory>/alt
OE_HOME temporary home verified. Session files disappear on exit.
OE_HOME temporary home verified. Session files disappear on exit.
OE_HOME temporary home verified. Session files disappear on exit.
PASS home write probe, simulated persistent reuse, unmounted, permission and link checks
PASS matching desktop and diagnostic probes, selector and ICD
PASS APK, AArch64 probes, isolated ICD, environment and mocked first-error stop
PASS stage transition 201 ['guest_start.sh', 'linux/fe-desktop.py', 'linux/fe-panel.py', 'linux/fe-pantheon.sh', 'linux/fe-session.py', 'linux/selector.py']
PASS stage transition 202 ['guest_start.sh', 'linux/fe-desktop.py', 'linux/fe-panel.py', 'linux/fe-pantheon.sh', 'linux/fe-session.py', 'linux/selector.py']
PASS stage transition 203 ['guest_start.sh', 'linux/fe-panel.py', 'linux/fe-pantheon.sh', 'linux/fe-session.py', 'linux/selector.py']
PASS stage transition 204 ['guest_start.sh', 'linux/fe-panel.py', 'linux/fe-session.py', 'linux/radv.payload', 'linux/selector.py']
PASS stage transition 205 ['guest_start.sh', 'linux/radv.payload', 'linux/selector.py']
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
PASS wrong model rejected, clean stage accepted, duplicate refused
PASS unsafe share, wrong image ID and duplicate refused. Correct system.raw accepted
PASS wrong graphics driver, changed keys and non-executable return helper refused
PASS mocked preflight, mismatched touchscreen and missing EROFS rejected, no stage edits or dispatch
PASS active mounts, loop, wrong device, path argument, link, unknown image refused. Removed only system.raw and reinstalled with persistence intact
PASS compiled APK model defaults, options round-trip, 60/90 Hz and eligibility tests
PASS pre-boot battery, temperature, lock, missing readings, cancellation, stale authorization and duplicate dispatch
PASS external desktop, SHA-256, streaming progress, short, oversized and modified images
PASS scoped cache cleanup, idempotency, symlinks, no overwrite and unrelated data preserved
f0ea92885ceabb518106c0470e60c99f6c1ce3c97ada6b8b93598898cbc2eedf  OneLinux-FE-0.20-radv1.3.apk
48a206d60e2967be6a55119450d3a674a703994d50b67a63dbae0f12e9a5720e  OneLinux-FE-0.20-arm64.raw
~~~
