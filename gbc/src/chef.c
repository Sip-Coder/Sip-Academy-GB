#pragma bank 4
#include "chef.h"
#include "orders.h"

static uint8_t next(uint8_t i) {
    const Order *c=orders+i;
    uint8_t n=game.progress[i];
    return n<c->count?fetch(c->items[n],0):LEO;
}
uint8_t case_goal(void) BANKED {return next(game.active);}

static void slip(uint8_t i) {
    const Order *c=orders+i;
    uint8_t n=game.progress[i], goal=next(i);
    header(c->title);
    line(12,32,"Basket");
    number(58,32,n);
    line(70,32,"/");
    number(76,32,c->count);
    if (n<c->count) {
        fetch(c->items[n],1);
        wrap(49,hint);
    } else center(63,"Name it at the stall!");
    band(1,12,18,4,3);
    center(101,points[goal]);
    center(114,rooms[spot(goal)->room]);
}
void ticket(void) BANKED {
    slip(game.active);
    display("A  Walk      SELECT  Map");
    if (key()&J_SELECT) map();
}
static void card(uint8_t i) {
    header(orders[i].name);
    stamp(BOOK);
    center(72,orders[i].title);
    center(94,"Chef Leo's recipe");
    display("A  Read         B  Back");
    if (key()&J_A) recipe(i);
}
void collect(void) BANKED {
    uint8_t i=game.active,n=game.progress[i],pos=(i+n*2+1)%3;
    const Order *c=orders+i;
    uint8_t result;
    if (n<c->count) {
        fetch(c->items[n],1);
        result=quiz(c->title,hint,answer,wrong1,wrong2,pos);
    } else {
        header("Name the drink");
        for (uint8_t j=0;j<n;++j) {
            fetch(c->items[j],1);
            center(34+j*12,answer);
        }
        display("A  Guess      B  Back");
        if (key()&J_B) return;
        uint8_t start=i<30?0:30;
        result=quiz("Chef Leo",c->title,c->name,orders[start+(i+1)%30].name,
            orders[start+(i+7)%30].name,pos);
    }
    if (result==NONE) return;
    if (!result) {
        audio_fx(FX_WRONG);
        message("Leo's hint",n<c->count?"Read the clue once more. You're looking for a different item.":"Match your basket to the name. Try again!");
        return;
    }
    if (n<c->count) {
        audio_fx(FX_SUCCESS);
        ++game.progress[i];
        save();
        header("In your basket");
        stamp(BOOK);
        center(68,answer);
        center(90,"Next stop");
        center(106,rooms[spot(next(i))->room]);
        display("A  Next clue    B  Walk");
        if (key()&J_A) ticket();
    } else {
        game.active=NONE;
        game.progress[i]=NONE;
        save();
        audio_fx(FX_VICTORY);
        card(i);
        if (case_count()==60) note("Master of service",CUP,"You solved every one of Leo's 60 mysteries. The entire recipe book is yours!");
    }
}
void recipes(void) BANKED {
    uint8_t i=game.active<60?game.active:30;
    for (;;) {
        const Order *c=orders+i;
        uint8_t n=game.progress[i];
        header(i<30?"Classic mysteries":"Alcohol-free cases");
        stamp(BOOK);
        line(47,66,"<");
        number(61,66,i%30+1);
        line(73,66,"/30  >");
        center(82,n==NONE?c->name:c->title);
        center(96,n==NONE?"Recipe unlocked":(i==game.active?"In progress":(n?"Basket saved":"Unsolved")));
        band(1,14,18,2,3);
        center(116,"SELECT  Change book");
        display("<> Case  A Open  B Back");
        uint8_t k=key(),start=i<30?0:30;
        if (k&J_B) return;
        if (k&J_SELECT) i=(i+30)%60;
        if (k&J_LEFT) i=start+(i+29)%30;
        if (k&J_RIGHT) i=start+(i+1)%30;
        if (k&J_UP) i=start+(i+25)%30;
        if (k&J_DOWN) i=start+(i+5)%30;
        if (k&J_A) {
            if (n==NONE) card(i);
            else {
                slip(i);
                display("A  Track case    B  Back");
                if (key()&J_A) {
                    game.active=i;
                    save();
                    return;
                }
            }
        }
        audio_fx(FX_CURSOR);
    }
}
