// Read the same itinerary and in-order equipment as the campus Follow button.
// Do not substitute Atlas alternatives for the tools on the selected batch.
import {writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import {products} from '../docs/campus/products.js'
import {lines} from '../docs/campus/production.js'
import {routes} from '../docs/campus/workshops.js'
import {toolsAt} from '../docs/campus/line-tools.js'
import {lookup} from '../docs/campus/world.js'
import {marketFeature} from '../docs/campus/terrace-market.js'

// Badge bits and the journal both follow this order.
const ids='water juice milk wine beer spirits coffee tea kombucha health protein energy carbonated fermented regional'.split(' ')
// These labels in the web walk have no matching atlas record.
const notes={
  'Covered spring collector':'A cover keeps leaves and rain from falling into the spring intake.',
  'Bottle opener':'Lift the cap without touching the pouring lip. Check the rim before pouring.',
  'Fruit sorting belt':'The belt spreads the fruit so workers can remove damaged oranges before washing.',
  'Juice glass':'Turn the chilled bottle gently to lift pulp before pouring into a clean glass.',
  'Keg weighing platform':'Compare the full weight with the empty keg to check how much ale went in.',
  'Cask sample glasses':'Compare small samples side by side before blending the casks.',
  'Coffee sizing screen':'Small beans fall through the holes. Large beans stay on the screen.',
  'Leaf strainer':'The mesh lets the tea through and holds back the wet leaves.',
  'Covered tea bin':'A lid keeps dry leaves away from dust and moisture before brewing.',
  'Serving glass':'Pour a chilled serving into a clean glass. Check its color and aroma.',
  'Citrus wash tray':'Water rinses soil from the peel before the fruit is cut.',
  'Ginger slicer':'Thin slices expose more surface for the water to draw out flavor.',
  'Guarana seed tray':'Inspect the seeds on the tray and check the lot against its supplier record.',
  'Supplier extraction vessel':'The supplier draws soluble compounds from the seeds and measures the caffeine in the extract.',
  'Lot coder':'The code links each bottle to the batch and its quality records.',
  'Tilted glass':'Pour down the inside wall to limit splashing and hold on to more bubbles.',
  'Vented cider tank':'A vent lets carbon dioxide escape as yeast turns apple sugars into alcohol.',
  'Cider glass':'Serve the still cider in a clean glass. Look for clarity and smell the apple aroma.'
}
function clean(s){
  assert.ok(s)
  const v=s.replaceAll('Dissolved-carbon-dioxide','Dissolved CO2').normalize('NFD').replace(/[\u0300-\u036f]/g,'').replaceAll('₂','2')
    .replace(/[–—·]/g,'-').replace(/[’‘]/g,"'").replace(/[“”]/g,'"')
    .replace(/\s+/g,' ').trim()
  assert.match(v,/^[ -~]+$/)
  return v
}
function wrap(s){
  const rows=['']
  for(const word of clean(s).split(' ')){
    assert.ok(word.length<=23,word)
    if(rows.at(-1).length+word.length+1>23) rows.push(word)
    else rows[rows.length-1]+=(rows.at(-1)?' ':'')+word
  }
  return rows
}
// Prefer a sentence break to an orphaned final line on a small screen.
function pages(s,limit){
  const rows=wrap(s)
  if(rows.length<=limit)return [rows]
  let split=Math.ceil(rows.length/Math.ceil(rows.length/limit))
  for(const match of clean(s).matchAll(/[.!?] /g)){
    const first=clean(s).slice(0,match.index+1),rest=clean(s).slice(match.index+2)
    if(wrap(first).length<=limit&&wrap(rest).length<=limit)return [wrap(first),wrap(rest)]
  }
  return [rows.slice(0,split),...pages(rows.slice(split).join(' '),limit)]
}
const tours=ids.map(id=>{
  const stages=lines[id]
  assert.deepEqual(routes[id],stages.map(s=>s.id))
  const stops=stages.map(({id:stop,input,output,note})=>{
    const market=stop==='trade-retail'&&marketFeature(id)
    const place=market?'Terrace Market':clean(lookup[stop].name)
    assert.ok(place.length<=25)
    const panels=pages(note,6).map(body=>({title:[],body}))
    const tools=toolsAt(id,stop)
    assert.ok(tools.length)
    for(const {station,label,local} of tools){
      const title=wrap(station?.title||label)
      const detail=local?station.demoSteps.join(' '):station?.description||notes[label]
      assert.ok(title.length<=2)
      for(const body of pages(detail,6-title.length))panels.push({title,body})
    }
    return {stop,place,panels,input:wrap(input),output:wrap(output),tools:tools.length}
  })
  const product=products[id]
  stops[0].panels.unshift({title:wrap(product.product),body:wrap(product.start)})
  return {id,name:clean(lookup[id].name),stops}
})
const stops=tours.flatMap(t=>t.stops)
console.log(tours.length,'academies,',stops.length,'stops,',stops.reduce((s,t)=>s+t.tools,0),'tools')
writeFileSync('build/tours.json',JSON.stringify(tours))
