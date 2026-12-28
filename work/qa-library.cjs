// Offline integration test. Run from the checkout root with node work/qa-library.cjs.
const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const {chromium} = require('playwright')

const root = path.resolve(__dirname, '..')
const html = fs.readFileSync(path.join(root, 'index.html'), 'utf8')
const data = JSON.parse(html.match(/<script type="application\/json" id="catalog">([\s\S]*?)<\/script>/)[1])
const out = process.env.QA_OUTPUT || __dirname

async function check() {
  fs.mkdirSync(out, {recursive:true})
  const browser = await chromium.launch({headless:true, executablePath:process.env.CHROMIUM})
  try {
    const page = await browser.newPage({
      offline:true, viewport:{width:1512, height:859}, reducedMotion:'no-preference',
    })
    const errors = []
    page.on('pageerror', error => errors.push(error.message))
    page.on('console', entry => {if (entry.type() === 'error') errors.push(entry.text())})
    page.on('request', request => errors.push(request.url().slice(0,80)))
    // Give the page only the build bytes, with no local filesystem or network origin.
    await page.setContent(html)
    const at = selector => page.locator(selector)
    const shot = name => page.screenshot({path:path.join(out, 'library-'+name+'.png')})
    const ready = () => at('#play:enabled').waitFor({timeout:6000})
    const frame = n => at('#timeline').evaluate((el, number) => {
      el.value = number
      el.dispatchEvent(new Event('input'))
    }, n)
    const assertFrame = async n => assert.equal(await at('#timeline').inputValue(), String(n))
    await ready()
    assert.deepEqual(errors, [])
    await shot('desktop')
    const total = data.poses.length
    const poseOf = id => data.poses.find(pose => pose.variants.includes(id))
    assert.deepEqual(data.poses.flatMap(pose => pose.variants).sort(),data.skins.map(skin => skin.id).sort())
    assert.ok(poseOf('Standing').variants.includes('Casual'))
    assert.deepEqual(poseOf('Flex').variants, ['Flex'])
    assert.deepEqual(poseOf('Laugh').variants, ['LaughPolo', 'Laugh'])
    for (const id of poseOf('Laugh').variants) {
      assert.ok(data.skins.find(skin => skin.id === id).categories.includes('Крупный план'))
    }
    assert.equal(await at('#picks [data-pose="Standing"] .stack').innerText(),
      String(poseOf('Standing').variants.length))
    assert.equal(await at('#tiles button').count(), total)
    assert.equal(await at('#picks button').count(), total)
    assert.equal(await at('#samples canvas').count(), 8)
    assert.ok(await at('img').evaluateAll(items => items.every(img => img.naturalWidth > 0)))
    assert.equal(await at('#title').innerText(), data.poses[0].title)
    await assertFrame(0)
    await at('#prev').click()
    await assertFrame(data.skins[0].frames - 1)
    await at('#next').click()
    await assertFrame(0)
    await at('#speed').selectOption('.5')
    await at('#play').click()
    await page.waitForFunction(() => Number(document.getElementById('timeline').value) > 2)
    await at('#play').click()
    await at('#timeline').focus()
    await page.keyboard.press('Home')
    await page.keyboard.press('ArrowRight')
    await assertFrame(1)
    for (const skin of data.skins) {
      const key = '[data-skin="'+skin.id+'"]'
      const pose = poseOf(skin.id)
      await at('#picks [data-pose="'+pose.variants[0]+'"]').click()
      await ready()
      assert.equal(await at('#outfits').isVisible(),pose.variants.length > 1)
      if (pose.variants.length > 1) {
        await at('#outfits '+key).click()
        await ready()
        assert.equal(await at('#outfits '+key).getAttribute('aria-pressed'),'true')
      }
      for (const tone of ['grid', 'light', 'dark']) {
        await at('button[data-bg='+tone+']').click()
        assert.equal(await at('#stage').getAttribute('data-bg'),tone)
      }
      await frame(30)
      await assertFrame(30)
      assert.equal(await at('#title').innerText(),pose.title)
      assert.equal(await at('#tiles '+key).getAttribute('aria-pressed'),'true')
      assert.equal(await at('#image').isVisible(),true)
      assert.equal(await at('#warning').isVisible(),false)
      assert.ok(await at('#image').evaluate(canvas => {
        const a = canvas.getContext('2d').getImageData(0,0,canvas.width,canvas.height).data
        return a[3] === 0 && a.some((n,i) => i%4===3 && n>0)
      }))
      const paths = await at('#links a').evaluateAll(links => links.map(a => a.getAttribute('href')))
      const {player, ...assets} = skin.files
      assert.equal(player, 'Poses/' + skin.id + '/index.html')
      assert.ok(Object.values(skin.files).every(file => file.startsWith('Poses/' + skin.id + '/')))
      assert.deepEqual(paths.sort(), [...Object.values(assets), ...skin.archives].sort())
      assert.ok(paths.every(name => fs.existsSync(path.join(root,name))))
      const raw = fs.readFileSync(path.join(root, skin.files.tgs))
      assert.deepEqual(Buffer.from((await at('#download').getAttribute('href')).split(',')[1],'base64'), raw)
      assert.equal(await at('#download').getAttribute('download'), path.basename(skin.files.tgs))
      const [download] = await Promise.all([page.waitForEvent('download',{timeout:3000}), at('#download').click()])
      assert.equal(download.suggestedFilename(),skin.name + '.tgs')
      assert.deepEqual(fs.readFileSync(await download.path()),raw)
      await download.delete()
      assert.equal(await at('#speed').inputValue(), '.5')
    }
    await at('#picks button').evaluateAll(buttons => buttons.slice().reverse().forEach(b => b.click()))
    await ready()
    await frame(0)
    assert.equal(await at('#title').innerText(),data.poses[0].title)
    await at('#speed').selectOption('1')
    await at('#collection').evaluate(section => section.scrollIntoView({block:'start'}))
    await shot('catalog')
    const search = at('#query')
    const count = () => at('#tiles button:visible').count()
    for (const skin of data.skins) {
      await search.fill('№ ' + String(skin.number).padStart(3,'0'))
      assert.equal(await count(),1)
      assert.equal(await at('#tiles button:visible').getAttribute('data-skin'),skin.id)
      await search.fill(skin.name.toUpperCase())
      assert.ok(await at('#tiles [data-skin="'+skin.id+'"]').isVisible())
    }
    await search.fill('no-such-greg-123456')
    assert.equal(await count(),0)
    await at('#clear').click()
    assert.equal(await count(),total)
    for (const category of new Set(data.skins.flatMap(skin => skin.categories))) {
      await at('#filter').selectOption(category)
      assert.equal(await count(),new Set(data.skins
        .filter(skin => skin.categories.includes(category)).map(skin => poseOf(skin.id))).size)
    }
    await at('#filter').selectOption('')
    await search.fill('стоя')
    assert.equal(await at('#tiles [data-pose="Standing"]:visible').count(),1)
    await search.fill('джемпер')
    const tile = at('#tiles [data-pose="Standing"]')
    assert.equal(await tile.getAttribute('data-skin'),'Casual')
    await at('#filter').selectOption('В костюме')
    assert.equal(await count(),0)
    await at('#filter').selectOption('')
    await tile.click()
    await ready()
    assert.equal(await at('#download').getAttribute('download'),'Burgundy.tgs')
    assert.equal(await at('#play').getAttribute('aria-label'),'Пауза')
    const wear = async id => {
      await at('#outfits [data-skin="'+id+'"]').click()
      await ready()
      assert.equal(await at('#picks [aria-pressed=true]').getAttribute('data-skin'), id)
    }
    await wear('Standing')
    assert.equal(await at('#play').getAttribute('aria-label'),'Пауза')
    await frame(91)
    await wear('Casual')
    await assertFrame(91)
    await wear('Standing')
    await assertFrame(91)
    assert.equal(await at('#play').getAttribute('aria-label'),'Воспроизвести')
    assert.equal(await at('#download').getAttribute('download'),'Navy.tgs')
    assert.equal(await tile.getAttribute('data-skin'),'Casual')
    await search.fill('')
    assert.equal(await tile.getAttribute('data-skin'),'Standing')
    await at('#picks [data-pose="LaughPolo"]').click()
    await ready()
    await frame(106)
    for (const id of ['LaughPolo', 'Laugh', 'LaughPolo']) {
      await wear(id)
      await assertFrame(106)
      assert.equal(await at('#download').getAttribute('download'),id + '.tgs')
    }
    await at('#tiles button').last().click()
    await ready()
    assert.equal(await at('#title').innerText(),data.poses.at(-1).title)
    await at('#picks button').first().click()
    await ready()
    await frame(0)
    await at('#sizes').scrollIntoViewIfNeeded()
    await at('#motion').click()
    await page.waitForFunction(() => Number(document.getElementById('timeline').value) > 2)
    await at('#motion').click()
    assert.ok(await at('#samples canvas').evaluateAll(items => items.every(canvas =>
      canvas.getContext('2d').getImageData(0,0,canvas.width,canvas.height).data.some(n => n))))
    await shot('scale')
    await page.emulateMedia({reducedMotion:'reduce'})
    await at('#picks button').first().click()
    await ready()
    assert.equal(await at('#play').getAttribute('aria-label'), 'Воспроизвести')
    await at('#picks [data-pose="Standing"]').click()
    await ready()
    await wear('Casual')
    await at('#picks [data-pose="Heart"]').click()
    await ready()
    await at('#picks [data-pose="Standing"]').click()
    await ready()
    assert.equal(await at('#download').getAttribute('download'),'Burgundy.tgs')
    await page.evaluate(() => window.scrollTo(0,0))
    await shot('stack')
    for (const width of [320,390,480,768,826,1024,1280,1512]) {
      await page.setViewportSize({width,height:844})
      const overflows = await page.evaluate(() => {
        const elements = [document.documentElement, ...document.querySelectorAll('.stage,.info,.controls,.samples,#outfits,nav')]
        return elements.filter(el => el.scrollWidth > el.clientWidth+1).map(el => el.tagName + '.' + el.className)
      })
      assert.deepEqual(overflows, [], 'overflow at '+width+': '+overflows)
      if (width === 390) await shot('mobile')
    }
    assert.deepEqual(errors, [])
    console.log('Verified offline playback, controls, files, filters and responsive layout for',total,'poses and',data.skins.length,'skins.')
  } finally {
    await browser.close()
  }
}
check().catch(error => {console.error(error); process.exitCode=1})
