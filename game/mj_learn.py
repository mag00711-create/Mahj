# (c) 2026 Chris B (Mag00711@gmail.com). All rights reserved.
"""Stage 3 of the Learn to play hub: learn the hands in the book, a few at a time, as pictures of their building
blocks, with quizzes, a spaced review schedule and badges. Used inside the hub page (mj_tutor.py)."""
import json

CSS = r"""
.hp{display:flex;flex-wrap:wrap;gap:6px;align-items:flex-end;margin:6px 0}
.hg{display:inline-flex;flex-direction:column;align-items:center}
.hg i{font-size:10px;color:#9fb3a5;font-style:normal;text-transform:uppercase;letter-spacing:.05em;margin-top:2px}
.lhsum{display:flex;gap:14px;flex-wrap:wrap;margin:8px 0;font-size:15px;color:#cfe3d4}.lhsum b{font-size:26px;color:#ffd54a;margin-right:4px}
.lhfam{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:8px;margin:8px 0}
.lhf{text-align:left;background:#1d2c23;border:1px solid #4d6a57;border-radius:10px;padding:10px 12px;color:#eee;cursor:pointer;font-size:15px}
.lhf:hover{border-color:#ffd54a;background:#2b3d31}.lhf small{display:block;color:#b9c9bd;font-size:12px;margin-top:2px}
.lhf.full{border-color:#39ff6a}
.lbar{height:6px;border-radius:3px;background:#14211a;margin-top:7px;overflow:hidden;display:flex}.lbar i{display:block;height:100%}
.lbar .g{background:#39ff6a}.lbar .y{background:#ffd54a}
.lhdue{background:#33301a;border:1px solid #ffd54a;border-radius:10px;padding:10px 14px;margin:8px 0;display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
.lhdue.none{background:#1d2c23;border-color:#3a5443;color:#b9c9bd}
.lhh{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:8px;margin:8px 0}
.lhc{text-align:left;background:#1d2c23;border:1px solid #4d6a57;border-radius:10px;padding:8px 12px;color:#eee;cursor:pointer;font-size:15px;position:relative}
.lhc:hover{border-color:#ffd54a}.lhc small{display:block;color:#9fd3a8;font-size:12px;margin-top:2px}
.lhc.bd{border-color:#39ff6a;background:#12331f}.lhc .lv{position:absolute;right:10px;top:8px;font-size:13px;letter-spacing:2px;color:#ffd54a}
.lhc.bd .lv{color:#39ff6a}
.lhname{font-size:30px;font-weight:800;color:#ffd54a;margin:4px 0}
.lhrec{display:inline-block;background:#1d2c23;border:1px solid #3a5443;border-radius:8px;padding:4px 12px;font-size:17px;color:#e8f2ea;margin:4px 0}
.lhch{display:inline-block;background:#24342a;border:1px solid #3a5443;border-radius:12px;padding:2px 10px;font-size:12px;color:#b9c9bd;margin:2px 4px 2px 0}
.lho{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0}
.lho .tbtn{font-size:16px;padding:8px 14px}
.lpo{background:#1d2c23;border:2px solid #4d6a57;border-radius:10px;padding:6px 8px;cursor:pointer;color:#eee}.lpo:hover{border-color:#ffd54a}
.lpo.good,.lho .tbtn.good{border-color:#39ff6a;background:#12331f}.lpo.bad,.lho .tbtn.bad{border-color:#ff5252;background:#3a1a1a}
.lsc{display:flex;justify-content:space-between;color:#b9c9bd;font-size:14px;margin-bottom:4px}
.lbadge{display:inline-block;background:#1f5a34;border:2px solid #39ff6a;border-radius:20px;padding:3px 12px;font-size:15px;color:#e8ffe8;margin:3px 6px 3px 0}
.hkb{margin:10px 0}.hkb label{display:block;font-size:13px;color:#b9c9bd;margin-bottom:3px}
.hkin{width:100%;max-width:460px;box-sizing:border-box;font-size:15px;padding:7px 10px;border-radius:8px;border:1px solid #4d6a57;background:#14201a;color:#ffd54a}
.hkn{color:#ffd54a;font-size:14px;margin-top:4px}
.tbar{height:8px;border-radius:4px;background:#14211a;overflow:hidden;margin:4px 0 8px}.tbar i{display:block;height:100%;width:100%;background:#ffd54a}
.bld{display:flex;flex-direction:column;gap:6px;margin:8px 0}.bldr{display:flex;align-items:center;gap:10px;font-size:16px}.bldr span{width:150px}.bldr b{width:26px;text-align:center;font-size:20px;color:#ffd54a}
.bldr button{width:34px;height:34px;border-radius:8px;border:1px solid #4d6a57;background:#2b3d31;color:#eee;font-size:20px;cursor:pointer}
.lal{background:#1d2c23;border:1px solid #3a5443;border-radius:10px;padding:8px 12px;margin:6px 0;font-size:14px}.lal b{color:#ffd54a}
.lhrow{display:flex;align-items:center;gap:10px;margin:4px 0;font-size:15px}.lhrow .ok{color:#39ff6a}.lhrow .no{color:#ffb74d}
"""

