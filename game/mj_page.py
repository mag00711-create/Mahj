# (c) 2026 Chris B (Mag00711@gmail.com). All rights reserved.
"""mj_page.py - the table screen (the page the game is played on): its style, layout and script."""

GAME_CSS = """
body{margin:0 !important;background:#1e2b22;color:#eee;font-family:Segoe UI,Arial,sans-serif}
#game{--th:80px;max-width:1500px;margin:0 auto;padding:4px 10px 0;position:sticky;top:var(--tbh,0px);transition:top .16s ease-out;z-index:20;background:#1e2b22}
#felt{background:radial-gradient(ellipse at 50% 30%,#1c7a4f 0%,#0f4a31 60%,#0a3724 100%);border:2px solid #2f6a4c;border-radius:16px;
 padding:5px 8px 5px;box-shadow:inset 0 0 40px #0006;position:relative}
#opps{position:relative;display:flex;justify-content:center;gap:10px;flex-wrap:wrap}
.opp{flex:1 1 250px;max-width:440px;min-width:210px;background:#0a2c1e99;border:2px solid #2d6a4b;border-radius:10px;padding:3px 8px 4px;
 cursor:pointer;position:relative;transition:box-shadow .2s,border-color .2s}
.otop{display:flex;gap:8px;align-items:flex-start}
.opp.turn{border-color:#ffd54a;box-shadow:0 0 14px #ffd54a99}
.opp.win{border-color:#39ff6a;box-shadow:0 0 18px #39ff6a}
.opp .fc{width:44px;height:44px;flex:none;border-radius:50%;overflow:hidden;border:2px solid #0006;background:#123}
.opp .fc svg{display:block;width:100%;height:100%}
.opp .info{flex:1;min-width:0}
.opp .nm{font-size:15px;font-weight:600;color:#fff;display:flex;align-items:center;gap:6px;flex-wrap:wrap}
.opp .wd{font-size:11px;background:#123;border:1px solid #4d6a57;border-radius:6px;padding:0 6px;color:#9fd3a8;font-weight:600}
.opp .wd.dl{background:#ffd54a;color:#222;border-color:#ffd54a}
.opp .wd.fs{background:#000;color:#ff5252;border-color:#ff5252;white-space:nowrap}
.opp .cnt{font-size:11px;color:#bfe0cb;margin-top:1px}
.opp .bks{display:flex;gap:1px;margin-top:3px;flex-wrap:wrap}
.bk{display:inline-block;width:9px;height:13px;border-radius:2px;background:linear-gradient(160deg,#2db374,#188454);border:1px solid #0f6a40}
.opp .osets{display:flex;gap:7px;flex-wrap:wrap;margin-top:3px;min-height:0}
.oset{display:inline-flex;gap:1px}
.oset .t{--h:26px !important}
.oset.cs{opacity:.85;outline:1px dashed #7cfc9a}
.say{position:absolute;top:-10px;right:90px;background:#ffd54a;color:#222;font-weight:800;font-size:13px;border-radius:10px;padding:1px 9px;
 box-shadow:0 2px 6px #0008;animation:pop .25s}
@keyframes pop{from{transform:scale(.6)}}
.think{display:inline-block;animation:blink 1s infinite;color:#ffd54a;font-weight:700}
@keyframes blink{50%{opacity:.2}}
.dlp{position:absolute;top:100%;left:0;z-index:30;margin-top:4px;background:#102a1f;border:2px solid #4d6a57;border-radius:10px;padding:8px 10px;
 width:max-content;max-width:min(560px,92vw);box-shadow:0 8px 24px #000a;cursor:default}
.dlp h4{margin:0 0 5px;font-size:12px;color:#ffd54a;letter-spacing:.05em}
.dlp .tl{display:flex;flex-wrap:wrap;gap:3px}
.dlp .t{--h:38px !important}
.dlp .t.gone{opacity:.3;filter:grayscale(.8)}
#mid{display:flex;align-items:center;justify-content:center;gap:14px;flex-wrap:wrap;margin:4px 0 3px;min-height:0;position:relative}
#mid .box{background:#0a2c1e99;border:1px solid #2d6a4b;border-radius:10px;padding:5px 12px;text-align:center;min-width:92px}
#mid .box small{display:block;font-size:10px;letter-spacing:.06em;color:#9fd3a8}
#mid .box b{font-size:19px;color:#fff}
.opp .ldw{min-height:34px;margin-top:1px;display:flex;justify-content:center}
.opp .ld{display:inline-flex;align-items:center;gap:6px;font-size:10px;letter-spacing:.06em;color:#ffd54a}
.opp .ld i{font-style:normal}
.slim .opp .ld{top:-3px}
.slim .opp .ld .t{--h:32px !important}
.opp .ld .t{--h:32px !important}
#slimbtn{background:#1f3a2c;color:#bfe0cb;border:1px solid #4d6a57;border-radius:8px;font-size:11px;padding:2px 8px;cursor:pointer}
#felt.slim .fc,#felt.slim .bks,#felt.slim .cnt{display:none}
#felt.slim .opp{min-width:150px}
#claim{display:none;align-items:center;justify-content:center;gap:8px;flex-wrap:wrap;margin:2px 0 6px;padding:8px;background:#2b2a0a;
 border:2px solid #ffd54a;border-radius:12px;box-shadow:0 0 18px #ffd54a66}
#claim.on{display:flex}
#claim .t{--h:46px !important}
#claim button,#me button.k{background:#2e6b3a;color:#fff;border:1px solid #6fcf7f;border-radius:8px;padding:9px 20px;font-size:16px;font-weight:700;cursor:pointer}
#claim button.mjgo{background:#19e04a;color:#03210b;border-color:#8dffab;font-weight:800;animation:mjpulse 1.1s ease-in-out infinite}
#claim button.pass{background:#4a4a4a;border-color:#999}
#claim button:hover,#me button.k:hover{filter:brightness(1.2)}
#me{margin-top:4px}
#rackrow{display:flex;align-items:flex-end;gap:10px;justify-content:space-between;flex-wrap:nowrap;overflow:hidden;padding:6px 0 4px}
.zone{display:flex;align-items:flex-end;min-height:calc(var(--th) + 24px);border-radius:10px;padding:5px 6px;box-sizing:border-box}
#tray{background:#0a2c1e;border:2px dashed #4d6a57;min-width:calc(var(--th) * .76 * 2.2 + 36px);position:relative;padding-top:15px}
.alk{position:absolute;top:1px;left:88px;display:inline-flex;align-items:center;gap:3px;height:12px;font-size:10px;line-height:12px;color:#9fd3a8;cursor:pointer;text-transform:uppercase;letter-spacing:.06em;user-select:none;white-space:nowrap}
.alk i{width:18px;height:9px;border-radius:5px;background:#666;position:relative;display:inline-block}
.alk i::after{content:"";position:absolute;top:1px;left:1px;width:7px;height:7px;border-radius:50%;background:#fff;transition:left .15s}
.alk.on i{background:#2e9c4a}.alk.on i::after{left:10px}
.alk.dis{opacity:.4;cursor:default}
#rack{padding-top:15px}
.rm{position:absolute;left:0;right:0;top:-13px;height:11px;display:flex;justify-content:center;align-items:center;gap:2px;pointer-events:none}
.rm i{display:block;width:6px;height:6px;background:#e8f5e9;border:1px solid #1b5e20;box-sizing:border-box}
.rm i.z{background:#d32f2f;border-color:#ffcdd2}
#tray .mset.shown{margin:0 6px 0 0;outline:1px solid #6fcf7f55;border-radius:6px;padding:2px;background:#0c3a26}
#tray .mset.shown .t{--h:calc(var(--th) * .7) !important}
#tray{flex:none;align-self:stretch}
#tray .zl{position:absolute;top:1px;left:8px;height:12px;line-height:12px;font-size:10px;letter-spacing:.06em;color:#9fd3a8;text-transform:uppercase}
#tray.over,#rack.over{outline:2px solid #ffd54a}
#rack{background:#0c3a26;border:2px solid #2f6a4c;flex:1 1 auto;justify-content:center}
#msets:empty{display:none}
#msets{display:flex;align-items:flex-end;min-height:calc(var(--th) + 14px);padding:5px 4px}
.rt{--h:var(--th);display:inline-block;cursor:grab;user-select:none;touch-action:none;margin-right:2px;position:relative;transition:transform .08s}
.rt:hover{transform:translateY(-5px)}
.rt .t{--h:var(--th) !important;pointer-events:none}
.rt.drawn .t{outline:2px solid #7cfc9a;outline-offset:1px;border-radius:6px}
.rt.hint .t{outline:3px dashed #ff9800;outline-offset:1px;border-radius:6px}
body.noaids .rt.drawn .t,body.noaids .need .t,body.noaids .dropx .t{outline:none}
body.noaids .t.miss,body.noaids .unused .t{opacity:1}
body.noaids .tw i{background:transparent}
.rt.dragging{opacity:.25}
.rt.holding .t{transform:scale(1.1);box-shadow:0 0 0 3px #ffd54a;border-radius:6px;transition:transform .45s,box-shadow .45s}
.gapq{display:inline-block;width:calc(var(--th) * .19)}
.gaph{display:inline-block;width:calc(var(--th) * .5)}
.mset{display:inline-flex;margin-left:calc(var(--th) * .19)}
.mset:first-child{margin-left:0}
.mset .t{--h:var(--th) !important}
.mset.cs .t{opacity:.85}
.ghost{position:fixed;z-index:500;pointer-events:none;opacity:.9;transform:translate(-50%,-60%) rotate(-4deg);filter:drop-shadow(0 6px 8px #000a)}
#setp{display:none;position:fixed;left:10px;top:96px;z-index:200;background:#102a1f;border:2px solid #4d6a57;border-radius:12px;padding:10px 14px;
 box-shadow:0 8px 24px #000a;width:300px}
#setp.on{display:block}
.segl{font-size:11px;letter-spacing:.06em;color:#9fd3a8;margin:8px 0 3px;text-transform:uppercase}
.seg{display:flex;gap:4px;flex-wrap:wrap}
.seg button{flex:1;background:#243629;color:#eee;border:1px solid #4d6a57;border-radius:8px;padding:6px 8px;font-size:13px;cursor:pointer}
.seg button.on{background:#ffd54a;color:#222;border-color:#ffd54a;font-weight:700}
#ov{display:none;position:absolute;inset:0;z-index:80;background:#000a;border-radius:16px;align-items:center;justify-content:center;padding:14px}
#ov.on{display:flex}
.card2{background:#243629;border:2px solid #4caf50;border-radius:16px;padding:18px 26px;max-width:860px;width:100%;box-sizing:border-box;text-align:center;
 box-shadow:0 10px 40px #000c;max-height:100%;overflow:auto}
.card2.lose{border-color:#ffb74d}.card2.draw{border-color:#9fb3a5}
.card2 h2{margin:0 0 6px;font-size:28px;color:#7cfc9a}.card2.lose h2{color:#ffd54a}.card2.draw h2{color:#d0d8d2}
.card2 p{margin:5px 0;font-size:15px;color:#dfece3}
.card2 .tl{display:flex;flex-wrap:wrap;gap:3px;justify-content:center;margin:10px 0;align-items:flex-end}
.card2 .tl .t{--h:52px !important}
.card2 .tl .gp{display:inline-flex;gap:1px;margin:0 5px}
.card2 .tl .t.hl{outline:3px solid #ffd54a;outline-offset:1px;border-radius:6px}
.card2 button.big{background:#2e6b3a;color:#fff;border:1px solid #6fcf7f;border-radius:10px;padding:11px 30px;font-size:18px;font-weight:700;cursor:pointer;margin:8px 6px 0}
.card2 button.big:hover{filter:brightness(1.2)}
.card2 a{color:#9fd3ff;cursor:pointer;text-decoration:underline}
.card2 .rec{font-size:13px;color:#aecab7}
#pz{display:none;position:absolute;inset:0;z-index:90;background:#000b;border-radius:16px;align-items:center;justify-content:center;flex-direction:column;
 font-size:34px;font-weight:800;letter-spacing:.1em;color:#ffd54a}
#pz.on{display:flex}#pz small{font-size:15px;color:#e5e5e5;letter-spacing:.02em;margin-top:8px;font-weight:400}
#busy{display:none;position:absolute;left:50%;top:6px;transform:translateX(-50%);z-index:70;background:#000c;color:#ffeaa0;border-radius:10px;padding:5px 16px;font-size:14px}
#busy.on{display:block}
#advtop{display:flex;justify-content:center;gap:16px;flex-wrap:wrap;margin:3px 10px 0}
#advstat{font-size:12px;color:#9fd3a8;align-self:center}
#advstat:empty{display:none}
#adv{margin-top:3px;padding:0 10px}

.opp.turn{border-color:#2d6a4b;box-shadow:none}
.opp .fc{border-width:3px}
.opp.turn .fc,#meav.turn{position:relative;border-color:#ffd54a}
.opp.turn .fc::after,#meav.turn::after{content:'';position:absolute;inset:0;border-radius:inherit;box-shadow:inset 0 0 9px 3px #ffd54a;pointer-events:none;will-change:opacity;animation:fcf2 .9s ease-in-out infinite}
@keyframes fcf2{0%,100%{opacity:0}50%{opacity:1}}
@keyframes fcf{0%,100%{border-color:#0006;box-shadow:0 0 0 #0000}50%{border-color:#ffd54a;box-shadow:0 0 12px 2px #ffd54a}}
#players{display:flex;gap:8px;align-items:stretch;flex-wrap:nowrap}
#opps{display:contents}
#mebox,.opp{min-width:0;max-width:none}
.opp{flex:0 1 210px}
#mebox{flex:1 1 0;min-width:380px;background:#0a2c1e99;border:2px solid #2d6a4b;border-radius:10px;padding:3px 8px 4px;display:flex;align-items:center;gap:8px;position:relative}
#mebox .mtop{display:flex;align-items:center;gap:7px;flex:none}
#mebox .mnm{max-width:110px}
#meav{width:44px;height:44px;border-radius:50%;overflow:hidden;border:3px solid #0006;background:#123;flex:none;box-sizing:border-box}
#meav svg{display:block;width:100%;height:100%}
#mename{font-size:13px;color:#fff;font-weight:600;line-height:1.15}
#meslot{display:flex;gap:6px;align-items:center;flex:1;min-width:0}
#meslot #best:empty+#fish:empty{display:none}
#mebox #best{flex:1 1 0;width:auto;min-width:0;height:52px}
#mebox #best span{white-space:normal;text-overflow:clip;line-height:1.15}
#mebox #fish{flex:1 1 0;min-width:0;max-width:none;height:52px}
#fish:empty{display:none}
#wallbox{box-sizing:border-box;width:70px;height:56px;flex:none;align-self:center;background:#000;border:1px solid #4d6a57;border-radius:8px;display:flex;flex-direction:column;align-items:center;justify-content:center;line-height:1.15}
#wallbox small{font-size:10px;letter-spacing:.06em;color:#9fd3a8}
#wallbox b{font-size:22px;color:#fff;font-family:Consolas,monospace}
#wallbox.w10{border-color:#ff9800;box-shadow:0 0 14px #ff9800}#wallbox.w10 b{color:#ffb74d}
#wallbox.w5{border-color:#ff1744;animation:wallred .8s ease-in-out infinite}#wallbox.w5 b{color:#ff5252}
#mext #tbmj{display:block;width:140px;height:34px;background:#19e04a;color:#03210b;border:2px solid #8dffab;border-radius:10px;font-weight:800;font-size:14px;letter-spacing:.06em;cursor:pointer;box-shadow:0 0 10px #19e04a88}
#mext #tbmj:hover{background:#4dff78}
body #tb{flex-direction:row;flex-wrap:wrap;justify-content:center;align-items:center;gap:6px 8px;padding:5px 8px 6px;transform:translateY(-104%);transition:transform .16s ease-out;box-shadow:0 8px 20px #000c}
body.tbshow #tb{transform:none}
#tbr1,#tbr2{display:contents}
#tb #wr,#tb #sesst,#tbinfo .ci{height:44px !important}
#tbt{display:none !important}
#tbhot{position:fixed;top:0;left:0;right:0;height:7px;z-index:98}
#mjslot{display:flex;gap:6px;align-items:center;justify-content:center;width:100%}#mjslot button{flex:1 1 auto;box-sizing:border-box}
#mext #tbmj{order:1;flex:none}
#menubtn{order:2;flex:none;width:38px;height:34px;padding:0;background:#2b3d31;color:#fff;border:1px solid #6b8a76;border-radius:8px;cursor:pointer;box-sizing:border-box;display:flex;align-items:center;justify-content:center}
#menubtn:hover,#menubtn.on{background:#3b5a46;border-color:#ffd54a}
#minirow{display:flex;gap:6px;justify-content:center;margin-top:5px}
#minirow button{width:34px;height:22px;padding:0;background:#24342a;color:#cfe8d6;border:1px solid #4d6a57;border-radius:6px;font-size:12px;line-height:1;cursor:pointer}
#minirow button:hover{background:#3b5a46;border-color:#ffd54a}
body #tb #tbr2 button:not(#tbmj){display:none !important}
body #tb #tbctl{display:none !important}
body #lp{top:10px;right:12px;z-index:120}
#turnmsg{font-size:12px !important;line-height:1.2 !important}
#lp .qrow{margin:2px 0 4px}
#lp .qrow .qb{background:#c62828;border-color:#ff8a80;color:#fff;font-weight:700;font-size:15px;padding:9px 2px}
#lp .qrow .qb:hover{background:#e53935}
#lp .qrow .rb{background:#315b83;border-color:#75a9df;color:#fff;font-weight:700;font-size:15px;padding:9px 2px}
#lp .qrow .rb:hover{background:#3d75a6}
#lp .qbox{background:#3a1a1a;border:1px solid #ff8a80;border-radius:8px;padding:8px 10px;margin:2px 0 4px;color:#fff}
#lp .qbox.rs{background:#16283a;border-color:#75a9df}
#lp .qbox small{display:block;color:#cfe;font-size:11px;margin-top:2px}
#lp .qbox .qy{background:#c62828;border-color:#ff8a80;font-weight:700}
#lp .qbox .qr{background:#315b83;border-color:#75a9df;font-weight:700}
#miniaids{display:inline-flex;align-items:center;gap:4px;height:22px;padding:0 7px 0 6px !important;width:auto !important;font-size:11px !important;color:#cfe8d6}
#miniaids i{width:24px;height:14px;box-sizing:border-box;border-radius:7px;background:#666;position:relative;display:block;flex:none}
#miniaids i::after{content:"";position:absolute;top:50%;left:2px;width:10px;height:10px;margin-top:-5px;border-radius:50%;background:#fff;transition:left .15s}
#miniaids.on i{background:#2e9c4a}#miniaids.on i::after{left:12px}
#minirow{flex-wrap:wrap}
#claim.sw{flex-direction:column;align-items:center;gap:6px}#claim .swmain,#claim .swprev{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:8px}#claim .swprev{font-size:12px;color:#cfe8d6}#claim button:disabled{opacity:.45;cursor:default}
.opp.swwith{outline:3px solid #ffd54a;outline-offset:2px;border-radius:12px}
.rt.swsel{outline:3px solid #ffd54a;outline-offset:1px;border-radius:6px;transform:translateY(-14px)}
/* stats pop out from the LEFT edge */
body #tb{top:0;bottom:auto;left:0;right:auto;width:250px;flex-direction:column;flex-wrap:nowrap;align-items:stretch;justify-content:flex-start;gap:12px;padding:16px 14px 18px;
 border:2px solid #3a5443;border-left:0;border-top:0;border-radius:0 0 14px 0;transform:translateX(-106%);box-shadow:8px 8px 24px #000c}
body.tbshow #tb{transform:none}
#tbhot{top:0;bottom:0;left:0;right:auto;width:12px;height:auto}
body #tb::before{content:"MY RECORD";display:block;color:#ffd54a;font:700 13px Segoe UI,Arial,sans-serif;letter-spacing:.12em;text-align:center}
body #tb #wr,body #tb #sesst,body #tbinfo .ci{width:100% !important;height:74px !important;min-width:0}
body #tbinfo{display:flex;width:100%}
body #tbinfo .ci{flex:1 1 100%}
body #tb #wr{width:100% !important}
#wr small,#sesst small,#tbinfo .ci small{font-size:12px !important;letter-spacing:.08em}
#wr b{font-size:30px !important}#sesst b{font-size:30px !important}#tbinfo .ci b{font-size:30px !important}
#wr span,#sesst span{font-size:14px}
body #sess{width:100%}
body #sessp{position:static;width:auto;margin-top:8px;max-height:45vh;font-size:14px;box-shadow:none}

body{padding-top:4px;transition:padding-top .16s ease-out}
#tbtab_old{position:fixed;top:0;left:50%;transform:translateX(-50%);z-index:97;background:#1a211cdd;color:#9fd3a8;border:1px solid #3a5443;border-top:0;border-radius:0 0 10px 10px;font-size:11px;letter-spacing:.06em;padding:1px 14px;cursor:pointer}
body.tbshow #tbtab{display:none}
#mext{flex:none;width:calc(var(--th) * 2.5);min-width:150px;align-self:center;text-align:center;display:flex;flex-direction:column;align-items:center}
#turnmsg{text-align:center;font-size:11px;font-weight:500;color:#7fa58d;line-height:1.25;margin-top:4px;width:100%;box-sizing:border-box;overflow-wrap:anywhere}
.pickbtn{margin:0 6px;background:#2e6b3a;color:#fff;border:1px solid #6fcf7f;border-radius:7px;font-size:12px;padding:2px 10px;cursor:pointer;vertical-align:middle}
.pickbtn:hover{filter:brightness(1.25)}
.pickbtn.on{background:#ffd54a;color:#222;border-color:#ffd54a;font-weight:700}
.swapbtn{font-size:11px;line-height:14px;height:16px;padding:0 8px;margin-left:4px;border:1px solid #ffb74d;border-radius:8px;background:#ff9800;color:#2b1700;font-weight:700;cursor:pointer;vertical-align:baseline}
body.noaids .mywarn,body.noaids .aidx,body.noaids #best,body.noaids #fish,body.noaids .nx{display:none!important}
body.noaids .hand.best{box-shadow:none}
#playing{display:none;margin:6px 0 0;padding:4px 8px;background:#1d2a21;border:1px solid #4d6a57;border-radius:10px;align-items:center;justify-content:flex-start;gap:14px;flex-wrap:wrap;color:#e8f0ea;font-size:13px;position:relative;min-height:30px}
#playing .t{--h:clamp(34px,3.4vw,60px) !important}#playing .fgl{font-size:10px}#playing .fgrp{padding:2px 5px 5px}
#playing .pmid{display:flex;align-items:center;justify-content:flex-start;gap:14px;flex-wrap:wrap;flex:1 1 auto}#playing .pend{flex:none;display:flex;align-items:center;gap:6px}
.nhb{background:#24342a;color:#cfe8d6;border:1px solid #4d6a57;border-radius:7px;padding:3px 10px;font-size:12px;cursor:pointer}.nhb:hover{border-color:#ffd54a}
.nhq{font-size:12px;color:#ffeaa0}.nhq button{margin-left:6px;background:#24342a;color:#fff;border:1px solid #4d6a57;border-radius:7px;padding:2px 9px;cursor:pointer}.nhq .qy{background:#7a2323;border-color:#ff9a9a}
#slowb{display:none;margin:6px 10px 0;padding:6px 12px;background:#3b2f0a;border:1px solid #c9a227;border-radius:10px;color:#ffe9a6;font-size:13px}#slowb.on{display:block}#slowb .tbtn{margin-left:8px}
#playing.on{display:flex}#playing .cap{display:none}#playing .fin{margin:0}#playing b{color:#ffd54a}
#playing a.pjump{color:#ffd54a;font-weight:700;text-decoration:underline dotted;text-underline-offset:3px;font-size:13px}#playing a.pjump:hover{color:#fff}
#playing a,.hfback{color:#9fd3a8;cursor:pointer;text-decoration:underline;font-size:12px}
body.noaids #adv .handlist,body.noaids #adv .note2{display:none}
body:not(.noaids) #catalog{display:none}
body.noaids .loadbox,body:not(.ingame) .loadbox{display:none}
#catalog{padding:0 10px}
#catalog .cap{display:none}
#catalog .hand.cat{content-visibility:auto;contain-intrinsic-size:auto 150px}
.catjump{position:sticky;top:calc(var(--tbh,0px) + var(--gh,0px));z-index:19;background:#1a211c;padding:3px 8px;margin:0 0 4px;border-bottom:1px solid #3a5443;display:flex;flex-wrap:wrap;justify-content:center;gap:1px 10px;font-size:11px;line-height:1.5;color:#cfe3d4;transition:top .16s ease-out}
#catalog h2.cath{margin:6px 0 2px;padding:1px 10px;font-size:15px;line-height:1.25;text-align:center}#catalog h2.cath{border-radius:6px;border-left-width:6px}#catalog h2.cath small{display:inline;margin:0 0 0 8px;font-size:12px;font-weight:400;color:#c5d3dc}
#catalog .hand.cat{margin:5px 0;padding:6px 12px 8px;display:grid;grid-template-columns:200px minmax(0,1fr);gap:4px 14px;align-items:center}
#catalog .hand.cat .head{display:flex;flex-direction:column;align-items:flex-start;gap:5px;margin:0}
#catalog .hand.cat .head b{font-size:17px;line-height:1.2}#catalog .hand.cat .head small{font-size:12px;color:#9fb3a5}
#catalog .hand.cat .head .pickbtn{margin:0}
#catalog .hand.cat .fin{margin:0}#catalog .hand.cat .finrow{flex-wrap:wrap;row-gap:4px}
#catalog .hand.cat .t{--h:var(--cth,56px) !important}
#catalog .hand.cat.mine{outline:2px solid #6fcf7f;outline-offset:-2px;background:#16341f}
.verline{text-align:center;font-size:11px;color:#7f9c88;margin:8px 0 2px}
.btmcredit{text-align:center;color:#7f9c88;font-size:11px;letter-spacing:.03em;margin:22px 0 16px}
.catjump a{color:#ffd54a;cursor:pointer;text-decoration:underline}
#rectab{position:fixed;top:calc(var(--tbh,0px) + var(--gh,0px) + 8px);z-index:30;writing-mode:vertical-rl;background:#2e6b3a;color:#fff;border:1px solid #6fcf7f;padding:12px 6px;font-size:13px;font-weight:700;letter-spacing:.06em;cursor:pointer;display:none;transition:top .16s ease-out;left:0;border-left:0;border-radius:0 10px 10px 0}
#hftab{writing-mode:vertical-rl;background:#2e6b3a;color:#fff;border:1px solid #6fcf7f;border-right:0;border-radius:10px 0 0 10px;padding:12px 6px;font-size:13px;font-weight:700;letter-spacing:.06em;cursor:pointer}
#hftab:hover,#rectab:hover{filter:brightness(1.2)}
#rtools{position:fixed;right:0;top:calc(var(--tbh,0px) + 8px);z-index:30;display:none;flex-direction:column;align-items:flex-end;gap:8px}
#hftab{position:fixed;right:0;top:calc(var(--tbh,0px) + var(--gh,0px) + 8px);z-index:30;display:none;transition:top .16s ease-out}
body.ingame #rtools{display:flex}body.ingame #rectab,body.ingame #hftab{display:block}body.hfopen #rtools,body.hfopen #hftab,body.tbshow #rectab{display:none}
body.ingame{padding-right:58px;box-sizing:border-box}
@media(min-width:900px){body.ingame{padding-left:34px}}
#sidecol{width:52px;box-sizing:border-box;min-height:var(--gh,300px);display:flex;flex-direction:column;align-items:center;justify-content:space-evenly;gap:7px;padding:8px 0;background:#10281a;border:1px solid #3f6b4f;border-right:0;border-radius:12px 0 0 12px}
#sidecol #menubtn{width:38px;height:34px}
#sidecol #minirow{display:flex;flex-direction:column;gap:9px;margin:0;align-items:center}
#sidecol #minirow button{width:38px;height:30px;font-size:14px}
#sidecol #minirow #miniaids{flex-direction:column;justify-content:center;gap:5px;height:auto;min-height:46px;width:44px !important;padding:6px 0 !important;font-size:11px !important}


#playwrap{position:relative}#thk2{display:none;position:absolute;top:8px;left:50%;transform:translateX(-50%);width:250px;max-width:70%;height:16px;border-radius:8px;background:#0a2418;border:1px solid #6a8f78;overflow:hidden;z-index:5;cursor:help}#thk2 i{display:block;height:100%;width:100%;background:hsl(0,85%,48%)}#thk2 b{position:absolute;left:0;right:0;top:0;text-align:center;font:700 11px/16px 'Segoe UI',Arial,sans-serif;color:#fff;text-shadow:0 1px 2px #000;letter-spacing:.06em;text-transform:uppercase}#playing .pinfo{flex:none;display:flex;flex-direction:column;align-items:center;gap:3px;min-width:200px;text-align:center}#playing .pl3{height:16px;width:200px;max-width:100%}#playing.hk .pl3{display:block}#playing:not(.hk) .pl3{display:none}
#playing #thk2,.pl3 #thk2{position:relative;transform:none;width:100%;max-width:none;margin:0}
#thk2.fl i{animation:thkfl .45s steps(1,end) infinite}@keyframes thkfl{50%{opacity:.1}}
#playing .pboxes{flex:0 1 auto;display:flex;align-items:center}#playing .pboxes .fin{margin:0}
.thkdot{position:absolute;top:4px;left:210px;width:10px;height:10px;border-radius:50%;background:#ffd54a;animation:thkp 1s ease-in-out infinite}@keyframes thkp{50%{opacity:.25}}
#game{--wbw:max(84px,calc(var(--th) * 1.75));--mxw:max(128px,calc(var(--th) * 2))}
#mext{width:var(--mxw) !important;min-width:0 !important}
#mext #tbmj{width:100% !important}
#turnmsg{white-space:pre-line}
#playing{padding:4px 0 !important;border:0 !important;outline:1px solid #4d6a57;outline-offset:-1px;gap:10px !important;justify-content:flex-start !important;flex-wrap:nowrap !important}
#playing .pboxes{flex:1 1 0;min-width:0;display:flex;align-items:center;justify-content:flex-start;gap:6px;padding:0 20px 0 6px;overflow:hidden}
#playing .pboxes .fin,#playing .pboxes .finrow{flex-wrap:nowrap !important;justify-content:flex-start !important;gap:6px !important}
#playing .t{--h:var(--ph,var(--th)) !important}
#playing .pinfo{flex:none;width:calc(var(--wbw) + 36px);margin:0 -18px;min-width:0 !important;display:flex;flex-direction:column;align-items:center;gap:2px;text-align:center;font-size:12px;line-height:1.25}
#playing .pl3{width:calc(var(--wbw) + 20px);max-width:100%}
#playing .pend{flex:none;width:var(--mxw);display:flex;justify-content:center}
#playing .nhq{display:block;text-align:center;font-size:11px}
#playing.nh{justify-content:center !important}
#playing.nh .pinfo{flex:1 1 auto;width:auto;margin:0}
#playing.nh .pend{position:absolute;right:0;top:50%;transform:translateY(-50%)}
#playing{padding-bottom:0 !important}
#playing.hk{min-height:84px}
#playing .pinfo{align-self:stretch;justify-content:flex-start !important;gap:0;padding-top:4px}
#playing .pl3{height:auto !important}
#playing .ptx{display:flex;flex-direction:column;align-items:center;gap:2px;width:100%}
#playing.hk .pl3{display:flex !important;flex:1 1 auto;align-items:center;justify-content:center;width:100%;min-height:24px}
#playing .pl3 #thk2{position:relative;left:auto;top:auto;transform:none;flex:none;width:calc(var(--wbw) + 20px);max-width:100%;margin:0 auto}
#mebox{flex:1.3 1 0 !important}
#playing #thk2,.pl3 #thk2{left:auto !important;top:auto !important;right:auto !important;bottom:auto !important;margin:0 !important;flex:none;width:calc(var(--wbw) + 20px) !important;max-width:100%}
#playing .pinfo{align-self:stretch}
#playing .pl3{flex:1 1 auto;width:100% !important;height:auto !important;min-height:26px;display:flex;align-items:center;justify-content:center}
#playing:not(.hk) .pl3{display:none}
#playing.nh .pinfo{justify-content:center}
#playing.nh .pl3{flex:none;min-height:0;height:16px !important;margin-top:6px}
body.thinking .rt.hint .t{outline:none !important}
.fhflash{animation:fhf 1.1s steps(1,end) 14;font-weight:700}@keyframes fhf{0%{background:#ffd54a;color:#1a1a1a}50%{background:transparent;color:#ffd54a}}
.lphrow{display:flex;gap:6px;margin:0 0 6px}.lphrow .lpb{margin:0 !important;min-width:0}.lphrow .lphub{flex:3 1 0}.lphrow .lphelp{flex:1.5 1 0;border:2px solid #ffd54a !important;background:#3b3414;text-align:center;padding-left:4px;padding-right:4px}.lphrow .lphelp small{font-size:10px}.lphrow .lphub small{font-size:10px}
#hphint{position:fixed;right:66px;top:calc(var(--ft,8px) + var(--fh,300px) - 90px);z-index:80;max-width:230px;background:#3b3414;color:#fff;border:2px solid #ffd54a;border-radius:12px;padding:9px 12px;font-size:13px;line-height:1.35;box-shadow:0 6px 18px #000a;cursor:pointer;display:none}
#hphint b{color:#ffd54a}
#turnmsg.yturn{animation:yturn 1.2s steps(1,end) 4}
@keyframes yturn{0%{color:#ffeaa0}55%{color:#7fa58d}}
/* ---- build 32: control column, even heights ---- */
#sidecol{justify-content:space-evenly !important;gap:4px !important;padding:6px 0 !important}
#sidecol>.sbtn,#sidecol>#udrow{flex:1 1 0 !important;min-height:18px;max-height:28px;width:46px !important;height:auto !important;box-sizing:border-box;order:0 !important}
#sidecol>#miniaids{flex-grow:1.6 !important;max-height:42px;min-height:30px;flex-direction:column;gap:3px;padding:2px 0 !important;font-size:10px !important;color:#fff}
#sidecol #mfull,#sidecol #udrow .sbtn{font-size:13px;line-height:1}
#sidecol #udrow{display:flex;gap:3px;background:none;border:0;padding:0}
#sidecol #udrow .sbtn{flex:1 1 0;width:auto !important;min-width:0;height:100%}
#sidecol #menubtn svg{max-height:70%;width:auto}

/* ---- build 31 layout ---- */
#game{--nth:min(calc(var(--th) * .8),6vh)}
#rtools{top:var(--ft,8px) !important}
#sidecol{width:56px;height:var(--fh,300px);min-height:0 !important;border:2px solid #2f6a4c !important;border-right:0 !important;border-radius:16px 0 0 16px !important;gap:3px;padding:6px 0;overflow:hidden}
body.ingame{padding-right:62px}
#sidecol #menubtn{width:42px;height:30px;flex:none}
#sidecol .sbtn{width:46px;height:24px;flex:none;padding:0;font-size:10px;font-weight:700;border-radius:7px;cursor:pointer;background:#1d4a31;color:#fff;border:1px solid #4d8a63;display:flex;align-items:center;justify-content:center;gap:3px;letter-spacing:0}
#sidecol .sbtn:hover{filter:brightness(1.25)}
#sidecol #mdisc.on{background:#ffd54a;color:#222;border-color:#ffd54a}
#sidecol #minirow{gap:4px}
#sidecol #minirow button{width:38px;height:24px;font-size:13px}
#sidecol #minirow #miniaids{min-height:40px;padding:4px 0 !important}
#mtheme .thsw{width:9px;height:9px;border-radius:50%;background:conic-gradient(#1c7a4f 0 25%,#c0392b 0 50%,#2a4f9c 0 75%,#e8d9a8 0);display:inline-block}
#thtoast{position:fixed;left:50%;top:calc(var(--tbh,0px) + 14px);transform:translateX(-50%);z-index:90;background:#000d;color:#fff;border:1px solid #ffd54a;border-radius:10px;padding:6px 16px;font-size:14px;font-weight:700;opacity:0;pointer-events:none;transition:opacity .25s}
#thtoast.on{opacity:1}
#thlist{position:fixed;right:64px;top:calc(var(--tbh,0px) + 40px);z-index:90;display:none;flex-direction:column;gap:3px;background:#101a14;border:2px solid #4d6a57;border-radius:12px;padding:8px;box-shadow:0 8px 24px #000a}
#thlist.on{display:flex}
#thlist button{display:flex;align-items:center;gap:8px;background:#1d2b22;color:#fff;border:1px solid #3a5443;border-radius:8px;padding:5px 12px;font-size:13px;cursor:pointer;text-align:left}
#thlist button.cur{border-color:#ffd54a;font-weight:700}
#thlist button:hover{filter:brightness(1.3)}
#thlist i{width:14px;height:14px;border-radius:4px;border:1px solid #fff6;display:block}
/* My Record pop-out: same top and height as the green box */
body #tb{top:var(--ft,8px) !important;height:var(--fh,auto);box-sizing:border-box;justify-content:space-evenly !important;gap:6px !important;padding:8px 14px 8px !important;border:2px solid #2f6a4c !important;border-left:0 !important;border-radius:0 16px 16px 0 !important;overflow-y:auto}
body #tb #wr,body #tb #sesst,body #tbinfo .ci{height:auto !important;flex:1 1 52px;min-height:48px;max-height:84px}
body #tb #tbr1,body #tb #tbr2{flex:none}
/* Jump bar as green buttons */
.catjump{gap:5px 4px !important;padding:5px 6px !important;font-size:12px !important;align-items:center}
.catjump a{background:#2e6b3a;color:#fff !important;border:1px solid #6fcf7f;border-radius:7px;padding:2px 7px;text-decoration:none !important;font-size:12px}
.catjump a:hover{filter:brightness(1.25)}
/* Sort tiles auto switch inside the hand box */
#rack{position:relative;min-width:236px;padding-top:28px}
#rack .zl{color:#9fd3a8;font-size:10px;letter-spacing:.06em;text-transform:uppercase;height:12px;line-height:12px}
#rack .alk{left:10px}
#rack .zl{position:absolute;top:1px;left:10px}
.tgrp.part{outline-style:dashed}
.tgrp{display:inline-flex;gap:0;outline:1px solid #8fd6a0aa;outline-offset:1px;border-radius:7px;margin-right:6px;padding:1px}
/* top-left boxes: title above, black box as tall as its tiles */
#mebox{align-items:center}
#meslot{align-items:flex-end;gap:10px}
#mebox #best,#mebox #fish{height:auto !important;background:none !important;border:0 !important;box-shadow:none !important;padding:0 !important;overflow:visible;display:flex;flex-direction:column;align-items:stretch;justify-content:flex-start;white-space:nowrap}
#mebox #best{flex:0 1 auto !important;width:auto !important;min-width:0;max-width:44%}
#mebox #fish{flex:1 1 0 !important;min-width:0}
#mebox #best>small,#mebox #fish .nx>small{display:block;font-size:10px;letter-spacing:.08em;color:#ffd54a;margin:0 0 2px 2px;text-align:left}
#mebox #fish .nx>small{color:#9fd3a8}
#mebox #best:has(.bfin)>small{color:#39ff6a}
#mebox #best .bb,#mebox #fish .bb{box-sizing:border-box;background:#000;border:1px solid #ffd54a;border-radius:8px;padding:3px 8px;display:flex;align-items:center;justify-content:center;min-height:calc(var(--nth) + 12px);overflow:hidden}
#mebox #fish .bb{border-color:#3a4a40;justify-content:space-between;gap:6px}
#mebox #fish.on .bb{border:2px solid #ff3b3b;box-shadow:0 0 10px #ff3b3bcc}
#mebox #fish.mahjong .bb{border:2px solid #2e7d32;box-shadow:0 0 10px #4caf50aa}
#mebox #best:has(.bfin) .bb{border-color:#39ff6a;background:#04140a}
#mebox #best .bb span{font-size:13px;color:#fff;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#mebox #best .bb b{color:#ffd54a;font-size:17px}
#mebox #fish .nx{width:100%;display:flex;flex-direction:column;align-items:stretch}
#mebox #fish .nxt{display:flex;flex-wrap:nowrap;gap:3px;justify-content:center;overflow:hidden;width:100%}
#mebox #fish .t,#mebox #fish .nxt .t{--h:var(--fnth,var(--nth)) !important}
.nxt .t.glow{animation:nglow 1.6s ease-out}
@keyframes nglow{0%,65%{filter:drop-shadow(0 0 5px #ffd54a) drop-shadow(0 0 9px #ffd54a)}100%{filter:none}}

#undobtn{display:none;margin-top:6px;background:#7a3b1c;color:#fff;border:1px solid #ffb27a;border-radius:8px;padding:4px 12px;font-size:12px;font-weight:700;cursor:pointer}
#undobtn.on{display:block}#undobtn:hover{background:#a24d24}
#hfp{position:fixed;right:0;top:0;bottom:0;width:min(68vw,1180px);min-width:min(520px,96vw);display:flex;flex-direction:column;z-index:60;background:#17241c;border-left:2px solid #4d6a57;box-shadow:-8px 0 24px #0008;transform:translateX(105%);transition:transform .22s;overflow:auto;padding:10px 14px 30px;color:#e8f0ea}
body.hfopen #hfp{transform:none}
.hfhead{display:flex;justify-content:space-between;align-items:center;font-size:calc(18px*var(--tz,1));margin-bottom:8px}
.hfx{background:none;border:1px solid #4d6a57;color:#fff;border-radius:8px;padding:2px 9px;cursor:pointer}
.hfr{background:#22331f;border:1px solid #4d6a57;border-radius:10px;padding:8px 12px;font-size:calc(13px*var(--tz,1));margin-bottom:10px}.hfr ol{margin:6px 0 0 18px;padding:0}.hfr li{margin:3px 0}
.hfg{display:grid;grid-template-columns:1fr 1fr;gap:calc(8px*var(--mz,1));flex:1 1 auto;grid-auto-rows:minmax(min-content,1fr)}@media(max-width:520px){.hfg{grid-template-columns:1fr}}
#hfmain{display:flex;flex-direction:column;flex:1 1 auto}
.hfc{display:flex;flex-direction:column;justify-content:center}
.hfc{background:#2b3d31;border:1px solid #4d6a57;border-radius:10px;padding:8px 10px;cursor:pointer}.hfc:hover{filter:brightness(1.2)}
.hfc.glow{border-color:#ffd54a;box-shadow:0 0 0 1px #ffd54a99,0 0 14px #ffd54a55}
.hfc b{font-size:calc(14px*var(--tz,1));color:#ffd54a}.hfl{font-size:calc(12px*var(--tz,1));color:#cfe3d4;margin:3px 0}.hfc small{color:#9fb3a5;font-size:calc(11px*var(--tz,1))}
.hfh{background:#2b3d31;border-radius:10px;padding:6px 10px;margin:8px 0}.hfh .cap{display:none}.hfh .fin{margin:3px 0}.hfh .fgl{font-size:6.5px}.hfh .finrow{flex-wrap:nowrap;justify-content:center;gap:5px}.hfh .fgrp{padding:1px 4px 4px}
.hfd h3{margin:6px 0 2px;font-size:17px}.hfd h3 small{font-size:12px;color:#9fb3a5;font-weight:400}
.mini{display:flex;flex-wrap:wrap;gap:calc(3px*var(--mz,1));margin:calc(5px*var(--mz,1)) 0}.mg{display:inline-flex;gap:1px;padding:calc(2px*var(--mz,1));border:1px solid #4d6a57;border-radius:5px;background:#1d2a21}
.mt{display:inline-block;font-style:normal;width:calc(12px*var(--mz,1));height:calc(16px*var(--mz,1));line-height:calc(16px*var(--mz,1));text-align:center;font-size:calc(9px*var(--mz,1));font-weight:700;border-radius:2px;background:#f4f0e2;color:#222}
.mt.sB{color:#1b7a34}.mt.sC{color:#b3261e}.mt.sO{color:#1a4fa3}.mt.dR{background:#c62828;color:#fff}.mt.dG{background:#2e7d32;color:#fff}
.mt.dW{background:#fff;color:#1a4fa3;box-shadow:inset 0 0 0 1px #1a4fa3}.mt.w{background:#2b2b2b;color:#f5f5f5}

.mywarn{margin:4px auto;max-width:640px;background:#4a2a0a;border:1px solid #ff9800;border-radius:8px;color:#ffd9a0;font-size:13px;padding:4px 10px;text-align:center}
#dsc{display:none;position:absolute;left:10px;right:10px;top:100%;z-index:60;margin-top:2px;background:#102a1fee;border:2px solid #4d6a57;border-radius:12px;
 padding:8px 12px;box-shadow:0 10px 30px #000c;max-height:85vh;overflow:auto}
#dsc.on{display:block}
#dsc .dr{display:flex;gap:10px;align-items:flex-start;padding:3px 0;border-bottom:1px solid #2d4a3a}
#dsc .dr:last-child{border:0}
#dsc .dn{width:92px;flex:none;font-size:12px;color:#ffd54a;font-weight:700;padding-top:6px}
#dsc .dr{padding:5px 0}
#dsc .dl{display:flex;flex-wrap:wrap;gap:3px;flex:1}
#dsc .t{--h:var(--th) !important}
#dsc .t.gone{opacity:.3;filter:grayscale(.8)}
#dsc .dh{font-size:11px;color:#9fd3a8;margin-bottom:3px;letter-spacing:.05em}
#setup{display:none;max-width:760px;margin:10px auto 0;padding:14px 22px 16px;background:#243629;border:2px solid #4d6a57;border-radius:14px;text-align:center}
#setup.on{display:block}
body.starting #phpos,body.starting #tbhot,body.starting #game,body.starting #advtop,body.starting #adv,body.starting #catalog,body.starting .btmcredit,body.starting #rectab,body.starting #ltools,body.starting #dsc{display:none !important}
body.starting #setup{margin-top:4vh}
.offer{background:#1d3a2a;border:2px solid #ffd54a;border-radius:14px;padding:8px 10px;margin:0 0 10px;text-align:left}
.offer .oh{font-weight:700;color:#ffd54a;margin-bottom:4px}
.offer .ofr{display:flex;align-items:center;gap:6px;flex-wrap:wrap;padding:4px 0;border-top:1px solid #2f5a42}
.offer .oft{flex:1;min-width:150px}.offer .oft small{display:block;color:#b9c9bd;font-size:12px}
.offer button{border-radius:12px;border:1px solid #4d7a62;background:#2a4637;color:#fff;padding:5px 10px;font-size:12.5px;cursor:pointer}
.offer button.ofg{background:#ffd54a;color:#1c2a20;border-color:#ffd54a;font-weight:700}
.offer .ol{display:block;text-align:right;font-size:12px;color:#9fd3a8;text-decoration:underline;cursor:pointer;margin-top:3px}
#setup h2{margin:0 0 4px;color:#ffd54a;font-size:24px}
#setup p{margin:4px 0 6px;color:#dfece3;font-size:14px}
#setup .seg{justify-content:center}
#setup .seg button{flex:0 1 140px}
#setup button.big{background:#2e6b3a;color:#fff;border:1px solid #6fcf7f;border-radius:10px;padding:11px 40px;font-size:18px;font-weight:700;cursor:pointer;margin-top:12px}
#setup button.big:hover{filter:brightness(1.2)}
/*lrn*/
#setup .gtitle,#setup .gt{background-image:linear-gradient(105deg,transparent 38%,rgba(255,255,255,.95) 50%,transparent 62%),linear-gradient(180deg,#fff7cf 0%,#f6d768 24%,#a87a10 49%,#ffe78f 52%,#d9a520 76%,#fff2b0 100%);background-size:260% 100%,100% 100%;background-repeat:no-repeat;background-position:130% 0,0 0;-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;color:transparent;animation:gtx 3.6s ease-in-out infinite;filter:drop-shadow(0 2px 2px #000a)}
#setup .gtitle{font:700 52px Georgia,"Times New Roman",serif;letter-spacing:.16em}
#setup .gt{display:inline-block;font:700 26px Georgia,"Times New Roman",serif}
@keyframes gtx{0%{background-position:130% 0,0 0}60%,100%{background-position:-130% 0,0 0}}
#setup .gsub{color:#f2d98a;font-size:18px;margin:4px 0 6px;text-shadow:0 1px 2px #000}
#setup .bigs{display:flex;gap:22px;justify-content:center;flex-wrap:wrap;margin:18px 0 10px}
#setup .gbtn{position:relative;overflow:hidden;width:330px;padding:28px 20px;border-radius:18px;border:3px solid #c9a227;background:radial-gradient(ellipse at 50% 25%,#1d6a3d 0%,#0f4a2b 55%,#083720 100%);cursor:pointer;box-shadow:0 6px 20px #000b,inset 0 0 22px #00000088,inset 0 0 0 1px #e8c66a55}
#setup .gbtn .gs{display:block;margin-top:8px;font:600 15px "Segoe UI",Arial,sans-serif;color:#e9c967;text-shadow:0 1px 2px #000}
#setup .gbtn::after{content:"";position:absolute;top:-10%;left:-70%;width:30%;height:120%;background:linear-gradient(100deg,transparent,rgba(255,236,160,.28),transparent);transform:skewX(-20deg);animation:gshine 3.4s ease-in-out infinite;pointer-events:none}
#setup .gbtn+.gbtn::after{animation-delay:1.2s}
@keyframes gshine{0%{left:-70%}55%,100%{left:140%}}
#setup .gtitle.rt{font-size:30px;letter-spacing:.1em}
#setup .bigs.col{flex-direction:column;align-items:center;gap:8px;margin:10px 0 6px}
#setup .gbtn.rd{width:min(330px,94%);padding:7px 14px;border-width:2px;border-radius:14px}
#setup .gpn{width:min(360px,96%);margin:8px auto 0;border:2px solid #c9a24a;border-radius:16px;padding:6px 6px 8px;background:linear-gradient(180deg,#14301f,#0f2418);box-sizing:border-box}
#setup .gpn.sm{border-color:#5fb98a}
#setup .gph{display:flex;align-items:center;gap:10px;padding:2px 8px 6px;text-align:left}
#setup .gem{flex:none;width:30px;height:38px;border-radius:5px;background:linear-gradient(160deg,#fff8e1,#e8d9a8);border:2px solid #b8860b;color:#b3261e;font:700 21px/34px serif;text-align:center;box-shadow:0 2px 0 #7a5a10}
#setup .gpn.sm .gem{color:#1d6a40;border-color:#2f8f5a;box-shadow:0 2px 0 #1d5a38}
#setup .gpt b{display:block;font:700 19px/1.1 Georgia,serif;letter-spacing:.04em;color:#ffe08a}
#setup .gpn.sm .gpt b{color:#bdf0d2}
#setup .gpt i{display:block;font-size:12px;font-style:normal;letter-spacing:.05em;color:#a9c9b4;margin-top:2px}
#setup .gpn .gbtn.rd{animation:none;width:96%;margin-top:5px}
#setup .gpn .gbtn::after{display:none}
#setup .gbtn.rd .gt{font-size:19px}
#setup .gbtn.rd .gs{margin-top:1px;font-size:12px}
#setup .gbtn.slim{width:240px;padding:12px 16px;border-radius:14px;border-width:2px}#setup .gbtn.slim .gt{font-size:22px}
#setup .ptiles{display:flex;flex-wrap:wrap;gap:10px;justify-content:center;max-width:860px;margin:16px auto 4px}
#setup .ptile{width:156px;height:58px;display:flex;align-items:center;gap:9px;padding:0 10px;border-radius:12px;border:2px solid #3f6b4f;background:#133b27;color:#eaf5ec;cursor:pointer;font:600 15px "Segoe UI",Arial,sans-serif;text-align:left}
#setup .ptile:hover{filter:brightness(1.2);border-color:#7fd096}#setup .ptile.last{border-color:#e6c04a;box-shadow:0 0 10px #e6c04a66}
#setup .ptile .pn{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#setup .pav{flex:0 0 34px;height:34px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:17px;color:#fff;border:2px solid #ffffff55}
#setup .pav.plus{background:#2e6b3a;font-size:22px}#setup .ptile.addnew{border-style:dashed}
#setup .ptile.adding{width:230px;cursor:default;padding:0 8px;gap:6px}#setup .ptile.adding input{width:120px;font-size:15px;padding:5px 7px;border-radius:7px;border:1px solid #4d6a57;background:#14211a;color:#fff}
#setup .pgo{background:#2e8b4a;color:#fff;border:1px solid #6fcf7f;border-radius:7px;padding:5px 10px;cursor:pointer;font-weight:700}
#setup .gbtn:hover{filter:brightness(1.18);border-color:#ffe58f}
#setup{max-width:780px}
#setup button.lrn{background:#ff9800;color:#2b1700;border:1px solid #ffc266;border-radius:10px;padding:9px 22px;font-size:16px;font-weight:700;cursor:pointer}
#setup button.lrn:hover{filter:brightness(1.12)}
#victory .vbox.lose{background:linear-gradient(135deg,#3b2a0e,#6b4a1e);border-color:#ffb74d;box-shadow:0 -8px 40px #ffb74d55,0 4px 24px #000a}
#victory .vbox.lose .vtit{color:#ffd54a;text-shadow:0 0 16px #ffb74d;animation:none}
#victory .vbox.draw{background:linear-gradient(135deg,#26302a,#3d4a41);border-color:#9fb3a5;box-shadow:0 4px 24px #000a}
#victory .vbox.draw .vtit{color:#d0d8d2;text-shadow:none;animation:none}
#victory .vtiles .t{--h:44px !important}
#victory .vtiles .gp{display:inline-flex;gap:1px;margin:0 5px}
#victory .vtiles .t.hl{outline:3px solid #ffd54a;outline-offset:1px;border-radius:6px}
#victory button.vnext{background:#19e04a;color:#03210b;border:2px solid #8dffab;border-radius:10px;padding:8px 30px;font-size:17px;font-weight:800;cursor:pointer;margin-top:10px}
#victory .vbox.min>*:not(.vx):not(.vnrow){display:none}
#victory .vbox.min{padding:8px 40px 10px}
#victory a{color:#cfe8d4;text-decoration:underline;cursor:pointer}
#mext #tbmj.pulse{animation:mjpulse 1.1s ease-in-out infinite}
@keyframes mjpulse{0%,100%{box-shadow:0 0 8px #19e04a88,0 0 0 0 #19e04a99}50%{box-shadow:0 0 22px #39ff6a,0 0 0 7px #19e04a55;background:#7dff9a}}
#tbinfo .ci.w10{border-color:#ff9800;box-shadow:0 0 14px #ff9800}
#tbinfo .ci.w10 b{color:#ffb74d}
#tbinfo .ci.w5{border-color:#ff1744;animation:wallred .8s ease-in-out infinite}
#tbinfo .ci.w5 b{color:#ff5252}
@keyframes wallred{0%,100%{box-shadow:0 0 4px #ff1744;background:#000}50%{box-shadow:0 0 20px 3px #ff1744;background:#4a0610}}
"""

