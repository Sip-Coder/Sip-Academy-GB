/* global Binjgb, cartridge */
'use strict'
const $ = selector => document.querySelector(selector)
const viewport = $('#viewport')
const shell = $('#shell')
const guide = $('#guide')
const pad = $('.pad')
const display = $('canvas').getContext('2d', {alpha: false})
const controls = new Map([...document.querySelectorAll('[data-key]')].map(b => [b.dataset.key, b]))
const keys = {
  ArrowLeft: 'left', ArrowRight: 'right', ArrowUp: 'up', ArrowDown: 'down',
  KeyZ: 'A', KeyX: 'B', Enter: 'start', ShiftLeft: 'select', ShiftRight: 'select'
}

// Use the usable screen excluding notches. The faceplate stays the same
// shape, while the grips extend down or out to the sides.
function fit() {
  const {clientWidth: w, clientHeight: h} = viewport
  if (!w || !h) return
  const touch = matchMedia('(pointer: coarse)').matches
  const wide = w / h > 1.35 && (h < 540 || touch)
  const unit = wide ? Math.min(w / 758, h / 446, 1.8) : Math.min(w / 400, h / (touch ? 692 : 748), 1.4)
  document.documentElement.style.fontSize = unit + 'px'
  shell.classList.toggle('wide', wide)
  const width = wide ? Math.min(970, w / unit) : 400
  shell.style.width = width + 'rem'
  shell.style.height = (wide ? 446 : Math.min(835, h / unit)) + 'rem'
  // Some WebViews enforce a minimum font size even on the root element.
  const measured = shell.offsetWidth
  shell.style.transform = measured > width * unit + 1 ? 'scale(' + width * unit / measured + ')' : ''
}
fit()
new ResizeObserver(fit).observe(viewport)

const RAM_KEY = 'sip-academy.sram'
const MUTE_KEY = 'sip-academy.muted'
const toBytes = str => Uint8Array.from(atob(str), ch => ch.charCodeAt(0))
function readLocal(key) {
  try { return localStorage.getItem(key) }
  catch { $('#warning').hidden = false }
}

// Persist the cartridge's 8 KiB battery memory, independent of the ROM
// revision. Only write on SRAM changes, including tour bookmarks.
function battery(m, e) {
  const file = m._ext_ram_file_data_new(e)
  const bytes = new Uint8Array(m.HEAPU8.buffer, m._get_file_data_ptr(file), m._get_file_data_size(file))
  let prior = readLocal(RAM_KEY)
  if (prior) {
    const save = toBytes(prior)
    if (save.length !== bytes.length) throw Error('Your saved journal has an unexpected size.')
    bytes.set(save)
  } else {
    // Binjgb randomizes power-on RAM. Two random bytes can look like a
    // valid bookmark, so give a fresh installation a blank battery.
    bytes.fill(0)
  }
  if (m._emulator_read_ext_ram(e, file)) throw Error('Could not load the journal.')
  return () => {
    if (!m._emulator_was_ext_ram_updated(e)) return
    try {
      // Do not replace a newer journal from another open tab.
      if (localStorage.getItem(RAM_KEY) !== prior) {
        $('#warning').textContent = 'Journal changed in another window. Reload to use its save.'
        $('#warning').hidden = false
        return
      }
      if (m._emulator_write_ext_ram(e, file)) throw Error('SRAM write failed')
      const encoded = btoa(String.fromCharCode(...bytes))
      localStorage.setItem(RAM_KEY, encoded)
      prior = encoded
    } catch { $('#warning').hidden = false }
  }
}

