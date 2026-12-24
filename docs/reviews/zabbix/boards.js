// Run with Node to export SVGs, or as a Figma development plugin.
const boards = []
const ink='#102536', paper='#f1f7f9', mint='#98efcf', orange='#ffba92', muted='#bdd2df', line='#355265'
let b
function rect(x,y,w,h,color,r=0){b.nodes.push({x,y,w,h,color,r})}
function label(x,y,str,size=18,color=paper,bold=false){b.nodes.push({x,y,str,size,color,bold})}
function board(id,title,subtitle){
  b={id,title,nodes:[]}
  boards.push(b)
  label(44,48,'03    /    COMPETITIVE ANALYSIS      +      ZABBIX  8.0',16,mint,true)
  label(1010,48,'0'+boards.length+'   /   04',16,muted,true)
  label(44,110,title,37,paper,true)
  label(44,152,subtitle,20,muted)
  rect(44,585,1032,1,line)
}
function note(title,body){label(44,623,title,16,orange,true);label(44,660,body,19)}
function card(x,y,w,title,rows,c=paper){
  rect(x,y,w,126,c,12)
  label(x+17,y+36,title,21,ink,true)
  rows.forEach((s,i)=>label(x+17,y+73+i*25,s,17,ink))
}
function arrow(x,y){rect(x,y,25,3,mint);for(let i=0;i<7;i++)rect(x+19+i,y-6+i,2,15-2*i,mint)}
board('01-data','How a measurement becomes a problem','Conceptual data path   /   Zabbix server and optional proxy')
card(44,198,219,'Sources',['Agent or SNMP','Pushed values'])
card(305,198,221,'Optional proxy',['Collect and buffer','Forward to server'])
card(568,198,230,'Server',['Process values','Evaluate triggers'],mint)
card(840,198,236,'Problem event',['Action conditions','Notify or escalate'])
for(const x of [271,534,806])arrow(x,259)
rect(153,324,3,44,mint);rect(153,366,452,3,mint);rect(602,324,3,44,mint)
label(173,353,'Direct collection also supported',16,mint)
rect(712,324,3,87,mint)
card(44,411,487,'Web interface and API',['Inspect the latest values and problem history.','Review changes through the web frontend.'])
card(568,411,508,'Database',['Configuration, individual samples and hourly trends','have different roles in an investigation.'])
rect(531,473,37,3,mint)
note('OBSERVATION LIMIT','An interface counter measures volume. Destination rankings need records that identify destinations.')
board('02-review','How an operator reviews an alert','Illustrative workflow   /   One office workstation   /   No measured incident data')
;[['01','Check freshness','Confirm the last sample time before interpreting silence.'],
['02','Inspect the signal','Open the item history and compare it with the rule window.'],
['03','Review the problem','Filter by host and time. Inspect related events and prior updates.'],
['04','Acknowledge','Record who is investigating. Add a note with the evidence.'],
['05','Verify recovery','Check the next values. Manual closure depends on trigger settings.']].forEach(([n,k,s],i)=>{
  let y=218+i*75
  if(i<4)rect(69,y,3,75,line)
  rect(48,y-29,45,45,i===4?orange:mint,22)
  label(60,y,n,16,ink,true);label(116,y+1,k,21,paper,true);label(393,y,s,18,muted)
})
note('CAPSTONE PROPOSAL','Store the review outcome separately from recovery. An acknowledged alert can still require attention.')
board('03-peers','One device, two different contexts','Synthetic example   /   Outbound MB per five minutes   /   Device A usually sends 10 MB')
;[[80,78,82,80],[80,9,10,11]].forEach((a,j)=>{
  let x=44+531*j
  rect(x,190,500,362,'#193549',14)
  label(x+24,229,j?'Isolated change':'Shared change',23,paper,true)
  a.forEach((v,i)=>{
    const xx=x+36+i*114
    rect(xx,444-v*2,76,v*2,i?mint:orange,4)
    label(xx+23,432-v*2,String(v),17,paper,true)
    label(xx+30,472,'ABCD'[i],17,muted)
  })
  rect(x+22,444,456,1,muted)
  label(x+24,524,'A minus median of B, C, D  =  '+(j?'+70 MB':'0 MB'),19,mint,true)
})
note('FAILURE CASE','A group incident can resemble a routine update. Keep the individual signal and test both cases.')
board('04-test','What would count as an improvement?','Proposed experiment   /   Identical device windows and labels for each method')
card(44,194,326,'A    Fixed limit',['One threshold per role','Fit on development data'])
card(397,194,326,'B    History',['Compare a device with its','own previous time windows'])
card(750,194,326,'C    History + peers',['Add current role context','Exclude the target device'],mint)
label(44,375,'TIME ORDER',16,mint,true)
;[[44,410,'Fit on past data',paper],[460,262,'Tune thresholds',muted],[728,348,'Test once on later data',mint]].forEach(([x,w,s,c])=>{rect(x,400,w,56,c,6);label(x+18,434,s,18,ink,true)})
label(44,510,'Primary measure',19,paper,true);label(280,510,'False alerts per 100 verified benign device-hours',19,muted)
label(44,550,'Guardrail',19,paper,true);label(280,550,'Check incident recall separately for isolated and group changes.',19,muted)
note('DATA REQUIREMENT','Stable IDs, known roles, concurrent samples and reliable labels. Keep unknown periods separate.')

