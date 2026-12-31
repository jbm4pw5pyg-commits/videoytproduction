// Read-only reconciliation. No network calls. Inputs are private, never commit them.
function daily({day, now, rows, posts, channel, complete=false}) {
  const zoned=new Intl.DateTimeFormat('sv-SE',{timeZone:'Europe/Berlin',
    year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',hourCycle:'h23'})
  const berlin=t=>zoned.format(new Date(t))
  const valid=id=>/^[A-Za-z0-9_-]{11}$/.test(id||'')
  const today=berlin(now)
  if(!channel || !day || today.slice(0,10)!==day || !Array.isArray(posts) || !Array.isArray(rows)) throw Error('Use Berlin production date and current time')
  const slots=['10:00','13:00','16:00']
  const seen=new Map(), reserved=new Set(), errors=[], archived=[], longs=[], uncertain=[]
  const minute=s=>60*Number(s.slice(0,2))+Number(s.slice(3,5))
  const time=t=>berlin(t).slice(-5)
  function occupy(t) {
    for(const slot of slots) if(Math.abs(minute(t)-minute(slot))<5) reserved.add(slot)
  }
  function insert(id,at,kind,title) {
    if(!valid(id)){ errors.push('Check ID for '+title); return }
    const before=seen.get(id)
    if(before && before.at!==at && Math.abs(minute(before.at)-minute(at))>=5)errors.push('Check conflicting times for '+id)
    if(!before || kind==='sent') seen.set(id,{id,at,kind,title})
    occupy(at)
  }
  if(!complete) errors.push('Channel or planner snapshot incomplete')
  if(!rows[0]?.[0]?.includes('Direktannahme aktiv') || rows[2]?.[5]!=='YouTube-ID')
    errors.push('Check Uploads!B3:H and direct intake')
  for(const [key,format,mode,stamp,status,id,title] of rows.slice(3)){
    if(!key) continue
    if(['Archiv','Nur Ablage'].includes(status)){archived.push(key); continue}
    if(format!=='Short'){if(format!=='Lang') errors.push('Check format '+key); continue}
    if(!stamp && !key.startsWith(day) && mode==='Manuell')continue
    let at
    if(typeof stamp==='number') at=new Date(Math.round((stamp-25569)*86400000)).toISOString().slice(0,16).replace('T',' ')
    else at=String(stamp).trim().replace(/^(\d\d)\.(\d\d)\.(\d{4}) /,'$3-$2-$1 ')
    if(!/^\d{4}-\d\d-\d\d \d\d:\d\d$/.test(at)){errors.push('Check time '+key);continue}
    if(!at.startsWith(day)) continue
    const clock=at.slice(-5)
    occupy(clock)
    if(['Geplant','Öffentlich'].includes(status)&&mode==='YouTube') insert(id,clock,status,title)
    else {uncertain.push({key,status,clock,id});if(valid(id))insert(id,clock,status,title)}
  }
  for(const p of posts) {
    if(p.channelId!==channel || !['sent','sending','scheduled','needs_approval','error'].includes(p.status)) continue
    const stamp=p.status==='sent'?p.sentAt:p.dueAt
    if(!stamp){errors.push('Missing post time');continue}
    if(!berlin(stamp).startsWith(day)) continue
    const at=time(stamp), asset=p.assets?.[0], url=asset?.source||''
    const id=url.match(/^https:\/\/(?:www\.)?youtube\.com\/shorts\/([\w-]{11})(?:[?&#/]|$)/)?.[1]
    if(p.status==='sent' && id)insert(id,at,p.status,p.metadata?.title||url)
    else if(p.status==='sent' && p.confirmedLong===true)longs.push({at,url})
    else {occupy(at);uncertain.push({at,url,status:p.status})}
  }
  const openings=['sichtbarer Widerspruch','sichtbare Gefahr','entscheidende Spur']
  const shift=((Date.parse(day+'T00:00:00Z')-Date.UTC(2027,0,1))/86400000%3+3)%3
  if(new Set([...seen.values()].map(x=>x.at)).size!==seen.size)errors.push('More than one Short at one time')
  const room=Math.max(0,3-seen.size)
  let offered=0
  const plan=slots.map((at,i)=>{
    const state=reserved.has(at)?'reserved':minute(at)-minute(today.slice(-5))<=30?'too late':
      errors.length||uncertain.length?'check':offered++<room?'candidate':'daily cap'
    return {slot:i+1,at,state,opening:openings[(i+shift)%3]}
  })
  return {day,shorts:[...seen.values()],longs,archived,uncertain,errors,plan}
}
if(typeof module!=='undefined'){
  module.exports=daily
  if(require.main===module){
    const s=daily(JSON.parse(require('node:fs').readFileSync(0,'utf8')))
    console.log(JSON.stringify(s,null,2))
    if(s.errors.length||s.uncertain.length)process.exitCode=2
  }
}
