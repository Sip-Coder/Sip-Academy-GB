#ifndef SIP_TOUR_H
#define SIP_TOUR_H
#include <stdint.h>
#include <gb/gb.h>

// Each course occupies its own bank. All pointers within a course are near.
typedef struct {
    const char *title,*body;
    uint8_t rows;
} Caption;
typedef struct {
    const char *place,*batch,*output;
    uint8_t first,art;
    uint16_t palette[4];
} Station;
typedef struct {
    const char *name;
    const Station *stops;
    const Caption *pages;
    uint8_t count,length;
} Course;

typedef struct {
    uint8_t page,previous,next,total,art,paused,batch;
    uint16_t duration;
} Player;

void tour_draw(uint8_t bank,const Course *course,Player *player);
void tour_frame(uint8_t art,uint8_t phase);
void tour_end(void);
uint8_t bookmark(uint8_t id) BANKED;
void forget_tours(void) BANKED;
uint8_t follow(uint8_t id) BANKED;
#endif
