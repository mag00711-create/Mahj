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
#opp svg{flex:none;display:block}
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
#strip{flex:none;width:36px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;background:#14281c;border:1px solid #2f5a42;border-radius:15px}
#strip button{width:30px;height:44px;border-radius:13px;border:1px solid #4d7a62;background:#2a4637;font-size:14px;padding:0}
#psw{writing-mode:vertical-rl;height:92px !important;font-size:13px !important;letter-spacing:.12em;font-weight:700;opacity:.45}
#psw.rdy{opacity:1;background:#e8c66a !important;color:#1c2a20 !important;border-color:#e8c66a !important}
button.pl{flex:none;width:24px;align-self:center;height:calc(var(--h)*.9);background:none;border:0;color:#7fa890;padding:0;margin-right:2px;display:flex;align-items:center;justify-content:center}
button.pl.on{color:#e8c66a}
button.pl.off{opacity:.3}
.spw{display:inline-flex;margin-right:6px;padding-right:5px;border-right:2px dashed #e8c66a}
.grp.lgt.xs{border-color:#c4261b}
.ob .fs{background:#000;color:#ff4a3d;font-weight:700;border-radius:6px;padding:0 5px;margin-left:4px;font-size:10px;letter-spacing:.05em}
#strip i{display:block;width:7px;height:7px;border-radius:50%;background:#456;}
#strip i.on{background:#e8c66a}
.pg{position:absolute;inset:0;display:flex;flex-direction:column;gap:3px;overflow:auto}
.hl{font-size:11px;color:#9fd3a8;letter-spacing:.05em;display:flex;gap:6px;align-items:center;flex:none}
.hl b{color:#e8c66a}
.ln{display:flex;gap:2px;justify-content:flex-start;min-height:var(--h);flex:none}
.hb{border:1px solid #3d6a53;border-radius:8px;padding:3px 4px;background:#1d3a2a;flex:none}
.hb.dn{border-color:#e8c66a;background:#2f3a1d}
.tp{position:relative}.wb{position:absolute;left:50%;transform:translateX(-50%);top:-9px;background:#e8c66a;color:#1c2a20;font:700 8px/1 system-ui;font-style:normal;padding:2px 4px;border-radius:6px;white-space:nowrap;pointer-events:none;z-index:3}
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
#coach{flex:none;height:min(30vh,240px);display:flex;gap:4px;padding:4px 6px;background:#10201a;border-top:1px solid #2f5a42}
.cc{flex:1;min-width:0;overflow-y:auto;border:1px solid #3d6a53;border-radius:9px;padding:4px 6px;background:#1a3326;font-size:12px}
.cc .h{display:flex;align-items:center;gap:4px;font-weight:700;color:#e8c66a}
.cc .h span{flex:1}.cc .h span.cab,.cc .h span.csl{flex:none}
.cc .h button{background:#2a4637;border:1px solid #4d7a62;border-radius:11px;padding:0 7px;font-size:12px;line-height:20px}
.cc .nm{font-weight:700;color:#fff;margin-top:2px}.cc .nm small{color:#aab;font-weight:400}
.cc .aw{color:#6fe39a}.cc .aw.w{color:#ffb35c}
.cc .nd{display:flex;gap:1px;flex-wrap:wrap;margin:3px 0}.cc .nd.two{max-width:calc(7*(var(--ch)*.8 + 4px));margin:3px auto;justify-content:center}
.csug{border-radius:11px;border:1px solid #4d7a62;background:#2a4637;padding:0 8px;font-size:12px;line-height:24px;margin-left:4px;white-space:nowrap}.csw{padding:6px 2px;text-align:center}.csw .csug{font-size:14px;line-height:30px;padding:0 16px}
.ct{display:inline-block;border-bottom:3px solid #3fd16a;padding-bottom:1px}.ct.r{border-bottom-color:#e0463a}
.grp.lgt{padding:2px 3px;margin:0 4px 0 0;border:2px solid #e8c66a;border-radius:8px;flex-direction:row;background:#2a2f1c}
.grp.lgt.sel{outline:2px solid #fff;transform:translateY(-6px)}
button.pl,.tp{touch-action:none}.tp{-webkit-user-select:none;user-select:none}
#opp svg.dz{outline:3px dashed #e8c66a;border-radius:12px;filter:drop-shadow(0 0 10px #e8c66a)}
.hb.dz{outline:2px dashed #e8c66a}
.cc{overflow-y:auto;display:flex;flex-direction:column;gap:3px}
.cc .h .csl{display:flex;gap:6px}.cc .h .csl button{width:44px;height:28px;padding:0;line-height:26px;border-radius:14px;font-size:14px;font-weight:700}
.cc .h .csl button.on,.cc button.on,.cc .ctg button.on,.cc .cfr button.on{background:#e8c66a;color:#1c2a20;border-color:#e8c66a}
.cc .cab{width:22px;height:22px;line-height:22px;text-align:center;border-radius:50%;background:#e8c66a;color:#1c2a20;font-size:12px;flex:none}
.cc .chn{flex:1;min-width:0;overflow:hidden}
.cmq{display:block;overflow:hidden;white-space:nowrap}.cmq>span{display:inline-block}
.cmq.run>span{animation:mqs 6s linear infinite alternate}
@keyframes mqs{0%,15%{transform:none}85%,100%{transform:translateX(var(--d))}}
.cc .ctg,.cc .cfr{display:flex;gap:4px;align-items:center}
.cc .ctg button,.cc .cfr button{flex:none;background:#2a4637;border:1px solid #4d7a62;border-radius:11px;padding:0 9px;font-size:12px;line-height:22px}
.cc .cfr button{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.cc .cfr button[data-fs]{flex:none;width:34px;padding:0}
.cc button[disabled]{opacity:.3}
.cc .h .csl button.cmag{margin-left:6px;width:30px;border-radius:8px;font-size:14px;background:#26382d;border:1px solid #4f6d5a}.cc .h .csl button.cmag.on{background:#e8c66a;color:#1d3a2a}
#smag{position:fixed;z-index:60;pointer-events:none;display:none;filter:drop-shadow(0 6px 10px rgba(0,0,0,.6));--h:70px}
.cc .chs{margin-left:auto;display:flex;gap:3px;align-items:center}.cc .chs button{width:24px;padding:0;font-size:15px}.cc .chs small{color:#9fb3a5;font-size:11px}
@media (max-width:899px){#coach .cc{flex:1;width:100%}#coach.stk{flex-direction:column;gap:3px;overflow-y:auto}#coach.stk .cc{flex:none;width:auto;padding:3px 6px}}
#fly{position:fixed;z-index:30;pointer-events:none;left:0;top:0;filter:drop-shadow(0 6px 10px #000a)}
#top button.on{background:#e8c66a;color:#1c2a20;border-color:#e8c66a;font-weight:700}
.cc .ds{font-size:10.5px;color:#9fb3a5;line-height:1.2}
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
@media (min-width:900px){
 body{display:grid;grid-template-columns:minmax(0,1fr) 390px;grid-template-rows:auto auto minmax(0,1fr) auto auto}
 #top,#opp{grid-column:1/3}
 #mid{grid-column:1;grid-row:3;max-width:none;margin:0;width:auto}
 #bar{grid-column:1;grid-row:5}
 #coach{grid-column:2;grid-row:3/6;height:auto;max-width:none;margin:0;width:auto;flex-direction:column;overflow-y:auto;border-left:1px solid #2f5a42}
 #coach .cc{flex:none;font-size:14px}#coach .cc .ds{font-size:12.5px}#coach .cc .h button{line-height:26px;padding:0 10px}
 #cmid{flex-direction:row;justify-content:center}
}
#smchat{display:none;flex-direction:column;background:#10201a;border:1px solid #2f5a42;border-radius:10px;margin:2px 6px;min-height:0}
#smchat.on{display:flex}
#smchat{position:relative}#smfb{position:absolute;top:2px;right:4px;z-index:2;height:22px;padding:0 9px;border-radius:11px;font-size:12px;font-weight:700;background:#26382d;border:1px solid #4f6d5a;color:#f4ecd0}
#smet{display:none;flex:1;min-height:0;overflow:hidden}#smchat.em #smet{display:block}#smchat.em #smcl,#smchat.fv #smet{display:none !important}#smce{background:#26382d;border:1px solid #4f6d5a;color:#f4ecd0;border-radius:8px;padding:0 10px;font-size:18px}
#smfv{display:none;flex:1;min-height:0;overflow:hidden}#smfv .fvw{padding-right:62px !important}#smchat.fv #smfv{display:block}#smchat.fv #smst,#smchat.fv #smcl,#smchat.fv #smcin{display:none !important}
#bfr{padding:4px 9px !important}#top button.arr,#smfb.arr{animation:cfl 1s infinite;border-color:#ffd54a !important}#smcl .cn.ask{text-decoration:underline;cursor:pointer}
#smcl{flex:1;min-height:0;overflow-y:auto;padding:4px 8px;font-size:13px;line-height:1.3}
#smcl .cm{margin:2px 0;word-wrap:break-word}#smcl .cm b{color:#9fd3a8}#smcl .cm.me b{color:#e8c66a}
#smcin{flex:none;display:flex;gap:4px;padding:4px}
#smcin input{flex:1;min-width:0;background:#1a3326;border:1px solid #4d7a62;border-radius:14px;color:#fff;padding:5px 10px;font-size:14px}
#smcin button{border-radius:14px;border:1px solid #4d7a62;background:#2a4637;padding:4px 12px}
#frb{display:none;position:fixed;z-index:22;left:8px;right:8px;background:#1d3a2a;border:2px solid #e8c66a;border-radius:14px;padding:8px 10px;font-size:14px;align-items:center;gap:8px;box-shadow:0 6px 18px #000a}
#frb span{flex:1}
#frb button{border-radius:14px;border:1px solid #4d7a62;background:#2a4637;padding:5px 12px;font-size:13px}
#frb button.pri{background:#e8c66a;color:#1c2a20;border-color:#e8c66a;font-weight:700}
@media (min-width:900px){#frb{left:auto;right:400px;width:360px}}
#smst{flex:none;font-size:11.5px;color:#cfe8d4;padding:3px 8px;border-bottom:1px solid #2f5a42;line-height:1.2;display:none}
#smst .t{--h:22px !important}
@media (max-width:899px){#smchat{flex:none;height:120px}#smchat.em #smst{display:none !important}#smchat.em #smfb{display:none !important}body.trim #coach{flex:1 1 0;height:auto;min-height:90px}}
@media (min-width:900px){#smchat{flex:none;height:96px;grid-column:1;grid-row:4;margin:2px 6px}body.trim{grid-template-rows:auto auto auto minmax(96px,1fr) auto}body.trim #smchat{height:auto;margin-bottom:6px}}
#top button.fl{animation:cfl 1s infinite}
@keyframes cfl{50%{background:#e8c66a;color:#1c2a20}}
#smmnu{position:fixed;z-index:25;left:8px;top:calc(env(safe-area-inset-top) + 40px);background:#1d3a2a;border:1px solid #e8c66a;border-radius:10px;padding:4px;display:none;flex-direction:column;min-width:170px}
#smmnu.on{display:flex}
#smmnu button.on{background:#1f8a3b;color:#fff}
body.demog #mid,body.demog #bar,body.demog #coach{pointer-events:none}
#smmnu button{background:none;border:0;text-align:left;padding:9px 12px;font-size:15px;border-radius:7px}
#smmnu button:hover{background:#2a4637}
.ct .t,.nd .t{--h:var(--ch,28px)}
"""

BODY = r"""
<div id="top"><button id="bsmnu">&#9776; Menu</button><button id="bfr" title="Friends online">&#128101; 0</button><button id="blobby" style="display:none">Lobby</button><div class="tt">SIAMESE</div><button id="bauto">Autoplay</button><button id="bfull" title="Full screen">&#9974;</button><button id="bchat" style="display:none">Chat</button></div>
<div id="smmnu"><button id="smrules">Rules</button><button id="smset">Settings</button><button id="smlearn">Learn hub (how to play)</button><button id="sminv" style="display:none">Invite a friend</button><button id="smfull">Full screen</button><button id="smleave">Leave game</button><button id="smdemo" style="display:none">Demo mode</button></div>
<div id="opp"></div>
<div id="mid"><div id="main"></div><div id="strip"><button id="pup">&#9650;</button><i></i><i></i><button id="psw" disabled>SWAP</button><button id="pdn">&#9660;</button></div></div>
<div id="smchat"><button id="smfb" title="Friends online: tap to switch between the table chat and your friends">&#128101; 0</button><div id="smfv"></div><div id="smst"></div><div id="smcl"></div><div id="smet"></div><div id="smcin"><input id="smcx" maxlength="200" placeholder="Message" autocomplete="off"><button id="smce" aria-label="Emoji">&#128522;</button><button id="smcs">Send</button></div></div>
<div id="frb"></div>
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
<li><b>Screen.</b> The arrows on the right flip between your tiles (four lines of seven: hand A on top, B below; picked-up sets sit in the lines with a red outline) and the discards. The little padlock at the left of a line locks that line once you have formed it, and a spare tile is kept at the far left. Below are the coach's suggestions for each hand; <i>Play this hand</i> pins a hand so the coach only advises that one.</li>
<li><b>Padlocks.</b> When a line is formed, tap the padlock at its left to lock it (tap again to unlock). Locked tiles can't be thrown or swapped until unlocked. You can also pick several tiles, then <i>Lock group</i>.</li>
<li><b>Autoplay</b> (top of the screen) lets the computer play your side too, slowly, so you can watch each throw and pick-up and learn from it. Press <i>Stop auto</i> to take over again.</li>
<li>No jokers in this game (jokers are only used in goulash).</li>
</ul>
"""

LEARN_EXTRA = r"""
<p><b>A tip to start:</b> try to give each hand a different family of tiles, so the same discard is not needed by both. If a tile suits the other hand better, swap it across.</p>
"""

JS = r"""
var S0=null, page=0, sel=null, ms=[], sw=null, lk=null, groups=[[],[]], lastN=0, prev=null, ci=[0,0], NAMES=@@NAMES@@, ORD={};
NAMES.forEach(function(n,i){ORD[n]=i;});
function $(i){return document.getElementById(i);}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
function sl(c){return /^\d/.test(c)?c.charAt(1):'H';}
function tl(c,cls,extra){return '<span class="t s'+sl(c)+(cls?' '+cls:'')+'"'+(extra||'')+'><img src="tiles/'+c+'.png" alt="'+c+'" onerror="this.parentNode.classList.add(\'x\');this.remove()"><b>'+c+'</b></span>';}
function back(){return '<span class="t back"></span>';}
var TOUR=false;
function call(){if(TOUR){return;}try{var a=[].slice.call(arguments);return window.py_siam.apply(null,a);}catch(e){}}
function sortc(L){return L.slice().sort(function(a,b){return ORD[a]-ORD[b];});}
var TH=36, mainH0=0, STACK=false;
function fit(){
  var m=$('main'); if(!m){return;}
  document.body.classList.remove('trim');if(!chatOpen){var md0=$('mid');md0.style.flex='';md0.style.height='';}
  var w=m.clientWidth, h=m.clientHeight;
  if(chatOpen&&mainH0){h=Math.max(h,mainH0);}else if(!chatOpen){mainH0=h;}
  var ml=7+0.35*Math.min(2,Math.max(groups[0].length,groups[1].length));
  var spareOn=S0&&S0.drawn&&S0.rack&&(S0.rack[0].length>14||S0.rack[1].length>14);
  var byW=(w-14-26)/(ml+(spareOn?1:0)+0.35)/0.76, byH=(h-66)/4.05;
  var wide=innerWidth>=900;
  TH=Math.max(24,Math.floor(Math.min(byW,byH,wide?84:92)));
  document.documentElement.style.setProperty('--h',TH+'px');
  document.documentElement.style.setProperty('--ch',(wide?40:28)+'px');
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
var LOCKC='<svg viewBox="0 0 24 24" width="20" height="20"><rect x="5" y="11" width="14" height="10" rx="2" fill="currentColor"/><path d="M8 11V8a4 4 0 0 1 8 0v3" fill="none" stroke="currentColor" stroke-width="2.6"/></svg>';
var LOCKO='<svg viewBox="0 0 24 24" width="20" height="20"><rect x="5" y="11" width="14" height="10" rx="2" fill="currentColor"/><path d="M8 11V8a4 4 0 0 1 7.5-1.8" fill="none" stroke="currentColor" stroke-width="2.6"/></svg>';

function specSiam(s){
  try{
    var mk=function(name,cnt,sets,done,disc){return {name:name,hands:[0,1].map(function(h){return {label:'Hand '+'AB'.charAt(h),count:cnt[h],sets:sets[h]||[],done:done[h]?done[h].name:''};}),disc:(disc||[]).map(function(d){return d[0];})};};
    return {kind:'s',title:'Siamese Mah Jong',wall:s.wall,turn:s.turn,over:s.phase==='over',msg:s.phase==='over'?'This hand is finished':'',
      players:[mk(s.me,[s.rack[0].length,s.rack[1].length],s.sets,s.done,s.disc[0]),mk(s.opp,s.ocount,s.osets,s.odone,s.disc[1])]};
  }catch(e){return {kind:'wait'};}
}
function pinnedEntry(h){var L=(S0.coach&&S0.coach[h])||[],pi=S0.pins&&S0.pins[h];if(pi==null){return null;}for(var q=0;q<L.length;q++){if(L[q].i===pi){return L[q];}}return null;}
function wantsFor(h){
  /* loose tiles in hand h that the other hand's chosen target still needs (and that h's own target does not use) */
  var res={},o=1-h,eo=pinnedEntry(o),eh=pinnedEntry(h);
  if(!eo||(S0.done&&(S0.done[h]||S0.done[o]))){return res;}
  var need={},keep={},cnt={};
  eo.tiles.forEach(function(t){if(t[1]){need[t[0]]=(need[t[0]]||0)+1;}});
  if(eh){eh.tiles.forEach(function(t){if(!t[1]){keep[t[0]]=(keep[t[0]]||0)+1;}});}
  var m=lockmap(h),L=S0.rack[h];
  m.loose.forEach(function(i){
    var c=L[i];cnt[c]=(cnt[c]||0)+1;
    if(cnt[c]>(keep[c]||0)&&(need[c]||0)>0){need[c]--;res[i]=1;}
  });
  return res;
}
function suggestSwap(){
  var wa=wantsFor(0),wb=wantsFor(1),ia=Object.keys(wa).map(Number),ib=Object.keys(wb).map(Number),n=Math.min(ia.length,ib.length);
  sel=null;ms=[];
  for(var k=0;k<n;k++){ms.push({h:0,i:ia[k],c:S0.rack[0][ia[k]]});ms.push({h:1,i:ib[k],c:S0.rack[1][ib[k]]});}
  sugMsg=n?'':'No swap to suggest yet: press Play on a hand in each of A and B first, and keep going until one hand has a tile the other wants.';
  draw();
}
var sugMsg='';
function lines(h,L){
  var WN=wantsFor(h);
  var m=lockmap(h), items=[], drawnDone=false, sets=S0.sets[h], setT=0, kongs=0;
  sets.forEach(function(z){setT+=z.t.length;if(z.k==='kong'){kongs++;}items.push({x:z});});
  m.groups.forEach(function(g,gi){items.push({g:gi,idx:g.idx});});
  var loose=m.loose.slice(), spare=-1;
  if(L.length+setT>14+kongs&&loose.length){
    for(var q=loose.length-1;q>=0&&spare<0&&S0.drawn;q--){ if(L[loose[q]]===S0.drawn){spare=loose[q];loose.splice(q,1);} }
    if(spare<0){spare=loose.pop();}
  }
  loose.forEach(function(i){items.push({i:i});});
  function one(i,c,extra){
    var cls=extra||'';
    if(ms.some(function(m){return m.h===h&&m.i===i;})){cls+=' sel';}
    if(sw&&sw.sel&&sw.sel.concat(sw.back||[]).some(function(s){return s.h===h&&s.i===i;})){cls+=' swp';}
    if(lk&&lk.sel.some(function(s){return s.h===h&&s.i===i;})){cls+=' swp';}
    if(S0.drawn&&c===S0.drawn&&!drawnDone){cls+=' drw';drawnDone=true;}
    return '<span data-h="'+h+'" data-i="'+i+'" class="tp">'+tl(c,cls)+(WN[i]?'<i class="wb">'+'AB'.charAt(1-h)+' wants</i>':'')+'</span>';
  }
  var cap=7, cnt=0, rows=[{h:'',lo:[],gi:-1,ex:false},{h:'',lo:[],gi:-1,ex:false},{h:'',lo:[],gi:-1,ex:false}], li=0;
  items.forEach(function(it){
    var html, sz=it.idx?it.idx.length:(it.x?it.x.t.length:1);
    if(it.x){html='<span class="grp lgt xs">'+it.x.t.map(function(c){return tl(c,'');}).join('')+'</span>';}
    else if(it.idx){html='<span class="grp lgt'+(sel&&sel.h===h&&sel.g===it.g?' sel':'')+'" data-h="'+h+'" data-g="'+it.g+'">'+it.idx.map(function(k){return tl(L[k],'');}).join('')+'</span>';}
    else{html=one(it.i,L[it.i]);}
    if(cnt+sz>cap*(li+1)&&li<2){li++;cnt=cap*li;}
    var r=rows[li]; r.h+=html; cnt+=sz;
    if(it.x){r.ex=true;} else if(it.idx){r.gi=it.g;} else {r.lo.push(it.i);}
  });
  var out='';
  rows.forEach(function(r,ri){
    if(!r.h&&ri>1){return;}
    var pl, st='';
    if(r.gi>=0){pl='<button class="pl on" data-h="'+h+'" data-a="u" data-g="'+r.gi+'" title="Unlock this line">'+LOCKC+'</button>';}
    else if(r.lo.length>=2&&!r.ex){pl='<button class="pl" data-h="'+h+'" data-a="l" data-l="'+r.lo.join(',')+'" title="Lock this line">'+LOCKO+'</button>';}
    else{pl='<button class="pl off" disabled>'+(r.ex?LOCKC:LOCKO)+'</button>';}
    var sp=(ri===0&&spare>=0)?one(spare,L[spare],' spr'):'';
    out+='<div class="ln">'+pl+(sp?'<span class="spw">'+sp+'</span>':'')+r.h+'</div>';
  });
  return out;
}
function pageRack(){
  var s=S0, o='';
  for(var h=0;h<2;h++){
    var d=s.done[h], nm='AB'.charAt(h);
    if(d){
      o+='<div class="hb dn"><div class="hl"><b>'+esc(s.me)+' · Hand '+nm+' finished</b> '+esc(d.name)+' (p.'+d.page+')</div><div class="row">'+d.tiles.map(function(c){return tl(c,'dim');}).join('')+setsHtml(d.sets)+'</div></div>';
    }else{
      var n=s.rack[h].length, ex=s.sets[h].reduce(function(q,z){return q+(z.k==='kong'?3:z.t.length);},0);
      o+='<div class="hb"><div class="hl"><b'+(s.turn===0&&s.phase==='play'?' style="color:#fff"':'')+'>'+esc(s.me)+' · Hand '+nm+'</b> '+(n+ex)+' tiles'+''+'</div>'+lines(h,s.rack[h])+'</div>';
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
function pageDisc(){
  var s=S0,o='';
  [0,1].forEach(function(p){
    var L=s.disc[p];
    o+='<div class="hb"><div class="hl"><b>'+(p?esc(s.opp)+'&rsquo;s':'Your')+'</b> discards ('+L.length+')</div><div class="row">'+
      L.map(function(d){return tl(d[0],d[1]?'dim':'');}).join('')+'</div></div>';
  });
  return o;
}
var TITLES=['Your tiles','Discards'];
function drawMain(){
  var m=$('main'); m.innerHTML='<div class="pg" id="pg">'+(page===0?pageRack():pageDisc())+'</div>';
  var d=$('strip').querySelectorAll('i'); for(var k=0;k<d.length;k++){d[k].className=k===page?'on':'';}
}
function tableSvg(s){
  var per=17, cells=68, step=(76-8)/per, n=Math.max(0,Math.min(cells,Math.round(s.wall*cells/67)));
  var o='<svg viewBox="0 0 84 84" width="84" height="84"><rect x="1" y="1" width="82" height="82" rx="9" fill="#1d3a2a" stroke="#3d6a53"/>';
  for(var k=0;k<cells;k++){
    var side=Math.floor(k/per), j=k%per, x,y,w,h, on=k>=cells-n;
    if(side===0){x=8+j*step;y=4;w=step-.8;h=6;}
    else if(side===1){x=74;y=8+j*step;w=6;h=step-.8;}
    else if(side===2){x=76-(j+1)*step+.8;y=74;w=step-.8;h=6;}
    else{x=4;y=76-(j+1)*step+.8;w=6;h=step-.8;}
    o+='<rect x="'+x.toFixed(1)+'" y="'+y+'" width="'+w.toFixed(1)+'" height="'+h.toFixed(1)+'" rx="1" fill="'+(on?'#e9dfb8':'none')+'" stroke="'+(on?'#9c936c':'#2c4a3a')+'" stroke-width=".5"/>';
  }
  var oc=(s.turn===1&&s.phase==='play')?'#e8c66a':'#cfe8d4', mc=(s.turn===0&&s.phase==='play')?'#e8c66a':'#cfe8d4';
  o+='<text x="42" y="22" text-anchor="middle" font-size="9" font-weight="700" fill="'+oc+'">'+esc(s.opp.slice(0,9))+(s.dealer===1?' (D)':'')+'</text>';
  o+='<text x="42" y="47" text-anchor="middle" font-size="17" font-weight="700" fill="#fff">'+s.wall+'</text><text x="42" y="56" text-anchor="middle" font-size="7" fill="#9fd3a8">wall</text>';
  o+='<text x="42" y="69" text-anchor="middle" font-size="9" font-weight="700" fill="'+mc+'">'+esc(s.me.slice(0,9))+(s.dealer===0?' (D)':'')+'</text></svg>';
  return o;
}
function drawOpp(){
  var s=S0; var o=tableSvg(s);
  for(var h=0;h<2;h++){
    var d=s.odone[h];
    o+='<div class="ob'+(d?' dn':'')+'"><div><b>'+esc(s.opp)+' · Hand '+'AB'.charAt(h)+'</b> '+(d?'finished: '+esc(d.name):s.ocount[h]+' tiles')+(!d&&s.ofish&&s.ofish[h]?'<span class="fs">FISHING</span>':'')+'</div>';
    if(!d){var bk='';for(var i=0;i<Math.min(s.ocount[h],14);i++){bk+='<span class="t back" style="--h:'+Math.max(10,Math.round(TH*.4))+'px"></span>';}o+='<div class="bk">'+bk+'</div>';}
    var ss=d?d.sets:s.osets[h];
    if(ss.length){o+='<div class="ss">'+ss.map(function(z){return '<span>'+z.t.slice(0,z.k==='kong'?4:3).map(function(c){return tl(c,'','');}).join('')+'</span>';}).join('').replace(/class="t /g,'style="--h:'+Math.max(14,Math.round(TH*.45))+'px" class="t ')+'</div>';}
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
    bar.appendChild(barBtn('Unlock','pri',function(){groups[sel.h].splice(sel.g,1);sel=null;ms=[];draw();}));
    bar.appendChild(barBtn('Cancel','',function(){sel=null;ms=[];draw();}));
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
  if(ms.length>1){
    var nA=ms.filter(function(m){return m.h===0;}).length, nB=ms.length-nA;
    msg('Selected: '+nA+' in hand A, '+nB+' in hand B.'+(nA!==nB&&nA&&nB?' Pick the same number in each hand to swap.':(nA&&nB?' Press SWAP (right side).':'')));
    bar.appendChild(barBtn('Lock group','pri',function(){groups[ms[0].h].push(ms.map(function(x){return S0.rack[x.h][x.i];}));sel=null;ms=[];draw();},nA&&nB));
    bar.appendChild(barBtn('Clear','',function(){sel=null;ms=[];draw();}));
    if(s.waiting==='discard'&&s.wins&&s.wins.length){s.wins.forEach(function(w){bar.appendChild(barBtn('MAH JONG hand '+'AB'.charAt(w.h)+': '+w.name,'red',function(){call('mahjong',w.h);}));});}
    return;
  }
  if(s.waiting==='discard'){
    if(s.wins&&s.wins.length){s.wins.forEach(function(w){bar.appendChild(barBtn('MAH JONG hand '+'AB'.charAt(w.h)+': '+w.name,'red',function(){call('mahjong',w.h);}));});}
    if(sel&&s.rack[sel.h][sel.i]){
      var c0=s.rack[sel.h][sel.i];
      msg('Selected: <b>'+esc(c0)+'</b>');
      bar.appendChild(barBtn('Throw away','pri',function(){var c=s.rack[sel.h][sel.i];throwFrom=tileRect(sel.h,sel.i);sel=null;ms=[];call('discard',c);}));
      bar.appendChild(barBtn('Move to hand '+'AB'.charAt(1-sel.h),'',function(){moveSel();},s.done[1-sel.h]!==null&&s.done[1-sel.h]!==undefined));
      bar.appendChild(barBtn('Lock…','',function(){lk={h:sel.h,sel:[{h:sel.h,i:sel.i}]};sel=null;ms=[];draw();}));
      if(s.kongs.indexOf(c0)>=0){bar.appendChild(barBtn('Kong','',function(){var c=s.rack[sel.h][sel.i];sel=null;ms=[];call('kong',c);}));}
      bar.appendChild(barBtn('Cancel','',function(){sel=null;ms=[];draw();}));
    }else{
      msg(esc(sugMsg||s.msg||'Your turn.'));
      if(s.kongs.length){s.kongs.forEach(function(k){bar.appendChild(barBtn('Kong '+k,'',function(){call('kong',k);}));});}
      if(prev){bar.appendChild(barBtn('Undo move','',function(){var p=prev;prev=null;setArr(p[0],p[1],true);}));}
    }
    return;
  }
  if(sel&&s.rack[sel.h][sel.i]){
    msg('Selected: <b>'+esc(s.rack[sel.h][sel.i])+'</b>');
    bar.appendChild(barBtn('Move to hand '+'AB'.charAt(1-sel.h),'',function(){moveSel();}));
    bar.appendChild(barBtn('Lock…','',function(){lk={h:sel.h,sel:[{h:sel.h,i:sel.i}]};sel=null;ms=[];draw();}));
    bar.appendChild(barBtn('Cancel','',function(){sel=null;ms=[];draw();}));
    return;
  }
  msg(esc(s.msg||(s.turn===1?esc(s.opp)+' is thinking…':'')));
  if(prev){bar.appendChild(barBtn('Undo move','',function(){var p=prev;prev=null;setArr(p[0],p[1],true);}));}
}
function moveSel(){moveTile(sel.h,sel.i);}
function doSwap(){
  var A=S0.rack[0].slice(),B=S0.rack[1].slice(), from=sw.h===0?A:B, to=sw.h===0?B:A;
  var mv=sw.sel.concat(sw.back).map(function(x){return {c:S0.rack[x.h][x.i],from:tileRect(x.h,x.i),h:1-x.h};});
  var out=sw.sel.map(function(x){return S0.rack[x.h][x.i];}), inn=sw.back.map(function(x){return S0.rack[x.h][x.i];});
  var fi=sw.sel.map(function(x){return x.i;}).sort(function(a,b){return b-a;}), ti=sw.back.map(function(x){return x.i;}).sort(function(a,b){return b-a;});
  fi.forEach(function(i){from.splice(i,1);}); ti.forEach(function(i){to.splice(i,1);});
  inn.forEach(function(c){from.push(c);}); out.forEach(function(c){to.push(c);});
  sw=null; setArr(A,B); trailMoves(mv);
}
var cs=[{m:'top',k:0},{m:'top',k:0}], cslot=0, holdUntil=0;
function cview(h){var L=(S0.coach&&S0.coach[h])||[];return cs[h].m==='top'?L.slice(0,10):L;}
function famPresent(V){var F=S0.fams||[],has={};V.forEach(function(c){has[c.f]=1;});return F.filter(function(f){return has[f[0]];});}
function cardHtml(h){
  var s=S0,d=s.done[h],V=cview(h),k=Math.min(cs[h].k,Math.max(V.length-1,0));cs[h].k=k;var c=V[k],all=(s.coach&&s.coach[h])||[];
  var o='<div class="cc" data-h="'+h+'"><div class="h">';
  if(innerWidth<900&&!STACK){o+='<span class="csl"><button data-sl="0" class="'+(h===0?'on':'')+'">A</button><button data-sl="1" class="'+(h===1?'on':'')+'">B</button><button class="cmag'+(MAG?' on':'')+'" title="Magnifier: press and hold, then slide over any tile">&#128269;</button></span>';}
  if(innerWidth>=900||STACK){o+='<span class="cab">'+'AB'.charAt(h)+'</span>'+(STACK&&h===0?'<span class="csl"><button class="cmag'+(MAG?' on':'')+'" title="Magnifier">&#128269;</button></span>':'');}
  if(d){o+='<span class="chn">Hand '+'AB'.charAt(h)+' finished: '+esc(d.name)+'</span></div></div>';return o;}
  if(!c){o+='<span class="chn">Hand '+'AB'.charAt(h)+'</span></div><div class="ds">No suggestion yet.</div></div>';return o;}
  var rank=all.indexOf(c)+1, on=s.pins[h]===c.i;
  o+='<span class="chn"><span class="cmq"><span>'+rank+'. '+esc(c.name)+' <small>(p.'+c.page+')</small></span></span></span><button data-p="'+h+'" data-i="'+c.i+'" class="pbtn'+(on?' on':'')+'">'+(on?'Playing':'Play')+'</button></div>';
  o+='<div class="nd">'+c.tiles.map(function(t){return '<span class="ct'+(t[1]?' r':'')+'">'+tl(t[0],'','')+'</span>';}).join('')+'</div>';
  o+='<div class="ds cmq"><span>'+esc(c.desc||'')+'</span></div>';
  o+='<div class="ctg"><button data-m="top" data-h="'+h+'" class="'+(cs[h].m==='top'?'on':'')+'">Top 10</button><button data-m="all" data-h="'+h+'" class="'+(cs[h].m==='all'?'on':'')+'">All hands</button>'+(innerWidth<900&&(!STACK||h===1)?'<button class="csug" data-sug="1">Suggest swap</button>':'')+'<span class="chs"><button data-hs="-1" data-h="'+h+'">&lsaquo;</button><small>'+(k+1)+'/'+V.length+'</small><button data-hs="1" data-h="'+h+'">&rsaquo;</button></span></div>';
  var P=famPresent(V),ci2=-1;P.forEach(function(f,x){if(f[0]===c.f){ci2=x;}});
  var nx=ci2>=0?P[ci2+1]:null, pv=ci2>0?P[ci2-1]:null, cu=ci2>=0?P[ci2]:null;
  o+='<div class="cfr"><button data-fs="-1" data-h="'+h+'"'+(pv?'':' disabled')+'>&#9664;</button>'+
     '<button data-fj="'+(cu?cu[0]:'')+'" data-h="'+h+'" class="on">'+esc(cu?cu[1]:'-')+'</button>'+
     '<button data-fj="'+(nx?nx[0]:'')+'" data-h="'+h+'"'+(nx?'':' disabled')+'>'+esc(nx?nx[1]:'')+'</button>'+
     '<button data-fs="1" data-h="'+h+'"'+(nx?'':' disabled')+'>&#9654;</button></div></div>';
  return o;
}
function drawCoach(){
  var o='';
  if(innerWidth<900&&!STACK){o=cardHtml(cslot);}else if(innerWidth<900){o=cardHtml(0)+cardHtml(1);}else{o=cardHtml(0)+cardHtml(1)+'<div class="csw"><button class="csug" data-sug="1">Suggest swap</button></div>';}
  $('coach').innerHTML=o;$('coach').classList.toggle('stk',innerWidth<900&&STACK);
  coachSize();
  document.querySelectorAll('#coach .cmq').forEach(function(m){var i=m.firstElementChild;if(i&&i.scrollWidth>m.clientWidth+2){i.style.setProperty('--d',(m.clientWidth-i.scrollWidth-4)+'px');m.classList.add('run');}});
}
function coachStep(h,dir){var V=cview(h);if(!V.length){return;}cs[h].k=(cs[h].k+dir+V.length)%V.length;drawCoach();}
function coachFam(h,id){var V=cview(h);for(var i=0;i<V.length;i++){if(V[i].f===id){cs[h].k=i;break;}}drawCoach();}
function coachFamStep(h,dir){var V=cview(h),c=V[cs[h].k];if(!c){return;}var P=famPresent(V),x=-1;P.forEach(function(f,q){if(f[0]===c.f){x=q;}});var t=P[x+dir];if(t){coachFam(h,t[0]);}}
(function(){
  var x0=null;
  document.addEventListener('touchstart',function(e){if(e.target.closest&&e.target.closest('#coach')){holdUntil=Date.now()+9000;x0=e.touches[0].clientX;}else{x0=null;}},{passive:true});
  document.addEventListener('touchend',function(e){
    if(x0===null||!S0||!S0.rack){return;}var dx=e.changedTouches[0].clientX-x0;x0=null;
    if(Math.abs(dx)>45){var cc=e.target.closest&&e.target.closest('.cc'),h=cc?+cc.getAttribute('data-h'):cslot;coachStep(h,dx<0?1:-1);}
  },{passive:true});
  setInterval(function(){
    if(!S0||!S0.pins||innerWidth>=900||Date.now()<holdUntil||S0.pins[0]==null||S0.pins[1]==null){return;}
    cslot=1-cslot;var L=(S0.coach&&S0.coach[cslot])||[],ix=-1;L.forEach(function(c,q){if(c.i===S0.pins[cslot]){ix=q;}});
    if(ix>=0){if(ix>=10){cs[cslot].m='all';}cs[cslot].k=ix;}
    drawCoach();var cc=document.querySelector('#coach .cc');if(cc&&cc.animate){cc.animate([{transform:'translateX(60%)',opacity:0},{transform:'none',opacity:1}],{duration:380,easing:'ease-out'});}
  },3600);
})();

var MAG=false, magDown=false, magHold=false, magT=0, magEl=null;
function magShow(x,y){
  var e=document.elementFromPoint(x,y),t=null;if(e&&e.closest){t=e.closest('.t');if(!t){var q=e.closest('.tp');if(q){t=q.querySelector('.t');}}}
  if(!magEl){magEl=document.createElement('div');magEl.id='smag';document.body.appendChild(magEl);}
  if(!t){magEl.style.display='none';return;}
  var c=(t.querySelector('b')||{}).textContent||'';
  magEl.innerHTML=tl(c,'','');magEl.style.display='block';
  var w=Math.round(innerWidth*0.17);w=Math.max(54,Math.min(w,80));var hh=Math.round(w/.76);
  magEl.firstChild.style.setProperty('--h',hh+'px');
  var top=y-38-hh;if(top<48){top=y+38;}
  var left=Math.max(4,Math.min(innerWidth-w-4,x-w/2));
  magEl.style.left=left+'px';magEl.style.top=top+'px';
}
function magHide(){if(magEl){magEl.style.display='none';}}
(function(){
  document.addEventListener('touchstart',function(e){
    var t=e.touches[0],btn=e.target.closest&&e.target.closest('.cmag');
    if(btn){magDown=true;magHold=false;magT=Date.now();magShow(-9,-9);e.preventDefault();return;}
    if(MAG&&!TOUR){magDown=true;magHold=true;magShow(t.clientX,t.clientY);}
  },{passive:false});
  document.addEventListener('touchmove',function(e){
    if(!magDown){return;}var t=e.touches[0];
    if(!magHold&&Date.now()-magT>300){magHold=true;}
    if(magHold){e.preventDefault();magShow(t.clientX,t.clientY);}
  },{passive:false});
  document.addEventListener('touchend',function(e){
    if(!magDown){return;}magDown=false;
    var btn=e.target.closest&&e.target.closest('.cmag');
    if(btn&&!magHold&&Date.now()-magT<300){MAG=!MAG;drawCoach();}
    magHide();magHold=false;
  },{passive:true});
  document.addEventListener('touchcancel',function(){magDown=false;magHold=false;magHide();},{passive:true});
})();
var fvMode=false, chatOpen=false, chatSeen=0, chatAuto=false, chatTmr=0, chatLen=-1;
function chatTimer(){clearTimeout(chatTmr);chatTmr=0;if(chatOpen&&chatAuto){chatTmr=setTimeout(function(){if(chatOpen&&chatAuto){chatOpen=false;chatAuto=false;draw();}},10000);}}
function drawChat(){
  var L=(S0&&S0.chat)||[], c=$('smchat');
  if(!S0||(!S0.online&&!(chatOpen&&fvMode))){c.classList.remove('on');c.classList.remove('fv');document.body.classList.remove('chat');return;}
  if(!S0.online&&!chatOpen){fvMode=false;}
  if(fvMode){chatAuto=false;}
  if(chatLen<0){chatLen=L.length;}
  else if(L.length>chatLen){var lm=L[L.length-1];chatLen=L.length;if(lm&&!lm[2]){if(!chatOpen){chatOpen=true;chatAuto=true;}chatTimer();}}
  var wide=innerWidth>=900;
  if(wide&&c.parentNode!==document.body){document.body.insertBefore(c,$('bar'));}
  else if(!wide&&c.parentNode!==document.body){document.body.insertBefore(c,$('bar'));}
  c.classList.toggle('on',chatOpen);c.classList.toggle('fv',fvMode&&chatOpen);document.body.classList.toggle('chat',chatOpen);
  if(chatOpen&&fvMode){try{parent.MJ.fview($('smfv'));}catch(e){}}
  if(chatOpen){chatSeen=L.length;var box=$('smcl');
    box.innerHTML=L.map(function(m){return '<div class="cm'+(m[2]?' me':'')+'"><b class="cn'+((!m[2]&&S0.fr&&S0.fr.ok)?' ask':'')+'">'+esc(m[0])+':</b> '+bigE(m[1])+'</div>';}).join('');box.scrollTop=box.scrollHeight;setTimeout(function(){box.scrollTop=box.scrollHeight;},40);}
  $('bchat').className=(!chatOpen&&L.length>chatSeen)?'fl':(chatOpen?'on':'');
}
var frShow=0, frKind='', frDis=0, frNext=0, frGot=false, frDone='';
function drawFr(){
  var f=S0&&S0.fr,b=$('frb'),now=Date.now();
  if(!f){b.style.display='none';return;}
  if(f.fadd&&frDone!==f.fadd){frDone=f.fadd;frKind='done';frShow=now+3000;}
  if(!f.ok&&frKind!=='done'){b.style.display='none';return;}
  if(f.ok){
    if(f.got&&!frGot){frGot=true;frKind='got';frShow=now+7000;}
    if(!f.got){frGot=false;if(frKind==='got'){frShow=0;frKind='';}}
    if(frShow<=now&&frKind!=='got'&&frDis<2&&now>=frNext&&S0.phase==='play'&&S0.hand_no>=1){frKind='ask';frShow=now+7000;frNext=now+480000;}
  }
  if(frShow<=now){b.style.display='none';if(frKind!=='got'||!f.got){frKind='';}return;}
  var nm=esc(f.name),h='';
  if(frKind==='ask'){h='<span>Add <b>'+nm+'</b> as a friend?</span><button class="pri" id="fra">Add</button><button id="frn">Not now</button>';}
  else if(frKind==='got'){h='<span><b>'+nm+'</b> would like to be friends.</span><button class="pri" id="fra">Accept</button><button id="frn">Not now</button>';}
  else if(frKind==='sent'){h='<span>Request sent to '+nm+'.</span>';}
  else if(frKind==='done'){h='<span>You and <b>'+nm+'</b> are now friends.</span>';}
  if(b.dataset.k!==frKind){b.innerHTML=h;b.dataset.k=frKind;}
  b.style.display='flex';var br=$('bar').getBoundingClientRect();b.style.bottom=(innerHeight-br.top+6)+'px';
  var a=$('fra'),n=$('frn');
  if(a){a.onclick=function(){call('frq');frKind='sent';frShow=Date.now()+2500;b.dataset.k='';drawFr();};}
  if(n){n.onclick=function(){frDis++;frShow=0;frKind='';b.style.display='none';};}
}
setInterval(function(){try{drawFr();}catch(e){}},500);
function placeStatus(){
  var br=$('bar');if(br){br.style.display=(chatOpen&&!br.querySelector('button'))?'none':'';}
  var st=$('smst'),mg=document.querySelector('#bar .msg');
  if(mg&&document.body.classList.contains('demog')&&mg.textContent.indexOf('Demo mode')!==0){mg.textContent='Demo mode: sit back and watch. '+mg.textContent;}
  if(chatOpen&&S0&&S0.online&&mg){st.innerHTML=mg.innerHTML;st.style.display='block';mg.style.display='none';}
  else{st.innerHTML='';st.style.display='none';}
}
function trimStrip(){
  var st=$('strip'),pg=$('pg'),mid=$('mid');if(!st||!pg||!mid){return;}
  st.style.height='';st.style.alignSelf='';
  if(page!==0){return;}
  var hb=pg.querySelectorAll('.hb'),last=hb.length?hb[hb.length-1]:null;if(!last){return;}
  var r=last.getBoundingClientRect(),mr=pg.getBoundingClientRect();
  var hgt=Math.round(r.bottom-mr.top)+2;
  if(hgt>60&&hgt<mid.clientHeight-8){st.style.alignSelf='flex-start';st.style.height=hgt+'px';}
  if((innerWidth<900||chatOpen)&&hgt>60&&!TOUR){mid.style.flex='0 0 auto';mid.style.height=(hgt+8)+'px';document.body.classList.add('trim');}   /* phone: everything under Hand B moves up, the coach card gets the room */
  else{mid.style.flex='';mid.style.height='';}
  coachSize();
}
function coachSize(){
  var cc=document.querySelector('#coach .nd'),co=$('coach');if(!cc||!co){return;}
  var wide=innerWidth>=900;
  if(wide){cc.classList.remove('two');return;}
  var wantStack=document.body.classList.contains('trim')&&co.clientHeight>=385;
  if(wantStack!==STACK){STACK=wantStack;drawCoach();return;}
  var card=co.querySelector('.cc'),nd=cc,others=14;[].forEach.call(card.children,function(k){if(k!==nd){others+=k.offsetHeight+4;}});
  var availH=co.clientHeight-others-14,availW=co.clientWidth-30;
  var one=Math.floor(availW/14/0.8), byW2=Math.floor((availW)/7/0.82);
  var chTwo=Math.min(byW2,Math.floor(availH/2)-4,58);
  var ch=chTwo>=36?chTwo:28;
  if(STACK){ch=Math.min(Math.max(26,one),32);cc.classList.remove('two');}
  document.documentElement.style.setProperty('--ch',ch+'px');
  if(!STACK){nd.classList.toggle('two',chTwo>=36);}
}
function draw(){
  if(!S0||S0.phase==='idle'){return;}
  $('bauto').textContent=S0.auto?'Stop auto':'Autoplay'; $('bauto').className=S0.auto?'on':'';
  $('bauto').style.display=S0.online?'none':''; $('bfr').style.display=S0.online?'none':''; $('bchat').style.display=S0.online?'':'none'; $('blobby').style.display=S0.online?'':'none'; $('sminv').style.display=(S0.online&&!S0.guest)?'':'none'; drawChat();
  var dm=$('smdemo'); dm.style.display=(S0.online&&!S0.guest)?'':'none'; dm.textContent=S0.demo?'Demo mode on':'Demo mode off'; dm.className=S0.demo?'on':'';
  document.body.classList.toggle('demo',!!S0.demo); document.body.classList.toggle('demog',!!(S0.demo&&S0.guest));
  var nA=ms.filter(function(m){return m.h===0;}).length, nB=ms.length-nA, rdy=!S0.auto&&nA>0&&nA===nB&&page===0;
  $('psw').className=rdy?'rdy':''; $('psw').disabled=!rdy; $('psw').textContent=rdy?'SWAP '+nA+'\u21C4'+nB:'SWAP';
  fit(); drawOpp(); drawMain(); drawBar(); placeStatus(); drawCoach(); trimStrip(); drawFr();
  var r=$('res');
  if(S0.phase==='over'&&S0.result){
    $('resbox').innerHTML='<h2>'+(S0.result.winner===0?'You win!':S0.result.winner===1?esc(S0.opp)+' wins':'Draw')+'</h2><p>'+esc(S0.result.text)+'</p><button class="pri" id="rnext"'+(S0.nextp&&S0.nextp[0]?' disabled':'')+'>'+(S0.nextp&&S0.nextp[0]?'Waiting for '+esc(S0.opp)+'...':'Next hand')+'</button><button id="rback">'+'Menu'+'</button>';
    r.classList.add('on');
    $('rnext').onclick=function(){r.classList.remove('on');sel=null;ms=[];sw=null;prev=null;call('next');};
    $('rback').onclick=function(){call('back');};
  }else{r.classList.remove('on');}
}
var throwFrom=null;
function tileRect(h,i){var e=document.querySelector('.tp[data-h="'+h+'"][data-i="'+i+'"]');return e?e.getBoundingClientRect():null;}
function ghostAt(c,x,y,sz,life,flt){
  var g=document.createElement('div');g.style.cssText='position:fixed;z-index:29;pointer-events:none;left:0;top:0;transform:translate('+x+'px,'+y+'px);filter:'+flt;
  g.innerHTML=tl(c,'','style="--h:'+sz+'px"');document.body.appendChild(g);
  g.animate([{opacity:.5},{opacity:0}],{duration:life,easing:'ease-out'}).onfinish=function(){g.remove();};
}
function flight(c,from,to,sz,dur,cb,flt,arc){
  var d=document.createElement('div');d.style.cssText='position:fixed;z-index:30;pointer-events:none;left:0;top:0;filter:drop-shadow(0 4px 6px #000a)';
  d.innerHTML=tl(c,'','style="--h:'+sz+'px"');document.body.appendChild(d);
  var w=sz*.76,sx=from.x-w/2,sy=from.y-sz/2,ex=to.x-w/2,ey=to.y-sz/2,t0=performance.now(),last=0;
  function step(now){
    var k=Math.min(1,(now-t0)/dur),e=k*k*(3-2*k),x=sx+(ex-sx)*e,y=sy+(ey-sy)*e-Math.sin(k*Math.PI)*(arc||0),z=1-(arc?0.55:0.1)*k;
    d.style.transform='translate('+x+'px,'+y+'px) scale('+z+')';
    if(now-last>30){last=now;ghostAt(c,x,y,sz*z,420,flt);}
    if(k<1){requestAnimationFrame(step);}else{d.remove();if(cb){cb();}}
  }
  requestAnimationFrame(step);
}
function puff(x,y){
  for(var k=0;k<10;k++){
    var a=k/10*6.283+Math.random()*.5,r=18+Math.random()*22,p=document.createElement('div');
    p.style.cssText='position:fixed;z-index:31;pointer-events:none;left:'+(x-8)+'px;top:'+(y-8)+'px;width:16px;height:16px;border-radius:50%;background:radial-gradient(circle,#fafafa,#9a9a9a);';
    document.body.appendChild(p);
    p.animate([{transform:'translate(0,0) scale(.4)',opacity:.95},{transform:'translate('+Math.cos(a)*r+'px,'+Math.sin(a)*r+'px) scale(2.4)',opacity:0}],{duration:700,easing:'ease-out'}).onfinish=(function(q){return function(){q.remove();};})(p);
  }
}
function fly(l){
  try{
    var sv=$('opp').querySelector('svg'); if(!sv){return;}
    var tr=sv.getBoundingClientRect(), to={x:tr.left+tr.width/2,y:tr.top+tr.height/2}, from;
    if(l.by){var ob=$('opp').querySelectorAll('.ob'),b0=ob[ob.length-1]||sv,r0=b0.getBoundingClientRect();from={x:r0.left+r0.width/2,y:r0.top+r0.height/2};}
    else if(throwFrom){from={x:throwFrom.left+throwFrom.width/2,y:throwFrom.top+throwFrom.height/2};}
    else{var m=$('main').getBoundingClientRect();from={x:m.left+m.width/2,y:m.top+m.height/2};}
    throwFrom=null;
    flight(l.tile,from,to,46,720,function(){puff(to.x,to.y);},'sepia(1) saturate(5) hue-rotate(-15deg)',0);
  }catch(e){}
}
function trailMoves(list){
  var used={};
  list.forEach(function(m){
    if(!m.from){return;}
    var els=document.querySelectorAll('.tp[data-h="'+m.h+'"]');
    for(var k=0;k<els.length;k++){
      var e=els[k],key=m.h+'_'+e.getAttribute('data-i'),im=e.querySelector('img');
      if(!used[key]&&im&&im.alt===m.c){
        used[key]=1;var r=e.getBoundingClientRect();e.style.visibility='hidden';
        (function(el,mm){flight(mm.c,{x:mm.from.left+mm.from.width/2,y:mm.from.top+mm.from.height/2},{x:r.left+r.width/2,y:r.top+r.height/2},Math.max(26,mm.from.height||40),520,function(){el.style.visibility='';},'hue-rotate(150deg) saturate(2)',24);})(e,m);
        break;
      }
    }
  });
}
/* drag a tile: onto the wall picture to throw it away, onto the other hand to move it */
var drag=null,dragged=0;
function dropTarget(x,y){
  if(!drag){return null;}
  var sv=$('opp').querySelector('svg');
  if(sv&&S0&&S0.waiting==='discard'){var r=sv.getBoundingClientRect();if(x>=r.left-14&&x<=r.right+14&&y>=r.top-14&&y<=r.bottom+14){return {k:'throw',el:sv};}}
  var hbs=document.querySelectorAll('#pg .hb');
  for(var k=0;k<hbs.length&&k<2;k++){var q=hbs[k].getBoundingClientRect();if(k!==drag.h&&!(S0.done&&S0.done[k])&&x>=q.left&&x<=q.right&&y>=q.top&&y<=q.bottom){return {k:'move',h:k,el:hbs[k]};}}
  return null;
}
function dragClear(){document.querySelectorAll('.dz').forEach(function(e){e.classList.remove('dz');});}
document.addEventListener('pointerdown',function(e){
  drag=null;
  if((e.button||0)>0||!S0||S0.auto||page!==0||lk||sw){return;}
  var tp=e.target.closest&&e.target.closest('.tp');if(!tp){return;}
  drag={el:tp,h:+tp.getAttribute('data-h'),i:+tp.getAttribute('data-i'),x:e.clientX,y:e.clientY,on:false};
});
document.addEventListener('pointermove',function(e){
  if(!drag){return;}
  var dx=e.clientX-drag.x,dy=e.clientY-drag.y;
  if(!drag.on){
    if(dx*dx+dy*dy<121){return;}
    var c=S0.rack[drag.h]&&S0.rack[drag.h][drag.i];if(!c){drag=null;return;}
    drag.on=true;drag.c=c;drag.sz=Math.max(50,TH);
    var g=document.createElement('div');g.style.cssText='position:fixed;z-index:40;pointer-events:none;left:0;top:0;filter:drop-shadow(0 8px 10px #000a)';
    g.innerHTML=tl(c,'','style="--h:'+drag.sz+'px"');document.body.appendChild(g);drag.g=g;drag.el.style.opacity='.3';
  }
  drag.g.style.transform='translate('+(e.clientX-drag.sz*.38)+'px,'+(e.clientY-drag.sz-16)+'px)';
  dragClear();var t=dropTarget(e.clientX,e.clientY);if(t){t.el.classList.add('dz');}
  e.preventDefault();
},{passive:false});
function dragEnd(e,ok){
  if(!drag){return;}
  var d=drag;
  if(!d.on){drag=null;return;}
  dragged=Date.now();
  var t=ok?dropTarget(e.clientX,e.clientY):null,gr=d.g.getBoundingClientRect();drag=null;
  dragClear();d.g.remove();d.el.style.opacity='';
  if(!t||!S0||!S0.rack[d.h]||S0.rack[d.h][d.i]!==d.c){return;}
  if(t.k==='throw'){throwFrom=gr;sel=null;ms=[];call('discard',d.c);}
  else{moveTile(d.h,d.i,gr);}
}
document.addEventListener('pointerup',function(e){dragEnd(e,true);});
document.addEventListener('pointercancel',function(e){dragEnd(e,false);});
function moveTile(h,i,fromRect){
  var A=S0.rack[0].slice(),B=S0.rack[1].slice(),L=h?B:A,O=h?A:B;
  var c=L.splice(i,1)[0];O.push(c);var mv=[{c:c,from:fromRect||tileRect(h,i),h:1-h}];sel=null;ms=[];setArr(A,B);trailMoves(mv);
}
window.SM=function(a){
  if(TOUR){return;}
  var was=S0&&S0.rack?JSON.stringify(S0.rack):'';
  S0=a; sugMsg=''; if(!a.rack){return;}
  if(a.online&&!a.guest&&!TOUR){try{var RR=parent.MJ.rooms;RR.setInfo({playing:true,free:0,names:[a.me,a.opp]});RR.alive();parent.MJ.spec.cast(specSiam(a));}catch(e){}}
  if(sel&&sel.i!==undefined&&!S0.rack[sel.h][sel.i]){sel=null;ms=[];}
  if(S0.auto){sel=null;ms=[];sw=null;lk=null;}
  if(ms.some(function(m){return S0.rack[m.h][m.i]!==m.c;})){ms=[];sel=null;}
  draw();
  if(a.last&&a.last.n&&a.last.n!==lastN){lastN=a.last.n;fly(a.last);}
};
document.addEventListener('click',function(e){
  var t=e.target;
  if(Date.now()-dragged<500){return;}
  if(S0&&S0.auto){return;}
  var plb=t.closest&&t.closest('.pl');
  if(plb&&S0&&!plb.disabled){
    var ph=+plb.getAttribute('data-h');
    if(plb.getAttribute('data-a')==='u'){groups[ph].splice(+plb.getAttribute('data-g'),1);}
    else{var li2=plb.getAttribute('data-l').split(',').map(Number);groups[ph].push(li2.map(function(i){return S0.rack[ph][i];}));}
    sel=null;ms=[];draw();return;
  }
  var lg=t.closest&&t.closest('.lgt');
  if(lg&&lg.classList.contains('xs')){return;}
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
    var mk=ms.findIndex(function(m){return m.h===h&&m.i===i;});
    if(mk>=0){ms.splice(mk,1);}else{ms.push({h:h,i:i,c:S0.rack[h][i]});}
    sel=ms.length===1?{h:ms[0].h,i:ms[0].i}:null;
    draw(); return;
  }
  var b=t.closest&&t.closest('button');
  if(b&&b.getAttribute('data-sug')){suggestSwap();return;}
  if(b&&b.getAttribute('data-sl')!==null){cslot=+b.getAttribute('data-sl');holdUntil=Date.now()+9000;drawCoach();return;}
  if(b&&b.getAttribute('data-m')){var hm=+b.getAttribute('data-h');cs[hm].m=b.getAttribute('data-m');cs[hm].k=0;drawCoach();return;}
  if(b&&b.getAttribute('data-hs')){coachStep(+b.getAttribute('data-h'),+b.getAttribute('data-hs'));return;}
  if(b&&b.getAttribute('data-fs')){coachFamStep(+b.getAttribute('data-h'),+b.getAttribute('data-fs'));return;}
  if(b&&b.getAttribute('data-fj')){coachFam(+b.getAttribute('data-h'),b.getAttribute('data-fj'));return;}
  if(b&&b.getAttribute('data-p')!==null){var h3=+b.getAttribute('data-p'),ix=+b.getAttribute('data-i');call('pin',h3,S0.pins[h3]===ix?-1:ix);return;}
});
function doMSwap(){
  var A=S0.rack[0].slice(),B=S0.rack[1].slice();
  var ia=ms.filter(function(m){return m.h===0;}).map(function(m){return m.i;}), ib=ms.filter(function(m){return m.h===1;}).map(function(m){return m.i;});
  if(!ia.length||ia.length!==ib.length){return;}
  var mv=ms.map(function(m){return {c:m.c,from:tileRect(m.h,m.i),h:1-m.h};});
  var ca=ia.map(function(i){return A[i];}), cb=ib.map(function(i){return B[i];});
  ia.sort(function(a,b){return b-a;}).forEach(function(i){A.splice(i,1);}); ib.sort(function(a,b){return b-a;}).forEach(function(i){B.splice(i,1);});
  cb.forEach(function(c){A.push(c);}); ca.forEach(function(c){B.push(c);});
  sel=null;ms=[];setArr(A,B);trailMoves(mv);
}
$('psw').onclick=doMSwap;
$('bsmnu').onclick=function(e){e.stopPropagation();$('smmnu').classList.toggle('on');};
document.addEventListener('click',function(){$('smmnu').classList.remove('on');});
function goFull(){try{if(window.py_fullscreen){py_fullscreen();}else if(document.fullscreenElement){document.exitFullscreen();}else{document.documentElement.requestFullscreen();}}catch(e){}}
$('smfull').onclick=goFull;$('bfull').onclick=goFull;
$('sminv').onclick=function(){call('lobby');};
$('smdemo').onclick=function(){call('demo',S0&&S0.demo?0:1);};
$('bfr').onclick=function(){if(chatOpen&&fvMode){chatOpen=false;fvMode=false;}else{chatOpen=true;fvMode=true;chatAuto=false;clearTimeout(chatTmr);}draw();};
$('smfb').onclick=function(){if(S0&&S0.online){fvMode=!fvMode;}else{chatOpen=false;fvMode=false;}draw();if(!fvMode&&chatOpen){setTimeout(function(){try{$('smcx').focus();}catch(e){}},50);}};
$('smcl').onclick=function(e){var n=e.target.closest&&e.target.closest('.cn.ask');if(n&&S0&&S0.fr&&S0.fr.ok){call('frq');frKind='sent';frShow=Date.now()+2500;$('frb').dataset.k='';drawFr();}};
setInterval(function(){var n=0,ar=false;try{n=parent.MJ.friendsOnline();ar=parent.MJ.friendsArrived();}catch(e){}var t='\uD83D\uDC65 '+n;['bfr','smfb'].forEach(function(i){var x=$(i);if(x){if(x.textContent!==t){x.textContent=t;}x.style.color=n?'#46d36b':'';x.classList.toggle('arr',ar&&!(i==='smfb'&&!chatOpen));}});$('bchat').classList.toggle('arr',ar&&!chatOpen);},1500);
$('bchat').onclick=function(){if(fvMode&&chatOpen){fvMode=false;draw();return;}chatOpen=!chatOpen;chatAuto=false;clearTimeout(chatTmr);if(chatOpen){chatSeen=(S0&&S0.chat||[]).length;}draw();if(chatOpen){setTimeout(function(){try{$('smcx').focus();}catch(e){}},50);}};
function bigE(t){var sp=null;try{sp=parent.MJ.emojiSplit(t);}catch(e){}return sp?'<div style="font-size:54px;line-height:1.1">'+esc(sp.e)+'</div>'+esc(sp.r):esc(t);}
function chatSend(){var x=$('smcx'),t=x.value.trim();if(t){call('chat',t);}x.value='';}
$('smce').onclick=function(){var c=$('smchat');if(c.classList.contains('em')){c.classList.remove('em');return;}c.classList.add('em');chatAuto=false;clearTimeout(chatTmr);var tb=$('smet');if(!tb.firstChild){try{parent.MJ.emojiTray(tb,{quick:function(t){call('chat',t);c.classList.remove('em');},face:function(ch){$('smcx').value+=ch;}});}catch(e){}}};
$('smcx').onfocus=function(){$('smchat').classList.remove('em');};
$('smcs').onclick=chatSend;$('smcx').oninput=function(){chatAuto=false;clearTimeout(chatTmr);};$('smcx').onkeydown=function(e){if(e.key==='Enter'){chatSend();}};
$('bauto').onclick=function(){sel=null;ms=[];sw=null;lk=null;call('auto');};
$('pup').onclick=function(){page=(page+1)%2;draw();};
$('pdn').onclick=function(){page=(page+1)%2;draw();};
$('blobby').onclick=function(){call('lobby');};
$('smleave').onclick=function(){call('back');};
$('smset').onclick=function(){try{sessionStorage.setItem('smgroups',JSON.stringify(groups));}catch(e){}call('settings');};
try{var _g=sessionStorage.getItem('smgroups');if(_g){sessionStorage.removeItem('smgroups');var _gg=JSON.parse(_g);if(_gg&&_gg.length===2){groups=_gg;}}}catch(e){}
$('smlearn').onclick=function(){$('smrules').click();};
$('smrules').onclick=function(){$('rulesbox').innerHTML=RULESHTML+'<button class="pri" id="rclose">Got it</button>';$('rules').classList.add('on');$('rclose').onclick=function(){$('rules').classList.remove('on');};};
window.addEventListener('resize',function(){draw();});

function tourState(){
  var A=['1B','2B','3B','4B','5B','6B','7B','8B','9B','5C','5C','5C','E','E'],B=['1C','1C','2O','2O','3B','3B','4C','4C','6O','6O','8B','8B','9C'];
  var HL=[['Run, Pung & Pair',9,'A run 1 to 9 in one suit, a pung and a pair','runs'],['Wriggly Snake',10,'A run 1 to 9 plus wind pairs','runs'],['Confused Gates',9,'Gates of mixed suits','runs'],['Crazy Chows',15,'Chows in all three suits','chows'],['Triple Chows',16,'Three chows of the same numbers','chows'],['Seven Twins',20,'7 pairs of same numbers in 2 suits','pairs'],['All Pair',21,'Seven pairs, one suit','pairs'],['Windfall',24,'Winds, dragons and a pair','winds'],['Four Winds',25,'A pung of each wind','winds'],['Dragon Pairs',26,'Pairs of dragons and winds','winds'],['Odd Pairs',22,'Pairs of odd numbers','pairs'],['Plain Chows',17,'Plain chows in one suit','chows']];
  function coach(T){return HL.map(function(h,k){return {i:100+k,name:h[0],page:h[1],away:k+1,desc:h[2],f:h[3],tiles:T.map(function(t,q){return [t,q>=T.length-3-(k%3)?1:0];})};});}
  return {phase:'play',me:'You',opp:'Opponent',faces:[0,1],wall:61,turn:0,dealer:0,hand_no:1,rack:[A.slice(),B.slice()],sets:[[],[]],done:[null,null],osets:[[],[]],odone:[null,null],ocount:[13,13],disc:[[],[]],drawn:null,waiting:'discard',claim:null,kongs:[],wins:[],msg:'Your turn: tap a tile to throw it away.',last:null,pins:[null,null],auto:false,ofish:[false,false],result:null,online:false,guest:false,chat:[],nextp:[false,false],coach:[coach(A),coach(B)],fams:[['runs','Runs'],['chows','Chows'],['pairs','Pairs'],['winds','Winds']]};
}
function tourSteps(){
  function T(t,el,act,ms){return {t:t,el:el,act:act,ms:ms};}
  return [
   T('Welcome! Siamese Mah Jong is for two players, and each of you plays TWO hands at the same time. Watch this short tour, then try it yourself.',null,function(){S0=tourState();cs=[{m:'top',k:0},{m:'top',k:0}];cslot=0;draw();}),
   T('First, the idea of the game. It uses the same tiles and the same book of hands as ordinary Mah Jong, but for just two players. The tiles are shuffled and each of you is dealt 27 tiles (the dealer gets 28), because each of you plays TWO hands at once.',null),
   T('You look at your tiles, pick a hand from the book for Hand A and another for Hand B, and try to collect the tiles that complete both. The Learn to play hub explains the finer points; this tour shows you the screen.',null),
   T('These are your tiles, split into Hand A (top two lines) and Hand B (bottom two lines). You win by completing both hands.','#main'),
   T('Your opponent plays two hands as well. You only see the backs of their tiles.','#opp'),
   T('The little table shows the wall, whose turn it is and who dealt. Every tile that is thrown flies to it and vanishes.','#opp svg'),
   T('The coach card suggests hands that are closest to your tiles. The number in front of the name is its rank: 1 is the closest hand. The red tiles are the ones you still need.','#coach .cc'),
   T('"Top 10" shows the ten closest hands. "All hands" lets you browse every hand in the book.','#coach .ctg',function(){cs[0].m='all';cs[0].k=0;drawCoach();}),
   T('The family buttons jump from family to family (Runs, Chows, Pairs, Winds...). The little arrows at each end step to the previous or next family.','#coach .cfr',function(){coachFamStep(0,1);}),
   T('Use the small arrows by the count to step through the hands one at a time. On a phone you can simply swipe the card sideways.','#coach .chs',function(){coachStep(0,1);}),
   T('Press Play to choose a hand to aim for. Choose one for Hand A and one for Hand B, and your cards will take turns showing them.','#coach .pbtn',function(){cs[0].m='top';cs[0].k=0;S0.pins=[S0.coach[0][0].i,S0.coach[1][5].i];drawCoach();}),
   T('A padlock locks a finished line (or a set you picked up) so it stays together. Locked tiles can\'t be thrown or swapped until you unlock them.','#pg .pl:not(.off)',function(){}),
   T('To swap tiles between your hands, tap some tiles in Hand A and the same number in Hand B, then press SWAP. Dragging a tile onto the other hand moves it across.','#strip',function(){var A=S0.rack[0].slice(),B=S0.rack[1].slice(),c=A.indexOf('E');var mv=[{c:'E',from:tileRect(0,c),h:1}];A.splice(c,1);B.push('E');setArr(A,B);trailMoves(mv);}),
   T('To throw a tile away, tap it and press Throw away, or drag it onto the little table. It flies there and vanishes in a puff of smoke.','#opp svg',function(){var A=S0.rack[0].slice(),c=A.indexOf('5C');throwFrom=tileRect(0,c);fly({tile:'5C',by:0});}),
   T('Your opponent throws tiles too. You may claim a thrown tile for either hand to make a pung or kong, or to go out. There are no chows in Siamese.','#opp',function(){fly({tile:'3O',by:1});}),
   T('When both hands are complete you win. If the wall runs out first, the player with more completed hands wins. That is the basic game: enjoy it!',null,function(){})
  ];
}
function tourEnd(){
  TOUR=false;S0=null;
  ['opp','main','bar','coach','strip'].forEach(function(i){var e=$(i);if(e){e.innerHTML='';}});
  learnMenu();
}
function startTour(){call('tourdone');$('rules').classList.remove('on');TOUR=true;Tour.run(tourSteps(),{title:'Show me',onend:tourEnd});}
function learnMenu(){
  $('rulesbox').innerHTML='<h3>Learn Siamese</h3><p>Two ways to learn. <b>Read me</b> explains the rules in writing. <b>Show me</b> plays a short demonstration with pop-up notes. You can pause it, step through it or leave it at any time.</p><button class="pri" id="lsm">Show me</button><button id="lrd">Read me</button><button id="lgo">Start playing</button><button id="lbk">Back to menu</button>';
  $('rules').classList.add('on');
  $('lsm').onclick=startTour;
  $('lrd').onclick=function(){$('rulesbox').innerHTML=RULESHTML+LEARNX+'<button class="pri" id="rgo">Start playing</button><button id="rback">Back</button>';$('rgo').onclick=function(){$('rules').classList.remove('on');call('go');};$('rback').onclick=learnMenu;};
  $('lgo').onclick=function(){$('rules').classList.remove('on');call('go');};
  $('lbk').onclick=function(){call('back');};
}
if(LEARN){if(AUTOTOUR){startTour();}else{learnMenu();}}
setTimeout(function(){call('ready');},50);
"""


def page(learn=False, tour=False):
    import json
    import mj_engine as E
    names = E.TR.NAMES + ["JK"]
    js = (JS.replace("@@NAMES@@", json.dumps(names)))
    pre = "var LEARN=%s;var AUTOTOUR=%s;var RULESHTML=%s;var LEARNX=%s;" % ("true" if learn else "false", "true" if tour else "false", json.dumps(RULES), json.dumps(LEARN_EXTRA))
    import mj_tour
    return ("<!doctype html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1,viewport-fit=cover'>"
            "<title>Siamese</title><style>" + CSS + mj_tour.TOUR_CSS + "</style></head><body>" + BODY + "<script>" + mj_tour.TOUR_JS + pre + js.replace("</", "<\\/") + "</script></body></html>")
