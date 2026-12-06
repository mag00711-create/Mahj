# (c) 2026 Chris B (Mag00711@gmail.com). All rights reserved.
"""The two-player Siamese Mah Jong page (its own screen; the normal game page is not used or changed)."""

CSS = r"""
*{box-sizing:border-box;margin:0;-webkit-tap-highlight-color:transparent}
html,body{height:100%;overflow:hidden;background:#1e2b22;color:#eee;font-family:Segoe UI,Arial,sans-serif;touch-action:manipulation}
body{display:flex;flex-direction:column;padding:env(safe-area-inset-top) 0 env(safe-area-inset-bottom)}
button{font:inherit;color:inherit;cursor:pointer}
.t{display:inline-block;height:var(--h);width:calc(var(--h)*.76);position:relative;flex:none}
.t img{height:100%;width:100%;object-fit:contain;display:block}
.t b{display:none}
.t.x b{display:flex;align-items:center;justify-content:center;height:100%;background:#f4efe0;border:2px solid #444;border-radius:6px;font-size:calc(var(--h)*.3);box-sizing:border-box;color:#222}
.t.back{background:linear-gradient(160deg,#2db374,#188454);border:1px solid #0f6a40;border-radius:12%}
#top{flex:none;display:flex;align-items:center;gap:8px;padding:4px 8px;background:#14281c;border-bottom:1px solid #2f5a42;font-size:14px}
#top button{background:#2a4637;border:1px solid #4d7a62;border-radius:14px;padding:4px 11px;font-size:13px}
#top .tt{flex:1;text-align:center;font-weight:700;letter-spacing:.06em;color:#e8c66a}
#opp{flex:none;display:flex;gap:6px;padding:5px 8px;background:#183222;border-bottom:1px solid #2f5a42;align-items:stretch}
#opp .nm{display:flex;flex-direction:column;justify-content:center;min-width:64px;font-size:13px}
#opp .nm b{font-size:14px;color:#fff}
#opp .nm .dot{display:inline-block;width:9px;height:9px;border-radius:50%;background:#555;margin-right:4px}
#opp .nm .dot.on{background:#e8c66a;box-shadow:0 0 6px #e8c66a}
.ob{flex:1;min-width:0;border:1px solid #3d6a53;border-radius:8px;padding:3px 5px;background:#1d3a2a;font-size:11px;display:flex;flex-direction:column;gap:2px}
.ob.dn{border-color:#e8c66a;background:#3a3a1c}
.ob .bk{display:flex;gap:1px;flex-wrap:wrap;align-items:center}
.ob .ss{display:flex;gap:3px;flex-wrap:wrap}
.ob .ss span{display:flex;gap:0}
#mid{flex:1 1 0;min-height:0;display:flex;gap:4px;padding:4px 6px 2px}
#main{flex:1;min-width:0;min-height:0;overflow:hidden;position:relative}
#strip{flex:none;width:30px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;background:#14281c;border:1px solid #2f5a42;border-radius:15px}
#strip button{width:26px;height:46px;border-radius:13px;border:1px solid #4d7a62;background:#2a4637;font-size:14px;padding:0}
#strip i{display:block;width:7px;height:7px;border-radius:50%;background:#456;}
#strip i.on{background:#e8c66a}
.pg{position:absolute;inset:0;display:flex;flex-direction:column;gap:3px;overflow:auto}
.hl{font-size:11px;color:#9fd3a8;letter-spacing:.05em;display:flex;gap:6px;align-items:center;flex:none}
.hl b{color:#e8c66a}
.ln{display:flex;gap:2px;justify-content:flex-start;min-height:var(--h);flex:none}
.hb{border:1px solid #3d6a53;border-radius:8px;padding:3px 4px;background:#1d3a2a;flex:none}
.hb.dn{border-color:#e8c66a;background:#2f3a1d}
.t.sel{transform:translateY(-8px);outline:2px solid #e8c66a;border-radius:5px}
.t.drw{outline:2px solid #6aa8ff;border-radius:5px}
.t.swp{outline:2px dashed #ff9d4d;border-radius:5px;transform:translateY(-5px)}
.t.dim{opacity:.45}
.grp{display:inline-flex;flex-direction:column;align-items:center;border:2px solid #5f8a6e;border-radius:9px;padding:1px 4px 3px;background:#1d2a21;margin:0 3px 3px 0}
.grp small{font-size:9px;letter-spacing:.07em;text-transform:uppercase;color:#9fd3a8}
.grp div{display:flex;gap:2px}
.row{display:flex;flex-wrap:wrap;gap:2px;align-items:flex-start}
#bar{flex:none;min-height:46px;padding:4px 8px;display:flex;flex-wrap:wrap;gap:6px;align-items:center;justify-content:center;background:#14281c;border-top:1px solid #2f5a42}
#bar .msg{flex:1 1 100%;text-align:center;font-size:13px;color:#cfe8d4;line-height:1.25}
#bar button{border-radius:18px;border:1px solid #4d7a62;background:#2a4637;padding:8px 14px;font-size:14px}
#bar button.pri{background:#e8c66a;color:#1c2a20;border-color:#e8c66a;font-weight:700}
#bar button.red{background:#c4261b;border-color:#c4261b;color:#fff;font-weight:700}
#bar button[disabled]{opacity:.35}
#coach{flex:none;height:min(27vh,215px);display:flex;gap:4px;padding:4px 6px;background:#10201a;border-top:1px solid #2f5a42}
.cc{flex:1;min-width:0;overflow-y:auto;border:1px solid #3d6a53;border-radius:9px;padding:4px 6px;background:#1a3326;font-size:12px}
.cc .h{display:flex;align-items:center;gap:4px;font-weight:700;color:#e8c66a}
.cc .h span{flex:1}
.cc .h button{background:#2a4637;border:1px solid #4d7a62;border-radius:11px;padding:0 7px;font-size:12px;line-height:20px}
.cc .nm{font-weight:700;color:#fff;margin-top:2px}.cc .nm small{color:#aab;font-weight:400}
.cc .aw{color:#6fe39a}.cc .aw.w{color:#ffb35c}
.cc .nd{display:flex;gap:2px;flex-wrap:wrap;margin:3px 0}
.ct{display:inline-block;border-bottom:3px solid #3fd16a;padding-bottom:1px}.ct.r{border-bottom-color:#e0463a}
.grp.lgt{padding:2px 3px;margin:0 4px 0 0;border:2px solid #e8c66a;border-radius:8px;flex-direction:row;background:#2a2f1c}
.grp.lgt.sel{outline:2px solid #fff;transform:translateY(-6px)}
#fly{position:fixed;z-index:30;pointer-events:none;left:0;top:0;filter:drop-shadow(0 6px 10px #000a)}
#top button.on{background:#e8c66a;color:#1c2a20;border-color:#e8c66a;font-weight:700}
.cc .ds{font-size:11px;color:#9fb3a5}
.cc .pin{font-size:11px;margin-top:2px;background:none;border:1px solid #4d7a62;border-radius:9px;padding:1px 8px}
#cmid{flex:none;display:flex;flex-direction:column;justify-content:center;gap:4px}
#cmid button{width:24px;height:30px;border-radius:12px;border:1px solid #4d7a62;background:#2a4637;padding:0;font-size:12px}
.ov{position:fixed;inset:0;background:rgba(10,20,15,.9);display:none;align-items:center;justify-content:center;z-index:20;padding:14px}
.ov.on{display:flex}
.ov .box{max-width:560px;max-height:100%;overflow:auto;background:#1d3a2a;border:2px solid #e8c66a;border-radius:14px;padding:16px 18px;font-size:15px;line-height:1.45}
.ov h2{color:#e8c66a;margin-bottom:6px;font-size:20px}
.ov ul{margin:6px 0 10px 20px}.ov li{margin:3px 0}
.ov button{margin:8px 6px 0 0;border-radius:20px;border:1px solid #4d7a62;background:#2a4637;padding:9px 18px;font-size:15px}
.ov button.pri{background:#e8c66a;color:#1c2a20;border-color:#e8c66a;font-weight:700}
@media (min-width:700px){#mid{max-width:980px;margin:0 auto;width:100%}#coach,#opp,#bar{justify-content:center}#coach{max-width:980px;margin:0 auto;width:100%}}
"""

