'use strict';
const $=id=>document.getElementById(id);
const draw={
  mic:'M9 5a3 3 0 1 1 6 0v7a3 3 0 0 1-6 0ZM5 11v1a7 7 0 0 0 14 0v-1M12 19v3M9 22h6',
  folder:'M3 19V5q0-1 1-1h5l3 3h8q1 0 1 1v11q0 1-1 1H4q-1 0-1-1ZM3 10h18',
  help:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M9 9a3 3 0 1 1 4.7 2.5Q12 12 12 14M12 17v.1',
  plus:'M5 12h14M12 5v14', text:'M4 20V4h11l5 5v11H4ZM14 4v6h6M8 13h8M8 16h6',
  up:'M12 15V3m-5 5 5-5 5 5M4 15v5h16v-5', down:'M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5',
  wave:'M2 9v6M6 4v16M10 7v10M14 2v20M18 7v10M22 10v4',check:'m4 12 5 5L20 6',
  sliders:'M3 7h3m5 0h10M3 17h10m5 0h3M11 7a2.5 2.5 0 1 1-5 0 2.5 2.5 0 1 1 5 0M18 17a2.5 2.5 0 1 1-5 0 2.5 2.5 0 1 1 5 0',chev:'m9 6 6 6-6 6',
  play:'M7 4.5q0-1 1-.5l11 7q1 1 0 2L8 20q-1 .5-1-.5Z',stop:'M7 5h3v14H7zM14 5h3v14h-3z',
  reset:'M4 11a8 8 0 1 1 2 7M4 5v6h6',volume:'M3 9h4l5-4v14l-5-4H3ZM16 9q3 3 0 6M19 6q6 6 0 12',
  silent:'M3 9h4l5-4v14l-5-4H3ZM16 9l5 6m-5 0 5-6',x:'M5 5l14 14m0-14L5 19',
  bin:'M4 6h16M9 6V3h6v3m-9 0 1 15h10l1-15M10 10v7m4-7v7',
  clock:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M12 6v6l4 2'
};
function icon(k){return '<svg viewBox="0 0 24 24" fill="'+(['play','stop'].includes(k)?'currentColor':'none')+'" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="'+draw[k]+'"/></svg>'}
document.querySelectorAll('i[data-i]').forEach(i=>i.innerHTML=icon(i.dataset.i));
const script=$('script'),title=$('title'),audio=$('audio'),speed=$('speed'),pause=$('pause'),dlg=$('modal'),body=$('body');
let state={voices:{},jobs:[]},voice='atlas',active=null,now=null,source='',peaks=[],timer,toast,waiting=false,library=false;
const palette={atlas:['#2d1929','#af3d44','#ffaf7d'],miles:['#121d37','#3445cf','#65e8ff'],finn:['#102529','#066b67','#b6fa9b'],jude:['#25183f','#913eaa','#f9a4ff'],ivy:['#42132d','#c23460','#ffcdc4'],flora:['#2d220f','#b35e25','#ffe380']};
const example={title:'Alcatraz · Der Ausbruch',voice:'atlas',speed:1.04,pause:.4,text:"An Alcatraz guard reached through the bars and nudged a sleeping prisoner. The man's head rolled off the bed. When it hit the floor, the nose broke.\n\nIt was the morning of June twelfth, nineteen sixty-two.\n\nFour men had worked on this escape. Three were gone. And the fourth was still inside."};
const clock=n=>Math.floor((n||0)/60)+':'+String(Math.floor((n||0)%60)).padStart(2,'0');
const fmt=x=>Number(x).toFixed(2).replace('.',',');
function tip(msg){clearTimeout(toast);$('note').hidden=false;$('note').textContent=msg;toast=setTimeout(()=>$('note').hidden=true,5000)}
async function api(url,data){
 const r=await fetch(url,data?{method:'POST',headers:{'Content-Type':'application/json','X-Tonspur':'1'},body:JSON.stringify(data)}:{});
 if(!r.ok){const err=await r.json().catch(()=>({})); throw Error(err.error||'Anfrage fehlgeschlagen.');}
 return r.json();
}
function element(tag,cls='',text=''){const e=document.createElement(tag);e.className=cls;e.textContent=text;return e}
function btn(cls,ic,txt,fn){const b=element('button',cls);b.innerHTML=icon(ic);b.title=txt;b.setAttribute('aria-label',txt);if(!['ico','round'].includes(cls))b.append(txt);b.onclick=fn;return b}
function modal(title){$('dialogTitle').textContent=title;body.replaceChildren();if(!dlg.open)dlg.showModal()}
$('close').onclick=()=>dlg.close();
dlg.onclick=e=>{if(e.target===dlg&&!(e.clientX>=dlg.getBoundingClientRect().left&&e.clientX<=dlg.getBoundingClientRect().right&&e.clientY>=dlg.getBoundingClientRect().top&&e.clientY<=dlg.getBoundingClientRect().bottom))dlg.close()};
function confirmAction(message,action,done){modal(message);const p=element('p','',action);const row=element('div','row');row.append(btn('outline','x','Abbrechen',()=>dlg.close()),btn('outline','check','Bestätigen',()=>{dlg.close();done()}));body.append(p,row)}
function sketch(canvas){
 let w=canvas.clientWidth,h=canvas.clientHeight;if(!w||!h)return;
 const scale=Math.min(2,window.devicePixelRatio||1);canvas.width=w*scale;canvas.height=h*scale;
 const c=canvas.getContext('2d');c.scale(scale,scale);return [c,w,h];
}
function portrait(){
 const box=sketch($('art'));if(!box)return;
 const [c,w,h]=box,colors=palette[voice];
 let base=c.createLinearGradient(0,h,w,0);
 base.addColorStop(0,colors[0]);base.addColorStop(.52,colors[1]);base.addColorStop(1,colors[0]);
 c.fillStyle=base;c.fillRect(0,0,w,h);
 const fog=c.createRadialGradient(.75*w,.26*h,1,.75*w,.26*h,.61*w);
 fog.addColorStop(0,colors[2]+'91');fog.addColorStop(.44,colors[1]+'97');fog.addColorStop(1,colors[0]+'04');
 c.fillStyle=fog;c.fillRect(0,0,w,h);
 c.globalCompositeOperation='screen';
 for(let i=0;i<111;i++){
   const k=i/110;c.beginPath();c.lineWidth=.72;
   c.strokeStyle=colors[2]+(i%4===0?'94':'55');
   for(let j=0;j<=310;j++){
     let x=j/310, phase=5.1*x-1.6*k+.05*Math.sin(5*x);
     let y=.48+.31*k+.24*Math.sin(phase)+(.25+.21*k)*Math.sin(8*x+1.6+.7*k)+.16*Math.sin(12*x-2*k)-.1*x;
     c.lineTo(x*w,y*h);
   }
   c.stroke();
 }
 c.globalCompositeOperation='source-over';
 let shade=c.createLinearGradient(0,h,w*.68,0);shade.addColorStop(0,colors[0]);shade.addColorStop(.42,colors[0]+'bd');shade.addColorStop(1,'#0000');
 c.fillStyle=shade;c.fillRect(0,0,w,h);
}
function wave(){
 const box=sketch($('waveform'));if(!box)return;
 const [c,w,h]=box,ratio=audio.currentTime/(audio.duration||1);
 $('waveform').setAttribute('aria-valuenow',Math.round(ratio*100));
 const N=Math.floor(w/4);for(let i=0;i<N;i++){
   const at=Math.floor(i*peaks.length/N),end=Math.ceil((i+1)*peaks.length/N);
   let level=peaks.length?Math.max(...peaks.slice(at,end)):0;
   let size=Math.max(2,Math.min(h-2,h*.94*level));
   c.fillStyle=i/N<ratio?'#ff8b67':'#8c8d99';
   c.beginPath();c.roundRect(i*4,(h-size)/2,2.4,size,2);c.fill();
 }
}
async function loadAudio(path,name,sub,job,autoplay){
 if(source===path&&autoplay){toggle();return}
 audio.pause();source=path;now=job;
 $('trackname').textContent=name;$('tracksub').textContent=sub;$('pos').textContent='0:00';$('full').textContent='0:00';
 audio.src=path;peaks=[];wave();
 if(autoplay)audio.play().catch(()=>tip('Zum Anhören bitte ▶ drücken.'));
 try{
   const a=await (await fetch(path)).arrayBuffer();
   if(source!==path)return;
   const ctx=new OfflineAudioContext(1,1,16000),data=await ctx.decodeAudioData(a);
   if(source!==path)return;
   const f=data.getChannelData(0),step=Math.max(1,Math.floor(f.length/1450)),result=[];
   for(let k=0;k<f.length;k+=step){
     let sum=0;for(let i=k;i<Math.min(k+step,f.length);i+=4)sum+=f[i]**2;
     result.push(Math.pow(sum*4/step,.28));
   }
   const max=Math.max(.001,...result);peaks=result.map(x=>x/max);wave();
 }catch(e){if(source===path)wave()}
}
function toggle(){if(audio.paused)audio.play().catch(()=>tip('Audio ist noch nicht verfügbar.'));else audio.pause()}
function preview(v,play=true){loadAudio('/sample/'+v+'.wav','Stimmprobe',state.voices[v][0]+' · EN '+state.voices[v][1],null,play)}
function playJob(j,play=true){loadAudio('/play/'+j.id+'.mp3',j.title,state.voices[j.voice][0]+' · '+fmt(j.speed)+'×',j,play)}
function syncPlay(){
 const playing=!audio.paused;
 $('play').innerHTML=icon(playing?'stop':'play');$('play').setAttribute('aria-label',playing?'Pause':'Abspielen');
 $('sample').innerHTML=icon(playing&&source==='/sample/'+voice+'.wav'?'stop':'play');
 document.querySelectorAll('[data-preview]').forEach(b=>b.innerHTML=icon(playing&&source==='/sample/'+b.dataset.preview+'.wav'?'stop':'play'));
}
audio.onpause=audio.onplay=syncPlay;
audio.onloadedmetadata=()=>{$('full').textContent=clock(audio.duration);wave()};
audio.ontimeupdate=()=>{$('pos').textContent=clock(audio.currentTime);wave()};
$('play').onclick=toggle;$('sample').onclick=()=>preview(voice);
$('mute').onclick=()=>{audio.muted=!audio.muted;$('mute').innerHTML=icon(audio.muted?'silent':'volume')};
$('waveform').onpointerdown=e=>{if(audio.duration)audio.currentTime=audio.duration*e.offsetX/e.target.clientWidth};
$('waveform').onkeydown=e=>{if(['ArrowLeft','ArrowRight'].includes(e.key))audio.currentTime=Math.max(0,audio.currentTime+(e.key==='ArrowRight'?5:-5))};
function downloads(j){
 modal('Exportieren');
 const list=j?[['wav','WAV · 24 kHz'],['mp3','MP3 · 128 kbit/s'],['srt','Untertitel · SRT'],['txt','Skript · TXT']]:[['wav','Stimmprobe · WAV']];
 for(const [ext,txt] of list){
  const a=element('a','action',txt);a.href=j?'/file/'+j.id+'.'+ext:source;a.download=j?j.title+'.'+ext:'Stimmprobe-'+source.split('/').pop();a.innerHTML+=icon('down');body.append(a)
 }
}
$('export').onclick=()=>downloads(now);
function readForm(){return {text:script.value,title:title.value,voice,speed:+speed.value,pause:+pause.value}}
function stats(save=true){
 const d=readForm(),len=d.text.trim().split(/\s+/).filter(Boolean).length;
 $('count').textContent=len.toLocaleString('de-DE')+' Wörter · '+d.text.length.toLocaleString('de-DE')+' Zeichen';
 $('eta').innerHTML=icon('clock')+'ca. '+clock(Math.round(len*60/164/d.speed+Math.max(0,d.text.split(/\n+/).length-1)*d.pause));
 $('generate').disabled=!len||!!active||waiting;
 for(const r of [speed,pause])r.style.setProperty('--fill',100*(r.value-r.min)/(r.max-r.min)+'%');
 $('speedOut').textContent=fmt(d.speed)+'×';$('pauseOut').textContent=fmt(d.pause)+' s';
 if(save){try{localStorage.setItem('tonspur.draft',JSON.stringify(d));$('save').textContent='Entwurf gespeichert'}catch{$('save').textContent='Nur für diese Sitzung'}}
}
function setVoice(v){voice=v;const [name,lang,desc]=state.voices[voice];$('name').textContent=name;$('country').textContent='EN · '+lang;$('tone').textContent=desc;portrait();syncPlay();stats()}
function fill(d){title.value=d.title;script.value=d.text;speed.value=d.speed;pause.value=d.pause;setVoice(state.voices[d.voice]?d.voice:'atlas');preview(voice,false)}
$('pick').onclick=()=>{
 modal('Stimme auswählen');
 for(const [v,[name,lang,desc]] of Object.entries(state.voices)){
  const r=element('div','vrow'+(v===voice?' chosen':''));
  const b=element('button');const dot=element('span','swatch');dot.style.background='linear-gradient(40deg,'+palette[v].join(',')+')';
  const n=element('span','vname',name+' · '+lang);n.append(element('small','',desc));
  b.append(dot,n);if(voice===v)b.insertAdjacentHTML('beforeend',icon('check'));
  b.onclick=()=>{setVoice(v);preview(v,false);dlg.close()};
  const listen=btn('ico','play','Stimmprobe '+name,()=>preview(v));listen.dataset.preview=v;
  r.append(b,listen);body.append(r);
 }
 syncPlay();
};
[speed,pause,title,script].forEach(el=>el.oninput=()=>stats());
$('reset').onclick=()=>{speed.value=1;pause.value=.4;stats()};
function replaceDraft(done){if(script.value.trim()&&script.value!==example.text)confirmAction('Entwurf ersetzen?','Der aktuelle Text wird ersetzt. Gespeicherte Aufnahmen bleiben erhalten.',done);else done()}
$('new').onclick=()=>replaceDraft(()=>{fill({title:'',text:'',speed:+speed.value,pause:+pause.value,voice});script.focus()});
$('import').onclick=()=>$('upload').click();
$('upload').onchange=async e=>{
 const file=e.target.files[0];if(!file)return;e.target.value='';
 if(file.size>500000)return tip('Bitte eine kleinere Textdatei wählen.');
 let t=await file.text();
 if(/\.srt$/i.test(file.name))t=t.replace(/\r/g,'').split(/\n\s*\n/).map(x=>x.split('\n').filter(l=>!/^\d+$/.test(l.trim())&&!l.includes('-->')).join(' ')).join('\n');
 if(!t.trim())return tip('Die Datei enthält keinen Text.');
 replaceDraft(()=>fill({...readForm(),text:t.trim(),title:file.name.replace(/\.[^.]*$/,'')}));
};
function tab(show){library=show;$('library').hidden=!show;$('studio').hidden=show;$('archive').classList.toggle('current',show);$('home').classList.toggle('current',!show);if(show)historyView();else portrait();wave()}
$('home').onclick=$('back').onclick=()=>tab(false);$('archive').onclick=()=>tab(true);
function historyView(){
 const area=$('jobs');area.replaceChildren();
 if(!state.jobs.length)area.append(element('div','empty','Deine fertigen Aufnahmen findest du hier.'));
 for(const j of state.jobs){
  const r=element('div','item'),n=element('div','vname',j.title);
  n.append(element('p','',state.voices[j.voice][0]+' · '+new Date(1000*j.created).toLocaleDateString('de-DE')+' · '+(j.status==='ready'?clock(j.duration):j.error||j.progress+' %')));
  if(j.status==='ready')r.append(btn('round','play','Abspielen',()=>playJob(j)));
  r.append(n);
  r.append(btn('outline','text','Bearbeiten',()=>replaceDraft(async()=>{try{fill(await api('/job/'+j.id));tab(false)}catch(e){tip(e.message)}})));
  if(j.status==='ready')r.append(btn('outline','down','Export',()=>downloads(j)));
  if(j.status!=='working')r.append(btn('ico','bin','Löschen',()=>confirmAction('Aufnahme löschen?',j.title+' wird endgültig aus der Mediathek gelöscht.',async()=>{
   try{await api('/api/delete',{id:j.id});if(now?.id===j.id)preview(voice,false);await refresh()}catch(e){tip(e.message)}
  })));
  area.append(r)
 }
}
async function refresh(first=false){
 clearTimeout(timer);
 try{
  state=await api('/api/state');$('mode').textContent=state.cloud?'Kokoro · Cloud':'Kokoro · Lokal';
  if(first){let d=example;try{d=JSON.parse(localStorage.getItem('tonspur.draft'))||example}catch{} fill(d)}
  const busy=state.jobs.find(j=>j.status==='working');
  if(active&&!busy){
   const j=state.jobs.find(x=>x.id===active);
   if(j?.status==='ready'){playJob(j,false);tip('Aufnahme in der Mediathek gespeichert.')}
   else if(j)tip(j.error);
  }
  active=busy?.id||null;
  $('badge').textContent=state.jobs.filter(j=>j.status==='ready').length;
  $('progress').hidden=!busy;
  if(busy){
   $('progresslabel').textContent=busy.cancel?'Aufnahme wird abgebrochen …':'Aufnahme läuft · '+busy.progress+' %';
   $('pct').value=busy.progress;$('cancel').disabled=!!busy.cancel;
  }
  $('generate').querySelector('span').textContent=busy?'Aufnahme läuft …':'Sprache erzeugen';
  if(library)historyView();stats(false);
  if(busy)timer=setTimeout(()=>refresh(),950);
 }catch(e){tip('Verbindung zum Studio wird wiederhergestellt …');timer=setTimeout(()=>refresh(first),3200)}
}
$('generate').onclick=async()=>{
 if(waiting||active)return;waiting=true;stats();
 try{const j=await api('/api/start',readForm());active=j.id;audio.pause();await refresh()}catch(e){tip(e.message)}finally{waiting=false;stats(false)}
};
$('cancel').onclick=async()=>{try{await api('/api/cancel',{id:active});await refresh()}catch(e){tip(e.message)}};
$('help').onclick=()=>{
 modal('Über Tonspur');
 body.innerHTML='<p><strong>Englischen Text einfügen</strong></p><p>Eine neue Zeile setzt eine Absatzpause. Du kannst TXT, Markdown und SRT importieren. Bei SRT werden die Zeiten neu gesetzt.</p><p><strong>Stimme ausprobieren</strong></p><p>Das Dreieck spielt eine kurze Probe ab. „Sprache erzeugen“ liest dein Skript. WAV, MP3, SRT und TXT findest du in der Mediathek. Pro Aufnahme sind bis zu 60.000 Zeichen möglich.</p>';
 body.append(element('p','',state.cloud?'Die Aufnahme läuft auf deinem Cloud-Rechner. Für den Offline-Betrieb nutze den Mac-Download.':'Die Sprachausgabe läuft auf deinem Rechner. Lass das Terminal geöffnet.'));
 body.append(element('p','','Dein Entwurf bleibt in diesem Browser, Aufnahmen im Ordner library. Die Engine verwendet keine ElevenLabs-Credits.'));
};
new ResizeObserver(()=>{portrait();wave()}).observe(document.querySelector('main'));refresh(true);