GAME_BODY = """
<div id="tbhot"></div>
<div id="game"><div id="felt">
 <div id="busy"></div>
 <div id="players"><div id="mebox"><div class="mtop"><span id="meav"></span><div class="mnm"><div id="mename">You</div></div></div><div id="meslot"></div><div id="fhbox"></div></div><div id="opps"></div></div>
 <div id="claim"></div>
 <div id="me">
  <div id="rackrow"><div id="tray" class="zone"><span class="zl">Locked sets</span></div><div id="rack" class="zone"></div><div id="msets"></div><div id="wallbox"></div><div id="mext"><div id="mjblock" onclick="if(event.target.id!=='tbmj'){var b=document.getElementById('tbmj');if(b){b.click();}}"><div id="mjslot"></div><div id="turnmsg"></div></div><div id="swrows"><span id="sortsw" class="alk" title="Sort tiles: keeps your tiles in order by suit by themselves" onclick="sortToggle()"><i></i>Sort tiles auto</span><span id="locksw" class="alk" onclick="alkToggle()"><i></i>Locked sets auto</span></div><button id="undobtn" title="Take back the tile you just threw (press U)" onclick="if(window.py_undo){py_undo();}">Undo discard</button></div></div>
 </div>
 <div id="playwrap"><div id="playing"></div></div>
 <div id="slowb"></div>
 <div id="setp"></div>
 <div id="ov"></div>
 <div id="pz">PAUSED<small>Press the P key to carry on</small></div>
</div>
<div id="dsc"></div>
</div>
<div id="setup"></div>
<div id="advtop"><span id="advstat"></span></div>
<div id="adv">@@LOAD@@</div>
<div id="catalog"></div>
<div class="btmcredit">Mah Jong Trainer &middot; &copy; 2026 Chris B (Mag00711@gmail.com). All rights reserved.</div>
<div id="rectab" onclick="if(window.__tbShow){__tbShow();}" title="Show my record and session wins">My Record</div><div id="ltools"><div id="lbox" title="Shows when the game is busy working out your hands and locked sets. Green flashing means it is ready."><div id="llab">FINDING HANDS</div><div id="lmeter"></div></div></div><div id="rtools"><div id="sidecol"><button id="mlearn" class="sbtn" title="Go to the Learning Hub" onclick="if(!(S&&S.online)&&window.py_learn){py_learn('tutor');}">Learn</button><button id="mdisc" class="sbtn" title="Hover to peek at every discard. Click to keep it open, click again to close.">Discards</button><button id="mtheme" class="sbtn" title="Colour theme: click for the next one, hold to choose from a list"><span class="thsw"></span>Colour</button><button id="miniaids" class="sbtn" title="Hints on / off (same switch as in the menu)">Hints <i></i></button><button id="mfull" class="sbtn" title="Full screen on / off">&#9974;</button><div id="udrow"><button id="mdn" class="sbtn" title="Jump down to the pung hands">&#9660;</button><button id="mup" class="sbtn" title="Back to the top">&#9650;</button></div><button id="menubtn" class="sbtn" title="Menu (or press M)" aria-label="Menu"><svg viewBox="0 0 24 24" width="18" height="16" preserveAspectRatio="xMidYMid meet"><path d="M3 6h18M3 12h18M3 18h18" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/></svg></button><button id="mredeal" class="sbtn" title="Throw this hand in and deal fresh tiles to everyone" onclick="nhAsk(true)">Redeal</button><button id="mauto" class="sbtn" title="Autoplay: the computer plays your seat so you can watch and learn" onclick="if(window.py_autoplay){py_autoplay();}">Autoplay</button></div><div id="rdq"></div></div><div id="hphint" onclick="hintHide()"><b>Need help using the game?</b><br>Press <b>?</b>, or open the menu (&#9776;) and choose <b>Game help</b>. Click to close.</div><div id="thtoast"></div><div id="thlist"></div><div id="hftab" onclick="hfToggle()" onmouseenter="hfHover()" onmouseleave="hfHoverOut()" title="Open the book of hands">Book</div><div id="hfp"></div>
<div id="victory"></div>
<div id="chattoast"></div><div id="chatdm"></div><div id="chat"><button id="chatb" onclick="chatToggle()">Chat <i id="chatn"></i></button><button id="chatdd" onclick="demoToggle()">Demo</button><div id="chatp"><div id="chatt"></div><div id="chatl"></div><div id="chatq"></div><div id="chatf"></div><div id="chati"><input id="chatx" maxlength="200" placeholder="Type a message" onkeydown="if(event.key==='Enter'){chatSend();}"><button onclick="chatSend()">Send</button></div><div id="chatf"><button id="chatm" onclick="chatAids()"></button><button id="chatd" onclick="demoToggle()"></button><a onclick="chatLeave()" id="chatlv"></a></div></div></div>
"""

