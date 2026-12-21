# Sip Academy on Game Boy Color

[Get the ROM](dist/SipAcademy.gbc) · [SHA-256](dist/SipAcademy.gbc.sha256)

A streak of amber has appeared in the river. Track it upstream, read the old drain survey and serve a caffeine-free spritz before sunset. Twist a lemon peel or squeeze the fruit, then time the pour. Your choices stay in the field journal.

![The title screen, Flower Bridge, Chef Leo, Compass Court, an ingredient clue and Citrus Garden captured from the ROM](preview.png)

## Play

Download the raw `SipAcademy.gbc` file and open it in a Game Boy Color emulator. This is a 1 MiB, color-only cartridge with an MBC5 mapper and 8 KiB of battery-backed RAM. The original monochrome Game Boy cannot run it.

Press **Start** on the title screen. Walk up and left to Mira under the gold **!** on Flower Bridge and press **A**. Head west to Chef Leo at the striped stall, or press **Select** and **A** to ride there.

| Button | On campus | In the journal |
| --- | --- | --- |
| D-pad | Walk | Move the cursor |
| A | Talk or inspect nearby, check your objective elsewhere | Choose or read |
| B | Hold while walking to run | Back out of a menu |
| Start | Save and open the field journal | Confirm a menu choice |
| Select | Open the Campus Loop map | Switch books in Chef's cases |

The nine areas connect by foot. The Campus Loop starts on the next objective when you're tracking one. Use the D-pad to pick any other stop, then press A to ride.

* **Graduate from the academy.** Earn a stamp by passing each field check. All 15 tours are open from the first day. The journal shows a star for each stamp.
* **Solve Leo's mysteries.** Finish *The Cloudy Current* to open 30 alcohol-free cases and 30 classics. Select a book, then use left and right to move one case or up and down to move five. Press A to track a case. Follow ingredient clues around campus and return to Leo to identify the drink and unlock its recipe.
* **Keep your place.** Open the journal with Start before powering off. Progress also saves after travel, story milestones, field checks and successful clues. Switch cases or pause the current basket without losing ingredients. On your next visit, choose Continue. The handheld has one journal, independent of the browser save.

## Follow a batch

From campus, press **Start → Academy tours** and pick a guild, or speak to a tutor. Select a drink and press **A**. The tour starts on its own after a short control guide. It follows the same 145 stops across 15 routes as the website. Each station has an animated pixel diagram and captions explaining the work and the equipment in order. Some tools share a diagram. After distribution you follow two orders from the same lot, first to the shop or market and then to the restaurant.

| Guild | Tutor location | Academy and batch |
| --- | --- | --- |
| Source | Source Hall | Water · spring water, Juice · orange juice, Milk · whole milk |
| Cask | Cellar Arch | Wine · red wine, Beer · golden ale, Spirits · malt whisky |
| Steep | Citrus Garden | Coffee · Arabica, Tea · black tea, Kombucha · fermented tea |
| Energy | Infusion Lab | Health · citrus and ginger, Protein · pea shake, Energy · guarana |
| Culture | Dining Terrace | Carbonated · lime soda, Fermented · dry cider, Regional · agua de jamaica |

The top counter tracks your station. The left counter shows your caption within that station.

| Tour control | Action |
| --- | --- |
| Start | Pause both captions and animation, or resume |
| A or Right | Step forward one caption |
| Left | Review the previous caption |
| Up or Down | Jump to the previous or next station |
| Select | Compare what comes in and what leaves. Press again to return |
| B | Save your place and exit |

Each academy remembers its own caption. Choose **Resume tour** or **From the beginning** when you return. At the end, read the recap and press A for the field check. If you miss an answer, review the explanation and try again. Replaying a tour keeps your stamp.

![A shortened Tea tour captured from the Game Boy Color ROM](tour.gif)

## ModRetro Chromatic

This build has been tested in PyBoy. Physical Chromatic playback, cartridge writes and battery retention still need a hardware test.

On a computer connected to your Chromatic, use the ModRetro Chromatic plugin to inspect the downloaded ROM. **Live play** streams an emulated demo over USB and leaves the cartridge unchanged. For standalone play, use a compatible writable cartridge with save support and check the selected device, cartridge and ROM before choosing **Flash**. If Developer Mode is required, use the official [ModRetro Updater](https://support.modretro.com/en_us/articles/chromatic-firmware-updater-ryhoYnzCx) for activation.

**Flashing erases the selected cartridge's existing game data. Saves may be lost and the plugin makes no backup.** Preserve anything you need before authorizing a write.

## Build from source

From the repository root, install [GBDK-2020 4.5.0](https://github.com/gbdk-2020/gbdk-2020/releases/tag/4.5.0) and set `GBDK_HOME` to the directory containing `bin/lcc`. The build also uses GNU Make, Node.js 24, Python 3.12 and Pillow. Only the emulator tests require PyBoy.

```sh
cd gbc
export GBDK_HOME=/opt/gbdk
python3 -m venv build-env
. build-env/bin/activate
python -m pip install Pillow==13.0.0 pyboy==2.9.1
make -j4
make test
python tests/play.py build/SipAcademy.gbc --all
```

The compiler produces `build/SipAcademy.gbc` and its symbols. The checked-in copy lives in `dist/`. To compare a fresh build with it, run `cmp build/SipAcademy.gbc dist/SipAcademy.gbc`. To verify the download on Linux, run `(cd dist && sha256sum -c SipAcademy.gbc.sha256)`.

The art compiler checks tile limits, palettes and paths to each exit and interaction. The header test checks the mapper, checksums, DMA alignment and stack space. The PyBoy tests send button presses to a temporary copy of the game and read progress using the linker's symbols. They play the story, earn 15 stamps, solve a case in each book, restart the console and simulate an interrupted save. The tests also check each station against cartridge tile data, follow Tea automatically and restore a paused tour. The `--all` run visits every caption and plays all 60 cases. Screenshots are saved under `build/frames/`.

## How the adaptation works

The C game in `src/` uses a 160 × 144 display, banked ROM data, hardware sprites and the Game Boy sound channels. The pixel art and lettering in `art/` compile into native tiles. The soundtrack arranges the browser game's valley piano theme. The tour compiler in `tours.mjs` checks the order in `production.js` against `workshops.js`, then imports the campus notes and 285 equipment entries from the 15 guided routes. The counts include repeated tools. The art compiler in `art/tours.py` packs four-frame scenes into the cartridge. Banks 21–35 store one course each and banks 36–63 hold shared artwork. `src/lessons.h` contains the recaps and field checks. Tour bookmarks use a separate area of battery memory so the original journal format stays intact.

The build reads the original [classics](../docs/campus/classics.js) and [chef service](../docs/campus/chef-service.js) data through `cards.mjs`. It maps each ingredient to a campus character or station and packs the questions, choices, measures, methods, glassware and garnishes into ROM. The finished cartridge runs offline.
