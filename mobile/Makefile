PYTHON ?= python3
.PHONY: all packaged test android
# One compile supplies the cartridge and the phone player.
all:
	$(MAKE) -C ../gbc
	$(PYTHON) build.py --rom ../gbc/build/SipAcademy.gbc

packaged:
	$(PYTHON) build.py

android: all
	$(PYTHON) android/build.py

test: all
	node tests/player.cjs
