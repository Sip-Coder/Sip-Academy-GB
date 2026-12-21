#pragma bank 6
#include "audio.h"

// Sip Academy's valley piano (docs/campus/sound.js), arranged for the APU.
// One row is a bar of 6/8. The lead, plucked accompaniment and soft bass
// use pulse 1, pulse 2 and wave. Effects borrow the lead or use noise.
enum { D3=50, E3=52, Fs3=54, G3=55, A3=57, B3=59,
       Cs4=61, D4=62, E4=64, Fs4=66, G4=67, A4=69, B4=71,
       Cs5=73, D5=74, E5=76, Fs5=78, G5=79, A5=81 };

// Pulse period registers, MIDI 40..81. Wave sounds one octave lower.
static const uint16_t pitch[] = {
    457,547,631,711,786,856,923,986,1046,1102,1155,1205,
    1253,1297,1339,1379,1417,1452,1486,1517,1547,1575,1602,1627,
    1650,1673,1694,1714,1732,1750,1767,1783,1798,1812,1825,1837,
    1849,1860,1871,1881,1890,1899
};

enum { D, Acs, Bm, Da, G, Em, Asus, A, Dend };
static const uint8_t chord[][5] = {
    {D3,A3,Fs4,A4,E5}, {49,A3,E4,A4,Cs5}, {47,Fs3,D4,A4,Fs5},
    {45,Fs3,D4,Fs4,D5}, {43,D3,B3,Fs4,A4}, {40,E3,B3,G4,D5},
    {45,E3,D4,E4,B4}, {45,E3,Cs4,E4,A4}, {D3,A3,D4,Fs4,A4}
};

typedef struct {
    uint8_t harmony;
    uint8_t lead[6]; // 0 lets the previous envelope ring out
} Bar;

static const Bar title[] = {
    {D,   {0,Fs4,0,A4,0,E5}}, {Acs, {Cs5,0,0,A4}},
    {Bm,  {A4,0,D4,0,Fs3}},   {Da,  {0,0,D4,0,0,A3}},
    {G,   {0,D3,0,B3,0,Fs4}}, {Em,  {G4,0,0,D5}},
    {Asus,{B4,0,0,D4,0,E4}},  {A,   {E4,0,0,Cs4,0,A3}},
    {D,   {A4,0,0,Fs4}},      {Acs, {0,A4,0,Cs5}},
    {Bm,  {D4,0,0,A4,0,Fs4}}, {Da,  {D4,0,0,0,E4}},
    {G,   {B3,0,D4,0,Fs4}},   {Em,  {D5,0,0,G4}},
    {Asus,{D4,0,E4,0,B4}},    {A,   {Cs4,0,0,E4,0,A4}}
};
static const Bar campus[] = {
    {D,   {Fs4,0,A4,B4,0,A4}}, {Acs, {E4,0,0,0,Cs4,E4}},
    {Bm,  {Fs4,0,D4,0,A3}},    {Da,  {0,D4,E4,Fs4}},
    {G,   {G4,0,B4,A4,0,Fs4}}, {Em,  {E4,0,0,D4,E4,G4}},
    {Asus,{A4,0,0,B4,0,A4}},   {A,   {E4,0,0,0,0,Cs4}},
    {D,   {D4,0,Fs4,A4,0,D5}}, {Acs, {Cs5,0,0,A4,0,E4}},
    {Bm,  {D4,0,0,Fs4,0,A4}},  {Da,  {0,Fs4,0,D4}},
    {Em,  {E4,0,G4,0,B4}},     {G,   {0,D5,0,B4,0,G4}},
    {A,   {E4,0,0,Cs4,0,E4}},  {Dend,{D4,0,0,0,0,A3}}
};
static const Bar dusk[] = {
    {Bm,  {0,0,Fs4,0,D4}}, {G,   {B3,0,0,0,D4}},
    {Em,  {0,G4,0,E4}},    {A,   {0,0,0,Cs4}},
    {D,   {A4,0,0,Fs4}},   {Acs, {0,E4,0,0,A3}},
    {G,   {0,B3,D4,0,G4}}, {A,   {E4}},
    {Bm,  {D4,0,0,0,A4}},  {G,   {0,0,B4,0,G4}},
    {D,   {Fs4,0,0,A4}},   {Acs, {0,0,E4}},
    {Em,  {G4,0,0,D4}},    {G,   {0,B3,0,D4,0,B3}},
    {Asus,{A3,0,0,0,E4}},  {A,   {0,Cs4}}
};
static const Bar ending[] = {
    {D,   {D4,0,Fs4,A4,0,D5}}, {G,   {0,0,B4,0,G4}},
    {D,   {Fs4,0,0,E4,0,D4}},  {A,   {E4,0,0,0,A4}},
    {Bm,  {B4,0,D5,0,Fs4}},    {G,   {G4,0,0,B4}},
    {Asus,{A4,0,E4,0,D4}},     {A,   {Cs4,0,0,E4}},
    {D,   {Fs4,0,A4,0,E5}},    {Acs, {Cs5,0,0,A4}},
    {Bm,  {D5,0,0,B4,0,A4}},   {Da,  {Fs4,0,0,D4,0,A3}},
    {Em,  {B3,0,D4,0,G4}},     {G,   {B4,0,G4,0,D4}},
    {A,   {Cs4,0,E4,A4,0,E4}}, {Dend,{D4}}
};