GAME_JS = r"""
var NAMES=@@NAMES@@, WINDN={E:'East',S:'South',W:'West',N:'North'};
var ORD={}; NAMES.forEach(function(c,i){ORD[c]=i;});
var SLIM=false;
var S=null, L={tray:[],rack:[],drawnId:0,nid:1,hand:0,noauto:{},autoIds:[],want:null,grp:{},gn:1}, OPEN=-1, SETOPEN=false, dtimer=null, nodrag=0, drag=null;
function sl(c){return /^\d/.test(c)?c.charAt(1):'H';}
function suit(c){return ORD[c]<27?Math.floor(ORD[c]/9):3;}
function tl(c,h,cls){return '<span class="t s'+sl(c)+(cls?' '+cls:'')+'"'+(h?' style="--h:'+h+'px"':'')+'><img src="tiles/'+c+'.png" alt="'+c+'" onerror="this.parentNode.classList.add(\'x\');this.remove()"><b>'+c+'</b></span>';}
function $(i){return document.getElementById(i);}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}

/* ---------- faces ---------- */
/* ---------- avatars: 12 funny (6 female-style, 6 male-style) and 12 stylish (6 + 6); seeds 10000000+k ---------- */
function avface(k,mood){
 var o='',sad=mood=='sad',win=mood=='win';
 function c(x,y,r,f,s,w){return '<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+f+'"'+(s?' stroke="'+s+'" stroke-width="'+(w||1.5)+'"':'')+'/>';}
 function e(x,y,rx,ry,f,s,w,rot){return '<ellipse cx="'+x+'" cy="'+y+'" rx="'+rx+'" ry="'+ry+'" fill="'+f+'"'+(s?' stroke="'+s+'" stroke-width="'+(w||1.5)+'"':'')+(rot?' transform="rotate('+rot+' '+x+' '+y+')"':'')+'/>';}
 function p(d,f,s,w){return '<path d="'+d+'" fill="'+(f||'none')+'"'+(s?' stroke="'+s+'" stroke-width="'+(w||2)+'" stroke-linecap="round" stroke-linejoin="round"':'')+'/>';}
 function r(x,y,w,h,f,rx){return '<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+(rx||0)+'" fill="'+f+'"/>';}
 function goog(x,y,rad,dx,dy){return c(x,y,rad,'#fff','#222',1.6)+c(x+(dx||0),y+(dy||0),rad*.45,'#111');}
 function mouth(x,y,w,def){if(win){return p('M'+(x-w)+' '+y+' Q'+x+' '+(y+w*1.5)+' '+(x+w)+' '+y+'Z','#a3202b','#5a0f16',1.4)+p('M'+(x-w*.5)+' '+(y+w*.55)+' Q'+x+' '+(y+w*1)+' '+(x+w*.5)+' '+(y+w*.55),'#ff8a95');}
  if(sad){return p('M'+(x-w*.8)+' '+(y+w*.5)+' Q'+x+' '+(y-w*.5)+' '+(x+w*.8)+' '+(y+w*.5),'','#4a1a1a',2.2);}return def;}
 if(k<12){
  var bg=['#ffd9ec','#d8f0ff','#e5ffd6','#d6ffe9','#ffe9b8','#f3e1ff','#cfd8ff','#c9ecff','#ffe0c2','#fff0a8','#d9f4e0','#d6e4f0'][k];
  o+=r(0,0,100,100,bg);
  if(k==0){ /* cat with bow and lashes */
   o+=p('M18 48 L22 12 L46 28Z','#f4a640','#b8721a',2)+p('M82 48 L78 12 L54 28Z','#f4a640','#b8721a',2)+p('M24 36 L25 22 L38 31Z','#ffc2d6')+p('M76 36 L75 22 L62 31Z','#ffc2d6');
   o+=e(50,56,34,30,'#f4a640','#b8721a',2)+p('M36 36 L38 46M50 32 L50 44M64 36 L62 46','','#b8721a',3);
   o+=e(38,53,8,9,'#fff','#222',1.6)+e(62,53,8,9,'#fff','#222',1.6)+c(40,55,4,'#111')+c(64,55,4,'#111')+p('M30 45 L25 40M34 43 L31 37M70 45 L75 40M66 43 L69 37','','#111',2);
   o+=p('M46 63 L54 63 L50 68Z','#e9567c')+p('M20 66 L5 62M20 70 L4 72M80 66 L95 62M80 70 L96 72','','#fff',1.6);
   o+=mouth(50,72,7,p('M42 70 Q50 78 58 70','','#7a2b1a',2)+'')+p('M66 18 L80 10 L80 26Z','#ff4f8b','#b8185a',1.5)+p('M66 18 L52 10 L52 26Z','#ff4f8b','#b8185a',1.5)+c(66,18,4,'#ff9fc3');
  }else if(k==1){ /* pig diva */
   o+=e(22,32,13,15,'#ff9fb5','#c9607a',2,-25)+e(78,32,13,15,'#ff9fb5','#c9607a',2,25)+e(50,52,36,33,'#ffb3c6','#c9607a',2);
   o+=e(50,62,17,12,'#ff8aa6','#c9607a',2)+e(44,62,3,4.5,'#8a2b46')+e(56,62,3,4.5,'#8a2b46');
   o+=goog(36,44,7,1,1)+goog(64,44,7,-1,1);
   o+=p('M26 40 Q36 30 46 38M54 38 Q64 30 74 40','','#7a2b46',2.4);
   o+=mouth(50,74,8,p('M38 75 Q50 86 62 75Z','#d1263d','#7a0f22',1.4));
   for(var i=0;i<7;i++){o+=c(22+i*9.3,90+Math.sin(i/6*Math.PI)*6,4.6,'#fff','#c9c9c9',1);}
  }else if(k==2){ /* sheep with flower crown */
   for(var i=0;i<12;i++){o+=c(50+Math.cos(i/12*6.283)*30,50+Math.sin(i/12*6.283)*28,13,'#fff','#cfd4d8',1.2);}
   o+=e(50,52,22,25,'#3f3f46')+e(24,50,8,5,'#3f3f46',null,0,-20)+e(76,50,8,5,'#3f3f46',null,0,20);
   o+=goog(41,48,6.5,1,1)+goog(59,48,6.5,-1,1)+e(50,60,6,4,'#ff9fb5')+mouth(50,68,6,p('M44 67 Q50 73 56 67','','#fff',2));
   var fc=['#ff6fa5','#ffd23f','#9bd8ff','#ff9f43','#c490ff','#ff6fa5','#ffd23f'];for(var i=0;i<7;i++){var a=Math.PI+i*Math.PI/6;o+=c(50+Math.cos(a)*30,30+Math.sin(a)*14+4,5.5,fc[i],'#fff',1)+c(50+Math.cos(a)*30,30+Math.sin(a)*14+4,1.8,'#fff3a0');}
  }else if(k==3){ /* frog princess */
   o+=e(50,60,38,30,'#6fcf5a','#2f8a2a',2)+c(30,34,13,'#6fcf5a','#2f8a2a',2)+c(70,34,13,'#6fcf5a','#2f8a2a',2)+goog(30,34,9,1,2)+goog(70,34,9,-1,2);
   o+=p('M18 66 Q50 92 82 66','#4aa63a','#2f8a2a',2)+(win?'':'')+mouth(50,72,22,p('M24 68 Q50 88 76 68','#e0305a','#8a1030',2));
   o+=c(41,56,2,'#2f8a2a')+c(59,56,2,'#2f8a2a')+p('M32 14 L36 4 L43 12 L50 2 L57 12 L64 4 L68 14Z','#ffd23f','#c99a00',1.5)+c(50,12,2.2,'#e0305a');
   o+=p('M30 70 L25 66M70 70 L75 66','','#222',2);
  }else if(k==4){ /* owl professor with curlers */
   o+=p('M18 40 L16 14 L36 28Z','#9a6a3a','#5a3a1a',2)+p('M82 40 L84 14 L64 28Z','#9a6a3a','#5a3a1a',2)+e(50,56,35,36,'#b5813f','#5a3a1a',2)+e(50,66,22,22,'#f0d9a8');
   o+=c(36,48,14,'#fff','#222',2.4)+c(64,48,14,'#fff','#222',2.4)+c(37,49,6,'#111')+c(63,49,6,'#111')+p('M50 50 L44 62 L56 62Z','#ff9a1f','#b8611a',1.5)+p('M50 48 L50 50','','#222',2);
   o+=mouth(50,74,6,'')+c(24,22,7,'#ff7fb0','#b8185a',1.5)+c(40,16,7,'#7fd4ff','#2a78a8',1.5)+c(60,16,7,'#ff7fb0','#b8185a',1.5)+c(76,22,7,'#7fd4ff','#2a78a8',1.5);
   o+=p('M30 26 L34 18M66 18 L70 26','','#5a3a1a',2);
  }else if(k==5){ /* hen */
   o+=p('M36 22 Q36 6 44 14 Q46 2 54 12 Q62 2 62 16 Q66 22 60 28Z','#e8283b','#8a0f1e',1.8)+e(50,56,34,32,'#fff','#c9c9c9',2)+p('M40 66 Q50 58 60 66 L50 82Z','#ffb02e','#b87a00',1.6)+p('M44 78 Q50 96 56 78Q50 84 44 78Z','#e8283b');
   o+=goog(37,48,7,1,1)+goog(63,48,7,-1,1)+p('M28 42 L22 36M32 40 L28 33M72 42 L78 36M68 40 L72 33','','#111',2.2);
   o+=c(22,60,4,'#ffd23f','#b87a00',1)+c(78,60,4,'#ffd23f','#b87a00',1)+p('M32 56 Q28 62 32 66','','#ff9fb5',3);
   if(win||sad){o+=mouth(50,72,7,'');}
  }else if(k==6){ /* bulldog gent */
   o+=e(20,40,12,16,'#7a5230','#4a2e14',2,-15)+e(80,40,12,16,'#7a5230','#4a2e14',2,15)+e(50,52,35,32,'#c99a63','#7a5230',2)+e(50,66,24,16,'#e8c99b','#7a5230',1.6);
   o+=goog(37,46,6.5,1,1)+goog(63,46,6.5,-1,1)+c(63,46,11,'none','#d8b100',2)+p('M63 57 L66 74','','#d8b100',1.2)+e(50,58,9,6,'#2a2a2a');
   o+=p('M28 62 Q38 56 50 64 Q62 56 72 62 Q64 72 50 66 Q36 72 28 62Z','#3a2414','#1a0e06',1.5);
   o+=mouth(50,76,8,p('M42 74 Q50 80 58 74','','#4a2e14',2))+p('M42 74 L40 80 L46 76Z','#fff','#999',.8)+p('M58 74 L60 80 L54 76Z','#fff','#999',.8);
   o+=p('M26 24 Q50 4 74 24Z','#222','#000',1.5)+r(22,23,56,6,'#222',3)+r(24,25,52,2.5,'#c0392b');
  }else if(k==7){ /* penguin */
   o+=e(50,56,34,38,'#20252b','#000',2)+e(50,62,23,28,'#fff')+goog(40,42,8,1,1)+goog(60,42,8,-1,1)+p('M42 52 L58 52 L50 62Z','#ff9a1f','#b8611a',1.5);
   o+=mouth(50,66,8,p('M44 64 Q50 70 56 64','','#b8611a',1.5))+p('M50 78 L38 84 L38 94 L50 88 L62 94 L62 84Z','#c8102e','#7a0a1c',1.5)+c(50,84,4,'#7a0a1c');
   o+=p('M16 60 Q4 70 12 84 Q20 76 22 62Z','#20252b')+p('M84 60 Q96 70 88 84 Q80 76 78 62Z','#20252b')+p('M40 22 Q50 14 60 22','','#fff',2);
  }else if(k==8){ /* party bear */
   o+=c(22,28,12,'#8a5a30','#4a2e14',2)+c(78,28,12,'#8a5a30','#4a2e14',2)+c(22,28,6,'#d9a066')+c(78,28,6,'#d9a066')+e(50,54,35,33,'#8a5a30','#4a2e14',2)+e(50,66,17,13,'#d9a066','#4a2e14',1.5);
   o+=goog(37,46,6,1,1)+goog(63,46,6,-1,1)+e(50,60,6,4.5,'#2a1608');
   o+=mouth(50,72,8,p('M42 70 Q50 78 58 70','','#4a2e14',2)+p('M46 74 Q50 88 54 74Z','#ff5a7a','#b82a4a',1.2));
   o+=p('M34 24 L50 -4 L66 24Z','#ff4fa0','#b81870',1.6)+c(50,-2,4,'#ffd23f')+p('M38 18 L62 18','','#ffd23f',2.5)+p('M41 11 L59 11','','#6ad1ff',2.5);
  }else if(k==9){ /* lion comb-over */
   for(var i=0;i<14;i++){var a=i/14*6.283;o+=c(50+Math.cos(a)*35,52+Math.sin(a)*32,13,'#d9801f','#8a4f0a',1.6);}
   o+=e(50,54,28,28,'#f4c561','#8a4f0a',2)+p('M30 28 Q40 20 70 30','','#6a3a0a',2)+p('M30 28 Q50 16 70 26','','#6a3a0a',1.5);
   o+=goog(40,48,6,1,1)+goog(60,48,6,-1,1)+p('M32 40 L46 42M68 40 L54 42','','#6a3a0a',3.5);
   o+=p('M45 56 L55 56 L50 62Z','#8a3a2a')+p('M30 66 Q40 58 50 64 Q60 58 70 66 Q60 70 50 66 Q40 70 30 66Z','#6a3a0a')+mouth(50,74,7,p('M43 72 Q50 78 57 72','','#6a2a1a',2));
  }else if(k==10){ /* moose */
   o+=p('M30 30 L10 22 L12 8 M20 24 L8 34 M70 30 L90 22 L88 8 M80 24 L92 34','','#7a5a3a',6)+p('M12 8 L4 10M88 8 L96 10','','#7a5a3a',5);
   o+=e(22,44,10,6,'#8a5a30','#4a2e14',1.8,-20)+e(78,44,10,6,'#8a5a30','#4a2e14',1.8,20)+e(50,56,28,34,'#8a5a30','#4a2e14',2)+e(50,76,19,15,'#c99a63','#4a2e14',1.8);
   o+=goog(38,46,6.5,0,2)+goog(62,46,6.5,0,2)+e(43,75,3,4.5,'#2a1608')+e(57,75,3,4.5,'#2a1608')+mouth(50,84,6,'')+p('M30 36 L72 36 L66 42 L34 42Z','#e23b3b','#8a1010',1.4);
  }else if(k==11){ /* walrus */
   o+=e(50,56,38,34,'#8d9aa6','#4e5a66',2)+goog(38,42,7,1,1)+goog(62,42,7,-1,1)+e(50,58,10,6,'#2a2a2a');
   o+=p('M14 66 Q28 50 50 62 Q72 50 86 66 Q80 82 50 76 Q20 82 14 66Z','#f0f0f0','#999',1.5)+p('M40 76 L38 96 L45 96 L46 78Z','#fffbe0','#b8b080',1.2)+p('M60 76 L62 96 L55 96 L54 78Z','#fffbe0','#b8b080',1.2);
   o+=mouth(50,74,6,'')+p('M28 22 Q50 2 72 22 L72 28 L28 28Z','#fff','#888',1.6)+r(26,26,48,6,'#1f3a6a',3)+c(50,16,3,'#1f3a6a');
  }
  return '<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">'+o+'</svg>';
 }
 /* stylish portraits: flat, art-deco colour, quiet faces */
 var j=k-12,F=j<6,id=j%6;
 var T=[ /* bg, skin, hair, cloth, accent */
  ['#1f3a4d','#f1cfb1','#2a1a14','#c0392b','#e8c66a'],['#4a2b5e','#8a5a3c','#101010','#e8c66a','#fff'],['#7a3b2e','#e7b98f','#c9822a','#1d3b66','#f4ecd0'],['#16423c','#c68b62','#3a1d12','#f4ecd0','#e05a47'],['#2d2d44','#5e3a24','#0b0b0b','#ff6f91','#ffd23f'],['#5a2a3b','#f6dcc3','#d8d0c8','#2a4d69','#e8c66a'],
  ['#233d4d','#e9b98f','#1a1a1a','#8e1b2f','#e8c66a'],['#3b2a1a','#f0c9a4','#6b3f1d','#2f5d50','#f4ecd0'],['#1c2b45','#d2a07a','#2a1a10','#c9a227','#fff'],['#4a3b2a','#6e4429','#0b0b0b','#d65a31','#f4ecd0'],['#2a2d34','#f4d5b8','#7a1f1f','#1f6f78','#e8c66a'],['#2f1f3f','#a8714a','#cfcfcf','#223','#e8c66a']][j];
 var bg=T[0],sk=T[1],hr=T[2],cl=T[3],ac=T[4];
 o+=r(0,0,100,100,bg)+c(50,46,44,'#ffffff12')+p('M0 100 L0 70 L100 100Z','#ffffff0a');
 var hairBack='',hairFront='',extra='';
 if(F){
  if(id==0){hairBack=p('M22 48 Q20 14 50 14 Q80 14 78 48 L78 74 Q64 70 62 52 L38 52 Q36 70 22 74Z',hr);hairFront=p('M26 44 Q34 20 52 22 Q70 22 74 44 Q60 30 26 44Z',hr);}
  if(id==1){hairBack=p('M20 40 Q22 10 50 10 Q78 10 80 40 L86 96 L14 96Z',hr);hairFront=p('M26 44 Q34 22 50 22 Q66 22 74 44 Q56 30 26 44Z',hr);}
  if(id==2){hairBack=c(50,16,12,hr)+c(50,36,0,hr);hairFront=p('M24 46 Q26 20 50 20 Q74 20 76 46 Q60 30 50 34 Q40 30 24 46Z',hr);}
  if(id==3){hairBack=p('M22 40 Q24 8 50 8 Q76 8 78 40 L74 60 L26 60Z',cl);hairFront=p('M22 34 Q50 26 78 34 L78 22 Q50 6 22 22Z',ac);extra=p('M32 30 Q50 24 68 30','','#fff6',1.5);}
  if(id==4){hairBack=c(50,40,38,hr)+c(24,26,12,hr)+c(76,26,12,hr);hairFront='';}
  if(id==5){hairBack=p('M26 46 Q24 22 50 20 Q76 22 74 46Z',hr);hairFront=p('M28 44 Q40 22 64 26 Q74 30 72 44 Q56 34 28 44Z',hr);}
 }else{
  if(id==0){hairBack='';hairFront=p('M26 42 Q26 16 52 16 Q76 18 74 42 Q66 28 50 28 Q36 28 26 42Z',hr);}
  if(id==1){hairBack=c(50,14,10,hr);hairFront=p('M26 42 Q28 20 50 20 Q72 20 74 42 Q60 30 50 32 Q40 30 26 42Z',hr);}
  if(id==2){hairBack='';hairFront=p('M26 42 Q28 22 50 22 Q72 22 74 42 Q60 32 50 33 Q40 32 26 42Z',hr)+p('M18 32 Q50 24 82 32 L78 26 Q50 2 22 26Z',ac,'#0006',1)+r(18,30,64,5,'#2a1a10',2);}
  if(id==3){hairBack='';hairFront=p('M27 40 Q28 18 50 18 Q72 18 73 40 Q70 30 50 28 Q30 30 27 40Z',hr);}
  if(id==4){hairBack='';hairFront=p('M28 38 Q36 30 50 32 Q64 30 72 38',hr,'#0000');}
  if(id==5){hairBack=p('M22 40 Q22 10 50 10 Q78 10 78 40 L82 92 L18 92Z',hr);hairFront=p('M28 44 Q30 22 50 22 Q70 22 72 44 Q60 30 50 32 Q40 30 28 44Z',hr);}
 }
 o+=hairBack;
 o+=p('M8 100 Q12 74 50 72 Q88 74 92 100Z',cl)+r(43,60,14,16,sk)+p('M38 76 L50 90 L62 76','',ac,2.4);
 if(!F&&id==4){o+=p('M44 78 L50 84 L56 78 L56 86 L50 82 L44 86Z',ac);}
 o+=e(50,46,24,28,sk);
 o+=hairFront;
 var ey=46,lipc=F?['#c0283f','#a01c3a','#e05a47','#8a1c2f','#d94a6a','#b83055'][id]:'#a0524a';
 o+=p('M33 '+(ey-1)+' Q39 '+(ey-5)+' 45 '+(ey-1)+'M55 '+(ey-1)+' Q61 '+(ey-5)+' 67 '+(ey-1),'','#1a1010',2)+p('M34 '+(ey+1)+' Q39 '+(ey+3)+' 44 '+(ey+1)+'M56 '+(ey+1)+' Q61 '+(ey+3)+' 66 '+(ey+1),'','#1a101088',1);
 o+=c(39,ey+.5,1.7,'#1a1010')+c(61,ey+.5,1.7,'#1a1010')+p('M50 48 L47 58 Q50 60 54 58','','#0005',1.5);
 if(F){o+=p('M33 '+(ey-9)+' Q39 '+(ey-12)+' 45 '+(ey-9)+'M55 '+(ey-9)+' Q61 '+(ey-12)+' 67 '+(ey-9),'','#1a1010',1.6);}
 else{o+=p('M32 '+(ey-8)+' Q39 '+(ey-12)+' 46 '+(ey-8)+'M54 '+(ey-8)+' Q61 '+(ey-12)+' 68 '+(ey-8),'','#1a1010',2.8);}
 if(win){o+=p('M40 66 Q50 76 60 66Z','#fff',lipc,1.6);}else if(sad){o+=p('M42 69 Q50 63 58 69','',lipc,2.4);}else{o+=p('M42 66 Q50 '+(F?72:70)+' 58 66','',lipc,F?3:2.2);}
 if(F&&id==0||F&&id==4){o+=c(26,56,3,ac)+c(74,56,3,ac);}
 if(F&&id==1){o+=p('M50 7 L50 7','',ac,1)+c(26,58,4,ac,'#fff6',1)+c(74,58,4,ac,'#fff6',1);}
 if(F&&id==2){o+=c(50,12,4,ac)+p('M30 70 L50 66 L70 70','','#0000');}
 if(F&&id==3){o+=c(26,60,3.4,ac)+c(74,60,3.4,ac);}
 if(F&&id==5){o+=c(39,ey,9,'none','#1a1010',1.8)+c(61,ey,9,'none','#1a1010',1.8)+p('M48 '+ey+' L52 '+ey,'','#1a1010',1.8);}
 if(!F&&id==0){o+=p('M30 60 Q50 90 70 60 L66 56 Q50 70 34 56Z',hr,null)+p('M40 66 Q50 63 60 66','','#0000');}
 if(!F&&id==1){o+=p('M34 58 Q50 78 66 58','','#0000')+p('M32 56 Q36 70 50 72 Q64 70 68 56 Q60 66 50 66 Q40 66 32 56Z',hr);}
 if(!F&&id==3){o+=c(39,ey,9,'none',ac,2)+c(61,ey,9,'none',ac,2)+p('M48 '+ey+' L52 '+ey,'',ac,2)+p('M30 62 Q50 74 70 62 Q64 70 50 70 Q36 70 30 62Z','#1a101030');}
 if(!F&&id==4){o+=p('M36 62 Q50 58 64 62 Q50 66 36 62Z',hr);}
 if(!F&&id==5){o+=p('M33 60 Q50 80 67 60 Q60 70 50 70 Q40 70 33 60Z','#d0d0d0');}
 return '<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">'+o+'</svg>';
}

function rng(seed){var s=seed>>>0;return function(){s=(Math.imul(s,1664525)+1013904223)>>>0;return s/4294967296;};}
function face(seed,mood){
 if(seed>=10000000){return avface(seed-10000000,mood);}
 var r=rng(seed*7+3),P=function(a){return a[Math.floor(r()*a.length)];};
 var skin=P(['#f6d5b8','#e9b98f','#c98e63','#9b6540','#6f4529','#f2c9a5']),hair=P(['#222','#4a2c17','#8a5a2b','#c9c9c9','#e5b84a','#7a1f1f','#f0f0f0']);
 var bg=P(['#2b5d7a','#6a3d7a','#7a5a2b','#2b7a55','#7a2b3d','#3d4d7a']),shirt=P(['#c0392b','#2980b9','#27ae60','#8e44ad','#d68910','#34495e']);
 var style=Math.floor(r()*6),glasses=r()<.35,mous=r()<.22,hat=r()<.18,eyes=Math.floor(r()*3),w=r()<.5;
 var o='<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg"><rect width="100" height="100" fill="'+bg+'"/>';
 if(style==2){o+='<path d="M20 55 Q18 18 50 16 Q82 18 80 55 L84 92 L16 92Z" fill="'+hair+'"/>';}
 o+='<path d="M10 100 Q14 74 50 72 Q86 74 90 100Z" fill="'+shirt+'"/><rect x="42" y="62" width="16" height="14" fill="'+skin+'"/>';
 o+='<ellipse cx="50" cy="46" rx="25" ry="29" fill="'+skin+'"/>';
 if(style==1){o+='<path d="M24 40 Q24 14 50 14 Q76 14 76 40 Q64 28 50 28 Q36 28 24 40Z" fill="'+hair+'"/>';}
 if(style==3){o+='<circle cx="50" cy="12" r="10" fill="'+hair+'"/><path d="M25 38 Q27 17 50 17 Q73 17 75 38 Q62 26 50 26 Q38 26 25 38Z" fill="'+hair+'"/>';}
 if(style==4){o+='<path d="M25 42 Q22 14 55 15 Q80 16 76 42 Q70 24 50 26 Q34 28 25 42Z" fill="'+hair+'"/>';}
 if(style==5){for(var i=0;i<9;i++){o+='<circle cx="'+(26+i*6)+'" cy="'+(24+Math.abs(4-i)*2.5)+'" r="7" fill="'+hair+'"/>';}}
 if(style==2){o+='<path d="M25 44 Q26 20 50 19 Q74 20 75 44 Q62 28 50 28 Q38 28 25 44Z" fill="'+hair+'"/>';}
 if(hat){o+='<rect x="22" y="20" width="56" height="9" rx="3" fill="#333"/><rect x="32" y="8" width="36" height="16" rx="5" fill="#444"/>';}
 var ey=mood=='sad'?47:45;
 o+='<circle cx="39" cy="'+ey+'" r="'+(eyes==1?3.4:2.6)+'" fill="#222"/><circle cx="61" cy="'+ey+'" r="'+(eyes==1?3.4:2.6)+'" fill="#222"/>';
 o+='<path d="M33 '+(ey-7)+' Q39 '+(ey-10)+' 45 '+(ey-7)+'M55 '+(ey-7)+' Q61 '+(ey-10)+' 67 '+(ey-7)+'" stroke="'+hair+'" stroke-width="2.4" fill="none"/>';
 o+='<path d="M50 48 L47 58 Q50 60 53 58" stroke="#0004" stroke-width="1.6" fill="none"/>';
 if(glasses){o+='<circle cx="39" cy="'+ey+'" r="8" fill="none" stroke="#222" stroke-width="1.8"/><circle cx="61" cy="'+ey+'" r="8" fill="none" stroke="#222" stroke-width="1.8"/><path d="M47 '+ey+' L53 '+ey+'" stroke="#222" stroke-width="1.8"/>';}
 if(mous){o+='<path d="M38 64 Q50 58 62 64 Q50 62 38 64Z" fill="'+hair+'"/>';}
 if(mood=='win'){o+='<path d="M38 66 Q50 78 62 66Z" fill="#fff" stroke="#722" stroke-width="1.5"/>';}
 else if(mood=='sad'){o+='<path d="M40 72 Q50 64 60 72" stroke="#722" stroke-width="2.2" fill="none"/>';}
 else{o+='<path d="M41 67 Q50 '+(w?73:70)+' 59 67" stroke="#722" stroke-width="2.2" fill="none"/>';}
 return o+'</svg>';
}

/* ---------- rack model ---------- */
function reconcile(){
 var changed=false, want={},have={}; S.hand.forEach(function(c){want[c]=(want[c]||0)+1;});
 var fresh=(L.hand!==S.hand_no)||(L.rack.length+L.tray.length===0);
 if(fresh&&S.layout&&S.layout.hand===S.hand_no){ /* page was reloaded: restore the saved arrangement */
  var cnt={},ok=true; (S.layout.rack||[]).concat(S.layout.tray||[]).forEach(function(c){cnt[c]=(cnt[c]||0)+1;});
  for(var k in want){if(cnt[k]!==want[k]){ok=false;}} for(var k2 in cnt){if(want[k2]!==cnt[k2]){ok=false;}}
  if(ok){L.rack=S.layout.rack.map(function(c){return {id:L.nid++,c:c};});L.tray=S.layout.tray.map(function(c){return {id:L.nid++,c:c};});L.hand=S.hand_no;L.drawnId=0;}
 }
 if(L.hand!==S.hand_no&&!(L.rack.length+L.tray.length)){L.hand=S.hand_no;}
 if(L.hand!==S.hand_no){L.rack=[];L.tray=[];L.hand=S.hand_no;L.drawnId=0;L.noauto={};L.autoIds=[];L.want=null;L.grp={};}
 L.rack.concat(L.tray).forEach(function(o){have[o.c]=(have[o.c]||0)+1;});
 for(var c in have){var extra=have[c]-(want[c]||0);
  while(extra>0){changed=true;var i=-1;for(var j=L.rack.length-1;j>=0;j--){if(L.rack[j].c===c){i=j;break;}}
   if(i>=0){if(L.rack[i].id===L.drawnId){L.drawnId=0;}L.rack.splice(i,1);}
   else{for(var j2=L.tray.length-1;j2>=0;j2--){if(L.tray[j2].c===c){var gone=L.tray.splice(j2,1)[0];unlockGrp(gone);break;}}}
   extra--;}}
 var added=[];
 for(var c2 in want){var need=want[c2]-(have[c2]||0)>0?want[c2]-(have[c2]||0):0;
  for(var q=0;q<need;q++){added.push(c2);}}
 var wasEmpty=(L.rack.length+L.tray.length)===0;
 var dr=(S.turn===0&&S.drawn&&S.phase==='play')?S.drawn:null;
 if(!dr){L.drawnId=0;}
 if(added.length){changed=true;}
 added.sort(function(a,b){return ORD[a]-ORD[b];});
 added.forEach(function(c3){var o={id:L.nid++,c:c3};
  if(!wasEmpty&&c3===dr){L.drawnId=o.id;dr=null;}
  L.rack.push(o);});
 if(wasEmpty&&S.drawn&&S.turn===0){ /* dealer's 14th tile */
  for(var z=L.rack.length-1;z>=0;z--){if(L.rack[z].c===S.drawn){var t=L.rack.splice(z,1)[0];L.rack.push(t);L.drawnId=t.id;break;}}}
 var pk=(S.opts.hint&&S.playing&&S.playing.order&&S.playing.order.length)?S.playing.n+':'+S.playing.order.join(','):'';
 var hk=(S.opts.hint&&S.hint&&S.hint.length)?S.hint.join(','):'';
 var pl=(S.plan&&S.plan.all)?JSON.stringify(S.plan.all):'';
 if(S.opts.autosort&&(changed||wasEmpty||pk!==L.pkey||hk!==L.hkey||pl!==L.plkey)){sortRack();}
 L.pkey=pk;L.hkey=hk;L.plkey=pl;
}
function sortRack(){
 var dt=null,items=[],hs=[],useHint=!!(S.opts.hint&&S.hint&&S.hint.length&&S.playing!==undefined);
 L.rack.forEach(function(o){if(o.id===L.drawnId&&!useHint){dt=o;}else{items.push(o);}});
 if(useHint){var hc={};S.hint.forEach(function(c){hc[c]=(hc[c]||0)+1;});
  for(var q=items.length-1;q>=0;q--){var c0=items[q].c;if(hc[c0]>0){hc[c0]--;hs.unshift(items.splice(q,1)[0]);}}}
 var od=(S.opts.hint&&S.playing&&S.playing.order)||[],lead=[];
 if(od.length){var pool=items.slice();od.forEach(function(c){for(var i=0;i<pool.length;i++){if(pool[i].c===c){lead.push(pool.splice(i,1)[0]);break;}}});items=pool;}
 items.sort(function(a,b){return ORD[a.c]-ORD[b.c];});
 L.nmatch=lead.length;items=lead.concat(items);
 hs.sort(function(a,b){return (a.id===L.drawnId?1:0)-(b.id===L.drawnId?1:0);});
 L.rack=items.concat(hs); if(dt){L.rack.push(dt);}
 sortTray();
}
function grpOn(){return !!(S&&S.opts.autosort&&S.opts.hint&&!S.strict&&S.plan&&S.plan.all&&S.plan.all.length);}
/* Locked box with Sort tiles auto on: tiles sit in the groups of the hand being played (finished or part-built), each in a slim box; the rest follow */
function groupTray(){
 L.tg=[];L.tgm={};
 if(!grpOn()||!L.tray||!L.tray.length){return false;}
 var pool=L.tray.slice(),boxes=[];
 var sc=S.plan.all.map(function(g,i){var have={};pool.forEach(function(o){have[o.c]=(have[o.c]||0)+1;});var m=0;g.forEach(function(c){if(have[c]>0){have[c]--;m++;}});return {i:i,g:g,m:m,full:m===g.length};});
 sc.sort(function(a,b){return (b.full-a.full)||(b.m-a.m)||(a.i-b.i);});
 sc.forEach(function(x){
  var got=[];x.g.forEach(function(c){for(var k=0;k<pool.length;k++){if(pool[k].c===c){got.push(pool.splice(k,1)[0]);break;}}});
  if(got.length>=2){boxes.push({i:x.i,tiles:got,full:got.length===x.g.length});}else{got.forEach(function(o){pool.push(o);});}
 });
 boxes.sort(function(a,b){return a.i-b.i;});
 pool.sort(function(a,b){return ORD[a.c]-ORD[b.c];});
 var out=[];boxes.forEach(function(b,bi){b.tiles.forEach(function(o){out.push(o);L.tgm[o.id]=bi+1;});L.tg.push(b);});
 pool.forEach(function(o){out.push(o);});
 var same=out.length===L.tray.length;for(var i=0;same&&i<out.length;i++){if(out[i]!==L.tray[i]){same=false;}}
 if(!same){L.tray=out;}
 return true;
}
function sortTray(){
 if(groupTray()){return;}
 if(!L.tray||L.tray.length<2){return;}
 var units=[],byg={};
 L.tray.forEach(function(o){var g=(L.autoIds.indexOf(o.id)>=0)?(L.grp[o.id]||0):0;if(g){if(!byg[g]){byg[g]=[];units.push(byg[g]);}byg[g].push(o);}else{units.push([o]);}});
 units.forEach(function(u){u.sort(function(a,b){return ORD[a.c]-ORD[b.c];});});
 units.sort(function(a,b){return ORD[a[0].c]-ORD[b[0].c];});
 var out=[];units.forEach(function(u){u.forEach(function(o){out.push(o);});});
 var same=out.length===L.tray.length;for(var i=0;same&&i<out.length;i++){if(out[i]!==L.tray[i]){same=false;}}
 if(!same){L.tray=out;}
}
function saveLayout(){if(window.py_layout){py_layout({hand:S.hand_no,rack:L.rack.map(function(o){return o.c;}),tray:L.tray.map(function(o){return o.c;})});}}
var FTK='';
function fitTiles(){
 var g=$('game'),rr=$('rackrow');if(!rr||!g){return;}fitPlaying();
 var key=g.clientWidth+'x'+window.innerHeight+'|'+(typeof L!=='undefined'&&L.tray?L.tray.length+'/'+L.rack.length:'')+'|'+(S&&S.sets&&S.sets[0]?S.sets[0].length:0)+'|'+(NHC?1:0);
 if(key===FTK&&g.style.getPropertyValue('--th')){return;}
 var cap=Math.max(44,Math.min(96,Math.floor(window.innerHeight*0.11))),lo=36,hi=cap;
 function put(v){if(g.style.getPropertyValue('--th')!==v+'px'){g.style.setProperty('--th',v+'px');}document.documentElement.style.setProperty('--cth',v+'px');
  var rk=$('rack'),tr=$('tray'),hh=(rk?rk.offsetHeight:0)+(tr?tr.offsetHeight:0)+8;if(hh>40){g.style.setProperty('--wbw',hh+'px');}}
 function fits(v){put(v);return rr.scrollWidth<=rr.clientWidth+1;}
 /* biggest tile size at which the whole row (Wall, Your Hand over Locked sets, button column) still fits */
 if(fits(hi)){FTK=key;return;}
 while(hi-lo>1){var mid=Math.floor((lo+hi)/2);if(fits(mid)){lo=mid;}else{hi=mid;}}
 put(lo);FTK=key;fitPlaying();
}

/* ---------- drawing ---------- */
function seatTag(p){
 var si=S.seatinfo;if(!si||!si[p]){return '';}
 var d=si[p],lk=!!(S.online&&S.online.locked);
 if(d.tag==='computer'){return '<div class="otag">Computer</div>';}
 if(d.tag==='gone'){return '<div class="otag gone">Disconnected, computer playing</div>';}
 var h='<div class="obd"><span class="bd'+(d.aids?' on':(lk?' lk':''))+'" title="Hints">'+(lk?'Hints off (host)':'Aids')+'</span><span class="bdr">'+(d.ms!=null?'<i class="pg '+(d.ms<150?'g':(d.ms<400?'y':'r'))+'" title="Connection: '+d.ms+' ms"></i>':'')+'<span class="bd'+(d.auto?' on':'')+'" title="Auto lock of finished sets">Auto</span></span>';
 return h+'</div>';
}
function demoToggle(){if(S&&S.online&&S.online.role==='host'&&window.py_net){py_net('demo',S.online.demo?0:1);}}
function chatAids(){if(S&&S.online&&S.online.role==='host'&&window.py_net){py_net('aids',S.online.aids?0:1);}}
function oppHtml(p){
 var fsh=!!(S.fish&&S.fish[p]&&S.phase==='play'),turn=(S.phase==='play'&&S.turn===p), dl=(S.dealer===p), won=(S.result&&S.result.winner===p);
 var mood=won?'win':((S.result&&S.result.kind==='win'&&S.result.winner!==p)?'sad':'');
 var sets=S.sets[p].map(function(s){return '<span class="oset'+(s.c?' cs':'')+'">'+s.t.map(function(c){return tl(c);}).join('')+'</span>';}).join('');
 var th=TH(),pend=(PEND.p===p&&Date.now()<PEND.until),slot='',tt='';
 if(HOLDP===p){slot='<span class="tbk" style="--h:'+th+'px"></span>';tt='Has just picked up a tile';}
 else if(S.last&&S.last.from===p){slot=tl(S.last.t,th);tt='Last discard';}
 var say=S.say&&S.say[p]?'<span class="say">'+esc(S.say[p])+'</span>':'';
 var dlp='';
 if(OPEN===p){dlp='<div class="dlp" onclick="event.stopPropagation()"><h4>'+esc(S.names[p])+' - DISCARDS ('+S.disc[p].length+')</h4><div class="tl">'+
   (S.disc[p].length?srt(S.disc[p]).map(function(d){return tl(d[0],0,d[1]?'gone':'');}).join(''):'<span style="color:#9fb3a5">Nothing thrown yet</span>')+'</div></div>';}
 var swp=(S.swap&&S.swap.with===S.names[p])||(S.swapnote&&S.swapnote.with===S.names[p]);
 return '<div class="opp'+(turn?' turn':'')+(won?' win':'')+(swp?' swwith':'')+'" onclick="toggleOpen('+p+',event)">'+say+
  '<div class="fc">'+face(S.faces[p],mood)+'</div><div class="onm">'+esc(S.names[p])+seatTag(p)+'</div>'+
  '<div class="obot"><span class="wd'+(dl?' dl':'')+(fsh?' fs':'')+'">'+(fsh?WINDN[S.winds[p]].charAt(0)+(dl?' D':'')+'-Fishing':WINDN[S.winds[p]]+(dl?' (dealer)':''))+'</span><span class="osets">'+sets+'</span></div>'+
  '<div class="oslot'+(slot?'':' emp')+(pend?' pend':'')+'" id="oslot'+p+'" title="'+tt+'">'+slot+'</div>'+dlp+'</div>';
}
function toggleOpen(p,e){if(e){e.stopPropagation();}OPEN=(OPEN===p)?-1:p;renderOpps();}
function renderOpps(){var h=[1,2,3].map(oppHtml).join('');
 if(OPEN===0){h+='<div class="dlp" style="left:50%;transform:translateX(-50%);top:70px" onclick="event.stopPropagation()"><h4>YOUR DISCARDS ('+S.disc[0].length+')</h4><div class="tl">'+
  (S.disc[0].length?srt(S.disc[0]).map(function(d){return tl(d[0],0,d[1]?'gone':'');}).join(''):'<span style="color:#9fb3a5">Nothing thrown yet</span>')+'</div></div>';}
 if(window.__oppH!==h){window.__oppH=h;$('opps').innerHTML=h;}}
function renderMid(){
 var ti=$('tbinfo');
 if(ti){ti.innerHTML='<span class="ci"><small>HAND</small><b>'+S.hand_no+'</b></span>';}
 wallRender();
 var mood=(S.result&&S.result.kind==='win')?(S.result.winner===0?'win':'sad'):'';
 var av=$('meav');if(av){av.innerHTML=face(S.faces[0],mood);av.className=(S.phase==='play'&&S.turn===0&&!S.paused)?'turn':'';}
 var mn=$('mename');if(mn){mn.innerHTML=esc(S.me||'You')+'<br><span style="font-size:11px;color:#9fd3a8">'+WINDN[S.winds[0]]+(S.dealer===0?' (dealer)':'')+'</span>'+seatTag(0);}
 var tm=$('turnmsg');if(tm){var tmt=S.auto?'Autoplay is on:\nthe computer is\nplaying for you.':'Click tiles to pick them.\nRight\u2011click discards,\nclick and hold locks.';if(tm.textContent!==tmt){tm.textContent=tmt;}tm.classList.toggle('yturn',!!(S.phase==='play'&&S.canDiscard&&!(S.swap&&S.swap.pick)));}
 var mb2=$('mebox');if(mb2){mb2.classList.toggle('turn',S.phase==='play'&&S.turn===0&&!S.paused);}
 var mb=$('tbmj');if(mb){mb.classList.toggle('pulse',!!S.canwin);}if(S.canwin&&S.opts.automj&&!window.AMJ&&!S.auto){window.AMJ=setTimeout(function(){window.AMJ=0;if(S&&S.canwin&&S.opts.automj&&window.py_mahjong){window.py_mahjong();}},1100);}var mbk=$('mjblock');if(mbk){mbk.classList.toggle('pulse',!!S.canwin);}
 $('felt').className=SLIM?'slim':'';
}
function toggleSlim(){SLIM=!SLIM;try{localStorage.setItem('mjslim',SLIM?'1':'0');}catch(e){}renderOpps();renderMid();renderCtl();}
var SWSEL=[],SWKEY='';
function swTiles(a){return (a||[]).map(function(t){return tl(t);}).join('');}
function swMark(){var all=document.querySelectorAll('#rack .rt');for(var i=0;i<all.length;i++){all[i].classList.toggle('swsel',!!(S&&S.swap&&SWSEL.indexOf(+all[i].getAttribute('data-id'))>=0));}}
function swGo(){if(!S||!S.swap||SWSEL.length!==3||!window.py_swap){return;}var names=[];SWSEL.forEach(function(id){var f=find(id);if(f){names.push(L[f.z][f.i].c);}});if(names.length!==3){return;}SWSEL=[];S.swap=null;renderClaim();py_swap(names);}
function swNote(n){return '<span><b>Swap '+(n.step+1)+' of 3, with '+esc(n.with)+'</b> ('+esc(n.label)+(n.label==='opposite'?' you':' of you')+'). You passed</span>'+swTiles(n.give)+'<span>and got</span>'+swTiles(n.got);}
var SND=true,ACX=null,WAS_T=false,WAS_C=false;try{SND=localStorage.getItem('mjsnd')!=='0';}catch(e){}
function sndToggle(){SND=!SND;try{localStorage.setItem('mjsnd',SND?'1':'0');}catch(e){}if(SND){beep(1);}renderCtl();}
function beep(k){if(!SND){return;}try{ACX=ACX||new (window.AudioContext||window.webkitAudioContext)();var o=ACX.createOscillator(),g=ACX.createGain(),t=ACX.currentTime;o.type='sine';o.frequency.value=k===2?660:880;g.gain.setValueAtTime(0.0001,t);g.gain.exponentialRampToValueAtTime(0.12,t+0.01);g.gain.exponentialRampToValueAtTime(0.0001,t+0.14);o.connect(g);g.connect(ACX.destination);o.start(t);o.stop(t+0.16);}catch(e){}}
function soundWatch(){if(!S||S.phase!=='play'){WAS_T=false;WAS_C=false;return;}var t=!!(S.canDiscard&&!S.auto),c=!!S.claim;if(t&&!WAS_T){beep(1);}if(c&&!WAS_C){beep(2);}WAS_T=t;WAS_C=c;}
setInterval(soundWatch,400);
function renderClaim(){
 var c=$('claim');
 var k0=S&&S.swap?(S.swap.step+'|'+S.hand_no):'';if(k0!==SWKEY){SWKEY=k0;SWSEL=[];}
 if(S&&S.swap&&S.swap.pick){
  var sw0=S.swap,hh='';
  if(S.swapnote){hh+='<div class="swprev">'+swNote(S.swapnote)+'</div>';}
  hh+='<div class="swmain"><span><b>Goulash, swap '+(sw0.step+1)+' of 3.</b> Click <b>3 tiles</b> in your hand to pass to <b>'+esc(sw0.with)+'</b> ('+esc(sw0.label)+(sw0.label==='opposite'?' you':' of you')+'). Picked '+SWSEL.length+' of 3.</span><button class="mjgo" '+(SWSEL.length===3?'':'disabled ')+'onclick="swGo()">Swap</button></div>';
  c.className='on sw';c.innerHTML=hh;swMark();return;}
 if(S&&S.swapnote&&S.swapnote.wait){var nn=S.swapnote;c.className='on sw';c.innerHTML='<div class="swmain">'+swNote(nn)+'<button class="mjgo" onclick="if(window.py_swapok){py_swapok();}">'+(nn.step>=2?'Start playing':'Next swap')+'</button></div>';return;}
 if(S&&S.swapnote&&!S.swapnote.wait){c.className='on sw';c.innerHTML='<div class="swmain">'+swNote(S.swapnote)+'</div>';return;}
 if(!S.claim){
  if(S.kongs&&S.kongs.length&&S.canDiscard&&!kongSkip()){var kh='<span>You can declare a kong:</span>';S.kongs.forEach(function(k){kh+=tl(k)+'<button onclick="kong(\''+k+'\')">Kong</button>';});kh+='<button class="pass" onclick="kongNo()">No thanks</button>';c.className='on';c.innerHTML=kh;return;}
  c.className='';c.innerHTML='';return;}
 var h=tl(S.claim.tile)+'<span><b>'+esc(S.names[S.claim.from])+'</b> threw this. Take it?</span>';
if(S.claim.win){h=tl(S.claim.tile)+'<span><b>'+esc(S.names[S.claim.from])+'</b> threw the tile that completes your hand.</span><button class="mjgo" onclick="claim(\'win\')">MAH JONG!</button><button class="pass" onclick="claim(\'pass\')">Pass</button>';c.className='on';c.innerHTML=h;return;}
 if(S.claim.pung){h+='<button onclick="claim(\'pung\')">Pung</button>';}
 if(S.claim.kong){h+='<button onclick="claim(\'kong\')">Kong</button>';}
 h+='<button class="pass" onclick="claim(\'pass\')">Pass</button>';
 c.className='on';c.innerHTML=h;
}
function claim(k){if(S&&S.claim&&window.py_claim){S.claim=null;renderClaim();py_claim(k);}}
function leftCount(c){
 var n=0;S.hand.forEach(function(x){if(x===c){n++;}});
 S.sets[0].forEach(function(s){s.t.forEach(function(x){if(x===c){n++;}});});
 for(var p=1;p<4;p++){S.sets[p].forEach(function(s){if(!s.c){s.t.forEach(function(x){if(x===c){n++;}});}});}
 for(var q=0;q<4;q++){S.disc[q].forEach(function(d){if(d[0]===c&&!d[1]){n++;}});}
 return Math.max(0,4-n);
}
function leftHtml(c){
 if(!S.opts.hint){return '';}
 var n=leftCount(c);
 if(!n){return '<span class="rm" title="None left"><i class="z"></i></span>';}
 var h='';for(var k=0;k<n;k++){h+='<i></i>';}
 return '<span class="rm" title="'+n+' left">'+h+'</span>';
}
function rackHtml(){
 var out='',prev=null,n=L.rack.length;
 var HINTIDS={};if(S.opts.hint&&S.hint&&S.hint.length){var hc={};S.hint.forEach(function(c){hc[c]=(hc[c]||0)+1;});for(var q=n-1;q>=0;q--){var oc=L.rack[q].c;if(hc[oc]>0){hc[oc]--;HINTIDS[L.rack[q].id]=1;}}}
 L.rack.forEach(function(o,i){
  var isDr=(o.id===L.drawnId);
  if(prev!==null){
   if(isDr&&i===n-1){out+='<span class="gaph"></span>';}
   else if(S.opts.autosort&&L.pkey&&L.nmatch&&i===L.nmatch){out+='<span class="gapq"></span>';}
   else if(S.opts.autosort&&!(L.pkey&&L.nmatch)&&suit(prev.c)!==suit(o.c)){out+='<span class="gapq"></span>';}
  }
  var hint=(S.opts.hint&&HINTIDS[o.id])?' hint':'';
  out+='<span class="rt'+(isDr?' drawn':'')+((isDr&&PEND.p===0&&Date.now()<PEND.until)?' pend':'')+hint+'" data-id="'+o.id+'">'+leftHtml(o.c)+tl(o.c)+'</span>';
  prev=o;
 });
 return out;
}
function trayHtml(){
 return '<span class="zl vt">Locked</span>'+S.sets[0].map(function(s){return '<span class="mset shown">'+setLab(s.t)+s.t.map(function(c){return tl(c);}).join('')+'</span>';}).join('')+trayTiles();}
function setLab(cs){return '';}
function setLabOld(cs){var n=cs.length,x=cs[0],same=cs.every(function(c){return c===x;}),w='ESWN',h='',u=1;
 if(same){h=n===2?'PAIR':(n===3?'PUNG':(n===4?'KONG':''));}
 else if(n===2&&/^[1-9][BCO]$/.test(cs[0])&&cs[0].charAt(0)===cs[1].charAt(0)){h='MIX PAIR';}
 else if(cs.every(function(c){return w.indexOf(c)>=0&&c.length===1;})){h='WINDS';}
 else if(cs.every(function(c){return c==='RD'||c==='GD'||c==='WD';})){h='DRAGONS';}
 else if(n===3&&cs.every(function(c){return /^[1-9][BCO]$/.test(c);})){var a=cs.map(function(c){return +c.charAt(0);}).sort(function(p,q){return p-q;});
  if(a[1]===a[0]+1&&a[2]===a[1]+1){h=(cs[0].charAt(1)===cs[1].charAt(1)&&cs[1].charAt(1)===cs[2].charAt(1))?'CHOW':'MIX CHOW';}}
 return h?'<i class="slab">'+h+'</i>':'';}
function trayTiles(){
 if(L.tg&&L.tg.length&&grpOn()){var o2='',cu=0;
  L.tray.forEach(function(o){var g=L.tgm[o.id]||0;if(g!==cu){if(cu){o2+='</span>';}if(g){var bx=L.tg[g-1];o2+='<span class="tgrp'+(bx.full?'':' part')+'">'+(bx.full?setLab(bx.tiles.map(function(q){return q.c;})):'');}cu=g;}
   o2+='<span class="rt" data-id="'+o.id+'">'+tl(o.c)+'</span>';});
  if(cu){o2+='</span>';}return o2;}
 var out='',cur=0,show=!!(S.opts.hint&&S.opts.autolock&&!S.strict);
 L.tray.forEach(function(o){var g=show&&L.autoIds.indexOf(o.id)>=0?(L.grp[o.id]||0):0;if(g!==cur){if(cur){out+='</span>';}if(g){out+='<span class="tgrp">'+setLab(L.tray.filter(function(q){return L.grp[q.id]===g&&L.autoIds.indexOf(q.id)>=0;}).map(function(q){return q.c;}));}cur=g;}
  out+='<span class="rt" data-id="'+o.id+'">'+tl(o.c)+'</span>';});
 if(cur){out+='</span>';}return out;}
var HHT=null;function hintHide(){var h=$('hphint');if(h){h.style.display='none';}clearTimeout(HHT);try{localStorage.setItem('mjhint1','1');}catch(e){}}
function hintShow(){var done=false;try{done=localStorage.getItem('mjhint1')==='1';}catch(e){}if(done||HHT){return;}var h=$('hphint');if(!h){return;}HHT=setTimeout(function(){h.style.display='block';HHT=setTimeout(hintHide,14000);},3500);}
function sortHdr(){return '<span class="zl vt">Your hand</span>';}
function swSync(){var a=$('sortsw'),b=$('locksw');if(a){a.classList.toggle('on',!!(S&&S.opts.autosort));}if(b){b.classList.toggle('on',!!(S&&S.opts.autolock));b.classList.toggle('dis',!!(S&&S.strict));b.title=(S&&S.strict)?'Not available while the hints are hidden':'Auto lock: finished sets of the hand you are going for move here by themselves';}}
var THK={t0:0,ms:3000,on:false,iv:null};
function thkHtml(){if(!S||!S.think){return '';}return '<span class="thkdot" title="The game is still working out your tiles. Double-check before you throw a tile."></span>';}
var LM={hand:-1,first:false,pt:false,t0:0,fl:0,bl:0,sa:0,sw:false,dn:0,key:''};
function lmBuild(){var b=$('lmeter');if(b&&!b.firstChild){var h='',i;for(i=0;i<18;i++){h+='<i></i>';}b.innerHTML=h;}}
function lmClimb(el,ms){var p=Math.min(.94,el/Math.max(ms,800));return Math.max(1,Math.min(17,Math.round(p*18)));}
var LIGHT=false,LMT=0;
function lmTick(){var box=$('lbox');if(!box||!S){return;}
 var now=Date.now();if(LIGHT&&now-LMT<230){return;}LMT=now;
 var on=!!((S.phase==='play'||S.phase==='over')&&S.opts&&S.opts.hint&&!(S.online&&S.online.role==='guest'));
 document.body.classList.toggle('lmon',on);if(!on){return;}
 lmBuild();var th=!!S.think,hands=!!S.hands,lit=0,top=0,lab='FINDING HANDS',sw=-1,q;
 if(S.hand_no!==LM.hand){LM={hand:S.hand_no,first:false,pt:false,t0:0,fl:0,bl:0,sa:0,sw:false,dn:0,key:LM.key};}
 if(!LM.first){
  if(LM.fl||(hands&&!th)){if(!LM.fl){LM.fl=now;}q=now-LM.fl;
   if(LM.sw){if(q<3000){top=(Math.floor(q/500)%2===0)?1:0;lab='DONE';}else{LM.first=true;LM.fl=0;LM.sw=false;LM.sa=0;LM.t0=0;}}
   else if(q<2600){top=(Math.floor(q/325)%2===0)?1:0;}else{LM.first=true;LM.fl=0;}}
  else{if(!LM.t0){LM.t0=now;}lit=lmClimb(now-LM.t0,S.thinkms||12000);}
 }
 if(LM.first){lab='CHECKING LOCKS';
  if(LM.dn){q=now-LM.dn;if(q<3000){top=(Math.floor(q/500)%2===0)?1:0;lab='DONE';}else{LM.dn=0;LM.sw=false;LM.sa=0;LM.pt=false;LM.t0=now;}}
  else if(th){if(!LM.pt){LM.t0=now;}lit=lmClimb(now-LM.t0,S.thinkms||3000);LM.bl=0;}
  else{if(LM.pt){if(LM.sw){LM.dn=now;}else{LM.bl=now;}}if(!LM.dn&&LM.bl&&now-LM.bl<700){top=1;}if(LM.dn){top=1;lab='DONE';}}
 }
 LM.pt=th;
 if(lab!=='DONE'&&lit>=17&&!top){if(!LM.sa){LM.sa=now;}if(now-LM.sa>2000){LM.sw=true;}}else if(lab!=='DONE'){LM.sa=0;}
 if(lab!=='DONE'&&LM.sw&&(th||!LM.first)&&!(LM.fl)){lab='THINKING';var pp=Math.floor(now/(LIGHT?220:70))%34;sw=pp<18?pp:34-pp;}
 var key=lab+'|'+(sw>=0?'s'+sw:lit+'|'+top);if(key===LM.key){return;}LM.key=key;
 var l=$('llab');if(l&&l.textContent!==lab){l.textContent=lab;}
 var seg=$('lmeter').children,i;
 for(i=0;i<18;i++){var s=seg[i],c='';
  if(sw>=0){c=(i===sw)?'#ff2a1a':(Math.abs(i-sw)===1?'#7a1710':'');s.style.background=c;s.style.boxShadow=(i===sw)?'0 0 8px #ff2a1a':'none';continue;}
  if(i<17){if(i<lit){c='hsl('+Math.round(i*58/16)+',92%,50%)';}}
  else if(top){c='#37ff6b';}
  s.style.background=c;s.style.boxShadow=(i===17&&top)?'0 0 8px #37ff6b':(c?'0 0 4px '+c:'none');}
}
setInterval(function(){try{lmTick();}catch(e){}},70);
var AS={h:-1,done:{}};
function autoSwap(){try{if(!S||!S.auto||S.phase!=='play'||S.think||!S.hands){return;}
 if(S.hand_no!==AS.h){AS={h:S.hand_no,done:{}};}
 var w=document.querySelector('.mywarn');if(!w){return;}
 var b=w.querySelector('.swapbtn'),n;
 if(b){n=b.getAttribute('data-n');if(AS.done[n]){return;}AS.done[n]=1;swapHand(b);return;}
 var p=document.querySelector('.pickbtn:not(.on)');if(p){n=p.getAttribute('data-n');if(AS.done[n]){return;}AS.done[n]=1;pickHand(p);}
}catch(e){}}
setInterval(autoSwap,500);
function thkTick(){var f=$('thkf');if(!f){return;}var p=Math.min(.94,(Date.now()-THK.t0)/Math.max(THK.ms,800));f.style.width=Math.max(5,Math.round(100*(1-p)))+'%';f.style.background='hsl('+Math.round(125*p)+',85%,48%)';var t2=$('thk2');if(t2){t2.classList.toggle('fl',p>=.9);}}
function thkSet(on,ms){document.body.classList.toggle('thinking',!!on);var t2=$('thk2');if(t2){if(on){if(!t2.firstChild){t2.innerHTML='<i id="thkf"></i><b>Sorting locks</b>';}t2.style.display='block';}else{t2.style.display='none';t2.innerHTML='';}}if(on){THK.ms=ms||3000;if(!THK.on){THK.on=true;THK.t0=Date.now();THK.iv=setInterval(thkTick,100);thkTick();}}else if(THK.on){THK.on=false;clearInterval(THK.iv);}}
function hfInfo(b){var h=b.closest('.hfh'),on=h.classList.contains('showinfo'),a=document.querySelectorAll('.hfh.showinfo');for(var i=0;i<a.length;i++){a[i].classList.remove('showinfo');a[i].removeAttribute('data-pin');}if(!on){h.classList.add('showinfo');h.setAttribute('data-pin','1');}}
function hfHov(b,v){if(document.body.classList.contains('phone')){return;}var h=b.closest('.hfh');if(v){h.classList.add('showinfo');}else if(!h.getAttribute('data-pin')){h.classList.remove('showinfo');}}
function sortToggle(){if(!S){return;}setOpt('autosort',S.opts.autosort?0:1);}
function aidsToggle(){var on=S.online,host=!!(on&&on.role==='host');if(on&&on.locked&&!host){return;}var v=host?(on.locked?1:0):(S.opts.hint?0:1);if(host&&window.py_net){py_net('aids',v);}setOpt('hint',v);setOpt('autosort',v);if(!S.strict&&!S.online){setOpt('autolock',v);}if(v&&S.opts.autosort){sortRack();renderRack();saveLayout();}renderAll();}
function alkToggle(){if(!S||S.strict){return;}setOpt('autolock',S.opts.autolock?0:1);}
function unlockGrp(gone){ /* an auto-locked set lost a tile (thrown by Autoplay): the rest of that set goes back to Your Hand so it can lock again whole */
 var gid=L.grp[gone.id];if(!gid){return;}
 for(var k=L.tray.length-1;k>=0;k--){var o=L.tray[k];if(L.grp[o.id]===gid&&L.autoIds.indexOf(o.id)>=0){L.tray.splice(k,1);L.rack.push(o);L.autoIds=L.autoIds.filter(function(i){return i!==o.id;});}}
}
function autoLock(){
 if(!S||S.phase!=='play'||!S.opts.autolock||S.strict||!S.plan||!S.plan.g||!S.plan.g.length){return false;}
 var P=S.plan;
 if(L.want!==null){if(L.want===''?P.tgt:(!P.tgt||P.name!==L.want)){return false;}L.want=null;}
 var gc={};L.tray.forEach(function(o){if(L.autoIds.indexOf(o.id)>=0){gc[L.grp[o.id]]=(gc[L.grp[o.id]]||0)+1;}});
 for(var kk=L.tray.length-1;kk>=0;kk--){var ot=L.tray[kk];if(L.autoIds.indexOf(ot.id)>=0&&gc[L.grp[ot.id]]<2){L.tray.splice(kk,1);L.rack.push(ot);L.autoIds=L.autoIds.filter(function(i){return i!==ot.id;});}}
 var inR={},inT={};L.rack.forEach(function(o){inR[o.id]=o;});L.tray.forEach(function(o){inT[o.id]=1;});
 L.autoIds=L.autoIds.filter(function(id){if(inR[id]){L.noauto[inR[id].c]=1;return false;}return !!inT[id];});

 var moved=false;
 /* an auto-locked PAIR that the hand being steered towards no longer asks for goes back to Your Hand (a hand needing one pair never ends up with several locked) */
 var pp=[];P.g.forEach(function(g){if(g.length===2){pp.push(g.slice().sort().join('|'));}});
 var byg={};L.tray.forEach(function(o){if(L.autoIds.indexOf(o.id)>=0){(byg[L.grp[o.id]]=byg[L.grp[o.id]]||[]).push(o);}});
 for(var gk in byg){var gl=byg[gk];if(gl.length===2){var key=gl.map(function(o){return o.c;}).sort().join('|');var ix=pp.indexOf(key);if(ix>=0){pp.splice(ix,1);}else{gl.forEach(function(o){var q=L.tray.indexOf(o);if(q>=0){L.tray.splice(q,1);}L.rack.push(o);L.autoIds=L.autoIds.filter(function(i){return i!==o.id;});});moved=true;}}}
 var cnt={};L.rack.forEach(function(o){cnt[o.c]=(cnt[o.c]||0)+1;});
 P.g.forEach(function(g){
  if(g.some(function(c){return L.noauto[c];})){return;}
  var need={};g.forEach(function(c){need[c]=(need[c]||0)+1;});
  for(var k in need){if((cnt[k]||0)<need[k]){return;}}
  var gid=L.gn++;
  g.forEach(function(c){cnt[c]--;var i=-1;for(var j=L.rack.length-1;j>=0;j--){if(L.rack[j].c===c){i=j;break;}}
   if(i>=0){var o=L.rack.splice(i,1)[0];if(o.id===L.drawnId){L.drawnId=0;}L.tray.push(o);L.autoIds.push(o.id);L.grp[o.id]=gid;moved=true;}});
 });
 if(moved){saveLayout();}
 return moved;
}
function renderRack(){
 if(S&&S.opts.autosort&&L.tray&&L.tray.length){sortTray();}
 $('rack').innerHTML=sortHdr()+rackHtml();$('tray').innerHTML=trayHtml();swSync();
 $('msets').innerHTML='';swMark();
}
function sw(on,fn,t,sub){return '<button class="lpb lpsw'+(on?' on':'')+'" onclick="'+fn+'">'+t+(sub?'<small>'+sub+'</small>':'')+'<span class="sw"><i></i></span></button>';}
var QCONF=0;
function renderCtl(){
 var a=$('lpaids'),g=$('lpgame'),q=$('lpquit');if(!a||!g||!S){return;}
 a.innerHTML=sw(S.opts.hint,'aidsToggle()','Hints','One switch for every hint: discard outline, remaining-tile boxes, need/have markings'+(S.online?'':', Auto lock'))+(S.online&&S.online.locked&&S.online.role!=='host'?'<div style="font-size:11px;color:#ffd54a;margin:2px 0 4px">The host has turned the hints off for everyone.</div>':'');
 var ma=$('miniaids');if(ma){ma.className=S.opts.hint?'sbtn on':'sbtn';}
 LIGHT=!!S.opts.light;document.body.classList.toggle('lite',LIGHT);
 if(S.theme&&document.documentElement.getAttribute('data-theme')!==S.theme){document.documentElement.setAttribute('data-theme',S.theme);}
 var ml=$('mlearn');if(ml){ml.style.display=S.online?'none':'';}
 if(S.phase==='play'){hintShow();}
 var ub=$('undobtn');if(ub){ub.className=S.undo?'on':'';}
 g.innerHTML='<div class="lph">Player settings</div><div class="segl">Computer players</div>'+segs('skill',SKILLS,S.opts.skill)+'<div class="segl">Speed of play</div>'+segs('pace',PACES,S.opts.pace)+
  '<div class="segl">Draw animation</div>'+segs('anim',[[1,'On'],[0,'Off']],S.opts.anim)+'<div class="segl">Undo discard <span style="text-transform:none;letter-spacing:0;color:#8fae98">(a short pause after each throw so you can take it back)</span></div>'+segs('undo',[[0,'Off'],[1,'On']],S.opts.undo)+'<div class="segl">Goulash after a drawn hand <span style="text-transform:none;letter-spacing:0;color:#8fae98">(offer to swap tiles three times instead of a normal deal)</span></div>'+segs('goulash',[[1,'Offer it'],[0,'Never']],S.opts.goulash)+'<div class="segl">Chows in a goulash <span style="text-transform:none;letter-spacing:0;color:#8fae98">(some groups do not allow chows in a goulash; the rule applies to everyone, computer players too)</span></div>'+segs('gchow',[[1,'Allowed'],[0,'Not allowed']],S.opts.gchow)+
  '<div style="font-size:11px;color:#9fb3a5;margin-bottom:2px">A new level applies from the next hand.</div>'+
  '<div class="lph">Game</div>'+((S.online&&S.online.role==='host')?sw(S.online.aids,'chatAids()','Hints for everyone','Host only: switch the hints on or off for every player'):'')+((S.online&&S.online.role==='host')?sw(S.online.demo,'demoToggle()',S.online.demo?'Demo mode on':'Demo mode off','Host only: the computer plays every seat so everyone can watch a whole game'):'')+((S.phase==='play'&&!(S.online&&S.online.role==='guest'))?'<button class="lpb" onclick="QCONF=3;renderCtl()">Redeal<small>Throw this hand in and deal fresh tiles to everyone</small></button>':'')+'<button class="lpb" onclick="menuClose();repReport()">Save a problem report<small>A small text file to email if something goes wrong</small></button><button class="lpb" onclick="menuClose();toggleDsc()">'+(DSC?'Hide discards':'Discards')+'<span class="kb">Space</span><small>Every thrown tile (or hold the Space bar)</small></button>'+
  sw(SND,'sndToggle()','Sounds','A soft click when it is your turn or a tile is offered to you')+sw(S.opts.automj,"setOpt('automj',S.opts.automj?0:1)",'Auto Mah Jong','On: the game calls Mah Jong for you the moment your hand is complete. Off: you press the red button')+sw(S.opts.light,'setLite()','Light mode','For a slow computer: plainer screen, quicker suggestions. Switches off when the game closes')+'<button class="lpb" onclick="menuClose();openUpd()">Updates<small>Check for game updates, or go back to an earlier version</small></button>'+((S.online)?'':'<button class="lpb" onclick="QCONF=4;renderCtl()">Reset names<small>Clear every saved name and record (for handing the game on)</small></button>')+'<button class="lpb" onclick="menuClose();openLog()">Error log<small>See what the game has been doing, and save a copy to send to Chris</small></button>'+'<div class="verline">Version '+(S.ver?ulabel(S.ver):'')+' &middot; &copy; 2026 Chris B</div>';
 if(QCONF===1){q.innerHTML='<div class="qbox"><b>Quit the game?</b><div class="seg"><button class="qy" onclick="$(\'tbq\').click()">Yes, quit</button><button onclick="QCONF=0;renderCtl()">No, keep playing</button></div></div>';}
 else if(QCONF===3){q.innerHTML='<div class="qbox"><b>Redeal?</b><small>This hand is thrown in. The dealer stays the same and nothing is recorded.'+((S.online&&S.online.role==='host')?' Everyone at the table gets the new hand.':'')+'</small><div class="seg"><button class="qy" onclick="menuClose();if(window.py_newhand){py_newhand();}">Yes, redeal</button><button onclick="QCONF=0;renderCtl()">No, keep playing</button></div></div>';}
 else if(QCONF===4){q.innerHTML='<div class="qbox"><b>Reset all names?</b><small>This ends the current game and clears every saved name with their records, lesson progress, colours and session wins. The game goes back to the first-time welcome screen. Your game settings stay.</small><div class="seg"><button class="qy" onclick="menuClose();if(window.py_resetnames){py_resetnames();}">Yes, reset</button><button onclick="QCONF=0;renderCtl()">No, keep everything</button></div></div>';}
 else if(QCONF===2){q.innerHTML='<div class="qbox rs"><b>Restart the program?</b><small>Closes the game and opens it again from the start. Your records are saved.</small><div class="seg"><button class="qr" onclick="menuClose();if(window.py_restart){py_restart();}">Yes, restart</button><button onclick="QCONF=0;renderCtl()">No, keep playing</button></div></div>';}
 else{q.innerHTML='<div class="seg qrow"><button class="qb" onclick="QCONF=1;renderCtl()">&#9211; Quit</button><button class="rb" onclick="QCONF=2;renderCtl()">&#8635; Restart</button></div>';}
}
function menuOpen(){var m=$('lp');if(!m){return;}var vv=$('lpver');if(vv&&S&&S.ver){vv.textContent='Mah Jong Trainer version '+S.ver;}m.style.display='block';var b=$('menubtn');if(b){b.classList.add('on');}QCONF=0;if(S){renderCtl();}}
function menuClose(){var m=$('lp');if(m){m.style.display='none';}var b=$('menubtn');if(b){b.classList.remove('on');}QCONF=0;}
function menuToggle(){var m=$('lp');if(m&&m.style.display==='block'){menuClose();}else{menuOpen();}}
var DSC=false,SPACE=false,DSCH=false,DHT=null;try{DSC=localStorage.getItem('mjdsc')==='1';}catch(e){}
function srt(l){return (l||[]).slice().sort(function(a,b){return (ORD[a[0]]-ORD[b[0]])||((a[1]?1:0)-(b[1]?1:0));});}
function renderDsc(){
 var d=$('dsc');if(!d){return;}
 var on=(DSC||SPACE||DSCH)&&S&&S.phase!=='idle';var db=$('mdisc');if(db){db.classList.toggle('on',DSC);}
 if(!on){d.className='';d.innerHTML='';return;}
 var h='<div class="dh">ALL DISCARDS &middot; faded tiles were picked up by a player</div>';
 var order=[0,1,2,3];
 order.forEach(function(p){
  var l=srt(S.disc[p]);
  h+='<div class="dr"><div class="dn">'+esc(p===0?(S.me||'You'):S.names[p])+' ('+l.length+')</div><div class="dl">'+
   (l.length?l.map(function(x){return tl(x[0],0,x[1]?'gone':'');}).join(''):'<span style="color:#9fb3a5;font-size:12px;padding-top:6px">nothing yet</span>')+'</div></div>';});
 d.className='on';d.innerHTML=h;
}
function dh(d){var s=esc(d).replace(/\bGRW\b|\bBLUE\b|\bGREEN\b|\bRED\b|\bG{1,3}(?:\/G{1,3})?\b|\bR{1,3}(?:\/R{1,3})?\b/g,function(t){if(t==='GRW'){return '<span style="color:#3fc46f;font-weight:700">G</span><span style="color:#ff6a5c;font-weight:700">R</span>W';}if(t.charAt(0)==='R'){return '<span style="color:#ff6a5c;font-weight:700">'+t+'</span>';}if(t==='BLUE'){return '<span style="color:#6aa8ff;font-weight:700">'+t+'</span>';}return '<span style="color:#3fc46f;font-weight:700">'+t+'</span>';});
 if(/any suit/i.test(d)&&!/Honours/.test(d)){s+=' <span style="font-size:11px;color:#9fb3a5;font-style:italic">(any suit = Bamboo, Characters or Circles only; Winds and Dragons are not a suit)</span>';}return s;}
function setLite(){setOpt('light',S.opts.light?0:1);LIGHT=!!S.opts.light;document.body.classList.toggle('lite',LIGHT);renderCtl();}
function openLog(){if(!window.py_logtext){return;}var o=$('logbox');if(!o){o=document.createElement('div');o.id='logbox';document.body.appendChild(o);}
 o.innerHTML='<div class="lgin"><div class="lgh"><b>Error log</b> <span id="lgmsg"></span><span class="lgb"><button class="tbtn" onclick="exportLog()">Export (save a copy)</button> <button class="tbtn" onclick="$(\'logbox\').style.display=\'none\'">Close</button></span></div><pre id="lgtxt">Loading...</pre></div>';o.style.display='flex';
 py_logtext().then(function(t){var p=$('lgtxt');if(p){p.textContent=t;}});}
function exportLog(){if(!window.py_logexport){return;}var m=$('lgmsg');if(m){m.textContent='Choose where to save...';}py_logexport().then(function(r){var m2=$('lgmsg');if(m2){m2.textContent=r||'';}});}
function repReport(){if(!window.py_report)return;py_report().then(function(r){alert(r&&!/^Could/.test(r)?'Saved. Please email this file to Chris:\n'+r:r);});}
function toggleDsc(){DSC=!DSC;if(!DSC){DSCH=false;}try{localStorage.setItem('mjdsc',DSC?'1':'0');}catch(e){}renderDsc();renderCtl();}
function showMine(){toggleDsc();}
function segs(key,opts,cur){return '<div class="seg">'+opts.map(function(o){return '<button class="'+(String(o[0])===String(cur)?'on':'')+'" onclick="setOpt(\''+key+'\',\''+o[0]+'\')">'+o[1]+'</button>';}).join('')+'</div>';}
var SKILLS=[['Beginner','Beginner'],['Average','Average'],['Hard','Hard']], PACES=[['0','Turbo'],['1','Fast'],['2','Normal'],['3','Relaxed'],['4','Slow']];
function renderSet(){var e=$('setp');if(e){e.className='';e.innerHTML='';}}
function toggleSet(){SETOPEN=!SETOPEN;if(S){renderSet();}}
function setOpt(k,v){S.opts[k]=(k==='pace'||k==='autosort'||k==='hint'||k==='autolock'||k==='anim'||k==='oneclick'||k==='light'||k==='undo'||k==='goulash')?Number(v):v;if(k==='autolock'&&!Number(v)){L.autoIds=[];L.noauto={};L.grp={};}if(window.py_setting){py_setting(k,v);}
 if(k==='autosort'&&Number(v)){sortRack();saveLayout();} renderAll();}
function swapHand(b){var n=b.getAttribute('data-n'),all=document.querySelectorAll('.pickbtn');for(var i=0;i<all.length;i++){if(all[i].getAttribute('data-n')===n){if(!all[i].classList.contains('on')){pickHand(all[i]);}return;}}}
function pickHand(b){
 var was=b.classList.contains('on'),n=b.getAttribute('data-n');
 if(S&&S.opts.autolock&&!S.strict){L.autoIds=[];L.noauto={};L.want=was?'':n;var tt=L.tray.splice(0);tt.forEach(function(o){L.rack.push(o);});if(S.opts.autosort){sortRack();}renderRack();saveLayout();}
 var all=document.querySelectorAll('.pickbtn');
 for(var i=0;i<all.length;i++){all[i].classList.remove('on');all[i].innerHTML='Play this hand';}
 if(!was){b.classList.add('on');b.innerHTML='&#10003; My hand <span style="font-weight:400">(clear)</span>';}
 if(window.py_target){py_target(was?'':n);}
 if(!was){PJLOCK=true;PJN=n;pjSoon();}
}
function playHand(n){
 if(S&&S.opts.autolock&&!S.strict){L.autoIds=[];L.noauto={};L.want=n;var tt=L.tray.splice(0);tt.forEach(function(o){L.rack.push(o);});if(S.opts.autosort){sortRack();}renderRack();saveLayout();}
 if(window.py_target){py_target(n);}
 PJLOCK=true;PJN=n;pjSoon();
}
function renderSlow(){var e=$('slowb');if(!e){return;}
 if(S&&S.slow&&!S.opts.light){if(!e.innerHTML){e.innerHTML='This computer looks slow. Turn on <b>Light mode</b>? The screen is plainer, suggestions come quicker (a little less precise) and the meter moves less. It switches itself off when you close the game. <button class="tbtn" onclick="setLite()">Turn on Light mode</button> <button class="tbtn" onclick="if(window.py_slowno){py_slowno();}">Not now</button>';}e.className='on';}
 else{e.className='';e.innerHTML='';}}
var NHC=false;
function nhAsk(v){NHC=v;renderPlaying();}
function fitPlaying(){var el=$('playing'),pb=el&&el.querySelector('.pboxes');if(!pb){return;}var ph=Math.round(TH()*.8),n=0;el.style.setProperty('--ph',ph+'px');while(pb.scrollWidth>pb.clientWidth+1&&ph>30&&n++<40){ph-=2;el.style.setProperty('--ph',ph+'px');}}
function renderPlaying(){renderSlow();
 var el=$('playing');if(!el){return;}
 var inplay=!!(S&&S.phase==='play'),guest=!!(S&&S.online&&S.online.role==='guest'),aids=!!(S&&S.opts&&S.opts.hint),onl=!!(S&&S.online);
 var mx=$('mext');if(mx){mx.classList.toggle('hk',aids&&inplay);}
 if(!inplay){NHC=false;}
 var p=inplay?(S.playing||null):null;
 var k=(inplay?1:0)+'|'+(p?p.n:'none')+'|'+(aids?1:0);
 if(el.getAttribute('data-k')!==k){el.setAttribute('data-k',k);
  var find='<a class="fhflash" onclick="hfOpen(\'\');hfToggle(true)">Find a hand</a>';
  el.innerHTML='';
  var fb=$('fhbox');if(fb){fb.innerHTML='';fb.className='';}
 }
 if(S&&S.auto&&aids&&inplay&&S.playing&&APJ!==S.hand_no){APJ=S.hand_no;PJLOCK=true;PJN=S.playing.n;setTimeout(playJump,150);}
 var rb=$('mredeal');if(rb){rb.style.display=(inplay&&!guest)?'flex':'none';}
 var ab=$('mauto');if(ab){ab.style.display=(inplay||(S&&S.phase==='over'))&&!onl?'flex':'none';ab.classList.toggle('on',!!(S&&S.auto));}
 var rq=$('rdq');if(rq){var rk=NHC&&inplay?'1':'0';if(rq.getAttribute('data-k')!==rk){rq.setAttribute('data-k',rk);rq.className=NHC&&inplay?'on':'';rq.innerHTML=NHC&&inplay?'<b>Redeal?</b><small>Throw this hand in and deal fresh tiles to everyone.</small><span><button class="qy" onclick="nhAsk(false);if(window.py_newhand){py_newhand();}">Yes</button><button onclick="nhAsk(false)">No</button></span>':'';}}
 el.className='';
 fitPlaying();
}
function syncPick(){
 var n=S&&S.playing?S.playing.n:'',all=document.querySelectorAll('#catalog .pickbtn,#hfp .pickbtn');
 for(var i=0;i<all.length;i++){var on=all[i].getAttribute('data-n')===n&&n!=='';all[i].classList.toggle('on',on);var hc=all[i].closest&&all[i].closest('.hand.cat');if(hc){hc.classList.toggle('mine',on);}all[i].innerHTML=on?'&#10003; My hand <span style="font-weight:400">(clear)</span>':'Play this hand';}
}
var CATOK=false;
function ensureCatalog(){
 if(CATOK||!S||S.opts.hint||!window.py_catalog){if(S&&!S.opts.hint){syncPick();}return;}
 CATOK=true;py_catalog().then(function(h){$('catalog').innerHTML=h;syncPick();});
}
function catJump(id){var n=0;function go(){var g=$('cat_'+id);if(!g)return;var j=document.querySelector('.catjump'),gm=$('game'),off=(gm?gm.getBoundingClientRect().bottom:0)+(j?j.offsetHeight:0)+2;var d=g.getBoundingClientRect().top-off;if(Math.abs(d)>1)window.scrollBy(0,d);if(++n<5)setTimeout(go,90);}go();}
var PJLOCK=false,PJN='';
function pjCard(){var n=PJN||(S&&S.playing?S.playing.n:'');if(!n){return null;}var bs=document.querySelectorAll('.pickbtn[data-n]');for(var i=0;i<bs.length;i++){var b=bs[i];if(b.getAttribute('data-n')!==n||b.closest('#hfp')||!b.offsetParent){continue;}return b.closest('.hand')||b.parentElement;}return null;}
function pjX(){var e=document.getElementById('phpos');return (e&&e.offsetParent&&!document.body.classList.contains('phone'))?Math.round(e.getBoundingClientRect().height)+4:0;}
function pjOff(){var j=document.querySelector('.catjump'),gm=$('game'),jh=(j&&j.offsetParent)?j.offsetHeight:0;return (gm?gm.getBoundingClientRect().bottom:0)+jh+4+pjX();}
function pjRelease(){PJLOCK=false;}
function pjSoon(){var c=pjCard();if(c){window.scrollBy(0,c.getBoundingClientRect().top-pjOff());}}
(function(){var rel=function(){PJLOCK=false;};
 window.addEventListener('wheel',function(e){if(!e.target.closest||!e.target.closest('#hfp,#lp,#thlist,#chat')){rel();}},{passive:true});
 window.addEventListener('touchmove',rel,{passive:true});
 window.addEventListener('keydown',function(e){if(/^(ArrowUp|ArrowDown|PageUp|PageDown|Home|End)$/.test(e.key)){rel();}});
 window.addEventListener('mousedown',function(e){if(e.clientX>=document.documentElement.clientWidth||(e.target.closest&&e.target.closest('#mup,#mdn,.catjump'))){rel();}});
 setInterval(function(){if(S&&S.playing&&PJN&&S.playing.n===PJN){PJN='';}if(!PJLOCK||!S||S.phase!=='play'||!(S.playing||PJN)){return;}var c=pjCard();if(!c){return;}var d=c.getBoundingClientRect().top-pjOff();if(Math.abs(d)>3){window.scrollBy(0,d);}},350);})();
function playJump(){var n=PJN||(S&&S.playing?S.playing.n:'');if(!n){return;}PJLOCK=true;
 var bs=document.querySelectorAll('.pickbtn[data-n]'),card=null,i;
 for(i=0;i<bs.length;i++){var b=bs[i];if(b.getAttribute('data-n')!==n||b.closest('#hfp')||!b.offsetParent){continue;}card=b.closest('.hand')||b.parentElement;break;}
 if(!card){hfOpen('');hfToggle(true);return;}
 var k=0;(function go(){var j=document.querySelector('.catjump'),gm=$('game'),jh=(j&&j.offsetParent)?j.offsetHeight:0,off=(gm?gm.getBoundingClientRect().bottom:0)+jh+4+pjX(),d=card.getBoundingClientRect().top-off;if(Math.abs(d)>1){window.scrollBy(0,d);}if(++k<5){setTimeout(go,90);}})();}
function setGH(){var gm=$('game');if(gm){document.documentElement.style.setProperty('--gh',gm.offsetHeight+'px');var fe=$('felt');if(fe){var fr=fe.getBoundingClientRect(),gr=gm.getBoundingClientRect();document.documentElement.style.setProperty('--ft',Math.round(fr.top)+'px');document.documentElement.style.setProperty('--fh',Math.round(fr.height)+'px');}document.documentElement.style.setProperty('--gt',Math.max(0,Math.round(gm.getBoundingClientRect().top+window.scrollY))+'px');var lt=$('ltools');if(lt&&fe){var fl2=fe.getBoundingClientRect();lt.style.left=Math.max(4,Math.round(fl2.left-8-56))+'px';}var rt=$('rtools');if(rt&&fe){var fr2=fe.getBoundingClientRect(),cw=document.documentElement.clientWidth;rt.style.right=Math.max(4,Math.round(cw-(fr2.right+8+56)))+'px';}}}
window.addEventListener('resize',setGH);var SGT=0;window.addEventListener('scroll',function(){if(!SGT){SGT=requestAnimationFrame(function(){SGT=0;setGH();});}},{passive:true});setInterval(function(){setGH();fitTiles();},700);
var HFOK=false;
var HFH=null;function hfHover(){clearTimeout(HFH);HFH=setTimeout(function(){if(!document.body.classList.contains('hfopen')){hfToggle(true);}},180);}
function hfHoverOut(){clearTimeout(HFH);}
function hfToggle(on){
 var open=on===undefined?!document.body.classList.contains('hfopen'):on;
 if(open){document.body.classList.remove('tbshow');}
 document.body.classList.toggle('hfopen',open);
 if(open&&!HFOK&&window.py_handfinder){HFOK=true;py_handfinder().then(function(h){$('hfp').innerHTML=h;syncPick();hfGlow();});}
 if(open){HFIN=false;syncPick();hfGlow();hfScale();setTimeout(hfFit,260);}
}
function hfClose(){hfToggle(false);}
function hfScale(){var p=$('hfp');if(p){var z=Math.max(.55,Math.min(2.4,(p.clientWidth-28)/480));p.style.setProperty('--mz',z.toFixed(2));p.style.setProperty('--tz',(1+(z-1)*0.45).toFixed(2));}}
function hfFit(){
 hfScale();
 var rows=document.querySelectorAll('#hfp .hfh .finrow'),vis=[],i,z=3;
 for(i=0;i<rows.length;i++){var r=rows[i];if(!r.offsetParent){continue;}r.style.zoom=1;r.style.flexWrap='nowrap';r.style.width='max-content';var w=r.offsetWidth,av=r.parentElement.clientWidth-6;r.style.width='';vis.push(r);if(w>0){z=Math.min(z,av/w);}}
 var wrap=z<1;
 for(i=0;i<vis.length;i++){vis[i].style.zoom=wrap?1:z;vis[i].style.flexWrap=wrap?'wrap':'nowrap';}
}
function hfOpen(id){
 var m=$('hfmain');if(!m){return;}
 var ds=document.querySelectorAll('.hfd');for(var i=0;i<ds.length;i++){ds[i].style.display='none';}
 m.style.display=id?'none':'';if(id){var d=$('hfd_'+id);if(d){d.style.display='';}}
 var p=$('hfp');if(p){p.scrollTop=0;}
 setTimeout(hfFit,30);
}
var HFIN=false,HFT=null;
document.addEventListener('mousemove',function(e){
 if(!document.body.classList.contains('hfopen')){return;}
 if(e.target&&e.target.closest&&e.target.closest('#hfp')){HFIN=true;clearTimeout(HFT);HFT=null;}
 else if(HFIN&&!e.buttons&&!HFT){HFT=setTimeout(function(){HFT=null;if(document.body.classList.contains('hfopen')){hfClose();}},350);}
});
function hfPlay(b){playHand(b.getAttribute('data-n'));hfClose();}
function hfGlow(){
 var g=(S&&S.opts.hint&&S.famglow)?S.famglow:[],cs=document.querySelectorAll('.hfc');
 for(var i=0;i<cs.length;i++){cs[i].classList.toggle('glow',g.indexOf(cs[i].getAttribute('data-f'))>=0);}
}
document.addEventListener('keydown',function(e){if(e.key==='Escape'&&document.body.classList.contains('hfopen')){hfClose();}});
function togglePause(){if(window.py_pause){py_pause(!S.paused);}}
var KSKIP='';function kongKey(){return (S&&S.kongs?S.kongs.join(','):'')+'|'+(S&&S.turnNo!=null?S.turnNo:'');}
function kongSkip(){return KSKIP!==''&&KSKIP===kongKey();}
function kongNo(){KSKIP=kongKey();renderClaim();}
function kong(c){if(S.canDiscard&&window.py_kong){S.canDiscard=false;S.kongs=[];renderClaim();py_kong(c);}}
function tilesOf(list,hl){return list.map(function(c){return tl(c,0,hl&&c===hl?'hl':'');}).join('');}
var STARTSTEP=(function(){try{var v=sessionStorage.getItem('mjstep');return v==='choose'||v==='ready'?v:'login';}catch(e){return 'login';}})();function stepSave(v){try{if(v){sessionStorage.setItem('mjstep',v);}else{sessionStorage.removeItem('mjstep');}}catch(e){}}
var WHO={cur:'',list:[]};
function verRow(){return S.ver?'<div style="margin-top:10px;color:#7f9a88;font-size:12px">Version '+esc(S.ver)+'</div>':'';}
function whoRow(){return '<div class="who" style="margin-top:12px;color:#cfe3d4;font-size:14px"><b>'+esc(S.me||'You')+'</b> <span style="color:#7f9a88">&middot;</span> <a style="color:#9fd3a8;cursor:pointer;text-decoration:underline;font-size:12px" onclick="whoOpen()">Switch player</a> <span style="color:#7f9a88">&middot;</span> <a style="color:#9fd3a8;cursor:pointer;text-decoration:underline;font-size:12px" onclick="avChange()">Change avatar</a></div>';}
function pav(n){var h=0;for(var i=0;i<n.length;i++){h=(h*31+n.charCodeAt(i))%360;}return '<span class="pav" style="background:hsl('+h+',45%,38%)">'+esc(n.charAt(0).toUpperCase())+'</span>';}
function whoAddOpen(){var b=$('wadd');if(!b)return;b.innerHTML='<input id="whoin" maxlength="16" placeholder="Type a name" onkeydown="if(event.key===\'Enter\'){whoAdd();}"><button class="pgo" onclick="whoAdd()">Add</button>';b.className='ptile adding';$('whoin').focus();}
function whoOpen(){if(window.py_players){py_players().then(function(r){WHO=r||WHO;STARTSTEP='who';renderOv();});}else{STARTSTEP='who';renderOv();}}
var WHOADOPT='';
var AVN='',AVAD=0,AVG=0,AVDONE={};
function whoGo(n,ad){STARTSTEP='choose';stepSave('choose');WHOADOPT='';if(window.py_setplayer){py_setplayer(n,ad?1:0);}else{renderOv();}}
function whoPick(n,ad){if(window.py_avatar&&(WHO.av||{})[n]==null&&!AVDONE[n]){AVN=n;AVAD=ad;STARTSTEP='avatar';renderOv();return;}whoGo(n,ad);}
function avChange(){AVN=S.me||'';AVAD=0;AVDONE[AVN]=0;STARTSTEP='avatar';renderOv();}
function avChoose(k){var n=AVN;AVDONE[n]=1;WHO.av=WHO.av||{};WHO.av[n]=k;STARTSTEP='choose';stepSave('choose');WHOADOPT='';
 if(window.py_setplayer){py_setplayer(n,AVAD?1:0).then(function(){if(window.py_avatar){py_avatar(n,k);}setTimeout(function(){if(window.py_players){py_players().then(function(r){WHO=r||WHO;renderOv();});}else{renderOv();}},150);});}else{renderOv();}}
function avSkip(){var n=AVN;AVDONE[n]=1;whoGo(n,AVAD);}
function avRender(su){var h='<div class="gtitle" style="font-size:34px;letter-spacing:.04em">Choose an avatar</div><div class="gsub">'+esc(AVN)+', pick the face that sits at your seat.</div><div class="avtabs"><button class="avtab'+(AVG?'':' on')+'" onclick="AVG=0;renderOv()">Funny</button><button class="avtab'+(AVG?' on':'')+'" onclick="AVG=1;renderOv()">Stylish</button></div><div class="avgrid">';
 for(var i=0;i<12;i++){var k=AVG*12+i;h+='<button class="avb" aria-label="Avatar '+(k+1)+'" onclick="avChoose('+k+')">'+avface(k,'')+'</button>';}
 su.innerHTML=h+'</div><div style="margin-top:12px"><a style="color:#9fd3a8;cursor:pointer;text-decoration:underline;font-size:13px" onclick="avSkip()">Skip for now</a></div>';}
function whoAdd(){var v=($('whoin').value||'').trim();if(!v){$('whoin').focus();return;}
 if(S.needname&&S.shared&&WHO.list.map(function(x){return x.toLowerCase();}).indexOf(v.toLowerCase())<0){WHOADOPT=v;STARTSTEP='adopt';renderOv();return;}whoPick(v);}
function whoRender(su){var first=!!S.needname;
 if(STARTSTEP==='adopt'){su.innerHTML='<div class="gtitle">Is this your record, '+esc(WHOADOPT)+'?</div><div class="gsub">There is already a record of lessons and practice on this computer from before names were needed. Keep it under your name?</div><div class="bigs" style="flex-direction:column;align-items:stretch;gap:8px;max-width:360px;margin:8px auto"><button class="gbtn" onclick="whoPick(WHOADOPT,1)"><span class="gt">Yes, it is mine</span><small class="gs">Keep my lessons and practice</small></button><button class="gbtn" onclick="whoPick(WHOADOPT,0)"><span class="gt">No, start fresh</span><small class="gs">The old record is left alone</small></button></div>';return;}
 var h='<div class="gtitle">'+(first?'What is your name?':'Who is playing?')+'</div><div class="gsub">'+(first?'Your name is shown at your seat, and your lessons and practice are kept under it.':'Pick your name, or add a new player.')+'</div><div class="ptiles">';
 if(!first){WHO.list.forEach(function(n,i){h+='<button class="ptile'+(n===WHO.cur?' last':'')+'" onclick="whoPick(WHO.list['+i+'])">'+pav(n)+'<span class="pn">'+esc(n)+'</span></button>';});}
 if(first){h+='<div class="ptile adding" id="wadd"><input id="whoin" maxlength="16" placeholder="Type your name" onkeydown="if(event.key===\'Enter\'){whoAdd();}"><button class="pgo" onclick="whoAdd()">Continue</button></div>';}
 else{h+='<button class="ptile addnew" id="wadd" onclick="whoAddOpen()"><span class="pav plus">+</span><span class="pn">New player</span></button>';}
 su.innerHTML=h+'</div>'+(first?'':'<div style="margin-top:14px"><a style="color:#9fd3a8;cursor:pointer;text-decoration:underline;font-size:13px" onclick="STARTSTEP=\'login\';renderOv()">&larr; Back</a></div>');if(first&&$('whoin')){$('whoin').focus();}}
function renderTM(){var b=$('tmb');if(!b){b=document.createElement('div');b.id='tmb';b.style.cssText='position:fixed;bottom:8px;left:50%;transform:translateX(-50%);z-index:30;background:#3b2f0a;border:1px solid #ffd54a;color:#ffe9a6;border-radius:16px;padding:3px 6px 3px 14px;font-size:13px;display:none;align-items:center;gap:8px';
  b.innerHTML='Training mode is on: you pick your hand first <button style="background:#ffd54a;color:#2b1700;border:0;border-radius:10px;padding:3px 10px;cursor:pointer;font-size:12px;font-weight:700" onclick="S.tmode=0;this.parentNode.style.display=\'none\';if(window.py_learn){py_learn(\'mode0\');}">Turn off</button>';document.body.appendChild(b);}
 b.style.display=(S.tmode>=1&&S.phase!=='idle')?'flex':'none';}
function offerHtml(){
 var T=(S&&S.tours)||null;if(!T||!T.name||window.OFFERHID){return '';}
 var rows='',x=function(k,t,sub,go){return '<div class="ofr"><div class="oft"><b>'+t+'</b><small>'+sub+'</small></div><button class="ofg" onclick="'+go+'">Show me</button><button class="ofn" onclick="py_tour(\''+k+'\',\'never\')">Don\'t show again</button></div>';};
 if(!T.n){rows+=x('n','Classic Mah Jong tour','A 2 minute tour of the game screen',"py_tutor_show()");}
 if(!T.s){rows+=x('s','Siamese Mah Jong tour','How the two-player game works',"py_learn('siam_tour')");}
 if(!rows){return '';}
 return '<div class="offer"><div class="oh">New here? Take a quick tour</div>'+rows+'<a class="ol" onclick="window.OFFERHID=1;renderOv()">Maybe later</a></div>';}
function renderOv(){
 renderTM();
 var o=$('ov'),su=$('setup'),vc=$('victory');o.className='';o.innerHTML='';
 if(S.phase!=='idle'){stepSave('');}
 if(S.phase==='idle'){
  su.className='on';document.body.classList.add('starting');
  if(STARTSTEP==='who'&&$('whoin')&&($('whoin').value||document.activeElement===$('whoin'))){return;}   /* don't wipe a name being typed */
  if(S.online&&S.online.role==='guest'){su.innerHTML='<h2>Connected</h2><p>You are at '+esc(S.online.host)+'\'s table. Waiting for the host to deal...</p>'+((S.online.rules||[]).length?'<div style="text-align:left;font-size:13px;color:#cfe8d6;margin-top:8px"><b>Table rules</b><ul style="margin:4px 0 0 18px;padding:0">'+S.online.rules.map(function(x){return '<li>'+esc(x)+'</li>';}).join('')+'</ul></div>':'')+'<div style="margin-top:12px"><a style="color:#9fd3a8;cursor:pointer;text-decoration:underline;font-size:13px" onclick="py_net(\'leave\')">Leave this game</a></div>';return;}
  if(S.needname&&STARTSTEP!=='adopt'&&STARTSTEP!=='avatar'&&STARTSTEP!=='login'){STARTSTEP='who';if(!WHO.list.length&&window.py_players){py_players().then(function(r){WHO=r||WHO;renderOv();});}}
  if(STARTSTEP==='avatar'){avRender(su);}
  else if(STARTSTEP==='who'||STARTSTEP==='adopt'){whoRender(su);}
  else if(STARTSTEP==='login'){su.innerHTML='<div class="gtitle">Welcome</div><div class="gsub">Please log in to start.</div><div class="bigs"><button class="gbtn slim" onclick="whoOpen()"><span class="gt">Log in</span></button></div><div class="gsub" style="font-size:13px;margin-top:10px">Need help using the game? Press <b>?</b> at any time.</div>'+verRow();}
  else if(STARTSTEP==='choose'){su.innerHTML=''+offerHtml()+'<div class="gtitle">Welcome</div><div class="gsub">How would you like to start?</div><div class="bigs"><button class="gbtn" onclick="py_learn(\'tutor\')"><span class="gt">New to Mah Jong?</span><small class="gs">Open the Learn to play hub: lessons, practice and guides</small></button><button class="gbtn" onclick="STARTSTEP=\'ready\';renderOv()"><span class="gt">I know how to play</span><small class="gs">Play now</small></button></div><div class="gsub" style="font-size:13px;margin-top:10px">Need help using the game? Press <b>?</b> at any time.</div>';}
  else{var rb=function(t,s,f){return '<button class="gbtn rd" onclick="'+f+'"><span class="gt">'+t+'</span><small class="gs">'+s+'</small></button>';};
   su.innerHTML='<div class="gtitle rt">Ready to play?</div>'+
   '<div class="gpn cl"><div class="gph"><span class="gem">\u9EBB</span><span class="gpt"><b>Classic Mah Jong</b><i>4 players</i></span></div><div class="bigs col">'+rb('Play against computers','You and three computers','py_next()')+rb('Play online with friends','Up to 4 players',"py_net('open')")+'</div></div>'+
   '<div class="gpn sm"><div class="gph"><span class="gem">\u9EBB</span><span class="gpt"><b>Siamese Mah Jong</b><i>2 players, two hands each</i></span></div><div class="bigs col">'+rb('Play against the computer','Two hands, one computer',"py_learn('siam_play')")+rb('Play online with a friend','Two hands each',"py_learn('siam_online')")+rb('Learn to play','Lessons and a quick tour',"py_learn('tutor')")+'</div></div>'+
   '<div class="segl">Opponents</div>'+segs('skill',SKILLS,S.opts.skill)+'<div class="segl">Speed of play <span style="text-transform:none;letter-spacing:0;color:#8fae98">(you can change it later in the menu)</span></div>'+segs('pace',PACES,S.opts.pace)+
   '<div style="margin-top:6px"><a style="color:#9fd3a8;cursor:pointer;text-decoration:underline;font-size:13px" onclick="STARTSTEP=\'choose\';renderOv()">&larr; Back</a></div>';}
  if(STARTSTEP==='choose'){su.insertAdjacentHTML('beforeend',whoRow()+verRow());}
 }else{su.className='';su.innerHTML='';document.body.classList.remove('starting');}
 if(S.phase==='over'&&S.result){
  var r=S.result;
  if(vc.getAttribute('data-h')===String(S.hand_no)&&vc.innerHTML){return;}
  vc.setAttribute('data-h',String(S.hand_no));
  var cls=r.kind==='win'?(r.you?'':' lose'):' draw';
  var h='<div class="vbox'+cls+'"><button class="vx" title="Make smaller / bigger" onclick="vtoggle()">&#9660;</button>';
  h+='<div class="vtit">'+(r.you?'&#127881; MAH JONG! &#127881;':esc(r.title))+'</div>';
  (r.lines||[]).forEach(function(l,i){h+=(i===0?'<div class="vhand">':'<div class="vsub">')+esc(l)+'</div>';});
  if(r.desc){h+='<div class="vsub">'+dh(r.desc)+'</div>';}
  if(r.tiles){h+='<div class="vtiles">'+r.tiles.map(function(g){return '<span class="gp">'+tilesOf(g,r.tile)+'</span>';}).join('')+'</div>';}
  if(r.you){h+='<div class="vrec">&#10004; Win recorded and locked for this session. <a onclick="py_undowin();this.textContent=\'Undone\'">Undo win record</a></div>';}
  if(r.alts&&r.alts.length){h+='<div class="vrec">It also fits: '+r.alts.map(function(a){return '<a onclick="py_swapwin('+esc(JSON.stringify(a))+')">'+esc(a)+'</a>';}).join(', ')+'</div>';}
  if(r.record){h+='<div class="vrec">'+esc(r.record)+'</div>';}
  var rdy='';
  if(S.online&&(S.online.ready||[]).length){rdy='<div class="vrdy">Ready for the next hand: '+S.online.ready.map(function(x){return x.r?'<b>'+esc(x.n)+' &#10003;</b>':esc(x.n)+' ...';}).join(', ')+'</div>';}
  if(S.online&&S.online.role==='guest'){h+='<div class="vnrow">'+(S.online.ready_me?'<div class="vsub">You are ready. Waiting for the host to deal...</div>':'<button class="vnext" onclick="py_net(\'ready\')">I am ready</button>')+'</div>'+rdy+'</div>';}
  else if(r.kind==='draw'&&S.opts.goulash){h+='<div class="vsub">Play a <b>goulash</b>? Everyone is dealt new tiles, then you swap three tiles with the player opposite, then the player on your right, then the player on your left. Or deal again as normal.</div><div class="vnrow"><button class="vnext" onclick="py_next(\'goulash\')">Play a goulash</button> <button class="vnext" style="background:#2b3d31;color:#fff;border-color:#6b8a76" onclick="py_next()">Deal as normal</button>'+(S.online?' <button class="vnext" style="background:#2b3d31;color:#fff;border-color:#6b8a76" onclick="py_net(\'open\')">Players</button>':'')+'</div>'+rdy+'</div>';}
  else{h+='<div class="vnrow"><button class="vnext" onclick="py_next()">Next hand</button>'+(S.online?' <button class="vnext" style="background:#2b3d31;color:#fff;border-color:#6b8a76" onclick="py_net(\'open\')">Players</button>':'')+'</div>'+rdy+'</div>';}
  vc.innerHTML=h;vc.className='show';
  var hn=S.hand_no,onl=!!S.online;if(!onl&&!S.auto&&r.you&&S.opts.hint&&r.kind!=='draw'){clearTimeout(AUTONEXT);AUTONEXT=setTimeout(function(){if(S&&S.phase==='over'&&S.hand_no===hn&&window.py_next){py_next();}},8000);}
  return;}
 vc.className='';vc.innerHTML='';vc.removeAttribute('data-h');
}
var CHATOPEN=false,CHATTAB='all',DMT={},SEENT={},LASTN=-1,TOASTT=0,QUICK=['Hello!','Good luck','Well played','Nice one','One moment','Hurry up, please'];
function chatToggle(){CHATOPEN=!CHATOPEN;$('chat').classList.toggle('open',CHATOPEN);if(CHATOPEN){renderChat();var x=$('chatx');if(x){x.focus();}}}
function chatTo(){return CHATTAB==='all'?'':CHATTAB;}
function chatSend(){var x=$('chatx'),t=x.value.trim();if(t&&window.py_net){py_net('chat',t,chatTo());}x.value='';x.focus();}
function chatQ(t){if(window.py_net){py_net('chat',t,chatTo());}}
function chatLeave(){if(window.py_net){py_net('leave');}}
function chatTab(n){CHATTAB=n;if(n!=='all'){DMT[n]=DMT[n]||1;}if(!CHATOPEN){CHATOPEN=true;$('chat').classList.add('open');}renderChat(true);}
function chatTabHtml(){var h='<button class="ct'+(CHATTAB==='all'?' on':'')+'" onclick="chatTab(\'all\')">Everyone</button>',k,me=(S.online||{}).me||'';
 for(k in DMT){h+='<button class="ct dm'+(CHATTAB===k?' on':'')+(DMT[k]===2&&!(CHATOPEN&&CHATTAB===k)?' fl':'')+'" data-n="'+esc(k)+'" onclick="chatTab(this.getAttribute(\'data-n\'))">'+esc(k)+'</button>';}
 var hu=((S.online||{}).humans||[]).filter(function(x){return x&&x!==me&&!DMT[x];});
 if(hu.length){h+='<span class="ctp">Message: '+hu.map(function(x){return '<button class="ct add" data-n="'+esc(x)+'" onclick="chatTab(this.getAttribute(\'data-n\'))">'+esc(x)+'</button>';}).join('')+'</span>';}
 return h;}
function chatChips(){var h='',k,box=$('chatdm');if(!box){return;}
 for(k in DMT){h+='<button class="dmchip'+(DMT[k]===2?' fl':'')+'" data-n="'+esc(k)+'" onclick="chatTab(this.getAttribute(\'data-n\'))">'+esc(k)+'</button>';}
 if(box.getAttribute('data-h')!==h){box.setAttribute('data-h',h);box.innerHTML=h;}}
function chatToast(txt){var t=$('chattoast');if(!t){return;}t.textContent=txt;t.classList.add('on');clearTimeout(TOASTT);TOASTT=setTimeout(function(){t.classList.remove('on');},3000);}
function renderChat(force){var c=$('chat');if(!S||!S.online){c.classList.remove('on','open');document.body.classList.remove('demo','demog');CHATOPEN=false;DMT={};CHATTAB='all';LASTN=-1;SEENT={};chatChips();var ct=$('chattoast');if(ct){ct.classList.remove('on');}return;}
 c.classList.add('on');var L=(S.chat||[]).filter(function(x){return String(x.x||'').charAt(0)!=='\u0001';}),box=$('chatl'),h='',i,me=S.online.me||'',pub=0,mine={},msgs=[];
 if(LASTN<0||L.length<LASTN){LASTN=L.length;}
 for(i=0;i<L.length;i++){var m=L[i];if(m.to){var pr=(m.n===me)?m.to:m.n;if(!DMT[pr]){DMT[pr]=1;}if(i>=LASTN&&m.n!==me){DMT[pr]=(CHATOPEN&&CHATTAB===pr)?DMT[pr]:2;}}}
 for(i=LASTN;i<L.length;i++){var q=L[i];if(q.k!=='s'&&q.n!==me){var onTab=q.to?(CHATOPEN&&CHATTAB===q.n):(CHATOPEN&&CHATTAB==='all');if(!onTab){msgs.push((q.to?'✉ ':'')+q.n+(q.to?' (private)':'')+': '+q.x);}else if(q.to){DMT[q.n]=1;}}}
 if(msgs.length){chatToast(msgs[msgs.length-1]);}
 LASTN=L.length;
 if(CHATTAB!=='all'&&!DMT[CHATTAB]){CHATTAB='all';}
 var shown=0;
 for(i=0;i<L.length;i++){m=L[i];if(CHATTAB==='all'){if(m.to){continue;}}else if(!m.to||(m.n!==CHATTAB&&m.to!==CHATTAB)){continue;}
  shown++;h+=m.k==='s'?'<div class="s">'+esc(m.x)+'</div>':'<div><b>'+esc(m.n===me?'You':m.n)+':</b> '+esc(m.x)+'</div>';
  if(!m.to&&m.k!=='s'&&m.n!==me){pub++;}}
 if(CHATOPEN&&CHATTAB!=='all'&&DMT[CHATTAB]===2){DMT[CHATTAB]=1;}
 var pubn=0;for(i=0;i<L.length;i++){if(!L[i].to&&L[i].k!=='s'){pubn++;}}
 if(CHATTAB==='all'&&CHATOPEN){SEENT.all=pubn;}if(SEENT.all==null||pubn<SEENT.all){SEENT.all=pubn;}
 var key=CHATTAB+'|'+L.length+'|'+JSON.stringify(Object.keys(DMT))+(((S.online||{}).humans||[]).join(','));
 if(force||box.getAttribute('data-n')!==key){box.innerHTML=h;box.setAttribute('data-n',key);box.scrollTop=box.scrollHeight;var tb=$('chatt');if(tb){tb.innerHTML=chatTabHtml();}}
 else{var tb2=$('chatt');if(tb2){var th=chatTabHtml();if(tb2.getAttribute('data-h')!==th){tb2.setAttribute('data-h',th);tb2.innerHTML=th;}}}
 if(!$('chatq').innerHTML){$('chatq').innerHTML=QUICK.map(function(q,k){return '<button onclick="chatQ(QUICK['+k+'])">'+esc(q)+'</button>';}).join('');}
 $('chatlv').textContent=S.online.role==='guest'?'Leave this game':'';
 var cf=$('chatf');if(cf){var fr=S.online.fr||{},fh='',fk;for(fk in fr){fh+='<button class="fbx'+(fr[fk]==='done'?' ok':(fr[fk]==='got'?' got':''))+'"'+(fr[fk]==='done'||fr[fk]==='asked'?' disabled':'')+' data-n="'+esc(fk)+'" onclick="py_net(\'frq\',this.getAttribute(\'data-n\'))">'+(fr[fk]==='done'?'&#10003; Friends with '+esc(fk):(fr[fk]==='asked'?'Waiting for '+esc(fk)+'...':(fr[fk]==='got'?esc(fk)+' wants to be friends: tap to accept':'Add '+esc(fk)+' as a friend')))+'</button>';}if(cf.getAttribute('data-h')!==fh){cf.setAttribute('data-h',fh);cf.innerHTML=fh;}}
 var dd=$('chatdd');if(dd){dd.className=(S.online.role==='host'?'host':'')+(S.online.demo?' on':'');dd.textContent=S.online.demo?'Demo on':'Demo';dd.title='Host only: the computer plays every seat so everyone can watch a whole game';}
 var cd=$('chatd');if(cd){cd.className=(S.online.role==='host'?'host':'')+(S.online.demo?' on':'');cd.textContent=S.online.demo?'Demo mode on':'Demo mode off';}
 document.body.classList.toggle('demo',!!S.online.demo);document.body.classList.toggle('demog',!!(S.online.demo&&S.online.role==='guest'));
 var cm=$('chatm');if(cm){cm.className=S.online.role==='host'?'host':'';cm.textContent='Hints for everyone: '+(S.online.aids?'ON':'OFF');}
 var unreadDm=0,k2;for(k2 in DMT){if(DMT[k2]===2){unreadDm++;}}
 var n=Math.max(0,pubn-(SEENT.all||0))+unreadDm;
 var b=$('chatn');b.textContent=n;b.classList.toggle('on',n>0&&!(CHATOPEN&&unreadDm===0));$('chatb').classList.toggle('fl',unreadDm>0);
 chatChips();}
var AUTONEXT=0,APJ=-1;
function vtoggle(){var b=document.querySelector('#victory .vbox');if(b){b.classList.toggle('min');}}
function renderAll(){
 if(!S){return;}
 document.body.classList.toggle('noaids',!S.opts.hint);document.body.classList.toggle('oneclick',!!S.opts.oneclick&&!!S.canDiscard);
 renderOpps();renderMid();renderClaim();renderRack();renderCtl();renderSet();renderOv();renderDsc();renderChat();renderPlaying();ensureCatalog();hfGlow();document.body.classList.toggle('ingame',S.phase==='play'||S.phase==='over');
 $('pz').className=S.paused?'on':'';
 var b=$('busy'); if(S.busy){b.className='on';b.textContent=S.busy;}else{b.className='';}
}
/* ---------- mini wall and the draw animation ---------- */
var DSRC=null,PEND={p:-1,until:0},HOLDP=-1,TAPID=0,PT='mouse',WN=0,W0=76,WHAND=-1;
function TH(){return Math.round(parseFloat(getComputedStyle($('game')).getPropertyValue('--th')))||64;}
function wallVis(n){return Math.max(0,Math.ceil(n*72/Math.max(W0,8)));}
function wallB(){return Math.floor(WN/12);}
function wallBuild(){var el=$('wallbox'),n=Math.max(8,wallVis(W0));if(!el||(el.getAttribute('data-b')==String(n))){return;}
 WN=n;var s='<svg viewBox="0 0 100 100" preserveAspectRatio="xMidYMid meet">',i,pitch=304/n,len=pitch*1.02;
 for(i=0;i<n;i++){var u=(i+.5)*pitch,side=Math.floor(u/76),o=u-side*76,x,y,w,h;
  if(side===0){x=12+o;y=12;w=len;h=6.6;}else if(side===1){x=88;y=12+o;w=6.6;h=len;}else if(side===2){x=88-o;y=88;w=len;h=6.6;}else{x=12;y=88-o;w=6.6;h=len;}
  s+='<rect class="ws" id="ws'+i+'" x="'+(x-w/2)+'" y="'+(y-h/2)+'" width="'+w+'" height="'+h+'" rx=".25"/>';}
 s+='<text class="wl" id="wl0" x="50" y="98.6"></text><text class="wl" id="wl1" x="96.4" y="52.8"></text><text class="wl" id="wl2" x="50" y="8.2"></text><text class="wl" id="wl3" x="3.6" y="52.8"></text></svg><div class="wc"><small>WALL</small><b>-</b></div>';
 el.innerHTML=s;el.setAttribute('data-b',String(n));}
function wallRender(){if(!S){return;}
 if(S.phase==='play'&&S.hand_no!==WHAND){WHAND=S.hand_no;W0=Math.max(S.wall,8);}
 wallBuild();var el=$('wallbox');if(!el){return;}
 var idle=S.phase==='idle',vis=idle?WN:Math.min(WN,wallVis(S.wall)),c=WN-vis,k,i,B=wallB();
 el.className=idle?'':(S.wall<=5?'w5':(S.wall<=10?'w10':''));
 for(k=0;k<WN;k++){var e=$('ws'+((B+k)%WN));if(e){e.setAttribute('class','ws'+(k<c?' gone':((k===c&&!idle&&S.wall%2===1)?' half':'')));}}
 for(i=0;i<4;i++){var t=$('wl'+i);if(t){t.textContent=(idle||!S.winds||S.winds[i]===undefined)?'':WINDN[S.winds[i]].charAt(0);t.setAttribute('class','wl'+(S.dealer===i?' dl':'')+(i===0?' me':''));}}
 var b=el.querySelector('.wc b');if(b){b.textContent=idle?'-':S.wall;}}
function paceN(){var p=Number(S&&S.opts?S.opts.pace:2);return (p>=0&&p<=4)?p:2;}
function animMs(){return [0,100,150,300,500][paceN()];}
function animOn(){return S&&S.opts.anim&&paceN()>0&&!document.hidden;}
function flash(x,y,th){var d=document.createElement('div');d.className='gflash';d.style.cssText='left:'+x+'px;top:'+y+'px;width:'+(th*2.2)+'px;height:'+(th*2.2)+'px';document.body.appendChild(d);setTimeout(function(){if(d.parentNode){d.parentNode.removeChild(d);}},620);}
function trailer(f,col){var n=0,iv=setInterval(function(){if(!f.parentNode){clearInterval(iv);return;}
 var r=f.getBoundingClientRect(),g=document.createElement('div');g.className='ftrail';
 g.style.cssText='left:'+r.left+'px;top:'+r.top+'px;width:'+r.width+'px;height:'+r.height+'px;background:'+col;document.body.appendChild(g);
 setTimeout(function(){g.style.opacity=0;g.style.transform='scale(.8)';},20);setTimeout(function(){if(g.parentNode){g.parentNode.removeChild(g);}},360);if(++n>9){clearInterval(iv);}},55);}
function wallMid(){var e=$('wallbox');if(!e){return null;}var r=e.getBoundingClientRect();return {x:r.left+r.width/2,y:r.top+r.height/2};}
function flyCard(ax,ay,bx,by,tile,col,ms,done){var th=TH(),w=Math.round(th*.76),f=document.createElement('div');
 f.className='fly face';f.innerHTML=tl(tile,th);f.style.cssText='width:'+w+'px;height:'+th+'px;left:'+(ax-w/2)+'px;top:'+(ay-th/2)+'px;transform:scale(.8)';
 document.body.appendChild(f);void f.offsetWidth;f.style.transition='transform '+ms+'ms cubic-bezier(.3,.1,.3,1)';f.style.transform='translate('+(bx-ax)+'px,'+(by-ay)+'px) scale(1)';
 f.style.setProperty('--bx',(bx-ax)+'px');f.style.setProperty('--by',(by-ay)+'px'); trailer(f,col);setTimeout(function(){done(f);},ms);}
function sparks(x,y){var k,th=TH();for(k=0;k<9;k++){(function(k){var s=document.createElement('div'),a=k*40+Math.random()*25,d=th*(.5+Math.random()*.4);
 s.className='spark';s.style.left=x+'px';s.style.top=y+'px';document.body.appendChild(s);void s.offsetWidth;
 s.style.transform='translate('+Math.round(Math.cos(a*Math.PI/180)*d)+'px,'+Math.round(Math.sin(a*Math.PI/180)*d)+'px) scale(.2)';s.style.opacity=0;
 setTimeout(function(){if(s.parentNode){s.parentNode.removeChild(s);}},420);})(k);}}
function flyDiscard(p,tile){
  if(!animOn()){return;}
 var m=wallMid(),wc=document.querySelector('#wallbox .wc'),src,ax,ay;if(!m){return;}
 if(p===0){var r=DSRC||$('rack').getBoundingClientRect();ax=r.left+r.width/2;ay=r.top+r.height/2;}
 else{src=$('oslot'+p);if(!src){return;}var q=src.getBoundingClientRect();ax=q.left+q.width/2;ay=q.top+q.height/2;}
 DSRC=null;
 var dm=[0,80,150,300,520][paceN()],hd=[0,20,40,80,150][paceN()];
 flyCard(ax,ay,m.x,m.y,tile,'rgba(255,255,255,.30)',dm,function(f){
  if(wc){wc.style.opacity=0;}
  setTimeout(function(){f.classList.add('burst');sparks(m.x,m.y);setTimeout(function(){if(f.parentNode){f.parentNode.removeChild(f);}if(wc){wc.style.opacity='';}},200);},hd);});
 if(wc){wc.style.opacity=0;}
}
function flyClaim(q,tile){
  if(!animOn()){return;}
 var m=wallMid(),dst=(q===0)?$('msets'):$('oslot'+q),r;if(!m||!dst){return;}
 r=dst.getBoundingClientRect();
 flyCard(m.x,m.y,r.left+r.width/2,r.top+r.height/2,tile,'rgba(90,220,130,.34)',[0,150,200,320,450][paceN()],function(f){f.classList.add('burst');setTimeout(function(){if(f.parentNode){f.parentNode.removeChild(f);}},300);});
}
function flyDraw(p,prevWall){
  if(!animOn()){return;}
 var th=TH(),w=Math.round(th*.76),src=$('ws'+((wallB()+WN-Math.min(WN,wallVis(prevWall)))%WN)),dst=(p===0)?document.querySelector('#rack .rt.drawn'):$('oslot'+p);
 if(!src||!dst){return;}
 var a=src.getBoundingClientRect(),b=dst.getBoundingClientRect(),D=animMs(),tr=Math.round(D*.45),sp=D-tr;
 PEND={p:p,until:Date.now()+D+80};dst.classList.add('pend');
 var f=document.createElement('div'),ax=a.left+a.width/2,ay=a.top+a.height/2,bx=b.left+b.width/2,by=b.top+b.height/2;
 f.className='fly';f.style.cssText='width:'+w+'px;height:'+th+'px;left:'+(ax-w/2)+'px;top:'+(ay-th/2)+'px;transform:scale(.14)';
 document.body.appendChild(f);void f.offsetWidth;
 f.style.transition='transform '+tr+'ms cubic-bezier(.3,.1,.3,1)';f.style.transform='translate('+(bx-ax)+'px,'+(by-ay)+'px) scale(1)';trailer(f,'rgba(255,210,80,.34)');
 setTimeout(function(){f.style.transition='none';f.style.setProperty('--dx',(bx-ax)+'px');f.style.setProperty('--dy',(by-ay)+'px');f.style.setProperty('--sp',sp+'ms');f.classList.add('spin');flash(bx,by,th);
  setTimeout(function(){f.innerHTML=(p===0&&S&&S.drawn)?tl(S.drawn,th):'<span class="tbk" style="--h:'+th+'px"></span>';f.classList.add('face');},sp/2);},tr);
 setTimeout(function(){if(f.parentNode){f.parentNode.removeChild(f);}PEND.p=-1;if(p===0){renderRack();}else{renderOpps();}},D+30);
}
window.S_update=function(st){
 var wasOpen=OPEN,PS=S,drew=-1,pw=0;S=st;thkSet(st.think,st.thinkms);
 if(PS&&PS.phase==='play'&&st.phase==='play'&&PS.hand_no===st.hand_no&&st.wall<PS.wall){drew=st.turn;pw=PS.wall;}
 if(st.phase!=='play'||(PS&&PS.hand_no!==st.hand_no)){HOLDP=-1;}
 if(drew>0){HOLDP=drew;}else if(drew===0){HOLDP=-1;}
 if(HOLDP>0&&(st.turn!==HOLDP||(st.last&&st.last.from===HOLDP))){HOLDP=-1;}
 if(S.phase==='play'||S.phase==='over'){reconcile();autoLock();} renderAll();
 if(drew>=0){flyDraw(drew,pw);}
 if(PS&&PS.hand_no===st.hand_no&&st.phase==='play'){
  if(st.last&&(!PS.last||PS.last.n!==st.last.n)){flyDiscard(st.last.from,st.last.t);}
  if(st.cev&&(!PS.cev||PS.cev.n!==st.cev.n)&&st.last){flyClaim(st.cev.q,st.last.t);}
 }
};

/* ---------- mouse ---------- */
function find(id){
 for(var i=0;i<L.rack.length;i++){if(L.rack[i].id===id){return {z:'rack',i:i};}}
 for(var j=0;j<L.tray.length;j++){if(L.tray[j].id===id){return {z:'tray',i:j};}}
 return null;
}
function discardTile(id){
 if(!S||!S.canDiscard||S.paused){return;}
 var f=find(id);if(!f){return;}
 var el0=document.querySelector('#rack .rt[data-id="'+id+'"]');DSRC=el0?el0.getBoundingClientRect():null;
 var o=L[f.z].splice(f.i,1)[0];if(o.id===L.drawnId){L.drawnId=0;}
 S.canDiscard=false;S.hand.splice(S.hand.indexOf(o.c),1);
 renderRack();renderCtl();saveLayout();
 if(window.py_discard){py_discard(o.c);}
}
function stage(id){
 var f=find(id);if(!f){return;}
 var o=L[f.z].splice(f.i,1)[0];
 if(f.z==='rack'){L.tray.push(o);if(o.id===L.drawnId){L.drawnId=0;}}else{L.rack.push(o);if(S.opts.autosort){sortRack();}}
 renderRack();saveLayout();
}
function zoneAt(x,y){
 var els=[$('tray'),$('rack')];
 for(var i=0;i<els.length;i++){var r=els[i].getBoundingClientRect();if(x>=r.left-6&&x<=r.right+6&&y>=r.top-30&&y<=r.bottom+30){return i===0?'tray':'rack';}}
 return null;
}
function indexIn(z,x,skip){
 var kids=$(z).querySelectorAll('.rt'),n=0;
 for(var i=0;i<kids.length;i++){var id=+kids[i].getAttribute('data-id');if(id===skip){continue;}
  var r=kids[i].getBoundingClientRect();if(x>r.left+r.width/2){n++;}}
 return n;
}
document.addEventListener('pointerdown',function(e){
 var el=e.target.closest&&e.target.closest('.rt');
 if(!el||e.button!==0||!S){return;}
 drag={id:+el.getAttribute('data-id'),x:e.clientX,y:e.clientY,moved:false,ghost:null,long:false,t1:null,t2:null};
 var did=drag.id;
 drag.t1=setTimeout(function(){var q=document.querySelector('.rt[data-id="'+did+'"]');if(q){q.classList.add('holding');}},140);
 drag.t2=setTimeout(function(){if(drag&&drag.id===did&&!drag.moved){drag.long=true;nodrag=Date.now()+100000;stage(did);}},520);
});
document.addEventListener('pointermove',function(e){
 if(!drag){return;}
 if(drag.long){return;}
 if(!drag.moved){if(Math.abs(e.clientX-drag.x)+Math.abs(e.clientY-drag.y)<7){return;}
  clearTimeout(drag.t1);clearTimeout(drag.t2);var hq=document.querySelector('.rt.holding');if(hq){hq.classList.remove('holding');}
  drag.moved=true;var f0=find(drag.id);if(!f0){drag=null;return;}
  var gh=document.createElement('div');gh.className='ghost';gh.innerHTML=tl(L[f0.z][f0.i].c,Math.round(parseFloat(getComputedStyle($('game')).getPropertyValue('--th'))));
  document.body.appendChild(gh);drag.ghost=gh;
  var el=document.querySelector('.rt[data-id="'+drag.id+'"]');if(el){el.classList.add('dragging');}}
 drag.ghost.style.left=e.clientX+'px';drag.ghost.style.top=(e.clientY-(e.pointerType==='touch'?46:0))+'px';
 var z=zoneAt(e.clientX,e.clientY);
 $('tray').classList.toggle('over',z==='tray');$('rack').classList.toggle('over',z==='rack');
});
document.addEventListener('pointerup',function(e){
 if(!drag){return;}
 var d=drag;drag=null;
 clearTimeout(d.t1);clearTimeout(d.t2);var hq2=document.querySelector('.rt.holding');if(hq2){hq2.classList.remove('holding');}
 if(d.long){nodrag=Date.now();return;}
 if(!d.moved){return;}
 if(d.ghost){d.ghost.remove();}
 $('tray').classList.remove('over');$('rack').classList.remove('over');
 nodrag=Date.now();
 var z=zoneAt(e.clientX,e.clientY),f=find(d.id);
 if(!f||!z){renderRack();return;}
 var idx=indexIn(z,e.clientX,d.id),o=L[f.z].splice(f.i,1)[0];
 if(o.id===L.drawnId&&z==='tray'){L.drawnId=0;}
 L[z].splice(Math.min(idx,L[z].length),0,o);
 if(S.opts.autosort&&z===f.z){setOpt('autosort',0);}
 if(z==='rack'&&o.id===L.drawnId&&idx<L.rack.length-1){/* moved away from the end: it is part of the hand now */}
 renderRack();saveLayout();
});
document.addEventListener('pointerdown',function(e){PT=e.pointerType||'mouse';},true);
document.addEventListener('click',function(e){
 var el=e.target.closest&&e.target.closest('.rt');
 if(!el||Date.now()-nodrag<80||!S){return;}
 var id=+el.getAttribute('data-id');
 if(S.swap&&S.swap.pick){if(el.closest('#rack')){var ix=SWSEL.indexOf(id);if(ix>=0){SWSEL.splice(ix,1);}else if(SWSEL.length<3){SWSEL.push(id);}swMark();renderClaim();}return;}
 if(S.opts.oneclick&&el.closest('#rack')){
  if(e.detail>1||!S.canDiscard){return;}
  if(PT==='mouse'){return;}
  if(PT!=='mouse'&&TAPID!==id){TAPID=id;var lq=document.querySelector('.rt.lifted');if(lq){lq.classList.remove('lifted');}el.classList.add('lifted');return;}
  TAPID=0;discardTile(id);return;}
});
document.addEventListener('contextmenu',function(e){
 var el=e.target.closest&&e.target.closest('.rt');
 if(!el){return;}
 e.preventDefault();
 if(PT!=='mouse'||!S||S.swap&&S.swap.pick||!el.closest('#rack')){return;}
 if(S.canDiscard){discardTile(+el.getAttribute('data-id'));}
});
document.addEventListener('click',function(e){
 if(OPEN>=0&&!(e.target.closest&&(e.target.closest('.opp')||e.target.closest('.dlp')||e.target.closest('#ctl')))){OPEN=-1;if(S){renderOpps();}}
 if(SETOPEN&&!(e.target.closest&&(e.target.closest('#setp')||e.target.closest('#ctl')))){SETOPEN=false;if(S){renderSet();}}
});
document.addEventListener('keydown',function(e){
 if(e.ctrlKey||e.altKey||e.metaKey){return;}
 var t=e.target&&e.target.tagName;if(t==='INPUT'||t==='SELECT'||t==='TEXTAREA'){return;}
 if(e.code==='Space'||e.key===' '){e.preventDefault();if(!SPACE){SPACE=true;if(S){renderDsc();}}}
 
 else if((e.key==='F1'||e.key==='?')&&window.openGuide){e.preventDefault();window.openGuide('use');}
 else if(e.key==='Escape'&&S&&S.claim){claim('pass');}
 else if((e.key==='u'||e.key==='U')&&S&&S.undo&&window.py_undo){py_undo();}
});
document.addEventListener('keyup',function(e){
 if(e.code==='Space'||e.key===' '){e.preventDefault();SPACE=false;if(S){renderDsc();}}
});
window.addEventListener('blur',function(){if(SPACE){SPACE=false;if(S){renderDsc();}}});
window.addEventListener('resize',function(){fitTiles();});
/* ---------- move boxes into the table, auto-hiding menu ---------- */
(function(){
 var ms=$('meslot'),b=$('best'),f=$('fish'),mj=$('tbmj'),mjs=$('mjslot');
 if(ms&&b){ms.appendChild(b);b.style.cursor='pointer';b.title='Jump to this hand in the list below';b.addEventListener('click',function(){if(S&&S.playing){playJump();}});} if(ms&&f){ms.appendChild(f);} if(mjs&&mj){mjs.appendChild(mj);}
 var tb=$('tb'),T1=null,T2=null,pin=false;
 function show(){clearTimeout(T1);if(document.body.classList.contains('hfopen')){hfClose();}document.body.classList.add('tbshow');}
 window.__tbShow=function(){show();arm(2500);};
 function busy(){var lp=$('lp'),sp=$('sessp');return pin||(tb&&tb.matches&&tb.matches(':hover'))||(lp&&lp.style.display==='block')||($('updp')&&$('updp').className==='on')||(sp&&sp.style.display==='block')||SETOPEN;}
 function arm(ms){clearTimeout(T1);T1=setTimeout(function(){if(busy()){arm(700);return;}document.body.classList.remove('tbshow');},ms||700);}
 var hot=$('tbhot'),tab=$('menubtn');
 function hover(){clearTimeout(T2);T2=setTimeout(function(){show();},220);}
 function leave(){clearTimeout(T2);}
 if(hot){hot.addEventListener('mouseenter',hover);hot.addEventListener('mouseleave',function(){leave();arm(1200);});}
 var rt=$('rectab');if(rt){var T3=null;rt.addEventListener('mouseenter',function(){clearTimeout(T3);T3=setTimeout(function(){window.__tbShow();},120);});rt.addEventListener('mouseleave',function(){clearTimeout(T3);});}
 if(tab){tab.addEventListener('click',function(e){e.stopPropagation();menuToggle();});}
 if(tb){tb.addEventListener('mouseleave',function(){if(!pin){arm();}});tb.addEventListener('mouseenter',function(){clearTimeout(T1);});}
 function pushBody(){var o=0;document.body.style.paddingTop=(o+4)+'px';document.documentElement.style.setProperty('--tbh',o+'px');}
 window.__pushBody=pushBody;
 try{new MutationObserver(pushBody).observe(document.body,{attributes:true,attributeFilter:['class']});}catch(e){}
 window.addEventListener('resize',pushBody);pushBody();
 document.addEventListener('click',function(e){if(document.body.classList.contains('tbshow')&&!pin&&!(e.target.closest&&(e.target.closest('#tb')||e.target.closest('#lp')||e.target.closest('#setp')))){arm();}});
 document.addEventListener('keydown',function(e){
  if(e.ctrlKey||e.altKey||e.metaKey){return;}
  if(e.key==='m'||e.key==='M'){menuToggle();}
  if(e.key==='Escape'){menuClose();}
 });
})();
document.addEventListener('mousedown',function(e){var m=$('lp');if(m&&m.style.display==='block'&&e.target.closest&&!e.target.closest('#lp')&&!e.target.closest('#menubtn')){menuClose();}});
$('mfull').onclick=function(){$('tbfull').click();};$('mdn').onclick=function(){$('tbpung').click();};$('mup').onclick=function(){$('tbtop').click();};$('miniaids').onclick=function(){aidsToggle();};
(function(){var b=$('mdisc');if(!b){return;}b.onmouseenter=function(){clearTimeout(DHT);DHT=setTimeout(function(){if(!DSC){DSCH=true;renderDsc();}},150);};b.onmouseleave=function(){clearTimeout(DHT);if(DSCH){DSCH=false;renderDsc();}};b.onclick=function(){clearTimeout(DHT);toggleDsc();};})();
var THEMES=[['classic','Classic green','#1c7a4f'],['dark','Dark','#1b1f23'],['sunset','Sunset','#7a3b22'],['midnight','Midnight blue','#1d3a6e'],['casino','Casino red','#8a1f2d'],['slate','Slate','#4a5a68'],['ocean','Ocean','#12606a'],['plum','Plum','#53296b']],THT=null,THP=null,THLONG=false;
function themeName(id){for(var i=0;i<THEMES.length;i++){if(THEMES[i][0]===id){return THEMES[i][1];}}return id;}
function setTheme(id,quiet){document.documentElement.setAttribute('data-theme',id);if(S){S.theme=id;}if(window.py_theme){py_theme(id);}if(!quiet){var t=$('thtoast');if(t){t.textContent=themeName(id);t.className='on';clearTimeout(THT);THT=setTimeout(function(){t.className='';},1400);}}themeList(false);}
function themeNext(){var cur=(S&&S.theme)||'plum',i=0;for(var k=0;k<THEMES.length;k++){if(THEMES[k][0]===cur){i=k;}}setTheme(THEMES[(i+1)%THEMES.length][0]);}
function themeList(on){var l=$('thlist');if(!l){return;}if(!on){l.className='';return;}var cur=(S&&S.theme)||'plum';l.innerHTML=THEMES.map(function(t){return '<button class="'+(t[0]===cur?'cur':'')+'" onclick="setTheme(\''+t[0]+'\')"><i style="background:'+t[2]+'"></i>'+t[1]+'</button>';}).join('');l.className='on';}
(function(){var b=$('mtheme');if(!b){return;}b.onpointerdown=function(){THLONG=false;clearTimeout(THP);THP=setTimeout(function(){THLONG=true;themeList(true);},550);};b.onpointerup=b.onpointerleave=function(){clearTimeout(THP);};b.onclick=function(){if(THLONG){THLONG=false;return;}themeNext();};document.addEventListener('mousedown',function(e){var l=$('thlist');if(l&&l.className==='on'&&!e.target.closest('#thlist')&&!e.target.closest('#mtheme')){themeList(false);}});})();

fitTiles();
if(window.py_ready){py_ready();}
"""


