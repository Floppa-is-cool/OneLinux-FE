# OneLinux-FE continuation

## Resume point

- Repository is Floppa-is-cool/OneLinux-FE, branch main, project directory native18. main was the only remote branch when checked. Alpha4 code is commit `6ef3f8a025f16aa57cf968206961c14506338ae9`. Later handoff-only commits do not change the APK. Clone from GitHub in a fresh task. The current cloud checkout is /tmp/onelinux-fe-publish and is disposable.
- Maintain the independent driver in Floppa-is-cool/RadeonSI-x540-Linux, branch x540-lab-alpha1. The branch name stays alpha1 and contains the later Lab Alpha 2 release. See its exp1.1/CONTINUATION.md. The APKs use distinct application IDs. The driver checkout, patch set and test kit live in the driver repository.
- Target SM-X520 Wi-Fi. Observed CP2A.260605.016.X520XXUBDZJA, Android 17 / One UI 9, patch 2026-09-05, bootloader X520XXUBDZJA and ARM64. The user reported temporary root. Owner diagnostics showed enforcing SELinux, locked verified boot and warranty bit 0 at capture. Physical testing is user-run or separately approved. Keep Android data and partitions intact. No flashing, bootloader unlock, partition writes or persistent root. Do not change SELinux for a GPU test. The inherited takeover attempts permissive SELinux. An enforcing-only takeover is unresolved, so use the standalone Lab with SELinux enforcing to validate the GPU independently of desktop switching.
- Maintain the existing OneLinux-FE home and Mayo branding. The later elementary runtime rewrite, missing first-party apps and launcher improvements are waiting behind GPU work. Additional distros are lower priority.

## Architecture and commits

OneOS revision `b7d466449c9e3e6f40124d1541b2a5a5888d6b57` owns the switcher, host SurfaceFlinger handoff, volume-key watcher and in-place return. The app verifies the stage and an external ARM64 EROFS image. The guest uses a private mount namespace, a writable overlay and a separate Linux home. No Android shared data by default. It runs Gala, Wingpanel and Dock on Xvfb, publishes changed pixels through an X4FB frame file and displays through the Android JNI presenter. Guest Switch to One UI triggers the upstream return. Controller package is com.oneos.linux.x520.nativeport. Do not rename stage IDs and package names for branding.

| Change | Commit |
|---|---|
| Wingpanel, live guest UPower and native menu | f5df825, evidence in 1067998 |
| exp1.1 selector and separate validation kit | 0cf6ad0 |
| DRI3 Open must hand back the validated SGPU device | 4eda5ba, packaged in alpha2 at a8d3c40 |
| Older backup preserved, source/target-specific rollback backup | 8a5877a, alpha3 |
| Packed buffer copy and X520_TIMING logs | 6ef3f8a, alpha4 version code 24 |

Renderer code is gpu/selector.py, gpu/native_x540.py and gpu/render_check.py. The optional native lab launcher expects the pinned Noble exp1.1 tree with same-boot validated results, a trusted local authenticated X server with DRI3 and Present, and the same SGPU render device returned by DRI3 Open. The next GPU attempt is persisted before trying Gala. Failed or interrupted runs do not retry automatically. The regular Xvfb launch lacks a configured SGPU provider, so its choices remain VirGL and llvmpipe. DRI3 is client-to-server buffer sharing. Android import, modifiers and fence ownership need a later presentation implementation. The current alpha still copies frame pixels to an Android surface.

## Verification and first failures

**Owner tablet results.** Android saw renderD128 as Samsung sgpu, Exynos DRM display, a 1440 × 2304 panel with 90/60/30 Hz modes, Xclipse 540 via ANGLE Vulkan, Android GLES pixel readback, VirGL bridge readback of 32 pixels, touch and pen pressure, rotation, Wi-Fi validation, Android speaker and charging status, and a 64 KiB storage test. None of those results confirm Linux driver or Linux app acceleration. The user reported successful desktop handoff and return in an earlier build. In 0.14 the top bar and pointer drew while windows were black, with GLSL int/float compile failures. In 0.17 the first fatal startup error was PermissionError creating /home/pantheon/Desktop and One UI returned. In alpha2 setup, “Existing backup conflicts. Preserved.” blocked update at step 1. Alpha3 fixes the name collision. Later llvmpipe use was reported without session logs showing whether VirGL was selected or rejected.

