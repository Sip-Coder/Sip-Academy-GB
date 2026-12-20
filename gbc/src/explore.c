#pragma bank 1
#include "game.h"
static const uint8_t faces[]={13,NONE,NONE,14,NONE,15,11,NONE,NONE,16,12,10,NONE,9,NONE,17};
static const uint8_t tutors[]={SOURCE,CASK,STEEP,ENERGY,CULTURE};
static uint8_t facing, stride, marker, focus, phase;

static void refresh(void) {
    audio_track(game.stage>=POUR?MUSIC_DUSK:MUSIC_CAMPUS);
    show_area(game.room);
    marker=target();
    uint8_t object=2;
    for (uint8_t i=0;i<16;++i) {
        const Spot *s=spot(i);
        if (s->room==game.room && faces[i]!=NONE) {
            actor(object,faces[i],s->x*8+4,s->y*8+8,0);
            object+=2;
        }
    }
}
static void interact(void) {
    if (focus==NONE) {
        if (game.active<60) ticket();
        else if (game.stage<COMPLETE) {
            header("The Cloudy Current");
            stamp(ROSE);
            center(69,goals[game.stage]);
            center(87,rooms[spot(marker)->room]);
            center(107,"Stand near the ! mark.");
            display("SELECT  Map    A  OK");
            if (key()&J_SELECT) map();
        } else journal();
        return;
    }
    audio_fx(FX_CONFIRM);
    if (focus==marker && game.active<60) {collect();return;}
    for (uint8_t i=0;i<5;++i) if (focus==tutors[i]) {lesson(i);return;}
    story(focus);
}
static uint8_t diff(uint8_t a,uint8_t b) {return a>b?a-b:b-a;}
static void highlights(void) {
    uint8_t best=4;
    focus=NONE;
    for (uint8_t i=0;i<16;++i) {
        const Spot *s=spot(i);
        if (s->room!=game.room) continue;
        uint8_t d=diff(s->x,game.x)+diff(s->y,game.y);
        if (d<=2 && d<best) {focus=i;best=d;}
        if (i==marker || d<=2 || (ticks&32)) {
            uint8_t offset=faces[i]==NONE?10:17;
            icon(10+i,i==marker?0:1,s->x*8,s->y*8-offset-((ticks>>4)&1),0);
        } else hide_sprite(10+i);
    }
    if (focus!=NONE && focus!=marker) {
        const Spot *s=spot(focus);
        icon(26,4,s->x*8,s->y*8-(faces[focus]==NONE?10:17),0);
        hide_sprite(10+focus);
    } else hide_sprite(26);
}
static void step(int8_t dx,int8_t dy) {
    uint8_t x=game.x+dx, y=game.y+dy;
    uint8_t dest=game.room;
    if (x>=20) {
        if (y<8 || y>11 || (dx==-1?dest%3==0:dest%3==2)) return;
        dest+=dx; x=dx>0?1:18;
    }
    if (y==0 || y>17) {
        if (x<8 || x>11 || (dy==-1?dest<3:dest>5)) return;
        dest+=3*dy; y=dy>0?2:16;
    }
    if (dest!=game.room) {
        game.room=dest;
        game.x=x; game.y=y;
        refresh();
        if (walls[20*y+x]) {game.x=10;game.y=10;}
        save();
        return;
    }
    if (walls[y*20+x]) return;
    uint8_t speed=held&J_B?2:1;
    stride^=1;
    for(uint8_t i=speed;i<=8;i+=speed) {
        uint8_t f=facing;
        if (i<=6) f+=1+stride;
        actor(0,f,game.x*8+4+dx*i,game.y*8+8+dy*i,phase);
        if (i!=8) {
            tick();
            if (pressed&(J_A|J_START|J_SELECT)) break;
        }
    }
    game.x=x;game.y=y;
}
void play(void) BANKED {
    pressed=0;
    refresh();
    for (;;) {
        actor(0,facing,game.x*8+4,game.y*8+8,phase);
        highlights();
        if (pressed&(J_A|J_START|J_SELECT)) {
            if (pressed&J_START) journal();
            else if (pressed&J_SELECT) map();
            else interact();
            refresh();
        }
        tick();
        if (pressed&(J_A|J_START|J_SELECT)) continue;
        if (held&J_UP) {facing=3;phase=0;step(0,-1);}
        else if (held&J_DOWN) {facing=0;phase=0;step(0,1);}
        else if (held&J_LEFT) {facing=6;phase=S_FLIPX;step(-1,0);}
        else if (held&J_RIGHT) {facing=6;phase=0;step(1,0);}
    }
}
