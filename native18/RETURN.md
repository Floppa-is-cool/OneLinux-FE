# Switch to One UI

## What the OneOS Linux branch does

Source revision [b7d4664](https://github.com/crisazas/OneOS/tree/b7d466449c9e3e6f40124d1541b2a5a5888d6b57).

* [guest.sh](https://github.com/crisazas/OneOS/blob/b7d466449c9e3e6f40124d1541b2a5a5888d6b57/linux/services/shortcuts/stage/guest.sh) writes volver-a-oneui.desktop to the desktop and applications directory. The separate oneui.desktop opens shared storage.
* [return-oneui.sh](https://github.com/crisazas/OneOS/blob/b7d466449c9e3e6f40124d1541b2a5a5888d6b57/linux/services/shortcuts/stage/return-oneui.sh) asks through Zenity or KDialog, prefers the hardware daemon and falls back to writing an app request. [guest_start.sh](https://github.com/crisazas/OneOS/blob/b7d466449c9e3e6f40124d1541b2a5a5888d6b57/linux/common/guest_start.sh#L328) binds the return folder into the guest.
* [oneos_switch.sh](https://github.com/crisazas/OneOS/blob/b7d466449c9e3e6f40124d1541b2a5a5888d6b57/switcher/assets/oneos_switch.sh#L4427) consumes oneos_return, translates the app request to app:app and invokes the original return_to_oneui.sh. The volume key watcher is separate.

## SM-X520 adaptation

The existing root filesystem stays unchanged. After the stage is updated, the private runtime directory is populated from verified assets on every start. The user-supplied One UI Home PNG is used byte for byte. The Pantheon session adds /run/one-elementary to XDG_DATA_DIRS. Its applications subdirectory contains io.oneelementary.SwitchToOneUI.desktop. No Desktop-folder support or persistent user shortcut is required.

The GTK dialog runs under the guest account. A directory lock prevents duplicate prompts. Closing it, choosing Cancel or pressing Escape leaves Linux running. Confirmation writes only the fixed four bytes app plus newline to a new file under the private guest runtime. The supervisor recognizes that request and stops the guest applications it started. Closing the separate Pantheon session panel does not remove the launcher.

After the guest supervisor exits successfully the FE adapter forwards a fixed request to the upstream watcher's path inside the OneOS stage. It never interprets a guest command or exposes the host request directory in the guest. The app needs neither sudo nor the Android filesystem. No storage-sharing launcher is added. A consumed token or return-in-progress marker suppresses a duplicate dispatch. If the watcher leaves the request unconsumed for 12 seconds, the adapter retracts that token and uses the existing exit fallback. Watcher consumption only proves that the request was read. It does not establish that One UI came back.

## Testing limits

The tests run without a tablet. tests/shortcut.py covers duplicate, canceled, unsafe and accepted requests. tests/recovery.py runs the actual watch and exit logic with a fake process table, display pulse and recording replacement for namespace entry. It checks immediate and delayed acknowledgement, an unresponsive watcher, a symlink conflict and the previous ten scenarios. The real Android return script is never executed. logs/confirm-arm64.png is a crop of the ARM64 confirmation dialog under emulation.

No claim is made for physical input, Android restoration, SELinux restoration or a safe time limit for the switch. Save all work and keep an independent backup. The return scripts can force a reboot. The earlier limitations in README.md apply.

The final ARM64 run (logs/pantheon15.log) reached Xvfb, Gala, Wingpanel and Dock with llvmpipe. Gio enumerated the application by name and launched its installed desktop entry twice. A simulated Escape dismissed the first dialog without requesting shutdown. A simulated pointer click on the second confirmation button produced the expected four-byte app token, the supervisor logged the request and the session exited. The X11 authorization file and socket were removed. The test did not click through the Slingshot grid or restore Android. The first test run selected a window-manager proxy, and the next exceeded the test timeout under load. The final harness targets the active dialog and allows additional time for ARM emulation. The optional service warnings from the existing desktop remain.