LOADING_HTML = ''
GAME_BODY = GAME_BODY.replace("@@LOAD@@", LOADING_HTML)
GAME_CSS += """
.avtabs{display:flex;gap:8px;justify-content:center;margin:12px 0 8px}.avtab{background:#1b3324;color:#cfe9d4;border:1px solid #4d6a57;border-radius:16px;padding:6px 18px;font-size:15px;font-weight:700;cursor:pointer}.avtab.on{background:#3f6a4d;color:#fff;border-color:#9fd3a8}
.avgrid{display:grid;grid-template-columns:repeat(6,1fr);gap:8px;max-width:600px;margin:6px auto}.avb{padding:0;border:2px solid #4d6a57;border-radius:14px;overflow:hidden;background:none;cursor:pointer;aspect-ratio:1}.avb:hover,.avb:active{border-color:#ffd54a}.avb svg{display:block;width:100%;height:100%}
@media (max-width:640px){.avgrid{grid-template-columns:repeat(4,1fr)}}
#chattoast{position:fixed;left:8px;bottom:46px;z-index:430;max-width:min(360px,calc(100vw - 16px));background:#2a1d3a;border:2px solid #ffd54a;border-radius:10px;padding:6px 12px;color:#f4ecd0;font:600 14px/1.25 system-ui,sans-serif;box-shadow:0 3px 12px #000a;display:none;pointer-events:none}#chattoast.on{display:block}
#chatdm{position:fixed;left:8px;bottom:84px;z-index:28;display:flex;gap:4px;flex-wrap:wrap;max-width:60vw}#chatdm:empty{display:none}
.dmchip{background:#1d3b66;color:#fff;border:1px solid #5b86c4;border-radius:12px;padding:2px 10px;font:600 12px system-ui,sans-serif;cursor:pointer}
.dmchip.fl,.ct.fl,#chatb.fl{animation:dmfl .7s steps(1) infinite}@keyframes dmfl{0%{background:#ffd54a;color:#1a1a1a}50%{background:#ff5252;color:#fff}}
#chatt{display:flex;flex-wrap:wrap;gap:3px;margin-bottom:6px}.ct{background:#1b3324;color:#cfe9d4;border:1px solid #3f6a4d;border-radius:10px;padding:2px 8px;font-size:12px;cursor:pointer}.ct.on{background:#3f6a4d;color:#fff;border-color:#9fd3a8}.ct.add{border-style:dashed}.ctp{font-size:11px;color:#9fb8a6;display:flex;gap:3px;align-items:center;flex-wrap:wrap}
#chat{position:fixed;left:8px;bottom:8px;z-index:26;display:none}#chat.on{display:block}
#chatdd{display:none;margin-left:5px;background:#2b3d31;color:#fff;border:1px solid #6b8a76;border-radius:16px;padding:5px 12px;cursor:pointer;font-size:14px}#chatdd.host{display:inline-block}#chatdd.on{background:#1f8a3b;border-color:#4fd075}
#chatb{background:#2b3d31;color:#fff;border:1px solid #6b8a76;border-radius:16px;padding:5px 14px;cursor:pointer;font-size:14px}#chatb:hover{border-color:#ffd54a}
#chatn{font-style:normal;background:#ff5252;color:#fff;border-radius:9px;padding:0 6px;margin-left:4px;font-size:12px;display:none}#chatn.on{display:inline-block}
#chatp{display:none;position:absolute;left:0;bottom:36px;width:290px;background:#102518;border:1px solid #4d6a57;border-radius:10px;padding:8px;box-shadow:0 6px 24px #000a}
#chat.open #chatp{display:block}
#chatl{height:170px;overflow-y:auto;font-size:13px;line-height:1.35;color:#eaf5ec}#chatl .s{color:#ffd54a;font-style:italic}#chatl b{color:#9fd3a8}
#chatq{display:flex;flex-wrap:wrap;gap:4px;margin:6px 0}#chatq button{background:#1b3324;color:#cfe9d4;border:1px solid #3f6a4d;border-radius:10px;padding:2px 8px;font-size:12px;cursor:pointer}
#chati{display:flex;gap:4px}#chati input{flex:1;min-width:0;background:#14211a;color:#fff;border:1px solid #4d6a57;border-radius:6px;padding:4px 6px}#chati button{background:#2b3d31;color:#fff;border:1px solid #6b8a76;border-radius:6px;cursor:pointer}
#chatf{display:flex;flex-wrap:wrap;gap:4px;padding:2px 6px}#chatf:empty{display:none}.fbx{background:#23402e;color:#e6f2e9;border:1px solid #4a7a5a;border-radius:9px;padding:2px 8px;font-size:11px;cursor:pointer}.fbx.got{background:#e8c66a;color:#1c2a20;font-weight:700}.fbx.ok{background:none;border-color:#2f5a3d;color:#8fd0a0}.fbx:disabled{opacity:.8;cursor:default}
#chatd{display:none;margin-left:6px;background:#1b3324;color:#cfe9d4;border:1px solid #3f6a4d;border-radius:10px;padding:2px 9px;font-size:12px;cursor:pointer}#chatd.host{display:inline-block}#chatd.on{background:#1f8a3b;color:#fff;border-color:#4fd075}body.demog #rackrow,body.demog #tray,body.demog #msets,body.demog #claim{pointer-events:none}body.demog::after{content:'Demo mode: sit back and watch';position:fixed;top:4px;left:50%;transform:translateX(-50%);background:#1f8a3b;color:#fff;font-size:13px;padding:3px 14px;border-radius:12px;z-index:50;pointer-events:none}
#chatm{display:none;float:left;background:#1b3324;color:#cfe9d4;border:1px solid #3f6a4d;border-radius:10px;padding:2px 9px;font-size:12px;cursor:pointer}#chatm.host{display:inline-block}
.otag{font-size:10px;line-height:1.15;color:#9fd3a8;font-weight:600;white-space:normal}.otag.gone{color:#ffb74d}
.obd{display:flex;flex-direction:column;gap:2px;align-items:flex-start;margin-top:1px;white-space:nowrap}.bdr{display:flex;gap:3px;align-items:center}
.bd{font-size:9px;line-height:1;padding:2px 5px;border-radius:7px;background:#25362c;color:#7d9486;border:1px solid #3d5546;font-weight:600}.bd.on{background:#2e9c4a33;color:#7dff9c;border-color:#2e9c4a}.bd.lk{color:#ffb74d;border-color:#8a6a2a}
.pg{display:inline-block;width:8px;height:8px;border-radius:50%;margin-left:2px;background:#888}.pg.g{background:#2ecc5a}.pg.y{background:#ffd54a}.pg.r{background:#ff6b5a}
.vrdy{margin-top:6px;font-size:13px;color:#cfe8d6}.vrdy b{color:#7dff9c}
#chatf{margin-top:5px;font-size:12px;text-align:right}#chatf a{color:#9fd3a8;cursor:pointer;text-decoration:underline}
"""
GAME_CSS += """
.loadbox{max-width:620px;margin:26px auto;background:#17382a;border:1px solid #3a6b50;border-radius:12px;padding:20px 26px;text-align:center}
.loadbox .lt{font-size:19px;font-weight:700;color:#ffeaa0;margin-bottom:14px}
.loadbox .lbar{height:16px;background:#0008;border-radius:9px;overflow:hidden;border:1px solid #2d5a42}
.loadbox .lbar i{display:block;height:100%;width:3%;border-radius:9px;transition:width .5s ease;background:linear-gradient(90deg,#19a84a,#7dff9e,#19a84a);background-size:200% 100%;animation:ldslide 1.4s linear infinite}
@keyframes ldslide{0%{background-position:0 0}100%{background-position:-200% 0}}
.loadbox .ls{margin-top:12px;font-size:13px;color:#cfe6d6;line-height:1.4}
#wallbox{align-self:stretch !important;height:auto !important;width:calc(var(--th) + 14px) !important;min-width:0 !important;background:#0a2c1e !important;border:2px solid #4d6a57 !important;border-radius:10px !important;min-width:76px}
#wallbox b{font-size:28px !important}
"""
GAME_CSS += r"""
#wallbox{display:block !important;position:relative;flex:none;align-self:stretch !important;width:calc(var(--th) * 1.75) !important;min-width:84px !important;padding:0 !important;overflow:hidden}
#wallbox svg{position:absolute;left:0;top:0;width:100%;height:100%}
#wallbox .wc{position:absolute;left:0;right:0;top:50%;transform:translateY(-50%);text-align:center;pointer-events:none}
#wallbox .wc small{display:block;font-size:9px;letter-spacing:.08em;color:#9fd3a8;line-height:1}
#wallbox .wc b{font-size:24px !important;color:#fff;font-family:Consolas,monospace;line-height:1.05}
#wallbox.w10 .wc b{color:#ffb74d}#wallbox.w5 .wc b{color:#ff5252}
.ws{fill:#f4ead0;stroke:#8a7a4a;stroke-width:.25;transition:opacity .35s}
.ws.gone{opacity:0}.ws.half{opacity:.55}
.wl{font-size:7.4px;font-weight:700;fill:#8fbf9d;text-anchor:middle;font-family:Segoe UI,Arial,sans-serif}
.wl.dl{fill:#ffd54a}.wl.me{fill:#fff}
.opp{display:grid !important;grid-template-columns:auto minmax(0,1fr) auto;grid-template-rows:auto 1fr;column-gap:8px;align-items:start;min-height:calc(var(--th) + 12px);padding:4px 8px 4px 8px;flex:0 1 236px}
.opp .fc{grid-column:1;grid-row:1}
.opp .onm{grid-column:2;grid-row:1;align-self:center;font-size:15px;font-weight:600;color:#fff;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.opp .obot{grid-column:1 / 3;grid-row:2;display:flex;gap:7px;align-items:flex-end;flex-wrap:wrap;align-self:end;margin-top:2px}
.opp .obot .osets{margin-top:0}
.opp .oslot{grid-column:3;grid-row:1 / 3;align-self:center;width:calc(var(--th) * .76);height:var(--th);display:flex;align-items:center;justify-content:center;border-radius:7px}
.opp .oslot.emp{border:1px dashed #2d6a4b88}
.opp .oslot .t{--h:var(--th) !important}
.oslot.pend>*{visibility:hidden}
.rt.pend{visibility:hidden}
.tbk{display:inline-block;width:calc(var(--h) * .76);height:var(--h);box-sizing:border-box;border-radius:6px;background:linear-gradient(145deg,#37a064,#1c6e42);border:2px solid #e9e0c4;box-shadow:inset 0 0 0 3px #1a5a36,inset 0 0 0 5px #4fc07f55}
.fly{position:fixed;z-index:9997;box-sizing:border-box;border-radius:7px;background:#fff;border:1px solid #cfc8b0;box-shadow:0 5px 14px #0009;pointer-events:none;display:flex;align-items:center;justify-content:center;transform-origin:center}
.fly.face{background:transparent;border-color:transparent;box-shadow:none}
.fly.burst{transition:transform .3s ease-out,opacity .3s !important;transform:translate(var(--bx,0),var(--by,0)) scale(1.35) !important;opacity:0}
.ftrail{position:fixed;z-index:9996;pointer-events:none;border-radius:7px;transition:opacity .33s linear,transform .33s linear;opacity:.8}
.spark{position:fixed;z-index:9998;width:6px;height:6px;margin:-3px;border-radius:50%;background:#ffe27a;box-shadow:0 0 6px #ffc21a;pointer-events:none;transition:transform .4s ease-out,opacity .4s ease-in;opacity:1}
#wallbox .wc{transition:opacity .15s}
.fly.spin{animation:flyspin var(--sp) ease-in-out forwards}
@keyframes flyspin{0%{transform:translate(var(--dx),var(--dy)) perspective(520px) rotateY(0deg)}100%{transform:translate(var(--dx),var(--dy)) perspective(520px) rotateY(360deg)}}
.gflash{position:fixed;z-index:9998;pointer-events:none;border-radius:50%;background:radial-gradient(circle,#fffbe0 0%,#ffe27a 28%,#ffc21a55 52%,#ffc21a00 72%);transform:translate(-50%,-50%) scale(.2);animation:gfl .55s ease-out forwards}
@keyframes gfl{0%{transform:translate(-50%,-50%) scale(.2);opacity:1}60%{opacity:.95}100%{transform:translate(-50%,-50%) scale(1.15);opacity:0}}
.rt:hover{transform:translateY(-7px)}
.rt.lifted{transform:translateY(-7px)}
body.oneclick #rack .rt:hover .t,body.oneclick #rack .rt.lifted .t{outline:2px solid #ffd54a;outline-offset:1px;border-radius:6px}
"""
GAME_JS += """
function advProg(p){var b=document.querySelector('#adv .loadbox .lbar i');if(b){b.style.width=Math.max(3,Math.min(100,p))+'%';var t=document.querySelector('#adv .loadbox .lp');if(t){t.textContent=p+'%';}}}
"""


