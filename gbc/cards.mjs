// Reuse Chef Leo's actual cases. A case and each ingredient keep separate
// entries so a player can switch orders without losing their basket.
import { writeFileSync } from 'node:fs'
import { cases } from '../docs/campus/classics.js'
import assert from 'node:assert/strict'

const at = {
  spirits:'CASK', wine:'CASK', tea:'STEEP', coffee:'STEEP', aroma:'STEEP',
  regional:'CULTURE', carbonated:'TERRACE', milk:'SOURCE', juice:'SOURCE',
  lab:'LAB', citrus:'LEMON', accessories:'INES'
}
const clean = s => s.replaceAll('’',"'").replaceAll(' · ', ', ')
  .replace('Aisle 08, ','').replace(' Tap the matching shelf or use Check clue.','')
  .normalize('NFD').replace(/[\u0300-\u036f]/g,'')
const text = s => {
  s = clean(s)
  assert.match(s,/^[ -~]+$/)
  return JSON.stringify(s)
}
const shorten = s => clean(s).replace('Alcohol-free ginger beer','0% ginger beer')
const clues=[], entries=[], recipes=[]
assert.equal(cases.length,60)
for (const c of cases) {
  const ids = []
  assert(c.items.length<=7)
  for (const [place,right,hint,a,b] of c.items) {
    assert(at[place])
    assert(clean(hint).length < 128, 'Clue must fit the hint buffer')
    const choices = [right,a,b].map(shorten)
    assert(choices.every(s=>s.length<=22))
    const value = '{'+[at[place],text(hint),...choices.map(text)].join(',')+'}'
    if (!clues.includes(value)) clues.push(value)
    ids.push(clues.indexOf(value))
  }
  assert(clean(c.name).length<=23 && clean(c.title).length<=23)
  entries.push('{'+[text(c.title), text(c.name),ids.length,'{'+ids.join(',')+'}'].join(',')+'}')
  assert(clean(c.method).length<151 && clean(c.measure).length<151)
  recipes.push('{'+[c.measure,c.method,c.glass+' / '+c.garnish].map(text).join(',')+'}')
}
assert(clues.length<256)
const array = (type,name,items) => 'static const '+type+' '+name+'[]={\n'+items.join(',\n')+'\n};\n'
writeFileSync('build/clues.h',array('Clue','clues',clues))
writeFileSync('build/orders.h',array('Order','orders',entries))
writeFileSync('build/recipes.h',array('Card','cards',recipes))
console.log(entries.length,'orders,',clues.length,'clues')
