/* Run the unmodified Telegram saveData checks in Node. No project scripts,
 * expression strings, CEP app or extension are run. Only our own test art is written.
 */
const fs = require('node:fs')
const path = require('node:path')
const vm = require('node:vm')
const zlib = require('node:zlib')
const assert = require('node:assert/strict')
const root = process.argv[2] ? path.resolve(process.argv[2]) : path.resolve(__dirname,'..')
const model = process.argv[3] || 'Navy'
assert.match(model, /^[A-Za-z0-9_-]+$/)
const from = name => fs.readFileSync(path.join(__dirname,'telegram',name),'utf8')
const out=root
const dir = path.join(root,'Design')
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
async function test(file) {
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
  if(pass) {
    const {buf}=await compress(event.payload)
    bm.bm_dataManager.dataCompressed(buf.toString('base64'))
    assert.ok(contents && contents.equals(buf))
    assert.deepEqual(JSON.parse(zlib.gunzipSync(buf)),JSON.parse(raw))
    fs.writeFileSync(path.join(out,label+'.tgs'),buf)
    result.official_compressor_bytes=buf.length
  }
  return result
}

;(async function(){
  const row=await test(path.join(dir,model+'.json'))
  assert.ok(row.passed_layer_checks,row.reason)
  const results=[row]
  console.log(results)
  fs.writeFileSync(path.join(root,'Tests','Bodymovin-TG.json'),JSON.stringify(results,null,2))
})().catch(err=>{ console.error(err); process.exitCode=1 })
