#ifndef SIP_AUDIO_H
#define SIP_AUDIO_H

#include <gb/gb.h>

enum { MUSIC_TITLE, MUSIC_CAMPUS, MUSIC_DUSK, MUSIC_ENDING };
enum { FX_CURSOR, FX_CONFIRM, FX_SUCCESS, FX_WRONG, FX_TRAVEL, FX_WATER, FX_VICTORY };

void audio_start(void) BANKED;
void audio_tick(void) BANKED;
void audio_track(uint8_t id) BANKED;
void audio_fx(uint8_t id) BANKED;
void audio_mute(uint8_t muted) BANKED;

#endif
