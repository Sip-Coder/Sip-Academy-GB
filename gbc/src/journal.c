#pragma bank 3
#include "game.h"
#include "tour.h"

typedef struct {const char *name,*tool,*batch,*question,*right,*other,*last,*why;} Lesson;
#include "lessons.h"
static const char * const guilds[]={"Source","Cask","Steep","Energy","Culture"};
static const uint8_t guild_icons[]={VIALS,GRAPES,POT,FRUIT,SPRITZ};
static const char * const short_name[]={"Source","Books","Lab","Cellar","Court","Garden","Stall","Bridge","Dinner"};

void map(void) BANKED {
    uint8_t t=target(),goal=t==NONE?NONE:spot(t)->room;
    uint8_t pos=goal==NONE?game.room:goal;
    for (;;) {
        header("Campus Loop");
        line(12,28,"Here");
        line(50,28,rooms[game.room]);
        for (uint8_t i=0;i<9;++i) {
            uint8_t x=1+(i%3)*6,y=5+(i/3)*3;
            band(x,y,6,2,i==pos?4:(i==goal?7:(i==game.room?2:3)));
            line(x*8+9,y*8+4,short_name[i]);
            if (i==goal) line(x*8+2,y*8+4,"!");
        }
        center(114,rooms[pos]);
        display("D-pad  A  Ride  B  Back");
        uint8_t k=key();
        if (k&(J_B|J_SELECT)) return;
        if (k&J_A) {travel(pos);return;}
        if (k&J_LEFT) pos=pos%3?pos-1:pos+2;
        if (k&J_RIGHT) pos=pos%3==2?pos-2:pos+1;
        if (k&J_UP) pos=(pos+6)%9;
        if (k&J_DOWN) pos=(pos+3)%9;
        audio_fx(FX_CURSOR);
    }
}
void lesson(uint8_t guild) BANKED {
    uint8_t base=guild*3;
    header(guilds[guild]);
    stamp(guild_icons[guild]);
    static const uint8_t tutor_rooms[]={0,3,5,2,8};
    center(67,rooms[tutor_rooms[guild]]);
    for (uint8_t i=0;i<3;++i) {
        uint8_t y=84+i*16;
        line(22,y,lessons[base+i].name);
        if (bookmark(base+i)) line(110,y,"Resume");
        else if (game.badges&(1u<<(base+i))) line(116,y,"Done");
    }
    display("A Auto tour    B Return");
    uint8_t n=menu(84,3,0);
    if (n==NONE) return;
    n+=base;
    if (!follow(n)) return;
    const Lesson *l=lessons+n;
    header(l->name);
    band(1,4,18,2,3);
    center(36,l->tool);
    wrap(55,l->batch);
    display("A  Field check   B  Exit");
    if (key()&J_B) return;
    for (;;) {
        uint8_t result=quiz(l->name,l->question,l->right,l->other,l->last,(n+1)%3);
        if (result==NONE) return;
        if (result) break;
        audio_fx(FX_WRONG);
        message("Review and retry",l->why);
    }
    uint8_t before=badge_count();
    game.badges|=1u<<n;
    save();
    audio_fx(FX_SUCCESS);
    message("Field check passed",l->why);
    if (before!=badge_count()) {
        if (before==14) {
            audio_fx(FX_VICTORY);
            note("Graduation",CAP,"Every stamp! All five guilds welcome you as a Sip Academy graduate.");
        } else {
            header("New field stamp");
            stamp(guild_icons[guild]);
            center(76,l->name);
            number(38,100,before+1);
            line(50,100,"/15 collected");
            display("A  Continue");
            key();
        }
    }
}
static void passport(void) {
    header("Academy tours");
    center(28,badge_count()==15?"Academy graduate":"Choose a guild");
    for (uint8_t i=0;i<5;++i) {
        uint8_t y=44+i*16;
        if (!(i&1)) band(1,5+i*2,18,2,3);
        line(22,y,guilds[i]);
        for (uint8_t j=0;j<3;++j)
            line(90+18*j,y,(game.badges&(1u<<(i*3+j)))?"*":"-");
    }
    display("A  Tours   B  Journal");
    uint8_t pick=menu(44,5,0);
    if (pick!=NONE) lesson(pick);
}
static void sunset(void) {
    header("Sunset spritz");
    stamp(SPRITZ);
    center(66,"Chilled kitchen water");
    center(79,"Caffeine-free rooibos");
    center(92,game.juice?"Tart lemon juice":"Fragrant lemon peel");
    center(105,game.fizz==0?"Gentle bubbles":(game.fizz==1?"Lively bubbles":"Brisk bubbles"));
    display("A  Close");
    key();
}
void journal(void) BANKED {
    uint8_t pos=0;
    save();
    for (;;) {
        header("Field journal");
        band(1,3,18,2,3);
        center(28,game.active<60?"Chef's case":goals[game.stage]);
        line(21,44,game.active<60?"Current basket":(game.stage==COMPLETE?"Sunset recipe":"Story clue"));
        line(21,60,"Campus Loop");
        line(21,76,"Academy tours");
        number(104,76,badge_count());
        line(116,76,"/15");
        line(21,92,"Chef's cases");
        number(104,92,case_count());
        line(116,92,"/60");
        line(21,108,game.muted?"Sound  off":"Sound  on");
        display("Saved     A Pick  B Exit");
        pos=menu(44,5,pos);
        switch(pos) {
        case 0:
            if (game.active<60) {
                uint8_t choice=ask("Current basket","Put your case on hold to explore on your own. Leo keeps your clues.","See my next clue","Pause case",0);
                if (choice==1) {
                    game.active=NONE;
                    save();
                } else if (choice==0) ticket();
            } else if (game.stage==COMPLETE) sunset();
            else {
                uint8_t t=target();
                header("The Cloudy Current");
                stamp(ROSE);
                center(68,goals[game.stage]);
                center(85,points[t]);
                center(103,rooms[spot(t)->room]);
                display("A  Map       B  Close");
                if (key()&J_A) map();
            }
            return;
        case 1: map();return;
        case 2: passport();break;
        case 3:
            if (game.stage==COMPLETE) {recipes();return;}
            note("Chef's cases",BOOK,"Finish The Cloudy Current to open all 60 mysteries. Your first recipe is the sunset spritz.");
            break;
        case 4: game.muted^=1;audio_mute(game.muted);save();break;
        default: return;
        }
    }
}
