'use strict'
const $ = id => document.getElementById(id)
const {skins, wasm} = JSON.parse($('catalog').textContent)
const bytes = text => Uint8Array.from(atob(text), c => c.charCodeAt(0))
const format = value => value.toLocaleString('ru-RU')
const poster = skin => 'data:image/png;base64,' + skin.poster
const number = skin => String(skin.number).padStart(3, '0')
const normal = text => text.toLocaleLowerCase('ru').replaceAll('ё', 'е')
const reduced = matchMedia('(prefers-reduced-motion: reduce)')
const canvas = $('image'), ctx = canvas.getContext('2d')
const samples = []
let active, engine, movie, request = 0, frame = 0, running = false, raf
let visible = true, resume = false, wasmReady

function element(tag, text) {
  const node = document.createElement(tag)
  if (text !== undefined) node.textContent = text
  return node
}

function makeSamples() {
  for (const name of ['Тёмный фон', 'Светлый фон']) {
    const group = element('div')
    group.setAttribute('role', 'group')
    group.setAttribute('aria-label', name)
    for (const size of [100, 64, 32, 20]) {
      const fig = element('figure')
      const copy = element('canvas')
      copy.width = copy.height = Math.round(size * Math.min(devicePixelRatio, 2))
      copy.style.width = size + 'px'
      const target = copy.getContext('2d')
      target.imageSmoothingQuality = 'high'
      samples.push(target)
      fig.append(copy, element('figcaption', size + ' px'))
      group.append(fig)
    }
    $('samples').append(group)
  }
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting
      if (visible && !canvas.hidden) paintSamples(canvas)
    }).observe($('samples'))
  }
}

function paintSamples(source) {
  for (const target of samples) {
    const side = target.canvas.width
    target.clearRect(0, 0, side, side)
    target.drawImage(source, 0, 0, side, side)
  }
}

function describe(skin) {
  $('title').textContent = skin.title
  $('label').textContent = '№ ' + number(skin) + '   /   ' + skin.id
  $('description').textContent = skin.description
  $('badge').textContent = 'TGS · ' + skin.width + ' × ' + skin.height
  $('size-name').textContent = skin.title
  canvas.setAttribute('aria-label', skin.title + '. ' + skin.description)
  const facts = [
    ['Длительность', format(skin.frames / skin.fps) + ' с'],
    ['Частота', skin.fps + ' FPS'],
    ['Размер TGS', format(skin.bytes) + ' Б'],
    ['Слоёв', skin.layers], ['Контуров', skin.paths], ['Градиентов', skin.gradients],
  ]
  $('facts').replaceChildren(...facts.map(([label, value]) => {
    const item = element('div')
    item.append(element('small', label), element('strong', value))
    return item
  }))
  $('check').classList.toggle('pass', skin.passed)
  $('check').querySelector('span').textContent = skin.passed
    ? 'Локальные проверки пройдены · ' + skin.frames + ' кадров'
    : 'Проверьте локальные отчёты этой сцены'
  $('download').href = 'data:application/octet-stream;base64,' + skin.data
  $('download').download = skin.name + '.tgs'
  $('links').replaceChildren()
  function link(title, path) {
    const a = element('a', title)
    a.href = path
    a.title = path
    if (title === 'TGS' || title.startsWith('ZIP')) a.download = path.split('/').pop()
    $('links').append(a)
  }
  for (const key of ['tgs', 'aep', 'svg', 'png', 'json', 'webp']) {
    link(key === 'webp' ? 'WebP' : key.toUpperCase(), skin.files[key])
  }
  for (const path of skin.archives) link('ZIP ' + path.match(/v\d+/)[0], path)
  for (const button of document.querySelectorAll('[data-skin]')) {
    button.setAttribute('aria-pressed', String(button.dataset.skin === skin.id))
  }
  const strip = $('picks')
  const selected = strip.querySelector('[aria-pressed=true]')
  strip.scrollLeft = selected.offsetLeft - strip.offsetLeft - (strip.clientWidth - selected.offsetWidth) / 2
}

function draw(n) {
  frame = (n + active.frames) % active.frames
  const size = canvas.width
  const ptr = engine.tlottie_render(movie, frame, size, size, 1)
  if (!ptr) throw Error('Ошибка рендера TGS')
  const pixels = new Uint8ClampedArray(engine.memory.buffer, ptr, size * size * 4)
  ctx.putImageData(new ImageData(pixels, size, size), 0, 0)
  if (visible) paintSamples(canvas)
  $('timeline').value = frame
  $('counter').textContent = frame + ' / ' + (active.frames - 1)
}

function play(enabled) {
  cancelAnimationFrame(raf)
  running = enabled && Boolean(movie)
  const label = running ? 'Пауза' : 'Воспроизвести'
  $('play').title = $('motion').textContent = label
  $('play').setAttribute('aria-label', label)
  $('start').hidden = running
  $('pause').hidden = !running
  if (!running) return
  const start = performance.now(), first = frame
  const fps = active.fps * Number($('speed').value)
  function tick(now) {
    const next = (first + Math.floor(Math.max(0, now - start) * fps / 1000)) % active.frames
    if (next !== frame) draw(next)
    raf = requestAnimationFrame(tick)
  }
  raf = requestAnimationFrame(tick)
}

function seek(n) {
  if (!movie) return
  play(false)
  draw(n)
}

