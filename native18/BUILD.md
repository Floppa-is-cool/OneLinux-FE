For the 0.20 rebuild without a legacy APK, see [the current handoff](rebuild/HANDOFF.md).

# Rebuilding the 0.18 Wingpanel test

Work in native18. Use the toolchain versions below and the pinned OneOS revision b7d466449c9e3e6f40124d1541b2a5a5888d6b57. A verified 0.16.1 APK or its original raw base is required. The base SHA-256 is checked by build-app-image. Do not use the 0.17 image as the base.

    mkdir -p out
    unzip -p /path/to/One-Elementary-0.16.1.apk assets/pantheon.raw > out/elementary.raw
    bash build-native
    bash fetch-apps
    python3 gpu/stage.py
    bash make-stage /path/to/upstream
    bash build-app-image out/elementary.raw out/OneLinux-FE-0.18-arm64.raw
    python3 generate.py /path/to/upstream out/OneLinux-FE-0.18-arm64.raw
    (cd app-linux && gradle -Pkotlin.incremental=false :app:assembleDebug)
    bash tests/check-app out/OneLinux-FE-0.18-arm64.raw

The frozen inputs/base18 files preserve the original lower layer. New session files in stage/linux override them through /tmp and /run. The signed controller pins the exact generated image hash. Never relax the check to accept another build. Building with a different signing key does not permit an in-place update.

## Historical implementation notes for earlier versions

The remaining sections describe the base and older revisions. Follow the steps above for this build.

# Rebuilding the compatibility fork

Work inside native16 on x86-64 Linux. Dependencies include Bash, Python 3.11+, Git, JDK 21, Gradle 9.9.4, Android SDK 35, Android build tools 36, NDK r27d with clang 18, erofs-utils 1.8.6 with LZ4HC, and the SESL dependencies pinned in app-linux/gradle/libs.versions.toml. The upstream wrapper references a different Gradle release. Use the specified system Gradle. Export ANDROID_HOME, ANDROID_NDK_HOME, JAVA_HOME and BUILD_TOOLS pointing to the SDK build-tools/36.0.0 directory for the latter.

Inputs are a clean OneOS checkout at b7d466449c9e3e6f40124d1541b2a5a5888d6b57 in ../upstream and the previous 0.6 standalone archive pantheon-standalone-arm64.tar.gz. The personal download page provides this archive at /runtime. The base archive SHA-256 is 46abd206b8595689d99cd2be46656a4f55533e7a45ee76e51e32254203d89a9e. base-arm64.lock records the 452 original Ubuntu and elementary package inputs. It does not by itself reconstruct the assembled 0.6 archive. This is a conversion builder. No vendor firmware is needed.

Run in a fresh directory. The image builder refuses to overwrite an existing output.

    bash build-native
    bash build-image ../pantheon-standalone-arm64.tar.gz out/elementary.raw
    bash gpu/prepare
    bash make-stage ../upstream
    python3 generate.py ../upstream out/elementary.raw
    (cd app-linux && gradle :app:assembleDebug)
    "$BUILD_TOOLS/apksigner" verify --verbose app-linux/app/build/outputs/apk/debug/app-debug.apk

The supplied stage directory contains the X520-specific Linux adapters. make-stage uses pinned slices of upstream linux/common/guest_start.sh. generate.py computes the APK manifest over those adapters and original switcher inputs. The APK accepts only its paired image. The release source omits the large asset. For the exact published image, extract it from the verified release APK before running generate.py. This replaces only the build-image step.

    mkdir -p out
    unzip -p ../One-Elementary-0.16.apk assets/pantheon.raw > out/elementary.raw
    echo "790e24cb40c49b87b67c05e54b8519362b6f18c9a2dedf316c7f13c7f0313dd1  out/elementary.raw" | sha256sum -c -

generate.py verifies and links or copies the accepted image into the APK assets. A fresh image build may have a different digest. Review it before changing the pinned length and SHA-256 in generate.py and BundleFiles.kt. Use a fresh checkout for that build. Local signing keys differ across environments. Do not assume identical APK bytes. Distribute the verified APK with SHA256SUMS.

Tests use Gradle, Python, qemu-aarch64, proot, fsck.erofs and optionally ImageMagick. Use the original commit ZIP as ../OneOS.zip. No Android device is required. Host emulation is the only use of PRoot.

    bash tests/check-app
    bash tests/check-zip ../OneOS.zip
    python3 tests/screens.py
    python3 tests/staging.py ../OneOS.zip
    python3 -B tests/frames.py
    CAPTURE="$PWD/out/fb.bin" bash tests/desktop out/elementary.raw
    tail -c +4097 out/fb.bin | convert -size 2304x1440 -depth 8 bgra:- Pantheon-host.png

The desktop harness creates a fresh disposable extraction under TMP_GUEST (default /dev/shm), requires at least 1.2 GiB free there, prints its directory, and leaves it for inspection. Run as an ordinary user. It never runs the privileged switcher. Android installation and framework return need separate device validation.

