# Sip Academy for iPhone and iPad

The Xcode target bundles the same player and cartridge as the phone web app. It requires iOS or iPadOS 16 or later. It uses UIKit and WebKit with no package dependencies or local server.

## Run on a Mac

1. From the repository root, run `make -C mobile packaged` with Python 3 and Pillow to package the checked-in game. For changes to the Game Boy source, use `make -C mobile` with the [cartridge build tools](../../gbc/README.md#build-from-source) installed. Repeat this step after changing the game or player.
2. Open `mobile/ios/SipAcademy.xcodeproj` in Xcode 15 or later. Choose the **SipAcademy** scheme, an installed iPhone or iPad simulator and **Run**.
3. For hardware, select your Apple development team under **Signing & Capabilities**. The default bundle identifier is `app.sipacademy.pocket`. Use a unique identifier if needed, then select the connected device and run. Keep the identifier and signing team stable when testing an update so iOS can retain the app’s data.

The resource folder and app icon refer to `mobile/build/www`. Keep the repository layout intact. To check compilation without device signing, run this from the repository root on a Mac with an iOS simulator SDK.

```sh
xcodebuild -project mobile/ios/SipAcademy.xcodeproj -scheme SipAcademy \
  -configuration Debug -destination 'generic/platform=iOS Simulator' build
```

## Check on a phone

- Launch in Airplane Mode. Press Start and verify that the game responds and audio begins after touch, with sound enabled.
- Hold B while moving the D-pad. Rotate the device and check the screen, controls and home indicator in both orientations.
- Save a tour bookmark. Open the field journal to save, then send the app to the background. Confirm that gameplay and audio pause.
- Close the app, reopen it, choose Continue and resume the same tour. The native app keeps its journal in a persistent WebKit data store, separate from Safari, other devices and the physical cartridge. Deleting the app can erase the save.
