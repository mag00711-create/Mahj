# (c) 2026 Chris B (Mag00711@gmail.com). All rights reserved.
"""The 'Choosing a hand' tutorial track: sort and tally the rack, ask the book's Short List questions,
keep two or three candidate hands. Used inside the Learn to play hub (mj_tutor.py)."""
import json

CSS = r"""
.rg{display:inline-flex;gap:2px;padding:3px;border-radius:8px;margin:3px 5px 3px 0;border:2px solid transparent;vertical-align:top}
.rg.s{border-color:#39ff6a;background:rgba(57,255,106,.10)}.rg.n{border-color:#ffb02e;background:rgba(255,176,46,.10)}
.rg.n.w{border-style:dashed}.rg.p{border-color:#5fb4ff;background:rgba(95,180,255,.10)}
.rk{margin:6px 0}.rk .sw1{cursor:pointer;display:inline-block;transition:transform .12s}.rk .sw1:hover{transform:translateY(-5px)}
.ctr{display:flex;gap:10px;flex-wrap:wrap;margin:8px 0}.ctr .c{border:2px solid;border-radius:10px;padding:4px 14px;font-size:15px;min-width:120px}
.ctr .c b{font-size:28px;margin-right:6px}.ctr .c.s{border-color:#39ff6a;color:#9bf5b3}.ctr .c.n{border-color:#ffb02e;color:#ffd08a}.ctr .c.p{border-color:#5fb4ff;color:#a9d6ff}
.shelf{display:flex;flex-wrap:wrap;gap:3px;margin:8px 0 2px}.shelf i{width:15px;height:34px;border-radius:3px;background:#4d8a5f;transition:opacity .7s,transform .7s,background .7s}
.shelf i.off{opacity:.10;transform:translateY(8px)}.shelf i.hot{background:#ffd54a}
.shn{color:#b9c9bd;font-size:14px}.shn b{color:#ffd54a;font-size:18px}
.qbox{background:#1d2c23;border:1px solid #4d6a57;border-radius:10px;padding:10px 14px;margin:8px 0}
.qbox .qq{font-size:18px;font-weight:700;color:#fff}.qbox .qh{color:#b9c9bd;font-size:14px;margin:2px 0 6px}
.qbox .yn{display:flex;gap:10px;margin:6px 0}.qbox .yn button{min-width:90px;font-size:17px}
.qdone{color:#9bf5b3;font-size:14px;margin:2px 0}.qdone .no{color:#c9b3b3}
.cands{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:8px;margin:8px 0}
.cands .cd{background:#2b3d31;border:2px solid #4d6a57;border-radius:10px;padding:8px 10px;color:#eee;cursor:pointer;text-align:left;font-size:16px}
.cands .cd small{display:block;color:#9fd3a8;font-size:12px}.cands .cd.sel{border-color:#39ff6a;background:#1f5a2e}
.cands .cd.top{border-color:#ffd54a}.cands .cd.hint{box-shadow:0 0 0 2px #ffd54a inset}
.shelf i{cursor:pointer}
.mhw{margin:4px 0}.mh{display:block;width:100%;text-align:left;background:#2b3d31;border:1px solid #4d6a57;border-radius:8px;padding:6px 10px;color:#eee;cursor:pointer;font-size:15px}
.mh small{display:block;color:#9fd3a8;font-size:12px}.mh:hover{border-color:#ffd54a}
.mex{background:#14211a;border-radius:8px;padding:6px 8px;margin:3px 0 6px}.mfh{margin:10px 0 2px;color:#ffd54a;font-size:16px}.mfh small{color:#b9c9bd;font-size:12px;font-weight:400}
.mt{display:inline-block;border-radius:5px;margin:1px}.mt.yes{outline:2px solid #39ff6a;background:rgba(57,255,106,.15)}.mt.no{opacity:.3;filter:grayscale(.7)}
.stk{position:sticky;top:0;z-index:3;background:#1d2c23;padding:4px 0 6px;border-bottom:1px solid #3a5443;margin-bottom:6px}
.cdr{background:#2b3d31;border:2px solid #4d6a57;border-radius:10px;margin:6px 0;padding:6px 10px}.cdr.sel{border-color:#39ff6a;background:#1f5a2e}.cdr.top{border-color:#ffd54a}.cdr.hint{box-shadow:0 0 0 2px #ffd54a inset}
.cdh{display:flex;align-items:center;gap:10px}.cdt{flex:1;text-align:left;background:none;border:0;color:#eee;font-size:16px;cursor:pointer;padding:2px 0}.cdt small{display:block;color:#9fd3a8;font-size:12px}
.kp{background:#1f5a2e;color:#fff;border:2px solid #39ff6a;border-radius:8px;padding:6px 14px;font-size:15px;cursor:pointer}.cdx{overflow-x:auto}
.plbox .tbtn.on{border-color:#39ff6a;background:#1f5a2e}.plbox{margin:6px 0 4px;padding:8px 10px;background:#1d2c23;border:1px solid #3a5443;border-radius:8px}
.modes{display:flex;gap:8px;margin:4px 0 8px}.modes .tbtn.on,.spd .tbtn.on{border-color:#39ff6a;background:#1f5a2e}
.famp{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:6px;margin:6px 0}
.famp div{background:#1d2c23;border:1px solid #3a5443;border-radius:8px;padding:5px 9px;font-size:13px}.famp b{color:#ffd54a}
"""

