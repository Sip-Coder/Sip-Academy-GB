#include "tour.h"
#include "plates.h"
#include "game.h"
#include "areas.h"
#include "type.h"

extern const uint8_t cast[], stickers[], journal_map[];

// General DMA, length in 16-byte blocks. Keep the LCD on after boot.
// The journal turns in strips of up to 64 tiles per VBlank (2048 dots).
// Switching between scenery and paper goes through the dark ink color.
// The build checks the alignment of the ROM tables used here.
static void dma(const uint8_t *source,uint16_t dest,uint8_t blocks) {
    HDMA1_REG=(uint16_t)source>>8;
    HDMA2_REG=(uint8_t)(uint16_t)source;
    HDMA3_REG=(dest>>8)&31;
    HDMA4_REG=(uint8_t)dest;
    HDMA5_REG=blocks-1;
}
static uint8_t on_page;
static void curtain(void) {
    static const uint16_t navy[32]={
#define DARK RGBHTML(0x14263d)
#define ROW DARK,DARK,DARK,DARK
        ROW,ROW,ROW,ROW,ROW,ROW,ROW,ROW
    };
    clear_objects();
    vsync();
    set_bkg_palette(0,8,navy);
}

extern const uint16_t obj_pal[], sticker_colors[];
const Spot *spot(uint8_t id) { return spots+id; }
uint8_t walls[360];

void clear_objects(void) {
    for (uint8_t i=0;i<40;++i) hide_sprite(i);
}
// x,y are screen pixels at the actor's centre and feet.
void actor(uint8_t id,uint8_t frame,uint8_t x,uint8_t y,uint8_t flip) {
    uint8_t tile=frame*4,attr=actor_pal[frame]|flip;
    set_sprite_tile(id,tile+(flip?2:0));
    set_sprite_prop(id,attr);
    move_sprite(id,x,y);
    ++id;
    set_sprite_tile(id,tile+(flip?0:2));
    set_sprite_prop(id,attr);
    move_sprite(id,x+8,y);
}
void icon(uint8_t id,uint8_t tile,uint8_t x,uint8_t y,uint8_t flip) {
    set_sprite_tile(id,72+tile*2);
    set_sprite_prop(id,7|flip);
    move_sprite(id,x+8,y+((flip&S_FLIPY)?8:16));
}

static void hud(uint8_t title) {
    uint8_t row[20];
    const char *s=title?"PRESS START":rooms[game.room];
    uint8_t len=strlen(s),x=(20-len)/2;
    memset(row,0,20);
    for (uint8_t i=0;i<len;++i) row[x+i]=s[i]-32;
    if (title) {row[x-2]='}'-32; row[x+len+1]='{'-32;}
    else {
        uint8_t t=target();
        if (t!=NONE) {
            uint8_t goal=spots[t].room;
            if (goal==game.room) row[19]='!'-32;
            else if (goal%3!=game.room%3) row[19]=(goal%3<game.room%3?'<':'>')-32;
            else row[19]=(goal<game.room?'^':'v')-32;
        }
    }
    uint8_t y=title?15:0;
    set_bkg_tiles(0,y,20,1,row);
    VBK_REG=1;
    memset(row,title?8:15,20);
    set_bkg_tiles(0,y,20,1,row);
    if (title) {
        set_1bpp_colors(3,0);
        set_bkg_1bpp_data(0,96,typeface);
    }
    VBK_REG=0;
}
void show_area(uint8_t n) {
    const Area *a=&areas[n];
    uint8_t old=CURRENT_BANK;
    SWITCH_ROM(10+n);
    if (n!=9) memcpy(walls,a->walls,360);
    if (n==9) clear_objects();
    else curtain();
    on_page=0;
    SWITCH_ROM(8);
    if (n==9) dma(cast,0x8000,OBJ_TILES);
    set_sprite_palette(0,8,obj_pal);
    SWITCH_ROM(10+n);
    for (uint16_t i=0;i<a->size;i+=64) {
        uint16_t left=a->size-i;
        VBK_REG=(i>=256);
        if (n!=9) vsync();
        dma(a->gfx+i*16,0x8800+(i%256)*16,left>64?64:left);
    }
    VBK_REG=0;
    if (n!=9) vsync();
    dma(a->map,0x9800,36);
    VBK_REG=1;
    dma(a->attr,0x9800,36);
    VBK_REG=0;
    hud(n==9);
    if (n!=9) vsync();
    set_bkg_palette(0,8,a->pal);
    SWITCH_ROM(old);
    DISPLAY_ON;
}

