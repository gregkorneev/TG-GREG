/* Run the unmodified Telegram saveData checks in Node. No project scripts,
 * expression strings, CEP app or extension are run. Only our own test art is written.
 */
const fs = require('node:fs')
const path = require('node:path')
const vm = require('node:vm')
const zlib = require('node:zlib')
const assert = require('node:assert/strict')
const root = path.resolve(__dirname,'..')
const from = name => fs.readFileSync(path.join(root,'sources/validator',name),'utf8')
const out = path.join(root,'experiments')
const dir = path.join(root,'sources/pack')
let event, contents
function File() {
  this.open = this.close = () => {}
  this.write = bytes => { contents=Buffer.from(bytes,'latin1') }
}
const bm = {JSON, bm_eventDispatcher:{sendEvent: (name,payload) => {event={name,payload}}}}
const context=vm.createContext({$: {__bodymovin:bm}, File})
for (const filename of ['layerTypes.jsx','dataManager.jsx']) {
  // ExtendScript's short-circuit assignment in its Base64 decoder needs an if in V8.
  const source=from(filename).replace('F.cache || F.cache =', 'if (!F.cache) F.cache =')
  vm.runInContext(source,context,{filename,timeout:1000})
}
// Substitute the single ES module export so the original helper can access Node zlib.
const compress=vm.runInNewContext(from('DataCompressorHelper.js').replace('export default compressData','compressData'),
  {Buffer,require: (id) => {assert.equal(id,'zlib');return zlib}})
async function test(file,personal) {
  const label=path.basename(file,'.json')
  const raw=fs.readFileSync(file)
  const x=JSON.parse(raw)
  x.fonts ??= []
  x.comps ??= []
  event=null
  contents=null
  bm.bm_dataManager.saveData(x,'output.tgs',{},()=>{})
  const pass=event.name==='tg:compress'
  const result={label, passed_layer_checks:pass,reason:pass?'':event.payload.message.split('<br />').pop()}
  if(pass && personal) {
    const {buf}=await compress(event.payload)
    bm.bm_dataManager.dataCompressed(buf.toString('base64'))
    assert.ok(contents && contents.equals(buf))
    assert.deepEqual(JSON.parse(zlib.gunzipSync(buf)),JSON.parse(raw))
    fs.writeFileSync(path.join(out,label+'-tg.tgs'),buf)
    result.official_compressor_bytes=buf.length
  }
  return result
}
;(async function(){
  const data=[]
  for(const f of fs.readdirSync(dir).filter(s=>/^(?:\d{3}|contest435)\.json$/.test(s)).sort()) {
    data.push(await test(path.join(dir,f),false))
  }
  for(const f of ['navy.json','ivory.json'])data.push(await test(path.join(out,f),true))
  fs.writeFileSync(path.join(root,'analysis/telegram-check.json'), JSON.stringify(data,null,2))
  console.log(data.length,'files tested',data.filter(r=>!r.passed_layer_checks).length,'rejected')
  console.log(data.slice(-3))
})().catch(err=>{console.error(err);process.exitCode=1})
