const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const code=fs.readFileSync(__dirname+'/../cloud/Code.gs','utf8')
const db=new Map(), es=[], p={name:'One',format:'Short',sha:'d'.repeat(64),state:'Bereit',title:'One',caption:'A',tags:'B'}
const row=['2026-12-31 0100/One','Short','Manuell',new Date(Date.now()+7200000),'Bereit','','One']
const rows=[row]
const c={sh:{getRange(i,j){return {setValue(x){rows[i-6][j-2]=x},setValues(arr){rows[i-6].splice(j-2,arr[0].length,...arr[0])},setNumberFormat(){}}}}}
const yt={Channels:{list:()=>({items:[{id:'wrong'}]})},PlaylistItems:{list:()=>({items:[{snippet:{title:'  ONE '}}]})},Videos:{update(v){es.push(v)}}}
const ctx={Date,YouTube:yt,SpreadsheetApp:{flush(){}},PropertiesService:{getUserProperties:()=>({setProperty:(k,v)=>db.set(k,v),getProperty:k=>db.get(k)})}}
vm.createContext(ctx);vm.runInContext(code,ctx)
assert.throws(()=>ctx.guard_(),/Kanal/)
assert.throws(()=>ctx.recent_('p','One'),/vorhanden/)
assert.throws(()=>ctx.fetch_('https://www.googleapis.com.evil.example/',{},[200]),/Uploadziel/)
ctx.rows_=()=>rows
ctx.record_=()=>({p,folder:{}})
ctx.signature_=JSON.stringify
p.state='Nur Ablage'
assert.throws(()=>ctx.queue_(c,6),/Freigabe/)
p.state='Bereit'
rows.push([...row])
assert.throws(()=>ctx.queue_(c,6),/doppelt/)
rows.pop()
const dt=row[3]
row[3]=new Date()
assert.throws(()=>ctx.queue_(c,6),/Vorlauf/)
row[3]=dt
ctx.queue_(c,6)
assert.equal(row[4],'Wartet')
ctx.recent_=()=>{}
ctx.send_=()=>{throw new Error('timeout')}
ctx.process_(c,6,row,'p')
assert.equal(row[2],'Gesperrt')
assert.equal(db.get(p.sha),'Gesperrt')
assert.equal(es.length,0)
row[2]='Manuell';row[4]='Bereit'
assert.throws(()=>ctx.queue_(c,6),/Freigabe/)
db.clear();ctx.queue_(c,6)
ctx.send_=()=>{db.set(p.sha,'abc12345678');return 'abc12345678'}
ctx.process_(c,6,row,'p')
assert.equal(row[4],'Verarbeitung')
ctx.guard_=()=>{}
ctx.video_=()=>({snippet:{title:'One'},status:{uploadStatus:'processed',privacyStatus:'private',publishAt:es[0]?.status.publishAt}})
ctx.process_(c,6,row,'p')
assert.equal(row[4],'Geplant');assert.equal(es.length,1)
assert.equal(es[0].status.publishAt,dt.toISOString())
assert.equal(es[0].status.privacyStatus,'private')
console.log('Queue OK')