BODY = r"""
<div id="top"><button id="bback">Back</button><div class="tt">SIAMESE</div><button id="bauto">Autoplay</button><button id="brules">Rules</button></div>
<div id="opp"></div>
<div id="mid"><div id="main"></div><div id="strip"><button id="pup">&#9650;</button><i></i><i></i><i></i><button id="pdn">&#9660;</button></div></div>
<div id="bar"></div>
<div id="coach"></div>
<div class="ov" id="rules"><div class="box" id="rulesbox"></div></div>
<div class="ov" id="res"><div class="box" id="resbox"></div></div>
"""

RULES = r"""
<h2>Two-player Siamese Mah Jong</h2>
<p>Everyone plays <b>two hands at the same time</b>. There is no scoring: the aim is simply to finish both of your hands first.</p>
<ul>
<li><b>The deal.</b> You each get 27 tiles, in two groups (hand A and hand B). The dealer gets a 28th tile and throws first.</li>
<li><b>Two hands, one pool.</b> You may move tiles between your two hands whenever you like. Tap a tile and choose <i>Move to other hand</i>, or choose <i>Swap&hellip;</i> to trade several tiles between A and B in one go (pick tiles, <i>Next</i>, pick the same number from the other hand, <i>Confirm</i>). <i>Undo</i> puts the last move back.</li>
<li><b>Each turn</b> you pick up a tile and throw one away. The two of you take turns.</li>
<li><b>Picking up a throw.</b> Same as the normal game (no chows): you may claim another player's discard for a <b>pung</b> or <b>kong</b>, and you choose <b>which hand</b> it goes to. Pungs and kongs you pick up stay with that hand.</li>
<li><b>Finishing a hand.</b> When one of your hands is complete you declare <b>Mah Jong</b> for it. It is locked, and you carry on with the other. You may play the same book hand twice.</li>
<li><b>Winning.</b> The first to finish <b>both</b> hands wins.</li>
<li><b>Wall runs out.</b> The player with more finished hands wins. If it is one hand each, the player whose unfinished hand is <b>closer</b> (fewer tiles away) wins; if that is level too, it is a friendly draw.</li>
<li><b>Screen.</b> The arrows on the right flip between your tiles (four lines: hand A on top, B below), your locked sets and the discards. Below are the coach's suggestions for each hand; <i>Play this hand</i> pins a hand so the coach only advises that one.</li>
<li><b>Lock&hellip;</b> tidies a hand: tap a tile, choose <i>Lock&hellip;</i>, tap the others that belong together, then <i>Lock group</i>. Tap a locked group and choose <i>Unlock</i> to free the tiles. Locked tiles can't be thrown or swapped until unlocked.</li>
<li><b>Autoplay</b> (top of the screen) lets the computer play your side too, slowly, so you can watch each throw and pick-up and learn from it. Press <i>Stop auto</i> to take over again.</li>
<li>No jokers in this game (jokers are only used in goulash).</li>
</ul>
"""

