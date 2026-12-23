{
const D=JSON.parse(document.getElementById('data').textContent),$=i=>document.getElementById(i),esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[c]);
const pc=v=>v>=10?Math.round(v)+'%':v>=.1?v.toFixed(1)+'%':v==0?'0%':'<0.1%',xx=x=>x>=200?'200×+':(x<10?Math.round(x*10)/10:Math.round(x))+'×',chip=(n,a,b)=>`<span>${esc(n)}<small>${a} · ${b}</small></span>`;
const hero=['the room goes still','if the world gets loud','like it knows my name','your jacket on the chair','your boots by the door','every scar became a lesson','coffee in a paper cup'];
$('top').innerHTML='<div><i>Line</i><i>Suno</i><i>Human</i></div>'+hero.map(l=>D.hero.find(x=>x.l==l)).map(x=>`<div><b>“${x.l}”</b><b>${x.s26}</b><b>${x.hum}</b></div>`).join('')+'<p>Suno accounts that posted it in 2026, and human songs that contain it</p>';
const ap=s=>s.replace(/^i /,'I ').replace(/dont/,'don’t');$('hl').innerHTML='<tr><th>Line</th><th>Suno 2024</th><th>Suno 2026</th><th>Human</th></tr>'+D.hero.map(x=>`<tr><td>${ap(x.l)}</td><td>${x.s24}</td><td>${x.s26}</td><td>${x.hum}</td></tr>`).join('');
const cl={o:'o',h:'h',r:''},bars=(id,l,ks,mx)=>{const m=mx||Math.max(...l.flatMap(x=>x.slice(2)));$(id).innerHTML=l.map(([n,e,...v])=>`<div class="bar"><div><h3>${n}</h3>${e?`<small>${e}</small>`:''}</div><div class="t">${v.map((y,i)=>`<u class="${cl[ks[i]]}" style="width:${y/m*100}%"></u><span>${pc(y)}</span>`).join('')}</div></div>`).join('')};
const wd=(a)=>a.map(w=>[w[0],'',...D.track[w[1]||w[0]]]);
bars('w1',wd([['shadow'],['whisper'],['echo'],['dance'],['secret'],['endless'],['laughter'],['chaos']]),'orh',30);bars('w2',wd([['name'],['whole'],['room'],['quiet'],['scar'],['kept'],['boots','boot'],['folded, folding','fold']]),'orh',30);
bars('pf',D.pf,'r');[...$('pf').querySelectorAll('.bar')].at(-1).querySelector('u').className='h';
bars('tl2',D.titles,'r');$('tl2').querySelectorAll('.t span').forEach((s,i)=>s.textContent='1 in '+Math.round(100/D.titles[i][2]).toLocaleString('en'));[...$('tl2').querySelectorAll('.bar')].at(-1).querySelector('u').className='h';
bars('tn',D.turns,'orh');
bars('tl',[
['With every X / in every X','“Finding joy in every place”',19.16,1.11],
['Things collide, ignite, align, intertwine, unite','“In a world where dreams collide”',18.53,1.16],
['Two words + “in” + two words','“Justice burns in hollow sight”',12.8,.378],
['The song opens with “In…”','“In the dark where shadows creep”',12.68,1.06],
['Every X a Y','“Every step a story told”',11.13,.236],
['In the X we Y','“In the dark we find our light”',9.23,.575],
['From X to Y','A sweep across two extremes',7.58,1.56],
['Through the X and the Y','“Through the highs and through the lows”',6.96,.635],
['The night’s embrace, the city’s glow','A place or time gets a body or a mood',6.29,.232],
['We rise, shine, soar, stand tall','The chorus as a pep talk',6.07,.532],
['Where X meets, collides, dwells, blooms','“Where beauty meets the vast”',6.05,.498],
['Shadows, stars or flames dance','“Shadows dance”',4.44,.073],
['Hearts on fire, souls ablaze','“Hearts on fire”',2.88,.197]],'rh');
bars('sl',[
['Every section is exactly four lines','',76.9,2.8],['Lines that rhyme exactly with a neighbour','',73.1,21.3],['Four-line sections rhymed AABB','',45.3,4],
['Lines containing I or you','',19,52.3],['Songs with an “oh”, “yeah” or “la”','',19.6,33.7],['Songs with a question mark','',5.4,29.2],['Songs that repeat a line back to back','',2.1,30.8],['Songs that swear','',1.9,15.5]],'rh');
$('rl').innerHTML=D.rhymes.slice(0,60).map(x=>chip(x.p,pc(x.ai),xx(x.x))).join('');
$('ml').innerHTML=D.miss.filter(x=>!/^(bitch|fuck|fucking|shit)$/.test(x.w)).slice(0,40).map(x=>chip(({ive:"I've",id:"I'd",youve:"you've",ill:"I'll",im:"I'm",didnt:"didn't",cause:"'cause"})[x.w]||x.w,pc(x.h),pc(x.a))).join('');
$('lk').textContent=D.leak;
/* timeline */
const Q=D.time;$('tt').innerHTML='<tr><th>Quarter</th><th>All clichés</th><th>2024 only</th><th>Songs</th><th>LRCLIB</th></tr>'+Q.map(r=>`<tr><td>${r.q}</td><td>${r.red==null?'–':pc(r.red)}</td><td>${r.old==null?'–':pc(r.old)}</td><td>${r.n?r.n.toLocaleString('en'):'–'}</td><td>${r.h==null?'–':pc(r.h)}</td></tr>`).join('');
const line=(id,rows,ser,max,step,fmt,mark)=>{const box=$(id);box.innerHTML='<svg aria-hidden="true"></svg><div class="tip"></div>';const s=box.firstChild,t=box.lastChild;let g;
const draw=()=>{const w=s.clientWidth,h=s.clientHeight,L=44,R=14,T=16,B=30,X=i=>L+(w-L-R)*i/(rows.length-1),Y=v=>T+(h-T-B)*(1-v/max);g={X,w,L,R};let o='';
for(let v=0;v<=max*.97;v+=step)o+=`<line x1="${L}" x2="${w-R}" y1="${Y(v)}" y2="${Y(v)}" stroke="var(--line)"/><text x="0" y="${Y(v)+4}" font-size="13" fill="var(--mute)">${fmt(v,1)}</text>`;
rows.forEach((r,i)=>{if(r.q.endsWith('Q1')&&(w>600||rows.length<16||r.q[3]%2==0))o+=`<text x="${X(i)}" y="${h-6}" font-size="13" text-anchor="${i?'middle':'start'}" fill="var(--mute)">${r.q.slice(0,4)}</text>`});
const used=[];if(mark){const x=X(rows.findIndex(r=>r.q==mark[0])+mark[1]);o+=`<line x1="${x}" x2="${x}" y1="${T}" y2="${h-B}" stroke="var(--ink)" stroke-dasharray="3 4"/><text x="${x-8}" y="${T+10}" font-size="13" text-anchor="end" fill="var(--ink)">${mark[2]}</text>`}
for(const[k,c]of ser){const p=rows.map((r,i)=>r[k]==null?null:[X(i),Y(r[k])]).filter(Boolean),e=p.at(-1),lv=rows.findLast(r=>r[k]!=null)[k];let ly=e[1]-12;if(used.some(u=>Math.abs(u-ly)<15))ly=e[1]+20;used.push(ly);o+=`<path d="M${p.map(a=>a.join()).join('L')}" fill="none" stroke="${c}" stroke-width="2.5" stroke-linejoin="round"/><circle cx="${e[0]}" cy="${e[1]}" r="5" fill="${c}" stroke="var(--bg)" stroke-width="2"/><text x="${w-R}" y="${ly}" text-anchor="end" font-size="14" font-weight="600" fill="var(--ink)">${fmt(lv)}</text>`}
s.innerHTML=o+`<line class="cx" y1="${T}" y2="${h-B}" stroke="var(--mute)" visibility="hidden"/>`};new ResizeObserver(draw).observe(s);
box.onpointermove=e=>{if(!g)return;const x=e.clientX-s.getBoundingClientRect().left,i=Math.max(0,Math.min(rows.length-1,Math.round((x-g.L)/((g.w-g.L-g.R)/(rows.length-1))))),r=rows[i],c=s.querySelector('.cx');c.setAttribute('x1',g.X(i));c.setAttribute('x2',g.X(i));c.setAttribute('visibility','visible');t.style.display='block';t.innerHTML=`<b>${r.q}</b>`+ser.map(([k,,n])=>`<br>${n}: ${r[k]==null?'–':fmt(r[k])}`).join('');t.style.top='8px';t.style.left=Math.max(0,Math.min(g.w-t.offsetWidth,g.X(i)+(g.X(i)>g.w/2?-t.offsetWidth-10:10)))+'px'};
box.onpointerleave=()=>{t.style.display='none';s.querySelector('.cx')?.setAttribute('visibility','hidden')}};
const pct=(v,ax)=>ax?v+'%':pc(v),num=v=>Math.round(v).toLocaleString('en');
line('tc',Q,[['red','var(--red)','All clichés'],['old','var(--old)','2024 clichés'],['h','var(--hum)','LRCLIB']],70,20,pct);
line('fc',D.flood,[['v','var(--red)','Per 100,000 releases']],950,200,num,['2022 Q4',.67,'ChatGPT launches']);
line('rc',D.size,[['s','var(--red)','Under 1,000'],['m','var(--old)','1,000 to 100,000'],['l','var(--hum)','Over 100,000']],D.sizemax,5,pct);
$('fl').textContent=D.floodtxt;$('ft').innerHTML='<tr><th>Quarter</th><th>Per 100,000</th><th>Matching releases</th><th>Labels</th><th>All releases</th></tr>'+D.flood.map(r=>`<tr><td>${r.q}</td><td>${num(r.v)}</td><td>${num(r.al)}</td><td>${num(r.lb)}</td><td>${num(r.n)}</td></tr>`).join('');
{const Z=Object.fromEntries(D.size.map(r=>[r.q,r])),f=v=>v==null?'–':pc(v);$('rt').innerHTML='<tr><th>Released</th><th>All songs</th><th>Under 1,000</th><th>1,000 to 100,000</th><th>Over 100,000</th><th>Songs</th></tr>'+D.rel.map(r=>{const z=Z[r.q]||{};return`<tr><td>${r.q}</td><td>${pc(r.a)}</td><td>${f(z.s)}</td><td>${f(z.m)}</td><td>${f(z.l)}</td><td>${num(r.n)}</td></tr>`}).join('')}
bars('yt',D.yt,'or');$('yt').querySelectorAll('.t span').forEach((s,i)=>s.textContent=Math.round(D.yt[i>>1][2+i%2]));
$('dz').innerHTML='<tr><th>When</th><th>Service</th><th>AI share</th></tr>'+[['January 2025','Deezer','10%'],['June 2025','Deezer','18%'],['November 2025','Deezer','over a third'],['April 2026','Deezer','44%'],['June 2026','Deezer','over 50% at peak'],['November 2026','TIDAL','43% over 90 days']].map(r=>'<tr>'+r.map(x=>`<td>${x}</td>`).join('')+'</tr>').join('');
/* lists */
let era='2026',th='All',shown=[];const EB=(v)=>['2026','2024'].map(e=>`<button aria-pressed="${e==v}" data-e="${e}">${e} clichés</button>`).join('');
const words=()=>{const src=era=='2024'?D.words:D.new,q=$('q').value.toLowerCase().trim(),k=$('so').value,ths=era=='2024'?['All',...new Set(D.words.map(x=>x.t).filter(t=>t!='Everything else')),'Everything else']:[];if(era!='2024')th='All';
$('er').innerHTML=EB(era);$('wn').textContent=era=='2024'?'411 words that lyrics written by Suno in 2024 lean on. Each is at least 4 times more common than in human songs, and at least twice in every genre. The numbers are the share of songs using it, then how over-used it is.':D.new.length+' words that grew between late 2024 and mid-2026 and are now clearly over-used in posted Suno songs, across genres. The numbers are the share of songs using it in the first 150 words, then how over-used it is.';
shown=src.filter(x=>(th=='All'||x.t==th)&&(!q||x.forms.some(f=>f.includes(q)))).sort((a,b)=>k=='w'?a.w.localeCompare(b.w):b[k]-a[k]);$('wc').textContent=shown.length+(shown.length==1?' word':' words');$('wl').innerHTML=shown.map(x=>chip(x.w=='crook'?'crooked':x.w,pc(x.ai),xx(x.x))).join('')||'No match. That word isn’t a red flag here.';$('th').innerHTML=ths.map(t=>`<button aria-pressed="${t==th}">${esc(t)}</button>`).join('')};
$('er').onclick=e=>{if(e.target.dataset.e){era=e.target.dataset.e;words()}};$('th').onclick=e=>{if(e.target.tagName=='BUTTON'){th=e.target.textContent;words()}};$('q').oninput=words;$('so').onchange=words;
$('cp').onclick=async()=>{try{await navigator.clipboard.writeText(shown.map(x=>x.w).join(', '));$('cp').textContent='Copied '+shown.length}catch{$('cp').textContent='Copy was blocked'}setTimeout(()=>$('cp').textContent='Copy shown words',1800)};words();
let all=false,pera='2026';const ph=()=>{const src=pera=='2024'?D.phrases:D.ph26,q=$('pq').value.toLowerCase().trim(),l=src.filter(x=>x.p.includes(q));$('pe').innerHTML=EB(pera);$('pl').innerHTML=(all||q?l:l.slice(0,60)).map(x=>chip(x.p,pc(x.ai),xx(x.x))).join('')||'No match.';$('pm').textContent=all?'Show fewer':'Show all '+src.length};$('pe').onclick=e=>{if(e.target.dataset.e){pera=e.target.dataset.e;ph()}};$('pq').oninput=ph;$('pm').onclick=()=>{all=!all;ph()};ph();
/* checker */
const SL=D.slop,M=new Map,add=(f,o)=>{const v=M.get(f);v?v.push(o):M.set(f,[o])};
SL.w.forEach(([n,fs,w,a,h])=>{const o={id:'w:'+n,kind:'Word',n,w:w/100,a,h};fs.forEach(f=>add(f,o))});
const L4={},LN={};D.words.forEach(x=>x.forms.forEach(f=>L4[f]=x));D.new.forEach(x=>x.forms.forEach(f=>LN[f]=x));
const PM=new Map;SL.p.forEach(([n,w,a,h])=>PM.set(n,{id:'p:'+n,kind:'Phrase',n,w:w/100,a,h}));
const XP=new Map;D.phrases.forEach(x=>XP.set(x.p,['2024 stock phrase',x]));D.ph26.forEach(x=>XP.set(x.p,['2026 stock phrase',x]));const HL=new Map(D.hero.map(x=>[x.l,x]));
const RM=new Map(SL.r.map(([n,w,a,h])=>[n,{id:'r:'+n,kind:'Rhyme',n,w:w/100,a,h}])),TM=SL.t.map(([n,re,w,a,h])=>({id:'t:'+n,kind:'Turn of phrase',n,w:w/100,a,h,re:new RegExp(re,'g')}));
const RX=new Set(D.rhymes.map(x=>x.p)),PR=new Set("you your youre youve youll youd yours i im ive ill id me my mine u ya".split(' ')),SW=new Set("the a an and of to in i you me my your we is it on for with that be are im its this no not but so all like just from when what can will do dont youre".split(' '));
const safe=new Set(SL.safe.split(' ')),bad=new Set;for(const[f,v]of M)if(f.length>4&&v.some(o=>o.w>0))bad.add(f);for(const f in L4)if(f.length>4)bad.add(f);for(const f in LN)if(f.length>4)bad.add(f);
/* undo disguises: lookalikes, accents, zero-width, leetspeak, s p a c e d letters, stretched or misspelt clichés */
const LK={'а':'a','е':'e','о':'o','р':'p','с':'c','у':'y','х':'x','і':'i','ј':'j','ѕ':'s','һ':'h','ԁ':'d','ո':'n','к':'k','м':'m','т':'t','в':'b','н':'h','α':'a','ο':'o','ε':'e','ι':'i','ν':'v','ρ':'p','τ':'t','κ':'k','υ':'u','η':'n','ı':'i','ø':'o','ł':'l','đ':'d','ß':'ss','æ':'ae','œ':'oe'},LE={0:'o',1:'i',3:'e',4:'a',5:'s',7:'t','@':'a','$':'s','!':'i'};
const near=(()=>{const c=new Map,B={};for(const f of bad)(B[f.length]??=[]).push(f);const d1=(a,b)=>{let i=0,n=Math.min(a.length,b.length);while(i<n&&a[i]==b[i])i++;const x=a.slice(i),y=b.slice(i);return x.slice(1)==y.slice(1)||x.slice(1)==y||x==y.slice(1)||(x[0]==y[1]&&x[1]==y[0]&&x.slice(2)==y.slice(2))};
return w=>{if(c.has(w))return c.get(w);let r=null;if(w.length>4&&w.length<16)o:for(const l of[w.length,w.length+1,w.length-1])for(const f of B[l]||[])if(d1(w,f)){r=f;break o}c.set(w,r);return r}})();
const known=w=>M.has(w)||w in L4||w in LN||safe.has(w)||SW.has(w);
const lineToks=(raw,off)=>{let s='',at=[],end=[],i=0;for(const ch of raw){const st=i;i+=ch.length;const z=ch.normalize('NFKD').replace(/[\u0300-\u036f\u200b-\u200f\u2060\ufeff\u00ad'’‘ʼ`´]/g,'').toLowerCase();for(const q of z){const m=LK[q]??q;for(const y of m){s+=y;at.push(st);end.push(i)}}}
const odd=/[^\x00-\x7f‘’“”–—…]/.test(raw.normalize('NFC'));
s=s.replace(/[a-z0134579@$!]+/g,w=>/[a-z]/.test(w)&&/[0134579@$!]/.test(w)&&!/^\d+(st|nd|rd|th|s|am|pm|x|k|a|b|d)$/.test(w)?w.replace(/[0134579@$]|!(?=[a-z])/g,c=>LE[c]):w);
const T=[];let m;const re=/(?<![a-z])[a-z](?:[ ._*-][a-z]){3,}(?![a-z])|[a-z]+(?:[-_.*·][a-z]+)*/g;while(m=re.exec(s)){let w=m[0],p=m.index;const push=(w,p,l,f)=>{const src=raw.slice(at[p],end[p+l-1]);let g=w,dis=f;
if(!known(w)){const c1=w.replace(/(.)\1{2,}/g,'$1'),c2=w.replace(/(.)\1{2,}/g,'$1$1');g=bad.has(c1)?c1:bad.has(c2)?c2:near(w)||w}
if(g!=w)dis=true;if(bad.has(g)&&src.toLowerCase().replace(/[’'‘]/g,'')!=g)dis=true;T.push({w:g,raw:w,a:off+at[p],b:off+end[p+l-1],dis:dis&&bad.has(g)})};
if(/^[a-z]([ ._*-][a-z]){3,}$/.test(w)){const j=w.replace(/[^a-z]/g,'');if(bad.has(j)||j.length>4&&near(j)){push(j,p,w.length,true);continue}}
const parts=w.split(/[^a-z]/),j=parts.join('');if(parts.length>1&&bad.has(j)&&!parts.every(known)){push(j,p,w.length,true);continue}
let k=p;for(const x of w.split(/([^a-z])/)){if(/^[a-z]/.test(x))push(x,k,x.length,false);k+=x.length}}return T};
const analyse=raw=>{const lines=[],st=[];let off=0,run=0;for(const l of raw.split('\n').concat('')){const c=l.replace(/\[[^\]]*\]/g,x=>' '.repeat(x.length)),t=lineToks(c,off);if(t.length){run++;lines.push(t)}else if(run){st.push(run);run=0}off+=l.length+1}
const all=lines.flat(),n=all.length,seen=new Set,U=[];for(const t of lines){const k=t.map(x=>x.w).join(' ');if(!seen.has(k)){seen.add(k);U.push(t)}}
const four=st.length>2&&st.every(x=>x==4),hits=[],W=[];
const hit=(o,a,b,li)=>hits.push({o,a,b,li});
U.forEach((t,li)=>{const w=t.map(x=>x.w);t.forEach((x,i)=>{for(const o of M.get(x.w)||[])hit(o,x.a,x.b,li);for(const k of[2,3]){const o=PM.get(w.slice(i,i+k).join(' '));if(o&&i+k<=w.length)hit(o,x.a,t[i+k-1].b,li)}});
const s=w.join(' ')+' ',ps=[];let c=0;w.forEach(x=>{ps.push(c);c+=x.length+1});for(const o of TM){o.re.lastIndex=0;let m;while(m=o.re.exec(s)){let i=ps.findIndex((p,q)=>p+w[q].length>m.index+(s[m.index]==' '?1:0)),j=i;while(j+1<w.length&&ps[j+1]<m.index+m[0].trimEnd().length)j++;hit(o,t[i].a,t[j].b,li);if(!m[0])break}}
for(const d of[1,2]){const v=U[li+d];if(!v)continue;const x=t.at(-1),y=v.at(-1),k=[x.w,y.w].sort().join(' / '),o=RM.get(k);if(o&&x.w!=y.w){hit(o,x.a,x.b,li);hits.push({o,a:y.a,b:y.b,li:li+d,need:li})}}});
const by=U.map(()=>[]);hits.forEach(h=>by[h.li].push(h));
let i=0;while(i<U.length){let c=0,j=i;while(j<U.length&&c<150)c+=U[j++].length;if(c<100&&W.length)break;const s=new Map;let pr=0;const Ls=[];for(let q=i;q<j;q++){Ls.push(U[q].length);pr+=U[q].filter(x=>PR.has(x.w)).length;for(const h of by[q])if(h.need===undefined||h.need>=i)s.set(h.o.id,h.o)}
/* a rhyme needs both of its lines inside the stretch */
for(const o of[...s.values()])if(o.kind=='Rhyme'&&!by.slice(i,j).flat().some(h=>h.o==o&&h.need>=i))s.delete(o.id);
const mean=c/Ls.length,sd=Math.sqrt(Ls.reduce((a,l)=>a+(l-mean)**2,0)/Ls.length);let P=0,N=0;for(const o of s.values())o.w>0?P+=o.w:N-=o.w;
W.push({i,j,s,P,N,v:P-Math.min(N,SL.cap+SL.k*P)+SL.b+SL.st[0]*Math.max(0,.35-sd/mean)/.35+SL.st[1]*Math.min(pr/c,.2)/.2+SL.st[2]*Math.min(c,150)/150+SL.st[3]*four});if(j>=U.length)break;c=0;while(i<j&&c<50)c+=U[i++].length}
W.sort((a,b)=>b.v-a.v);const top=W.slice(0,2),v=top.length?top.reduce((a,x)=>a+x.v,0)/top.length:0,x=v-SL.mid,un=U.reduce((a,t)=>a+t.length,0),stop=n?all.filter(x=>SW.has(x.w)).length/n:0;
return{lines,all,n,un,U,hits,top,four,stop,score:100/(1+Math.exp(-x/(x>0?SL.T2:SL.T)))}};
const S={a:`[Verse 1]
Your shoes by the door, your coat on the chair
Coffee in a paper cup, dust in the air
Phone face down when the room goes still
I kept your name on the windowsill

[Chorus]
Every scar became a story
Say my name slow, like it knows the way
I don't need perfect, I don't need glory
When the world gets loud I'll be here to stay`,b:`[Verse]
Neon lights flicker in the midnight air
Whispers in the shadows floating everywhere
Every step a story every glance a spark
Chasing electric dreams through the dark

[Chorus]
We rise we ignite in the heart of the night
Echoes of laughter hearts burning bright
Through the chaos we find our way
Where dreams collide and shadows play`};
const pp=v=>v<.1?'under 0.1%':pc(v),pw=w=>{const a=Math.abs(w),s=a>=.4?'Strong':a>=.2?'Medium':'Weak';return s+(w>0?' slop sign':' human sign')};let RS=[];
const check=()=>{const raw=$('ly').value,A=analyse(raw),w=A.all.map(x=>x.w),c=w.slice(0,150),o=new Set(c.filter(x=>L4[x]).map(x=>L4[x].w)),n=new Set(c.filter(x=>LN[x]&&!L4[x]).map(x=>LN[x].w)),k=o.size+n.size;
const why=!w.length?'Paste some lyrics on the left.':A.un<40?'Too short to score. Give it at least 40 words that aren’t repeats.':A.stop<.12?'This doesn’t read like English sentences, so there’s no score.':'',S0=why?null:Math.max(1,Math.min(99,Math.round(A.score)));window.__score=why?null:A.score;window.__card=k;
$('sn').textContent=S0==null?'–':S0+'%';$('sc').dataset.l=S0==null?0:S0>=80?3:S0>=50?2:1;$('sb').firstChild.style.width=(S0||0)+'%';
$('vt').textContent=S0==null?(w.length?'No score':'Nothing to check yet'):'tasteless slop';const dis=A.all.filter(x=>x.dis);
$('vs').textContent=why||[S0>=95?'Magnificent. The button did all the work.':S0>=80?'You clicked it three times, didn’t you?':S0>=50?'Only 1 in 20 human songs scores this high.':S0>=25?'A few suspicious candles lit in the kitchen.':S0>=10?'Mostly tasteful.':'Suspiciously tasteful.',k>=10?`Red card: ${k} different clichés in the first ${c.length} words.`:k>=7?`Yellow card: ${k} different clichés in the first ${c.length} words.`:'',A.un<80?'That’s short, so treat it as a hint.':'',new Set(dis.map(x=>x.w)).size>1?`Nice try with the spelling: ${[...new Set(dis.map(x=>x.w))].slice(0,4).join(', ')}.`:''].filter(Boolean).join(' ');
/* highlights, on every copy of a repeated line */
const H=[],key=t=>t.map(x=>x.w).join(' '),first=new Map;A.U.forEach((t,i)=>first.set(key(t),i));const per=A.U.map(()=>[]);A.hits.forEach(h=>per[h.li].push(h));
for(const t of A.lines){const i=first.get(key(t)),u=A.U[i],ix=p=>u.findIndex(x=>x.a==p),jx=p=>u.findIndex(x=>x.b==p);for(const h of per[i])H.push({a:t[ix(h.a)].a,b:t[jx(h.b)].b,r:h.o});
const s=t.map(x=>x.w);t.forEach((x,q)=>{const l=LN[x.w]||L4[x.w];if(l)H.push({a:x.a,b:x.b,r:{id:'l:'+l.w,kind:LN[x.w]?'2026 cliché':'2024 cliché',n:l.w,w:.01,x:l.x,a:l.ai,h:l.h,card:1}});if(x.dis)H.push({a:x.a,b:x.b,r:{id:'d:'+x.w,kind:'Disguise',n:x.w,w:.01,d:1}});
for(let m=2;m<9&&q+m<=s.length;m++){const g=s.slice(q,q+m).join(' '),z=XP.get(g),y=HL.get(g);if(z)H.push({a:x.a,b:t[q+m-1].b,r:{id:'x:'+g,kind:z[0],n:g,w:.01,a:z[1].ai,x:z[1].x,h:z[1].h}});if(y)H.push({a:x.a,b:t[q+m-1].b,r:{id:'h:'+g,kind:'Copy-paste line',n:g,w:.6,y}})}})}
const cut=[...new Set([0,raw.length,...H.flatMap(h=>[h.a,h.b])])].sort((a,b)=>a-b),open=new Set,at={};H.forEach(h=>{(at[h.a]??=[[],[]])[0].push(h);(at[h.b]??=[[],[]])[1].push(h)});RS=[];let out='';
cut.forEach((p,i)=>{const e=at[p];if(e){e[1].forEach(h=>open.delete(h));e[0].forEach(h=>open.add(h))}const q=cut[i+1];if(q===undefined)return;const tx=esc(raw.slice(p,q));if(!open.size){out+=tx;return}const m=new Map;open.forEach(h=>m.set(h.r.id,h.r));const L=[...m.values()].filter((o,_,a)=>o.id[0]!='x'||!a.some(z=>z!=o&&(z.id[0]=='x'||z.id[0]=='h')&&(' '+z.n+' ').includes(' '+o.n+' '))).sort((a,b)=>Math.abs(b.w)-Math.abs(a.w)),z=L.reduce((a,r)=>a+r.w,0),v=Math.abs(z);RS.push(L);out+=`<mark class="${z>0?'s':'h'}${v>=.8?3:v>=.35?2:1}" data-i="${RS.length-1}">${tx}</mark>`});$('marked').innerHTML=out;$('mt').style.display='none';
const uq=new Map;A.top.forEach(t=>t.s.forEach((o,id)=>uq.set(id,o)));const V=[...uq.values()].sort((a,b)=>b.w-a.w),nm=o=>`“${ap(o.n)}”`,big=V.filter(o=>o.w>.15).slice(0,8),hu=V.filter(o=>o.w<-.1).reverse().slice(0,6),cp=[...new Set(H.filter(h=>h.r.y).map(h=>h.r.n))];
$('why').innerHTML=S0==null?'':[cp.length&&`<p><b>Copy-paste lines:</b> ${cp.map(x=>`“${esc(ap(x))}”`).join(', ')}</p>`,big.length&&`<p><b>Worst offences:</b> ${big.map(o=>esc(nm(o))).join(', ')}</p>`,hu.length&&`<p><b>In your defence:</b> ${hu.map(o=>esc(nm(o))).join(', ')}</p>`,A.four&&'<p><b>Structure:</b> every verse is exactly four lines, a classic AI habit.</p>',`<p class="m">${V.filter(o=>o.w>0).length} slop signs and ${V.filter(o=>o.w<0).length} human signs counted.</p>`].filter(Boolean).join('')};
const tipHtml=L=>L.slice(0,6).map(r=>`<div><b>${esc(r.kind)}: ${esc(ap(r.n))}</b><br>`+(r.d?'Spelled oddly here, but read as this word.':r.y?`Posted word for word by ${r.y.s26} Suno accounts in 2026. Found in ${r.y.hum||'none'} of the 1,090,129 human songs we searched.`:r.card?`On the ${r.kind.slice(0,4)} list and counts towards the card. ${r.x} times more common in Suno songs.`:r.x?`${r.x} times more common in Suno songs than in human ones.`:`In ${pp(r.a)} of AI songs and ${pp(r.h)} of human songs. ${pw(r.w)}.`)+'</div>').join('')+(L.length>6?`<div>And ${L.length-6} more reasons.</div>`:'');
const showTip=e=>{const m=e.target.closest?.('mark'),t=$('mt');if(!m||!$('marked').contains(m)){t.style.display='none';return}t.innerHTML=tipHtml(RS[+m.dataset.i]);t.style.display='block';const b=$('mw').getBoundingClientRect(),rs=[...m.getClientRects()],r=rs.find(r=>e.clientY>=r.top-2&&e.clientY<=r.bottom+2)||rs[0];t.style.left=Math.max(0,Math.min(b.width-t.offsetWidth,r.left-b.left))+'px';t.style.top=r.bottom-b.top+6+'px'};
$('marked').onpointerover=showTip;$('marked').onclick=showTip;$('mw').onpointerleave=e=>{if(e.pointerType=='mouse')$('mt').style.display='none'};$('marked').onscroll=()=>$('mt').style.display='none';
$('hw').textContent=`The score weighs ${(SL.w.length+SL.p.length+SL.r.length+SL.t.length).toLocaleString('en')} words, phrases, rhymes and turns, plus line lengths, verse shapes and how often you say “I” and “you”. Each got its weight from ${SL.n[0].toLocaleString('en')} Suno songs and ${SL.n[1].toLocaleString('en')} human ones, last updated on ${D.upd}. Some count as slop, some as signs of a human.`;
$('vl').innerHTML='<tr><th>Songs</th><th>Typical score</th><th>Scoring 50% or more</th><th>Tested</th></tr>'+SL.val.map(r=>`<tr><td>${r[0]}</td><td>${r[3]}%</td><td>${Math.round(r[2])}%</td><td>${r[1].toLocaleString('en')}</td></tr>`).join('');$('gm').textContent=D.game;
$('ly').value=S.a;const set=t=>{$('ly').value=t;$('ly').dispatchEvent(new Event('input',{bubbles:true}))};$('ly').oninput=check;$('clr').onclick=()=>{set('');$('ly').focus()};$('s26').onclick=()=>set(S.a);$('s24').onclick=()=>set(S.b);check();window.__check=t=>{$('ly').value=t;check();return[window.__card,window.__score]};
}