GAME_BODY += """
<div id="updp"><div class="ubox"><div class="uh"><span>Game updates</span><button class="ux" onclick="closeUpd()" title="Close">&#10005;</button></div><div id="updb"></div></div></div>
"""
GAME_CSS += """
#updp{display:none;position:fixed;left:0;top:0;right:0;bottom:0;background:#000b;z-index:300;align-items:center;justify-content:center}
#updp.on{display:flex}
#updp .ubox{width:min(720px,94vw);max-height:86vh;overflow:auto;background:#1b2a22;border:1px solid #4d6a57;border-radius:14px;box-shadow:0 10px 40px #000c;padding:14px 18px 16px;color:#e8f3ec;font-size:14px}
#updp .uh{display:flex;justify-content:space-between;align-items:center;font-size:20px;font-weight:700;color:#ffeaa0;margin-bottom:10px}
#updp .ux{background:none;border:0;color:#fff;font-size:20px;cursor:pointer}
#updp .un{margin:8px 0;padding:8px 12px;border-radius:8px;background:#0c3a26;border:1px solid #2d6a4b}
#updp .uw{margin:8px 0;padding:8px 12px;border-radius:8px;background:#4a2a0a;border:1px solid #ff9800;color:#ffd9a0}
#updp .ulat{margin:10px 0;padding:10px 12px;border-radius:10px;background:#12402a;border:2px solid #19e04a}
#updp button.ub{background:#2e6b3a;color:#fff;border:1px solid #6fcf7f;border-radius:8px;padding:5px 14px;font-size:14px;cursor:pointer;margin:4px 6px 4px 0}
#updp button.ub:hover{filter:brightness(1.25)}
#updp button.ub.grey{background:#3a4640;border-color:#6b7a72}
#updp button.ub.red{background:#7a2020;border-color:#ff6b6b}
#updp table{width:100%;border-collapse:collapse;margin-top:6px}
#updp td{padding:6px 8px;border-top:1px solid #2d4a3a;vertical-align:middle}
#updp tr.miss td{color:#8b9a92}
#updp tr.inst td{background:#12402a}
#updp small{color:#9fd3a8}
"""
GAME_JS += r"""
(function(){var sb=null,mn=null;try{sb=sessionStorage.getItem('mjsb');mn=sessionStorage.getItem('mjmenu');}catch(e){}
 if(!sb){return;}
 var b=document.createElement('button');b.id='sbk';b.textContent='◀ Back to the Siamese game';
 b.style.cssText='position:fixed;z-index:99999;left:50%;transform:translateX(-50%);bottom:calc(10px + env(safe-area-inset-bottom,0px));padding:12px 18px;border-radius:22px;border:2px solid #ffd54a;background:#17301f;color:#fff;font:700 15px system-ui;box-shadow:0 6px 18px #000a';
 b.onclick=function(){try{sessionStorage.removeItem('mjsb');}catch(e){}if(window.py_learn){py_learn('siam_back');}};
 document.body.appendChild(b);
 if(mn){try{sessionStorage.removeItem('mjmenu');}catch(e){}var n=0,t=setInterval(function(){n++;if(typeof menuOpen==='function'&&document.getElementById('lp')){clearInterval(t);menuOpen();}else if(n>40){clearInterval(t);}},300);}
})();
"""
GAME_JS += r"""
(function(){var t=null;try{t=sessionStorage.getItem('mjtour');}catch(e){}
 if(!t){return;}try{sessionStorage.removeItem('mjtour');}catch(e){}
 function q(s){return function(){var e=document.querySelector(s);return e&&e.getBoundingClientRect().width>2?e:null;};}
 function T(t,el,ms){return {t:t,el:el,ms:ms};}
 var steps=[
  T('Welcome! First, a very quick idea of the game. Mah Jong is played with a set of tiles that are shuffled at the start. Every player is dealt 13 tiles (the dealer gets 14).',null),
  T('Everything is built around a book of hands. You look at your tiles, choose a hand from the book that your tiles are close to, and then try to collect the tiles that complete it.',null),
  T('Each turn you pick up a tile and throw one away, working towards your chosen hand. The first player to complete a hand from the book calls Mah Jong and wins. The Learn to play hub teaches the finer points; this tour just shows you the screen.',null),
  T('Now the screen. A fresh game has just been dealt with easy opponents, so nothing here can go wrong. Pause or step through any time.',null),
  T('Your three opponents are computer players. Their names, the wind they sit at and any sets they pick up show here.',q('#opps')),
  T('This is the wall: the pile of tiles still to be drawn. When it runs out the hand is a draw.',q('#wallbox')),
  T('These are your tiles. On your turn you draw one and then throw one away. Choose the tile you can spare; with Hints on, the game outlines tiles you can safely throw.',q('#rack')),
  T('Sort tiles tidies your rack, and Lock keeps the sets you are building together.',q('#swrows')),
  T('The advisor looks at your tiles and suggests the book hands you are closest to, with your chance of finishing each.',q('#adv')),
  T('The Book lists every hand in the Players\' Companion, so you can see what to aim for.',q('#hftab')),
  T('Hints switch all the training aids on or off, so you can make the game a bigger challenge when you are ready.',q('#miniaids')),
  T('Autoplay lets the computer play your seat for a while, so you can watch and learn how a hand is built.',q('#mauto')),
  T('Discards lets you peek at every tile that has been thrown. On a laptop you can also hold the space bar at any time to see them.',q('#mdisc')),
  T('The menu holds settings, game help and the Learn hub. You can come back to this tour from the Learn to play hub at any time.',q('#menubtn')),
  T('That is the tour! Now play your first hand. Remember: build a hand from the book, and call "Mah Jong" when it is complete.',null)
 ];
 var n=0,kicked=false,iv=setInterval(function(){n++;if(n>150){clearInterval(iv);return;}
  if(!kicked&&window.py_next&&window.S&&S.phase==='idle'){kicked=true;try{STARTSTEP='ready';}catch(e){}py_next();}
  if(window.S&&S.phase==='play'&&S.hand&&S.hand.length&&!document.body.classList.contains('starting')&&window.Tour){clearInterval(iv);setTimeout(function(){Tour.run(steps,{title:'Show me'});},1200);}
 },400);
})();
"""
GAME_JS += """
var UPD=null,UPDLIST=false,UPDSEL=null,UPDMSG='',UPDAUTO=false;
function uesc(s){return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');}
function ulabel(v){return v==='0000-00-00.0'?'Original files':v.replace('.',' #');}
var UPDP=false;
function openUpd(){UPDP=false;if(window.S&&!S.paused&&window.py_pause){UPDP=true;py_pause(true);}UPDLIST=false;UPDSEL=null;UPDMSG='';$('updp').className='on';$('updb').innerHTML='Checking the Updates folder...';updScan();}
function autoUpd(){if(!window.py_upd_auto){return;}py_upd_auto().then(function(r){if(r&&r.ok&&r.latest){UPD=r;UPDAUTO=true;UPDP=false;if(window.S&&!S.paused&&window.py_pause){UPDP=true;py_pause(true);}UPDLIST=false;UPDMSG='';UPDSEL={v:r.latest,mode:'install'};$('updp').className='on';renderUpd();}});}
setTimeout(autoUpd,3000);
function closeUpd(){$('updp').className='';if(UPDP&&window.S&&S.paused&&window.py_pause){py_pause(false);}UPDP=false;}
function updScan(){if(!window.py_upd_scan){$('updb').innerHTML='Updates are not available here.';return;}
 py_upd_scan().then(function(r){UPD=r;renderUpd();});}
function updAsk(v,mode){UPDSEL={v:v,mode:mode||'install'};renderUpd();}
function updCancel(){if(UPDAUTO){UPDAUTO=false;UPDSEL=null;closeUpd();return;}UPDSEL=null;renderUpd();}
function updDo(){var v=UPDSEL.v;$('updb').innerHTML='<div class="un">Installing '+uesc(ulabel(v))+'... please wait.</div>';
 py_upd_apply(v).then(function(r){
  if(r&&r.ok){$('updb').innerHTML='<div class="un"><b>Update installed.</b><br>The game is closing now and will open again by itself in a few seconds. If it does not, start it again with <b>Start Game Now</b>.</div>';}
  else if(r&&r.error==='missing'){UPDSEL={v:v,mode:'missing'};updScan();}
  else{UPDSEL=null;UPDMSG=(r&&r.error)||'The update could not be installed.';renderUpd();}});}
function updRemove(){var v=UPDSEL.v;py_upd_remove(v).then(function(r){UPDSEL=null;UPDMSG=(r&&r.ok)?'Removed from the list.':((r&&r.error)||'');updScan();});}
function renderUpd(){
 var r=UPD,h='';
 if(!r||!r.ok){$('updb').innerHTML='<div class="uw">'+uesc((r&&r.error)||'Could not read the Updates folder.')+'</div>';return;}
 var it=null,i;
 if(UPDSEL){for(i=0;i<r.items.length;i++){if(r.items[i].version===UPDSEL.v){it=r.items[i];}}}
 if(UPDSEL&&it){
  if(UPDSEL.mode==='missing'||it.state==='missing'){
   h+='<div class="uw"><b>The file for '+uesc(ulabel(it.version))+' is missing</b> from the Updates folder ('+uesc(it.zip)+').<br>Put the file back, or remove this version from the list.</div>'
    +'<button class="ub red" onclick="updRemove()">Remove from list</button><button class="ub grey" onclick="updCancel()">Cancel</button>';
  }else{
   var older=it.state==='older';
   h+='<div class="un"><b>'+(UPDAUTO?'New update available: '+uesc(ulabel(it.version))+'. Would you like to apply it now?':(older?'Go back to ':'Install ')+uesc(ulabel(it.version))+'?')+'</b><br>'+uesc(it.note)+'<br><small>'+uesc(it.date)+'</small></div>'
    +'<div class="uw">The game will close and open again. <b>The hand you are playing now will be lost</b> (your session wins and records are kept).</div>'
    +'<button class="ub" onclick="updDo()">'+(older?'Yes, go back to this version':(UPDAUTO?'Yes, apply now':'Yes, install it'))+'</button><button class="ub grey" onclick="updCancel()">'+(UPDAUTO?'Not now':'Cancel')+'</button>';
  }
  $('updb').innerHTML=h;return;
 }
 h+='<div>Installed: <b>'+uesc(ulabel(r.installed.version))+'</b><br><small>'+uesc(r.installed.note)+(r.installed.date?' &middot; '+uesc(r.installed.date):'')+'</small></div>';
 if(UPDMSG){h+='<div class="un">'+uesc(UPDMSG)+'</div>';}
 if(r.copied){h+='<div class="un">Found '+r.copied+' new update'+(r.copied>1?'s':'')+' in your Downloads folder and copied '+(r.copied>1?'them':'it')+' into the Updates folder.</div>';}
 if(r.bad&&r.bad.length){h+='<div class="uw">These files in the Updates folder are damaged or are not Mah Jong updates, so they are ignored: '+uesc(r.bad.join(', '))+'</div>';}
 var lat=null;for(i=0;i<r.items.length;i++){if(r.items[i].version===r.latest){lat=r.items[i];}}
 if(lat){h+='<div class="ulat"><b>A newer update is available: '+uesc(ulabel(lat.version))+'</b><br>'+uesc(lat.note)+'<br><small>'+uesc(lat.date)+'</small><br><button class="ub" onclick="updAsk(&quot;'+lat.version+'&quot;)">Install latest</button></div>';}
 else{h+='<div class="un">You have the latest update. To add one, save its zip file into the <b>Updates</b> folder (or your Downloads folder) and click <b>Check again</b>.</div>';}
 h+='<button class="ub" onclick="updScan()">Check again</button><button class="ub grey" onclick="UPDLIST=!UPDLIST;renderUpd()">'+(UPDLIST?'Hide other versions':'Choose another version')+'</button>';
 if(UPDLIST){
  h+='<table>';
  for(i=0;i<r.items.length;i++){var t=r.items[i],b,cl='';
   if(t.state==='installed'){b='<b>&#10003; Installed</b>';cl='inst';}
   else if(t.state==='missing'){b='<button class="ub grey" onclick="updAsk(&quot;'+t.version+'&quot;,&quot;missing&quot;)">File missing</button>';cl='miss';}
   else{b='<button class="ub" onclick="updAsk(&quot;'+t.version+'&quot;)">'+(t.state==='older'?'Go back to this':'Install this')+'</button>';}
   h+='<tr class="'+cl+'"><td><b>'+uesc(ulabel(t.version))+'</b><br><small>'+uesc(t.date)+(t.kind==='before'?' &middot; saved automatically':'')+'</small></td><td>'+uesc(t.note)+'</td><td style="text-align:right;white-space:nowrap">'+b+'</td></tr>';}
  h+='</table>';
 }
 $('updb').innerHTML=h;
}
(function(){var b=$('tbupd');if(b){b.onclick=openUpd;}})();
"""

