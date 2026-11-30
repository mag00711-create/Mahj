# (c) 2026 Chris B (Mag00711@gmail.com). All rights reserved.
"""Stage 0 of the Learn to play hub: Setting up the game (animated, British Mah Jong, UK club guides)."""

CSS = r"""
.suwrap{display:flex;gap:18px;flex-wrap:wrap;align-items:flex-start;margin-top:8px}
.suside{flex:1 1 360px;min-width:280px;max-width:540px}
#suv{width:100%;height:auto;max-height:80vh;display:block;border-radius:26px;background:#0e3b25}
.sumain{flex:1 1 300px;min-width:260px}
.sucap{background:#1d2c23;border:1px solid #4d6a57;border-radius:12px;padding:14px 16px;font-size:18px;line-height:1.5;min-height:120px}
.sunote{margin-top:10px;font-size:14.5px;color:#b9c9bd;border-top:1px solid #3a5443;padding-top:8px;line-height:1.45}
.sudots{display:flex;gap:6px;margin:12px 0 4px;flex-wrap:wrap}
.sudots i{width:26px;height:6px;border-radius:3px;background:#3a5443;display:block}
.sudots i.on{background:#39ff6a}.sudots i.cur{background:#ffd54a}
.suopt{display:flex;gap:16px;flex-wrap:wrap;margin-top:10px;font-size:14px;color:#b9c9bd}
.suopt label{cursor:pointer}
.sunotebox{background:#2a2f1d;border:1px solid #a58a2c;border-radius:10px;padding:12px 15px;margin:10px 0;line-height:1.55;font-size:16.5px}
.suq{background:#1d2c23;border:1px solid #4d6a57;border-radius:12px;padding:12px 15px;margin:12px 0}
.suq b{font-size:17px}
.sua{display:flex;gap:8px;margin-top:8px;flex-wrap:wrap}
.sua button.on{outline:2px solid #ffd54a;background:#2b4a36}
.sur{color:#d9ffe6;margin-top:9px;font-size:15.5px;line-height:1.5}
.sulist{margin:6px 0 4px 18px;line-height:1.7}
.sulist a{color:#ffd54a;cursor:pointer}
#suv text{font-family:inherit;pointer-events:none}
"""

