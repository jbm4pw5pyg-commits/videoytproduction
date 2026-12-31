const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const code=fs.readFileSync(process.argv[2]||__dirname+'/../cloud/Code.gs','utf8')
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
ctx.Utilities={formatDate:(dt,tz,fmt)=>{
  const parts=Object.fromEntries(new Intl.DateTimeFormat('sv-SE',{timeZone:tz,year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',hourCycle:'h23'}).formatToParts(dt).map(o=>[o.type,o.value]))
  return fmt==='yyyy-MM-dd'?parts.year+'-'+parts.month+'-'+parts.day:parts.hour+':'+parts.minute
}}
const directJob={...p,channel:code.match(/const CHANNEL = '([^']+)'/)[1],route:'Direct'}
for(const [date,h] of [['2027-01-01',9],['2027-03-28',8],['2027-07-01',8],['2027-10-31',9]]){
  const job=k=>({...directJob,at:date+'T'+String(k).padStart(2,'0')+':00:00Z'})
  for(const slot of [h,h+3,h+6])assert.equal(+ctx.directTime_(job(slot),date),Date.parse(job(slot).at))
  for(const candidate of [job(h+1),{...job(h),channel:'another'},{...job(h),state:'Nur Ablage'},{...job(h),route:'Buffer'}])
    assert.throws(()=>ctx.directTime_(candidate,date))
  assert.throws(()=>ctx.directTime_(job(h),'2026-12-31'))
}
console.log('Berlin slots OK')
// Pass a future private production through sync_ twice. One row per film, one time per slot.
const stamp='2030-01-15 001500'
const entries=[1,2,3].map((x,i)=>({...directJob,name:'Film'+x,title:'Story '+x,sha:String(x).repeat(64),at:'2030-01-15T'+String(9+3*i).padStart(2,'0')+':00:00Z'}))
const f={getName:()=>stamp,getFilesByName:()=>({hasNext:()=>true}),getDateCreated:()=>new Date(2029,0,1)}
db.clear();db.set('directAfter','1')
rows.length=0
Object.assign(c.sh,{getLastRow:()=>5+rows.length,getMaxRows:()=>1000})
const range=c.sh.getRange.bind(c.sh)
c.sh.getRange=(i,j)=>{if(!rows[i-6])rows[i-6]=[];return range(i,j)}
c.root={getFolders:()=>{let any=true;return {hasNext:()=>any,next:()=>{any=false;return f}}}}
ctx.private_=obj=>obj
ctx.plans_=()=>entries
ctx.record_=(_,key)=>({p:entries.find(e=>stamp+'/'+e.name===key),folder:f})
ctx.sync_(c);ctx.sync_(c)
assert.equal(rows.length,3)
for(const [i,r] of rows.entries()){
  assert.equal(r[4],'Wartet')
  assert.equal(r[3].toISOString(),entries[i].at.replace('Z','.000Z'))
}
console.log('Idempotent three-job import OK')

// Exercise the upload protocol as well, with no network access or real tokens.
db.clear()
const ids=['simulated01','simulated02','simulated03']
const sizes=[8388608+29,750000,500000]
let index, offset, sent
vm.runInContext(code.slice(code.indexOf('function files_('),code.indexOf('function video_(')),ctx)
f.getFilesByName=name=>{
  if(name==='Paare.tsv')return {hasNext:()=>true}
  assert.equal(name,entries[index].name+'.mp4')
  let pending=true
  return {hasNext:()=>pending,next:()=>{pending=false;return {getId:()=>entries[index].name}}}
}
ctx.fetch_=(url,req,codes)=>{
  const reply=(status,data)=>{
    assert.ok(codes.includes(status))
    return {getContentText:()=>JSON.stringify(data),getHeaders:()=>data,getBlob:()=>({getBytes:()=>data})}
  }
  if(url.includes('?fields='))return reply(200,{size:sizes[index],version:'1',sha256Checksum:entries[index].sha})
  if(req.method==='post'){
    assert.equal(JSON.parse(req.payload).status.privacyStatus,'private')
    offset=0
    return reply(200,{Location:'https://www.googleapis.com/upload/youtube/v3/videos?mock'})
  }
  if(req.headers.Range){
    const [a,b]=req.headers.Range.match(/\d+/g).map(Number)
    assert.equal(a,offset)
    return reply(206,{length:b-a+1})
  }
  assert.equal(req.method,'put')
  const last=offset+req.payload.length-1
  assert.equal(req.headers['Content-Range'],'bytes '+offset+'-'+last+'/'+sizes[index])
  offset=last+1
  if(offset<sizes[index])return reply(308,{Range:'bytes=0-'+last})
  sent++
  return reply(201,{id:ids[index]})
}
db.set('directAfter','1')
rows.length=0
for(const [i,e] of entries.entries())Object.assign(e,{size:sizes[i],parts:0})
ctx.sync_(c)
es.length=0;sent=0
ctx.video_=id=>({snippet:{title:entries[ids.indexOf(id)].title},status:{uploadStatus:'processed',privacyStatus:'private',publishAt:es.find(e=>e.id===id)?.status.publishAt}})
for(const [i,r] of rows.entries()){
  index=i
  ctx.process_(c,i+6,r,'test')
  assert.equal(r[4],'Verarbeitung')
  assert.equal(r[5],ids[i])
  ctx.process_(c,i+6,r,'test')
  assert.equal(r[4],'Geplant')
  assert.equal(es[i].status.publishAt,Date.parse(entries[i].at)===+r[3]?r[3].toISOString():'bad time')
}
ctx.sync_(c)
assert.equal(rows.length,3)
assert.equal(sent,3)
console.log('Three simulated uploads including HTTP 308 and schedule readback OK')
