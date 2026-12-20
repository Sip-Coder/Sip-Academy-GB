#pragma bank 2
#include "game.h"

static const char * const details[]={
    "The Source guild follows a drop of water from the spring to the table.",
    "Rosa keeps an old survey under glass. A garden now grows over the buried channels.",
    "The little labels show caffeine per 200 ml. The guest wants zero.",
    "The lab overlooks the high bank.",
    "A cluster of grapes marks the old cellar. The brewery next door uses barley.",
    "A row of oak barrels lines the arch.",
    "I'm Ines. Five guilds teach three walks each. Look for the tutors near the halls. Earn all 15 stamps for your cap!",
    "Soil streaks run from the citrus bed to the grate.",
    "Oil collects in a lemon's skin. Twist the peel for fragrance or press the pulp for a tart finish.",
    "Tea grows under glass.",
    "Find me under the red stripes. I have an order for you!",
    "Theo here! The green line stops all over campus. Press SELECT to ride. The gold ! marks your next clue.",
    "The sealed vials belong to Zuri from the Water Academy. Never drink your field samples.",
    "Welcome back! Try a tutor's field check. Your journal keeps the stamps for each guild.",
    "Nina is chilling the kitchen water. There'll be a guest here at sunset.",
    "Bubbles rise in the soda fountain."
};
static const uint8_t marks[]={CAP,ATLAS,POT,CAP,GRAPES,CAP,ROSE,LEAK,FRUIT,POT,BOOK,TROLLEY,VIALS,ROSE,SPRITZ,CAP};
static const char * const fizz[]={"Gentle bubbles","Lively bubbles","Brisk bubbles"};

