// Figma Plugin API. Supply the contents of ../scope.svg as svg in a blank Design file.
async function buildBoards(svg) {
for(const style of ['Regular','Bold'])await figma.loadFontAsync({family:'Inter',style})
const dark='#102536',mint='#64e3c2',white='#ffffff'
function box(p,name,x,y,w,h,c){const f=figma.createFrame();p.appendChild(f);f.name=name;f.resize(w,h);f.x=x;f.y=y;f.fills=[figma.util.solidPaint(c)];return f}
function txt(f,x,y,s,z,c=white,b=false){const t=figma.createText();f.appendChild(t);t.fontName={family:'Inter',style:b?'Bold':'Regular'};t.fontSize=z;t.characters=s;t.name=s.slice(0,40);t.x=x;t.y=y;t.fills=[figma.util.solidPaint(c)];return t}
const out=[]
function sheet(page,name,section,title,rows,foot,x=0){
let f=box(page,name,x,0,1000,580,dark);out.push(f.id)
txt(f,40,28,section,15,mint,true);txt(f,40,68,title,36,white,true)
rows.forEach(([a,b],i)=>{let y=148+i*82;box(f,'Rule',40,y,916,1,'#426074');txt(f,40,y+21,a,18,mint,true);txt(f,272,y+17,b,17)})
txt(f,40,522,foot,16,'#ffba92',true);return f}
let p=figma.currentPage;
if(p.children.length) throw Error('Start on a blank page');
p.name='00   Brief & plan'
let start=sheet(p,'Project brief','00    /    COMPUTER ENGINEERING CAPSTONE','Network behavior & anomaly detection',[
['Audience','An administrator managing a small or medium business network.'],
['Problem','Which device changed its behavior, how unusual is the change,\nand what evidence should the administrator review?'],
['Deliverable','A deployed monitoring platform, reproducible evaluation,\nproject documentation and a complete paper manuscript.'],
['Constraints','3–5 months for all work. Test locally on one computer.\nAccess to an organization is optional.']],'01    Product scope & workflow                 02    Research & evaluation')
sheet(p,'Working plan','00    /    WORKING PLAN     •     PROPOSED','From scope to submission',[
['01    Define','Review the scope and prior work. Check that available data\nsupports the research question.'],
['02    Design','Map user flows, wireframes, architecture and test cases.\nChoose technology after confirming the requirements.'],
['03    Build','Verify a small replay first. Add inventory, monitoring, behavior\nanalysis and review in independently tested steps.'],
['04    Deliver','Deploy, reproduce the experiments and document limitations.\nFinalize the report and paper.']],'Throughout    /    Document changes and draft the paper as evidence accumulates.',1060)
let q=figma.createPage();q.name='01   Scope & workflow';await figma.setCurrentPageAsync(q)
let f=box(q,'Device activity to review decision',0,0,1000,580,dark);out.push(f.id)
let parent=f
for(const line of svg.split('\n')){
if(line.startsWith('<g ')){let [x,y]=[...line.matchAll(/ [xy]="(\d+)"/g)].map(m=>Number(m[1]));parent=box(f,'Step '+line.slice(12,13),x,y,210,164,line.match(/fill="([^"]+)"/)[1]);parent.cornerRadius=14}
if(line.startsWith('</g'))parent=f
if(line.startsWith('<text')){let [,x,y,w,z,c,a]=line.match(/x="(\d+)" y="(\d+)".*weight="(\d+)" font-size="(\d+)" fill="([^"]+)">(.+)<\/text>/);txt(parent,x-parent.x,y-parent.y-z,a.replace(/ +/g,' '),+z,c==='#fff'?white:c,w==='700');if(z==='24')parent.name=a}
if(line.startsWith('<path')){const v=figma.createNodeFromSvg('<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="580">'+line+'</svg>');f.appendChild(v);v.x=0;v.y=0;v.name='Connector';v.locked=true}}
sheet(q,'Acceptance checks','01    /    PROPOSED SCOPE','What must the demo show?',[
['Input & inventory','Replay summaries or use an authorized local source. Show rejects,\nfeed freshness, device roles, labels and last observation.'],
['Monitoring','Filter volume, active devices and destinations by time. Verify totals\nagainst replay data. Flag missing history and stale input.'],
['Review','Inspect expected and observed activity. Open, review and close\nan alert with notes and an outcome. Verify the CSV export.'],
['Deployment','Check responsive layouts and authenticated access. Verify that\nsigned-out users cannot read records.']],'No active scanning, remote device control or multi-tenant operations.',1060)
let r=figma.createPage();r.name='02   Research & evaluation';await figma.setCurrentPageAsync(r)
sheet(r,'Peer comparison','02    /    RESEARCH PROPOSAL     •     OPEN QUESTION','Can peers help reduce false alerts?',[
['Baseline','Estimate expected activity from each device’s past behavior.'],
['Comparison','Add concurrent activity from devices with the same role.\nTest both isolated incidents and group-wide changes.'],
['Data check','Require stable identifiers, roles, overlapping activity and labels.\nSeparate simulated cases from independent evaluation data.'],
['Evaluation','Compare false alerts per 100 monitored device-hours and incident\nrecall on held-out periods. Report missed group incidents separately.']],'Revisit the hypothesis if fewer alerts come at the cost of missed incidents.')
await figma.setCurrentPageAsync(p);figma.viewport.scrollAndZoomIntoView([start]);return {out,pages:[p.id,q.id,r.id]}
}