function svg(board){
  const body=board.nodes.map(n=>{
    const xy='x="'+n.x+'" y="'+n.y+'" fill="'+n.color+'"'
    if(!n.str)return '<rect '+xy+' width="'+n.w+'" height="'+n.h+'" rx="'+n.r+'"/>'
    return '<text '+xy+' font-family="Arial" font-size="'+n.size+'" font-weight="'+(n.bold?700:400)+'">'+n.str.replace(/&/g,'&amp;').replace(/</g,'&lt;')+'</text>'
  })
  return ['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="700">','<rect width="1120" height="700" fill="'+ink+'"/>',...body,'</svg>'].join('\n')+'\n'
}

async function publish(){
  const pages=figma.root.children
  const research=pages.find(p=>p.name==='02   Research & evaluation')
  let page=pages.find(p=>p.name==='03   Competitive analysis')
  if(!page && research){
    await figma.setCurrentPageAsync(research)
    if(research.children.some(n=>n.name==='Zabbix / 01-data'))throw Error('Zabbix boards already exist.')
    try{page=figma.createPage();page.name='03   Competitive analysis'}catch(e){page=research}
  }
  if(!page)throw Error('Open the capstone file first.')
  await figma.setCurrentPageAsync(page)
  if(page.children.some(n=>n.name==='Zabbix / 01-data'))throw Error('Zabbix boards already exist.')
  for(const style of ['Regular','Bold'])await figma.loadFontAsync({family:'Inter',style})
  const start=Math.max(0,...page.children.map(n=>n.y+n.height+100))
  const frames=[]
  for(const [i,board] of boards.entries()){
    const f=figma.createFrame()
    f.name='Zabbix / '+board.id
    f.resize(1120,700)
    f.x=i%2*1200
    f.y=start+Math.floor(i/2)*780
    f.fills=[figma.util.solidPaint(ink)]
    frames.push(f)
    for(const n of board.nodes){
      const o=n.str?figma.createText():figma.createRectangle()
      f.appendChild(o)
      if(n.str){
        o.fontName={family:'Inter',style:n.bold?'Bold':'Regular'}
        o.fontSize=n.size
        o.characters=n.str
      }else{o.resize(n.w,n.h);o.cornerRadius=n.r}
      o.x=n.x
      o.y=n.str?n.y-n.size:n.y
      o.fills=[figma.util.solidPaint(n.color)]
    }
  }
  figma.viewport.scrollAndZoomIntoView(frames)
  return frames.map(f=>f.id)
}
if(typeof figma==='undefined'){
  const fs=require('node:fs')
  for(const b of boards)fs.writeFileSync(__dirname+'/'+b.id+'.svg',svg(b))
}else{
  publish().then(()=>figma.closePlugin()).catch(e=>figma.closePlugin(e.message))
}