JS = r"""
(function(){
var Q={}, TM=[], ST={s:0,b:0,auto:false,still:false}, SC=[];
var RT=[0,-90,180,90], PITCH=10, TW=8.5, TH=13, WR=96, WN=['East','South','West','North'];
try{ST.still=localStorage.getItem('mjSuStill')==='1';}catch(e){}
GL['goulash']='A fresh hand played after a drawn game (the wall ran out and nobody won). Everyone swaps tiles three times before play starts, and no chows are allowed except in a special hand. Groups vary, so ask yours.';
GL['flower wall']='The last 14 tiles of the wall, set apart for replacement tiles. Flowers, seasons and kongs are replaced from here.';
GL['dealer']='East. The dealer takes the extra 14th tile and throws first. The dealer stays dealer while East keeps winning.';
GL['wash-out']='A drawn hand: the wall ran out and nobody went Mah Jong.';
function sE(t,a,p){var e=document.createElementNS('http://www.w3.org/2000/svg',t),k;for(k in a){e.setAttribute(k,a[k]);}if(p){p.appendChild(e);}return e;}
function gp(w,x,y){var a=RT[w]*Math.PI/180;return [260+x*Math.cos(a)-y*Math.sin(a),260+x*Math.sin(a)+y*Math.cos(a)];}
function sx(i,n){return (i-(n-1)/2)*PITCH;}
function nS(){return isDone('su_fl0')?17:18;}
function tmo(fn,ms){TM.push(setTimeout(fn,ms));}
function stop(){TM.forEach(clearTimeout);TM=[];}
function later(fn,ms,d){if(d===0){fn();}else{tmo(fn,ms);}}
function spos(w,i){var s=Q.ST[w][i];return gp(w,(s.x-260)+(s.dx||0),WR);}
function seq(n,bw,k){var a=[],w=bw,i=n-1-k;while(a.length<n*4){a.push([w,i]);i--;if(i<0){w=(w+3)%4;i=n-1;}}return a;}

/* ---------- the table ---------- */
function base(o){o=o||{};var n=nS(),svg=document.getElementById('suv'),w,i,d;
 svg.innerHTML='';
 Q={n:n,bw:2,k:6,ST:[[],[],[],[]],WG:[],WI:[],HD:[],HT:[],LB:[],hn:[0,0,0,0],names:['You','Player B','Player C','Player D'],wind:['','','','']};
 d=sE('defs',{},svg);var m=sE('marker',{id:'suah',viewBox:'0 0 10 10',refX:'7',refY:'5',markerWidth:'6',markerHeight:'6',orient:'auto-start-reverse'},d);sE('path',{d:'M0,0 L10,5 L0,10 z',fill:'#ffd54a'},m);
 m=sE('marker',{id:'suah2',viewBox:'0 0 10 10',refX:'7',refY:'5',markerWidth:'6',markerHeight:'6',orient:'auto-start-reverse'},d);sE('path',{d:'M0,0 L10,5 L0,10 z',fill:'#7fd1ff'},m);
 sE('rect',{x:4,y:4,width:512,height:512,rx:26,fill:'#1b5e3a',stroke:'#0e3b25','stroke-width':4},svg);
 Q.wl=sE('g',{},svg);Q.hd=sE('g',{},svg);Q.lb=sE('g',{},svg);Q.ov=sE('g',{},svg);Q.fl=sE('g',{},svg);
 for(w=0;w<4;w++){
  var og=sE('g',{transform:'rotate('+RT[w]+' 260 260)'},Q.wl),ig=sE('g',{},og);Q.WG[w]=og;Q.WI[w]=ig;og.style.transition='opacity .4s';ig.style.transition='transform .8s ease';
  for(i=0;i<n;i++){var x=260+sx(i,n),y=260+WR,g=sE('g',{},ig);g.style.transition='opacity .3s,transform .6s ease';
   var lo=sE('rect',{x:x-TW/2+1.6,y:y-TH/2+1.6,width:TW,height:TH,rx:1.5,fill:'#b79f62',stroke:'#6b5a2c','stroke-width':.6},g);lo.style.transition='opacity .3s';
   var tp=sE('rect',{x:x-TW/2,y:y-TH/2,width:TW,height:TH,rx:1.5,fill:'#f4ead0',stroke:'#8a7a4a','stroke-width':.6},g);tp.style.transition='opacity .3s';
   Q.ST[w][i]={g:g,lo:lo,tp:tp,x:x,y:y,dx:0};if(o.hide){g.style.opacity=0;}}
  var hg=sE('g',{transform:'rotate('+RT[w]+' 260 260)'},Q.hd);Q.HD[w]=sE('g',{},hg);
  var p=gp(w,0,198);Q.LB[w]=sE('text',{x:p[0],y:p[1]-4,'text-anchor':'middle','font-size':15,'font-weight':'bold',fill:'#fff'},Q.lb);
 }
 labels();
}
function labels(){var w;for(w=0;w<4;w++){var t=Q.LB[w],p=gp(w,0,198);t.textContent='';t.setAttribute('x',p[0]);
  var a=sE('tspan',{x:p[0],dy:0},t);a.textContent=Q.names[w];
  if(Q.wind[w]){var b=sE('tspan',{x:p[0],dy:16,fill:'#ffd54a'},t);b.textContent=Q.wind[w];}
  if(Q.hn[w]){var c=sE('tspan',{x:p[0],dy:15,fill:'#9fc4ad','font-size':12,'font-weight':'normal'},t);c.textContent=Q.hn[w]+' tiles';}}}
function setWinds(a){Q.wind=a;labels();}
function hand(w,n){var g=Q.HD[w],k;g.innerHTML='';Q.hn[w]=n;for(k=0;k<n;k++){sE('rect',{x:260+(k-(n-1)/2)*7.4-3,y:260+150-5,width:6,height:10,rx:1.2,fill:'#f4ead0',stroke:'#8a7a4a','stroke-width':.5},g);}labels();}
function hl(w,on){Q.WG[w].style.opacity=on?1:.3;}
function hlAll(){var w;for(w=0;w<4;w++){Q.WG[w].style.opacity=1;}}
function gap(on,d){var n=Q.n,w=Q.bw,i,s,v=on?4:0;for(i=0;i<n;i++){s=Q.ST[w][i];s.dx=(i>=n-Q.k)?v:-v;s.g.style.transition=d===0?'none':'opacity .3s,transform .6s ease';s.g.style.transform='translate('+s.dx+'px,0px)';}}
function kongList(){var a=[],i;for(i=Q.n-Q.k;i<Q.n;i++){a.push([Q.bw,i]);}a.push([(Q.bw+1)%4,0]);return a;}
function kongHL(on){kongList().forEach(function(p){var s=Q.ST[p[0]][p[1]];s.lo.setAttribute('fill',on?'#e0a030':'#b79f62');s.tp.setAttribute('stroke',on?'#ff9800':'#8a7a4a');s.tp.setAttribute('stroke-width',on?1.8:.6);});}
function eat(nst){var s=seq(Q.n,Q.bw,Q.k),i;for(i=0;i<nst;i++){var st=Q.ST[s[i][0]][s[i][1]];st.g.style.opacity=0;}}
function text(x,y,t,sz,col,anc){var e=sE('text',{x:x,y:y,'text-anchor':anc||'middle','font-size':sz||14,fill:col||'#fff','font-weight':'bold'},Q.ov);e.textContent=t;return e;}
function arc(a1,a2,R,sweep,ah,col){var r1=a1*Math.PI/180,r2=a2*Math.PI/180;
 return sE('path',{d:'M'+(260+R*Math.cos(r1))+','+(260+R*Math.sin(r1))+' A'+R+','+R+' 0 0 '+sweep+' '+(260+R*Math.cos(r2))+','+(260+R*Math.sin(r2)),fill:'none',stroke:col||'#ffd54a','stroke-width':3.2,'stroke-linecap':'round','marker-end':'url(#'+(ah||'suah')+')'},Q.ov);}
function acwArrows(show,d){var a=[[80,12],[-12,-80],[-100,-168],[168,100]],g=[];a.forEach(function(p,k){var e=arc(p[0],p[1],66,0);e.style.opacity=0;e.style.transition='opacity .5s';g.push(e);later(function(){e.style.opacity=1;},k*350+30,d);if(d===0){e.style.opacity=1;}});return g;}
function show(e,d,delay){e.style.opacity=0;e.style.transition='opacity .5s';later(function(){e.style.opacity=1;},delay||30,d);if(d===0){e.style.opacity=1;}}
/* dice */
var PIPS={1:[4],2:[0,8],3:[0,4,8],4:[0,2,6,8],5:[0,2,4,6,8],6:[0,2,3,5,6,8]};
function die(g,x,y,n){sE('rect',{x:x,y:y,width:26,height:26,rx:5,fill:'#fff',stroke:'#444'},g);PIPS[n].forEach(function(p){sE('circle',{cx:x+6.5+(p%3)*6.5,cy:y+6.5+Math.floor(p/3)*6.5,r:2.2,fill:n==1?'#c0392b':'#222'},g);});}
function dice(cx,cy,a,b,d,label){var g=sE('g',{},Q.ov),t=sE('text',{x:cx,y:cy+31,'text-anchor':'middle',fill:'#ffd54a','font-size':15,'font-weight':'bold'},g);
 function sh(x,y){g.querySelectorAll('rect,circle').forEach(function(e){g.removeChild(e);});die(g,cx-30,cy-13,x);die(g,cx+4,cy-13,y);}
 function fin(){sh(a,b);t.textContent=(label?label+' ':'')+(a+b);}
 if(d===0){fin();}else{var k;for(k=0;k<8;k++){(function(k){tmo(function(){sh(1+Math.floor(Math.random()*6),1+Math.floor(Math.random()*6));},k*70);})(k);}tmo(fin,8*70);}
 return g;}
/* flying tiles */
function fly(a,b,d,delay,cb){if(d===0){if(cb){cb();}return;}
 var r=sE('rect',{x:-3.5,y:-5.5,width:7,height:11,rx:1.4,fill:'#f4ead0',stroke:'#6b5a2c','stroke-width':.7},Q.fl);
 r.style.transform='translate('+a[0]+'px,'+a[1]+'px)';
 tmo(function(){r.style.transition='transform '+d+'ms ease-in-out';r.style.transform='translate('+b[0]+'px,'+b[1]+'px)';tmo(function(){if(r.parentNode){r.parentNode.removeChild(r);}if(cb){cb();}},d+20);},delay||10);}
function take(seat,src,d,delay){var s=Q.ST[src[0]][src[1]],part=src[2]||'both',nt=part=='both'?2:1,pa=spos(src[0],src[1]),pb=gp(seat,0,150);
 function hide(){if(part=='both'){s.g.style.opacity=0;}else if(part=='top'){s.tp.style.opacity=0;}else{s.lo.style.opacity=0;}}
 function arrive(){hand(seat,Q.hn[seat]+nt);}
 if(d===0){hide();arrive();return;}
 tmo(function(){hide();var k;for(k=0;k<nt;k++){(function(k){fly(pa,[pb[0]+k*3,pb[1]],d,k*90,k==nt-1?arrive:null);})(k);}},delay);}
function dealState(){ /* the table just after the deal */
 base();gap(true,0);kongHL(true);eat(26);var s=seq(Q.n,Q.bw,Q.k)[26];Q.ST[s[0]][s[1]].tp.style.opacity=0;
 hand(0,14);hand(1,13);hand(2,13);hand(3,13);Q.wind=['East','South','West','North'];Q.names=['You','Player B','Player C','Player D'];labels();}

/* ---------- the scenes ---------- */
function ctext(lines,col){if(Q.ct&&Q.ct.parentNode){Q.ct.parentNode.removeChild(Q.ct);}var g=sE('g',{},Q.ov),i;Q.ct=g;lines.forEach(function(l,i){var e=sE('text',{x:260,y:252+i*24-(lines.length>1?0:-8),'text-anchor':'middle','font-size':i==0?15:(lines.length>1&&l.length<8?26:15),'font-weight':'bold',fill:i==0?col:'#fff'},g);e.textContent=l;});}
function goulash(){base({hide:true});Q.wl.style.opacity=0;setWinds(['East','South','West','North']);hand(0,13);hand(1,13);hand(2,13);hand(3,13);}
function noFl(){return isDone('su_fl0');}
SC=[
{t:'Shuffle the tiles',k:'shuffle tiles mix twittering sparrows',
 init:function(){base({hide:true});},
 beats:[
 {c:'Tip all the tiles <b>face down</b> in the middle of the table. A full set has <b>144</b> tiles, or <b>136</b> if your group leaves out the flowers and seasons.',f:function(d){var g=sE('g',{},Q.ov),k,seed=7;Q.j=[];function r(){seed=(seed*9301+49297)%233280;return seed/233280;}
   for(k=0;k<44;k++){var e=sE('rect',{x:-8,y:-11,width:16,height:22,rx:2.5,fill:'#f4ead0',stroke:'#8a7a4a','stroke-width':1},g);e.style.transformBox='fill-box';e.style.transformOrigin='center';e.style.transition='transform .9s ease';e.style.transform='translate('+(190+r()*140)+'px,'+(190+r()*140)+'px) rotate('+Math.round(r()*180)+'deg)';Q.j.push(e);}Q.jr=r;show(g,d);}},
 {c:'Everyone mixes them with both hands, face down. Some groups call this <b>&ldquo;the twittering of the sparrows&rdquo;</b>. Keep going until they are well mixed, then stop.',n:'Most groups shuffle for a few seconds. There is no rule about how long.',w:4200,f:function(d){var r;function mix(){Q.j.forEach(function(e){e.style.transform='translate('+(175+Q.jr()*170)+'px,'+(175+Q.jr()*170)+'px) rotate('+Math.round(Q.jr()*360)+'deg)';});}
   if(d===0){mix();}else{for(r=0;r<3;r++){tmo(mix,r*700);}}}}
 ]},
{t:'Build the walls',k:'build wall stacks square',
 init:function(){base({hide:true});var w;for(w=0;w<4;w++){Q.WI[w].style.transition='none';Q.WI[w].style.transform='translate(0px,30px)';}},
 beats:[
 {c:'Each player takes <b>36 tiles</b> and builds a wall in front of them, face down: <b>18 stacks</b>, each two tiles high.',n:'Without flowers and seasons each player takes 34 tiles and the wall is 17 stacks long.',f:function(d){var w,i;for(w=0;w<4;w++){for(i=0;i<Q.n;i++){(function(w,i){var s=Q.ST[w][i];s.g.style.transition=d===0?'none':'opacity .25s';later(function(){s.g.style.opacity=1;},(Q.n-1-i)*45,d);})(w,i);}}}},
 {c:'Push the four walls together to make a square. People sometimes call it <b>the Great Wall of China</b>.',f:function(d){var w;for(w=0;w<4;w++){Q.WI[w].style.transition=d===0?'none':'transform .9s ease';Q.WI[w].style.transform='translate(0px,0px)';}}}
 ]},
{t:'Who is East?',k:'east dice highest dealer seat roll',
 init:function(){base();},
 beats:[
 {c:function(){return ans('fe')==0?'Some groups pick East with the wind tiles instead of dice: shuffle the four wind tiles face down and each player takes one. <b>The player with East is the first dealer</b>. The picture below shows the dice method, which is the more usual one.':'Everyone throws the two dice. <b>The highest total is East</b> &mdash; the first dealer.';},f:function(d){var v=[[4,6],[2,4],[3,5],[1,4]],w;Q.dg=[];for(w=0;w<4;w++){var p=gp(w,0,60);Q.dg.push(dice(p[0],p[1]-6,v[w][0],v[w][1],d));}}},
 {c:'You threw the highest (<b>10</b>), so <b>you are East</b>. East is the dealer and takes the first turn.',f:function(d){var w;for(w=1;w<4;w++){Q.dg[w].style.opacity=.35;}setWinds(['East','','','']);}},
 {c:'The others take the winds in turn: <b>South</b> is on East&rsquo;s right, <b>West</b> is opposite, <b>North</b> is on East&rsquo;s left. The order <b>East, South, West, North goes anticlockwise</b>. Seats do not change for the game.',w:5200,f:function(d){var w;for(w=0;w<4;w++){Q.dg[w].style.opacity=.15;}setWinds(['East','South','West','North']);acwArrows(true,d);}}
 ]},
{t:'Which wall is broken?',k:'break wall dice count anticlockwise',
 init:function(){base();setWinds(['East','South','West','North']);},
 beats:[
 {c:'East throws the dice again. The number decides <b>whose wall is broken</b>.',f:function(d){Q.dg=dice(260,255,3,4,d);}},
 {c:'Count <b>anticlockwise, starting with East as 1</b>: East 1, South 2, West 3, North 4 &mdash; and round again: East 5, South 6, <b>West 7</b>.',n:'Keep counting round the table if the number is bigger than 4.',w:5200,f:function(d){var tok=sE('g',{},Q.ov),i;sE('circle',{r:13,fill:'#ffd54a',stroke:'#7a5d1e','stroke-width':2},tok);var t=sE('text',{y:5,'text-anchor':'middle','font-size':15,'font-weight':'bold',fill:'#222'},tok);tok.style.transition='transform .35s ease';
   function put(i){var p=gp((i-1)%4,0,64);tok.style.transform='translate('+p[0]+'px,'+p[1]+'px)';t.textContent=i;}
   if(d===0){put(7);}else{for(i=1;i<=7;i++){(function(i){tmo(function(){put(i);},i*480);})(i);}}}},
 {c:'7 lands on <b>West</b>, so <b>West&rsquo;s wall is broken</b>.',n:'Quick guide: 1, 5, 9 is East. 2, 6, 10 is South. 3, 7, 11 is West. 4, 8, 12 is North.',f:function(d){var w;for(w=0;w<4;w++){hl(w,w==2);}}},
 {c:'<b>A quicker way to count.</b> East is <b>1, 5 or 9</b>. Start from the nearest of those at or below your number and count on anticlockwise. For 7: start at 5 (East), then 6 is South and <b>7 is West</b>.',n:'The numbers 4, 8 and 12 are one step <b>back</b> from East, so they land on the player on East&rsquo;s left (North). Another way: take 4 away until you reach 1 to 4, then count from East.',w:6500,f:function(d){var w;for(w=0;w<4;w++){hl(w,w==2);}var t=['East 5, 9','South 2, 6, 10','West 3, 7, 11','North 4, 8, 12'],pos=[[260,455],[462,260],[260,70],[58,260]],i;if(Q.qc&&Q.qc.parentNode){Q.qc.parentNode.removeChild(Q.qc);}Q.qc=sE('g',{},Q.ov);for(i=0;i<4;i++){var e=sE('text',{x:pos[i][0],y:pos[i][1],'text-anchor':'middle','font-size':12,'font-weight':'bold',fill:i==2?'#ffd54a':'#cfe8ff'},Q.qc);e.textContent=t[i];}}}
 ]},
{t:'Break the wall',k:'break wall gap count stacks flower wall clockwise',
 init:function(){base();setWinds(['East','South','West','North']);hl(0,false);hl(1,false);hl(3,false);},
 beats:[
 {c:'<b>West</b> throws the dice and counts that many stacks along their own wall, <b>starting from their right-hand end</b>.',f:function(d){var p=gp(2,0,52);dice(p[0],p[1]+24,2,4,d);}},
 {c:'West throws a 6, so counts <b>six stacks</b> from the right: 1, 2, 3, 4, 5, 6.',w:4500,f:function(d){var k;Q.cn=[];for(k=1;k<=6;k++){(function(k){var i=Q.n-k,s=Q.ST[2][i],q=spos(2,i);var c=sE('circle',{cx:q[0],cy:q[1]+20,r:5.2,fill:'#ffd54a'},Q.ov),t=text(q[0],q[1]+23.2,String(k),8.5,'#222');Q.cn.push(c,t);c.style.opacity=0;t.style.opacity=0;c.style.transition=t.style.transition='opacity .3s';s.tp.setAttribute('fill','#ffe9a8');later(function(){c.style.opacity=1;t.style.opacity=1;},k*420,d);if(d===0){c.style.opacity=1;t.style.opacity=1;}})(k);}}},
 {c:'Break the wall there and slide the two parts apart to make a <b>gap</b>. This is where the deal begins.',f:function(d){var k;Q.cn.forEach(function(e){if(e.parentNode){e.parentNode.removeChild(e);}});for(k=1;k<=6;k++){Q.ST[2][Q.n-k].tp.setAttribute('fill','#f4ead0');}gap(true,d);var p=spos(2,Q.n-7),t=text(p[0]-14,p[1]+40,'start here',13,'#ffd54a');var a=sE('path',{d:'M'+(p[0]-12)+','+(p[1]+32)+' L'+(p[0]+2)+','+(p[1]+10),stroke:'#ffd54a','stroke-width':2.5,fill:'none','marker-end':'url(#suah)'},Q.ov);show(t,d);show(a,d);}},
 {c:'From the gap, tiles are taken <b>clockwise</b> round the walls &mdash; the opposite way to the deal. The last seven stacks before the gap (<b>14 tiles</b>) are the <b>[[flower wall]]</b>, kept for replacement tiles.',n:'Some groups call it the kong wall or kong box. It is the same set of tiles.',w:5200,f:function(d){kongHL(true);var a=arc(-80,-28,120,1,'suah2','#7fd1ff');show(a,d);var t=text(335,128,'taken clockwise',12,'#7fd1ff','start');show(t,d);var kp=spos(2,Q.n-3);var t2=text(kp[0]-10,kp[1]-22,'flower wall',12,'#ffb74d');show(t2,d);}}
 ]},
{t:'Deal the tiles',k:'deal 12 tiles four at a time dealer 14th first third',
 init:function(){base();gap(true,0);kongHL(true);setWinds(['East','South','West','North']);hl(1,true);},
 beats:[
 {c:'<b>East deals.</b> East takes the first <b>four</b> tiles from the gap (two stacks).',f:function(d){var s=seq(Q.n,Q.bw,Q.k);take(0,s[0],d,10);take(0,s[1],d,120);}},
 {c:'Then <b>South</b> takes the next four, then <b>West</b>, then <b>North</b>. The deal goes <b>anticlockwise</b> round the table, even though the wall is being taken clockwise.',w:5200,f:function(d){var s=seq(Q.n,Q.bw,Q.k),p;for(p=1;p<=3;p++){take(p,s[p*2],d,(p-1)*900+10);take(p,s[p*2+1],d,(p-1)*900+120);}acwArrows(true,d);}},
 {c:'Keep going round, <b>four tiles at a time</b>, until everyone has <b>12 tiles</b>.',w:4600,f:function(d){var s=seq(Q.n,Q.bw,Q.k),p,r;for(r=1;r<3;r++){for(p=0;p<4;p++){var t0=((r-1)*4+p)*320+10;take(p,s[(r*4+p)*2],d,t0);take(p,s[(r*4+p)*2+1],d,t0+60);}}}},
 {c:'Now East takes the <b>1st and 3rd tiles</b> from the next stacks: that is East&rsquo;s <b>14th tile</b>. East is the dealer and will throw first.',n:'Groups differ a little on which tile is picked, but East always ends up with 14.',f:function(d){var s=seq(Q.n,Q.bw,Q.k);take(0,[s[24][0],s[24][1],'top'],d,10);take(0,[s[25][0],s[25][1],'top'],d,400);}},
 {c:'The other three players take <b>one tile each</b>. East has <b>14</b>, everyone else has <b>13</b>. East throws a tile away to start the game.',w:4600,f:function(d){var s=seq(Q.n,Q.bw,Q.k);take(1,[s[24][0],s[24][1],'low'],d,10);take(2,[s[25][0],s[25][1],'low'],d,420);take(3,[s[26][0],s[26][1],'top'],d,830);}}
 ]},
{t:'Flowers and the flower wall',k:'flowers seasons bonus replacement flower wall two tiles top',
 init:function(){dealState();},
 beats:[
 {c:'<b>Flowers and seasons</b> are bonus tiles (4 flowers and 4 seasons). If you are dealt any, <b>show them face up</b> in front of you.',n:'Your group leaves them out? Then skip this scene: there are none to show, and the wall is 17 stacks long.',f:function(d){var p=gp(0,0,124),e=sE('g',{},Q.ov);sE('rect',{x:p[0]-9,y:p[1]-12,width:18,height:24,rx:3,fill:'#fff',stroke:'#c2185b','stroke-width':1.5},e);sE('circle',{cx:p[0],cy:p[1],r:5,fill:'#e91e63'},e);sE('circle',{cx:p[0],cy:p[1],r:2,fill:'#ffd54a'},e);show(e,d);hand(0,13);}},
 {c:'Take a <b>replacement</b> from the end of the flower wall, <b>starting with East and going anticlockwise</b>. If the replacement is a flower too, show it and take another.',w:4800,f:function(d){var s=Q.ST[3][0],q=spos(3,0),pb=gp(0,0,150);s.tp.style.opacity=0;fly(q,pb,d,40,function(){hand(0,14);});var t=text(q[0]+8,q[1]-12,'far end first',11,'#ffb74d','start');}},
 {c:'To keep the flower wall topped up, <b>two tiles are lifted</b> and placed on top of the last tiles to be taken. These are the <b>last tiles in play</b>.',n:'Exactly how groups top up the flower wall differs. If yours does it another way, follow your group.',w:5200,f:function(d){var sq=seq(Q.n,Q.bw,Q.k),tgt=spos(2,Q.n-6);
   [sq[27],sq[28]].forEach(function(x,k){var q=spos(x[0],x[1]);Q.ST[x[0]][x[1]].tp.style.opacity=0;function put(){sE('rect',{x:tgt[0]+k*14-4,y:tgt[1]-12,width:8,height:12,rx:1.5,fill:'#ffe9a8',stroke:'#ff9800','stroke-width':1.6},Q.ov);}fly(q,[tgt[0]+k*14,tgt[1]-6],d,80+k*300,put);});}},
 {c:'<b>What are they for?</b> They never help you make a hand. In groups that keep score they earn extra points. If your group does not use them, leave all 8 out of the set.',n:'The four flowers are Plum, Orchid, Chrysanthemum and Bamboo. The four seasons are Spring, Summer, Autumn and Winter. Each is linked to a wind.',f:function(d){}}
 ]},
{t:'Direction of play',k:'direction anticlockwise turn draw discard chow left pung',
 init:function(){dealState();Q.ST[3][0].tp.style.opacity=0;},
 beats:[
 {c:'Play goes <b>anticlockwise</b>: East, South, West, North, and round again. <b>East throws first.</b>',w:4800,f:function(d){acwArrows(true,d);var w;function lit(w){var k;for(k=0;k<4;k++){Q.LB[k].setAttribute('fill',k==w?'#ffd54a':'#fff');}}
   if(d===0){lit(-1);}else{for(w=0;w<8;w++){(function(w){tmo(function(){lit(w%4);},w*550);})(w);}tmo(function(){lit(-1);},8*550);}}},
 {c:'On your turn you <b>draw one tile</b> from the wall (the wall is drawn clockwise, from the gap) and then <b>throw one away</b>, so you are back to 13.',f:function(d){var s=seq(Q.n,Q.bw,Q.k)[29],a=spos(s[0],s[1]),b=gp(0,0,150);var ar=arc(-80,-28,120,1,'suah2','#7fd1ff');var t=text(335,128,'wall drawn clockwise',12,'#7fd1ff','start');fly(a,b,d,40,null);}},
 {c:'Throw your tile <b>face up in the middle</b> and say its name aloud. If nobody wants it, play passes to the next player.',f:function(d){var pa=gp(0,0,150);fly(pa,[260,276],d,40,null);var r=sE('rect',{x:253,y:266,width:14,height:20,rx:2.5,fill:'#fff',stroke:'#555'},Q.ov);show(r,d,d===0?0:700);Q.dt=text(260,304,'discard',12,'#cfe8d6');}},
 {c:'You may take a discard to make a <b>chow</b> only from the player <b>on your left</b> &mdash; the one who played just before you. You may take it for a <b>pung or kong</b> from anyone, and play then carries on anticlockwise from you.',w:6200,f:function(d){
   var p1=gp(1,0,112),a1=sE('path',{d:'M274,276 L'+(p1[0]-8)+','+(p1[1]+8),stroke:'#39ff6a','stroke-width':3,fill:'none','marker-end':'url(#suah)'},Q.ov);var t1=text(p1[0]-14,p1[1]+30,'chow',13,'#39ff6a');
   var p2=gp(2,0,112),a3=sE('path',{d:'M260,264 L260,'+(p2[1]+22),stroke:'#ffb74d','stroke-width':3,fill:'none','stroke-dasharray':'6,5','marker-end':'url(#suah)'},Q.ov);var t3=text(p2[0]+60,p2[1]+40,'pung or kong',13,'#ffb74d');
   show(a1,d);show(t1,d);show(a3,d,d===0?0:500);show(t3,d,d===0?0:500);}}
 ]},
{t:'East, South, West, North',k:'winds east south west north eat soy with noodles dealer changes round',
 init:function(){base({hide:true});Q.wl.style.opacity=0;Q.chips=[];},
 beats:[
 {c:'The four winds, in playing order: <b>East, South, West, North</b>. A way to remember it: <b>E</b>at <b>S</b>oy <b>W</b>ith <b>N</b>oodles.',w:5000,f:function(d){var w,words=['Eat','Soy','With','Noodles'],letters=['E','S','W','N'];for(w=0;w<4;w++){var p=gp(w,0,98),g=sE('g',{},Q.ov);var c=sE('circle',{cx:p[0],cy:p[1],r:22,fill:'#14532d',stroke:'#ffd54a','stroke-width':2.5},g);var t=sE('text',{x:p[0],y:p[1]+9,'text-anchor':'middle','font-size':26,'font-weight':'bold',fill:'#ffd54a'},g);t.textContent=letters[w];Q.chips.push({c:c,t:t});var q=gp(w,0,148),t2=sE('text',{x:q[0],y:q[1]+5,'text-anchor':'middle','font-size':14,fill:'#fff'},g);t2.textContent=words[w];show(g,d,w*600);}
    later(function(){acwArrows(true,d);},2500,d);if(d===0){acwArrows(true,0);}}},
 {c:'<b>East is the dealer.</b> South sits on East&rsquo;s right, West opposite, North on East&rsquo;s left. The players keep their seats; what changes during the game is <b>which wind each player is</b>.',f:function(d){setWinds(['East','South','West','North']);Q.chips[0].c.setAttribute('stroke','#39ff6a');Q.chips[0].c.setAttribute('stroke-width',4);ctext(['dealer'],'#39ff6a');}},
 {c:'If <b>East wins</b>, nothing changes: East stays dealer and deals again.',f:function(d){ctext(['East wins','East deals again'],'#39ff6a');}},
 {c:'If <b>anyone else wins</b>, the winds move on one seat. The player who was <b>South</b> (on East&rsquo;s right) becomes the new <b>East</b> and deals next. East becomes North, West becomes South and North becomes West.',w:6200,f:function(d){var nw=['North','East','South','West'],L2=['N','E','S','W'];ctext(['Not East','South deals next'],'#ffd54a');
    function sw(){var w;for(w=0;w<4;w++){Q.chips[w].t.textContent=L2[w];Q.chips[w].c.setAttribute('stroke',w==1?'#39ff6a':'#ffd54a');Q.chips[w].c.setAttribute('stroke-width',w==1?4:2.5);}setWinds(nw);}
    if(d===0){sw();}else{tmo(sw,1500);}}},
 {c:'The <b>round wind</b> starts as East. When the player who was first East becomes East again, the round moves on to South, then West, then North. Many groups keep a marker for the round, and many simply play for an evening.',f:function(d){ctext(['Round wind','East'],'#ffd54a');if(d!==0){tmo(function(){ctext(['Round wind','South'],'#ffd54a');},2400);}}}
 ]},
{t:'When the wall runs out',k:'wall runs out draw wash-out goulash swap three tiles no chows',
 init:function(){dealState();Q.ST[3][0].tp.style.opacity=0;},
 beats:[
 {c:'As the game goes on the walls shrink, drawn <b>clockwise</b> from the gap.',w:4800,f:function(d){var s=seq(Q.n,Q.bw,Q.k),i,tot=s.length-7;for(i=24;i<tot;i++){(function(i){var st=Q.ST[s[i][0]][s[i][1]];st.tp.style.opacity=1;later(function(){st.g.style.opacity=0;},(i-24)*55,d);})(i);}}},
 {c:'When the draw reaches the <b>flower wall</b> (the last 14 tiles) and nobody has gone Mah Jong, the hand is a <b>draw</b> &mdash; a [[wash-out]]. Nobody wins, and the winds stay the same.',f:function(d){var t=sE('g',{},Q.ov);sE('rect',{x:180,y:236,width:160,height:48,rx:10,fill:'#33261a',stroke:'#ffb74d','stroke-width':2.5},t);text(260,267,'Draw: no winner',17,'#ffe9cc');}},
 {c:function(){var a=ans('gl');return a==0?'Your group does not play goulash, so you simply <b>shuffle, rebuild the wall and deal again</b>. The winds stay the same. The next two steps show what a goulash is, in case you meet one.':'Some groups then play a <b>[[goulash]]</b>: the tiles are shuffled and dealt again, and before anyone throws, <b>everyone swaps tiles three times</b>, three tiles each time.';},n:function(){return ans('gl')==1?'You said your group plays goulash, so this is the part to watch carefully.':(ans('gl')==-1?'Not sure? Ask your group whether it plays goulash.':'');},f:function(d){goulash();ctext(['Goulash'],'#ffd54a');}},
 {c:'The three swaps: <b>East and West, and South and North</b>. Then <b>East and South, and West and North</b>. Then <b>East and North, and South and West</b>.',w:7000,f:function(d){var pairs=[[[0,2],[1,3]],[[0,1],[2,3]],[[0,3],[1,2]]],cur=[],k;
    function showSwap(k){cur.forEach(function(e){if(e.parentNode){e.parentNode.removeChild(e);}});cur=[];ctext(['Swap '+(k+1)],'#ffd54a');pairs[k].forEach(function(pr){var a=gp(pr[0],0,100),b=gp(pr[1],0,100);cur.push(sE('path',{d:'M'+a[0]+','+a[1]+' L'+b[0]+','+b[1],stroke:'#7fd1ff','stroke-width':3,fill:'none','marker-start':'url(#suah2)','marker-end':'url(#suah2)','stroke-dasharray':'7,5'},Q.ov));});}
    if(d===0){showSwap(2);}else{for(k=0;k<3;k++){(function(k){tmo(function(){showSwap(k);},k*2000);})(k);}}}},
 {c:'In a goulash <b>no chows are allowed</b> (except as part of a special hand), so the swaps matter. Some groups also make the bamboo tiles wild. Groups differ, so check exactly how yours plays a goulash.',f:function(d){goulash();var g=sE('g',{},Q.ov);sE('rect',{x:170,y:226,width:180,height:68,rx:10,fill:'#33261a',stroke:'#ffb74d','stroke-width':2.5},g);text(260,254,'No chows',20,'#ffe9cc');text(260,280,'(except special hands)',12,'#ffe9cc');}}
 ]}
];
window.SUS=SC;

/* ---------- the pages ---------- */
function ans(k){return isDone('su_'+k+'1')?1:(isDone('su_'+k+'0')?0:-1);}
window.suSet=function(k,v){var a=['su_'+k+'0','su_'+k+'1'],i;a.forEach(function(id){var x=DONE.indexOf(id);if(x>=0){DONE.splice(x,1);}});if(v===0||v===1){DONE.push('su_'+k+v);}saveDone();drawSide();renderView();};
function qBox(k,q,opts,resp){var a=ans(k),h='<div class="suq"><b>'+q+'</b><div class="sua">';
 opts.forEach(function(o){h+='<button class="tbtn'+(o[1]==a?' on':'')+'" onclick="suSet(\''+k+'\','+o[1]+')">'+o[0]+'</button>';});
 h+='</div>';if(resp[a]){h+='<div class="sur">'+resp[a]+'</div>';}return h+'</div>';}
function suIntro(){var h='<h2>Setting up the game</h2>';
 h+='<div class="sunotebox"><b>A note before we start.</b> The set-up in this section follows the written rules of UK club guides for British Mah Jong (for example the guides used by u3a clubs). Groups differ in small ways, such as who throws the dice, how many tiles are dealt at a time and what is done with the flower wall, so <b>your own group may do some steps slightly differently</b>. If it does, go with your group. The order of the steps and the direction of play are very rarely different.</div>';
 h+=qBox('fl','Does your group use flowers and seasons?',[['Yes',1],['No',0],['Not sure',-1]],{1:'Good. We will show them being set aside and replaced from the flower wall.',0:'Fine. Leave the eight flower and season tiles out of the set: that is 136 tiles, and each wall is 17 stacks long instead of 18. The animations will show it that way. The spare tiles at the end of the wall are still used as replacements when someone makes a kong.','-1':'No problem. We will show the full 144-tile set. There is a short note in the lessons on what the flowers are for, and you can ask your group.'});
 h+=qBox('pt','Does your group score points?',[['Yes',1],['No',0],['Not sure',-1]],{1:'Points are worked out for the winning hand. Clubs score in different ways, so this trainer does not teach one scoring system. Use the scoring pages in your book or your club rules. What this trainer teaches is how to reach a winning hand.',0:'That is fine. In a game without points a win is simply a win, so you can ignore scoring completely. The set-up is exactly the same.','-1':'No problem. The set-up is the same either way, and you can ask your group later.'});
 h+=qBox('gl','Does your group play goulash after a hand with no winner?',[['Yes',1],['No',0],['Not sure',-1]],{1:'Good. The last scene shows the goulash and the three swaps.',0:'Fine. After a draw you simply shuffle, rebuild the wall and deal again with the same winds. The last scene will say so.','-1':'No problem. The last scene explains it and you can ask your group.'});
 h+=qBox('fe','How does your group pick the first East?',[['Dice',-1],['Wind tiles',0],['Something else',1]],{0:'Fine. Each player takes one of four face-down wind tiles and East is the first dealer. The scene will mention it.',1:'Fine. However East is chosen, the rest of the set-up is the same.'});
 h+='<div class="hsec">What you will see</div><p>Ten short, animated steps. Press <b>Next</b> to move on, <b>Back</b> to go back and <b>Replay</b> to watch a step again. Allow about <b>8 minutes</b> in all.</p><ul class="sulist">';
 SC.forEach(function(s,k){h+='<li><a onclick="setView(\'su\','+k+')">'+(k+1)+'. '+s.t+'</a>'+(isDone('su_'+k)?' &#10003;':'')+'</li>';});
 return h+'</ul><p><button class="tgo" onclick="setView(\'su\',0)">Start the walkthrough &rarr;</button></p>';}
window.suRender=function(a){
 if(a===undefined||a===null||a<0||a>=SC.length){return suIntro();}
 var S=SC[a],h='<h2>Setting up &middot; '+(a+1)+' of '+SC.length+': '+S.t+'</h2><div class="suwrap"><div class="suside"><svg id="suv" viewBox="0 0 520 520" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Animated view of the table from above"></svg></div><div class="sumain"><div class="sucap" id="sucap"></div><div class="sudots" id="sudots"></div>'
 +'<div class="tnav"><button class="tbtn" id="subk" onclick="suBack()">&larr; Back</button><button class="tgo" id="sunx" onclick="suNext()">Next &rarr;</button><button class="tbtn" onclick="suReplay()">&#8635; Replay</button><span id="sustep" style="color:#9fb3a5;font-size:14px"></span></div>'
 +'<div class="suopt"><label><input type="checkbox" id="suauto"'+(ST.auto?' checked':'')+'> Play automatically</label><label><input type="checkbox" id="sustill"'+(ST.still?' checked':'')+'> Still pictures (no movement)</label></div></div></div>';
 LHAFTER=function(){mount(a);};return h;};
function mount(a){ST.s=a;var au=document.getElementById('suauto'),stl=document.getElementById('sustill');
 au.onchange=function(){ST.auto=au.checked;if(ST.auto){go(ST.b,true);}else{stop();}};
 stl.onchange=function(){ST.still=stl.checked;try{localStorage.setItem('mjSuStill',ST.still?'1':'');}catch(e){}go(ST.b,false);};
 go(0,true);}
function go(k,anim){var S=SC[ST.s],j,last;stop();k=Math.max(0,Math.min(S.beats.length-1,k));ST.b=k;last=S.beats.length-1;
 S.init();for(j=0;j<=k;j++){S.beats[j].f((j==k&&anim&&!ST.still)?700:0);}
 var cap=document.getElementById('sucap');if(!cap){return;}
 var bc=S.beats[k].c,bn=S.beats[k].n;if(typeof bc=='function'){bc=bc();}if(typeof bn=='function'){bn=bn();}cap.innerHTML=G(bc)+(bn?'<div class="sunote">'+G(bn)+'</div>':'');
 var dots='',i;for(i=0;i<=last;i++){dots+='<i class="'+(i<k?'on':(i==k?'cur':''))+'"></i>';}document.getElementById('sudots').innerHTML=dots;
 document.getElementById('sustep').textContent='Step '+(k+1)+' of '+(last+1);
 var nx=document.getElementById('sunx'),bk=document.getElementById('subk');
 nx.innerHTML=k<last?'Next &rarr;':(ST.s<SC.length-1?'Next scene &rarr;':'Start Stage 1 &rarr;');
 bk.innerHTML=k>0?'&larr; Back':(ST.s>0?'&larr; Previous scene':'&larr; Questions');
 if(k==last&&!isDone('su_'+ST.s)){markDone('su_'+ST.s);drawSide();}
 if(ST.auto&&!(k==last&&ST.s==SC.length-1)){tmo(window.suNext,S.beats[k].w||3800);}}
window.suNext=function(){var S=SC[ST.s];if(ST.b<S.beats.length-1){go(ST.b+1,true);}else if(ST.s<SC.length-1){setView('su',ST.s+1);}else{stageGo(1);}};
window.suBack=function(){if(ST.b>0){go(ST.b-1,false);}else if(ST.s>0){setView('su',ST.s-1);}else{setView('su',-1);}};
window.suReplay=function(){go(0,true);};
window.suStop=stop;
window.suCard=function(){var n=SC.filter(function(s,k){return isDone('su_'+k);}).length,f=Math.round(100*n/SC.length);
 return '<button class="stc" onclick="setView(\'su\',-1)"><span class="sn2">0</span><b>Setting up the game</b><p>How to build and break the wall, deal, set aside flowers, which way play goes, and who is East. Short animated steps.</p><div class="sm">'+n+' of '+SC.length+' steps seen &middot; about 8 minutes</div><div class="pb"><i style="width:'+f+'%"></i></div></button>';};
window.suSide=function(){var o=SOPEN[0]===true,n=SC.filter(function(s,k){return isDone('su_'+k);}).length,
 q=(isDone('su_fl0')||isDone('su_fl1')||isDone('su_pt0')||isDone('su_pt1')),
 it=sbBtn('Before you start',VIEW=='su'&&(ARG===-1||ARG===undefined||ARG===null),"setView('su',-1)",q?'&#10003;':'&#9675;');
 SC.forEach(function(s,k){it+=sbBtn((k+1)+'. '+s.t,VIEW=='su'&&ARG===k,"setView('su',"+k+")",isDone('su_'+k)?'&#10003;':'&#9675;');});
 return '<div class="sbs"><button class="sbsh'+(o?' open':'')+'" onclick="sbTog(0)"><span class="sbn">0</span><span class="sbt">Setting up the game</span><span class="sbc">'+n+'/'+SC.length+'</span></button>'+(o?'<div class="sbl2">'+it+'</div>':'')+'</div>';};
window.suNext0=function(){if(cnt(MAINL)>0){return null;}var k;for(k=0;k<SC.length;k++){if(!isDone('su_'+k)){return k==0&&!isDone('su_fl0')&&!isDone('su_fl1')?{s:0,t:'Setting up the game',go:"setView('su',-1)"}:{s:0,t:'Setting up the game: '+SC[k].t,go:"setView('su',"+k+")"};}}return null;};
})();
"""