static const Bar * const songs[] = {title, campus, dusk, ending};
static const uint8_t tempos[] = {16, 13, 20, 15};
// 0 leaves space, 1..4 are notes above the bass in the bar's chord.
static const uint8_t picking[][6] = {
    {0,1,2,0,3,0}, {0,1,2,0,1,3}, {0,1,0,2,0,0}, {0,1,2,3,0,2}
};

typedef struct {
    uint8_t frames, note, envelope;
} Chime;
static const Chime cursor[]  = {{5,A4,0x41},{0}};
static const Chime confirm[] = {{4,D4,0x41},{7,A4,0x51},{0}};
static const Chime success[] = {{5,Fs4,0x51},{5,A4,0x51},{15,D5,0x63},{0}};
static const Chime wrong[]   = {{6,E4,0x42},{11,B3,0x43},{0}};
static const Chime water[]   = {{1,D4,0x31},{1,A4,0x41},{2,D5,0x51},{7,A5,0x31},{0}};
static const Chime victory[] = {
    {6,D4,0x62},{6,Fs4,0x62},{12,A4,0x63},{6,Fs4,0x52},
    {6,A4,0x62},{12,B4,0x63},{6,A4,0x52},{28,D5,0x65},{0}
};
static const Chime * const effects[] = {cursor,confirm,success,wrong,0,water,victory};
static const Chime *cue;
static uint8_t cue_id, cue_delay, track, bar, beat, timer, muted;

static void lead(uint8_t note, uint8_t envelope) {
    uint16_t p = pitch[note - 40];
    NR11_REG = 0x80;
    NR12_REG = envelope;
    NR13_REG = p;
    NR14_REG = 0x80 | (p >> 8);
}

static void pluck(uint8_t note) {
    uint16_t p = pitch[note - 40];
    NR21_REG = 0x40;
    NR22_REG = 0x33;
    NR23_REG = p;
    NR24_REG = 0x80 | (p >> 8);
}

static void bass(uint8_t note) {
    uint16_t p = pitch[note - 40 + 12];
    NR31_REG = 96; // hardware note-off after 160/256 s
    NR32_REG = 0x40;
    NR33_REG = p;
    NR34_REG = 0xc0 | (p >> 8);
}

static void next_beat(void) {
    const Bar *line = &songs[track][bar];
    const uint8_t *voicing = chord[line->harmony];
    uint8_t which = picking[track][beat];
    if (!beat) bass(voicing[0]);
    if (beat == 1) NR32_REG = 0x60;
    if (beat == 3 && track == MUSIC_CAMPUS && !(bar & 1)) bass(voicing[1]);
    if (beat == 4) NR32_REG = 0x60;
    if (!cue && line->lead[beat]) lead(line->lead[beat], track == MUSIC_DUSK ? 0x45 : 0x54);
    if (which && (bar != 15 || beat < 3)) pluck(voicing[which]);
    timer = tempos[track];
    if (++beat == 6) {
        beat = 0;
        bar = (bar + 1) & 15;
    }
}

static void next_chime(void) {
    cue_delay = cue->frames;
    if (!cue_delay) {
        cue = 0;
        return;
    }
    if (cue_id == FX_VICTORY) {
        if (cue == victory) bass(D3);
        if (cue == victory + 3) bass(43);
        if (cue == victory + 6) bass(D3);
        if (cue == victory + 7) pluck(Fs4);
    }
    lead(cue->note, cue->envelope);
    cue++;
}

void audio_start(void) BANKED {
    // A rounded wave with a little second harmonic for small speakers.
    static const uint8_t wave[] = {
        0x68,0xac,0xde,0xee,0xdc,0xba,0x98,0x87,
        0x76,0x65,0x54,0x43,0x32,0x21,0x12,0x34
    };
    uint8_t i;
    NR52_REG = 0;
    NR52_REG = 0x80;
    NR30_REG = 0;
    for (i = 0; i < 16; i++) AUD3WAVE[i] = wave[i];
    NR30_REG = 0x80;
    NR10_REG = 0;
    NR50_REG = 0x55;
    NR51_REG = 0xff;
    track = bar = timer = beat = muted = 0;
    cue = 0;
}

void audio_track(uint8_t id) BANKED {
    if (id == track || id > MUSIC_ENDING) return;
    track = id;
    bar = beat = timer = 0;
}

void audio_tick(void) BANKED {
    if (muted) return;
    if (cue && !--cue_delay) next_chime();
    if (cue && cue_id == FX_VICTORY) return;
    if (!timer) next_beat();
    timer--;
}

void audio_fx(uint8_t id) BANKED {
    if (muted || id > FX_VICTORY) return;
    if (id == FX_TRAVEL) {
        NR42_REG = 0x32;
        NR43_REG = 0x55;
        NR44_REG = 0x80;
        return;
    }
    // Let rewards ring through subsequent cursor and dialogue inputs.
    if (cue && (cue_id == FX_VICTORY || (cue_id == FX_SUCCESS && id < FX_SUCCESS))) return;
    cue_id = id;
    cue = effects[id];
    next_chime();
}

void audio_mute(uint8_t value) BANKED {
    muted = value;
    NR51_REG = muted ? 0 : 0xff;
    if (muted) cue = 0;
}
