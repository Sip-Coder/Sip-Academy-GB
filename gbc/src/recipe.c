#pragma bank 5
#include "chef.h"
#include "recipes.h"
void recipe(uint8_t n) BANKED {
    const Card *c=cards+n;
    message("One serving",c->amounts);
    message("Method",c->method);
    message("Glass and garnish",c->finish);
}
