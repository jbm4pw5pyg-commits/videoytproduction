const assert=require('node:assert/strict')
const daily=require('../daily.cjs')
const rows=[['Direktannahme aktiv'],[],['Produktion','Format','Modus','Termin in Berlin','Status','YouTube-ID','Titel']]
const input={day:'2027-01-01', now:'2026-12-31T23:15:00Z',rows,posts:[],channel:'test',complete:true}
const states=x=>daily({...input,...x}).plan.map(p=>p.state)
assert.deepEqual(states({}),Array(3).fill('candidate'))
assert.deepEqual(states({complete:false}),Array(3).fill('check'))
assert.deepEqual(states({now:'2027-01-01T08:30:00Z'}),['too late','candidate','candidate'])
const make=(id,t)=>({channelId:'test',via:'network',status:'sent',sentAt:'2027-01-01T'+t+':30Z',assets:[{source:'https://www.youtube.com/shorts/'+id}]})
const posts=[make('abcdefghijk','09:00'),make('abcdefghij2','07:30'),make('abcdefghij3','12:00')]
const confirmed=['2027-01-01 001500/A','Short','YouTube','2027-01-01 10:00','Geplant','abcdefghijk','A']
const data={...input,posts,rows:[...rows,confirmed,['old','Short','Manuell','','Nur Ablage','','B']]}
assert.deepEqual(states(data),['reserved','reserved','daily cap'])
assert.equal(daily(data).shorts.length,3)
assert.equal(daily({...data,posts:[posts[0]]}).shorts.length,1)
assert.deepEqual(states({rows:[...rows,[...confirmed.slice(0,5),'','A']]}),['reserved','check','check'])
assert.deepEqual(states({rows:[...rows,['B','Short','Aktiv','2027-01-01 10:00','Wartet','','B']]}),['reserved','check','check'])
assert.deepEqual(states({posts:[{...posts[0],assets:[]}]}),['reserved','check','check'])
assert.deepEqual(states({posts:[{...posts[0],assets:[],confirmedLong:true}]}),Array(3).fill('candidate'))
assert.deepEqual(states({day:'2027-03-28',now:'2027-03-28T07:31:00Z'}),['too late','candidate','candidate'])
assert.equal(new Set([1,2,3].map(i=>daily({...input,day:'2027-01-0'+i,now:'2027-01-0'+i+'T00:15:00Z'}).plan[0].opening)).size,3)
console.log('Reconciliation OK')
