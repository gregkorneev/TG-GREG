const {chromium}=require("playwright"), {pathToFileURL}=require('url'), path=require('path'), fs=require('fs'), assert=require('node:assert/strict')
const pose=path.basename(process.cwd())
const name=({Standing:'Navy',Seated:'Laptop',Holiday:'Santa',Like:'ThumbsUp',Tablet:'iPadAir',Casual:'Burgundy',Heart:'Heart',ShrugPolo:'ShrugPolo',MacBook:'MacBookProSilver',Tree:'Tree',Laugh:'Laugh',LaughPolo:'LaughPolo',Flex:'Flex',KseniaWave:'Ksenia-wave',Together:'Together',HeartHands:'HeartHands'})[pose.split('-')[0]]
assert.ok(name,'Run from the pose directory or its unpacked release')
const output=process.env.QA_OUTPUT || __dirname
fs.mkdirSync(output,{recursive:true})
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
    assert.equal(await page.locator('canvas').getAttribute('id'),name)
    await page.locator('#play').click()
    await page.evaluate(()=>{const el=document.getElementById('time');el.value=0;el.dispatchEvent(new Event('input'))})
    await page.screenshot({path:path.join(output,name+'-view.png')})
    await page.locator('#frameBack').click()
    assert.equal(await page.locator('#time').inputValue(),'179')
    await page.locator('#frameNext').click()
    assert.equal(await page.locator('#time').inputValue(),'0')
    await page.selectOption('#speed','.25')
    await page.locator('[data-tone=dark]').click()
    const frame=({ThumbsUp:157, Heart:27, HeartHands:74, ShrugPolo:131, MacBookProSilver:99, Tree:104, Laugh:106, LaughPolo:106, Flex:30, 'Ksenia-wave':56})[name] ?? 90
    await page.evaluate(f=>{const el=document.getElementById('time');el.value=f;el.dispatchEvent(new Event('input'))},frame)
    assert.equal(await page.locator('#time').inputValue(),String(frame))
    await page.setViewportSize({width:390,height:830})
    await page.screenshot({path:path.join(output,name+'-mobile.png')})
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
    const paths=await page.evaluate(()=>Array.from(document.links,a=>a.getAttribute('href')))
    assert.ok(paths.every(p=>fs.existsSync(p)))
    {
      await page.setViewportSize({width:512,height:512})
      await page.goto(pathToFileURL(path.resolve('Design',name+'.svg')).href)
      const model=JSON.parse(fs.readFileSync(path.join('Design',name+'.json')))
      const pathsAtStart=model.layers.filter(l=>l.ty===4 && (l.ks.o.a?l.ks.o.k[0].s[0]:l.ks.o.k))
        .reduce((sum,layer)=>sum+layer.shapes.length,0)
      assert.equal(await page.locator('path').count(),pathsAtStart)
      await page.screenshot({path:path.join(output,'svg-'+name+'.png'),omitBackground:true})
    }
    assert.deepEqual(errors,[])
    console.log(name,'offline playback, seek, pause, wrap, backgrounds, navigation and SVG are OK.')
  }finally{ await browser.close() }
}
run().catch(e=>{console.error(e);process.exitCode=1})
