# OneLinux-FE • 0.18 Wingpanel engineering test

Developer Mayo. Target SM-X520 Wi-Fi, ARM64, CP2A.260605.016.X520XXUBDZJA. This is a private engineering build. No new tablet measurements were taken. The supplied diagnostics describe the earlier Android installation.

## Native desktop

- Host QEMU with a disposable Linux filesystem, authenticated Xvfb and software GLX ran Gala, Wingpanel and Dock. The guest linked the corrected Gala shaders, drew a test triangle and matched GL and X11 pixels. This does not measure Xclipse performance.
- Wingpanel and Dock now use the guest bus under UID 12000. The shell check excludes tiny helper windows and checks the X11 dock hint. A synthetic click at (50,15) expanded Wingpanel from 2304 × 30 to 2304 × 1440. A repeat click test captured the native application grid. The Files selection created a 1098 × 778 Files window. There were delays under emulation and a Dock accelerator timeout. Responsive touch on the tablet remains unverified.
- The [native battery indicator](https://github.com/elementary/wingpanel-indicator-power) read guest UPower. BatteryLevel is set to the UPower value for percentage-based reporting. The default enables the percentage and keeps existing user choices. The guest showed 63% discharging and later 72% with a charging icon after changing the **test fixture**. Missing or stale readings are reported unavailable. The raw image does not include physical tablet readings.
- The home write and sync probe, seven GIO entries and Code and Monitor window tests passed. The test guest uses an empty PCI directory to keep libpci from aborting without exposing Android sysfs. Monitor cannot report every sensor. Service warnings in emulation included missing Touchégg, power profiles, session settings and some portal calls, Zeitgeist and Trash.
- Escape canceled the return prompt. Confirmation created the exact app request, the desktop exited and X authentication was removed. Fourteen separate simulated watchdog cases passed. Physical key return, restoration of Android services, and protection of user data through a takeover remain unverified.

## App coverage

Calendar, System Settings, Terminal, Mail, Photos, Tasks, AppCenter and the optional installer each created a full-size X11 window. The separate smoke test used a private bus and Xvfb without Gala.

The ARM64 loader resolved 16 binaries and plugins. Separate X11 smoke tests exercise window creation only. Opening a window does not verify calendar sync, account login, content editing, camera capture, media playback, software installation or updates.

The user installer offers Calculator, Camera, Maps, Music, Screenshot, Videos, Icon Browser, Web, Document Viewer and Fonts. The last three are GNOME apps. All ten stable aarch64 refs were found in the [AppCenter catalog](https://flatpak.elementaryos.org/repo/summary). The APK includes repository metadata and its verification key, not the apps or their runtimes. Skip and failure handling were tested with mocks. AppCenter could not initialize its Flatpak repo under PRoot. No successful download or sandbox launch on the SM-X520 is claimed.

## Controller and hardware

The signed Android debug APK passed signature verification, ZIP integrity, all 47 stage hashes and the external image digest. The installer rejected altered, oversized and short streams. Portrait and landscape home routing passed with a mock Android bridge. The available older settings and icon assets were preserved with text substitutions. A newer OneLinux-Icons.zip was unavailable.

The guest uses a fixed 2304 × 1440 landscape path. Earlier owner readings covered Android display, rotation, touch, pen pressure, charging, Wi-Fi, Bluetooth, speaker enumeration and storage. These are not guest driver results. Wi-Fi link and Bluetooth rfkill are read-only status. DNS inheritance is conditional. Pairing, Linux Internet connectivity, audio output, dynamic rotation, pressure-aware Linux applications, GPU acceleration, suspend, physical charging and power consumption remain unverified. The frame saver controls copying only.

**Do not switch on a production tablet.** The inherited switcher can stop Android applications and attempt permissive SELinux. Hardware recovery is unverified. See README.md and RETURN.md.