const sampleRate = 48000
const audioFrames = 2048
let sound, filter, nextChunk = 0
let muted = readLocal(MUTE_KEY) === 'yes'
let hostPaused = false
const stopped = () => hostPaused || document.hidden || guide.open
function drawSound() {
  $('#sound').classList.toggle('muted', muted)
  $('#sound').setAttribute('aria-label', muted ? 'Enable audio' : 'Mute audio')
}
drawSound()
function silence() {
  nextChunk = 0
  if (sound && sound.state === 'running') sound.suspend().catch(() => {})
}
function unlock() {
  if (muted || stopped()) return
  try {
    if (!sound) {
      sound = new AudioContext()
      filter = sound.createBiquadFilter()
      filter.type = 'highpass'
      filter.frequency.value = 35
      filter.connect(sound.destination)
    }
    if (sound.state !== 'running') sound.resume().catch(() => {})
  } catch {
    muted = true
    drawSound()
  }
}
function playAudio(data) {
  if (muted || !sound || sound.state !== 'running') return
  const now = sound.currentTime
  if (nextChunk < now) nextChunk = now + .055
  if (nextChunk > now + .18) return
  const buf = sound.createBuffer(2, audioFrames, sampleRate)
  for (let ch = 0; ch < 2; ++ch) {
    const channel = buf.getChannelData(ch)
    for (let i = 0; i < audioFrames; ++i) channel[i] = data[2 * i + ch] / 255
  }
  const source = sound.createBufferSource()
  source.buffer = buf
  source.connect(filter)
  source.start(nextChunk)
  nextChunk += buf.duration
}
$('#sound').onclick = () => {
  muted = !muted
  drawSound()
  if (muted) silence()
  else unlock()
  try { localStorage.setItem(MUTE_KEY, muted ? 'yes' : 'no') } catch {}
}

// Each finger or keyboard key owns its own button. A press shorter than a
// video frame is latched so fast taps still reach the cartridge's joypad.
const owners = new Map()
const latches = new Map()
let machine = null
function setButton(id, name) {
  const old = owners.get(id)
  if (old === name) return
  if (name) owners.set(id, name)
  else owners.delete(id)
  if (old && ![...owners.values()].includes(old)) {
    controls.get(old).classList.remove('pressed')
  }
  if (name) {
    latches.set(name, 2)
    controls.get(name).classList.add('pressed')
  }
  pad.dataset.direction = [...owners.values()].find(k => pad.contains(controls.get(k))) || ''
}
function releaseAll() {
  for (const id of owners.keys()) setButton(id, null)
  latches.clear()
  machine?.input()
}
function direction(x, y) {
  const r = pad.getBoundingClientRect()
  const dx = x - r.x - r.width/2, dy = y - r.y - r.height/2
  const distance = Math.max(Math.abs(dx), Math.abs(dy))
  if (distance < r.width * .085 || distance > r.width * .68) return null
  return Math.abs(dx) > Math.abs(dy) ? (dx > 0 ? 'right' : 'left') : (dy > 0 ? 'down' : 'up')
}
for (const area of [pad, ...document.querySelectorAll('.actions button, .small')]) {
  const keyAt = ev => area === pad ? direction(ev.clientX, ev.clientY) : area.dataset.key
  area.onpointerdown = ev => {
    if (!machine || stopped() || ev.button !== 0) return
    ev.preventDefault()
    area.setPointerCapture(ev.pointerId)
    unlock()
    setButton(ev.pointerId, keyAt(ev))
  }
  area.onpointermove = ev => {
    if (area === pad && area.hasPointerCapture(ev.pointerId)) setButton(ev.pointerId, keyAt(ev))
  }
  area.onpointerup = ev => {
    setButton(ev.pointerId, null)
    // Safari may grant audio playback only on touch release.
    unlock()
  }
  area.onlostpointercapture = area.onpointercancel = ev => setButton(ev.pointerId, null)
}
for (const [key, button] of controls) {
  // Keyboard activation from a focused button and assistive technology.
  button.onclick = ev => {
    if (ev.detail !== 0 || stopped()) return
    unlock()
    setButton(button, key)
    setTimeout(() => setButton(button, null), 85)
  }
}
shell.oncontextmenu = ev => ev.preventDefault()
window.addEventListener('keydown', ev => {
  if (ev.altKey || ev.ctrlKey || ev.metaKey || guide.open) return
  if (ev.code === 'Escape' || ev.code === 'KeyM') {
    ev.preventDefault()
    if (!ev.repeat) $(ev.code === 'Escape' ? '#pause' : '#sound').click()
  } else if (keys[ev.code] && !(ev.code === 'Enter' && ev.target.matches?.('button:focus-visible'))) {
    ev.preventDefault()
    if (!ev.repeat && machine && !stopped()) {
      unlock()
      setButton(ev.code, keys[ev.code])
    }
  }
})
window.addEventListener('keyup', ev => setButton(ev.code, null))
window.addEventListener('blur', releaseAll)