JS = r"""
var LH_ORDER=['chows','pairs','runs','windsuits','pungs','winds','dragons','onesuit','twosuits','threesuits','bamboo','circle','character','allhon'];
var HM={},FAMT={};CHD.hands.forEach(function(h){HM[h.n]=h;});LHF.forEach(function(f){FAMT[f.id]=f;});
var HR=3600000,DAY=86400000,MINU=60000;
function now(){return window.NOWMS||Date.now();}
function nHands(){return Object.keys(HM).length;}
function mBadge(n){var m=MAST[n];return !!m&&m.l>=3;}
function mDue(n){var m=MAST[n];return !!m&&m.d<=now();}
function famOrder(){return LH_ORDER.filter(function(f){return FAMT[f];}).concat(LHF.filter(function(f){return LH_ORDER.indexOf(f.id)<0;}).map(function(f){return f.id;}));}
function famHands(fid){var f=FAMT[fid];if(!f){return [];}return f.hands.filter(function(n){return HM[n];}).sort(function(a,b){return (HM[b].a||0)-(HM[a].a||0);});}
function famStat(fid){var hs=famHands(fid),s={total:hs.length,seen:0,badge:0,due:0,learning:0};
 hs.forEach(function(n){if(MAST[n]){s.seen++;if(mBadge(n)){s.badge++;}else{s.learning++;}if(mDue(n)){s.due++;}}});return s;}
function lhTotals(){var s={total:nHands(),seen:0,badge:0,due:0,learning:0};Object.keys(HM).forEach(function(n){if(MAST[n]){s.seen++;if(mBadge(n)){s.badge++;}else{s.learning++;}if(mDue(n)){s.due++;}}});return s;}
function dueList(){return Object.keys(MAST).filter(function(n){return HM[n]&&mDue(n);}).sort(function(a,b){return MAST[a].d-MAST[b].d;});}
function nextFamWithNew(){var o=famOrder(),i;for(i=0;i<o.length;i++){if(famHands(o[i]).some(function(n){return !MAST[n];})){return o[i];}}return null;}
function nextBatch(fid){var u=famHands(fid).filter(function(n){return !MAST[n];});if(u.length<=5){return u;}var out=[u[0]];lookalikes(u[0]).forEach(function(x){if(u.indexOf(x)>=0&&out.length<4&&out.indexOf(x)<0){out.push(x);}});u.forEach(function(x){if(out.length<4&&out.indexOf(x)<0){out.push(x);}});return out;}
function whenTxt(d){var x=d-now();if(x<=0){return 'now';}if(x<HR){return 'in '+Math.max(1,Math.round(x/MINU))+' minutes';}if(x<20*HR){var h=Math.round(x/HR);return 'in about '+h+(h==1?' hour':' hours');}
 var dd=Math.round(x/DAY);return dd<=1?'tomorrow':'in '+dd+' days';}
/* ---- reading a hand's building blocks from its example */
function gkind(g){var n=g.length,same=g.every(function(c){return c==g[0];});
 if(n==1){return 'single';}if(n==2){return same?'pair':(num(g[0])==num(g[1])&&/^\d/.test(g[0])&&su(g[0])!=su(g[1])?'mixed pair':'other');}if(same){return n==3?'pung':n==4?'kong':'other';}
 if(g.every(function(c){return /^\d/.test(c);})){var ns=g.map(num).sort(function(x,y){return x-y;}),run=true,i,ss={};
  for(i=1;i<n;i++){if(ns[i]!=ns[i-1]+1){run=false;}}g.forEach(function(c){ss[su(c)]=1;});var k=Object.keys(ss).length;
  if(run&&n==3&&k==1){return 'chow';}if(run&&n==3&&k==3){return 'mixed chow';}if(run&&n>=4&&k==1){return 'run';}}
 return 'other';}
var KC={'mixed pair':'p',pair:'p',pung:'s',kong:'s',chow:'s','mixed chow':'s',run:'s',single:'',other:''};
var KL={'mixed pair':'mixed pair',pair:'pair',pung:'pung',kong:'kong',chow:'chow','mixed chow':'mixed chow',run:'run',single:'single',other:'special'};
var KP={'mixed pair':['mixed pair','mixed pairs'],run:['run','runs'],chow:['chow','chows'],'mixed chow':['mixed chow','mixed chows'],pung:['pung','pungs'],kong:['kong','kongs'],pair:['pair','pairs'],single:['single tile','single tiles'],other:['special group','special groups']};
var RECC={};
function recipe(n){if(RECC[n]){return RECC[n];}var c={},o=[];HM[n].g.forEach(function(g){var k=gkind(g);c[k]=(c[k]||0)+1;});
 ['run','chow','mixed chow','pung','kong','pair','mixed pair','single','other'].forEach(function(k){if(c[k]){o.push(c[k]+' '+KP[k][c[k]==1?0:1]);}});return RECC[n]=o.join(' &middot; ');}
function hpic(n,h){return '<div class="hp">'+HM[n].g.map(function(g){var k=gkind(g);return '<span class="hg"><span class="rg '+KC[k]+'">'+g.map(function(c){return T(c,h);}).join('')+'</span><i>'+KL[k]+'</i></span>';}).join('')+'</div>';}
function sig(n){return JSON.stringify(HM[n].g);}
/* ---- skeletons (hands with the same recipe) and mix-ups */
var SKC=null,ALLK=['run','chow','mixed chow','pung','kong','pair','mixed pair','single','other'];
function skel(){if(SKC){return SKC;}SKC={};Object.keys(HM).forEach(function(n){var r=recipe(n);(SKC[r]=SKC[r]||[]).push(n);});return SKC;}
function lookalikes(n){return skel()[recipe(n)].filter(function(x){return x!=n;});}
function famGroups(fid){var hs=famHands(fid),seen={},out=[];hs.forEach(function(n){var r=recipe(n);if(seen[r]){return;}seen[r]=1;var g=hs.filter(function(x){return recipe(x)==r;});if(g.length>1){out.push({r:r,g:g});}});return out;}
function jq(s){return String(s).replace(/\\/g,'\\\\').replace(/'/g,"\\'").replace(/"/g,'&quot;');}
function rcounts(n){var c={};HM[n].g.forEach(function(g){var k=gkind(g);c[k]=(c[k]||0)+1;});return c;}
function cfAdd(a,b){var k=[a,b].sort().join('||');CF[k]=(CF[k]||0)+1;var ks=Object.keys(CF);if(ks.length>40){ks.sort(function(x,y){return CF[x]-CF[y];});delete CF[ks[0]];}saveDone();}
function lhPairs(){return Object.keys(CF).map(function(k){var p=k.split('||');return {a:p[0],b:p[1],c:CF[k]};}).filter(function(x){return HM[x.a]&&HM[x.b];}).sort(function(x,y){return y.c-x.c;}).slice(0,5);}
function hkBox(n){return '<div class="hkb"><label>My own memory hook for this hand (optional, it sticks better if you make it up yourself)</label><input class="hkin" maxlength="60" data-n="'+esc(n)+'" value="'+esc(HK[n]||'')+'" placeholder="e.g. crazy = every suit mixed up" onchange="hkSave(this.dataset.n,this.value)"></div>';}
function hkSave(n,v){v=String(v).trim().slice(0,60);if(v){HK[n]=v;}else{delete HK[n];}saveDone();}
function lalHtml(n,max){var l=lookalikes(n).slice(0,max||3);if(!l.length){return '';}
 return '<div class="lal"><b>Do not mix it up with:</b> same recipe, different tiles'+l.map(function(x){return '<div style="margin-top:4px"><b style="color:#e8f2ea">'+x+'</b> <span style="color:#b9c9bd">'+HM[x].d+'.</span></div>';}).join('')+
  '<div style="margin-top:6px"><button class="tbtn" style="font-size:13px;padding:4px 10px" onclick="setView(\'lhc\',\''+jq([n].concat(l).join('||'))+'\')">Compare side by side</button></div></div>';}
/* ---- questions */
function poolFor(n){var p=[];(HM[n].f||[]).forEach(function(f){famHands(f).forEach(function(x){if(x!=n&&p.indexOf(x)<0){p.push(x);}});});
 if(p.length<8){Object.keys(HM).forEach(function(x){if(x!=n&&p.indexOf(x)<0){p.push(x);}});}return p;}
function distract(n,k,force,okfn){var out=[];if(force&&force!=n&&HM[force]&&(!okfn||okfn(force,out))){out.push(force);}
 shuf(lookalikes(n)).slice(0,2).concat(shuf(poolFor(n).slice(0,24))).concat(shuf(Object.keys(HM))).forEach(function(x){if(out.length<k&&out.indexOf(x)<0&&x!=n&&(!okfn||okfn(x,out))){out.push(x);}});return out;}
function sig(n){return JSON.stringify(HM[n].g);}
function qName(n,force){var d=distract(n,3,force,function(x){return sig(x)!=sig(n);}),o=shuf([n].concat(d));
 return {n:n,t:'name',q:'<b>What is this hand called?</b>'+hpic(n,44),opts:o.map(function(x){return {h:x,v:x};}),ans:n};}
function qPic(n,force){var d=distract(n,3,force,function(x,o){var s2=sig(x);return s2!=sig(n)&&!o.some(function(y){return sig(y)==s2;});}),o=shuf([n].concat(d));
 return {n:n,t:'pic',q:'<b>Which picture is <span style="color:#ffd54a">'+n+'</span>?</b>',opts:o.map(function(x){return {h:hpic(x,30),v:x};}),ans:n};}
function qRec(n){var r0=recipe(n),seen={},d=[];seen[r0]=1;shuf(poolFor(n)).forEach(function(x){var r=recipe(x);if(d.length<3&&!seen[r]){seen[r]=1;d.push(r);}});
 if(d.length<2){return qName(n);}var o=shuf([r0].concat(d));
 return {n:n,t:'rec',q:'<b>What is <span style="color:#ffd54a">'+n+'</span> made of?</b>',opts:o.map(function(x){return {h:x,v:x};}),ans:r0};}
function qBuild(n){var c=rcounts(n),kinds=ALLK.filter(function(k){return c[k];}),extra=shuf(ALLK.filter(function(k){return !c[k]&&k!='single'&&k!='other';}));
 while(kinds.length<5&&extra.length){kinds.push(extra.pop());}kinds=ALLK.filter(function(k){return kinds.indexOf(k)>=0;});
 return {n:n,t:'build',q:'<b>Build <span style="color:#ffd54a">'+n+'</span> from memory.</b> How many of each building block does it have?',kinds:kinds,counts:c};}
function heldRow(rack,order,h){var c={};rack.forEach(function(t){c[t]=(c[t]||0)+1;});var held=0,o=order.map(function(t){var y=c[t]>0;if(y){c[t]--;held++;}return '<span class="mt '+(y?'yes':'no')+'">'+T(t,h)+'</span>';}).join('');return {html:o,held:held};}
function qNear(){var d=CHD.deals,dl=d[rnd(d.length)],rack=sortRack(dl.rack),best=dl.top[0],topn=dl.top.map(function(x){return x[0];});
 var far=shuf(Object.keys(HM).filter(function(h){return topn.indexOf(h)<0;})).slice(0,3),o=shuf([best[0]].concat(far));
 return {n:'rack',t:'near',q:'<b>Which of these hands do these 13 tiles fit best?</b><div style="margin:6px 0">'+rackGroups(rack,38)+'</div>',opts:o.map(function(x){return {h:x,v:x};}),ans:best[0],
  fb:function(ok){var r=heldRow(rack,best[2],34),oth=dl.top.slice(1,3).map(function(x){return x[0]+' ('+Math.round(x[1]*100)+'%)';}).join(', ');
   return '<div class="fb '+(ok?'ok':'no')+'">'+(ok?'<span class="pop">&#127881; Yes!</span> ':'Not quite. ')+'The trainer rates <b>'+best[0]+'</b> highest here ('+Math.round(best[1]*100)+'% chance). You already hold '+r.held+' of its '+best[2].length+' tiles. Also good: '+oth+'.<div class="rk" style="margin-top:6px">'+r.html+'</div><div style="font-size:12px;color:#b9c9bd">Lit tiles are ones you hold.</div></div>';}};}
function mkQ(n,t,force){return t=='pic'?qPic(n,force):t=='rec'?qRec(n):t=='build'?qBuild(n):t=='near'?qNear():qName(n,force);}
function rndType(n){var m=MAST[n];if(m&&m.l>=2&&Math.random()<0.4){return 'build';}return pick(['name','pic','rec']);}
/* ---- the quiz runner: items=[{n,t,f}] ; cfg.onEnd(res) gets res[hand]=true/false for the first try at every question */
function lhQuiz(el,items,cfg){var queue=items.slice(),res={},total=items.length,k=0,cur=null,q=null,done=false,bc={};
 function fbHtml(ok){if(q.fb){return q.fb(ok);}var hk=HK[q.n]?'<div class="hkn">Your hook: '+esc(HK[q.n])+'</div>':'';
  return '<div class="fb '+(ok?'ok':'no')+'">'+(ok?'<span class="pop">&#127881; Yes!</span> ':'Not quite. ')+'<b>'+q.n+'</b>: '+recipe(q.n)+hpic(q.n,34)+hk+'</div>';}
 function show(){if(!queue.length){el.innerHTML='';cfg.onEnd(res);return;}cur=queue.shift();q=mkQ(cur.n,cur.t,cur.f);window.__lhq=q;k++;done=false;bc={};var o='';
  if(q.t=='build'){q.kinds.forEach(function(kd,i){bc[kd]=0;o+='<div class="bldr"><span>'+KP[kd][1].charAt(0).toUpperCase()+KP[kd][1].slice(1)+'</span><button onclick="lhB('+i+',-1)">&minus;</button><b id="bc'+i+'">0</b><button onclick="lhB('+i+',1)">+</button></div>';});o='<div class="bld">'+o+'</div><div class="tnav"><button class="tgo" id="lhck" onclick="lhBCheck()">Check</button></div>';}
  else{q.opts.forEach(function(x,i){o+=q.t=='pic'?'<button class="lpo" data-i="'+i+'" onclick="lhPick('+i+')">'+x.h+'</button>':'<button class="tbtn" data-i="'+i+'" onclick="lhPick('+i+')">'+x.h+'</button>';});o='<div class="lho" id="lho">'+o+'</div>';}
  el.innerHTML='<div class="lsc"><span>'+(cur.again?'Another go':'Question '+Math.min(k,total)+' of '+total)+'</span><span>'+(cfg.label||'')+'</span></div><div class="qbox">'+q.q+o+'</div><div id="lhfb"></div>';}
 function conclude(ok,picked){if(done){return;}done=true;
  if(!cur.again){if(res[cur.n]===undefined){res[cur.n]=ok;}else if(!ok){res[cur.n]=false;}}
  if(!ok&&!cur.again&&q.t!='near'){queue.push({n:cur.n,t:cur.t,f:cur.f,again:true});}
  if(!ok&&picked&&(q.t=='name'||q.t=='pic')&&HM[picked]&&picked!=q.n){cfAdd(q.n,picked);}
  $('lhfb').innerHTML=fbHtml(ok)+'<div class="tnav"><button class="tgo" id="lhnx" onclick="lhNext()">'+(queue.length?'Next &rarr;':'Finish')+'</button></div>';}
 window.lhPick=function(i){if(done){return;}var x=q.opts[i],ok=x.v==q.ans,b=document.querySelector('#lho [data-i="'+i+'"]');
  document.querySelectorAll('#lho [data-i]').forEach(function(e){e.style.pointerEvents='none';});if(b){b.classList.add(ok?'good':'bad');}
  if(!ok){var ci=q.opts.findIndex(function(o){return o.v==q.ans;}),cb=document.querySelector('#lho [data-i="'+ci+'"]');if(cb){cb.classList.add('good');}}
  conclude(ok,x.v);};
 window.lhB=function(i,d){if(done){return;}var kd=q.kinds[i];bc[kd]=Math.max(0,Math.min(9,bc[kd]+d));$('bc'+i).textContent=bc[kd];};
 window.lhBCheck=function(){if(done){return;}var ok=q.kinds.every(function(kd){return bc[kd]==(q.counts[kd]||0);});$('lhck').style.display='none';conclude(ok,null);};
 window.lhNext=function(){show();};show();}
/* ---- 3-second speed round (not recorded) */
function lhSpeed(el,items,onEnd){var k=0,res=[],t0=0,tm=null,answered=false,q=null;
 function show(){clearTimeout(tm);if(k>=items.length){onEnd(res);return;}q=qName(items[k]);window.__lhq=q;answered=false;var o='';
  q.opts.forEach(function(x,i){o+='<button class="tbtn" data-i="'+i+'" onclick="lhSp('+i+')">'+x.h+'</button>';});
  el.innerHTML='<div class="lsc"><span>Question '+(k+1)+' of '+items.length+'</span><span>3 seconds</span></div><div class="tbar"><i id="tbi"></i></div><div class="qbox">'+q.q+'<div class="lho" id="lho">'+o+'</div></div><div id="lhfb"></div>';
  var b=$('tbi');b.style.width='100%';b.offsetWidth;b.style.transition='width 3s linear';b.style.width='0%';t0=performance.now();tm=setTimeout(function(){fin(false,null,true);},3000);}
 function fin(ok,i,slow){if(answered){return;}answered=true;clearTimeout(tm);var ms=slow?3000:Math.round(performance.now()-t0);res.push({n:q.n,ok:ok,ms:ms,slow:!!slow});
  document.querySelectorAll('#lho [data-i]').forEach(function(e){e.style.pointerEvents='none';});
  var ci=q.opts.findIndex(function(o){return o.v==q.ans;}),cb=document.querySelector('#lho [data-i="'+ci+'"]');if(cb){cb.classList.add('good');}
  if(!ok&&i!==null){var bb=document.querySelector('#lho [data-i="'+i+'"]');if(bb){bb.classList.add('bad');}cfAdd(q.n,q.opts[i].v);}
  if(ok){setTimeout(function(){k++;show();},650);}else{$('lhfb').innerHTML='<div class="fb no">'+(slow?'Too slow. ':'Not quite. ')+'<b>'+q.n+'</b>: '+recipe(q.n)+hpic(q.n,34)+'</div><div class="tnav"><button class="tgo" onclick="lhSpNext()">Next &rarr;</button></div>';}}
 window.lhSp=function(i){fin(q.opts[i].v==q.ans,i,false);};window.lhSpNext=function(){k++;show();};show();}
/* ---- views */
var LHS={},LHAFTER=null;
function dots(n){var m=MAST[n];if(!m){return '';}if(m.l>=3){return '&#127941;';}var s='',i;for(i=0;i<3;i++){s+=i<m.l?'&#9679;':'&#9675;';}return s;}
function chips(n){return (HM[n].f||[]).map(function(f){return '<span class="lhch">'+(FAMT[f]?FAMT[f].title:f)+'</span>';}).join('');}
function lhCard(n){var m=MAST[n];return '<button class="lhc'+(mBadge(n)?' bd':'')+'" onclick="setView(\'lhh\',\''+jq(n)+'\')"><b>'+n+'</b><small>'+recipe(n)+'</small>'+(m?'<span class="lv">'+dots(n)+'</span>':'')+'</button>';}
function lhMinutes(t){return Math.max(1,Math.ceil(Math.min(t.due,10)*0.4));}
function lhDueBox(){var t=lhTotals();if(t.due>0){return '<div class="lhdue"><div><b>Today&#39;s review</b><br><span style="font-size:14px;color:#e8d9a0">'+t.due+(t.due==1?' hand is':' hands are')+' ready. It takes about '+lhMinutes(t)+(lhMinutes(t)==1?' minute.':' minutes.')+'</span></div><button class="tgo" onclick="setView(\'lhr\')">Start review &rarr;</button></div>';}
 var nd=Object.keys(MAST).filter(function(n){return HM[n];}).map(function(n){return MAST[n].d;}).sort(function(a,b){return a-b;})[0];
 return '<div class="lhdue none"><div><b>Today&#39;s review</b><br><span style="font-size:14px">'+(nd?'Nothing is due right now. Next review '+whenTxt(nd)+'.':'Nothing yet. Learn your first hands below and they will come back for review.')+'</span></div></div>';}
function playNudge(fid){return '<div class="lhdue" style="margin-top:12px"><div><b>Now take it to the table</b><br><span style="font-size:14px;color:#e8d9a0">Play a game and look for '+FAMT[fid].title+' hands first. Using a hand for real is the best way to lock it in.</span></div><button class="tgo" onclick="playNow()">Start a game</button></div>';}
function lhOverview(){var t=lhTotals(),pr=lhPairs(),h='<h2>Stage 3 &middot; Learn the hands</h2>'+
 '<p>Every hand in the book is a recipe of building blocks you already know. Here you learn the hands <b>a few at a time, as pictures</b>, then get quizzed. Hands that share a recipe are taught together so you can see what sets them apart. Each hand comes back for a quick review tomorrow, a few days later and about two weeks later. Get a hand right <b>three times on three different days</b> and you earn its badge &#127941;. A few minutes a day is plenty.</p>'+
 '<div class="lhsum"><span><b>'+t.badge+'</b>memorised</span><span><b>'+t.learning+'</b>learning</span><span><b>'+(t.total-t.seen)+'</b>still to learn</span></div>'+lhDueBox();
 if(pr.length){h+='<div class="lal"><b>Your mix-ups:</b> '+pr.slice(0,3).map(function(x){return x.a+' and '+x.b;}).join('; ')+'.<div style="margin-top:6px"><button class="tgo" style="font-size:14px;padding:6px 14px" onclick="setView(\'lhm\')">Practise mix-ups</button> <button class="tbtn" style="font-size:13px;padding:5px 10px" onclick="setView(\'lhc\',\''+jq(pr[0].a+'||'+pr[0].b)+'\')">Compare the first pair</button></div></div>';}
 h+='<div class="hsec">The families, easiest first</div><div class="lhfam">';
 famOrder().forEach(function(fid){var s=famStat(fid),f=FAMT[fid],full=s.total>0&&s.badge==s.total;
  h+='<button class="lhf'+(full?' full':'')+'" onclick="setView(\'lhf\',\''+fid+'\')"><b>'+(full?'&#127942; ':'')+f.title+'</b><small>'+f.pages+' &middot; '+s.badge+' of '+s.total+' memorised'+(s.learning?' &middot; '+s.learning+' learning':'')+'</small><div class="lbar"><i class="g" style="width:'+(100*s.badge/s.total)+'%"></i><i class="y" style="width:'+(100*s.learning/s.total)+'%"></i></div></button>';});
 h+='</div><div class="hsec">Practise</div><div class="tnav">';
 h+='<button class="tbtn" onclick="setView(\'lhs\')">Speed round (3 seconds each)</button><button class="tbtn" onclick="setView(\'lhn\')">Which hand is nearest?</button><button class="tbtn" onclick="setView(\'lhy\')">Which family? (3 seconds)</button>';
 if(t.seen>=4){h+='<button class="tbtn" onclick="setView(\'lhp\',\'\')">Practise what I have learned</button>';}
 return h+'</div><p style="color:#9fb3a5;font-size:13px">Practice here is never recorded, so it never changes your badges.</p>';}
function lhFamily(fid){var f=FAMT[fid],s=famStat(fid),hs=famHands(fid),nb=nextBatch(fid),gs=famGroups(fid);
 var h='<h2>'+(s.badge==s.total?'&#127942; ':'')+f.title+'</h2><p>'+f.pages.replace('pages','Book pages').replace(/^page /,'Book page ')+'. '+f.blurb+'</p>'+
 '<div class="lhsum"><span><b>'+s.badge+'</b>of '+s.total+' memorised</span><span><b>'+s.learning+'</b>learning</span></div><div class="tnav" style="margin:0 0 8px">';
 if(nb.length){h+='<button class="tgo" onclick="lhStart(\''+fid+'\')">'+(s.seen?'Learn the next ':'Learn the first ')+nb.length+' hands &rarr;</button>';}
 if(s.seen>=2){h+='<button class="tbtn" onclick="setView(\'lhp\',\''+fid+'\')">Practise this family</button>';}
 if(s.due){h+='<button class="tbtn" onclick="setView(\'lhr\')">Review ('+s.due+' due)</button>';}
 h+='<button class="tskip" onclick="setView(\'lh\')">All families</button></div>';
 if(s.total>0&&s.seen==s.total){h+=playNudge(fid);}
 h+='<div class="lhh">';hs.forEach(function(n){h+=lhCard(n);});h+='</div>';
 if(gs.length){h+='<div class="hsec">Look-alikes in this family</div><p style="color:#b9c9bd;font-size:14px">These hands have the same recipe. What sets them apart is which tiles they use. Compare them side by side.</p>';
  gs.forEach(function(g){h+='<div class="lal"><b>'+g.r+'</b>: '+g.g.join(', ')+'<div style="margin-top:6px"><button class="tbtn" style="font-size:13px;padding:4px 10px" onclick="setView(\'lhc\',\''+jq(g.g.join('||'))+'\')">Compare side by side</button></div></div>';});}
 return h+'<p style="color:#9fb3a5;font-size:13px">Click any hand to see it again. Dots show how many times you have got it right on separate days.</p>';}
function lhHand(n){var m=MAST[n];return '<h2>Stage 3 &middot; Learn the hands</h2><div class="lhname">'+n+'</div>'+hpic(n,52)+'<div class="lhrec">'+recipe(n)+'</div><p style="color:#b9c9bd;font-size:14px">One example of the hand. '+HM[n].d+'.</p>'+
 '<div>'+chips(n)+'<span class="lhch">Book page '+HM[n].pg+'</span></div>'+lalHtml(n,3)+hkBox(n)+(m?'<p>'+(mBadge(n)?'&#127941; Memorised. ':'Learning: '+dots(n)+' ')+'Next review '+whenTxt(m.d)+'.</p>':'')+
 '<div class="tnav"><button class="tbtn" onclick="setView(PREV.v,PREV.a)">&larr; Back</button></div>';}
function lhCompare(arg){var ns=String(arg||'').split('||').filter(function(n){return HM[n];});if(ns.length<2){return lhOverview();}
 var rs=ns.map(recipe),same=rs.every(function(r){return r==rs[0];});
 var h='<h2>Compare side by side</h2><p>'+(same?'These hands have the <b>same recipe</b> ('+rs[0]+'). What differs is which tiles they use. Read each description to see what sets them apart.':'The recipes differ. Look at the blocks in each picture.')+'</p>';
 ns.forEach(function(n){h+='<div class="qbox"><div class="lhname" style="font-size:22px">'+n+'</div>'+hpic(n,44)+'<div class="lhrec">'+recipe(n)+'</div><p style="color:#cfe3d4;margin:4px 0">'+HM[n].d+'.</p></div>';});
 return h+'<div class="tnav"><button class="tbtn" onclick="setView(PREV.v,PREV.a)">&larr; Back</button></div>';}
function lhStart(fid){var hs=nextBatch(fid);if(!hs.length){return;}LHS={fid:fid,hands:hs,i:0,ph:0};setView('lhb');}
function lhTeach(){var S=LHS,n=S.hands[S.i],last=S.i==S.hands.length-1,f=FAMT[S.fid],h='<div class="stepno">Stage 3 &middot; '+f.title+' &middot; hand '+(S.i+1)+' of '+S.hands.length+'</div>';
 if(S.ph==0){h+='<h2>Look at the blocks</h2>'+hpic(n,52)+'<div>Made of: <span class="lhrec">'+recipe(n)+'</span></div><p style="color:#b9c9bd;font-size:15px">Say the recipe out loud once. Can you picture it as one shape? When you are ready, see its name.</p>'+
  '<div class="tnav">'+(S.i>0?'<button class="tbtn" onclick="lhStep(-1)">&larr; Back</button>':'<button class="tbtn" onclick="setView(\'lhf\',\''+S.fid+'\')">&larr; Cancel</button>')+'<button class="tgo" onclick="lhStep(1)">Show the name &rarr;</button></div>';}
 else{h+='<h2>Learn this hand</h2><div class="lhname">'+n+'</div>'+hpic(n,52)+'<div>Made of: <span class="lhrec">'+recipe(n)+'</span></div><p style="color:#b9c9bd;font-size:15px">One example of the hand. '+HM[n].d+'.</p><div>'+chips(n)+'<span class="lhch">Book page '+HM[n].pg+'</span></div>'+lalHtml(n,2)+hkBox(n)+
  '<div class="tnav"><button class="tbtn" onclick="lhStep(-1)">&larr; Back</button><button class="tgo" onclick="lhStep(1)">'+(last?'Take the quick test &rarr;':'Next hand &rarr;')+'</button></div>';}
 return h;}
function lhStep(d){var S=LHS;if(d>0){if(S.ph==0){S.ph=1;}else if(S.i>=S.hands.length-1){S.quiz=true;}else{S.i++;S.ph=0;}}else{if(S.ph==1){S.ph=0;}else if(S.i>0){S.i--;S.ph=1;}}renderView();window.scrollTo(0,0);}
function lhSpread(items){var a=shuf(items),t=0,i;while(t++<30){var ok=true;for(i=1;i<a.length;i++){if(a[i].n==a[i-1].n){ok=false;}}if(ok){break;}a=shuf(items);}return a;}
function lhBatchQuiz(){var S=LHS,items=[];S.hands.forEach(function(n){items.push({n:n,t:'name'});items.push({n:n,t:'pic'});});
 LHAFTER=function(){lhQuiz($('lhq'),lhSpread(items),{label:FAMT[S.fid].title,onEnd:function(res){lhBatchDone(res);}});};
 return '<div class="stepno">Stage 3 &middot; '+FAMT[S.fid].title+' &middot; quick test</div><h2>Quick test</h2><div id="lhq"></div>';}
function lhBatchDone(res){var S=LHS,h='<h2>Well done</h2><p>Here is how each hand went:</p>',got=0;
 S.hands.forEach(function(n){var ok=res[n]!==false;if(ok){got++;}MAST[n]={l:ok?1:0,d:now()+(ok?20*HR:10*MINU),t:now()};
  h+='<div class="lhrow"><span class="'+(ok?'ok':'no')+'">'+(ok?'&#10003;':'&#8635;')+'</span><b>'+n+'</b><span style="color:#b9c9bd">'+recipe(n)+'</span></div>';});
 saveDone();drawSide();
 h+='<p>'+(got==S.hands.length?'All right first time. ':'The ones marked &#8635; will come back for review in a few minutes. ')+'The others come back <b>tomorrow</b>. Each time you get a hand right on a separate day, it moves closer to its badge.</p><div class="tnav">';
 var nb=nextBatch(S.fid);if(nb.length){h+='<button class="tgo" onclick="lhStart(\''+S.fid+'\')">Learn the next '+nb.length+' hands &rarr;</button>';}
 else{var nf=nextFamWithNew();if(nf){h+='<button class="tgo" onclick="setView(\'lhf\',\''+nf+'\')">Next family: '+FAMT[nf].title+' &rarr;</button>';}}
 h+='<button class="tbtn" onclick="setView(\'lhf\',\''+S.fid+'\')">Back to '+FAMT[S.fid].title+'</button></div>';
 if(!nb.length){h+=playNudge(S.fid);}
 LHS={};$('tcard').innerHTML=h;}
function lhReviewView(){var due=dueList().slice(0,10);
 if(!due.length){return '<h2>Today&#39;s review</h2>'+lhDueBox()+'<div class="tnav"><button class="tbtn" onclick="setView(\'lh\')">&larr; Back to Learn the hands</button></div>';}
 var items=lhSpread(due.map(function(n){return {n:n,t:rndType(n)};}));
 LHAFTER=function(){lhQuiz($('lhq'),items,{label:'Review',onEnd:function(res){lhReviewDone(res,due);}});};
 return '<div class="stepno">Stage 3 &middot; Today&#39;s review</div><h2>Today&#39;s review</h2><div id="lhq"></div>';}
function lhReviewDone(res,due){var got=0,badges=[],weak=[];
 due.forEach(function(n){var m=MAST[n],ok=res[n]!==false;if(ok){got++;var nl=Math.min(3,m.l+1),d=nl==1?20*HR:nl==2?3*DAY:(m.l>=3?30*DAY:14*DAY);if(nl==3&&m.l<3){badges.push(n);}MAST[n]={l:nl,d:now()+d,t:now()};}
  else{weak.push(n);MAST[n]={l:Math.max(0,m.l-1),d:now()+10*MINU,t:now()};}});
 saveDone();drawSide();
 var h='<h2>Review finished</h2><p>You got <b>'+got+' of '+due.length+'</b> right first time.</p>';
 if(badges.length){h+='<p><span class="big pop">&#127941;</span></p><p>New badge'+(badges.length>1?'s':'')+':</p><div>'+badges.map(function(n){return '<span class="lbadge">&#127941; '+n+'</span>';}).join('')+'</div>';}
 if(weak.length){h+='<p>Have another look at these. They will come back soon:</p>'+weak.map(function(n){return '<div class="lhrow"><b>'+n+'</b><span style="color:#b9c9bd">'+recipe(n)+'</span></div>'+hpic(n,34)+lalHtml(n,1);}).join('');}
 h+=lhDueBox()+'<div class="tnav"><button class="tgo" onclick="setView(\'lh\')">Back to Learn the hands</button></div>';$('tcard').innerHTML=h;}
function lhEndSummary(res,back,again,pairsToo){var ok=0,tot=0,weak=[];Object.keys(res).forEach(function(n){tot++;if(res[n]){ok++;}else{weak.push(n);}});
 return '<h2>Practice finished</h2><p>'+ok+' of '+tot+' right first time. This practice is not recorded, so it never changes your badges.</p>'+(weak.length?'<p>Worth another look:</p>'+weak.map(function(n){return '<div class="lhrow"><b>'+n+'</b><span style="color:#b9c9bd">'+recipe(n)+'</span></div>'+hpic(n,34)+lalHtml(n,1);}).join(''):'')+
  '<div class="tnav"><button class="tgo" onclick="'+again+'">Again</button><button class="tbtn" onclick="'+back+'">Back</button></div>';}
function lhPracticeView(fid){var pool=(fid?famHands(fid):Object.keys(HM)).filter(function(n){return MAST[n];});
 if(pool.length<2){return '<h2>Practise</h2><p>Learn a few hands first, then you can practise them here.</p><div class="tnav"><button class="tbtn" onclick="setView(\'lh\')">&larr; Back</button></div>';}
 var items=[],i;for(i=0;i<Math.min(8,pool.length*2);i++){var n=pool[i%pool.length];items.push({n:n,t:rndType(n)});}items=lhSpread(shuf(items));
 LHAFTER=function(){lhQuiz($('lhq'),items,{label:'Practice (not recorded)',onEnd:function(res){$('tcard').innerHTML=lhEndSummary(res,"setView('"+(fid?'lhf':'lh')+"','"+(fid||'')+"')","setView('lhp','"+(fid||'')+"')");}});};
 return '<div class="stepno">Practice</div><h2>Practise</h2><div id="lhq"></div>';}
function lhMixView(){var pr=lhPairs();if(!pr.length){return '<h2>Mix-ups</h2><p>No mix-ups recorded yet. When you confuse two hands in a quiz, they will show up here for extra practice.</p><div class="tnav"><button class="tbtn" onclick="setView(\'lh\')">&larr; Back</button></div>';}
 var items=[];pr.forEach(function(x){items.push({n:x.a,t:'name',f:x.b});items.push({n:x.b,t:'pic',f:x.a});});items=lhSpread(items);
 LHAFTER=function(){lhQuiz($('lhq'),items,{label:'Mix-ups',onEnd:function(res){$('tcard').innerHTML=lhEndSummary(res,"setView('lh')","setView('lhm')")+'<div class="tnav" style="margin-top:6px">'+pr.slice(0,3).map(function(x){return '<button class="tbtn" style="font-size:13px" onclick="setView(\'lhc\',\''+jq(x.a+'||'+x.b)+'\')">Compare '+x.a+' and '+x.b+'</button>';}).join('')+'</div>';}});};
 return '<div class="stepno">Practice &middot; mix-ups</div><h2>Mix-ups</h2><p>These are hands you have confused. Each question puts a look-alike in the options.</p><div id="lhq"></div>';}
function lhSpeedView(){var pool=Object.keys(MAST).filter(function(n){return HM[n];});
 if(pool.length<3){return '<h2>Hand speed round</h2><p>Learn at least 3 hands first, then come back here to practise naming them fast.</p><div class="tnav"><button class="tbtn" onclick="setView(\'lh\')">&larr; Back</button></div>';}
 var items=[],p=shuf(pool.slice()),i;for(i=0;i<10;i++){items.push(p[i%p.length]);}
 LHAFTER=function(){lhSpeed($('lhq'),items,function(res){var ok=res.filter(function(r){return r.ok;}),avg=ok.length?(ok.reduce(function(a,r){return a+r.ms;},0)/ok.length/1000).toFixed(1):'-',miss=res.filter(function(r){return !r.ok;});markDone('x_lhs');
  $('tcard').innerHTML='<h2>Speed round finished</h2><p><b>'+ok.length+' of '+res.length+'</b> right within 3 seconds. Average on the right ones: <b>'+avg+' seconds</b>.</p>'+(miss.length?'<p>Missed or too slow:</p>'+miss.map(function(r){return '<div class="lhrow"><b>'+r.n+'</b><span style="color:#b9c9bd">'+recipe(r.n)+'</span></div>'+hpic(r.n,34);}).join(''):'<p>Perfect. You know these on sight.</p>')+
  '<p style="color:#9fb3a5;font-size:13px">Nothing here is recorded. The aim is to see the pattern and know the name without working it out.</p><div class="tnav"><button class="tgo" onclick="setView(\'lhs\')">Again</button><button class="tbtn" onclick="setView(\'lh\')">Back</button></div>';});};
 return '<div class="stepno">Practise &middot; speed round</div><h2>Hand speed round</h2><p>You get 3 seconds to name each hand. Go on instinct.</p><div id="lhq"></div>';}
function lhFamDrill(el,items,ids,onEnd){var k=0,res=[],t0=0,tm=null,answered=false,q=null;
 function show(){clearTimeout(tm);if(k>=items.length){onEnd(res);return;}var n=items[k],fs=(HM[n].f||[]).filter(function(f){return FAMT[f];}),ans=fs[rnd(fs.length)],wrong=shuf(ids.filter(function(f){return fs.indexOf(f)<0;})).slice(0,3),opts=shuf([ans].concat(wrong));
  q={n:n,ans:ans,fs:fs,opts:opts};answered=false;var o='';
  opts.forEach(function(f,i){o+='<button class="tbtn" data-i="'+i+'" onclick="lhFy('+i+')">'+FAMT[f].title+'</button>';});
  el.innerHTML='<div class="lsc"><span>Question '+(k+1)+' of '+items.length+'</span><span>3 seconds</span></div><div class="tbar"><i id="tbi"></i></div><div class="qbox"><div>Which book family is this hand in?</div>'+hpic(n,34)+'<div class="lho" id="lho">'+o+'</div></div><div id="lhfb"></div>';
  var b=$('tbi');b.style.width='100%';b.offsetWidth;b.style.transition='width 3s linear';b.style.width='0%';t0=performance.now();tm=setTimeout(function(){fin(-1,true);},3000);}
 function fin(i,slow){if(answered){return;}answered=true;clearTimeout(tm);var ok=i>=0&&q.fs.indexOf(q.opts[i])>=0;res.push({n:q.n,ok:ok,ms:slow?3000:Math.round(performance.now()-t0)});
  document.querySelectorAll('#lho [data-i]').forEach(function(e,j){e.style.pointerEvents='none';if(q.fs.indexOf(q.opts[j])>=0){e.classList.add('good');}});
  if(!ok&&i>=0){var bb=document.querySelector('#lho [data-i="'+i+'"]');if(bb){bb.classList.add('bad');}}
  if(ok){setTimeout(function(){k++;show();},650);}else{$('lhfb').innerHTML='<div class="fb no">'+(slow?'Too slow. ':'Not quite. ')+'<b>'+q.n+'</b> is in: '+q.fs.map(function(f){return FAMT[f].title;}).join(', ')+'.</div><div class="tnav"><button class="tgo" onclick="lhFyNext()">Next &rarr;</button></div>';}}
 window.lhFy=function(i){fin(i,false);};window.lhFyNext=function(){k++;show();};show();}
function lhFamView(){var ids=famOrder(),pool=Object.keys(HM).filter(function(n){return (HM[n].f||[]).some(function(f){return FAMT[f];});});
 var items=shuf(pool).slice(0,10);
 LHAFTER=function(){lhFamDrill($('lhq'),items,ids,function(res){var ok=res.filter(function(r){return r.ok;}),miss=res.filter(function(r){return !r.ok;});markDone('x_lhy');
  $('tcard').innerHTML='<h2>Which family? finished</h2><p><b>'+ok.length+' of '+res.length+'</b> right within 3 seconds.</p>'+(miss.length?'<p>Missed or too slow:</p>'+miss.map(function(r){return '<div class="lhrow"><b>'+r.n+'</b><span style="color:#b9c9bd">'+chips(r.n)+'</span></div>'+hpic(r.n,34);}).join(''):'<p>Perfect. You can place a hand on sight.</p>')+
  '<p style="color:#9fb3a5;font-size:13px">Nothing here is recorded. At the table the same skill picks your hand fast: glance at your tiles and think which family they fit.</p><div class="tnav"><button class="tgo" onclick="setView(\'lhy\')">Again</button><button class="tbtn" onclick="setView(\'lh\')">Back</button></div>';});};
 return '<div class="stepno">Practise &middot; which family?</div><h2>Which family?</h2><p>You see a finished hand and have 3 seconds to say which book family it belongs to. Some hands sit in several families; any of them counts.</p><div id="lhq"></div>';}
function lhNearView(){var items=[],i;for(i=0;i<6;i++){items.push({n:'rack'+i,t:'near'});}
 LHAFTER=function(){lhQuiz($('lhq'),items,{label:'Rack practice',onEnd:function(res){var ok=0;Object.keys(res).forEach(function(n){if(res[n]){ok++;}});markDone('x_lhn');
  $('tcard').innerHTML='<h2>Rack practice finished</h2><p>'+ok+' of 6 right first time. This is the real skill at the table: look at your tiles and see which hand they are closest to.</p><div class="tnav"><button class="tgo" onclick="setView(\'lhn\')">Another 6</button><button class="tbtn" onclick="setView(\'lh\')">Back</button></div>';}});};
 return '<div class="stepno">Practise &middot; rack practice</div><h2>Which hand is nearest?</h2><p>You get a real rack of 13 tiles. Which of these hands does the trainer rate highest for it?</p><div id="lhq"></div>';}
function lhRender(v,a){LHAFTER=null;
 if(v=='lh'){return lhOverview();}if(v=='lhf'){return lhFamily(a);}if(v=='lhh'){return lhHand(a);}if(v=='lhc'){return lhCompare(a);}
 if(v=='lhb'){if(!LHS.hands){return lhOverview();}return LHS.quiz?lhBatchQuiz():lhTeach();}
 if(v=='lhr'){return lhReviewView();}if(v=='lhp'){return lhPracticeView(a);}if(v=='lhm'){return lhMixView();}if(v=='lhs'){return lhSpeedView();}if(v=='lhn'){return lhNearView();}if(v=='lhy'){return lhFamView();}return lhOverview();}
"""


def data(T):
    """The book's families with their hand names, as JSON for the hub page."""
    import mj_book
    names = {h[0] for h in T.HANDS}
    out = []
    for f in mj_book.FAMILIES:
        out.append({"id": f[0], "title": f[1], "pages": f[2], "blurb": f[3], "hands": [n for n in f[4] if n in names]})
    return json.dumps(out).replace("</", "<\\/")
