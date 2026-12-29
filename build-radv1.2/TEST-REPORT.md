# RADV 1.2 desktop verification

Source 414791c818ad752efb022fd245e30c2a3bedd1bd. No physical tablet was connected. The 1.1 user report showed a successful SGPU eligibility check followed by Vulkan enumeration error −3. A host test used QEMU user mode with the unchanged ARM64 ICD and a dummy render file reporting character device 226:128. With the old metadata, the driver got ENOENT on device/subsystem and never opened renderD128. With the new metadata, libdrm found one device and RADV opened it. The dummy fd cannot respond to DRM_IOCTL_VERSION, so the fixture ends at ENOTTY and cannot establish successful vkCreateDevice. No ioctl response was simulated.

The signed APK contains the new metadata staging code in both paths. The old stage manifest matches the 1.1 APK. The graphics payload, OneOS switch, Android return, guest preparation and presenter remain unchanged. Upgrade and home tests used mock filesystems. The alternate home needs an actual Android write and subsequent reboot verification. No hardware FPS, thermals, desktop, input, connectivity or safe return claims. Stock 1.9.5 remains susceptible to the reported mixed synchronization issue.

## Build-host checks

~~~text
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
package: name='com.oneos.linux.x520.nativeport.radv1' versionCode='30' versionName='0.20.0-radv1.2' platformBuildVersionName='15' platformBuildVersionCode='35' compileSdkVersion='35' compileSdkVersionCodename='15'
PASS APK ZIP integrity, no OS images, root helper, external image and 49 stage hashes
PASS mock desktop selection, all eight stops and software GLX rejection
OE_HOME persistent fallback verified at <test-directory>/alt
OE_HOME persistent fallback verified at <test-directory>/alt
OE_HOME temporary home verified. Session files disappear on exit.
OE_HOME temporary home verified. Session files disappear on exit.
OE_HOME temporary home verified. Session files disappear on exit.
PASS home write probe, simulated persistent reuse, unmounted, permission and link checks
PASS APK, AArch64 probes, isolated ICD, environment and mocked first-error stop
PASS stage transition 201 ['guest_start.sh', 'linux/fe-desktop.py', 'linux/fe-panel.py', 'linux/fe-pantheon.sh', 'linux/fe-session.py', 'linux/selector.py']
PASS stage transition 202 ['guest_start.sh', 'linux/fe-desktop.py', 'linux/fe-panel.py', 'linux/fe-pantheon.sh', 'linux/fe-session.py', 'linux/selector.py']
PASS stage transition 203 ['guest_start.sh', 'linux/fe-panel.py', 'linux/fe-pantheon.sh', 'linux/fe-session.py', 'linux/selector.py']
PASS stage transition 204 ['guest_start.sh', 'linux/fe-panel.py', 'linux/fe-session.py', 'linux/selector.py']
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
PASS wrong model rejected, clean stage accepted, duplicate refused
PASS unsafe share, wrong image ID and duplicate refused. Correct system.raw accepted
PASS wrong graphics driver, changed keys and non-executable return helper refused
PASS mocked preflight, mismatched touchscreen and missing EROFS rejected, no stage edits or dispatch
PASS active mounts, loop, wrong device, path argument, link, unknown image refused. Removed only system.raw and reinstalled with persistence intact
PASS compiled APK model defaults, options round-trip, 60/90 Hz and eligibility tests
PASS pre-boot battery, temperature, lock, missing readings, cancellation, stale authorization and duplicate dispatch
PASS external desktop, SHA-256, streaming progress, short, oversized and modified images
PASS scoped cache cleanup, idempotency, symlinks, no overwrite and unrelated data preserved
2929eec06c2a3d25baedbf3542600eed59b5b2715fa1ed0e37359ac83d4c7d40  OneLinux-FE-0.20-radv1.2.apk
48a206d60e2967be6a55119450d3a674a703994d50b67a63dbae0f12e9a5720e  OneLinux-FE-0.20-arm64.raw
~~~