// The journal writes glyphs into the low bitplane. This avoids doing
// software conversion to 2bpp while the screen is blanked.
static uint8_t canvas[360*16+32*18+15];
static uint8_t *bits,*attrs,illustration;
static const uint16_t colors[]={
#define INK RGBHTML(0x14263d)
#define CREAM RGBHTML(0xfff4d2)
#define TEAL RGBHTML(0x156058)
#define GOLD RGBHTML(0xffc65a)
    CREAM,INK,0,0, INK,GOLD,0,0, TEAL,CREAM,0,0,
    RGBHTML(0xf4dca3),INK,0,0, GOLD,INK,0,0, INK,CREAM,0,0,
    RGBHTML(0xa13c41),CREAM,0,0, RGBHTML(0xbbe6b4),INK,0,0
};
void band(uint8_t x,uint8_t row,uint8_t width,uint8_t height,uint8_t color) {
    while (height--) {
        if (row>=18 || x+width>20) return;
        for(uint8_t i=0;i<width;++i) {
            uint16_t pos=row*32+x+i;
            attrs[pos]=color+(row>12 || (row==12 && x+i>=16)?8:0);
        }
        ++row;
    }
}
static void glyph(uint8_t x,uint8_t y,uint8_t ch) {
    if (x>155 || y>137 || ch<32 || ch>=128) return;
    uint8_t *p=bits+(uint16_t)(y>>3)*320+2*((x&248)+(y&7));
    const uint8_t *g=typeface+((uint16_t)(ch-32)<<3);
    uint8_t shift=x&7;
    for (uint8_t j=0;j<7;++j) {
        uint8_t row=*g++;
        *p|=row>>shift;
        if (shift>3) p[16]|=row<<(8-shift);
        p+=2;
        if (!(++y&7)) p+=304;
    }
}
void line(uint8_t x,uint8_t y,const char *s) {
    while (*s && x<=155) { glyph(x,y,*s++); x+=6; }
}
void center(uint8_t y,const char *s) {
    uint8_t n=strlen(s);
    line(n<26?80-n*3:2,y,s);
}
void number(uint8_t x,uint8_t y,uint8_t n) {
    glyph(x,y,'0'+n/10);
    glyph(x+6,y,'0'+n%10);
}
uint8_t wrap(uint8_t y,const char *s) {
    uint8_t x=11;
    while (*s) {
        uint8_t len=0;
        while (s[len] && s[len]!=' ' && s[len]!='\n') ++len;
        if (x>11 && x+len*6>149) { y+=10; x=11; }
        while (len--) {glyph(x,y,*s++);x+=6;}
        if (*s=='\n') {y+=10;x=11;++s;}
        else if (*s) {x+=6;++s;}
    }
    return y;
}
void header(const char *name) {
    illustration=NONE;
    bits=(uint8_t *)(((uint16_t)canvas+15)&0xfff0);
    attrs=bits+5760;
    memset(bits,0,5760+32*12+16);
    memset(attrs+32*12+16,8,32*6-16);
    band(0,0,20,3,1);
    band(0,16,20,2,2);
    band(0,3,1,13,3);
    band(19,3,1,13,3);
    if (!name) return;
    center(8,name);
    if (strlen(name)<=21) {glyph(6,8,'+');glyph(149,8,'+');}
}
void stamp(uint8_t id) { illustration=id; }
void display(const char *foot) {
    center(132,foot);
    if (on_page) clear_objects();
    else curtain();
    for (uint16_t i=0;i<360;i+=64) {
        VBK_REG=(i>=256);
        vsync();
        dma(bits+i*16,0x8800+(i%256)*16,i==320?40:64);
    }
    VBK_REG=0;
    uint8_t original=CURRENT_BANK;
    SWITCH_ROM(8);
    vsync();
    dma(journal_map,0x9800,36);
    VBK_REG=1;
    dma(attrs,0x9800,36);
    VBK_REG=0;
    SWITCH_ROM(original);
    vsync();
    if (!on_page) set_bkg_palette(0,8,colors);
    on_page=1;
    if (illustration!=NONE) {
        uint8_t old=CURRENT_BANK;
        SWITCH_ROM(9);
        vsync();
        dma(stickers+(uint16_t)illustration*256,0x8580,16);
        set_sprite_palette(6,1,sticker_colors+illustration*4);
        SWITCH_ROM(old);
        for (uint8_t i=0;i<8;++i) {
            set_sprite_tile(i,88+i*2);
            set_sprite_prop(i,6);
            move_sprite(i,72+(i/2)*8,45+(i%2)*16);
        }
    }
}

