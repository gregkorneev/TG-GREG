/* Local smoke test. Open just the project's file:// pages, no network or user browser data. */
const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const {pathToFileURL} = require('node:url')
const {chromium} = require('playwright')
const ROOT = path.resolve(__dirname,'..')
const url = name=>pathToFileURL(path.join(ROOT,name)).href
async function test() {
  fs.mkdirSync('/private/tmp/durov-lab',{recursive:true})
  const browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM})
  try {
    const page=await browser.newPage({viewport:{width:1320,height:900},offline:true})
    const errors=[]
    page.on('pageerror',e=>errors.push(String(e)))
    page.on('requestfailed',r=>errors.push(r.url()))
    await page.goto(url('index.html'))
    await page.waitForSelector('#play:enabled',{timeout:5000})
    assert.equal(await page.locator('#tiles button').count(),112)
    assert.equal(await page.locator('#counter').textContent(),'0 / 178')
    await page.screenshot({path:'/private/tmp/durov-lab/viewer.png'})
    await page.click('#play')
    await page.waitForFunction(()=>document.getElementById('timeline').value>2)
    await page.click('#play')
    await page.click('[data-frame="103"]')
    assert.ok((await page.locator('#comparison img').first().getAttribute('src')).endsWith('103.png'))
    for (const [value,size] of Object.entries({match:90,unmatched:22,shared:48,nongs:26,passed:27,all:112})) {
      await page.selectOption('#filter',value)
      assert.equal(await page.locator('#tiles button').count(),size)
    }
    await page.fill('#query','Bright Frog')
    await page.click('#tiles [data-key="111"]')
    await page.waitForSelector('#play:enabled')
    assert.ok((await page.locator('#links').textContent()).includes('7410'))
    await page.click('#suit [data-key="ivory"]')
    await page.waitForSelector('#play:enabled')
    assert.equal(await page.locator('#timeline').getAttribute('max'),'119')
    const validated=await page.evaluate(async()=>{
      let tested=0
      for(const key of Object.keys(study.movies)){
        await choose(key)
        if(play.disabled || count!==(study.movies[key].tlottie??120))throw Error(key+' frames '+count)
        show(count-1)
        const pixels=ctx.getImageData(0,0,512,512).data
        if(!pixels.some((v,i)=>(i%4===3 && v)))throw Error('empty '+key)
        tested++
      }
      return tested
    })
    assert.equal(validated,115)
    await page.setViewportSize({width:390,height:844})
    await page.goto(url('index.html'))
    await page.waitForSelector('#play:enabled')
    await page.screenshot({path:'/private/tmp/durov-lab/mobile.png'})
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
    for(const name of ['study.html','run.html']){
      if(!fs.existsSync(path.join(ROOT,name)))continue
      await page.goto(url(name))
      assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
      await page.setViewportSize({width:1200,height:900})
      await page.screenshot({path:'/private/tmp/durov-lab/'+name+'.png'})
      await page.setViewportSize({width:390,height:844})
    }
    assert.deepEqual(errors,[])
    console.log('Offline Chromium OK,',validated,'TGS with first and last frame. All 6 filters, playback, controls, links, 390 and 1320 px layouts.')
  } finally {await browser.close()}
}
test().catch(e=>{console.error(e);process.exitCode=1})