**Driver Lab hardware blocker.** The driver branch records the first known Alpha 1 failure as Device or resource busy mounting /proc, before START info. The original transcript is unavailable here. Alpha 2 replaces the mount operation and gives per-operation diagnostics. No Alpha 2 tablet logs were found. No on-device exp1.1 info, buffers, synchronization, offscreen, DRI3 or hardware acceleration pass is recorded. Do not treat A56 OneiOS or JimVulkan 530/920 results as SM-X520 results.

**Offline evidence.** native18/evidence and TESTS.md contain the 0.18 ARM64 QEMU and Xvfb results. Native Applications opened. Mock battery readouts changed from 63% discharging to 72% charging in Wingpanel. Dock, app window creation, private home writes, patched Gala shader pixels and simulated recovery passed. Some first-party Flatpaks remain optional catalog entries. The reference guest lacked a usable Flatpak sandbox under emulation. Later host tests passed renderer fallback, APK integrity, stage checksums, image pin, and backup conflict/resume cases. Disposable Xvfb rejected DRI3 Open as expected. Alpha4's ARM64 JNI compiled and host packed and padded copy checks passed. Alpha4 APK signature and all 48 stage inputs were checked. Host copy tests are not throughput measurements.

**Still open.** No comparable real GPU FPS, temperature, frame time or native scanout results. Alpha4 display logs X520_TIMING summarize changed-content submissions and CPU copy time. They include pauses between changed frames and exclude heartbeat posts from frame count. They do not measure display scanout. Linux Wi-Fi internet, Bluetooth pairing, audio, Android suspend and power management, rotation, native pressure and full Flatpak installs still need real verification. See X540-ALPHA.md for the linked research and benchmark method.

## Rebuild the app against the published ARM64 image

Requirements are JDK 21, Gradle 9.9.4, Android SDK 35, build tools 36, NDK r27d, Python 3 and Git. Set JAVA_HOME and ANDROID_HOME and put JDK and Gradle bin directories on PATH. If using the existing Cloud workspace, the exact paths were /tmp/sdk/j/usr/lib/jvm/java-21-openjdk-amd64, /tmp/sdk/gradle-9.9.4/bin, /tmp/sdk, /tmp/sdk/android-ndk-r27d and /tmp/sdk/android-16 for build tools 36.0.0. The warmed Gradle cache was /tmp/gradle. Fresh tasks must install SDK packages and resolve Gradle dependencies before using --offline. Do not include signing keys or credentials in Git. A new debug key will not update an APK signed by the old key.

```sh
git clone https://github.com/crisazas/OneOS.git upstream
git -C upstream checkout --detach b7d466449c9e3e6f40124d1541b2a5a5888d6b57
git clone --branch main https://github.com/Floppa-is-cool/OneLinux-FE.git
cd OneLinux-FE/native18
# Place the verified OneLinux-FE-0.19-arm64.raw and alpha4 checksum file in an inputs directory outside Git.
python3 generate.py ../../upstream /absolute/path/OneLinux-FE-0.19-arm64.raw
sh -n app-linux/app/src/main/assets/root/oneos_linux_root.sh
python3 -B tests/native-selector.py
python3 -B tests/upgrade-backups.py
(cd app-linux && gradle --no-daemon -Pkotlin.incremental=false --max-workers=2 :app:assembleDebug)
apksigner verify --print-certs app-linux/app/build/outputs/apk/debug/app-debug.apk
python3 -B tests/pair18.py app-linux/app/build/outputs/apk/debug/app-debug.apk /absolute/path/OneLinux-FE-0.19-arm64.raw ../../upstream
bash tests/check-app /absolute/path/OneLinux-FE-0.19-arm64.raw
```

