# Sip Academy GB

## Game Boy Color and ModRetro Chromatic

[Download the ROM](gbc/dist/SipAcademy.gbc) · [Controls, cartridge guide and build instructions](gbc/README.md)

Explore nine connected areas, investigate *The Cloudy Current*, earn all 15 academy stamps and solve Chef Leo's 60 mysteries. On GitHub, choose **Download raw file** to save `SipAcademy.gbc`. Press **Start** and look for Mira on Flower Bridge.

Press **Start → Academy tours** from campus to follow any of the 15 drinks through production, distribution, retail and restaurant service. [Watch the Tea tour preview](gbc/tour.gif).

![Six screenshots from the Game Boy Color game](gbc/preview.png)

## Phones and tablets

[Play and build the phone edition](mobile/README.md) · [Android](mobile/android/README.md) · [iPhone and iPad](mobile/ios/README.md)

The phone edition runs the same Game Boy Color cartridge with touch controls, sound, portrait and landscape layouts, and a local journal. Run `make -C mobile` to build the cartridge and phone player together. The player also works as an installable offline web app.

## Browser edition

Standalone copy of Sip Academy from [Sip-Stack](https://github.com/Sip-Coder/Sip-Stack/tree/494d517f4c66e6936dc90d8fe090ec64ed30a6cc/docs/campus). The original game and assets are in `docs/campus`. Shared icons and Three.js are included locally.

### Run locally

From the repository root run `python3 -m http.server 8080 --directory docs` and open [Sip Academy](http://localhost:8080/). Progress is stored in the current browser and origin.

### Offline build

With esbuild on your PATH, run `python3 tools/bundle-campus.py Academy.html` to create a self-contained copy.

### Tests

Install Python Playwright and Chromium. Set CHROME to the Chromium executable and run `python3 tools/check-valley.py` for navigation or `python3 tools/check-classics.py` for the chef mysteries.
