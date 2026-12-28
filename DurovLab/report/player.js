'use strict'
const byId = id => document.getElementById(id)
const element = (type, text, css='') => {
  const node = document.createElement(type)
  if (text!==undefined) node.textContent = text
  node.className = css
  return node
}
const link = (title, path) => { const a = element('a', title); a.href = path; return a }
const number = value => value.toLocaleString('ru-RU')
const bin = base64 => Uint8Array.from(atob(base64), c=>c.charCodeAt(0))
const play = byId('play'), slider = byId('timeline'), canvas = byId('image'), ctx = canvas.getContext('2d')
let tl, instance, count, frame = 0, fps = 60, token = 0, running = false, raf, current
const notes = {
  contest435:'Контрольный TGS из публикации организаторов. Соответствует рабочей области PD.aep. В число 112 файлов набора не входит.',
  '044':'Самый близкий к образцу по анимированным контурам. Совпали 104 из 116 уникальных последовательностей и 41 из 42 анимированных трансформаций.',
  '091':'Пример смены предмета и костюма с сохранением 97 из 116 уникальных последовательностей формы.',
  '111':'Деловой костюм. В одной заявке найдены AI, AEP, PNG и TGS. Ровно этот TGS опубликован в Telegram.',
  '036':'Фоторамка и другая пластика. Общих с образцом последовательностей изменения контуров при точном сравнении нет.',
  '055':'Пример заметного скачка на границе цикла. Разница между первым и последним кадром больше обычного межкадрового изменения.',
  '012':'Пример покадровой стилизации. В 180 кадрах обнаружено 36 уникальных изображений при рендеринге tlottie.',
  navy:'Собственный тест по мотивам вашего костюма. Вариант с красным платком. Проверены все 120 кадров и распаковка TGS.',
  ivory:'Вместо красного платка — новый светлый силуэт. Все движения корпуса, лацканы, рубашка и галстук остались прежними.'
}
function setRunning(value) {
  running = !!value && !!instance
  cancelAnimationFrame(raf)
  play.textContent = running ? 'Ⅱ' : '▶'
  play.title = running?'Пауза':'Воспроизвести'
  play.setAttribute('aria-label',play.title)
  if (running) {
    const time = performance.now(), start = frame
    function next(now) {
      const target = (start + Math.floor(Math.max(now-time,0) * fps / 1000)) % count
      if (target!==frame) show(target)
      if (running) raf = requestAnimationFrame(next)
    }
    raf = requestAnimationFrame(next)
  }
}
function show(n) {
  frame = n
  const ptr = tl.tlottie_render(instance,n,512,512,1)
  if (!ptr) throw Error('Пустой буфер рендера')
  ctx.putImageData(new ImageData(new Uint8ClampedArray(tl.memory.buffer,ptr,512*512*4),512,512),0,0)
  slider.value = n
  byId('counter').textContent = n+' / '+(count-1)
}
function describe(r) {
  const key = r.label, test = !r.document_id, ref = key==='contest435', pack = !test&&!ref
  byId('title').textContent = test ? (key==='navy'?'Красный платок':'Светлый платок') : (pack?'№ '+key+' · ':'') + (r.name || 'Без названия')
  byId('category').textContent = test ? 'Проба костюма' : ref ? 'Образец организаторов' : 'DurovSkins'+(r.match?' / '+r.match.author:'')
  byId('description').textContent = notes[key] || 'Из 116 уникальных анимированных контуров образца совпало '+r.same_morphs+'. '+(r.match?'TGS совпадает с файлом из конкурсного архива.':'Точное совпадение с конкурсным архивом не установлено.')
  const facts = byId('facts')
  facts.replaceChildren()
  for (const [k,v] of [['Длительность',number(r.seconds)+' с'],['Слоёв всего',r.total],['Размер TGS',number(r.bytes)+' Б'],['Контуры sh',r.paths],['Градиентные заливки',r.gf],['Градиентные обводки',r.gs]]) {
    const item = element('div')
    item.append(element('small',k),element('strong',v))
    facts.append(item)
  }
  const state=byId('check')
  state.textContent=r.check ? 'Проверка слоёв Bodymovin-TG пройдена'+(r.gs?' при наличии градиентных обводок.':'. Сервер не проверялся.') : 'Bodymovin-TG отклоняет градиентные обводки в этом файле.'
  state.classList.toggle('pass',r.check)
  const links=byId('links')
  links.replaceChildren(link('TGS',test?'experiments/'+key+'-tg.tgs':'sources/tgs/'+key+'.tgs'), link('JSON',(test?'experiments/':'sources/pack/')+key+'.json'))
  if (ref) links.append(link('PD.aep','sources/PD.aep'),link('Пост 435','https://t.me/contest/435'))
  if (r.match) {
    const a = link(r.match.author+' ↗',r.match.link)
    a.title = r.match.member
    links.append(a,link('ZIP '+r.match.entry,'sources/contest/'+r.match.entry+'.zip'))
  }
  if (pack) links.append(link('ID '+r.document_id,r.source),link('К каталогу ↓','#collection'))
  if (test) links.append(link('Сменить платок','#suit'),link('WebP','preview/'+key+'.webp'))
  document.querySelectorAll('[data-key]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.key===key))
}
async function choose(key, start=false) {
  const task=++token, r = study.movies[key]
  current=key
  setRunning(false)
  if (instance) {tl.tlottie_drop(instance); instance = null}
  play.disabled = slider.disabled = true
  canvas.hidden = true
  byId('fallback').hidden = false
  byId('fallback').src = 'preview/'+(r.document_id?'catalog/':'')+key+'.png'
  byId('warning').hidden = true
  describe(r)
  try {
    if (!tl) tl = (await WebAssembly.instantiate(bin(study.wasm))).instance.exports
    const stream = new Blob([bin(r.data)]).stream().pipeThrough(new DecompressionStream('gzip'))
    const buf = new Uint8Array(await new Response(stream).arrayBuffer())
    if (task!==token) return
    const ptr = tl.tlottie_alloc(buf.length)
    if (!ptr) throw Error('Память WASM')
    try {
      new Uint8Array(tl.memory.buffer,ptr,buf.length).set(buf)
      instance=tl.tlottie_new(ptr,buf.length)
    } finally { tl.tlottie_free(ptr,buf.length) }
    if (!instance) throw Error('Ошибка чтения TGS')
    count = tl.tlottie_frame_count(instance)
    fps = r.fr
    slider.max = count-1
    show(0)
    canvas.hidden = false
    byId('fallback').hidden = true
    play.disabled = slider.disabled = false
    setRunning(start)
  } catch (e) {
    if (task!==token) return
    byId('warning').hidden = false
    byId('warning').textContent = 'Откройте в современном Safari или Chrome для анимации. Сейчас показан статичный кадр.'
    console.error(e)
  }
}
slider.oninput=()=>{setRunning(false);show(Number(slider.value))}
play.onclick=()=>setRunning(!running)
document.addEventListener('visibilitychange',()=>{if(document.hidden)setRunning(false)})
document.addEventListener('click',e=>{
  const b=e.target.closest('button[data-key]')
  if (!b) return
  const outside=!b.closest('#view')
  choose(b.dataset.key, outside || running)
  if (outside) byId('view').scrollIntoView({block:'start'})
})
document.querySelectorAll('[data-bg]').forEach(b=>b.onclick=()=>{
  byId('stage').dataset.bg=b.dataset.bg
  document.querySelectorAll('[data-bg]').forEach(x=>x.setAttribute('aria-pressed',x===b))
})
function compare(n) {
  const root=byId('comparison')
  const rows=study.ae.filter(r=>r.frame===n)
  root.replaceChildren()
  for (const [type,name] of [['ae','After Effects'],['tlottie','tlottie'],['rlottie','rlottie'],['diff-tlottie','Разница с AE ×8']]) {
    const fig=element('figure'), url='preview/'+type+'-'+n+'.png', a=link('',url), img=element('img')
    img.src=url
    img.alt=name+' · '+n
    a.append(img)
    fig.append(a,element('figcaption',name))
    root.append(fig)
  }
  const report=rows.map(r=>r.engine+' — '+(r.iou*100).toFixed(3).replace('.',',')+' %').join(', ')
  const note=byId('metric')
  note.replaceChildren('Совпадение силуэтов (IoU) с AE для '+report+'. Справа показана абсолютная разница цветов AE и tlottie с усилением в восемь раз. Нажмите на изображение для просмотра в полном размере. ',link('Данные','analysis/adobe.json'))
  document.querySelectorAll('[data-frame]').forEach(b=>b.setAttribute('aria-pressed',Number(b.dataset.frame)===n))
}
document.querySelectorAll('[data-frame]').forEach(b=>b.onclick=()=>compare(Number(b.dataset.frame)))
function list() {
  const search=byId('query').value.toLowerCase().trim(), filter=byId('filter').value, root=byId('tiles')
  root.replaceChildren()
  const files=Object.keys(study.movies).filter(k=>/^\d{3}$/.test(k)).sort()
  for (const key of files) {
    const r=study.movies[key], m=r.match
    if (![r.label,r.name,r.document_id,m?.author,m?.member,m?.entry].join(' ').toLowerCase().includes(search)) continue
    if (!({all:true,match:!!m,unmatched:!m,shared:r.same_morphs>0,nongs:!r.gs,passed:r.check})[filter]) continue
    const b=element('button'), img=element('img')
    b.dataset.key=key
    b.title='№ '+key+' · '+(r.name||'Без названия')+(m?' · '+m.author:'')
    b.setAttribute('aria-label',b.title)
    b.setAttribute('aria-pressed',current===key)
    img.loading='lazy'
    img.alt=''
    img.src='preview/catalog/'+key+'.png'
    b.append(img,element('span',key,m?'matched':''))
    root.append(b)
  }
  byId('total').textContent=root.childElementCount+' из 112'
}
// The public checkout contains the lab measurements and original swatches only.
if (typeof study === 'undefined') {
  const note = byId('view').nextElementSibling
  note.replaceChildren(
    'Каталог и сравнение рендеров доступны с локальной коллекцией. ',
    link('Смотреть готового персонажа', '../Poses/Standing/index.html'))
  byId('view').remove()
  byId('compare').replaceChildren(link('Данные сравнения с After Effects', 'analysis/adobe.json'))
  byId('collection').replaceChildren(link('Каталог из 112 эмодзи в CSV', 'analysis/catalog.csv'))
  for (const button of document.querySelectorAll('#suit [data-key]')) {
    const preview = 'preview/' + button.dataset.key + '.webp'
    if (button.classList.contains('sample')) {
      const image = button.querySelector('img')
      image.src = preview
      button.replaceWith(image)
    } else {
      button.replaceWith(link(button.textContent, preview))
    }
  }
} else {
  byId('filter').onchange=byId('query').oninput=list
  list()
  compare(80)
  choose('contest435')
}
