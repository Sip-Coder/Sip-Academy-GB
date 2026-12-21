# Sip Academy for Android

The app packages the shared phone player and the compiled Game Boy Color cartridge into one APK. It runs on Android 8 or later with an up-to-date Android System WebView that supports WebAssembly. The game runs offline and requests no network or storage permissions.

## Build a test APK

Use Linux or macOS with Python 3.10+, Pillow, a JDK such as OpenJDK 21 and the Android SDK. Set `ANDROID_HOME` to your SDK directory. Install the Android 36 platform and Build Tools 36.0.0 in SDK Manager. Alternatively, if the Android command line tools are on your path, run `sdkmanager "platforms;android-36" "build-tools;36.0.0" "platform-tools"`.

From the repository root, build the phone player and package it.

```sh
make -C mobile packaged
python3 mobile/android/build.py
```

Use `make -C mobile` instead of `make -C mobile packaged` to recompile the GBC sources first. The Android script packages exactly what is in `mobile/build/www`. It verifies the signatures, alignment and packaged files before writing `mobile/build/SipAcademy-debug.apk`.

## Install and update

Transfer the APK to a test phone and open it in Files, or connect a USB debugging device and run `adb install -r mobile/build/SipAcademy-debug.apk`. Launch **Sip Academy**, tap **Start** and look for Mira on Flower Bridge. Use **Start** on campus to save your journal. Check rotation, sound, multitouch and resuming a tour after closing the app.

The app stores its journal on the phone. Clearing app data or uninstalling removes the save. To preserve an installation across upgrades, use the same application ID and signing key and a nondecreasing version code. The script creates a reusable test key at `~/.android/sip-academy-debug.keystore` by default. Use `--debug-keystore` to choose a different location outside the repository. The test key uses the standard Android debug password and is unsuitable for store releases. A build from another machine with a different key cannot update an existing installation in place.

## Runtime

The app serves only the packaged assets at `https://appassets.androidplatform.net/index.html?native=1`. This origin keeps browser storage stable and tells the player to skip service worker registration. System bars and cutouts are inset around the game. Rotation resizes the same WebView, keeping the current session in memory.
