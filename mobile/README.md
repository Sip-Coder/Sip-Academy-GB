# Sip Academy on phones

Play *The Cloudy Current* with a touch D-pad, A, B, Start and Select. Turn your phone sideways to move the controls to either side of the screen. The Android app, iPhone and iPad project, and installable web app all use the [same Game Boy Color game](../gbc/README.md). The emulator and the cartridge are bundled locally.

<img src="preview.png" width="480" alt="Sip Academy running in portrait mode on the title screen and at the first Water tour station">

## Play and save

Tap **Start** at the title. On Flower Bridge, walk to Mira under the gold **!** and press **A**. Hold **B** with one thumb while sliding the other thumb across the D-pad to run. **Select** opens the Campus Loop map.

On campus, **Start** saves and opens the journal. Pick **Academy tours → Source → Water** to follow the first batch. **Start** pauses a tour, **A** advances a caption, **Select** compares inputs and outputs, and **B** saves your place and exits. Use the pause button above the screen for help or to freeze the entire game.

Choose **Continue** after relaunching. Each installation keeps an 8 KiB cartridge save on that device. Progress stays separate from the physical cartridge, the original 3D game, other browsers and other app installations. Uninstalling or clearing app or site data can erase the journal. In a browser, keep the same site address and avoid private browsing.

With a keyboard, use the arrows, **Z** for A, **X** for B, **Enter** for Start, **Shift** for Select, **M** for sound and **Escape** for pause.

## Build the cartridge and phone player together

From the repository root, set up the [cartridge build tools](../gbc/README.md#build-from-source) and run the following command after changing the game.

```sh
make -C mobile
```

This builds `gbc/build/SipAcademy.gbc`, checks its header and checksums, and embeds those exact bytes into `mobile/build/www/` and the single-file player `mobile/build/SipAcademy.html`. Open the pause menu and expand **About this game** to check the first 12 characters of the ROM's SHA-256.

To build only the phone player with the checked-in `gbc/dist/SipAcademy.gbc`, use Python 3.10+, Pillow 9.1+ and Make. This also verifies the recorded SHA-256.

```sh
make -C mobile packaged
```

### Package or install

- **[Android](android/README.md)** — With the Android SDK and JDK installed, `make -C mobile android` builds the cartridge, player and test APK together. Keep the same test signing key for updates.
- **[iPhone and iPad](ios/README.md)** — After building the player, open `mobile/ios/SipAcademy.xcodeproj` in Xcode on a Mac. Use the simulator or choose a signing team for a device.
- **Home screen web app** — Serve the contents of `mobile/build/www/` from an HTTPS directory. Open the directory in Safari and choose **Share → Add to Home Screen**, or use **Install app** in Android Chrome. Launch it once online to cache the game. To update, publish the rebuilt folder at the same address, open it online and close all instances before reopening.
- **Desktop check** — Open `mobile/build/SipAcademy.html` in a browser that permits local storage for local files, or run `python3 -m http.server 8080 --directory mobile/build/www` and visit [localhost](http://localhost:8080/). Use HTTPS on a phone for offline installation.

The [binjgb emulator and license](vendor/README.md) ship with the player. No emulator download, account or external API is required during play.

## Test

With the cartridge build tools, Node.js and Playwright installed, run the browser tests from the repository root.

```sh
(cd mobile && npm install --no-save --no-package-lock playwright && npx playwright install chromium)
make -C mobile test
```

Set `CHROME` to an existing Chromium executable to skip the browser download. The test uses an isolated profile and a temporary loopback server. It checks fresh bookmarks, touch input, tour navigation, offline reload at the same caption, rotation, simultaneous B and D-pad gestures, keyboard input, phone and tablet layouts and the single-file build. Use the [cartridge regression suite](../gbc/README.md#build-from-source) for story, stamp and recipe coverage. Test signing, sound, app switching, relaunch and rotation on each target device before distribution.
