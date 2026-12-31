# OneLinux-FE 0.20 RADV 1.8 experimental desktop verification

Source 411f5e458561f66909f812675978893d55e710f3. Full SM-X520 controller paired with the existing 0.20 runtime.

## Radio checks

All 11 ARM64 packages were pinned by SHA-256. The Ubuntu Noble archive signatures and index hashes were checked. The corresponding 31 files in Radio-sources.tar matched radio/sources.lock. A second payload build matched the staged payload byte for byte. The radio tests loaded the ARM64 binaries using the paired glibc under QEMU user mode and checked the static DHCP client applet. The actual desktop uses the tablet kernel directly.

Host GTK ran on a private ARM64 Xvfb. Simulated responses exercised network selection, password masking, disconnect, unavailable controls and Bluetooth discovery, pairing and connection requests. GIO registered the agent object locally. The BlueZ requests used mock replies. A separate disposable D-Bus instance accepted a ListNames request using a temporary path and the host test account. Unit tests exercised the lease hook, malformed inputs, ownership checks, failure rollback, address renewal and restoration of session DNS with simulated network commands. No host routing or radio was changed. The OE_NET connection lines in the unit test log are simulated.

## Package and upgrade

The APK passed signature, alignment, image pairing, 54 staged hash and GPU payload checks. The simulated 1.7 upgrade (LEGACY-210) covered interruption, resume, home and base preservation. No change to OneOS SELinux policy, Android return mechanism or Samsung vendor libraries. The guest launcher starts the new radio service and requests cleanup on exit.

## Hardware still required

No SM-X520 was attached. No actual radio ownership, association, DHCP exchange, internet, Bluetooth transport, pairing, input or audio was demonstrated. Neither device performance nor Android recovery has been measured on this build. Linux Bluetooth audio profiles and hot-plug keyboard support are excluded. Both RADV builds retain the known mixed synchronization risk. Follow BUILD-AND-TEST.md for testing and recovery.

## Host logs

~~~text
230c2ea1ce54fe90dd05e378eccbaaf3c951b5576d312f0be7a47f0f1883b7f8  stage/linux/radio.payload
PASS simulated host interface selection, active owners, policy exclusions, blocked and ambiguous Bluetooth
PASS AArch64 dependency resolution btattach
PASS AArch64 dependency resolution bluetoothd
PASS AArch64 dependency resolution ip
PASS AArch64 dependency resolution wpa_supplicant
wpa_supplicant v2.10
Copyright (c) 2003-2022, Jouni Malinen <j@w1.fi> and contributors
5.72
ip utility, iproute2-6.1.0, libbpf 1
udhcpc
test_android_owned_or_unavailable (__main__.TestRadio.test_android_owned_or_unavailable) ... ok
test_bad_lease (__main__.TestRadio.test_bad_lease) ... ok
test_bluez_startup_failure (__main__.TestRadio.test_bluez_startup_failure) ... ok
test_dhcp_renew_and_disconnect (__main__.TestRadio.test_dhcp_renew_and_disconnect) ... OE_NET Wi-Fi associated, DHCP configured
OE_NET Wi-Fi associated, DHCP configured
ok
test_existing_address_or_rule (__main__.TestRadio.test_existing_address_or_rule) ... ok
test_join_validation_and_scan (__main__.TestRadio.test_join_validation_and_scan) ... ok
test_lease_hook (__main__.TestRadio.test_lease_hook) ... ok
test_partial_failure_rolls_back (__main__.TestRadio.test_partial_failure_rolls_back) ... ok

----------------------------------------------------------------------
Ran 8 tests in 0.021s

OK
PASS GTK wireless window, test network selection, hidden password and disconnect
PASS missing interface state
PASS GIO pairing agent registration, mock adapter, Pair and Connect actions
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
package: name='com.oneos.linux.x520.nativeport.radv1' versionCode='36' versionName='0.20.0-radv1.8' platformBuildVersionName='15' platformBuildVersionCode='35' compileSdkVersion='35' compileSdkVersionCodename='15'
PASS APK ZIP integrity, no OS images, root helper, external image and 54 stage hashes
PASS mock desktop selection, all eight stops and software GLX rejection
PASS ARIEL, TITAN, Xclipse 540 and negative Zink labels
PASS XImage transfer evidence required
OE_HOME persistent fallback verified at /tmp/tmpu4oy3zjb/alt
OE_HOME persistent fallback verified at /tmp/tmpu4oy3zjb/alt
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
PASS stage transition 209 ['guest_start.sh', 'linux/fe-panel.py', 'linux/session-inner.sh']
PASS stage transition 210 ['guest_start.sh', 'linux/fe-panel.py', 'linux/session-inner.sh']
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
PASS LEGACY-210 read-only check, integrity and mount gates, bad payload rejected, backup, interruption, resume, home and base preserved
PASS wrong model rejected, clean stage accepted, duplicate refused
PASS unsafe share, wrong image ID and duplicate refused. Correct system.raw accepted
PASS wrong graphics driver, changed keys and non-executable return helper refused
PASS mocked preflight, mismatched touchscreen and missing EROFS rejected, no stage edits or dispatch
PASS active mounts, loop, wrong device, path argument, link, unknown image refused. Removed only system.raw and reinstalled with persistence intact
PASS compiled APK model defaults, options round-trip, 60/90 Hz and eligibility tests
PASS pre-boot battery, temperature, lock, missing readings, cancellation, stale authorization and duplicate dispatch
PASS external desktop, SHA-256, streaming progress, short, oversized and modified images
PASS scoped cache cleanup, idempotency, symlinks, no overwrite and unrelated data preserved
7c96c6d107de59a2f48d07d1eb90c6ac1bfeeff687574b3a206cee83acbbdcd8  /workspace/project/native18/app-linux/app/build/outputs/apk/debug/app-debug.apk
48a206d60e2967be6a55119450d3a674a703994d50b67a63dbae0f12e9a5720e  /workspace/OneLinux-FE-0.20-arm64.raw
~~~