For 0.16, extract the signed base from the APK if you do not have the 0.6 archive. The APK is distributed separately from source. Use Python Playwright, a local chromium executable and a host C compiler for the additional checks below.

    python3 tests/home.py
    python3 tests/recovery.py
    cc -Wall -Werror -Idisplay tests/pulse.c -o out/pulse
    out/pulse

The web test records Android bridge calls without invoking native operations. The fault harness replaces BusyBox dispatch and child status checks, uses a disposable directory and requires a non-root account. Neither test runs a real switch. The C check is for buffer geometry and content sampling only. build-native recreates stage/linux/libx400display.so from display/jni.c including the FE heartbeat. The repository and build requirements above also apply to this release.

## Graphics checks

Run gpu/prepare with bash, curl, dpkg-deb and the NDK. It verifies Termux virglrenderer-bin 1.3.0-3 aarch64 by SHA-256, copies its server, library and notices, builds the identity-dropping ARM64 launcher and generates the guest scripts. An offline build may pass the matching .deb as its first argument. The prebuilt inputs are included in app-linux/app/src/main and stage/linux. The script runs before make-stage and generate.py. No signing key is distributed.

The optional x86-64 integration harness uses host Mesa software EGL with Debian virgl-server and libvirglrenderer1 1.1.0-2, libgles2 1.7.0-1+b2, plus distribution dependencies. Extract these packages under out/host with dpkg-deb -x, retaining usr/bin and usr/lib/x86_64-linux-gnu. Check tests/host.sha256 for exact package hashes. Run as an ordinary user in an isolated Linux test environment with Unix sockets available. Use a fresh out/fs and keep the release image read-only.

    python3 tests/package13.py
    bash tests/checkgpu
    fsck.erofs --extract=out/fs --no-preserve-owner --preserve-perms out/elementary.raw
    bash tests/fallback16
    bash tests/runtime16
    FIXTURE=virgl16 bash tests/runtime16

tests/runtime16 runs the shipping selector with a missing server. tests/fallback16 tests an actual shader on each renderer and verifies that the software VirGL server is rejected as hardware. the virgl16 fixture modifies only a temporary fixture to force the software transport. Warnings from optional desktop services are present in the logs. The generic desktop harness above exercises the base image before adding the staged GPU scripts. No host test dispatches the privileged switcher.

## 0.16 update tests

Keep compat/ with the source. It contains four historical manifest files and their local adapter fixtures. generate.py embeds a digest table into the root helper. The local adapter files are test inputs. The pinned switcher is still imported from the original project.

    python3 tests/staging.py ../OneOS.zip
    python3 tests/package13.py

With the historical release APKs in ../shared/downloads/v9 through v15, python3 tests/lineage.py also checks the manifests against the shipped APKs. The on-host tests use a private path, simulated Android properties and a BusyBox substitute. They strip the dispatch body. They exercise an interrupted rename, inspection, a damaged backup refusal and a verified resume. They cannot validate the tablet’s root manager, SELinux access, physical takeover or return. See logs/rebuild16.log for the final APK build and logs/*16.log for the checks.

For the return-app tests install the same host PRoot and qemu-aarch64 as the other ARM tests. Run python3 -B tests/shortcut.py and python3 tests/recovery.py without root. Run bash tests/runtime16 after extracting out/fs as described above. This uses a mock input process in the isolated guest, the packaged Gio desktop entry and xdotool on a private X server. It never connects to Android. The build creates the launcher files through gpu/stage.py and make-stage, then generate.py pins them to the new manifest. Regenerate all three before signing if you change the app.

## Reproduce the shader regression

The corrected fragments are included. To recreate them, install gresource from libglib2.0-bin and extract the base into out/fs. Run python3 gpu/fix-shaders.py followed by python3 gpu/stage.py, bash make-stage ../upstream and python3 generate.py ../upstream out/elementary.raw before building. Run python3 tests/gala16.py on a Mesa EGL host to compare both original shaders against the shipped ones with GLSL 1.10. This also checks the log reader and protected stop file.

Use a writable /dev/shm with sufficient free space for tests/runtime16. For the two VirGL host fixtures provide Debian virgl-server and libvirglrenderer1 under out/host. The virgl16 fixture uses an isolated server on display 48 and forces the host software transport in a temporary copy. It changes the diagnostic label to identify the host renderer. Production selection still requires the Xclipse name and a passing render test. tests/fallback16 uses display 49. These tests are separate from physical recovery or an Android switch.

## Rebuild the 0.17 image

Use the verified 0.16.1 APK as the base input, and keep the bundled package
lock. Run these commands from `native17` after configuring the toolchain
above. Keep the upstream checkout at the pinned revision documented above.

```sh
mkdir -p out
unzip -p /path/to/One-Elementary-0.16.1.apk assets/pantheon.raw > out/elementary.raw
bash build-native
bash fetch-apps
bash build-app-image out/elementary.raw out/pantheon-0.17.raw
python3 generate.py /path/to/upstream out/pantheon-0.17.raw
(cd app-linux && gradle :app:assembleDebug)
```

The expected 0.17 image is 539049984 bytes, with SHA-256
`cee24c2debc70139425c9344df59ff80a5ec60071fe2611328b1fb690fd0e36a`.
The Git checkout carries the generated 0.17 stage and installer metadata.
