// Exercise the actual player with touch input and an initially empty journal.
// Use a temporary browser profile and a random localhost port.
const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const http = require('node:http')
const { chromium } = require('playwright')
const root = path.resolve(__dirname, '../build')
const contentTypes = { '.html': 'text/html', '.js': 'text/javascript', '.png': 'image/png',
  '.css': 'text/css', '.webmanifest': 'application/manifest+json' }
const server = http.createServer((req, res) => {
  const { pathname } = new URL(req.url, 'http://localhost')
  const file = path.resolve(root, '.' + (pathname.endsWith('/') ? pathname + 'index.html' : pathname))
  if (!file.startsWith(root + path.sep) || !fs.existsSync(file)) return res.writeHead(404).end()
  res.setHeader('Content-Type', contentTypes[path.extname(file)] || 'application/octet-stream')
  fs.createReadStream(file).pipe(res)
})

async function test(browser, url) {
  const context = await browser.newContext({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true })
  const page = await context.newPage()
  const errors = []
  page.on('pageerror', error => errors.push(error.message))
  const launch = async () => {
    await page.goto(url + '/www/')
    await page.waitForSelector('.running', { timeout: 12000 })
  }
  const pixels = () => page.locator('canvas').evaluate(c => c.toDataURL())
  const save = () => page.evaluate(() => Array.from(atob(localStorage.getItem('sip-academy.sram')), x => x.charCodeAt(0)))
  const button = name => page.locator('[data-key="' + name + '"]')
  async function press(sequence) {
    for (const name of sequence.split(' ')) {
      await button(name).tap()
      await page.waitForTimeout(410)
    }
  }
  await launch()
  await page.evaluate(() => navigator.serviceWorker.ready)
  const title = await pixels()
  assert.ok(title.length > 3000)
  await press('start A')
  assert.notEqual(await pixels(), title)
  assert.equal((await save()).length, 8192)
  assert.deepEqual((await save()).slice(256,286), Array(30).fill(0), 'All 15 tour bookmarks start empty')
  await press('start down down A A A A start down A')
  const before = await pixels()
  const bookmark = (await save())[256]
  assert.ok(bookmark > 1 && bookmark < 80)
  await press('select')
  assert.notEqual(await pixels(), before)
  await press('select')
  assert.equal(await pixels(), before)
  console.log('Started Water, paused, moved to another station and compared inputs and outputs')

  await context.setOffline(true)
  await launch()
  await press('start A start down down A A A A A start')
  assert.equal((await save())[256], bookmark)
  assert.equal(await pixels(), before)
  await page.setViewportSize({width: 844, height: 390})
  await page.waitForSelector('#shell.wide')
  assert.equal(await pixels(), before)
  await page.locator('#sound').tap()
  assert.equal(await page.locator('#sound').getAttribute('aria-label'), 'Enable audio')
  await page.locator('#pause').tap()
  await page.waitForSelector('dialog[open]')
  await page.locator('#resume').tap()
  await press('B B')
  console.log('Offline reboot restored the exact caption, then rotated, muted and resumed')

  // Send real concurrent touch points. Drag the D-pad while still holding B.
  const cdp = await context.newCDPSession(page)
  const center = async (name, id) => {
    const {x,y,width,height} = await button(name).boundingBox()
    return {x:x+width/2, y:y+height/2, id}
  }
  const points = [await center('B',1),await center('up',2)]
  const dispatch = (type,touchPoints) => cdp.send('Input.dispatchTouchEvent',{type,touchPoints})
  await dispatch('touchStart',points)
  assert.equal(await page.locator('.pressed').count(),2)
  points[1] = await center('left',2)
  await dispatch('touchMove',points)
  await page.waitForSelector('[data-key="left"].pressed')
  assert.equal(await page.locator('[data-key="B"].pressed').count(),1)
  await dispatch('touchEnd',[])
  assert.equal(await page.locator('.pressed').count(),0)
  await press('select B')
  await page.keyboard.press('Enter')
  await page.waitForTimeout(360)
  const journal = await pixels()
  await page.keyboard.press('KeyX')
  await page.waitForTimeout(360)
  assert.notEqual(await pixels(),journal)
  assert.equal(await page.locator('#warning').isVisible(), false)
  console.log('Multi-touch, D-pad sliding, release, map and keyboard controls passed')

  for (const [width,height] of [[320,545],[375,650],[414,896],[744,360],[1024,768],[1366,1024]]) {
    await page.setViewportSize({width,height})
    await page.waitForTimeout(120)
    const ok = await page.locator('canvas, .toolbar button, [data-key]').evaluateAll(els => els.every(el => {
      const rect = el.getBoundingClientRect()
      const hit = document.elementFromPoint(rect.x+rect.width/2,rect.y+rect.height/2)
      return rect.x>=0 && rect.y>=0 && rect.bottom<=innerHeight && rect.right<=innerWidth &&
        (el.tagName==='CANVAS'||el.contains(hit))
    }))
    assert.ok(ok,'Usable controls at '+width+'x'+height)
  }
  await context.setOffline(false)
  await page.goto(url+'/SipAcademy.html')
  await page.waitForSelector('.running')
  assert.equal(await pixels(),title)
  assert.deepEqual(errors,[])
  console.log('Compact and tablet layouts and single-file player passed')
  await context.close()
}

async function run() {
  await new Promise(resolve => server.listen(0,'127.0.0.1',resolve))
  let browser
  try {
    browser = await chromium.launch({executablePath: process.env.CHROME || undefined})
    await test(browser,'http://127.0.0.1:'+server.address().port)
  } finally {
    await browser?.close()
    server.close()
  }
}
run().catch(error => {console.error(error); process.exitCode=1})
