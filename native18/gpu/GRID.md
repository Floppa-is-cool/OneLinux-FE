# Static frame audit for OneLinux-FE

This optional diagnostic extends the native18-x540-alpha3 audit at commit 7b41f98d36e32f8eabdb88f87e74131d751bac2f. No production files are installed or started. The renderer selector, desktop startup, recovery, rotation, touch handling and the existing exp1.2 manifest pin are unchanged.

## Manual test in a running guest

Only use an already authorized, stable X11 test session with no unsaved work. Do not start a takeover or change SELinux for this check. Do not run during X540 Lab testing. Compile the small Xlib client from the native18 directory with the guest development headers or use the supplied ARM64 binary. This uses ordinary X11 drawing. It does not initialize GL.

    cc -O2 -Wall -Wextra -Werror gpu/static-grid.c -lX11 -o static-grid

As the unprivileged desktop user with the existing DISPLAY and Xauthority, start one bounded test. Leave the pointer still. The borderless window covers the desktop for 30 seconds. It never grabs input. The test samples the existing producer output after two seconds.

    ./static-grid --show-30s &
    grid=$!
    sleep 2
    kill -0 "$grid" && python3 gpu/frame-audit.py --pattern
    wait "$grid"

The defaults are /run/user/12000/Xvfb_screen0 and /tmp/fb/fb.bin. Pass the two paths in that order if different. If either file is inaccessible, the scene is moving or the surface is not the expected 2304×1440 TrueColor Xvfb screen, stop. Keep the error. Never loosen access controls. Use the existing return procedure if the display becomes unresponsive.

The first check compares two stable reads of each file. It validates the XWD header, byte offset 3232, 9216-byte rows, X4FB header, offset 4096, format 5, nonzero sequence, opaque alpha, exact RGB transport and every expected grid pixel. Each of the 48 tiles has a distinct color. XWD and X4FB can match even when both are wrong.

* A hash sign means that the tile passed. A question mark means both sources agree on incorrect content. Check Xvfb geometry, obscured windows, Gala composition, damage and shader logs.
* An exclamation mark means transport or alpha differed. Check the XWD layout, lag and frame publication. The shared buffer can change during Android's copy because a release/acquire sequence alone does not reserve the image.
* If the full pair passes, use a separately captured, uncropped landscape Android PNG of the **same grid** if available. Use a trusted local machine with Python and Pillow. No image is transmitted or saved by the audit.

    python3 gpu/frame-audit.py --android-grid grid.png

The PNG check expects a full 16:10 frame, samples nine interior positions per tile with an absolute per-channel tolerance of 10 and prints counts only. There is no automatic rotation, resizing or crop correction. A failed sample can come from an overlay, cursor or color management. A matching sample set cannot establish exact scanout or timing. Check ANativeWindow dimensions, pitch in pixels, BGRA, layer crop, transform, buffer reuse and synchronization if only the Android view is incomplete. Keep private captures local. No live Android evidence was available for this change.

## Host regression

From native18 with Xvfb, xkbcomp, Python 3, Pillow, a GNU/Linux ARM64 sysroot with X11 headers, QEMU user mode and local Unix sockets available, run as an unprivileged user. Use the same compiler and sysroot as X540 Lab repeat/toolchain if available.

    mkdir -p out
    aarch64-linux-gnu-gcc-14 --sysroot="$QEMU_LD_PREFIX" -static -O2 -Idisplay guest/frames.c -o out/frames-arm64
    aarch64-linux-gnu-gcc-14 --sysroot="$QEMU_LD_PREFIX" -O2 gpu/static-grid.c -lX11 -o out/static-grid
    python3 tests/native-selector.py
    python3 tests/frames.py
    timeout 35 python3 tests/static-grid.py

The host run passed with ARM64 clients under QEMU, authenticated host Xvfb with TCP and GLX disabled, and synthetic PNGs. The tests detected a matching 70% black region in both buffers and simulated PNG crop, rotation, channel swap and blackout. These injected failures do not diagnose the tablet. The grid client bypasses window management, so a good grid alone cannot clear Gala of a desktop-specific fault.

The changes follow native18's Apache-2.0 license. See ../NOTICE and ../CREDITS.md for the OneOS and OneLinux-FE lineage.
