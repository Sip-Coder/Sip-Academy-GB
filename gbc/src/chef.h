#ifndef SIP_CHEF_H
#define SIP_CHEF_H
#include "game.h"
typedef struct { uint8_t spot; const char *hint,*answer,*a,*b; } Clue;
typedef struct { const char *title,*name; uint8_t count, items[7]; } Order;
typedef struct { const char *amounts,*method,*finish; } Card;
extern char hint[128],answer[25],wrong1[25],wrong2[25];
uint8_t fetch(uint8_t i,uint8_t full) BANKED;
void recipe(uint8_t n) BANKED;
#endif
