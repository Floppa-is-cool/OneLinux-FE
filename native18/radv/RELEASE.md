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