static void done(void) {
    ++game.stage;
    save();
    audio_fx(FX_SUCCESS);
    header("Journal updated");
    stamp(marks[route[game.stage]]);
    center(68,goals[game.stage]);
    center(85,rooms[spot(route[game.stage])->room]);
    center(108,"SELECT  Campus Loop");
    display("A  Walk       SELECT  Map");
    if (key()&J_SELECT) map();
}
static uint8_t check(const char *head,const char *text,const char *a,const char *b,uint8_t correct,const char *tip) {
    for (;;) {
        uint8_t n=ask(head,text,a,b,0);
        if (n==NONE) return 0;
        if (n==correct) {audio_fx(FX_SUCCESS);return 1;}
        audio_fx(FX_WRONG);
        message("Look again",tip);
    }
}
// Spin the cellar drawing, including its westward drain, as one unit.
static uint8_t compass(void) {
    static const uint8_t px[]={76,106,76,46}, py[]={50,75,100,75};
    uint8_t turn=2;
    header("Cellar survey");
    center(30,"Turn N to the top");
    band(5,6,10,8,3);
    center(75,"+");
    display("<> Turn  A Read  B Back");
    while (1) {
        uint8_t drain=(turn+3)%4;
        icon(0,5,px[turn],py[turn],0);
        // Gold marker points along the culvert.
        if (drain&1) icon(1,2,px[drain],py[drain],drain==3?S_FLIPX:0);
        else icon(1,3,px[drain],py[drain],drain==2?S_FLIPY:0);
        uint8_t k=key();
        if (k&J_B) return 0;
        if (k&J_LEFT) turn=(turn+3)&3;
        if (k&J_RIGHT) turn=(turn+1)&3;
        if (k&J_A) {
            if (!turn) return 1;
            audio_fx(FX_WRONG);
        } else audio_fx(FX_CURSOR);
    }
}
static uint8_t survey(void) {
    header("The buried channel");
    center(30,"Trace the amber line");
    band(2,6,3,9,2);
    line(52,52,"Orchard");
    line(52,76,"Citrus");
    line(52,100,"Tea");
    band(5,9,1,2,4);
    band(6,9,11,2,4);
    // Text pixels retain contrast against the gold tracing.
    display("A  Mark bed    B  Cancel");
    uint8_t cursor=0;
    for (;;) {
        icon(0,2,38,52+cursor*24,0);
        uint8_t k=key();
        if (k&J_B) return 0;
        if (k&J_UP) cursor=(cursor+2)%3;
        if (k&J_DOWN) cursor=(cursor+1)%3;
        if (k&J_A) {
            if (cursor==1) return 1;
            audio_fx(FX_WRONG);
        } else audio_fx(FX_CURSOR);
    }
}
static uint8_t pour(void) {
    uint8_t pos=16,reverse=0;
    header("Sunset service");
    stamp(SPRITZ);
    center(66,fizz[game.fizz]);
    band(2,10,16,2,3);
    band(8,10,4,2,2);
    center(108,"Stop in the green!");
    display("A  Stop       B  Cancel");
    while (1) {
        icon(14,4,pos,84,0);
        tick();
        if (pressed&J_B) return 0;
        if (pressed&J_A) {
            if (pos>=60 && pos<92) {
                audio_fx(FX_WATER);
                return 1;
            }
            audio_fx(FX_WRONG);
        }
        if (pos>=136) reverse=1;
        if (pos<=16) reverse=0;
        pos+=reverse?-(1+game.fizz):1+game.fizz;
    }
}
void story(uint8_t id) BANKED {
    uint8_t n;
    if (game.stage==COMPLETE && id==LEO) { recipes();return; }
    if (id!=route[game.stage]) {
        if (id==PIPE && game.stage>=RETURN) note("Pipe repaired",LEAK,"A new coupling seals the leak. Soil stays in the bed. The river test is still pending.");
        else if (id==LEO && game.stage>ORDER) note("Chef Leo",SPRITZ,"A caffeine-free citrus spritz for sunset! START opens your notes. SELECT takes you to the next stop.");
        else note(points[id],marks[id],details[id]);
        return;
    }
    switch (game.stage) {
    case INTRO:
        note("Mira",ROSE,"Welcome to Sip Academy! A streak of amber just appeared in our river. Go west to Chef Leo's striped stall.");
        done();
        break;
    case ORDER:
        note("Chef Leo",SPRITZ,"One sunset spritz, no caffeine! I have kitchen water ready. Can you help Zuri investigate the river first?");
        if (ask("First shift","Join the survey and make the guest's drink?","Take the order","Explore first",0)==0) done();
        break;
    case BRIDGE:
        note("Zuri",VIALS,"More particles scatter more light. That raises turbidity, measured in NTU. We keep both vials sealed.");
        if (!check("Two samples","Upstream         2 NTU\nBridge          18 NTU\n\nWhich looks clearer?","Upstream","Bridge",0,"The lower reading means less cloudiness. Compare 2 with 18.")) return;
        if (!check("River survey","Clear at the falls. A plume joins from the east bank by a small channel. Where does it start?","At the falls","In the side channel",1,"The river stays clear down to the point where the channel meets it.")) return;
        note("Report sent",VIALS,"Clarity alone can't tell us if water is safe. The groundskeeper wants the drain plan at the cellar.");
        done();
        break;
    case ARCH:
        note("The mason's seal",GRAPES,"The old survey carries the same mark as the arch. Find the matching drain.");
        if (!check("Pick a seal","Which crop did the mason carve?","Barley","Grapes",1,"Look for a bunch of round fruit.")) return;
        if (!compass()) return;
        if (!check("Drain points west","The river is east of the cellar. Where does this drain run?","Away from the river","Toward the river",0,"West and east point in opposite directions.")) return;
        note("Cellar cleared",ATLAS,"The cellar drain goes the other way! Rosa has a garden map in the Globe Library.");
        done();
        break;
    case ARCHIVE:
        note("Rosa",ATLAS,"Put the old survey over the new map. The buried channel glows amber. Which bed lies over it?");
        if (!survey()) return;
        done();
        break;
    case SOIL:
        note("By the grate",LEAK,"A tiny stream spurts from a gap in the metal. Mud runs past the roots and into the grate.");
        if (!check("Sketch the cause","What is washing soil into the channel?","Tree roots","Split irrigation pipe",1,"Trace the stream to the gap in the pipe.")) return;
        note("Sketch delivered",LEAK,"That could explain the cloudiness. Repairs begin now. The lab will check the water.");
        done();
        break;
    case HARVEST:
        note("Blossom to fruit",FRUIT,"After the petals fall, a tiny green fruit swells. The chef has picked ripe lemons for the kitchen.");
        n=ask("Your lemon","Twist the skin for fragrant oil or squeeze the pulp for a tart bite.","Lemon peel","Lemon juice",0);
        if (n!=NONE) {game.juice=n;done();}
        break;
    case BREW:
        note("Kitchen batches",POT,"Two pots, two labels. Compare the same serving size. Our guest asked for no caffeine.");
        if (check("Per 200 ml","Black tea        42 mg\nRooibos           0 mg\n\nChoose the base.","Black tea","Rooibos",1,"The guest needs a batch marked 0 mg.")) done();
        break;
    case POUR:
        if (!check("Water for service","Nina has chilled drinking water. Zuri's samples are still sealed. Which goes in the glass?","The river sample","Kitchen water",1,"Only the kitchen water is approved for service.")) return;
        n=ask("Add the fizz",game.juice?"Rooibos and lemon juice. Pick a pour speed.":"Rooibos and lemon peel. Pick a pour speed.",fizz[0],fizz[1],fizz[2]);
        if (n==NONE) return;
        game.fizz=n;
        if (!pour()) return;
        note("Gus at sunset",SPRITZ,game.juice?"That tart lemon cuts right through the sweetness!":"I could smell the lemon before I took a sip!");
        note("Nina",LEAK,"The pipe is mended. We're still waiting for the water test. Take your recipe to Leo!");
        done();
        break;
    case RETURN:
        game.stage=COMPLETE;
        save();
        audio_track(MUSIC_ENDING);
        audio_fx(FX_VICTORY);
        note("The Cloudy Current",CUP,"One garden, two journeys. Soil went into the river. Your lemon went from blossom to glass.");
        note("Chef Leo",BOOK,"Keep this recipe. I've got 60 more mysteries under the counter. Come back or open your journal to try one!");
        break;
    }
}
