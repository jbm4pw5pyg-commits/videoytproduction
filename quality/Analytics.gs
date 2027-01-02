// Eigenständiges Apps Script. Dienste YouTube v3 und YouTubeAnalytics v2.
function einrichten(){
  auswerten();
  if(!ScriptApp.getProjectTriggers().some(t=>t.getHandlerFunction()==='auswerten'))
    ScriptApp.newTrigger('auswerten').timeBased().everyHours(6).create();
}
function auswerten(){
  const target='UCEKnVkDV004YZQVyJYyV5og';
  const ch=(YouTube.Channels.list('contentDetails',{mine:true}).items||[]).find(x=>x.id===target);
  if(!ch)throw Error('Bitte das Konto des Kanals Alexkleinhold auswählen.');
  const book=SpreadsheetApp.openById('1zVzJQuTS0zVO6PJ6mLoCZ79ndGBLpAkpzADfUSWaVQs');
  const sheet=n=>book.getSheetByName(n)||book.insertSheet(n);
  const now=new Date(), stamp=now.toISOString(), day=d=>Utilities.formatDate(d,'America/Los_Angeles','yyyy-MM-dd');
  const ids=new Set(), videos=[];
  let token;
  do{
    const opt={playlistId:ch.contentDetails.relatedPlaylists.uploads,maxResults:50};
    if(token)opt.pageToken=token;
    const page=YouTube.PlaylistItems.list('contentDetails',opt);
    const group=(page.items||[]).map(x=>x.contentDetails.videoId).filter(Boolean);
    if(group.length)for(const v of YouTube.Videos.list('snippet,contentDetails,status,statistics',{id:group.join(',')}).items||[]){
      if(v.snippet.channelId===target && v.status.privacyStatus==='public' && !ids.has(v.id)){
        ids.add(v.id); videos.push(v);
      }
    }
    token=page.nextPageToken;
  }while(token);
  if(!videos.length)throw Error('Keine öffentlichen Videos gefunden.');
  const log=sheet('Messpunkte'), index=sheet('Kanalwerte');
  const header=['ID','Titel','Veröffentlicht UTC','Dauer','Stand UTC','Alter h','Aufrufe gesamt','Likes gesamt','Analytics bis PT','Ø Sekunden','Ø Prozent','Kurve je 1%','Status'];
  if(!log.getLastRow())log.appendRow(['ID','Ziel h','Alter h','Stand UTC','Aufrufe','Likes']);
  const known=new Set(log.getDataRange().getValues().map(r=>r[0]+'|'+r[1]));
  const rows=[],samples=[];
  const safe=x=>/^[=+@-]/.test(String(x))?"'"+x:x;
  const start=day(new Date(Math.min(...videos.map(v=>Date.parse(v.snippet.publishedAt)))));
  const end=day(now);
  const query=(metrics,dimensions,options)=>YouTubeAnalytics.Reports.query(Object.assign({
    ids:'channel==MINE',startDate:start,endDate:end,metrics,dimensions
  },options)).rows||[];
  const byId=new Map();
  for(let n=1;;n+=200){
    const data=query('views,averageViewDuration,averageViewPercentage','video',{startIndex:n,maxResults:200,sort:'-views'});
    data.forEach(r=>byId.set(r[0],r));
    if(data.length<200)break;
  }
  const old=new Map(index.getDataRange().getValues().slice(1).map(r=>[r[0],r]));
  let budget=24;
  const ordered=videos.slice().sort((a,b)=>String(old.get(a.id)?.[13]||'').localeCompare(String(old.get(b.id)?.[13]||'')));
  for(const v of ordered){
    const id=v.id, s=v.snippet, age=Math.round((now-Date.parse(s.publishedAt))/36000)/100;
    const views=v.statistics.viewCount??'',likes=v.statistics.likeCount??'';
    for(const h of [24,72])if(age>=h && age<h+7 && !known.has(id+'|'+h))
      samples.push([safe(id),h,age,stamp,views,likes]);
    const stats=byId.get(id), prev=old.get(id);
    let curve=prev?.[11]||'',checked=prev?.[13]||'',status='voriger Stand';
    if(age>=24 && budget>0){
      budget--;checked=stamp;
      try{
        const points=query('audienceWatchRatio','elapsedVideoTimeRatio',{filters:'video=='+id});
        curve=points.length?JSON.stringify(points):'';
        status=points.length?'OK':'Kurve fehlt';
      }catch(e){status='Kurvenabruf fehlgeschlagen';console.warn(String(e));}
    }
    rows.push([safe(id),safe(s.title),s.publishedAt,v.contentDetails.duration,stamp,age,views,likes,end,stats?.[2]??'',stats?.[3]??'',curve,stats?status:'Ø fehlt / '+status,checked]);
  }
  if(samples.length)log.getRange(log.getLastRow()+1,1,samples.length,6).setValues(samples);
  const previous=index.getLastRow();
  index.getRange(1,1,rows.length+1,14).setValues([header.concat('Kurvenabruf UTC'),...rows]);
  if(previous>rows.length+1)index.getRange(rows.length+2,1,previous-rows.length-1,14).clearContent();
  index.setFrozenRows(1);
}
