/** Bound Google Sheets script. Enable the advanced YouTube Data API v3 service.
 * Schedule via the menu or opt in to future direct jobs. No Buffer fallback. */
const CHANNEL = 'YOUR_CHANNEL_ID', TZ = 'Europe/Berlin', TAB = 'Uploads';
const PROP = () => PropertiesService.getUserProperties();
const api = 'https://www.googleapis.com/';
const requireOK = (ok,reason) => {if (!ok) throw new Error(reason)};
function onOpen(){
  SpreadsheetApp.getUi().createMenu('YouTube')
    .addItem('Einrichten und synchronisieren','setup')
    .addItem('Ordner einlesen','refresh')
    .addItem('Ausgewählte Zeile einplanen','queueRow')
    .addItem('Ausgewählte Zeile pausieren','pauseRow')
    .addItem('Jetzt prüfen','tick')
    .addItem('Neue Direktaufträge automatisch annehmen','direct')
    .addItem('Direktannahme beenden','manual')
    .addItem('Automatik ausschalten','stop').addToUi();
}
function guard_(){
  const mine=YouTube.Channels.list('id,contentDetails',{mine:true}).items || [];
  requireOK(mine.length===1 && mine[0].id===CHANNEL,'Falscher Kanal oder keine eindeutige Auswahl.');
  return mine[0].contentDetails.relatedPlaylists.uploads;
}
function locked_(fn){
  const l=LockService.getScriptLock();
  l.waitLock(12000);
  try{return fn()}finally{l.releaseLock()}
}
function private_(f){
  requireOK(f.getOwner() && f.getOwner().getEmail()===Session.getEffectiveUser().getEmail() &&
    f.getSharingAccess()===DriveApp.Access.PRIVATE && !f.getViewers().length && !f.getEditors().some(e=>e.getEmail()!==Session.getEffectiveUser().getEmail()),'Eigentümer oder Freigabe prüfen.');
  return f;
}
function uniq_(it){requireOK(it.hasNext(),'Datei fehlt');const f=it.next();requireOK(!it.hasNext(),'Name doppelt');return f}
function ctx_(){
  const ss=SpreadsheetApp.openById(PROP().getProperty('sheet'));
  const root=private_(uniq_(private_(DriveApp.getFileById(ss.getId())).getParents()));
  requireOK(root.getName()==='YouTube' && root.getId()===PROP().getProperty('root'),'Ablage geändert');
  const sh=ss.getSheetByName(TAB);requireOK(sh && sh.getRange('B5').getValue()==='Produktion','Tabelle prüfen');
  return {ss,sh,root};
}
function notice_(mode){
  const sh=SpreadsheetApp.getActiveSpreadsheet().getSheetByName(TAB);
  sh.getRange('B3').setValue('Täglich 10:00 · 13:00 · 16:00 Uhr (Berlin)    |    '+mode+'    |    Erst „Geplant“ mit Video-ID bestätigt den Termin.');
}
function stop(){
  for(const t of ScriptApp.getProjectTriggers())if(t.getHandlerFunction()==='tick') ScriptApp.deleteTrigger(t);
  PROP().deleteProperty('running');manual();
}
function manual(){
  PROP().deleteProperty('directAfter');
  notice_('Direktannahme aus');
}
function enable_(){
  PROP().setProperty('directAfter',String(Date.now()));
  notice_('Direktannahme aktiv');
}
function setupDirekt(){
  setup();
  enable_();
  SpreadsheetApp.getActiveSpreadsheet().toast('Neue freigegebene Shorts werden automatisch für 10, 13 und 16 Uhr Berliner Zeit eingeplant.');
}
function direct(){
  guard_();
  requireOK(PROP().getProperty('running')==='yes','Zuerst einrichten.');
  const ui=SpreadsheetApp.getUi();
  if(ui.alert('Direktannahme','Künftige freigegebene Shorts im privaten YouTube-Ordner automatisch um 10, 13 und 16 Uhr Berliner Zeit auf dem geprüften Kanal veröffentlichen?',ui.ButtonSet.YES_NO)===ui.Button.YES){
    enable_();
  }
}
function setup(){
  guard_();
  const ss=SpreadsheetApp.getActiveSpreadsheet(),root=private_(uniq_(private_(DriveApp.getFileById(ss.getId())).getParents()));
  requireOK(root.getName()==='YouTube','Die Tabelle muss direkt in YouTube liegen.');
  ss.setSpreadsheetTimeZone(TZ);
  PROP().setProperties({root:root.getId(),sheet:ss.getId()});
  refresh();
  stop();ScriptApp.newTrigger('tick').timeBased().everyMinutes(5).create();
  PROP().setProperty('running','yes');onOpen();
  ss.toast('Kanal geprüft. Nur von dir eingeplante Zeilen starten automatisch.');
}
function read_(folder,n){return private_(uniq_(folder.getFilesByName(n))).getBlob().getDataAsString('UTF-8')}
function rows_(sh){
  return sh.getLastRow()<6?[]:sh.getRange(6,2,sh.getLastRow()-5,7).getValues();
}
function plans_(f){
  requireOK(/^20\d\d-\d\d-\d\d \d{4}(\d\d)?$/.test(f.getName()),'Ordnername');
  requireOK(read_(f,'Start.txt').trim()==='YT-DESK-1','Start fehlt');
  const codes=read_(f,'Paare.tsv').trim().split(/\r?\n/);
  const items=JSON.parse(read_(f,'Plan.json'));
  for(const p of items){
    requireOK(/^[a-zA-Z0-9_-]{1,36}$/.test(p.name) && /^[a-f0-9]{64}$/.test(p.sha) &&
      /^[a-f0-9]{64}$/.test(p.jpg) && Number.isSafeInteger(p.size) && p.size>0 &&
      Number.isInteger(p.parts) && p.parts>=0 && p.parts<1000 &&
      codes.includes([p.name,p.sha,p.jpg,p.parts].join('\t')) &&
      ['Short','Lang'].includes(p.format) && p.title && !/^[=+@-]/.test(p.title),'Ungültige Übergabe');
  }
  return items;
}
function directTime_(p,stamp){
  requireOK(p.format==='Short' && p.channel===CHANNEL && p.route==='Direct' && p.state==='Bereit','Kein freigegebenes Short');
  requireOK(/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:00(\.000)?Z$/.test(p.at||''),'Ungültige UTC-Zeit');
  const date=new Date(p.at);
  requireOK(Number.isFinite(+date) && Utilities.formatDate(date,TZ,'yyyy-MM-dd')===stamp.slice(0,10) &&
    ['10:00','13:00','16:00'].includes(Utilities.formatDate(date,TZ,'HH:mm')),'Außerhalb der Berliner Termine');
  return date;
}
function sync_(c,incremental=false){
  const known=new Set(rows_(c.sh).map(r=>r[0]));
  const after=Number(PROP().getProperty('directAfter'));
  const dirs=c.root.getFolders();
  while(dirs.hasNext()){
    const f=dirs.next();
    if(incremental && Date.now()-f.getLastUpdated().getTime()>2*86400000)continue;
    if(!/^20\d\d-\d\d-\d\d \d{4}(\d\d)?$/.test(f.getName()) || !f.getFilesByName('Paare.tsv').hasNext())continue;
    for(const p of plans_(private_(f))){
      const key=f.getName()+'/'+p.name;
      if(known.has(key))continue;
      const idx=c.sh.getLastRow()+1;
      if(idx>c.sh.getMaxRows())c.sh.insertRowsAfter(idx-1,100);
      c.sh.getRange(idx,2,1,7).setValues([[key,p.format,'Manuell','',p.state==='Bereit'?'Bereit':'Nur Ablage','',p.title]]);
      known.add(key);
      if(after && f.getDateCreated().getTime()>after && p.route==='Direct' && p.state==='Bereit'){
        try{
          c.sh.getRange(idx,5).setValue(directTime_(p,f.getName()));
          SpreadsheetApp.flush();
          queue_(c,idx);
        }catch(e){c.sh.getRange(idx,6).setValue('Prüfen · Auftrag gesperrt')}
      }
    }
  }
}
function refresh(){locked_(()=>sync_(ctx_()))}
function parseBerlin_(v){
  if(v instanceof Date)return v;
  const s=String(v).trim(),fmt='yyyy-MM-dd HH:mm';
  const date=Utilities.parseDate(s,TZ,fmt);
  requireOK(Utilities.formatDate(date,TZ,fmt)===s,'Zeit als JJJJ-MM-TT HH:mm eingeben.');
  return date;
}
function selected_(c){
  const active=SpreadsheetApp.getActiveSpreadsheet().getActiveRange();
  requireOK(active && active.getSheet().getSheetId()===c.sh.getSheetId() && active.getNumRows()===1 && active.getRow()>=6,'Eine Filmzeile auswählen.');
  return active.getRow();
}
function record_(c,key){
  const [stamp,name]=key.split('/');
  const folder=private_(uniq_(c.root.getFoldersByName(stamp)));
  const matches=plans_(folder).filter(p=>p.name===name);
  requireOK(matches.length===1,'Eintrag unklar');
  return {p:matches[0],folder};
}
function queueRow(){
  locked_(()=>{guard_();const c=ctx_();queue_(c,selected_(c))});
}
function signature_(p){
  return Utilities.base64EncodeWebSafe(Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256,JSON.stringify(p)));
}
function queue_(c,i){
    const rows=rows_(c.sh),r=rows[i-6];
    requireOK(r && !r[5] && r[2]==='Manuell' && ['Bereit','Pausiert'].includes(r[4]),'Bereits eingeplant, gesperrt oder nur Archiv.');
    const {p}=record_(c,r[0]);const at=parseBerlin_(r[3]);
    requireOK(p.state==='Bereit' && (!p.channel || p.channel===CHANNEL) && (!p.route || ['Direct','Manual'].includes(p.route)) && r[6]===p.title && r[1]===p.format && !PROP().getProperty(p.sha),'Keine Freigabe oder schon übertragen.');
    if(p.route==='Direct')requireOK(+directTime_(p,r[0])===+at,'Abweichender Direkttermin');
    requireOK(at.getTime()>Date.now()+30*60000,'Mindestens 30 Minuten Vorlauf.');
    requireOK(!rows.some((q,j)=>j!==i-6 && (q[0]===r[0] || q[6]===r[6] || (['Aktiv','YouTube','Gesperrt'].includes(q[2]) && q[3] && +parseBerlin_(q[3])===+at))),'Titel oder Zeit doppelt.');
    PROP().setProperty('job.'+r[0],JSON.stringify({sha:p.sha,at:at.toISOString(),title:p.title,sig:signature_(p)}));
    c.sh.getRange(i,4,1,3).setValues([['Aktiv',at,'Wartet']]);
    c.sh.getRange(i,5).setNumberFormat('yyyy-mm-dd hh:mm');
}
function pauseRow(){
  locked_(()=>{
    const c=ctx_(),i=selected_(c),r=rows_(c.sh)[i-6];
    requireOK(r && r[4]==='Wartet' && !r[5],'Übertragene oder laufende Filme bitte direkt in YouTube Studio verwalten.');
    PROP().deleteProperty('job.'+r[0]);
    c.sh.getRange(i,4).setValue('Manuell');c.sh.getRange(i,6).setValue('Pausiert');
  });
}
function fetch_(url,opt,codes){
  requireOK(/^https:\/\/(www|youtube)\.googleapis\.com\//.test(url),'Uploadziel abgelehnt');
  const resp=UrlFetchApp.fetch(url,{...opt,headers:{...(opt.headers||{}),Authorization:'Bearer '+ScriptApp.getOAuthToken()},muteHttpExceptions:true,followRedirects:false});
  requireOK(codes.includes(resp.getResponseCode()),'HTTP '+resp.getResponseCode()+'. YouTube Studio und Kontingent prüfen.');
  return resp;
}
function files_(p,folder){
  const files=[];let total=0;
  for(let i=0;i<Math.max(1,p.parts);i++){
    const f=private_(uniq_(folder.getFilesByName(p.name+'.mp4'+(p.parts?'.'+String(i+1).padStart(3,'0'):''))));
    const md=JSON.parse(fetch_(api+'drive/v3/files/'+f.getId()+'?fields=size,sha256Checksum,version',{},[200]).getContentText());
    requireOK(md.sha256Checksum===(p.parts?(p.checks||[])[i]:p.sha),'Prüfsumme der Quelldatei stimmt nicht.');
    files.push({id:f.getId(),size:Number(md.size),version:md.version});total+=Number(md.size);
  }
  requireOK(total===p.size,'Videolänge in Bytes abweichend');
  return files;
}
function recent_(list,title){
  const clean=x=>String(x).trim().toLowerCase().replace(/\s+/g,' ');
  let pageToken;
  do{
    const page=YouTube.PlaylistItems.list('snippet',{playlistId:list,maxResults:50,...(pageToken?{pageToken}:{})});
    requireOK(!(page.items||[]).some(e=>clean(e.snippet.title)===clean(title)),'Titel auf dem Kanal vorhanden');
    pageToken=page.nextPageToken;
  }while(pageToken);
}
function send_(p,folder){
  const files=files_(p,folder);
  const total=p.size;
  requireOK(p.title.length<=100 && p.caption && p.caption.length<=4900 && !/[<>]/.test(p.title+p.caption),'Titel oder Beschreibung prüfen');
  const body={snippet:{title:p.title,description:p.caption,tags:p.tags.split(',').map(x=>x.trim()).filter(Boolean),categoryId:'27',defaultLanguage:'en'},status:{privacyStatus:'private',selfDeclaredMadeForKids:false,containsSyntheticMedia:true}};
  const init=fetch_(api+'upload/youtube/v3/videos?uploadType=resumable&part=snippet,status&notifySubscribers=false',{method:'post',contentType:'application/json',headers:{'X-Upload-Content-Length':String(total),'X-Upload-Content-Type':'video/mp4'},payload:JSON.stringify(body)},[200,201]);
  const loc=init.getHeaders().Location||init.getHeaders().location;
  requireOK(loc && /^https:\/\/(www|youtube)\.googleapis\.com\/upload\/youtube\/v3\/videos\?/.test(loc),'Uploadziel nicht bestätigt.');
  let offset=0,id;
  for(const f of files){
    for(let i=0;i<f.size;i+=8388608){
      const end=Math.min(i+8388608,f.size)-1,n=end-i+1;
      const blob=fetch_(api+'drive/v3/files/'+f.id+'?alt=media',{headers:{Range:'bytes='+i+'-'+end}},[206,200]).getBlob();
      const bytes=blob.getBytes();
      requireOK(bytes.length===n && (offset+n===total || n%262144===0),'Unvollständiger Datenblock');
      const resp=fetch_(loc,{method:'put',contentType:'video/mp4',payload:bytes,headers:{'Content-Range':'bytes '+offset+'-'+(offset+n-1)+'/'+total}},offset+n===total?[200,201]:[308]);
      offset+=n;
      if(offset===total)id=JSON.parse(resp.getContentText()).id;
      else requireOK((resp.getHeaders().Range||resp.getHeaders().range)==='bytes=0-'+(offset-1),'Übertragungsstand unklar');
    }
  }
  requireOK(/^[\w-]{11}$/.test(id||''),'Upload-ID fehlt.');
  PROP().setProperty(p.sha,id);
  requireOK(JSON.stringify(files_(p,folder))===JSON.stringify(files),'Quelldatei geändert, Upload bleibt privat');
  return id;
}
function video_(id){
  const item=(YouTube.Videos.list('snippet,status',{id}).items||[])[0];
  requireOK(item && item.id===id && item.snippet.channelId===CHANNEL,'Video und Kanal nicht bestätigt.');
  return item;
}
function process_(c,i,r,playlist){
  const status=c.sh.getRange(i,6),store=PROP();
  try{
    const job=JSON.parse(store.getProperty('job.'+r[0])||'null');
    requireOK(job && +parseBerlin_(r[3])===Date.parse(job.at) && job.title===r[6],'Auftrag verändert');
    const {p,folder}=record_(c,r[0]);
    requireOK(job.sig===signature_(p) && job.sha===p.sha && p.state==='Bereit' && p.title===r[6] && p.format===r[1],'Freigabe prüfen');
    requireOK(Date.parse(job.at)>Date.now()+2*60000,'Zeit verpasst, keine Ersatzplanung.');
    if(r[4]==='Wartet'){
      requireOK(!r[5] && !store.getProperty(p.sha),'Upload gesperrt.');
      recent_(playlist,p.title);
      status.setValue('Upload läuft');SpreadsheetApp.flush();
      store.setProperty(p.sha,'Gesperrt');
      const id=send_(p,folder);
      c.sh.getRange(i,6,1,2).setValues([['Verarbeitung',id]]);
      SpreadsheetApp.flush();return;
    }
    const id=r[5];requireOK(id && id===store.getProperty(p.sha),'ID prüfen');
    const video=video_(id),s=video.status;
    requireOK(s.privacyStatus==='private' && !s.publishAt && video.snippet.title===p.title,'Status in Studio prüfen');
    if(s.uploadStatus==='uploaded')return;
    requireOK(s.uploadStatus==='processed','YouTube hat das Video nicht verarbeitet.');
    if(p.format==='Lang'){
      const f=private_(uniq_(folder.getFilesByName(p.name+'.jpg')));
      const md=JSON.parse(fetch_(api+'drive/v3/files/'+f.getId()+'?fields=sha256Checksum',{},[200]).getContentText());
      requireOK(md.sha256Checksum===p.jpg && f.getSize()<2*1024*1024,'Cover prüfen');
      YouTube.Thumbnails.set(id,f.getBlob().setContentType('image/jpeg'));
    }
    guard_();status.setValue('Termin wird geprüft');SpreadsheetApp.flush();
    YouTube.Videos.update({id,status:{privacyStatus:'private',publishAt:job.at,selfDeclaredMadeForKids:false,containsSyntheticMedia:true}},'status');
    const check=video_(id).status;
    requireOK(check.privacyStatus==='private' && Date.parse(check.publishAt)===Date.parse(job.at),'Termin von YouTube nicht bestätigt');
    status.setValue('Geplant');c.sh.getRange(i,4).setValue('YouTube');
  }catch(e){status.setValue('Prüfen · '+String(e.message).replace(/https?:\S+/g,'').slice(0,115));c.sh.getRange(i,4).setValue('Gesperrt')}
}
function tick(){
  if(PROP().getProperty('running')!=='yes')return;
  locked_(()=>{
    const c=ctx_(),p=PROP();
    if(Date.now()-Number(p.getProperty('sync')||0)>900000){sync_(c,true);p.setProperty('sync',String(Date.now()))}
    const rows=rows_(c.sh);
    for(let i=0;i<rows.length;i++){
      const row=rows[i];
      if(row[2]!=='YouTube' || row[4]!=='Geplant' || +new Date(row[3])>Date.now())continue;
      try{
        const published=video_(row[5]);
        c.sh.getRange(i+6,6).setValue(published.status.privacyStatus==='public'?'Öffentlich':'Termin prüfen');
      }catch(e){c.sh.getRange(i+6,6).setValue('Kanal prüfen')}
    }
    const active=rows.map((r,j)=>({r,i:j+6})).filter(x=>x.r[2]==='Aktiv' && ['Wartet','Verarbeitung'].includes(x.r[4]));
    if(!active.length)return;
    const playlist=guard_();
    active.sort((a,b)=>+new Date(a.r[3])-+new Date(b.r[3]));
    for(const {i,r} of active){
      process_(c,i,r,playlist);
      if(r[4]==='Wartet')break;
    }
  });
}
