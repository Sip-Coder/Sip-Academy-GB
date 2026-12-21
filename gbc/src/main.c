#include "tour.h"
#include "game.h"

Game game;
uint8_t held, pressed, ticks;
const char * const rooms[]={"Source Hall","Globe Library","Infusion Lab",
    "Cellar Arch","Compass Court","Citrus Garden","Riverside Stall","Flower Bridge","Dining Terrace"};
const char * const points[]={"Source tutor","Library atlas","Lab counter","Energy tutor","Grape crest",
    "Cask tutor","Ines","Split pipe","Lemon tree","Steep tutor","Chef Leo","Theo","River samples",
    "Mira","Soda tap","Culture tutor"};
const char * const goals[]={"Meet Mira","Find Chef Leo","Test the water","Read the drain",
    "Trace the channel","Inspect the pipe","Pick a lemon","Choose a brew",
    "Serve the guest","Return to Leo","Collect recipes"};
const uint8_t route[]={MIRA,LEO,SAMPLES,CELLAR,LIBRARY,PIPE,LEMON,LAB,TERRACE,LEO,NONE};

void tick(void) {
    vsync();
    audio_tick();
    uint8_t state=joypad();
    pressed=state & ~held;
    held=state;
    ++ticks;
}
uint8_t key(void) {
    do tick(); while (!pressed);
    return pressed;
}
uint8_t target(void) {
    if (game.active<60) return case_goal();
    return route[game.stage];
}
uint8_t badge_count(void) {
    uint8_t n=0;
    for (uint16_t mask=1;mask<0x8000;mask<<=1) if (game.badges&mask) ++n;
    return n;
}
uint8_t case_count(void) {
    uint8_t n=0;
    for (uint8_t i=0;i<60;++i) if (game.progress[i]==NONE) ++n;
    return n;
}

// Alternate two records. Commit the marker last so an interrupted save
// leaves the previous complete journal available.
typedef struct {uint8_t ok,revision,serial; Game data; uint16_t check;} Record;
static Record * const slots=(Record *)0xa000;
static uint8_t serial;
static uint16_t check(const Record *r) {
    uint16_t sum=0x5813;
    const uint8_t *p=&r->revision;
    for (uint8_t i=0;i<sizeof(Game)+2;++i) sum=(sum<<5)+(sum>>11)+*p++;
    return sum;
}
static uint8_t valid(const Record *r) {
    const Game *d=&r->data;
    return r->ok==0xac && r->revision==1 && r->check==check(r)
        && d->room<9 && d->x<20 && d->y>0 && d->y<18 && d->stage<=COMPLETE
        && (d->active<60 || d->active==NONE);
}
static uint8_t load(void) {
    ENABLE_RAM;
    SWITCH_RAM(0);
    uint8_t a=valid(slots),b=valid(slots+1);
    if (a || b) {
        Record *best=slots+(b && (!a || (uint8_t)(slots[1].serial-slots[0].serial)==1));
        serial=best->serial;
        memcpy(&game,&best->data,sizeof(Game));
    }
    DISABLE_RAM;
    return a||b;
}
void save(void) {
    ENABLE_RAM;
    SWITCH_RAM(0);
    Record *r=slots+((++serial)&1);
    r->ok=0;
    r->revision=1;
    r->serial=serial;
    memcpy(&r->data,&game,sizeof(Game));
    r->check=check(r);
    r->ok=0xac;
    DISABLE_RAM;
}
void travel(uint8_t dest) {
    game.room=dest;
    game.x=10;
    game.y=10;
    audio_fx(FX_TRAVEL);
    save();
}
void main(void) {
    DISPLAY_OFF;
    cpu_fast();
    SPRITES_8x16;
    SHOW_BKG;
    SHOW_SPRITES;
    audio_start();
    uint8_t saved=load();
    audio_mute(game.muted);
    show_area(9);
    while (!(key()&(J_START|J_A))) {}
    if (saved) {
        for (;;) {
            uint8_t action=ask("Sip Academy","The Cloudy Current\n\nYour field journal is saved on this cartridge.","Continue","Start over",0);
            if (action==0) break;
            if (action==1 && ask("New journal","Replace your story, all stamps and recipes?","Keep my journal","Erase and restart",0)==1) {
                saved=0;
                break;
            }
        }
    }
    if (!saved) {
        memset(&game,0,sizeof(game));
        game.active=NONE;
        game.room=7; game.x=10; game.y=14;
        audio_mute(0);
        save();
        note("The Cloudy Current",ROSE,"Meet Mira at the gold ! and press A to talk.\n\nSTART   Academy tours\nSELECT  Campus map");
    }
    play();
}
