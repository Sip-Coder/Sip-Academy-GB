#pragma bank 20
#include "game.h"
#include "tour.h"
#include "walk_index.h"

// Preserve the original two save records at A000. A separate checked pair
// per academy lets unfinished walks coexist with the story and chef's cases.
static volatile uint8_t * const marks=(volatile uint8_t *)0xa100;
static void remember(uint8_t id,uint8_t value) {
    ENABLE_RAM;
    SWITCH_RAM(0);
    marks[id*2]=value;
    marks[id*2+1]=value^0xa5;
    DISABLE_RAM;
}
uint8_t bookmark(uint8_t id) BANKED {
    ENABLE_RAM;
    SWITCH_RAM(0);
    uint8_t n=marks[id*2];
    if ((marks[id*2+1]^n)!=0xa5) n=0;
    DISABLE_RAM;
    return n;
}
void forget_tours(void) BANKED {
    for (uint8_t i=0;i<15;i++) remember(i,0);
}
static void instructions(void) {
    header("Follow the batch");
    band(1,3,18,2,7);
    center(28,"Auto tour starting");
    line(12,45,"A       Next caption");
    line(12,57,"Left    Back one");
    line(12,69,"Up/Down Change station");
    line(12,81,"SELECT  Batch in / out");
    line(12,93,"START   Pause or play");
    line(12,105,"B       Save and exit");
    display("A  Start now     B  Exit");
}

// Keep the controls responsive even while a machine is moving.
uint8_t follow(uint8_t id) BANKED {
    Player p;
    memset(&p,0,sizeof(p));
    uint8_t mark=bookmark(id);
    if (mark) {
        uint8_t pick=ask("Follow the batch","An earlier tour is saved here.","Resume tour","From the beginning",0);
        if (pick==NONE) return 0;
        if (!pick) p.page=mark-1;
    }
    instructions();
    for (uint16_t i=0;i<330;i++) {
        tick();
        if (pressed&J_B) return 0;
        if (pressed&(J_A|J_START)) break;
    }
    for (;;) {
        tour_draw(21+id,courses[id],&p);
        remember(id,p.page+1);
        uint16_t time=0;
        uint8_t frame=0;
        for (;;) {
            tick();
            if (pressed&J_B) {tour_end();return 0;}
            if (pressed&J_SELECT) {p.batch^=1;break;}
            if (p.batch) {
                if (pressed&(J_A|J_START)) {p.batch=0;break;}
                continue;
            }
            if (pressed&J_START) {p.paused^=1;break;}
            if (pressed&J_UP) {
                p.page=p.previous;
                break;
            }
            if (pressed&J_DOWN) {p.page=p.next;break;}
            if (pressed&J_LEFT) {if (p.page) --p.page;break;}
            if (pressed&(J_A|J_RIGHT)) {++p.page;break;}
            if (!p.paused) {
                if (++time>=p.duration) {++p.page;break;}
                if (!(time&15)) {
                    frame=(frame+1)&3;
                    tour_frame(p.art,frame);
                }
            }
        }
        if (p.page>=p.total) {
            tour_end();
            remember(id,0);
            return 1;
        }
    }
}
