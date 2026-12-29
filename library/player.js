'use strict'
const $ = id => document.getElementById(id)
const {skins, poses, wasm} = JSON.parse($('catalog').textContent)
const bytes = text => Uint8Array.from(atob(text), c => c.charCodeAt(0))
const format = value => value.toLocaleString('ru-RU')
const fileLabels = {tgs:'TGS', aep:'AEP', svg:'SVG', png:'PNG', json:'JSON', webp:'WebP',
  webm:'WebM', art:'PNG 1254', square:'PNG 512'}
const poster = skin => 'data:image/png;base64,' + skin.poster
const number = skin => String(skin.number).padStart(3, '0')
const normal = text => text.toLocaleLowerCase('ru').replaceAll('ё', 'е')
const reduced = matchMedia('(prefers-reduced-motion: reduce)')
const canvas = $('image'), ctx = canvas.getContext('2d')
const samples = []
const byId = new Map(skins.map(skin => [skin.id, skin]))
const rows = poses.map(pose => {
  const variants = pose.variants.map(id => byId.get(id))
  return {title: pose.title, variants, selected: variants[0]}
})
let active, engine, movie, request = 0, frame = 0, running = false, raf
let character = ''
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
  const row = rows.find(item => item.variants.includes(skin))
  row.selected = skin
  $('title').textContent = row.title
  showOutfits(row)
  $('label').textContent = '№ ' + number(skin) + '   /   ' + skin.character
  $('description').textContent = skin.description
  $('badge').textContent = 'TGS · ' + skin.width + ' × ' + skin.height
  $('size-name').textContent = skin.character + ' · ' + skin.title
  canvas.setAttribute('aria-label', skin.title + '. ' + skin.description)
  const facts = [
    skin.frames === 1 ? ['Рисунок', '1 кадр'] : ['Длительность', format(skin.frames / skin.fps) + ' с'],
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
    ? 'Локальные проверки пройдены · ' + (skin.frames === 1 ? '1 кадр' : skin.frames + ' кадров')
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
  for (const [key, label] of Object.entries(fileLabels)) {
    if (skin.files[key]) link(label, skin.files[key])
  }
  for (const path of skin.archives) link('ZIP ' + path.match(/v\d+/)[0], path)
  for (const item of rows) displayCard(item, item.pick, item.selected)
  filterCatalog()
  const strip = $('picks')
  const selected = strip.querySelector('[aria-pressed=true]')
  strip.scrollLeft = selected.offsetLeft - strip.offsetLeft - (strip.clientWidth - selected.offsetWidth) / 2
}

function setFrame(n) {
  frame = n
  $('timeline').value = n
  $('counter').textContent = n + ' / ' + (active.frames - 1)
}

function draw(n) {
  setFrame((n + active.frames) % active.frames)
  const size = canvas.width
  const ptr = engine.tlottie_render(movie, frame, size, size, 1)
  if (!ptr) throw Error('Ошибка рендера TGS')
  const pixels = new Uint8ClampedArray(engine.memory.buffer, ptr, size * size * 4)
  ctx.putImageData(new ImageData(pixels, size, size), 0, 0)
  if (visible) paintSamples(canvas)
}