GAME_CSS += r"""
/* ---- build 41 layout: Wall | Your Hand over Locked sets | button column ---- */
#game{--wbw:calc(var(--th) * 2 + 90px);--mxw:max(140px,calc(var(--th) * 2.1))}
#rackrow{display:grid !important;grid-template-columns:var(--wbw) minmax(min-content,1fr) var(--mxw);grid-template-rows:1fr 1fr;column-gap:10px;row-gap:8px;align-items:stretch !important;justify-content:normal !important;padding:6px 0 4px}
#wallbox{grid-column:1;grid-row:1 / span 2;width:var(--wbw) !important;min-width:0 !important;height:auto !important;align-self:stretch !important}
#rack{grid-column:2;grid-row:1;justify-self:center;width:max-content;flex:none !important;align-self:stretch}
#tray{grid-column:2;grid-row:2;justify-self:center;width:max-content;align-self:stretch;flex:none !important;display:flex;align-items:flex-end;justify-content:center}
#msets{display:none}
#tray .mset.shown .t{--h:calc(var(--th) * .85) !important}
#mext{grid-column:3;grid-row:1 / span 2;width:auto !important;min-width:0 !important;align-self:stretch !important;display:none;flex-direction:column;align-items:stretch;gap:6px}
#mext.hk,#mext.on{display:flex}
#mext.hk,#mext{display:flex}
#mjblock{flex:1 1 auto;min-height:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;padding:6px;background:#19e04a;border:2px solid #8dffab;border-radius:12px;box-shadow:0 0 10px #19e04a88;cursor:pointer;box-sizing:border-box}
#mjblock:hover{background:#4dff78}
#mjblock.pulse{animation:mjpulse 1.1s ease-in-out infinite}
#mjslot{width:100%}
#mjblock #tbmj,#mext #tbmj{display:block;width:100% !important;height:auto;padding:2px 0;background:transparent !important;border:0 !important;box-shadow:none !important;color:#03210b;font-size:clamp(16px,calc(var(--th) * .3),24px);font-weight:900;letter-spacing:.05em;animation:none !important}
#mjblock #turnmsg{width:100%;margin:0;font-size:11px;font-weight:700;color:#0b4a1c;line-height:1.25;text-align:center;white-space:pre-line}
#mjblock #turnmsg.yturn{animation:yturn2 1.2s steps(1,end) 4}
@keyframes yturn2{0%{color:#fff}55%{color:#0b4a1c}}
#sortslot{flex:none;height:20px;display:none;align-items:center;justify-content:center}
#mext.hk #sortslot{display:flex}
#sortslot #thk2{position:relative !important;left:auto !important;top:auto !important;transform:none !important;width:100% !important;max-width:none !important;height:16px;margin:0 !important}
.cbtn{display:block;width:100%;box-sizing:border-box;background:#1d2a21;color:#cfe8d6;border:1px solid #4d6a57;border-radius:8px;padding:5px 6px;font-size:12px;font-weight:600;cursor:pointer}
.cbtn:hover{background:#2a3d30}
#chbtn{display:none}
#rdslot{flex:none}
#rdslot .nhq{display:block;text-align:center;font-size:11px;color:#cfe8d6}
#undobtn{margin-top:0;width:100%}
#fhbox{display:none}
#fhbox.on{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;flex:1;font-size:13px;color:#9fb8a6}
#mebox #best{cursor:pointer}
#playing{display:none !important}
#playing.cmp{display:flex !important;margin:6px 0 0;padding:4px 8px !important;gap:14px !important;align-items:center !important;justify-content:flex-start !important}
#playing.cmp .pboxes{flex:1 1 0;padding:0 6px}
/* hand card: pull Finished hand / Keep / Need / Discard closer together */
.hand .row{margin:1px 0 !important;gap:4px !important}
.hand .row .lab{margin-top:1px !important;margin-bottom:0 !important;line-height:1.05}
.hand .fin{margin:2px 0 0 !important}
.flow{row-gap:0 !important}
#playing.cmp .pinfo{flex:none;width:auto;margin:0;min-width:0 !important;padding:0;flex-direction:row;gap:8px;font-size:13px}
"""