LEARN_EXTRA = r"""
<p><b>A tip to start:</b> try to give each hand a different family of tiles, so the same discard is not needed by both. If a tile suits the other hand better, swap it across.</p>
"""

JS = r"""
var S0=null, page=0, sel=null, sw=null, lk=null, groups=[[],[]], lastN=0, prev=null, ci=[0,0], NAMES=@@NAMES@@, ORD={};
NAMES.forEach(function(n,i){ORD[n]=i;});
function $(i){return document.getElementById(i);}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
function sl(c){return /^\d/.test(c)?c.charAt(1):'H';}
function tl(c,cls,extra){return '<span class="t s'+sl(c)+(cls?' '+cls:'')+'"'+(extra||'')+'><img src="tiles/'+c+'.png" alt="'+c+'" onerror="this.parentNode.classList.add(\'x\');this.remove()"><b>'+c+'</b></span>';}
function back(){return '<span class="t back"></span>';}
function call(){try{var a=[].slice.call(arguments);return window.py_siam.apply(null,a);}catch(e){}}
function sortc(L){return L.slice().sort(function(a,b){return ORD[a]-ORD[b];});}
var TH=36;
function fit(){
  var m=$('main'); if(!m){return;}
  var w=m.clientWidth, h=m.clientHeight;
  var ml=7; if(S0&&S0.rack){S0.rack.forEach(function(L,h){ml=Math.max(ml,Math.ceil(L.length/2)+Math.ceil(groups[h].length*0.6));});}
  var byW=(w-14)/(ml+0.3)/0.76, byH=(h-66)/4.05;
  TH=Math.max(24,Math.floor(Math.min(byW,byH,92)));
  document.documentElement.style.setProperty('--h',TH+'px');
}
function send(){ if(!S0){return;} prev=prev||null; call('arr',S0.rack[0],S0.rack[1]); }
function setArr(a,b,keepPrev){
  if(!keepPrev){prev=[S0.rack[0].slice(),S0.rack[1].slice()];}
  S0.rack[0]=sortc(a);S0.rack[1]=sortc(b); call('arr',S0.rack[0],S0.rack[1]); draw();
}
function lockmap(h){
  var L=S0.rack[h], used={}, gs=[], keep=[];
  groups[h].forEach(function(g){
    var idx=[], tu={}, ok=true;
    for(var a=0;a<g.length&&ok;a++){var f=-1;for(var k=0;k<L.length;k++){if(L[k]===g[a]&&!used[k]&&!tu[k]){f=k;break;}} if(f<0){ok=false;}else{idx.push(f);tu[f]=1;}}
    if(ok){idx.forEach(function(k){used[k]=1;});gs.push({idx:idx});keep.push(g);}
  });
  groups[h]=keep;
  var loose=[];for(var k2=0;k2<L.length;k2++){if(!used[k2]){loose.push(k2);}}
  return {groups:gs,loose:loose};
}
function lines(h,L){
  var m=lockmap(h), items=[], n=L.length, drawnDone=false;
  m.groups.forEach(function(g,gi){items.push({g:gi,idx:g.idx});});
  m.loose.forEach(function(i){items.push({i:i});});
  function one(i,c){
    var cls='';
    if(sel&&sel.h===h&&sel.i===i){cls+=' sel';}
    if(sw&&sw.sel&&sw.sel.concat(sw.back||[]).some(function(s){return s.h===h&&s.i===i;})){cls+=' swp';}
    if(lk&&lk.sel.some(function(s){return s.h===h&&s.i===i;})){cls+=' swp';}
    if(S0.drawn&&c===S0.drawn&&!drawnDone){cls+=' drw';drawnDone=true;}
    return '<span data-h="'+h+'" data-i="'+i+'" class="tp">'+tl(c,cls)+'</span>';
  }
  var half=Math.ceil(n/2), cnt=0, a='', b='', cur='a';
  items.forEach(function(it){
    var html;
    if(it.idx){html='<span class="grp lgt'+(sel&&sel.h===h&&sel.g===it.g?' sel':'')+'" data-h="'+h+'" data-g="'+it.g+'">'+it.idx.map(function(k){return tl(L[k],'');}).join('')+'</span>';}
    else{html=one(it.i,L[it.i]);}
    if(cur==='a'&&cnt>=half){cur='b';}
    if(cur==='a'){a+=html;}else{b+=html;}
    cnt+=it.idx?it.idx.length:1;
  });
  return '<div class="ln">'+a+'</div><div class="ln">'+b+'</div>';
}
function pageRack(){
  var s=S0, o='';
  for(var h=0;h<2;h++){
    var d=s.done[h], nm='AB'.charAt(h);
    if(d){
      o+='<div class="hb dn"><div class="hl"><b>Hand '+nm+' finished</b> '+esc(d.name)+' (p.'+d.page+')</div><div class="row">'+d.tiles.map(function(c){return tl(c,'dim');}).join('')+'</div></div>';
    }else{
      var n=s.rack[h].length, ex=s.sets[h].reduce(function(q,z){return q+(z.k==='kong'?3:z.t.length);},0);
      o+='<div class="hb"><div class="hl"><b>Hand '+nm+'</b> '+(n+ex)+' tiles'+(ex?' ('+ex+' locked)':'')+'</div>'+lines(h,s.rack[h])+'</div>';
    }
  }
  return o;
}
function setsHtml(L){
  return L.map(function(z){
    var lab=z.k==='kong'?(z.c?'hidden kong':'kong'):'pung';
    return '<span class="grp"><small>'+lab+'</small><div>'+z.t.map(function(c){return tl(c,'');}).join('')+'</div></span>';
  }).join('');
}
function pageSets(){
  var s=S0,o='';
  for(var h=0;h<2;h++){
    var nm='AB'.charAt(h), d=s.done[h];
    o+='<div class="hb'+(d?' dn':'')+'"><div class="hl"><b>Hand '+nm+'</b> locked sets'+(d?' &mdash; finished: '+esc(d.name):'')+'</div>';
    if(d){o+='<div class="row">'+setsHtml(d.sets)+'</div>';}
    else{o+='<div class="row">'+(s.sets[h].length?setsHtml(s.sets[h]):'<span class="hl">none yet</span>')+'</div>';}
    o+='</div>';
  }
  return o;
}
function pageDisc(){
  var s=S0,o='';
  [0,1].forEach(function(p){
    var L=s.disc[p];
    o+='<div class="hb"><div class="hl"><b>'+(p?esc(s.opp)+'&rsquo;s':'Your')+'</b> discards ('+L.length+')</div><div class="row">'+
      L.map(function(d){return tl(d[0],d[1]?'dim':'');}).join('')+'</div></div>';
  });
  return o;
}
var TITLES=['Your tiles','Locked sets','Discards'];
function drawMain(){
  var m=$('main'); m.innerHTML='<div class="pg" id="pg">'+(page===0?pageRack():page===1?pageSets():pageDisc())+'</div>';
  var d=$('strip').querySelectorAll('i'); for(var k=0;k<3;k++){d[k].className=k===page?'on':'';}
}
function drawOpp(){
  var s=S0; var o='<div class="nm"><b><span class="dot'+(s.turn===1&&s.phase==='play'?' on':'')+'"></span>'+esc(s.opp)+'</b><span>wall '+s.wall+'</span></div>';
  for(var h=0;h<2;h++){
    var d=s.odone[h];
    o+='<div class="ob'+(d?' dn':'')+'"><div><b>Hand '+'AB'.charAt(h)+'</b> '+(d?'finished: '+esc(d.name):s.ocount[h]+' tiles')+'</div>';
    if(!d){var bk='';for(var i=0;i<Math.min(s.ocount[h],14);i++){bk+='<span class="t back" style="--h:'+Math.max(10,Math.round(TH*.42))+'px"></span>';}o+='<div class="bk">'+bk+'</div>';}
    var ss=d?d.sets:s.osets[h];
    if(ss.length){o+='<div class="ss">'+ss.map(function(z){return '<span>'+z.t.slice(0,z.k==='kong'?4:3).map(function(c){return tl(c,'','');}).join('')+'</span>';}).join('').replace(/class="t /g,'style="--h:'+Math.max(14,Math.round(TH*.5))+'px" class="t ')+'</div>';}
    o+='</div>';
  }
  $('opp').innerHTML=o;
}
function barBtn(txt,cls,fn,dis){var b=document.createElement('button');b.textContent=txt;if(cls){b.className=cls;}if(dis){b.disabled=true;}b.onclick=fn;return b;}
function drawBar(){
  var s=S0,bar=$('bar'); bar.innerHTML='';
  function msg(t){var d=document.createElement('div');d.className='msg';d.innerHTML=t;bar.appendChild(d);}
  if(s.phase==='over'){msg(esc(s.msg||'Hand over.'));return;}
  if(s.auto){msg(esc(s.msg||'Autoplay'));return;}
  if(lk){
    msg('Lock: tap the tiles in hand '+'AB'.charAt(lk.h)+' that belong together ('+lk.sel.length+' picked).');
    bar.appendChild(barBtn('Lock group','pri',function(){groups[lk.h].push(lk.sel.map(function(x){return S0.rack[x.h][x.i];}));lk=null;draw();},lk.sel.length<2));
    bar.appendChild(barBtn('Cancel','',function(){lk=null;draw();}));
    return;
  }
  if(sel&&sel.g!==undefined){
    msg('Locked group selected.');
    bar.appendChild(barBtn('Unlock','pri',function(){groups[sel.h].splice(sel.g,1);sel=null;draw();}));
    bar.appendChild(barBtn('Cancel','',function(){sel=null;draw();}));
    return;
  }
  if(sw){
    var other=1-sw.h;
    if(sw.step===1){
      msg('Swap: tap the tiles in hand '+'AB'.charAt(sw.h)+' to send across ('+sw.sel.length+' picked).');
      bar.appendChild(barBtn('Next','pri',function(){ if(sw.sel.length){sw.step=2;sw.back=[];draw();} },!sw.sel.length));
    }else{
      msg('Now tap '+sw.sel.length+' tile'+(sw.sel.length>1?'s':'')+' in hand '+'AB'.charAt(other)+' to bring back ('+sw.back.length+' picked).');
      bar.appendChild(barBtn('Confirm','pri',function(){ doSwap(); },sw.back.length!==sw.sel.length));
    }
    bar.appendChild(barBtn('Cancel','',function(){sw=null;draw();}));
    return;
  }
  if(s.waiting==='claim'&&s.claim){
    var c=s.claim;
    msg('<span style="display:inline-block;vertical-align:middle">'+tl(c.tile,'','style="--h:34px"')+'</span> '+(s.last?esc(s.last.by?s.opp:'You')+' threw this.':'')+' Pick it up?');
    c.win.forEach(function(w){bar.appendChild(barBtn('MAH JONG: '+w.name,'red',function(){call('win',w.i);}));});
    ['pung','kong'].forEach(function(k){
      if(!c[k]){return;}
      c.slots.forEach(function(h){bar.appendChild(barBtn((k==='pung'?'Pung':'Kong')+' → hand '+'AB'.charAt(h),'pri',function(){call('claim',k,h);}));});
    });
    bar.appendChild(barBtn('Pass','',function(){call('pass');}));
    return;
  }
  if(s.waiting==='discard'){
    if(s.wins&&s.wins.length){s.wins.forEach(function(w){bar.appendChild(barBtn('MAH JONG hand '+'AB'.charAt(w.h)+': '+w.name,'red',function(){call('mahjong',w.h);}));});}
    if(sel&&s.rack[sel.h][sel.i]){
      var c0=s.rack[sel.h][sel.i];
      msg('Selected: <b>'+esc(c0)+'</b>');
      bar.appendChild(barBtn('Throw away','pri',function(){var c=s.rack[sel.h][sel.i];sel=null;call('discard',c);}));
      bar.appendChild(barBtn('Move to hand '+'AB'.charAt(1-sel.h),'',function(){moveSel();},s.done[1-sel.h]!==null&&s.done[1-sel.h]!==undefined));
      bar.appendChild(barBtn('Swap…','',function(){sw={h:sel.h,step:1,sel:[{h:sel.h,i:sel.i}]};sel=null;draw();},s.done[0]||s.done[1]));
      bar.appendChild(barBtn('Lock…','',function(){lk={h:sel.h,sel:[{h:sel.h,i:sel.i}]};sel=null;draw();}));
      if(s.kongs.indexOf(c0)>=0){bar.appendChild(barBtn('Kong','',function(){var c=s.rack[sel.h][sel.i];sel=null;call('kong',c);}));}
      bar.appendChild(barBtn('Cancel','',function(){sel=null;draw();}));
    }else{
      msg(esc(s.msg||'Your turn.'));
      if(s.kongs.length){s.kongs.forEach(function(k){bar.appendChild(barBtn('Kong '+k,'',function(){call('kong',k);}));});}
      if(prev){bar.appendChild(barBtn('Undo move','',function(){var p=prev;prev=null;setArr(p[0],p[1],true);}));}
    }
    return;
  }
  if(sel&&s.rack[sel.h][sel.i]){
    msg('Selected: <b>'+esc(s.rack[sel.h][sel.i])+'</b>');
    bar.appendChild(barBtn('Move to hand '+'AB'.charAt(1-sel.h),'',function(){moveSel();}));
    bar.appendChild(barBtn('Swap…','',function(){sw={h:sel.h,step:1,sel:[{h:sel.h,i:sel.i}]};sel=null;draw();}));
    bar.appendChild(barBtn('Lock…','',function(){lk={h:sel.h,sel:[{h:sel.h,i:sel.i}]};sel=null;draw();}));
    bar.appendChild(barBtn('Cancel','',function(){sel=null;draw();}));
    return;
  }
  msg(esc(s.msg||(s.turn===1?esc(s.opp)+' is thinking…':'')));
  if(prev){bar.appendChild(barBtn('Undo move','',function(){var p=prev;prev=null;setArr(p[0],p[1],true);}));}
}
function moveSel(){
  var h=sel.h,i=sel.i,A=S0.rack[0].slice(),B=S0.rack[1].slice(),L=h?B:A,O=h?A:B;
  var c=L.splice(i,1)[0]; O.push(c); sel=null; setArr(A,B);
}
function doSwap(){
  var A=S0.rack[0].slice(),B=S0.rack[1].slice(), from=sw.h===0?A:B, to=sw.h===0?B:A;
  var out=sw.sel.map(function(x){return S0.rack[x.h][x.i];}), inn=sw.back.map(function(x){return S0.rack[x.h][x.i];});
  var fi=sw.sel.map(function(x){return x.i;}).sort(function(a,b){return b-a;}), ti=sw.back.map(function(x){return x.i;}).sort(function(a,b){return b-a;});
  fi.forEach(function(i){from.splice(i,1);}); ti.forEach(function(i){to.splice(i,1);});
  inn.forEach(function(c){from.push(c);}); out.forEach(function(c){to.push(c);});
  sw=null; setArr(A,B);
}
function drawCoach(){
  var s=S0,o='';
  for(var h=0;h<2;h++){
    var L=(s.coach&&s.coach[h])||[], d=s.done[h], k=Math.min(ci[h],Math.max(L.length-1,0)); ci[h]=k;
    var c=L[k];
    o+='<div class="cc"><div class="h"><span>Hand '+'AB'.charAt(h)+'</span>';
    if(!d&&L.length>1){o+='<button data-c="'+h+'" data-d="-1">&#9664;</button><button data-c="'+h+'" data-d="1">&#9654;</button>';}
    o+='</div>';
    if(d){o+='<div class="nm">Finished: '+esc(d.name)+'</div>';}
    else if(c){
      o+='<div class="nm">'+esc(c.name)+' <small>(p.'+c.page+')</small></div>';
      o+='<div class="nd">'+c.tiles.map(function(t){return '<span class="ct'+(t[1]?' r':'')+'">'+tl(t[0],'','style="--h:24px"')+'</span>';}).join('')+'</div><div class="ds">'+esc(c.desc||'')+'</div>';
      o+='<button class="pin" data-p="'+h+'" data-i="'+c.i+'">'+(s.pins[h]===c.i?'Unpin (any hand)':'Play this hand')+'</button>';
    }else{o+='<div class="ds">No suggestion yet.</div>';}
    o+='</div>';
    if(h===0){o+='<div id="cmid"></div>';}
  }
  $('coach').innerHTML=o;
}
function draw(){
  if(!S0||S0.phase==='idle'){return;}
  $('bauto').textContent=S0.auto?'Stop auto':'Autoplay'; $('bauto').className=S0.auto?'on':'';
  fit(); drawOpp(); drawMain(); drawBar(); drawCoach();
  var r=$('res');
  if(S0.phase==='over'&&S0.result){
    $('resbox').innerHTML='<h2>'+(S0.result.winner===0?'You win!':S0.result.winner===1?esc(S0.opp)+' wins':'Draw')+'</h2><p>'+esc(S0.result.text)+'</p><button class="pri" id="rnext">Next hand</button><button id="rback">Back to menu</button>';
    r.classList.add('on');
    $('rnext').onclick=function(){r.classList.remove('on');sel=null;sw=null;prev=null;call('next');};
    $('rback').onclick=function(){call('back');};
  }else{r.classList.remove('on');}
}
function fly(l){
  try{
    var o=$('opp').getBoundingClientRect(), m=$('main').getBoundingClientRect(), bb=$('bar').getBoundingClientRect();
    var d=document.createElement('div'); d.id='fly'; d.innerHTML=tl(l.tile,'','style="--h:78px"'); document.body.appendChild(d);
    var w=78*0.76, sx=l.by?(o.left+o.width/2-w/2):(m.left+m.width/2-w/2), sy=l.by?o.top:(bb.top-80);
    var ex=m.left+m.width/2-w/2, ey=m.top+m.height/2-39, hold=(S0&&S0.auto)?1500:500;
    var an=d.animate([{transform:'translate('+sx+'px,'+sy+'px) scale(.5)',opacity:.3},{transform:'translate('+ex+'px,'+ey+'px) scale(1.5)',opacity:1,offset:.35},{transform:'translate('+ex+'px,'+ey+'px) scale(1.5)',opacity:1,offset:.35+hold/(hold+700)*.65},{transform:'translate('+ex+'px,'+(ey+60)+'px) scale(.7)',opacity:0}],{duration:700+hold,easing:'ease-in-out'});
    an.onfinish=function(){d.remove();};
  }catch(e){}
}
window.SM=function(a){
  var was=S0&&S0.rack?JSON.stringify(S0.rack):'';
  S0=a; if(!a.rack){return;}
  if(sel&&sel.i!==undefined&&!S0.rack[sel.h][sel.i]){sel=null;}
  if(S0.auto){sel=null;sw=null;lk=null;}
  draw();
  if(a.last&&a.last.n&&a.last.n!==lastN){lastN=a.last.n;fly(a.last);}
};
document.addEventListener('click',function(e){
  var t=e.target;
  if(S0&&S0.auto){return;}
  var lg=t.closest&&t.closest('.lgt');
  if(lg&&S0&&page===0&&!sw&&!lk){var gh=+lg.getAttribute('data-h'),gg=+lg.getAttribute('data-g');sel=(sel&&sel.g===gg&&sel.h===gh)?null:{h:gh,g:gg};draw();return;}
  var tp=t.closest&&t.closest('.tp');
  if(tp&&S0&&page===0){
    var h=+tp.getAttribute('data-h'), i=+tp.getAttribute('data-i');
    if(lk){ if(h!==lk.h){return;} var kk=lk.sel.findIndex(function(s){return s.i===i;}); if(kk>=0){lk.sel.splice(kk,1);}else{lk.sel.push({h:h,i:i});} draw(); return; }
    if(sw){
      if(sw.step===1){ if(h!==sw.h){return;} var k=sw.sel.findIndex(function(s){return s.i===i;}); if(k>=0){sw.sel.splice(k,1);}else{sw.sel.push({h:h,i:i});} }
      else{ if(h===sw.h){return;} var k2=sw.back.findIndex(function(s){return s.i===i;}); if(k2>=0){sw.back.splice(k2,1);}else if(sw.back.length<sw.sel.length){sw.back.push({h:h,i:i});} }
      draw(); return;
    }
    if(sel&&sel.h===h&&sel.i===i){sel=null;}else{sel={h:h,i:i};}
    draw(); return;
  }
  var b=t.closest&&t.closest('button');
  if(b&&b.getAttribute('data-c')!==null){var hh=+b.getAttribute('data-c');ci[hh]=Math.max(0,ci[hh]+(+b.getAttribute('data-d')));drawCoach();return;}
  if(b&&b.getAttribute('data-p')!==null){var h3=+b.getAttribute('data-p'),ix=+b.getAttribute('data-i');call('pin',h3,S0.pins[h3]===ix?-1:ix);return;}
});
$('bauto').onclick=function(){sel=null;sw=null;lk=null;call('auto');};
$('pup').onclick=function(){page=(page+2)%3;draw();};
$('pdn').onclick=function(){page=(page+1)%3;draw();};
$('bback').onclick=function(){call('back');};
$('brules').onclick=function(){$('rulesbox').innerHTML=RULESHTML+'<button class="pri" id="rclose">Got it</button>';$('rules').classList.add('on');$('rclose').onclick=function(){$('rules').classList.remove('on');};};
window.addEventListener('resize',function(){draw();});
if(LEARN){
  $('rulesbox').innerHTML=RULESHTML+LEARNX+'<button class="pri" id="rgo">Start playing</button><button id="rmenu">Back to menu</button>';
  $('rules').classList.add('on');
  $('rgo').onclick=function(){$('rules').classList.remove('on');call('go');};
  $('rmenu').onclick=function(){call('back');};
}
setTimeout(function(){call('ready');},50);
"""


def page(learn=False):
    import json
    import mj_engine as E
    names = E.TR.NAMES + ["JK"]
    js = (JS.replace("@@NAMES@@", json.dumps(names)))
    pre = "var LEARN=%s;var RULESHTML=%s;var LEARNX=%s;" % ("true" if learn else "false", json.dumps(RULES), json.dumps(LEARN_EXTRA))
    return ("<!doctype html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1,viewport-fit=cover'>"
            "<title>Siamese</title><style>" + CSS + "</style></head><body>" + BODY + "<script>" + pre + js.replace("</", "<\\/") + "</script></body></html>")
