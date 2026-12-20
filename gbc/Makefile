GBDK_HOME ?= /opt/gbdk
LCC := $(GBDK_HOME)/bin/lcc
PYTHON ?= python3
NODE ?= node
ROM := build/SipAcademy.gbc
SRC := $(wildcard src/*.c)
ART := area0 area1 area2 area3 area4 area5 area6 area7 area8 area9 people stickers
OBJECTS := $(patsubst src/%.c,build/%.o,$(SRC)) $(addprefix build/,$(addsuffix .o,$(ART)))
HEADERS := $(wildcard src/*.h)
.PHONY: all test
all: $(ROM)

build:
	mkdir -p $@

build/art.done: $(wildcard art/*.py) | build
	$(PYTHON) art/compile.py
	touch $@

build/cards.done: cards.mjs ../docs/campus/classics.js ../docs/campus/chef-service.js ../docs/campus/world.js | build
	$(NODE) cards.mjs
	touch $@

build/%.o: src/%.c $(HEADERS) build/art.done build/cards.done
	$(LCC) -Ibuild -c -o $@ $<

$(addprefix build/,$(addsuffix .o,$(ART))): build/%.o: build/art.done
	$(LCC) -c -o $@ build/$*.c

$(ROM): $(OBJECTS) Makefile
	$(LCC) -Wl-m -Wl-j -Wm-yS -Wm-yC -Wm-ynSIPACADEMY -Wl-yt0x1B -Wm-ya1 -Wm-yo32 -o $@ $(OBJECTS)
	$(PYTHON) tests/header.py $@

test: $(ROM)
	$(PYTHON) tests/header.py $(ROM)
	$(PYTHON) tests/play.py $(ROM)
