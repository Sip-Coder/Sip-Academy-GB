#include "game.h"

static void advance(void) {
    while (!(key()&(J_A|J_B|J_START))) {}
    audio_fx(FX_CURSOR);
}
void note(const char *head,uint8_t id,const char *text) {
    header(head);
    stamp(id);
    wrap(65,text);
    display("A  Continue");
    advance();
}
void message(const char *head,const char *text) {
    header(head);
    wrap(33,text);
    display("A  Continue");
    advance();
}
uint8_t menu(uint8_t y,uint8_t count,uint8_t selected) {
    for (;;) {
        icon(16,2,9,y+16*selected,0);
        uint8_t k=key();
        if (k&J_B) return NONE;
        if (k&(J_A|J_START)) {audio_fx(FX_CONFIRM);return selected;}
        if (k&(J_UP|J_LEFT)) selected=selected?selected-1:count-1;
        if (k&(J_DOWN|J_RIGHT)) selected=(selected+1)%count;
        audio_fx(FX_CURSOR);
    }
}
uint8_t ask(const char *head,const char *text,const char *a,const char *b,const char *c) {
    header(head);
    wrap(29,text);
    band(1,10,18,6,3);
    line(19,84,a);
    line(19,100,b);
    if (c) line(19,116,c);
    display("A  Choose      B  Back");
    return menu(84,c?3:2,0);
}
uint8_t quiz(const char *head,const char *text,const char *right,const char *other,const char *last,uint8_t position) {
    const char *opts[3];
    position%=3;
    opts[position]=right;
    opts[(position+1)%3]=other;
    opts[(position+2)%3]=last;
    uint8_t n=ask(head,text,opts[0],opts[1],opts[2]);
    return n==NONE?NONE:(n==position);
}