GAME_CSS += r"""
/* ---- build 42 ---- */
/* turn: name box border flashes every 3 s and a line runs round it */
@property --ang{syntax:'<angle>';inherits:false;initial-value:0deg}
#mebox.turn{animation:mbflash 6s ease-in-out infinite}
@keyframes mbflash{0%,48%{border-color:#2d6a4b;box-shadow:none}52%{border-color:#ffd54a;box-shadow:0 0 14px #ffd54acc}58%{border-color:#2d6a4b;box-shadow:none}62%{border-color:#ffd54a;box-shadow:0 0 14px #ffd54acc}68%,100%{border-color:#2d6a4b;box-shadow:none}}
#mebox.turn::before{content:'';position:absolute;inset:-2px;border-radius:10px;padding:3px;pointer-events:none;background:conic-gradient(from var(--ang),transparent 0deg,transparent 250deg,#ffd54a 355deg,#fff6c4 360deg);-webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude;animation:mbrun 1.8s linear infinite}
@keyframes mbrun{to{--ang:360deg}}
/* Mah Jong block: calmer */
#mjblock #turnmsg{font-size:9.5px;font-weight:600;opacity:.62}
#mjblock #turnmsg.yturn{animation:none !important}
#mjblock #tbmj,#mext #tbmj{font-size:clamp(19px,calc(var(--th) * .36),30px)}
/* game box a little roomier */
#game{padding-bottom:4px}
#rackrow{row-gap:3px !important;column-gap:8px !important;padding:8px 10px 8px !important;border-radius:14px;background-color:rgba(255,255,255,.055);border:1px solid rgba(255,255,255,.10);margin-top:2px}
#tray .mset.shown .t{--h:calc(var(--th) * .9) !important}
.tgrp,#tray .mset.shown{position:relative}
.slab{position:absolute;left:-2px;right:-2px;top:-9px;text-align:center;font:700 7.5px/9px system-ui,sans-serif;font-style:normal;letter-spacing:.07em;color:#a9dcb4;white-space:nowrap;pointer-events:none}
#tray{padding-top:11px !important}
/* side menu: a complete box, close to the game box */
#rtools{right:4px}
#sidecol{border:2px solid #2f6a4c !important;border-radius:14px !important}
body.ingame{padding-right:66px !important}
#sidecol #mredeal,#sidecol #mauto{display:flex}
#sidecol #mauto.on{background:#ffd54a;color:#222;border-color:#ffd54a}
#rdq{display:none;position:absolute;right:calc(100% + 8px);bottom:0;width:170px;background:#10281a;border:2px solid #ffb74d;border-radius:10px;padding:8px;color:#e8f6ec;font-size:12px;text-align:center;box-shadow:0 4px 16px #000a}
#rdq.on{display:block}
#rdq small{display:block;margin:3px 0 6px;color:#b9d6c2;font-size:11px}
#rdq button{margin:0 4px;padding:3px 10px;border-radius:7px;border:1px solid #6b8a76;background:#2b3d31;color:#fff;cursor:pointer;font-weight:700}
#rdq button.qy{background:#ff9800;color:#2b1700;border-color:#ffb74d}
#rtools{position:fixed}
#sidecol{position:relative}
/* hints-off strip: title on top, tiles centred beneath */
#playing.cmp{flex-direction:column !important;align-items:center !important;justify-content:center !important;gap:4px !important}
#playing.cmp .pinfo{width:100% !important;justify-content:center !important;text-align:center}
#playing.cmp .pboxes{flex:0 0 auto !important;width:100% !important;justify-content:center !important;display:flex;padding:0}
/* mat patterns follow the colour theme */
#rackrow{background-size:44px 44px}
[data-theme=classic] #rackrow,:root:not([data-theme]) #rackrow{background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='44' height='44'%3E%3Cpath d='M22 2 42 22 22 42 2 22Z' fill='none' stroke='%23ffffff' stroke-opacity='.09' stroke-width='1.4'/%3E%3Ccircle cx='22' cy='22' r='3' fill='%23ffffff' fill-opacity='.07'/%3E%3C/svg%3E")}
[data-theme=dark] #rackrow{background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='44' height='44'%3E%3Ccircle cx='22' cy='22' r='15' fill='none' stroke='%23ffffff' stroke-opacity='.08' stroke-width='1.4'/%3E%3Ccircle cx='22' cy='22' r='7' fill='none' stroke='%23ffffff' stroke-opacity='.08' stroke-width='1.4'/%3E%3C/svg%3E")}
[data-theme=sunset] #rackrow{background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='44' height='44'%3E%3Cpath d='M0 22a22 22 0 0 1 44 0M11 22a11 11 0 0 1 22 0' fill='none' stroke='%23ffffff' stroke-opacity='.09' stroke-width='1.4'/%3E%3C/svg%3E")}
[data-theme=midnight] #rackrow{background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='44' height='44'%3E%3Cpath d='M22 8v28M8 22h28M13 13l18 18M31 13 13 31' stroke='%23ffffff' stroke-opacity='.07' stroke-width='1.3'/%3E%3C/svg%3E")}
[data-theme=casino] #rackrow{background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='44' height='44'%3E%3Cpath d='M22 6 32 22 22 38 12 22Z' fill='%23ffffff' fill-opacity='.07'/%3E%3Cpath d='M0 0h44v44H0Z' fill='none' stroke='%23ffffff' stroke-opacity='.05'/%3E%3C/svg%3E")}
[data-theme=slate] #rackrow{background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='44' height='44'%3E%3Cpath d='M11 0v44M33 0v44' stroke='%23ffffff' stroke-opacity='.08' stroke-width='3'/%3E%3Cpath d='M6 14h10M28 30h10' stroke='%23ffffff' stroke-opacity='.08' stroke-width='1.5'/%3E%3C/svg%3E")}
[data-theme=ocean] #rackrow{background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='44' height='44'%3E%3Cpath d='M0 14q11-12 22 0t22 0M0 36q11-12 22 0t22 0' fill='none' stroke='%23ffffff' stroke-opacity='.09' stroke-width='1.4'/%3E%3C/svg%3E")}
[data-theme=plum] #rackrow{background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='44' height='44'%3E%3Cg fill='%23ffffff' fill-opacity='.08'%3E%3Ccircle cx='22' cy='13' r='4'/%3E%3Ccircle cx='31' cy='19' r='4'/%3E%3Ccircle cx='28' cy='29' r='4'/%3E%3Ccircle cx='16' cy='29' r='4'/%3E%3Ccircle cx='13' cy='19' r='4'/%3E%3C/g%3E%3C/svg%3E")}
/* top-left box: labels must never overlap */
#mebox{flex:1.6 1 0 !important}
#mebox #best{flex:0 0 auto !important;max-width:none !important;min-width:140px}
#mebox #best>small,#mebox #fish .nx>small{font-size:9px;letter-spacing:.03em;white-space:nowrap}
#mebox #fish{flex:0 1 auto}
#game{padding-right:2px !important}
body.ingame{padding-right:64px !important}
/* build 43: side labels, switches under Mah Jong, bigger tiles */
#rack,#tray{position:relative}
#rack{padding:6px 8px 6px 26px !important;min-width:0 !important}
#tray{padding:6px 8px 6px 26px !important;min-width:0 !important}
.zl.vt{position:absolute !important;left:3px !important;top:4px !important;bottom:4px !important;width:18px;height:auto !important;display:flex;align-items:center;justify-content:center;writing-mode:vertical-rl;transform:rotate(180deg);font-size:10px !important;font-weight:700;letter-spacing:.14em !important;line-height:1 !important;color:#9fd3a8;text-transform:uppercase;white-space:nowrap}
.slab,.thkdot{display:none !important}
#swrows{flex:none;display:flex;flex-direction:column;gap:6px;padding:4px 6px;background:#0a2c1e;border:1px solid #2f6a4c;border-radius:8px}
#swrows .alk{position:static !important;left:auto !important;top:auto !important;height:16px;font-size:10px;line-height:16px;gap:6px}
#mjblock{min-height:64px}
#playing.cmp{padding:3px 8px !important;margin-top:4px}
/* build 44: steady prompt, tighter rows */
#mjblock #turnmsg{min-height:3.8em;display:flex;align-items:center;justify-content:center}
#rack.zone{min-height:calc(var(--th) + 24px) !important}
#tray.zone{min-height:calc(var(--th) * .9 + 18px) !important}
#rackrow{padding:6px 10px 6px !important;row-gap:2px !important}
#rackrow{grid-template-rows:auto auto !important;align-content:center}
/* build 46: left meter box */
#ltools{position:fixed;left:4px;top:var(--ft,8px);z-index:30;display:none}
body.ingame.lmon #ltools{display:block}
#lbox{width:56px;height:var(--fh,300px);box-sizing:border-box;display:flex;flex-direction:row;align-items:stretch;justify-content:center;gap:6px;padding:8px 7px;background:#10281a;border:2px solid #2f6a4c;border-radius:14px}
#llab{writing-mode:vertical-rl;transform:rotate(180deg);font-size:10px;font-weight:700;letter-spacing:.14em;color:#9fd3a8;white-space:nowrap;text-align:center;align-self:center;flex:none}
#lmeter{flex:1 1 auto;min-width:16px;max-width:24px;display:flex;flex-direction:column-reverse;gap:2px;background:#07160d;border-radius:5px;padding:3px}
#lmeter i{flex:1 1 0;min-height:2px;border-radius:2px;background:transparent;box-shadow:none;outline:1px solid rgba(255,255,255,.07);outline-offset:-1px}
body.ingame.lmon{padding-left:64px !important}
#game{padding-left:2px !important}
#sortslot,#thk2{display:none !important}
body.noaids #catalog{padding-bottom:75vh}
#playing,#playing.cmp{display:none !important}
"""

GAME_CSS += r"""
/* build 48: error log viewer and Light mode */
#logbox{display:none;position:fixed;inset:0;z-index:99999;background:#000a;align-items:center;justify-content:center}
#logbox .lgin{background:#14221b;border:2px solid #2d6a4b;border-radius:10px;width:min(900px,92vw);height:80vh;display:flex;flex-direction:column;padding:10px;color:#e8f1ea}
#logbox .lgh{display:flex;align-items:center;gap:10px;margin-bottom:6px}
#logbox .lgb{margin-left:auto;display:flex;gap:6px}
#logbox pre{flex:1;overflow:auto;margin:0;font:12px/1.35 Consolas,monospace;white-space:pre-wrap;background:#0b140f;padding:6px;border-radius:6px}
body.lite *,body.lite *::before,body.lite *::after{animation:none !important;transition:none !important}
body.lite #rackrow{background-image:none !important}
body.lite .opp,body.lite #mebox,body.lite #sidecol{box-shadow:none !important;text-shadow:none !important}
"""