// Only the 14 x 5 workshop tiles change between frames. At CGB double
// speed the five short transfers fit in one VBlank. All source tables
// start on 16-byte boundaries, checked in tests/header.py.
static const uint8_t *picture(uint8_t art,uint8_t phase) {
    uint8_t bank=art/3;
    SWITCH_ROM(36+bank);
    return plates[bank]+((art%3)*4+phase)*1120u;
}
void tour_frame(uint8_t art,uint8_t phase) {
    uint8_t old=CURRENT_BANK;
    const uint8_t *src=picture(art,phase);
    vsync();
    for (uint8_t y=0;y<5;++y) {
        dma(src,0x8800+63*16+y*320,14);
        src+=224;
    }
    SWITCH_ROM(old);
}
void tour_end(void) {
    vsync();
    set_bkg_palette(6,1,colors+24);
}

// This code stays in bank zero while swapping course, art and journal banks.
void tour_draw(uint8_t bank,const Course *c,Player *p) {
    uint8_t old=CURRENT_BANK;
    SWITCH_ROM(bank);
    p->total=c->length;
    if (p->page>=p->total) p->page=0;
    uint8_t i=0;
    while (i+1<c->count && c->stops[i+1].first<=p->page) ++i;
    const Station *s=c->stops+i;
    const Caption *a=c->pages+p->page;
    p->previous=i?s[-1].first:0;
    p->next=i+1<c->count?s[1].first:p->total;
    p->art=s->art;
    header(NULL);
    line(6,3,c->name);
    line(74,3,p->batch?"LOT":p->paused?"HOLD":"AUTO");
    number(124,3,i+1);
    line(136,3,"/");
    number(142,3,c->count);
    center(15,s->place);
    band(0,3,20,5,2);
    band(3,3,14,5,6);
    // Number the captions within this stop, separate from the station count.
    number(6,33,p->page-s->first+1);
    line(9,41,"/");
    number(6,49,p->next-s->first);
    line(146,40,p->paused||p->batch?"=":">");
    if (p->batch) {
        band(1,8,18,1,4);
        band(1,12,18,1,7);
        line(11,65,"IN");
        wrap(74,s->batch);
        line(11,97,"OUT");
        wrap(106,s->output);
    } else {
        uint8_t y=67;
        if (a->rows) {
            band(1,8,18,a->rows==1?2:3,4);
            wrap(a->rows==1?69:67,a->title);
            y=a->rows==1?81:91;
        }
        wrap(y,a->body);
        p->duration=110+4u*(strlen(a->title)+strlen(a->body));
    }
    const uint8_t *src=picture(p->art,0);
    for (uint8_t row=0;row<5;++row) {
        memcpy(bits+63*16+row*320,src,224);
        src+=224;
    }
    SWITCH_ROM(bank);
    display(p->batch?"SELECT  Return   B  Exit":p->paused?"START Play   A Step  B Out":"A Next  START Hold  B Out");
    vsync();
    set_bkg_palette(6,1,s->palette);
    SWITCH_ROM(old);
}