JS = r"""
var ALLC=[];['B','C','O'].forEach(function(s){for(var n=1;n<=9;n++){ALLC.push(n+s);}});ALLC=ALLC.concat(['E','S','W','N','RD','GD','WD']);
function sortRack(a){return a.slice().sort(function(x,y){return ALLC.indexOf(x)-ALLC.indexOf(y);});}
function tally(rack){var c={};rack.forEach(function(t){c[t]=(c[t]||0)+1;});var sets=[],pairs=[],near=[],single=[],a,b,d,n;
 ALLC.forEach(function(t){while(c[t]>=3){sets.push({k:'pung',t:[t,t,t]});c[t]-=3;}});
 SU.forEach(function(s){for(n=1;n<=7;n++){a=n+s;b=(n+1)+s;d=(n+2)+s;while(c[a]>0&&c[b]>0&&c[d]>0){sets.push({k:'chow',t:[a,b,d]});c[a]--;c[b]--;c[d]--;}}});
 ALLC.forEach(function(t){if(c[t]>=2){pairs.push({k:'pair',t:[t,t]});c[t]-=2;}});
 SU.forEach(function(s){for(n=1;n<=8;n++){a=n+s;b=(n+1)+s;if(c[a]>0&&c[b]>0){near.push({k:'near',t:[a,b],weak:(n==1||n==8)});c[a]--;c[b]--;}}
  for(n=1;n<=7;n++){a=n+s;d=(n+2)+s;if(c[a]>0&&c[d]>0){near.push({k:'near',t:[a,d],weak:true});c[a]--;c[d]--;}}});
 ALLC.forEach(function(t){while(c[t]>0){single.push(t);c[t]--;}});
 return {sets:sets,pairs:pairs,near:near,single:single};}
function rackGroups(rack,h,clickable){var y=tally(rack),o='',idx={};rack.forEach(function(t,i){(idx[t]=idx[t]||[]).push(i);});
 function tl(c){var i=idx[c].shift();return clickable?'<span class="sw1" onclick="chSwap('+i+')">'+T(c,h)+'</span>':T(c,h);}
 function grp(list,cls){list.forEach(function(g){o+='<span class="rg '+cls+(g.weak?' w':'')+'">'+g.t.map(tl).join('')+'</span>';});}
 grp(y.sets,'s');grp(y.near,'n');grp(y.pairs,'p');
 if(y.single.length){o+='<span class="rg">'+y.single.map(tl).join('')+'</span>';}
 return '<div class="rk">'+o+'</div>';}
function ctrHtml(rack){var y=tally(rack),wk=y.near.filter(function(g){return g.weak;}).length;return '<div class="ctr"><span class="c s"><b>'+y.sets.length+'</b>Sets</span><span class="c n"><b>'+y.near.length+'</b>Near-sets'+(wk?'<small style="display:block;font-size:11px;color:#ffd08a">'+wk+' dashed: only one tile finishes it</small>':'')+'</span><span class="c p"><b>'+y.pairs.length+'</b>Pairs</span></div>';}
function chDeal(){var d=CHD.deals,i;do{i=rnd(d.length);}while(i===window.LASTD&&d.length>1);window.LASTD=i;return d[i];}
/* ---- the six questions, in the order of the book's Short List */
function longestRun(rack){var best=0;SU.forEach(function(s){var h={};rack.forEach(function(t){if(su(t)==s){h[num(t)]=1;}});var r=0;for(var n=1;n<=9;n++){if(h[n]){r++;if(r>best){best=r;}}else{r=0;}}});return best;}
function cntOf(rack,f){return rack.filter(f).length;}
function cw(n,need,what){return 'You have '+n+' '+what+(n==1?'':'s')+'. You need '+need+' or more.';}
var QS=[
 {id:'pungs',q:'Do you have two or more pungs?',h:'Count the green boxes made of three identical tiles.',
  f:function(rk,y){var n=y.sets.filter(function(s){return s.k=='pung';}).length;return {a:n>=2,w:cw(n,2,'pung')};}},
 {id:'runs',q:'Do you have five or more tiles in a row in one suit?',h:'Like 2-3-4-5-6 of Bamboo. Count the numbers in the longest row of one suit. Gaps stop the row.',
  f:function(rk,y){var n=longestRun(rk);return {a:n>=5,w:'Your longest row in one suit is '+n+' tile'+(n==1?'':'s')+'. You need 5 or more.'};}},
 {id:'chows',q:'Do you have three or more groups that run in a row?',h:'Count your chows (green boxes) and your near-sets like 4-5 or 4-6 (amber boxes) together.',
  f:function(rk,y){var n=y.sets.filter(function(s){return s.k=='chow';}).length,m=y.near.length;return {a:n+m>=3,w:'You have '+n+' chow'+(n==1?'':'s')+' and '+m+' near-set'+(m==1?'':'s')+', which makes '+(n+m)+'. You need 3 or more.'};}},
 {id:'pairs',q:'Do you have three or more pairs?',h:'Count the blue boxes: two the same.',
  f:function(rk,y){var n=y.pairs.length;return {a:n>=3,w:cw(n,3,'pair')};}},
 {id:'winds',q:'Do you have three or more wind tiles?',h:'Count every East, South, West and North tile together, even single ones.',
  f:function(rk){var n=cntOf(rk,function(t){return /^[ESWN]$/.test(t);});return {a:n>=3,w:cw(n,3,'wind tile')};}},
 {id:'dragons',q:'Do you have two or more dragon tiles?',h:'Count every Red, Green and White dragon together, even single ones.',
  f:function(rk){var n=cntOf(rk,function(t){return /D$/.test(t);});return {a:n>=2,w:cw(n,2,'dragon tile')};}}];
var FAMP=(window.FAMP||{});
function famRec(id,ok){var f=FAMP[id]||[0,0];f[0]++;if(ok){f[1]++;}FAMP[id]=f;saveDone();}
function famProg(){var h='';QS.forEach(function(q){var f=FAMP[q.id]||[0,0],t=(CHD.fams.filter(function(x){return x.id==q.id;})[0]||{}).title||q.id;
 h+='<div><b>'+t+'</b><br>'+(f[0]?f[1]+' of '+f[0]+' answered right':'not tried yet')+'</div>';});return '<div class="famp">'+h+'</div>';}
function shelfHtml(){return '<div class="shelf" id="shelf">'+CHD.hands.map(function(h,i){return '<i data-i="'+i+'" title="'+h.n.replace(/"/g,'')+'"></i>';}).join('')+'</div><div class="shn" id="shn"></div><div class="shn" id="shs">Tap a bar to see which hand it is.</div>';}
function shelfSet(Y,all){var n=0,anyY=false;Object.keys(Y).forEach(function(k){if(Y[k]===true){anyY=true;}});
 document.querySelectorAll('#shelf i').forEach(function(e){var h=CHD.hands[e.getAttribute('data-i')];
  var iy=h.f.some(function(x){return Y[x]===true;}),ino=h.f.some(function(x){return Y[x]===false;});var on=iy||(!ino&&!(all&&anyY));
  e.classList.toggle('off',!on);if(on){n++;}});
 var s=$('shn');if(s){s.innerHTML='<b>'+n+'</b> of '+CHD.hands.length+' hands still on the shelf';}return n;}
function litList(Y,all){var anyY=false;Object.keys(Y).forEach(function(k){if(Y[k]===true){anyY=true;}});
 return CHD.hands.filter(function(h){var iy=h.f.some(function(x){return Y[x]===true;}),ino=h.f.some(function(x){return Y[x]===false;});return iy||(!ino&&!(all&&anyY));});}
/* ---- the whole routine on one card. o: mode 'watch'|'guided', stage 'funnel'|'cand'|'all', done(fn) */
function drillUI(el,deal,o){var rack=sortRack(deal.rack),y=tally(rack),Y={},qi=0,hinted=false,wrongOnce=false,alive=true;
 var top=deal.top.map(function(x){return x[0];});
 function live(){return alive&&document.body.contains(el);}
 function frame(inner){el.innerHTML='<div class="lab2">Your 13 tiles, sorted</div>'+rackGroups(rack,50)+ctrHtml(rack)+shelfHtml()+'<div id="dq">'+inner+'</div>';shelfSet(Y,qi>=QS.length);$('shelf').onclick=function(ev){var b=ev.target.closest('i');if(b){var h=CHD.hands[b.getAttribute('data-i')];$('shs').innerHTML='<b>'+h.n+'</b> (book page '+h.pg+')';}};}
 function doneList(){var h='';QS.slice(0,qi).forEach(function(q){h+='<div class="qdone">'+(Y[q.id]?'&#10003; ':'&#10007; ')+'<span class="'+(Y[q.id]?'':'no')+'">'+q.q.replace(/\?$/,'')+': '+(Y[q.id]?'yes':'no')+'</span></div>';});return h;}
 function ask(){if(!live()){return;}var q=QS[qi],r=q.f(rack,y);
  var h=doneList()+'<div class="qbox"><div class="qq">'+(qi+1)+' of '+QS.length+'. '+q.q+'</div><div class="qh">'+G(q.h)+'</div><div id="qa"></div>';
  if(o.mode=='guided'){h+='<div class="yn"><button class="tgo" onclick="qAns(true)">Yes</button><button class="tgo" onclick="qAns(false)">No</button><button class="tbtn" onclick="qHint()">Show me how</button></div><div id="qfb"></div>';}
  else{h+='<div id="qfb"></div>';}
  $('dq').innerHTML=h+'</div>';
  if(o.mode=='watch'){setTimeout(function(){if(!live()){return;}$('qfb').innerHTML='<div class="fb ok">'+r.w+' So the answer is <b>'+(r.a?'yes':'no')+'</b>.</div>';
    setTimeout(function(){record(q,true);},W(1000));},W(1400));}
  window.qAns=function(v){if(v===r.a){$('qfb').innerHTML='<div class="fb ok"><span class="pop">&#127881; Yes!</span> '+r.w+'</div>';record(q,!wrongOnce&&!hinted);}
   else{wrongOnce=true;$('qfb').innerHTML='<div class="fb no">Not quite. '+r.w+' Count the boxes above and try the other button.</div>';}};
  window.qHint=function(){hinted=true;$('qfb').innerHTML='<div class="fb ok">'+r.w+' So the answer is <b>'+(r.a?'yes':'no')+'</b>.</div>';};}
 function record(q,ok){if(!live()){return;}var r=q.f(rack,y);Y[q.id]=r.a;if(o.mode=='guided'&&o.stage!='cand'){famRec(q.id,ok);}wrongOnce=false;hinted=false;qi++;
  var all=qi>=QS.length;shelfSet(Y,all);setTimeout(function(){if(!live()){return;}if(all){afterFunnel();}else{ask();}},o.mode=='watch'?W(500):1200);}
 function famName(id){var f=CHD.fams.filter(function(x){return x.id==id;})[0];return f?f.title:id;}
 function handCard(i,extra){var h=CHD.hands[i];return '<div class="mhw"><button class="mh" data-i="'+i+'"><b>'+h.n+'</b><small>book page '+h.pg+(extra||'')+'</small><small>'+h.d+'</small></button><div class="mhx" id="mhx'+i+'"></div></div>';}
 function matchPanel(){var yes=QS.filter(function(q){return Y[q.id]===true;}),lit=litList(Y,true),seen={},h='<div class="qbox"><div class="qq">What the questions found</div>';
  if(!yes.length){h+='<div class="qh">None of the questions gave a clear yes, so no single family stands out. Here are the hands that suit your tiles best.</div>';
   var nm=deal.top.slice(0,8).map(function(x){return x[0];}),idx=[];CHD.hands.forEach(function(x,i){if(nm.indexOf(x.n)>=0){idx.push(i);}});
   h+=idx.map(function(i){return handCard(i);}).join('');}
  else{h+='<div class="qh">You said yes to <b>'+yes.map(function(q){return famName(q.id);}).join('</b> and <b>')+'</b>. Turn to these parts of the book. Tap a hand to see what it looks like.</div>';
   yes.forEach(function(q){var ids=[];CHD.hands.forEach(function(x,i){if(x.f.indexOf(q.id)>=0&&!seen[i]){ids.push(i);seen[i]=1;}});
    h+='<h4 class="mfh">'+famName(q.id)+' <small>'+ids.length+' hand'+(ids.length==1?'':'s')+' left'+'</small></h4>';
    h+=ids.slice(0,6).map(function(i){return handCard(i);}).join('');
    if(ids.length>6){h+='<div class="mmore" id="mm_'+q.id+'" style="display:none">'+ids.slice(6).map(function(i){return handCard(i);}).join('')+'</div><button class="tbtn" onclick="this.style.display=\'none\';$(\'mm_'+q.id+'\').style.display=\'block\'">Show all '+ids.length+'</button>';}});}
  return h+'</div>';}
 function exHtml(i){var h=CHD.hands[i];return '<div class="mex">'+h.g.map(function(g){return GR(g.join(' '),'',38);}).join('')+'<div class="shn">One example of this hand. Many hands let you choose the suit or numbers.</div></div>';}
 function wireMatch(){var q=$('dq');q.onclick=function(ev){var b=ev.target.closest('.mh');if(!b){return;}var i=b.getAttribute('data-i'),x=$('mhx'+i);if(x.innerHTML){x.innerHTML='';}else{x.innerHTML=exHtml(i);}};};
 function afterFunnel(){if(!live()){return;}$('dq').innerHTML=doneList();
  if(o.stage=='funnel'){$('dq').insertAdjacentHTML('beforeend',matchPanel()+'<div class="fb ok">That is the shortlist. In the next lesson you will compare these hands with your tiles and keep two or three.</div>');wireMatch();if(o.done){o.done(true);}return;}
  if(o.stage=='all'){$('dq').insertAdjacentHTML('beforeend',matchPanel());wireMatch();}
  cands();}
 function heldMask(order){var c={};rack.forEach(function(t){c[t]=(c[t]||0)+1;});return order.map(function(t){if(c[t]>0){c[t]--;return true;}return false;});}
 function tilesRow(order,h){var m=heldMask(order);return order.map(function(t,i){return '<span class="mt '+(m[i]?'yes':'no')+'">'+T(t,h)+'</span>';}).join('');}
 function cands(){var lit=litList(Y,true).map(function(h){return h.n;}),pool=deal.top.slice(),chosen=[];
  pool.forEach(function(x){if(lit.indexOf(x[0])>=0&&chosen.length<8){chosen.push(x);}});
  pool.forEach(function(x){if(chosen.length<8&&chosen.indexOf(x)<0){chosen.push(x);}});
  var cs=shuf(chosen.slice()),sel=[],best=deal.top.slice(0,3).map(function(x){return x[0];});
  var hd='<div class="qbox"><div class="stk"><div class="qh" style="margin:0">Your tiles</div>'+rackGroups(rack,34)+'</div><div class="qq">Keep two or three hands to aim for</div>'+
   '<div class="qh">Tap a hand to see its tiles. <span class="mt yes" style="padding:0 4px">Lit tiles</span> are ones you already hold, dim tiles are still needed. Press <b>Keep</b> on the two or three that look closest.</div><div id="cands">';
  cs.forEach(function(x,k){var h=CHD.hands.filter(function(z){return z.n==x[0];})[0]||{pg:0,d:''},m=heldMask(x[2]),c=m.filter(function(v){return v;}).length;
   hd+='<div class="cdr" data-n="'+x[0].replace(/"/g,'&quot;')+'"><div class="cdh"><button class="cdt" data-k="'+k+'"><b>'+x[0]+'</b><small>book page '+h.pg+' &middot; you hold '+c+' of '+x[2].length+' tiles</small></button><button class="kp" data-k="'+k+'">Keep</button></div><div class="cdx" id="cdx'+k+'"></div></div>';});
  hd+='</div>';
  if(o.mode=='guided'){hd+='<div class="yn"><button class="tgo" id="ckb" disabled>Check my picks</button><button class="tbtn" id="hnb">Show me a hint</button></div>';}
  $('dq').insertAdjacentHTML('beforeend',hd+'<div id="cfb"></div></div>');
  function row(n){return document.querySelector('#cands .cdr[data-n="'+n.replace(/"/g,'\\"')+'"]');}
  function setKeep(k,on){var r=document.querySelector('#cands .cdr:nth-child('+(k+1)+')');if(r){r.classList.toggle('sel',on);r.querySelector('.kp').textContent=on?'Kept ✓':'Keep';}}
  function verdict(names){var got=best.filter(function(n){return names.indexOf(n)>=0;});
   var tl=deal.top.slice(0,3).map(function(x){return '<b>'+x[0]+'</b> ('+Math.round(x[1]*100)+'% chance)';}).join(', ');
   var m=got.length?'You kept '+got.length+' of the trainer\'s top three.':'None of the trainer\'s top three were in your picks this time.';
   $('cfb').innerHTML='<div class="fb '+(got.length?'ok':'no')+'">'+m+' The trainer rates these highest for this deal: '+tl+'.</div>';
   best.forEach(function(n){var r=row(n);if(r){r.classList.add('top');}});if(o.done){o.done(got.length>0);}}
  if(o.mode=='watch'){setTimeout(function(){if(!live()){return;}var names=best.filter(function(n){return row(n);}).slice(0,3);if(names.length<2){names=cs.slice(0,2).map(function(x){return x[0];});}
    names.forEach(function(n){var r=row(n);if(r){r.classList.add('sel');r.querySelector('.kp').textContent='Kept ✓';var k=+r.querySelector('.kp').getAttribute('data-k');$('cdx'+k).innerHTML='<div class="rk">'+tilesRow(cs[k][2],34)+'</div>';}});
    setTimeout(function(){verdict(names);},W(1600));},W(1500));return;}
  var open=-1;$('cands').onclick=function(ev){
   var kp=ev.target.closest('.kp'),ct=ev.target.closest('.cdt');
   if(kp&&$('ckb').style.display!='none'){var k=+kp.getAttribute('data-k'),n=cs[k][0],p=sel.indexOf(n);if(p>=0){sel.splice(p,1);setKeep(k,false);}else if(sel.length<3){sel.push(n);setKeep(k,true);}$('ckb').disabled=sel.length<2;return;}
   if(ct){var k=+ct.getAttribute('data-k');if(open>=0){$('cdx'+open).innerHTML='';}
    if(open==k){open=-1;return;}open=k;var h=CHD.hands.filter(function(z){return z.n==cs[k][0];})[0]||{d:''};
    $('cdx'+k).innerHTML='<div class="shn" style="margin:4px 0">'+h.d+'</div><div class="rk">'+tilesRow(cs[k][2],34)+'</div><div class="shn">One way to finish this hand with your tiles.</div>';}};
  $('hnb').onclick=function(){var pr=CHD.hands.reduce(function(m,h){m[h.n]=h.a;return m;},{});
   cs.map(function(x,k){return {k:k,a:pr[x[0]]||0};}).sort(function(a,b){return b.a-a.a;}).slice(0,3).forEach(function(z){var r=document.querySelector('#cands .cdr:nth-child('+(z.k+1)+')');if(r){r.classList.add('hint');}});
   $('cfb').innerHTML='<div class="fb ok">The gold outlines are the easiest of these in general. Check them against your tiles.</div>';};
  $('ckb').onclick=function(){this.style.display='none';$('hnb').style.display='none';verdict(sel);};}
 el.__stop=function(){alive=false;};
 if(o.stage=='cand'){QS.forEach(function(q){Y[q.id]=q.f(rack,y).a;});qi=QS.length;frame('');afterFunnel();return;}
 frame('');ask();}
/* ---- the lessons of this track */

function isStd(tl){var c={};tl.forEach(function(t){c[t]=(c[t]||0)+1;});
 function rec(pair){var k=null,i;for(i=0;i<ALLC.length;i++){if(c[ALLC[i]]>0){k=ALLC[i];break;}}
  if(k===null){return pair;}
  if(c[k]>=3){c[k]-=3;var r=rec(pair);c[k]+=3;if(r){return true;}}
  if(!pair&&c[k]>=2){c[k]-=2;var r2=rec(true);c[k]+=2;if(r2){return true;}}
  if(/^[1-7][BCO]$/.test(k)){var n=parseInt(k),s=k.slice(-1),a=(n+1)+s,b=(n+2)+s;if(c[a]>0&&c[b]>0){c[k]--;c[a]--;c[b]--;var r3=rec(pair);c[k]++;c[a]++;c[b]++;if(r3){return true;}}}
  return false;}
 return rec(false);}
function waitsOf(rack){var out=[],c={};rack.forEach(function(t){c[t]=(c[t]||0)+1;});ALLC.forEach(function(t){if((c[t]||0)<4&&isStd(rack.concat([t]))){out.push(t);}});return out;}
function genWait(){var tries,i;for(tries=0;tries<300;tries++){var cnt={},tl=[],ok=true;
  function add(t){cnt[t]=(cnt[t]||0)+1;if(cnt[t]>4){ok=false;}tl.push(t);}
  for(i=0;i<4&&ok;i++){if(Math.random()<.25){var t=pick(ALLC);add(t);add(t);add(t);}else{var s=pick(SU),n=1+rnd(7);add(n+s);add((n+1)+s);add((n+2)+s);}}
  var pt=pick(ALLC);add(pt);add(pt);if(!ok){continue;}
  tl.splice(rnd(tl.length),1);var w=waitsOf(tl);if(w.length>=1&&w.length<=3){return {rack:sortRack(tl),waits:w};}}
 return {rack:['2B','3B','4B','5C','5C','5C','6O','7O','8O','9B','9B','GD','GD'],waits:['GD']};}
var CHL=[{id:'x_c0',t:'Hand shapes'},{id:'x_c1',t:'Sort and tally'},{id:'x_c6',t:'What finishes it?'},{id:'x_c2',t:'Ask the questions'},{id:'x_c3',t:'Keep two or three'},{id:'x_c4',t:'Practice'},{id:'x_c5',t:'Now play'}];
var MAINL=LESSONS;
var WSP=1.3;function W(ms){return Math.round(ms*WSP);}
function chSpeed(v){WSP=v;document.querySelectorAll('.spd button').forEach(function(b){b.classList.toggle('on',parseFloat(b.getAttribute('data-v'))===v);});}
function openTrack(){LESSONS=CHL;var i=CHL.findIndex(function(l){return !isDone(l.id);});if(i<0){i=0;}openLesson(i);}
function chBox(id){return '<div id="'+id+'"></div>';}
var CHD_BUILD={

 x_c6:function(){var right=0,N=3,cur=null,sel={};
  window.wkNew=function(){cur=genWait();window.__cur=cur;sel={};var dec=[];cur.waits.forEach(function(w){var n=parseInt(w),s=w.slice(-1);[-2,-1,1,2].forEach(function(d){var c=(n+d)+s;if(n>0&&n+d>=1&&n+d<=9&&cur.waits.indexOf(c)<0&&dec.indexOf(c)<0&&/^[1-9][BCO]$/.test(w)){dec.push(c);}});});
   shuf(ALLC.slice()).forEach(function(c){if(dec.length<6&&cur.waits.indexOf(c)<0&&dec.indexOf(c)<0){dec.push(c);}});
   cur.opts=shuf(cur.waits.concat(dec.slice(0,Math.max(4,8-cur.waits.length))));
   $('wq').innerHTML='<div class="lab2">Your 13 tiles</div><div class="tiles">'+cur.rack.map(function(t){return T(t,50);}).join('')+'</div><p>Tap <b>every</b> tile that would finish this hand, then press Check.</p><div class="tiles" id="wo">'+cur.opts.map(function(c,i){return '<span class="mt" data-c="'+c+'" style="cursor:pointer;padding:2px" onclick="wkTog(\''+c+'\')">'+T(c,50)+'</span>';}).join('')+'</div><p><button class="tgo" id="wkc" onclick="wkCheck()">Check</button></p><div id="wfb"></div>';};
  window.wkTog=function(c){if(window.__wkdone){return;}sel[c]=!sel[c];document.querySelectorAll('#wo .mt').forEach(function(e){e.classList.toggle('yes',!!sel[e.getAttribute('data-c')]);});};
  window.wkCheck=function(){if(window.__wkdone){return;}var chosen=Object.keys(sel).filter(function(k){return sel[k];}),ok=chosen.length===cur.waits.length&&cur.waits.every(function(w){return sel[w];});window.__wkdone=true;
   var list=cur.waits.map(function(w){return T(w,40);}).join(' ');var n=cur.waits.length;
   var why=n==1?'Only one tile finishes it, so this is a weak wait.':n==2?'Two different tiles finish it, which is a good wait.':'Three different tiles finish it, which is a strong wait.';
   if(ok){right++;$('sc').innerHTML=right+' / '+N;$('wfb').innerHTML='<div class="fb ok"><span class="pop">&#127881; Right!</span> '+why+'<div class="tiles">'+list+'</div></div>';if(right>=N){allow();}else{setTimeout(function(){window.__wkdone=false;wkNew();},2600);}}
   else{$('wfb').innerHTML='<div class="fb no">Not quite. These finish it:<div class="tiles">'+list+'</div>'+why+'</div><p><button class="tbtn" onclick="window.__wkdone=false;wkNew()">Try another</button></p>';}};
  return [S_show('Tiles that finish a hand','When your hand is one tile away from winning, it is <b>waiting</b>. Count how many <b>different</b> tiles would finish it. <b>Two or three is much better than one</b>, because there are more tiles you can draw or pick up.'+
    '<p>Example: with 2-3 of Bamboo in your hand, a 1 or a 4 finishes the set. With 1-2, only a 3 does.</p><p>Next you will look at some hands that are one tile away and find every tile that finishes them.</p>'),
   {gate:true,html:function(){return '<h2>What finishes it?</h2><p>Get <b>3 right</b> to finish.</p><div class="score" id="sc"></div><div id="wq"></div>';},after:function(){window.__wkdone=false;wkNew();}}];},
 x_c0:function(){
  var A=GR('2B 3B 4B')+GR('5C 5C 5C')+GR('6O 7O 8O')+GR('RD RD RD')+GR('9B 9B'),
      B=GR('1B 1B')+GR('3C 3C')+GR('5O 5O')+GR('7B 7B')+GR('9C 9C')+GR('E E')+GR('RD RD'),
      C=GR('1B 2B 3B 4B 5B 6B 7B 8B 9B')+GR('E S W N')+GR('5C 5C'),
      D=GR('E S W N')+GR('RD GD WD')+GR('1B 1B 9B 1C 9C 1O 9O');
  return [
  S_show('Hands come in different shapes','Before choosing a hand, it helps to know what hands look like. Most are <b>four sets and a pair</b>, but the book has other shapes too. Here are four.'+
   '<h3>1. Four sets and a pair</h3><p>The plain hand most people picture. Most hands in the book are built like this, for example Ordinary Mah Jong and Chow Chow.</p>'+A+
   '<h3>2. Seven pairs</h3><p>No sets at all, just pairs. Examples: Knitting and Seven Twins.</p>'+B),
  S_show('More shapes','<h3>3. A long run with winds</h3><p>A row of 1 to 9 in one suit, plus single winds and a pair. Examples: Wriggly Snake and Greta\'s Garden.</p>'+C+
   '<h3>4. One of each</h3><p>Lots of different single tiles and one pair. Example: Unique Wonder.</p>'+D+
   '<p>The book tells you the shape of every hand, so you never have to guess. You can see them all grouped in the <b>Book of hands</b>.</p>'),
  S_choose('Which shape is this?'+GR('1C 2C 3C')+GR('4O 5O 6O')+GR('9B 9B 9B')+GR('GD GD GD')+GR('2B 2B'),[{txt:'Four sets and a pair',ok:true},{txt:'Seven pairs',why:'There are only two pairs here. Look for the sets of three.'},{txt:'One of each',why:'These tiles come in groups, so it is not a one-of-each hand.'}],'Count the groups of three.'),
  S_choose('Which shape is this?'+GR('2C 2C')+GR('4C 4C')+GR('6C 6C')+GR('8C 8C')+GR('3O 3O')+GR('5O 5O')+GR('N N'),[{txt:'Seven pairs',ok:true},{txt:'Four sets and a pair',why:'There are no sets of three here, only pairs.'},{txt:'A long run with winds',why:'There is no long row here.'}],'Count the pairs.'),
  S_choose('Which shape is this?'+GR('E S W N')+GR('RD GD WD')+GR('1B 9B 1C 9C 1O 9O 1B'),[{txt:'One of each',ok:true},{txt:'Seven pairs',why:'Almost all of these tiles are single. Only one pair.'},{txt:'Four sets and a pair',why:'There are no sets here, just different single tiles.'}],'Mostly single tiles.')];},
 x_c1:function(){var d=chDeal(),cur=shuf(d.rack.slice()),swaps=0;
  window.chSwap=function(i){var sorted=sortRack(cur);var old=sorted[i];var bag=ALLC.filter(function(c){return c!=old&&cur.filter(function(x){return x==c;}).length<4;});
   var nw=pick(bag);var k=cur.indexOf(old);cur[k]=nw;swaps++;paint();if(swaps>=3){allow();}};
  function paint(){var b=$('chr');if(b){b.innerHTML=rackGroups(sortRack(cur),56,true)+ctrHtml(cur)+'<p class="shn">'+(swaps<3?'Swaps so far: '+swaps+' of 3':'Nice. You can carry on.')+'</p>';}}
  return [
  {gate:true,html:function(){return '<h2>Step one: sort</h2><p>When the tiles are dealt they are in a jumble. First <b>sort them</b>: Bamboo, then Character, then Circle, then winds, then dragons, each in number order. Like sorting a hand of cards. The game does this for you with its Auto sort switch, but sorting by eye is how you start to see what you hold.</p><div id="chs"></div><p><button class="tgo" onclick="chSort()">Sort them</button></p>';},
   after:function(c){var t=$('chs');t.innerHTML='<div class="lab2">Dealt</div><div class="tiles">'+cur.map(function(x){return T(x,50);}).join('')+'</div>';
    window.chSort=function(){t.innerHTML='<div class="lab2">Sorted</div><div class="tiles">'+sortRack(cur).map(function(x){return T(x,50);}).join('')+'</div>';allow();};}},
  {html:function(){return '<h2>Step two: tally</h2>'+G('<p>Now count what you have. Look for three kinds of groups. Most hands are built from <b>4 sets and 1 pair</b>, but not all of them, as you saw in the last lesson.</p>')+rackGroups(sortRack(d.rack),54)+ctrHtml(d.rack)+
    '<ul class="steps5"><li><b style="color:#39ff6a">Sets</b> (green): three the same, or three in a row. Already finished.</li><li><b style="color:#ffb02e">Near-sets</b> (amber): two tiles that could become a chow, like 4-5 or 4-6 of one suit. One tile away. A <b>dashed</b> box is a weak one: only a single tile finishes it (more on that next).</li><li><b style="color:#5fb4ff">Pairs</b> (blue): two the same. You need one for the end, and a pair can also grow into a pung.</li></ul><p style="color:#9fb3a5;font-size:14px">This counter is a simple guide. It always shows the biggest groups it can find.</p>';}},
  {html:function(){function fin(near,list){return '<div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:6px 0">'+GR(near,'',46)+'<span style="color:#b9c9bd">needs</span>'+list.map(function(c){return '<span class="mt yes">'+T(c,46)+'</span>';}).join('')+'</div>';}
   return '<h2>Not all near-sets are equal</h2>'+G('<p>The <b>[[terminals]]</b> are the 1s and 9s. They sit at the edge of a suit, and that makes them harder to use. A 1 can only be in 1-2-3. A 9 can only be in 7-8-9.</p>')+
   '<p>Look at what finishes each near-set:</p>'+fin('2B 3B',['1B','4B'])+fin('1B 2B',['3B'])+fin('8B 9B',['7B'])+fin('4B 6B',['5B'])+
   '<p>A middle pair like 2-3 can be finished by <b>two different tiles</b>, so there can be up to <b>8</b> of them left to draw. An edge pair like 1-2, or a gap like 4-6, has only <b>one</b> tile, so at most <b>4</b>. Waiting on one tile is much harder.</p>'+
   '<p>That is why hands full of 1s and 9s, like Unique Wonder, are usually harder to win. The tally counter shows these weak near-sets with a <b>dashed</b> box.</p>';}},
  S_choose('Which is easier to finish: 2-3 of Bamboo, or 8-9 of Bamboo?',[{txt:'2-3 (a 1 or a 4 finishes it)',ok:true},{txt:'8-9',why:'8-9 is at the edge. Only a 7 finishes it, because there is no 10.'},{txt:'They are the same',why:'2-3 has two finishing tiles. 8-9 has only one.'}],'The middle one has two ways to finish.'),
  S_choose('You hold 4 and 6 of Circle. How many different tiles finish it?',[{txt:'One (the 5)',ok:true},{txt:'Two',why:'A gap like 4-6 needs exactly the 5 in the middle.'},{txt:'Three',why:'Only the 5 fits in the gap.'}],'A gap has just one finishing tile.'),
  {gate:true,html:function(){return '<h2>Try it yourself</h2><p>Tap any tile to throw it away and draw a new one at random. Watch the counter change. <b>Swap three tiles.</b></p><div id="chr"></div>';},after:function(c){paint();}}];},
 x_c2:function(){var d=chDeal();
  return [
  S_show('Which hand? Ask questions','There are 84 hands in the book. You cannot check them all. Instead, ask a few quick questions about your sorted tiles. The book calls this its <b>Short List</b>. Each answer sends you to a small group of hands, called a <b>family</b>.'+
   '<ol class="steps5"><li>Two or more pungs?</li><li>Five or more tiles in a row in one suit?</li><li>Three or more groups that run in a row (chows and near-sets)?</li><li>Three or more pairs?</li><li>Three or more wind tiles?</li><li>Two or more dragon tiles?</li></ol><p>Each question has a number to count, so there is nothing to guess.</p><p>Every <b>yes</b> keeps a family on the shelf. Every <b>no</b> takes it off. Next, watch it happen. Each thin bar below is one hand in the book.</p>'),
  {gate:false,html:function(){return '<h2>Watch the shelf empty</h2><p>Sit back. The questions are answered for you.</p><div id="dr"></div>';},auto:true,
   after:function(c){drillUI($('dr'),d,{mode:'watch',stage:'funnel'});}},
  {gate:true,html:function(){return '<h2>Now you answer</h2><p>Here is a new deal. Count the boxes, then answer each question. <b>Show me how</b> tells you the answer.</p><div id="dr"></div>';},
   after:function(c){drillUI($('dr'),chDeal(),{mode:'guided',stage:'funnel',done:function(){allow();}});}}];},
 x_c3:function(){return [
  S_show('Keep two or three','After the questions the shelf is small, but still has too many hands. Do <b>not</b> pick one yet. Choose <b>two or three</b> that look closest to your tiles. The tiles you already hold are lit up on each hand, so you can compare and keep those in mind. As you draw, you can drop the ones that fall behind and move to another.'+
   '<p>You can check a hand with the Book of hands in the hub: tap its row to see it drawn out.</p>'),
  {gate:true,html:function(){return '<h2>Your turn</h2><p>The questions are done for you. Tap a hand to see its tiles. Press <b>Keep</b> on two or three, then <b>Check my picks</b>.</p><div id="dr"></div>';},
   after:function(c){drillUI($('dr'),chDeal(),{mode:'guided',stage:'cand',done:function(){allow();}});}}];},
 x_c4:function(){var mode='guided';
  return [{gate:false,html:function(){return '<h2>Practice</h2><p>Use as many deals as you like. <b>Watch</b> shows the whole routine. <b>Guided</b> lets you answer, with hints.</p>'+
    '<div class="modes"><button class="tbtn on" id="mg" onclick="chMode(\'guided\')">Guided</button><button class="tbtn" id="mw" onclick="chMode(\'watch\')">Watch</button><button class="tbtn" onclick="chGo()">New deal</button><span class="spd" style="margin-left:14px;color:#b9c9bd;font-size:13px">Watch speed <button class="tbtn" data-v="2" onclick="chSpeed(2)">Slow</button> <button class="tbtn" data-v="1.3" onclick="chSpeed(1.3)">Normal</button> <button class="tbtn" data-v="0.6" onclick="chSpeed(0.6)">Fast</button></span></div><div id="dr"></div><h3>How you are going</h3>'+famProg();},
   after:function(c){window.chMode=function(m){mode=m;$('mg').classList.toggle('on',m=='guided');$('mw').classList.toggle('on',m=='watch');chGo();};
    window.chGo=function(){drillUI($('dr'),chDeal(),{mode:mode,stage:'all',done:function(){}});};chGo();}}];},
 x_c5:function(){return [{gate:false,html:function(){return '<h2>Now play</h2><p>You can now sort your tiles, tally them, ask the questions and keep two or three hands. Time to try it on the real table. Sort your rack, count the sets, near-sets and pairs, and pick your hands before you throw anything away.</p>'+
   '<p>The game will start with easier opponents and a slower pace, with the training aids on.</p><p><button class="tgo" onclick="markDone(\'x_c5\');if(window.py_tutor_play){py_tutor_play();}">Start a game</button></p>';}}];}
};
function chBuild(id){return CHD_BUILD[id]?CHD_BUILD[id]():null;}
"""


def data(T, stats):
    """Hands, families and the banked practice deals, as a JSON object for the tutorial page."""
    import mj_book
    try:
        import mj_deals
        deals = mj_deals.DEALS
    except Exception:
        deals = []
    st = (stats or {}).get("hands", {})
    ids = {"pungs", "runs", "chows", "pairs", "winds", "dragons"}
    hands = []
    for h in T.HANDS:
        n = h[0]
        try:
            sm = T.study_sample(len(hands)) or []
            g = [[T.NAMES[t] for t in tl] for tl, _ in sm]
        except Exception:
            g = []
        hands.append({"n": n, "f": mj_book.families_of(n), "a": float(st.get(n, {}).get("avg", 0) or 0),
                      "pg": (mj_book.PAGES.get(n) or [h[1]])[0], "d": h[4], "g": g})
    fams = [{"id": f[0], "title": f[1], "pages": f[2]} for f in mj_book.FAMILIES if f[0] in ids]
    return json.dumps({"hands": hands, "fams": fams, "deals": deals}).replace("</", "<\\/")
