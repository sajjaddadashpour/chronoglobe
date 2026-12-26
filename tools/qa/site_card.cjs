// Runs the globe's own siteCard() on the real data, without a browser or 3D, and reads the words.
// It fails when the card and the /site/<name>/ page would tell a reader different things.
//     node tools/qa/site_card.cjs
const fs=require('fs');process.chdir(require('path').join(__dirname,'..','..'));const h=fs.readFileSync('public/index.html','utf8');
const grab=n=>{const i=h.search(new RegExp('^(async )?function '+n+'\\(','m'));let d=0,j=h.indexOf('{',h.indexOf(')',i));for(let k=j;;k++){if(h[k]==='{')d++;if(h[k]==='}'&&--d===0)return h.slice(i,k+1)}};
const line=n=>h.split('\n').find(l=>l.includes(n));
let out='';const el={style:{display:'block'},set innerHTML(v){out=v}};
const S=JSON.parse(fs.readFileSync('public/data/sites.json'));
const src=`let curCard,siteYear;const document={getElementById:()=>el};const esc=x=>String(x??'');const lab=()=>'',labWhy=()=>'',siteLab=()=>null;const fmt=y=>y<0?-y+' BC':''+y;const yr=fmt;
let PERIODS=${JSON.stringify(JSON.parse(fs.readFileSync('public/data/site_periods.json')).sites)};
${line('const PWORD=')}
${grab('sitePeriod')}
${grab('periodsHTML')}
let P3D=${JSON.stringify(JSON.parse(fs.readFileSync('public/places/index.json')).places)};
${grab('enter3d')}
${grab('siteCard')}
return (t,y)=>{siteYear=y;siteCard(S.find(s=>s.title===t),{extract:''});return el}`;
const f=new Function('el','S','fs',src)(el,S,fs);
const words=(t,y)=>{f(t,y);return out.replace(/<[^>]+>/g,' ').replace(/\s+/g,' ')};
const WANT=[
 ['Tepe Sialk',-1800,'nobody lived here, as far as the sources say'],['Tepe Sialk',-2700,'sources disagree about this year'],
 ['Tepe Sialk',-700,'!as far as'],['Skara Brae',-1800,'We have not looked for breaks'],['Skara Brae',-1800,'We have not checked who lived here later'],
 ['Jericho',2026,'People still live here'],['Godin Tepe',-600,'People did live here later'],['Çatalhöyük',-1800,'West Mound from about 6000'],
 ['Head-Smashed-In Buffalo Jump',-1500,'nobody hunted here'],['Shahr-e Sukhteh',-2050,'Debated dates']];
let bad=0;
for(const [t,y,w] of WANT){const no=w[0]==='!',has=words(t,y).includes(no?w.slice(1):w);if(has===no){bad++;console.log('FAIL',t,y,'should'+(no?' not':'')+' say:',w)}}
const P=JSON.parse(fs.readFileSync('public/data/site_periods.json')).sites;
for(const s of S)for(const p of (s.qid==='Q1025825'?[]:(P[s.qid]||{}).periods||[]))if(!words(s.title,s.start).includes(p.text)){bad++;console.log('FAIL',s.title,'the card leaves out:',p.text)}
console.log(`site cards: ${WANT.length} sentences and ${S.length} cards read, ${bad} wrong`);process.exit(bad?1:0);
