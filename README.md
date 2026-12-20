# Sip Academy GB

Standalone copy of Sip Academy from [Sip-Stack](https://github.com/Sip-Coder/Sip-Stack/tree/494d517f4c66e6936dc90d8fe090ec64ed30a6cc/docs/campus). The original game and assets are in `docs/campus`. Shared icons and Three.js are included locally.

## Run locally

From the repository root run `python3 -m http.server 8080 --directory docs` and open [Sip Academy](http://localhost:8080/). Progress is stored in the current browser and origin.

## Offline build

With esbuild on your PATH, run `python3 tools/bundle-campus.py Academy.html` to create a self-contained copy.

## Tests

Install Python Playwright and Chromium. Set CHROME to the Chromium executable and run `python3 tools/check-valley.py` for navigation or `python3 tools/check-classics.py` for the chef mysteries.