async function openMovie(skin, ticket) {
  wasmReady ??= WebAssembly.instantiate(bytes(wasm))
  engine = (await wasmReady).instance.exports
  const compressed = new Blob([bytes(skin.data)]).stream()
  const data = new Uint8Array(await new Response(compressed.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer())
  if (ticket !== request) return
  const ptr = engine.tlottie_alloc(data.length)
  if (!ptr) throw Error('Недостаточно памяти')
  try {
    new Uint8Array(engine.memory.buffer, ptr, data.length).set(data)
    movie = engine.tlottie_new(ptr, data.length)
  } finally {
    engine.tlottie_free(ptr, data.length)
  }
  if (!movie || engine.tlottie_frame_count(movie) !== skin.frames) throw Error(skin.name)
}

function release() {
  play(false)
  if (movie) engine.tlottie_drop(movie)
  movie = null
}

async function choose(skin, autoplay) {
  const ticket = ++request
  release()
  active = skin
  describe(skin)
  canvas.hidden = true
  $('fallback').onerror = null
  $('fallback').src = poster(skin)
  $('fallback').alt = skin.title
  $('fallback').hidden = false
  $('warning').hidden = true
  $('transport').hidden = false
  $('timeline').max = skin.frames - 1
  $('timeline').value = 0
  $('counter').textContent = '0 / ' + (skin.frames - 1)
  const controls = document.querySelectorAll('#transport button, #transport input, #speed, #motion')
  controls.forEach(control => { control.disabled = true })
  try {
    await openMovie(skin, ticket)
    if (ticket !== request) return
    canvas.width = canvas.height = Math.round(skin.width * (devicePixelRatio > 1.2 ? 1.5 : 1))
    draw(0)
    canvas.hidden = false
    $('fallback').hidden = true
    controls.forEach(control => { control.disabled = false })
    play(autoplay && !document.hidden)
  } catch {
    if (ticket !== request) return
    release()
    $('transport').hidden = true
    $('warning').hidden = false
    $('warning').textContent = reduced.matches ? 'Показан первый кадр. Уменьшение движения включено.'
      : 'Покадровый просмотр недоступен. Показано превью WebP.'
    const still = new Image()
    still.onload = () => { if (ticket === request) paintSamples(still) }
    still.src = poster(skin)
    $('fallback').onerror = () => {
      $('fallback').onerror = null
      $('fallback').src = poster(skin)
      $('warning').textContent = 'Показан первый кадр. Откройте библиотеку в актуальном браузере.'
    }
    if (!reduced.matches) $('fallback').src = skin.files.webp
  }
}

function pick(skin, large) {
  const button = element('button')
  button.dataset.skin = skin.id
  button.title = skin.title
  button.setAttribute('aria-label', '№ ' + number(skin) + ' · ' + skin.title)
  const img = element('img')
  img.src = poster(skin)
  img.alt = ''
  button.append(img)
  if (large) {
    button.append(element('small', '№ ' + number(skin)), element('span', skin.title))
  }
  button.onclick = () => {
    choose(skin, !reduced.matches)
    if (large) {
      $('view').scrollIntoView({block: 'start', behavior: reduced.matches ? 'instant' : 'smooth'})
      $('picks').querySelector('[aria-pressed=true]').focus({preventScroll:true})
    }
  }
  return button
}

function makeCatalog() {
  const rows = skins.map(skin => {
    const tile = pick(skin, true)
    $('picks').append(pick(skin, false))
    $('tiles').append(tile)
    const text = normal([skin.name, skin.id, skin.title, skin.description, skin.action,
                         ...skin.categories, number(skin)].join(' '))
    return {tile, text, skin}
  })
  for (const category of new Set(skins.flatMap(skin => skin.categories))) {
    $('filter').append(new Option(category, category))
  }
  function filter() {
    const words = normal($('query').value).replace(/№/g, '').trim().split(/\s+/)
    const category = $('filter').value
    let count = 0
    for (const {tile, text, skin} of rows) {
      tile.hidden = !words.every(word => text.includes(word)) ||
                    Boolean(category && !skin.categories.includes(category))
      if (!tile.hidden) count++
    }
    $('total').textContent = count + ' из ' + skins.length
    $('empty').hidden = count > 0
  }
  $('query').oninput = $('filter').onchange = filter
  $('clear').onclick = () => {
    $('query').value = $('filter').value = ''
    filter()
    $('query').focus()
  }
  filter()
}

$('play').onclick = $('motion').onclick = () => play(!running)
$('speed').onchange = () => play(running)
$('prev').onclick = () => seek(frame - 1)
$('next').onclick = () => seek(frame + 1)
$('timeline').oninput = () => seek(Number($('timeline').value))
for (const choice of document.querySelectorAll('.surface button')) {
  choice.onclick = () => {
    $('stage').dataset.bg = choice.dataset.bg
    for (const other of document.querySelectorAll('.surface button')) {
      other.setAttribute('aria-pressed', String(other === choice))
    }
  }
}
document.addEventListener('keydown', event => {
  if (!movie || event.altKey || event.ctrlKey || event.metaKey ||
      event.target.matches('select, a, input:not([type=range])')) return
  if (event.code === 'Space' && !event.target.closest('button')) {
    event.preventDefault()
    play(!running)
  } else if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
    event.preventDefault()
    seek(frame + (event.key === 'ArrowLeft' ? -1 : 1))
  }
})
document.addEventListener('visibilitychange', () => {
  if (document.hidden) {
    resume = running
    play(false)
  } else if (resume) {
    resume = false
    play(true)
  }
})
makeSamples()
makeCatalog()
choose(skins[0], false)
