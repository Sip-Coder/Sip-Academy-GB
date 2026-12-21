#ifndef SIP_GAME_H
#define SIP_GAME_H
#include <gb/gb.h>
#include <gb/cgb.h>
#include <stdint.h>
#include <string.h>
#include "audio.h"

typedef struct { uint8_t room,x,y; } Spot;
// Ordered as in art/world.py. Each destination is one solid cell.
enum { SOURCE, LIBRARY, LAB, ENERGY, CELLAR, CASK, INES, PIPE, LEMON,
       STEEP, LEO, THEO, SAMPLES, MIRA, TERRACE, CULTURE, NONE=255 };
enum { SPRITZ, VIALS, GRAPES, ATLAS, LEAK, FRUIT, POT, CUP, TROLLEY, CAP, BOOK, ROSE };
enum { INTRO, ORDER, BRIDGE, ARCH, ARCHIVE, SOIL, HARVEST, BREW, POUR, RETURN, COMPLETE };
typedef struct {
    uint8_t room,x,y,stage,juice,fizz,muted;
    uint16_t badges;
    uint8_t active, progress[60];
} Game;
extern Game game;
extern uint8_t held, pressed, ticks;
extern const char * const rooms[];
extern const char * const points[];
extern const char * const goals[];
extern const uint8_t route[];
const Spot *spot(uint8_t id);
void save(void);
void tick(void);
uint8_t key(void);
void show_area(uint8_t n);
void actor(uint8_t id,uint8_t frame,uint8_t x,uint8_t y,uint8_t flip);
void icon(uint8_t id,uint8_t tile,uint8_t x,uint8_t y,uint8_t flip);
void clear_objects(void);
void header(const char *name);
void line(uint8_t x,uint8_t y,const char *s);
void center(uint8_t y,const char *s);
void number(uint8_t x,uint8_t y,uint8_t n);
uint8_t wrap(uint8_t y,const char *s);
void band(uint8_t x,uint8_t row,uint8_t width,uint8_t height,uint8_t color);
void display(const char *foot);
void stamp(uint8_t id);
void note(const char *head,uint8_t id,const char *text);
void message(const char *head,const char *text);
uint8_t menu(uint8_t y,uint8_t count,uint8_t selected);
uint8_t ask(const char *head,const char *text,const char *a,const char *b,const char *c);
uint8_t quiz(const char *head,const char *text,const char *right,const char *other,const char *last,uint8_t position);
uint8_t target(void);
uint8_t badge_count(void);
uint8_t case_count(void);
void travel(uint8_t dest);
void play(void) BANKED;
void story(uint8_t id) BANKED;
void journal(void) BANKED;
void map(void) BANKED;
void lesson(uint8_t guild) BANKED;
void recipes(void) BANKED;
uint8_t case_goal(void) BANKED;
void collect(void) BANKED;
void ticket(void) BANKED;
extern uint8_t walls[360];
#endif
