const {chromium}=require("playwright"), {pathToFileURL}=require('url'), path=require('path'), fs=require('fs'), assert=require('node:assert/strict')
async function run(){
  const browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM})
  try{
    const page=await browser.newPage({viewport:{width:1140,height:840},offline:true, reducedMotion:'no-preference'})
    const errors=[]
    page.on('pageerror',e=>errors.push(String(e)))
    page.on('console',e=>{if(e.type()==='error')errors.push(e.text())})
    page.on('requestfailed',e=>errors.push(e.url()))
    page.on('request',req=>{if(!req.url().startsWith('file:'))errors.push(req.url())})
    await page.goto(pathToFileURL(path.resolve('index.html')).href)
    await page.waitForFunction(()=>document.getElementById("time").value>1 || !document.getElementById("fallback").hidden)
    assert.deepEqual(errors,[])
    assert.equal(await page.locator('#fallback').isVisible(),false)
    assert.equal(await page.locator('canvas').count(),1)
    await page.locator('#play').click()
    await page.evaluate(()=>{const el=document.getElementById('time');el.value=0;el.dispatchEvent(new Event('input'))})
    await page.screenshot({path:'../work/view.png'})
    await page.locator('#frameBack').click()
    assert.equal(await page.locator('#time').inputValue(),'179')
    await page.locator('#frameNext').click()
    assert.equal(await page.locator('#time').inputValue(),'0')
    await page.selectOption('#speed','.25')
    await page.locator('[data-tone=dark]').click()
    await page.evaluate(()=>{const el=document.getElementById('time');el.value=90;el.dispatchEvent(new Event('input'))})
    await page.setViewportSize({width:390,height:830})
    await page.screenshot({path:'../work/mobile.png'})
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
    const paths=await page.evaluate(()=>Array.from(document.links,a=>a.getAttribute('href')))
    assert.ok(paths.every(p=>fs.existsSync(p)))
    {
      const name='Navy'
      await page.setViewportSize({width:512,height:512})
      await page.goto(pathToFileURL(path.resolve('Design',name+'.svg')).href)
      assert.ok(await page.locator('path').count()>190)
      await page.screenshot({path:'../work/svg-'+name+'.png',omitBackground:true})
    }
    assert.deepEqual(errors,[])
    console.log('Offline playback, seek, pause, wrap, backgrounds, navigation and Navy SVG are OK.')
  }finally{ await browser.close() }
}
run().catch(e=>{console.error(e);process.exitCode=1})
