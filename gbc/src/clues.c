#pragma bank 7
#include "chef.h"
#include "clues.h"

char hint[128],answer[25],wrong1[25],wrong2[25];
uint8_t fetch(uint8_t i,uint8_t full) BANKED {
    const Clue *c=clues+i;
    if (full) {
        strcpy(hint,c->hint);
        strcpy(answer,c->answer);
        strcpy(wrong1,c->a);
        strcpy(wrong2,c->b);
    }
    return c->spot;
}
