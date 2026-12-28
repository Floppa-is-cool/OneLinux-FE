# OneLinux-FE 0.18 • Mayo

Experimental SM-X520 Wi-Fi engineering build. This is a compatibility fork of the [OneOS Linux branch](https://github.com/crisazas/OneOS/tree/b7d466449c9e3e6f40124d1541b2a5a5888d6b57). See [credits](CREDITS.md), [license](LICENSE), [notice](NOTICE) and [upstream security notes](UPSTREAM-SECURITY.md). Existing package names, stage names and switcher identifiers remain for compatibility.

**Do not initiate a tablet takeover on the strength of the emulator tests.** The upstream switcher stops Android applications, changes runtime properties and attempts SELinux permissive mode. Temporary root does not make that safe. The enforcing-only safety requirement is unresolved. No physical deployment, firmware modification or verification of recovery on this build was performed.

## Test artifacts

The 0.18 Wingpanel controller is a debug APK (version code 20). Its separate ARM64 EROFS file is 577974272 bytes. The controller checks both size and SHA-256 before passing the file to the installer. No Linux filesystem is bundled inside the APK. The engineering build uses Android's document picker for the separately downloaded image. It has no automatic image downloader.

The intended target is SM-X520 on CP2A.260605.016.X520XXUBDZJA. The APK, stored image, and Linux writable layer are separate. Do not clear the app, uninstall an existing build, remove the Linux directory, overwrite persist.img or change lock-screen security to force an upgrade. Only the known earlier manifests qualify for an update. A previous unpublished 0.18 development snapshot may be refused.

For Android-side diagnostics only, compare the SHA-256 sums, install the signed APK over a matching development signature and open Hardware report. Decline any switch or setup request. Do not flash the raw image. In an authorized lab setup the Check setup workflow requires temporary root and separate confirmation. A fresh setup needs at least 12 GiB free and downloads the pinned upstream ZIP. The image picker expects the uncompressed .raw file. Setup writes files on the tablet. It is not a dry run.

## Desktop

The OneOS switcher and SurfaceFlinger handoff remain upstream. The ARM64 guest uses Xvfb, Gala, Wingpanel, Dock and the native application menu. Android supplies only selected read-only battery, WLAN link and Bluetooth radio fields to a private runtime snapshot. A guest-only UPower service presents the battery to Wingpanel. A verified software renderer is required if the optional VirGL trial fails. The framebuffer poller slows down on idle frames. Save power limits active copies to 30 Hz. Android suspend and power profiles are separate.

Use Applications in Wingpanel to open the desktop menu. Install elementary Apps is an optional guest user installer for the signed ARM64 AppCenter catalog. It requires working DNS, networking, writable Linux home, Flatpak and working user namespaces. A failed sandbox check stops installation. No fallback disables sandboxing. The existing Calculator and Screenshot utilities are GNOME apps. See [test evidence](TESTS.md) for what has actually worked.

## Return and recovery

The guest Switch to One UI app requests an orderly exit. The original independent watchdog also listens for both volume keys held together for three seconds. If the tablet is unresponsive, Samsung's forced restart uses Side and Volume Down held for at least seven seconds. Unsaved work may be lost. Do not factory reset or flash an image. See [return design](RETURN.md). A guest shutdown in emulation cannot certify Android recovery.