async function createMachine() {
  const binary = await WebAssembly.compile(toBytes(cartridge.core))
  const m = await Binjgb({
    instantiateWasm(imports, ready) { ready(new WebAssembly.Instance(binary, imports)) },
    print() {}
  })
  const rom = toBytes(cartridge.rom)
  const memory = m._malloc(rom.length)
  m.HEAPU8.set(rom, memory)
  const e = m._emulator_new_simple(memory, rom.length, sampleRate, audioFrames, 0)
  if (!e) throw Error('Could not start Sip Academy.')
  m._emulator_set_default_joypad_callback(e, m._joypad_new())
  const persist = battery(m, e)
  const frame = new ImageData(new Uint8ClampedArray(m.HEAP8.buffer, m._get_frame_buffer_ptr(e), 160*144*4), 160, 144)
  const samples = new Uint8Array(m.HEAP8.buffer, m._get_audio_buffer_ptr(e), audioFrames * 2)
  const applied = new Set()
  let target = m._emulator_get_ticks_f64(e)
  function input() {
    const active = new Set(owners.values())
    for (const [key, hold] of latches) {
      active.add(key)
      if (hold <= 1) latches.delete(key)
      else latches.set(key, hold - 1)
    }
    for (const key of controls.keys()) {
      const pressed = active.has(key)
      if (pressed === applied.has(key)) continue
      m['_set_joyp_' + key](e, Number(pressed))
      if (pressed) applied.add(key)
      else applied.delete(key)
    }
  }
  function step(count) {
    for (let i=0; i<count; i++) {
      input()
      target += 70224
      let event
      do {
        event = m._emulator_run_until_f64(e, target)
        if (!event || event & ~7) throw Error('The cartridge stopped. Reopen the game to continue.')
        if (event & 2) playAudio(samples)
      } while (!(event & 4))
      persist()
    }
    display.putImageData(frame, 0, 0)
  }
  return { step, input, persist }
}

let previous = 0, pending = 0, animation = 0
function run(now) {
  if (stopped()) return
  if (previous) pending += Math.min(84, now - previous) * 4194304 / 70224000
  previous = now
  if (pending >= 1) {
    const steps = Math.floor(pending)
    pending -= steps
    try { machine.step(steps) } catch (error) { fail(error); return }
  }
  animation = requestAnimationFrame(run)
}
function sync() {
  cancelAnimationFrame(animation)
  previous = pending = 0
  if (stopped()) {
    releaseAll()
    machine?.persist()
    silence()
  } else if (machine) {
    if (sound) unlock()
    animation = requestAnimationFrame(run)
  }
}
function fail(error) {
  silence()
  machine = null
  $('#status').hidden = false
  $('#status').textContent = error.message || 'Could not start the game.'
  console.error(error)
}
$('#pause').onclick = () => {
  guide.showModal()
  sync()
}
$('#resume').onclick = () => guide.close()
guide.onclose = () => {
  $('#pause').blur()
  sync()
}
document.addEventListener('visibilitychange', sync)
for (const action of ['pagehide', 'sip-suspend', 'pageshow', 'sip-resume']) {
  window.addEventListener(action, () => {
    hostPaused = action === 'pagehide' || action === 'sip-suspend'
    sync()
  })
}
createMachine().then(instance => {
  machine = instance
  machine.step(18)
  $('#status').hidden = true
  $('#version').textContent = 'Cartridge · ' + cartridge.sha256.slice(0, 12)
  shell.classList.add('running')
  sync()
}).catch(fail)

if (location.protocol.startsWith('http') && !new URLSearchParams(location.search).has('native') &&
    'serviceWorker' in navigator && document.querySelector('link[rel=manifest]')) {
  navigator.serviceWorker.register('sw.js').catch(error => console.warn('Offline install unavailable', error))
}