For presenter changes, the alpha4 native compile was:

```sh
"$ANDROID_NDK_HOME/toolchains/llvm/prebuilt/linux-x86_64/bin/aarch64-linux-android30-clang" \
  -shared -fPIC -O2 -Wall -Wl,-z,max-page-size=16384 display/jni.c \
  -o stage/linux/libx400display.so -landroid -lnativewindow -llog -lvulkan
```

For all native helpers run bash build-native with BUILD_TOOLS and ANDROID_NDK_HOME set. Regenerate stage scripts with python3 gpu/stage.py then bash make-stage ../../upstream when changing inputs. The tracked JNI and display artifacts permit a controller build without rebuilding those helpers. If making a new guest image, use the exact base raw and bash fetch-apps, then bash build-app-image BASE_RAW NEW_RAW as documented in BUILD.md. This conversion requires EROFS tools 1.8.6, LZ4HC, dpkg-deb, GLib schema compiler and GNU tar. Use a disposable scratch area with several GiB free. A new image may have a different digest. Review it and update both the image pins and migration logic deliberately. For alpha4 reuse the byte-identical verified image from 0.18. Base SHA-256 and length are pinned here and in the builder. Earlier APKs and runtime copies were preserved.

## Artifacts and backup

| File | Workspace location | Copy |
|---|---|---|
| OneLinux-FE-0.19-alpha4.apk | /workspace/shared/downloads/v19/ | [Private APK](https://d8ddc6fb91f08191ab16ffec2302786b--3000--preview.chatgpt.site/fe19-alpha4) |
| OneLinux-FE-0.19-arm64.raw, 577974272 bytes | /workspace/shared/downloads/v19/ | [Private runtime](https://d8ddc6fb91f08191ab16ffec2302786b--3000--preview.chatgpt.site/image19) |
| elementary-base-0.16.1-arm64.raw, 410271744 bytes | /workspace/shared/downloads/v19/ | [Private build base](https://d8ddc6fb91f08191ab16ffec2302786b--3000--preview.chatgpt.site/base19) |
| Xclipse-540-exp1.1-validation.zip | /workspace/shared/downloads/v19/ | [Private standalone kit](https://d8ddc6fb91f08191ab16ffec2302786b--3000--preview.chatgpt.site/x540-validation) |
| SHA256SUMS-alpha4 | /workspace/shared/downloads/v19/ | [Private checksums](https://d8ddc6fb91f08191ab16ffec2302786b--3000--preview.chatgpt.site/checksums19-alpha4) |

Public Git backs up source, generated stage, package locks, notices and checksums. The large raw images exceed GitHub's regular file limit. Keep the two verified raw images, the signed app APK and the validation ZIP in separate owner-controlled storage after downloading them from the authenticated preview. Save SHA256SUMS-alpha4 and SHA256SUMS-base in the same folder and run sha256sum -c on both. The Cloud preview is an owner-only transfer path and does not guarantee independent retention after environment deletion. No firmware, user data overlay, raw device logs, signing material or new public binary distribution is part of this backup. The verified Lab APK and source are already in the driver repository's existing release directory.

## Resume in this order

1. Obtain the owner's X540 Lab Alpha 2 **Run device info** export with SM-X520, SELinux enforcing and authorized temporary root. If setup is denied, keep the first failing syscall and errno. Do not bypass protections. Use the existing Lab guide and inspect logs before requesting another stage.
2. After reviewing actual ABI identity, use the separate buffer/synchronization and offscreen stages in order. Never repeat a GPU hang. Change Mesa profiles only with matching firmware and kernel evidence.
3. For desktop acceleration, provide a trusted local X server with DRI3/Present returning the same SGPU render node. After verified X11 pixels, measure the app path and develop DMA-BUF import with explicit sync. Compare controlled workloads using renderer evidence, X520_TIMING and the same thermal sensor. A renderer label alone is insufficient.
4. After the GPU milestone, revisit the genuine elementary image, missing applications, native launcher and hardware service integrations. Do not roll back the fixed Wingpanel and private home behavior.