function play(enabled) {
  cancelAnimationFrame(raf)
  running = enabled && Boolean(movie) && active.frames > 1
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

async function choose(skin, autoplay, keepFrame = false) {
  const ticket = ++request
  const start = keepFrame ? Math.min(frame, skin.frames - 1) : 0
  // Keep the old frame visible until the matching frame in the new outfit is ready.
  const hold = keepFrame && !canvas.hidden
  release()
  active = skin
  describe(skin)
  canvas.hidden = !hold
  $('fallback').onerror = null
  $('fallback').src = poster(skin)
  $('fallback').alt = skin.title
  $('fallback').hidden = hold
  $('warning').hidden = true
  $('transport').hidden = false
  $('timeline').max = skin.frames - 1
  setFrame(start)
  const controls = document.querySelectorAll('#transport button, #transport input, #speed, #motion')
  controls.forEach(control => { control.disabled = true })
  try {
    await openMovie(skin, ticket)
    if (ticket !== request) return
    canvas.width = canvas.height = Math.round(skin.width * (devicePixelRatio > 1.2 ? 1.5 : 1))
    draw(start)
    canvas.hidden = false
    $('fallback').hidden = true
    controls.forEach(control => { control.disabled = skin.frames === 1 })
    play(autoplay && !document.hidden)
    if (skin.frames === 1) $('motion').textContent = 'Рисунок'
  } catch {
    if (ticket !== request) return
    release()
    canvas.hidden = true
    $('fallback').hidden = false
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

function showOutfits(row) {
  const group = $('outfits')
  const id = row.variants[0].id
  group.hidden = row.variants.length === 1
  if (group.dataset.pose !== id) {
    group.dataset.pose = id
    group.replaceChildren()
    if (group.hidden) return
    for (const skin of row.variants) {
      const button = element('button', skin.title)
      const image = element('img')
      image.src = poster(skin)
      image.alt = ''
      button.prepend(image)
      button.dataset.skin = skin.id
      button.onclick = () => {
        if (skin !== active) choose(skin, running, true)
      }
      group.append(button)
    }
  }
  for (const button of group.children) {
    button.setAttribute('aria-pressed', String(button.dataset.skin === active.id))
  }
}

function plural(n, one, few, many) {
  if (n % 100 >= 11 && n % 100 <= 14) return many
  const last = n % 10
  return last === 1 ? one : last >= 2 && last <= 4 ? few : many
}

function displayCard(row, button, skin) {
  button.setAttribute('aria-pressed', String(active === skin))
  if (button.dataset.skin === skin.id) return
  button.dataset.skin = skin.id
  const n = row.variants.length
  const label = '№ ' + number(skin) + ' · ' + skin.character
  const caption = n > 1 ? row.title + ' · ' + skin.title + ' · ' +
    n + ' ' + plural(n, 'образ', 'образа', 'образов') : row.title
  button.title = caption
  button.setAttribute('aria-label', label + ' · ' + caption)
  button.querySelector('img').src = poster(skin)
  const detail = button.querySelector('small')
  if (detail) detail.textContent = label
}

function pick(row, large) {
  const button = element('button')
  button.dataset.pose = row.variants[0].id
  const img = element('img')
  img.alt = ''
  button.append(img)
  if (row.variants.length > 1) {
    const count = element('b', row.variants.length)
    count.className = 'stack'
    count.setAttribute('aria-hidden', 'true')
    button.append(count)
  }
  if (large) button.append(element('small'), element('span', row.title))
  button.onclick = () => {
    choose(byId.get(button.dataset.skin), !reduced.matches)
    if (large) {
      $('view').scrollIntoView({block: 'start', behavior: reduced.matches ? 'instant' : 'smooth'})
      $('picks').querySelector('[aria-pressed=true]').focus({preventScroll:true})
    }
  }
  return button
}

function matchesCharacter(skin) {
  return !character || skin.characters.includes(character)
}

function filterCatalog() {
  const words = normal($('query').value).replace(/№/g, '').trim().split(/\s+/)
  const category = $('filter').value
  let count = 0, matches = 0
  for (const row of rows) {
    const found = row.variants.filter(skin =>
      matchesCharacter(skin) &&
      (!category || skin.categories.includes(category)) &&
      words.every(word => row.text.get(skin).includes(word)))
    row.tile.hidden = !found.length
    if (!found.length) continue
    // Search opens the matching outfit without disturbing the player or quick strip.
    const exact = found.find(skin => normal(skin.name) === words.join(' '))
    displayCard(row, row.tile, exact || (found.includes(row.selected) ? row.selected : found[0]))
    matches += found.length
    count++
  }
  $('total').textContent = count + ' ' + plural(count, 'поза', 'позы', 'поз') +
    ' · ' + matches + ' ' + plural(matches, 'скин', 'скина', 'скинов')
  $('empty').hidden = count > 0
}

function selectCharacter(name) {
  character = name
  for (const button of $('characters').children) {
    button.setAttribute('aria-pressed', String(button.dataset.character === name))
  }
  for (const row of rows) row.pick.hidden = !matchesCharacter(row.selected)
  if (!matchesCharacter(active)) {
    const first = rows.find(row => !row.pick.hidden)
    choose(first.selected, !reduced.matches)
  } else {
    filterCatalog()
  }
}

function makeCharacters() {
  const names = new Set(skins.slice().reverse().flatMap(skin => skin.characters))
  for (const name of ['', ...names]) {
    const button = element('button', name || 'Все')
    button.dataset.character = name
    button.setAttribute('aria-pressed', String(!name))
    if (name) {
      const image = element('img')
      const portrait = skins.find(skin => skin.character === name)
      image.src = poster(portrait || skins.find(skin => skin.characters.includes(name)))
      image.alt = ''
      button.prepend(image)
    }
    button.onclick = () => selectCharacter(name)
    $('characters').append(button)
  }
}

function makeCatalog() {
  for (const row of rows) {
    row.pick = pick(row, false)
    row.tile = pick(row, true)
    $('picks').append(row.pick)
    $('tiles').append(row.tile)
    row.text = new Map(row.variants.map(skin => [skin, normal([
      skin.character, row.title, skin.name, skin.id, skin.title, skin.description, skin.action,
      ...skin.categories, number(skin),
    ].join(' '))]))
  }
  for (const category of new Set(skins.flatMap(skin => skin.categories))) {
    $('filter').append(new Option(category, category))
  }
  $('query').oninput = $('filter').onchange = filterCatalog
  $('clear').onclick = () => {
    $('query').value = $('filter').value = ''
    selectCharacter('')
    $('query').focus()
  }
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
makeCharacters()
makeCatalog()
choose(skins[0], false)
