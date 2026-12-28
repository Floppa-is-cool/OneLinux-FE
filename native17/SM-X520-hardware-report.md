# One Elementary 0.12 • SM-X520 hardware report

This addendum records the owner's physical Android test after the 0.12 build. The original signed APK, release guide and checksums remain unchanged. The observations apply to the host on CP2A.260605.016.X520XXUBDZJA. The app reported a target match.

## Observed on Android

| Component | Evidence | Limits |
|---|---|---|
| Panel | Active 1440 × 2304 at 90.0 Hz. Android listed 90, 60 and 30 Hz. The test window passed pixel readback. | Physical refresh during Linux takeover remains unknown. |
| GPU | ANGLE reported Samsung Xclipse 540 on Vulkan 1.3.304. The Android GLES pixel test passed. | This exercises Android's GLES path. The current Linux build uses Mesa llvmpipe for software rendering. |
| S Pen | The owner confirmed pressure tracking while drawing. The app received stylus movement and reported tilt of 26.2°. | The report retains the latest down or move sample for the first pointer. Its pressure of 0.000 gives no range. Linux pressure and tilt forwarding are unavailable. |
| Wi-Fi | Android reported a validated Wi-Fi network. | Guest networking has not been tested. |
| Storage | A 64 KiB cache write, sync, read and removal succeeded. Free space was 41.8 GiB, above the 12 GiB setup requirement. | Linux loop mount, overlay and data persistence require separate verification. |
| Accelerometer | One sample measured 0.2, −0.2 and 9.8 m/s². | Only 0° display orientation was observed. |

## Still open on Android

* Draw with one finger and then two fingers on the blue area. The existing report contains only a stylus reading. Look for Touch with n=2 while both fingers move.
* If auto-rotation is already enabled, turn the tablet to landscape, wait four seconds, then turn it back. Check for two observed angles.
* Connect the charger and wait for the charging status to update. The earlier reading was 54% discharging with no charger detected.
* Confirm whether the short tone was audible through the built-in speakers. Android identified two audio outputs including a speaker. A tone request alone cannot verify playback.
* Bluetooth was enabled. No Bluetooth audio output was listed. If an already paired headset is available, connect it normally, refresh the checks and confirm playback at a low volume.

These checks use Settings → This tablet, without superuser access. They do not require a Linux installation or a switch.

## Linux and recovery

The 0.12 host tests exercised the decision to request a return using a recording substitute. They did not restart One UI on this tablet. The Android report does not verify the private SurfaceFlinger handoff, physical return keys, Linux input, Android service restoration or SELinux restoration. The original OneOS switcher attempts to set SELinux permissive and stop the framework. Keep takeover off while recovery remains unverified. Keep the existing screen lock and SELinux protections in place.

## Update from the owner’s 0.13 Android test

The no-root VirGL bridge reported ANGLE on Samsung Xclipse 540, Vulkan 1.3.304 and 32 verified pixels. The selected Linux option was to try VirGL with verified fallback. This demonstrates app-sandbox rendering through the packaged Android server. The Linux GLX check, private SurfaceFlinger handoff and actual recovery remain unverified. A later Android window readback was inconclusive. The panel was reported at 90 Hz with 90° orientation, storage had 40.9 GiB free and the battery was 51% discharging.

A screenshot showed the old generic “Another or incomplete OneOS installation exists” refusal during setup step 1. It does not establish a particular old version. Version 0.14 adds inspection and selective updates. No device action has been performed by the builder.
