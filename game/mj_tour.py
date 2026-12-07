"""Shared 'Show me' bubble tour (used by the Siamese page and the normal game page).

window.Tour.run(steps, {onend:fn}) walks through the steps on its own, one bubble at a time.
A step is {t:'text', el:'css selector' | function returning an element | null, act:function, ms:dwell milliseconds}.
The bubble has Back, Pause/Play, Next and Exit buttons; it never touches the game itself except through the step's act().
"""

TOUR_CSS = """
#trg{position:fixed;z-index:58;pointer-events:none;border:3px solid #ffd54a;border-radius:12px;box-shadow:0 0 0 9999px rgba(0,0,0,.38),0 0 16px 4px #ffd54a;display:none;transition:all .35s ease}
#trb{position:fixed;z-index:60;display:none;width:min(340px,calc(100vw - 24px));background:#17301f;color:#f3f3e8;border:2px solid #ffd54a;border-radius:14px;padding:10px 12px 8px;font:15px/1.35 system-ui,Segoe UI,Arial,sans-serif;box-shadow:0 8px 24px #000c}
#trb .trh{font-size:11px;letter-spacing:.08em;text-transform:uppercase;color:#ffd54a;margin-bottom:3px}
#trb .trt{min-height:3.2em}
#trb .trk{display:flex;gap:6px;margin-top:8px;align-items:center}
#trb .trk button{flex:1;background:#2a4637;color:#fff;border:1px solid #4d7a62;border-radius:14px;padding:6px 4px;font-size:13px;cursor:pointer}
#trb .trk button.pri{background:#ffd54a;color:#1c2a20;border-color:#ffd54a;font-weight:700}
#trb .trbar{height:3px;background:#2a4637;border-radius:2px;margin-top:7px;overflow:hidden}
#trb .trbar i{display:block;height:100%;width:0;background:#ffd54a}
"""

TOUR_JS = r"""
window.Tour=(function(){
  var st=null,tm=0,bt=0;
  function $(i){return document.getElementById(i);}
  function ensure(){
    if($('trb')){return;}
    var g=document.createElement('div');g.id='trg';document.body.appendChild(g);
    var b=document.createElement('div');b.id='trb';
    b.innerHTML='<div class="trh" id="trh"></div><div class="trt" id="trt"></div><div class="trbar"><i id="tri"></i></div><div class="trk"><button id="trback">Back</button><button id="trpause">Pause</button><button id="trnext" class="pri">Next</button><button id="trexit">Exit</button></div>';
    document.body.appendChild(b);
    $('trback').onclick=function(){go(st.i-1);};
    $('trnext').onclick=function(){go(st.i+1);};
    $('trpause').onclick=function(){st.paused=!st.paused;$('trpause').textContent=st.paused?'Play':'Pause';if(st.paused){clearTimeout(tm);$('tri').style.transition='none';}else{arm();}};
    $('trexit').onclick=function(){stop(true);};
    window.addEventListener('resize',function(){if(st){place();}});
  }
  function target(s){var e=s.el;if(typeof e==='function'){try{e=e();}catch(x){e=null;}}if(typeof e==='string'){e=document.querySelector(e);}return e||null;}
  function place(){
    var s=st.steps[st.i],e=target(s),g=$('trg'),b=$('trb'),vw=innerWidth,vh=innerHeight;
    var bh=b.offsetHeight,bw=b.offsetWidth,x,y;
    if(e){
      var r=e.getBoundingClientRect();
      if(r.width<2||r.height<2){e=null;}
      else{
        var pad=5,L=Math.max(2,r.left-pad),T=Math.max(2,r.top-pad),R=Math.min(vw-2,r.right+pad),B=Math.min(vh-2,r.bottom+pad);
        g.style.display='block';g.style.left=L+'px';g.style.top=T+'px';g.style.width=(R-L)+'px';g.style.height=(B-T)+'px';
        var below=vh-B,above=T;
        if(below>=bh+12){y=B+10;}else if(above>=bh+12){y=T-bh-10;}else{y=(below>above)?(vh-bh-8):8;}
        x=Math.min(Math.max(8,L+(R-L)/2-bw/2),vw-bw-8);
      }
    }
    if(!e){g.style.display='none';x=(vw-bw)/2;y=Math.max(8,(vh-bh)/2);}
    b.style.left=x+'px';b.style.top=y+'px';
  }
  function arm(){
    clearTimeout(tm);var s=st.steps[st.i],ms=s.ms||Math.max(4200,s.t.length*62),bar=$('tri');
    bar.style.transition='none';bar.style.width='0';
    setTimeout(function(){bar.style.transition='width '+ms+'ms linear';bar.style.width='100%';},30);
    tm=setTimeout(function(){go(st.i+1);},ms);
  }
  function go(i){
    if(!st){return;}
    if(i<0){i=0;}
    if(i>=st.steps.length){stop(false);return;}
    st.i=i;var s=st.steps[i];
    try{if(s.act){s.act();}}catch(x){}
    $('trh').textContent=(st.title||'Show me')+'  '+(i+1)+' / '+st.steps.length;
    $('trt').textContent=s.t;$('trb').style.display='block';
    $('trnext').textContent=(i===st.steps.length-1)?'Finish':'Next';
    clearTimeout(bt);bt=setTimeout(function(){if(st){place();}},60);
    place();
    if(!st.paused){arm();}
  }
  function run(steps,opt){
    ensure();stop(null);
    st={steps:steps,i:0,paused:false,onend:(opt&&opt.onend)||null,title:(opt&&opt.title)||'',onexit:(opt&&opt.onexit)||null};
    $('trpause').textContent='Pause';
    go(0);
  }
  function stop(byUser){
    clearTimeout(tm);clearTimeout(bt);
    var s=st;st=null;
    var b=$('trb'),g=$('trg');if(b){b.style.display='none';}if(g){g.style.display='none';}
    if(s){var f=byUser?s.onexit||s.onend:s.onend;if(f){try{f(!!byUser);}catch(x){}}}
  }
  return {run:run,stop:function(){stop(true);},active:function(){return !!st;}};
})();
"""
