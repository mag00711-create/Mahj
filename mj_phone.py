# (c) 2026 Chris B (Mag00711@gmail.com). All rights reserved.
CSS = r'''/* (c) 2026 Chris B (Mag00711@gmail.com). All rights reserved.
   Phone layout for the web version. Every rule starts with body.phone, which phone.js switches on only when the
   screen is 600 px wide or narrower, so the computer layout is not touched at all. */
body.phone{margin:0 !important;padding:0 !important;height:100vh;height:100dvh;display:flex;flex-direction:column;overflow:hidden;background:#1e2b22}
body.phone.ingame,body.phone.ingame.lmon{padding:0 !important}
body.phone.noaids #catalog{padding-bottom:0 !important}
body.phone #tbhot,body.phone #rectab,body.phone #hftab,body.phone .btmcredit,body.phone #advtop,body.phone #playwrap,body.phone #dsc:not(.on){display:none !important}

/* ---- top bar: menu, thinking meter, chat ---- */
body.phone #phbar{flex:none;display:flex;align-items:center;gap:8px;height:40px;padding:4px 8px 0;box-sizing:border-box}
body.phone #phbar button{flex:none;height:32px;min-width:38px;border-radius:9px;border:1px solid #4d6a57;background:#0a2c1e;color:#f4ecd0;font:600 14px system-ui,sans-serif;padding:0 10px}
body.phone #phbar #phmenu{font-size:20px;line-height:1;padding:0 9px}
body.phone #phbar .phgap{flex:1;min-width:0;display:flex;align-items:center;justify-content:center}
body.phone #phbar #chatb{position:static !important;display:inline-block !important}
body.phone #phbar #chat{position:static !important;display:block !important;width:auto !important;height:auto !important;background:none !important;border:0 !important;box-shadow:none !important;padding:0 !important}
body.phone #phbar #chat #chatp{position:fixed !important;left:8px !important;right:8px !important;bottom:8px !important;top:auto !important;width:auto !important;max-height:55vh;z-index:300}
body.phone #phbar #ltools{position:static !important;display:block !important;width:100%;height:auto !important;padding:0 !important;border:0 !important;background:none !important;box-shadow:none !important}
body.phone #phbar #lbox{display:flex !important;flex-direction:row;align-items:center;gap:6px;width:100% !important;height:auto !important;padding:0 !important;border:0 !important;background:none !important}
body.phone #phbar #llab{writing-mode:horizontal-tb !important;transform:none !important;font-size:9px !important;letter-spacing:.06em;white-space:nowrap;color:#9fd3a8}
body.phone #phbar #lmeter{display:flex !important;flex-direction:row !important;gap:2px;flex:1;height:10px !important;width:auto !important;min-width:0}
body.phone #phbar #lmeter i{flex:1;height:100% !important;width:auto !important;min-width:0}

/* ---- the table ---- */
body.phone #game{position:relative !important;top:0 !important;max-width:none !important;width:100%;box-sizing:border-box;padding:0 8px !important;flex:none;background:transparent !important;z-index:5;--th:var(--pth,56px) !important}
body.phone #felt{padding:0 !important;margin:0 !important;border:0 !important;box-shadow:none !important;background:transparent !important;min-height:0 !important}
body.phone #busy{display:none !important}

/* players: four across */
body.phone #players{display:grid !important;grid-template-columns:repeat(4,1fr);gap:4px;margin:0 !important;padding:6px 4px !important;border:1px solid #2f4a3a;border-radius:12px;background:#0a2c1e66;align-items:start}
body.phone #mebox{display:block !important;width:auto !important;min-width:0 !important;padding:0 !important;border:0 !important;background:none !important;box-shadow:none !important;text-align:center}
body.phone #mebox .mtop{display:flex;flex-direction:column;align-items:center;gap:2px}
body.phone #meslot,body.phone #fhbox{display:none !important}
body.phone #meav,body.phone .opp .fc{width:46px !important;height:46px !important;min-width:0;border-radius:50%;overflow:hidden;margin:0 auto}
body.phone #meav svg,body.phone .opp .fc svg{width:100%;height:100%;display:block}
body.phone #mename,body.phone .opp .onm{font-size:12px !important;line-height:1.15;text-align:center;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:100%}
body.phone .opp{display:flex !important;flex-direction:column;align-items:center;gap:2px;min-height:0 !important;padding:0 !important;flex:none;border:0 !important;background:none !important;box-shadow:none !important;min-width:0}
body.phone .opp .obot{display:flex;flex-direction:column;align-items:center;gap:2px}
body.phone .opp .wd{font-size:10px !important;padding:0 5px !important}
body.phone .opp .oslot{display:none !important}
body.phone .opp .osets{display:flex;flex-wrap:wrap;justify-content:center;gap:1px}
body.phone .opp .osets .t{--h:15px !important}

/* board row, then locked sets, then the rack */
body.phone #me{margin:0 !important;padding:0 !important}
body.phone #rackrow{display:grid !important;grid-template-columns:minmax(0,1fr) 92px;grid-template-areas:"wall mj" "rack rack" "tray tray";gap:6px;margin:6px 0 0 !important;padding:0 !important;align-items:stretch}
body.phone #wallbox{grid-area:wall;position:relative;width:auto !important;min-width:0 !important;height:124px !important;align-self:stretch !important;margin:0 !important}
body.phone #mext{grid-area:mj;width:auto !important;min-width:0 !important;height:124px;margin:0 !important;align-self:stretch !important;display:flex}
body.phone #mjblock{flex:1;width:100% !important;height:100% !important;min-height:0 !important;padding:4px !important;box-sizing:border-box}
body.phone #mjblock #tbmj{writing-mode:vertical-rl;text-orientation:upright;letter-spacing:0;line-height:1;font-size:10.5px !important;height:100%;width:100%;display:flex !important;align-items:center;justify-content:center;padding:0 !important}
body.phone #mjblock #turnmsg{display:none !important}
body.phone #mext #swrows,body.phone #mext #undobtn{display:none !important}
body.phone #tray.zone{grid-area:tray;justify-self:stretch;width:auto !important;touch-action:none;min-height:36px !important;padding:3px 6px !important;display:flex;flex-wrap:wrap;align-items:center;gap:4px;min-width:0 !important;position:relative}
body.phone #tray .zl{position:static !important;writing-mode:horizontal-tb !important;transform:none !important;font-size:10px;color:#6f8f7b;letter-spacing:.06em}
body.phone #tray .mset.shown .t,body.phone #tray .t{--h:calc(var(--th) * .55) !important}
body.phone #tray .mset{margin-left:4px}
body.phone #rack.zone{grid-area:rack;touch-action:none;display:grid !important;grid-template-columns:repeat(var(--pcols,7),minmax(0,1fr));gap:5px 3px;justify-items:center;align-items:end;min-height:0 !important;padding:6px 4px !important;position:relative}
body.phone #rack .zl{display:none !important}
body.phone #rack .gapq,body.phone #rack .gaph{display:none !important}
body.phone #rack .rt{margin:0 !important;touch-action:none}
body.phone #rack .rt .t{--h:var(--th) !important}
body.phone .rt.sel{transform:translateY(-6px);filter:brightness(1.12)}

/* ---- hands: swipe sideways ---- */
body.phone #adv{flex:1 1 0;min-height:0;display:block;overflow:hidden;margin:6px 0 0 !important;padding:0 8px !important;box-sizing:border-box;position:relative;max-height:none !important;height:auto}
body.phone #adv .handlist,body.phone #catalog .handlist{display:flex !important;flex-direction:row;gap:10px;height:100%;overflow-x:auto;overflow-y:hidden;scroll-snap-type:x mandatory;-webkit-overflow-scrolling:touch;overscroll-behavior-x:contain;scrollbar-width:none}
body.phone #adv .handlist::-webkit-scrollbar{display:none}
body.phone #adv .hand,body.phone #catalog .hand{flex:0 0 100%;box-sizing:border-box;scroll-snap-align:center;scroll-snap-stop:always;overflow-y:auto;overflow-x:hidden;max-height:100%;margin:0 !important;padding:8px 10px !important}
body.phone #adv .hand .head{font-size:14px;line-height:1.3}
body.phone #adv .hand .t{--h:30px !important}
body.phone #adv .hand .desc2{display:block;font-size:11px}
body.phone #adv .hand .flow{display:block}
body.phone #phdots{display:none}

/* ---- side menu: slides in from the right ---- */
body.phone #rtools{position:fixed !important;top:0 !important;right:0 !important;bottom:0 !important;left:auto !important;width:min(300px,84vw) !important;height:auto !important;transform:translateX(105%);transition:transform .22s ease-out;z-index:400;background:#14221a !important;border:0 !important;border-left:2px solid #4d6a57 !important;border-radius:0 !important;padding:calc(10px + env(safe-area-inset-top,0px)) 12px 16px !important;overflow-y:auto;box-sizing:border-box;box-shadow:-8px 0 30px #0009}
body.phone.pmenu #rtools{transform:none}
body.phone #sidecol{position:static !important;display:grid !important;grid-template-columns:1fr 1fr;gap:8px;width:auto !important;height:auto !important;padding:0 !important;border:0 !important;background:none !important}
body.phone #sidecol .sbtn{width:auto !important;height:46px !important;min-height:0 !important;font-size:15px !important;margin:0 !important}
body.phone #sidecol #udrow,body.phone #sidecol #mfull{display:none !important}
body.phone #phback{position:fixed;inset:0;background:#0007;z-index:399;display:none}
body.phone.pmenu #phback{display:block}
body.phone #phextra{grid-column:1 / 3;display:grid;grid-template-columns:1fr 1fr;gap:8px}
body.phone #phextra button,body.phone #phextra .alk{height:46px;border-radius:10px;border:1px solid #4d6a57;background:#0a2c1e;color:#f4ecd0;font:600 15px system-ui,sans-serif}
body.phone #phextra .alk{grid-column:1 / 3;display:flex;align-items:center;justify-content:space-between;padding:0 12px;height:42px}
body.phone #phextra h4{grid-column:1 / 3;margin:8px 0 0;font:700 11px system-ui,sans-serif;letter-spacing:.1em;color:#9fd3a8}

/* ---- hand panels and record pop-out use the whole screen ---- */
body.phone #hfp{width:100vw !important;min-width:0 !important;max-width:100vw !important}
body.phone #tb{max-width:100vw}

/* ---- where you are in the swipe list ---- */
body.phone #phpos{flex:none;text-align:center;font:600 11px system-ui,sans-serif;letter-spacing:.04em;color:#9fd3a8;padding:6px 0 0;min-height:14px}
body.phone #adv{margin-top:2px !important}

/* ---- enlarged tile above the finger ---- */
body.phone #phpv{position:fixed;display:none;z-index:500;pointer-events:none;padding:10px 12px 8px;border-radius:14px;background:#10201a;border:3px solid #6fcf7f;box-shadow:0 8px 28px #000b;text-align:center}
body.phone #phpv.discard{border-color:#ff5a4d;background:#2a1210}
body.phone #phpv.lock,body.phone #phpv.unlock{border-color:#ffd54a;background:#2a2410}
body.phone #phpv.wait{border-color:#8a8a8a}
body.phone #phpv .pvl{font:800 12px system-ui,sans-serif;letter-spacing:.05em;color:#fff;margin-top:6px;min-height:15px;white-space:nowrap}
body.phone #phpv .t{margin:0 auto;display:inline-block}

/* ---- tap on a tile: big picture and two buttons ---- */
body.phone #phsheet{position:fixed;left:50%;transform:translateX(-50%);top:30%;z-index:500;background:#10201a;border:3px solid #6fcf7f;border-radius:16px;padding:14px 16px 10px;text-align:center;box-shadow:0 10px 36px #000c;min-width:200px}
body.phone #phsheet .shb{display:flex;gap:12px;margin-top:12px;justify-content:center}
body.phone #phsheet button{flex:1;height:50px;font:800 17px system-ui,sans-serif;border-radius:12px;border:2px solid #6fcf7f;background:#1d5a33;color:#fff;padding:0 14px}
body.phone #phsheet button.d{background:#7a1f18;border-color:#ff5a4d}
body.phone #phsheet button:disabled{opacity:.45}
body.phone #phsheet .shx{font:11px system-ui,sans-serif;color:#8aa593;margin-top:8px}
body.phone .rt.sel{outline:3px solid #ffd54a;outline-offset:1px;border-radius:6px;z-index:3}
body.phone #phextra .alk{position:static !important;left:auto !important;top:auto !important;font-size:13px !important;line-height:1 !important;gap:10px !important;height:44px !important;letter-spacing:.05em}
body.phone #phextra .alk i{width:34px;height:18px;border-radius:9px;flex:none}
body.phone #phextra .alk i::after{width:14px;height:14px;top:2px;left:2px}
body.phone #phextra .alk.on i::after{left:18px}
body.phone #sidecol #menubtn{font-size:0}
body.phone #sidecol #menubtn::after{content:"Settings";font:600 15px system-ui,sans-serif;color:#fff}
body.phone #sidecol #menubtn svg{display:none}
/* hints off: the plain book list, shrunk to fit a phone */
body.phone #catalog{padding:0 6px !important}
body.phone #catalog .hand.cat{display:block !important;margin:6px 0 !important;padding:6px 8px 8px !important}
body.phone #catalog .hand.cat .head{flex-direction:row;flex-wrap:wrap;align-items:center;gap:4px 10px;margin-bottom:4px !important}
body.phone #catalog .hand.cat .t{--h:30px !important}
body.phone #catalog .finrow{display:flex;flex-wrap:wrap;gap:6px;justify-content:center}
body.phone #catalog .fgt{height:auto !important}
body.phone .catjump{position:static !important;font-size:12px;gap:4px 10px;padding:4px}

/* ---- before the game: no table, just the screen, and it scrolls ---- */
body.phone:not(.ingame) #felt{display:none !important}
body.phone #setup,body.phone #catalog{flex:1 1 0;min-height:0;overflow-y:auto;overflow-x:hidden;-webkit-overflow-scrolling:touch;overscroll-behavior:contain}
body.phone.noaids #adv{display:none !important}
body.phone:not(.ingame) #catalog,body.phone:not(.ingame) #adv,body.phone:not(.ingame) #phpos{display:none !important}

/* ---- carrying a tile: the place it will land lights up ---- */
body.phone.phz-discard #wallbox,body.phone.phz-discard #players{box-shadow:0 0 0 3px #7cfc9a inset,0 0 14px #7cfc9a88}
body.phone.phz-lock #tray{box-shadow:0 0 0 3px #ffd54a inset,0 0 14px #ffd54a88;background:#2a2a10 !important}
body.phone.phz-unlock #rack{box-shadow:0 0 0 3px #8ec5ff inset}
body.phone.phdrag .rt.sel{opacity:.35;transform:none}
/* tiles-left dots go under the tile, not above it */
body.phone .rt .rm{top:auto;bottom:-9px;height:8px}
body.phone .rt .rm i{width:5px;height:5px}
body.phone #rack{padding-bottom:10px !important}
/* the "Locked" label must never sit under tiles: it hides as soon as one set is locked */
body.phone #tray:has(.mset,.rt) .zl{display:none !important}
body.phone #setup h1,body.phone #setup h2,body.phone #setup .big{letter-spacing:.04em !important}
body.phone #rack.zone{row-gap:13px !important}

#phtip{position:fixed;left:10px;right:10px;bottom:12px;z-index:400;background:#2a1d3a;border:2px solid #e8c66a;border-radius:14px;padding:12px 14px;color:#f4ecd0;font:14px/1.35 system-ui,sans-serif;box-shadow:0 6px 24px #000a;display:flex;flex-direction:column;gap:6px}
#phtip b{font-size:16px;color:#e8c66a}
#phtip div{display:flex;gap:8px;justify-content:flex-end}
#phtip button{height:38px;padding:0 16px;border-radius:9px;border:1px solid #6b5a8a;background:#3a2a52;color:#f4ecd0;font:600 14px system-ui}
#phtip button#phtipgo{background:#e8c66a;color:#241a05;border-color:#e8c66a}
body.roomon .pl[style*="display:block"]{display:none !important}
body.roomon button[onclick="net('invite')"]{display:none !important}
body.roomjoin #w .msg,body.roomjoin #w textarea#rep,body.roomjoin #w #repb{display:none !important}

/* =================== build 9: the new phone table =================== */
body.phone #phbar{display:none !important}
body.phone #felt{display:grid !important;grid-template-columns:78px minmax(0,1fr) 104px;grid-template-areas:"me me me" "opps wall mj" "rack rack rack" "tray tray tray";gap:6px;padding:4px 6px 0 !important;align-content:start;flex:none}
body.phone #players,body.phone #me,body.phone #rackrow{display:contents !important}
/* you, with the fishing and best-hand boxes beside you */
body.phone #mebox{grid-area:me;display:grid !important;grid-template-columns:72px minmax(0,1fr);gap:8px;align-items:center;text-align:left !important;padding:6px 8px !important;border:1px solid #2f4a3a !important;border-radius:12px !important;background:#0a2c1e66 !important}
body.phone #mebox .mtop{grid-column:1;display:flex;flex-direction:column;align-items:center;gap:2px}
body.phone #meslot{grid-column:2;display:flex !important;flex-direction:row;gap:6px;min-width:0;align-items:stretch;min-height:64px}
body.phone #meslot:not(:has(*))::before{content:"Hints are off.\A Menu, then Hints, shows your best hand and the tiles to fish for.";white-space:pre-wrap;font:11px/1.35 system-ui,sans-serif;color:#9fb8a6}
body.phone #meslot #best{flex:1 1 0;min-width:0;background:#150f20;border:1px solid #4a3a62;border-radius:9px;padding:4px 6px;overflow:hidden}
body.phone #meslot #best small{display:block;font-size:9px;letter-spacing:.05em;color:#c9b8e8}
body.phone #meslot #best .bb{font-size:12px;font-weight:700;color:#ffd54a;line-height:1.2}
body.phone #meslot #fish{flex:1.2 1 0;min-width:0;background:#06060a;border:1px solid #3a3a46;border-radius:9px;padding:4px 5px;overflow:hidden}
body.phone #meslot #fish small{display:block;font-size:9px;letter-spacing:.05em;color:#9ec1ff}
body.phone #meslot #fish .t{--h:26px !important}
body.phone #fhbox{display:none !important}
/* the three others stack down the left of the board */
body.phone #opps{grid-area:opps;display:flex !important;flex-direction:column;justify-content:space-between;gap:4px;align-self:stretch;padding:5px 0;border:1px solid #2f4a3a;border-radius:12px;background:#0a2c1e66}
body.phone .opp{position:relative}
body.phone .opp .obot{width:100%;align-items:center}
body.phone .opp .wd{display:block;margin:0 auto !important;text-align:center !important}
body.phone #wallbox{grid-area:wall;height:auto !important;min-height:208px}
/* the red emergency button */
body.phone #mext{grid-area:mj;height:auto !important;flex-direction:column !important;align-items:center;justify-content:center;gap:8px;background:none !important;border:0 !important;box-shadow:none !important;padding:0 !important}
body.phone #mext #mjblock{background:none !important;border:0 !important;box-shadow:none !important;display:flex;flex-direction:column;align-items:center;gap:8px;height:auto !important;padding:0 !important;width:100%}
body.phone #mext #turnmsg{font-size:10px !important;line-height:1.25 !important;text-align:center;writing-mode:horizontal-tb !important;padding:0 2px;margin:0 !important}
body.phone #mext #mjslot{width:94px;height:94px;margin:0}
body.phone #mext #tbmj{writing-mode:horizontal-tb !important;text-orientation:mixed !important;letter-spacing:.02em}
/* padlock instead of the word Locked: always at the left edge, never under tiles */
body.phone #tray.zone{padding-left:30px !important}
body.phone #tray .zl{position:absolute !important;left:6px;top:50%;transform:translateY(-50%) !important;font-size:0 !important;width:20px;height:20px;display:block !important;writing-mode:horizontal-tb !important}
body.phone #tray .zl::before{content:"\1F512";font-size:16px;line-height:20px;filter:grayscale(.2)}
body.phone #tray:has(.mset,.rt) .zl{display:block !important}
/* hands: name, play button, page, and the picture. nothing else */
body.phone .hand .aidx,body.phone .hand .desc2,body.phone .hand .row,body.phone .hand .cap,body.phone .hand .fin .fgl{display:none !important}
body.phone .hand .head{display:flex;flex-wrap:wrap;align-items:center;gap:4px 8px;font-size:15px}
body.phone .hand .flow{margin-top:4px}
body.phone .hand.showinfo .desc2,body.phone .hand.showinfo .aidx{display:inline !important}
body.phone .hand .infob{width:26px;height:26px;border-radius:50%;border:1px solid #6b5a8a;background:#3a2a52;color:#f4ecd0;font:700 14px/1 Georgia,serif;padding:0}
/* the book list is now a row you swipe, same as the hints list */
body.phone #catalog{display:flex !important;flex-direction:row !important;overflow-x:auto !important;overflow-y:hidden !important;scroll-snap-type:x mandatory;scrollbar-width:none;padding:0 !important}
body.phone #catalog::-webkit-scrollbar{display:none}
body.phone #catalog .hand.cat{flex:0 0 100% !important;scroll-snap-align:center;overflow-y:auto;box-sizing:border-box;margin:0 !important}
body.phone #catalog h2.grp,body.phone #catalog .catjump,body.phone #adv h2.grp,body.phone #catalog .catspace{display:none !important}
/* family tabs + arrows */
#phtabs{display:flex;gap:6px;overflow-x:auto;scrollbar-width:none;padding:6px 8px 2px;flex:none}
#phtabs::-webkit-scrollbar{display:none}
#phtabs button{flex:none;height:30px;padding:0 12px;border-radius:15px;border:1px solid #6b5a8a;background:#3a2a52;color:#f4ecd0;font:600 13px system-ui,sans-serif;white-space:nowrap}
#phtabs button.on{background:#e8c66a;color:#241a05;border-color:#e8c66a}
body.phone #phpos{display:flex;align-items:center;justify-content:space-between;padding:2px 8px}
#phpos button{width:44px;height:30px;border-radius:9px;border:1px solid #4d6a57;background:#0a2c1e;color:#f4ecd0;font-size:16px}
/* menu, friends and group chat: small round buttons low on the screen */
body.phone #phmenu{position:fixed !important;right:10px;bottom:10px;z-index:260;width:46px;height:46px;border-radius:50% !important;background:#0a2c1e !important;border:2px solid #4d6a57 !important;font-size:22px !important;box-shadow:0 3px 10px #0008}
#phfr{position:fixed;right:64px;bottom:10px;z-index:260;height:46px;padding:0 12px;border-radius:23px;background:#0a2c1e;border:2px solid #4d6a57;color:#f4ecd0;font:600 14px system-ui,sans-serif;box-shadow:0 3px 10px #0008}
#phfr b{color:#46d36b}
#phgc{display:none;margin:2px auto 0;width:46px;height:46px;border-radius:50%;border:2px solid #6b5a8a;background:#3a2a52;color:#f4ecd0;font:600 9px system-ui;padding:0;flex:none;position:relative}
body.online #phgc{display:block}
#phgc .ic{font-size:18px;display:block;line-height:1}
/* who is who */
.opp .fc{box-shadow:0 0 0 3px #3a4a40}
.opp.hum .fc{box-shadow:0 0 0 3px #46d36b}
.opp.cpu .fc{box-shadow:0 0 0 2px #8a8a8a;outline:2px dashed #8a8a8a;outline-offset:2px}
.opp.gone .fc{filter:grayscale(1) opacity(.55);box-shadow:0 0 0 3px #c0392b}
.opp.fon .fc{box-shadow:0 0 0 3px #46d36b,0 0 10px #46d36b}
.opp .badge{position:absolute;right:6px;top:30px;width:18px;height:18px;border-radius:50%;background:#222;border:1px solid #888;font-size:11px;line-height:16px;text-align:center}
.opp.fl .fc{animation:phfl .7s infinite alternate}
@keyframes phfl{from{box-shadow:0 0 0 3px #ffd54a}to{box-shadow:0 0 0 6px #ffd54a,0 0 16px #ffd54a}}
.opp .cn,#phgc .cn{position:absolute;right:2px;top:-2px;min-width:18px;height:18px;border-radius:9px;background:#e74c3c;color:#fff;font:700 11px/18px system-ui;text-align:center;padding:0 4px}
body.phone #meav.thinking{animation:phth 1.1s infinite alternate}
@keyframes phth{from{opacity:1}to{opacity:.55}}
/* chat sheet */
#phcp{position:fixed;left:8px;right:8px;bottom:8px;max-height:60vh;z-index:350;background:#2a1d3a;border:2px solid #e8c66a;border-radius:14px;display:none;flex-direction:column;overflow:hidden;color:#f4ecd0;font:14px/1.35 system-ui,sans-serif}
#phcp.on{display:flex}
#phcp .hd{display:flex;align-items:center;gap:8px;padding:8px 10px;background:#3a2a52;font-weight:700}
#phcp .hd span{flex:1}#phcp .hd button{height:30px;border-radius:8px;border:1px solid #6b5a8a;background:#2a1d3a;color:#f4ecd0;padding:0 10px}
#phcp .ml{flex:1;overflow-y:auto;padding:8px 10px;min-height:90px;max-height:34vh}
#phcp .ml div{margin:3px 0}#phcp .ml .s{color:#b9a8d8;font-style:italic;font-size:12px}
#phcp .qk{display:flex;gap:6px;overflow-x:auto;padding:0 10px 6px;scrollbar-width:none}
#phcp .qk button{flex:none;height:28px;border-radius:14px;border:1px solid #6b5a8a;background:#3a2a52;color:#f4ecd0;padding:0 10px;font-size:12px}
#phcp .in{display:flex;gap:6px;padding:6px 10px 10px}
#phcp .in input{flex:1;min-width:0;height:40px;border-radius:9px;border:1px solid #6b5a8a;background:#160f20;color:#f4ecd0;padding:0 10px;font-size:16px}
#phcp .in button{height:40px;border-radius:9px;border:0;background:#e8c66a;color:#241a05;font-weight:700;padding:0 16px}
#slowb{display:none !important}

/* ---- the MAH JONG button: a red factory-style emergency button (laptop and phone) ---- */
#mext #tbmj{background:radial-gradient(circle at 35% 26%,#ff9484 0,#e5301f 36%,#a60f08 100%) !important;color:#fff !important;border:5px solid #d5d8dc !important;border-radius:22px !important;height:52px !important;font-weight:900 !important;letter-spacing:.08em !important;text-shadow:0 1px 2px #0009;box-shadow:0 5px 0 #7d0a05,0 8px 14px #000a,inset 0 -6px 10px #0006 !important;transition:transform .06s,box-shadow .06s}
#mext #tbmj:hover{background:radial-gradient(circle at 35% 26%,#ffb0a3 0,#f23a28 36%,#b8120a 100%) !important}
#mext #tbmj:active{transform:translateY(4px);box-shadow:0 1px 0 #7d0a05,0 3px 6px #000a,inset 0 -4px 8px #0006 !important}
#mext #mjslot{min-height:64px}
body.phone #mext #tbmj{width:94px !important;height:94px !important;border-radius:50% !important;font-size:15px !important;line-height:1.1;white-space:normal;padding:0 !important}
/* short phones (about 640 px high): everything a little smaller so the hands still show */
@media (max-height:720px){
body.phone #felt{gap:4px;padding-top:2px !important}
body.phone #mebox{padding:3px 8px !important}
body.phone #meslot{min-height:50px}
body.phone .opp .fc,body.phone #meav{width:34px !important;height:34px !important}
body.phone .opp .onm{font-size:12px}
body.phone .opp .wd{font-size:9px;padding:0 4px}
body.phone #opps{padding:3px 0;gap:2px}
body.phone #wallbox{min-height:150px}
body.phone #mext #mjslot{width:78px;height:78px}
body.phone #mext #tbmj{width:78px !important;height:78px !important;font-size:13px !important}
body.phone #phgc{width:38px;height:38px}
}
body.phone .opp .otag,body.phone .opp .obd,body.phone #mebox .obd{display:none !important}
/* laptop: the red button sits on a plain panel, never clipped or pushed out */
#mext #mjblock{background:none !important;border:0 !important;box-shadow:none !important;overflow:visible;min-height:84px;justify-content:center}
#mext #mjblock #turnmsg{color:#cfe8d6 !important;opacity:1 !important;font-size:11px}
#mext{overflow:visible;min-width:140px !important}
#mext #tbmj{min-height:52px;flex:none}
/* laptop: the same round red button as the phone, prompt text sits clear below it */
#mext #tbmj{width:96px !important;height:96px !important;min-height:0;border-radius:50% !important;font-size:15px !important;line-height:1.1;white-space:normal;padding:0 !important;margin:2px auto 0}
#mext #mjblock{gap:8px;padding-bottom:4px}
#mext #mjblock #turnmsg{margin-top:6px;font-size:10.5px !important;line-height:1.25}
/* ===== build 10 ===== */
/* laptop: one hand at a time, same as the phone (arrows, family tabs, keyboard) */
body:not(.phone) #adv .handlist,body:not(.phone) #catalog{display:flex !important;flex-direction:row;overflow-x:auto;overflow-y:hidden;scroll-snap-type:x mandatory;gap:12px;scrollbar-width:none;align-items:flex-start}
body:not(.phone) #adv .handlist::-webkit-scrollbar,body:not(.phone) #catalog::-webkit-scrollbar{display:none}
body:not(.phone) #adv .hand,body:not(.phone) #catalog .hand{flex:0 0 100%;box-sizing:border-box;scroll-snap-align:start;scroll-snap-stop:always;margin:0 !important}
body:not(.phone) #catalog h2.grp,body:not(.phone) #catalog .catjump,body:not(.phone) #catalog .catspace{display:none !important}
body:not(.phone) #phpos{display:flex;align-items:center;justify-content:center;gap:16px;padding:6px 0;font:600 13px system-ui,sans-serif;color:#9fd3a8}
body:not(.phone) #phtabs{justify-content:center;flex-wrap:wrap}
body:not(.phone) #phpos button{width:64px}
.opp{position:relative}
/* small pill buttons close to the bottom edge: menu left (phone), friends right (phone and laptop) */
body.phone #phmenu{right:auto !important;left:8px;bottom:6px !important;width:58px !important;height:26px !important;border-radius:13px !important;font-size:16px !important;padding:0 !important;line-height:1}
#phfr{right:8px !important;bottom:6px !important;height:26px !important;padding:0 12px !important;border-radius:13px !important;font-size:13px !important;line-height:1;position:fixed;z-index:260;background:#0a2c1e;border:1px solid #4d6a57;color:#f4ecd0;font-family:system-ui,sans-serif;cursor:pointer}
body.phone #adv,body.phone #catalog{padding-bottom:30px !important}
/* chat: a thin strip rising from the bottom, last few lines only */
#phcp{left:0 !important;right:0 !important;bottom:0 !important;max-height:none !important;border-radius:12px 12px 0 0 !important;border-width:1px 0 0 !important;animation:phup .18s ease-out;max-width:560px;margin:0 auto}
@keyframes phup{from{transform:translateY(100%)}to{transform:none}}
#phcp .hd{padding:3px 8px !important;font-size:12px}
#phcp .hd button{height:22px !important;font-size:11px;padding:0 8px !important}
#phcp .ml{min-height:0 !important;max-height:62px !important;padding:3px 8px !important;font-size:13px !important;line-height:1.25}
#phcp .ml div{margin:1px 0 !important}
#phcp .qk{display:none !important}
#phcp .in{padding:3px 8px 6px !important}
#phcp .in input{height:30px !important;font-size:16px}
#phcp .in button{height:30px !important}
body:not(.phone) #chat{display:none !important}
body:not(.phone) #phgc{width:40px;height:40px;margin-left:8px;align-self:center;flex:none}
body:not(.phone) #opps{align-items:center}
#lbtab{position:fixed;right:0;top:calc(var(--tbh,0px) + var(--gh,0px) + 150px);z-index:30;writing-mode:vertical-rl;background:#2b4d8a;color:#fff;border:1px solid #7fa6ee;border-right:0;border-radius:10px 0 0 10px;padding:12px 6px;font:700 13px system-ui,sans-serif;letter-spacing:.06em;cursor:pointer;display:none;transition:top .16s ease-out}
body.ingame:not(.phone) #lbtab{display:block}
body.hfopen #lbtab{display:none !important}
#lbtab.alert{background:#c0392b;border-color:#ff8a7a;animation:phfl .7s infinite alternate}
/* picked tiles + the one action bar above the rack */
#rack .rt.psel,#tray .rt.psel{transform:translateY(-10px);filter:drop-shadow(0 0 5px #ffd54a)}
#rack .rt.psel .t,#tray .rt.psel .t{outline:3px solid #ffd54a;outline-offset:-1px;border-radius:7px}
#phact{display:none;position:fixed;left:50%;transform:translateX(-50%);z-index:240;gap:8px;padding:5px 8px;background:#1d1230ee;border:1px solid #e8c66a;border-radius:14px;box-shadow:0 4px 14px #000a}
#phact.on{display:flex}
#phact button{height:34px;min-width:62px;padding:0 14px;border-radius:10px;border:0;font:700 14px system-ui,sans-serif;cursor:pointer}
#phact .d{background:#c0392b;color:#fff}#phact .l{background:#e8c66a;color:#241a05}#phact .x{background:#3a2a52;color:#f4ecd0;min-width:38px;padding:0}
#phact button:disabled{opacity:.45}
/* locked tiles as big as the ones in your hand; the offer to take a thrown tile slides in from the top */
body.phone #tray .mset.shown .t,body.phone #tray .t,body.phone #tray .rt .t{--h:var(--th) !important}
body.phone #claim.on{position:fixed;top:0;left:0;right:0;z-index:320;flex-direction:row;flex-wrap:nowrap;margin:0;border-radius:0 0 14px 14px;animation:phdown .18s ease-out;padding:6px 8px;gap:8px}
body.phone #claim.on span{flex:1;font-size:13px;line-height:1.2;min-width:0}
body.phone #claim.on button{padding:10px 14px;font-size:15px;flex:none}
body.phone #claim .t{--h:44px !important}
@keyframes phdown{from{transform:translateY(-100%)}to{transform:none}}
#phfq{position:fixed;left:8px;right:8px;top:8px;z-index:400;display:flex;gap:8px;align-items:center;background:#1d1230;border:2px solid #e8c66a;border-radius:12px;padding:8px 10px;color:#f4ecd0;font:14px system-ui,sans-serif;max-width:480px;margin:0 auto}
#phfq span{flex:1}#phfq button{height:32px;border-radius:9px;border:0;padding:0 14px;font-weight:700}
#phfq .y{background:#46d36b;color:#052}#phfq .n{background:#3a2a52;color:#f4ecd0}
#phrj{position:fixed;top:6px;left:50%;transform:translateX(-50%);z-index:330;display:none;gap:4px;background:#1d1230;border:1px solid #e8c66a;border-radius:16px;padding:3px 4px;font:700 13px system-ui,sans-serif}
#phrj button{height:28px;border-radius:12px;border:0;padding:0 12px;background:#e8c66a;color:#241a05;font-weight:700}#phrj .x{background:#3a2a52;color:#f4ecd0;padding:0 9px}
/* ===== build 11: the new phone table ===== */
body.phone #felt{grid-template-columns:84px minmax(0,1fr) 84px !important;grid-template-areas:"me me me" "o1 wall o3" "o2 wall mj" "rack rack rack" "tray tray tray" !important;gap:4px 5px !important}
body.phone #opps{display:contents !important}
body.phone #opps .opp:nth-child(1){grid-area:o1}
body.phone #opps .opp:nth-child(2){grid-area:o2}
body.phone #opps .opp:nth-child(3){grid-area:o3}
body.phone .opp{display:flex !important;flex-direction:column;align-items:center;justify-content:center;gap:2px;padding:4px 2px !important;border:1px solid #2f4a3a;border-radius:12px;background:#0a2c1e66;min-width:0;box-sizing:border-box}
body.phone .opp .fc{width:var(--av,52px) !important;height:var(--av,52px) !important}
body.phone .opp .onm{font-size:12px !important;max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;text-align:center}
body.phone .opp .oslot{display:none !important}
body.phone .opp .wd{font-size:10px !important}
body.phone #wallbox{min-height:0 !important;height:auto !important;align-self:stretch}
body.phone #mext{align-self:center !important;justify-self:center;height:auto !important}
body.phone #mext #mjslot,body.phone #mext #tbmj{width:var(--av,52px) !important;height:var(--av,52px) !important;min-height:0 !important;font-size:10px !important;line-height:1.05;padding:0 !important}
body.phone #mext #turnmsg{display:none !important}
body.phone #tray.zone:not(:has(.mset,.rt)){min-height:22px !important;padding-top:1px !important;padding-bottom:1px !important}
/* bottom bar: menu left, All chat next to it, friends right */
body.phone #phmenu{left:8px !important;bottom:6px !important}
#phgc{position:fixed !important;left:74px;bottom:6px;z-index:260;width:auto !important;height:26px !important;margin:0 !important;padding:0 12px !important;border-radius:13px !important;font:600 12px system-ui,sans-serif !important;line-height:1;display:none;align-items:center;gap:4px}
#phgc .ic{font-size:13px !important;display:inline !important}
body.online #phgc{display:flex}
body:not(.phone) #phgc{position:static !important;width:40px !important;height:40px !important;border-radius:50% !important;margin-left:8px !important;padding:0 !important;font-size:9px !important;display:none}
body.online:not(.phone) #phgc{display:block}
body.phone #adv .handlist,body.phone #catalog{height:var(--handh,auto) !important;max-height:none !important;align-items:stretch !important}
body.phone #adv .handlist .hand,body.phone #catalog .hand{overflow-y:auto;max-height:100%}
/* build 11 extras */
#rack .rt.drawn .t{box-shadow:0 0 0 3px #7dffb0,0 0 12px #7dffb0;border-radius:6px;animation:phglow 1s ease-in-out infinite alternate}
@keyframes phglow{from{box-shadow:0 0 0 2px #7dffb0,0 0 6px #7dffb0}to{box-shadow:0 0 0 3px #7dffb0,0 0 16px #7dffb0}}
#phld{position:absolute;left:50%;top:51%;transform:translateX(-50%);display:flex;flex-direction:column;align-items:center;gap:1px;pointer-events:none}
#phld:empty{display:none}
#phld small{display:none;font:600 10px system-ui,sans-serif;color:#cfe8d6;white-space:nowrap}
body:not(.phone) #phld .t{--h:40px}
body.myturn #meav{animation:phturn 1.4s ease-in-out infinite}
@keyframes phturn{0%,100%{box-shadow:0 0 0 2px #ffd54a}50%{box-shadow:0 0 0 7px #ffd54a55}}
#phhl{position:fixed;left:50%;bottom:14px;width:10px;height:10px;border-radius:50%;z-index:260;display:none;transform:translateX(-50%)}
#phhl.grn{background:#46d36b;box-shadow:0 0 6px #46d36b}#phhl.amb{background:#ffb02e;box-shadow:0 0 6px #ffb02e}
#claim button.pass{min-width:96px;padding:12px 26px !important;font-size:17px !important}
body.phone #claim.on button:not(.pass){padding:8px 12px !important}
#phgc{min-width:70px}
#phgc .cn{right:-6px !important;top:-9px !important}
/* ===================== build 12 ===================== */
/* the empty book list used to take half the screen under the hands: now the hands list gets all of it */
body.phone #catalog:not(:has(.hand)){display:none !important}
/* Settings (with Quit and Restart) opens above the side drawer, full width, and scrolls if it is tall */
body.phone #lp{left:8px !important;right:8px !important;top:8px !important;width:auto !important;max-height:calc(100dvh - 16px) !important;overflow-y:auto !important;z-index:450 !important;box-sizing:border-box;-webkit-overflow-scrolling:touch}
body.phone #rtools{overscroll-behavior:contain}
body.phone #sidecol #phqr{grid-column:1 / 3;display:grid;grid-template-columns:1fr 1fr 1.3fr;gap:6px}
body.phone #phqr button{height:42px;border-radius:10px;font:700 14px system-ui,sans-serif;color:#fff;border:1px solid #ff8a80;background:#c62828;padding:0 4px}
body.phone #phqr .rb{background:#315b83;border-color:#75a9df}
body.phone #phqr .fb{background:#2b3d31;border-color:#6b8a76}
/* top box: low, with my wind and Dealer written sideways beside the avatar */
body.phone #mebox{grid-template-columns:auto minmax(0,1fr) !important;padding:3px 8px !important;gap:6px !important}
body.phone #mebox .mtop{display:grid !important;grid-template-columns:14px var(--av,52px) 14px;grid-template-areas:"wl av wr" "nm nm nm";column-gap:2px;row-gap:1px;align-items:center;justify-items:center}
body.phone #meav{grid-area:av;width:var(--av,52px) !important;height:var(--av,52px) !important;margin:0 !important}
body.phone #mebox .mnm{grid-area:nm;min-width:0;max-width:100%}
body.phone #mename{font-size:12px !important;line-height:1.1;text-align:center;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
body.phone #mename br,body.phone #mename span[style*="font-size:11px"]{display:none !important}
body.phone #meslot{min-height:0 !important;align-self:center}
.phv{writing-mode:vertical-rl;transform:rotate(180deg);font:700 11px/1 system-ui,sans-serif;letter-spacing:.05em;white-space:nowrap;max-height:var(--av,52px);overflow:hidden}
#phwl{grid-area:wl;color:#9fd3a8}#phwr{grid-area:wr;color:#ffd54a}
/* other players: shown sets run down both sides of the avatar (two each) and under the name (two more) */
body.phone .opp .osets{display:flex !important;flex-wrap:nowrap !important;justify-content:center;gap:3px !important;margin:0 !important}
body.phone .opp .osets .t{--h:var(--oh,14px) !important}
body.phone .opp .obot{align-items:center}
body.phone .opp .oset{display:inline-flex;gap:1px}
body.phone .opp .oset.side{position:absolute;flex-direction:column;z-index:2}
body.phone .opp .oset.sl{left:2px}body.phone .opp .oset.sr{right:2px}
/* the red button level with the third player's avatar, the two small switches level with that player's name and wind */
body.phone #mext{align-self:stretch !important;justify-self:stretch;display:flex !important;flex-direction:column !important;justify-content:flex-start !important;align-items:center !important;gap:2px !important;padding:5px 2px 0 !important;box-sizing:border-box;min-width:0 !important;width:100%}
body.phone #mext #mjblock{gap:0 !important;min-height:0 !important;padding:0 !important;width:auto !important;flex:none}
body.phone #mext #mjslot{margin:0 !important}
body.phone #phsw{display:flex;flex-direction:column;gap:2px;width:100%;align-items:stretch;margin-top:5px}
.psw{display:flex;align-items:center;justify-content:space-between;gap:3px;width:100%;height:15px;padding:0 3px 0 5px;box-sizing:border-box;border-radius:8px;border:1px solid #4d6a57;background:#0a2c1e;color:#cfe8d6;font:700 10px/1 system-ui,sans-serif;cursor:pointer;position:relative}
.psw::before{content:"";position:absolute;left:-4px;right:-4px;top:-3px;bottom:-3px}
#phsw2{height:17px}
.psw i,#phht i{position:relative;flex:none;width:22px;height:11px;border-radius:6px;background:#5a5a66}
.psw i::after,#phht i::after{content:"";position:absolute;top:1px;left:1px;width:9px;height:9px;border-radius:50%;background:#fff;transition:left .12s}
.psw.on i,#phht.on i{background:#46d36b}
.psw.on i::after,#phht.on i::after{left:12px}
.psw.dis{opacity:.4}
/* wall: the count stays visible, the last thrown tile sits beside it (tap the wall to hide it) */
body.phone #wallbox .wc{left:19% !important;right:auto !important;width:31%}
body.phone #phld{left:auto !important;right:21%;top:50%;transform:translateY(-50%)}
body.phone.noldisc #phld{display:none}
body.phone.noldisc #wallbox .wc{left:0 !important;width:100%}
/* the hand: three permanent lines (my tiles from the top, the Locked box from the bottom); the height never changes, so the hands list below never jumps */
body.phone #rack.zone{grid-template-columns:repeat(var(--pcols,7),minmax(0,1fr)) !important;column-gap:2px !important;row-gap:13px !important;width:100% !important;max-width:none !important;justify-self:stretch !important;margin:0 !important;padding:5px 4px 8px !important;box-sizing:border-box;height:calc((var(--th) + 13px) * var(--prows,2) + 4px) !important;min-height:0 !important;align-content:start}
body.phone #tray.zone{height:calc((var(--th) + 13px) * var(--trows,1) + 4px) !important;min-height:0 !important;flex-wrap:wrap-reverse !important;align-content:flex-start !important;align-items:center !important;overflow:hidden;box-sizing:border-box;justify-self:stretch;padding:3px 6px 3px 28px !important;gap:3px 0 !important}
body.phone #tray.zone:not(:has(.mset,.rt)){height:calc((var(--th) + 13px) * var(--trows,1) + 4px) !important;min-height:0 !important;padding:3px 6px 3px 28px !important}
body.phone #tray .mset.shown .t,body.phone #tray .t,body.phone #tray .rt .t,body.phone #tray .mset .t{--h:var(--tth,var(--th)) !important}
body.phone #tray .mset{margin-left:calc(var(--th) * .12) !important;flex:none}
body.phone #tray .zl{top:calc((var(--th) + 13px) / 2 - 8px) !important;transform:none !important}
/* Hints switch in the bottom bar: menu, All, status dot, Hints, friends */
#phht{display:none;position:fixed;right:74px;bottom:6px;z-index:260;height:26px;padding:0 8px 0 10px;border-radius:13px;background:#0a2c1e;border:1px solid #4d6a57;color:#f4ecd0;font:600 12px system-ui,sans-serif;align-items:center;gap:6px;cursor:pointer}
body.phone.ingame #phht{display:flex}
#phht.dis{opacity:.45}
#phht.on{border-color:#46d36b}
/* a better hand has appeared: the Best now box flashes until you look at it */
#best.stale .bb{animation:phstale .8s ease-in-out infinite alternate}
@keyframes phstale{from{box-shadow:0 0 0 1px #ffd54a}to{box-shadow:0 0 0 4px #ff8a3d,0 0 14px #ff8a3d}}
.hand.phhit{outline:3px solid #ffd54a;outline-offset:-3px;border-radius:10px}
/* short phones */
@media (max-height:720px){body.phone .opp .oset.side{transform-origin:top}}

/* the one-time help bubble sits at the bottom, clear of the hand */
body.phone #hphint{top:auto !important;bottom:44px !important;left:8px !important;right:8px !important;width:auto !important}
body.phone #adv .hand .t,body.phone #catalog .hand .t{--h:var(--hth,30px) !important}
body.phone #phsw{margin-top:7px !important;gap:3px}
.psw{height:13px !important;font-size:9px !important;padding:0 2px 0 4px !important}
.psw i,#phht i{width:19px;height:10px}
.psw i::after,#phht i::after{width:8px;height:8px}
.psw.on i::after,#phht.on i::after{left:10px}
#phsw2{height:13px !important}
/* only ever one hands list on screen: the book list when Hints are off, the suggested hands when they are on */
body.phone:not(.noaids) #catalog{display:none !important}
body.phone.noaids #adv{display:none !important}
/* the two small labels above the Best now / Tiles needed boxes: keep every letter visible */
body.phone #meslot small{letter-spacing:.01em !important;font-size:8.5px !important;padding:0 4px !important;box-sizing:border-box;text-align:center;white-space:nowrap;overflow:visible}
/* labels above the Best now / Tiles needed boxes never get cut off */
body.phone #meslot small{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:100%;letter-spacing:0 !important;font-size:8px !important}
body.phone #fish{flex:none;min-width:92px}
body.phone #fish .nx small{display:block;text-align:center;overflow:visible}
/* bottom bar, left to right: menu, Lobby, All, [dot], Hints, friends */
body.phone #phmenu{width:44px !important}
#phlb{display:none;position:fixed;left:58px;bottom:6px;z-index:260;height:26px;width:56px;padding:0;border-radius:13px;background:#1d3b66;border:1px solid #5b86c4;color:#f4ecd0;font:600 12px system-ui,sans-serif;cursor:pointer}
body.phone.ingame #phlb{display:block}
body.phone #phgc{left:118px !important;min-width:58px !important;padding:0 8px !important}
body.phone #phhl{left:calc(100% - 172px) !important;transform:none !important}
/* labels sit BELOW the two black boxes, centred (a phone camera notch can hide text above them) */
body.phone #best,body.phone #fish .nx{display:flex !important;flex-direction:column}
body.phone #best .bb,body.phone #fish .nx .bb{order:1}
body.phone #best small,body.phone #fish .nx small{order:2;margin:2px 0 0 !important;text-align:center !important;width:100%}
/* a short note from the table (the host changed hints) */
#phnote{position:fixed;z-index:420;display:flex;align-items:center;justify-content:center;text-align:center;padding:4px 8px;box-sizing:border-box;border-radius:10px;background:#2a1d3a;border:2px solid #ffd54a;color:#f4ecd0;font:600 13px/1.25 system-ui,sans-serif;box-shadow:0 3px 12px #000a;animation:phnin .25s ease-out}
body:not(.phone) #phnote{left:50%;top:10px;transform:translateX(-50%);padding:10px 16px}
@keyframes phnin{from{opacity:0}to{opacity:1}}
body.phone #fish .nx{min-width:86px;box-sizing:border-box}
body.phone #meslot small{font-size:7.5px !important}

/* ===================== build 15 ===================== */
/* steady rings instead of flickering pulses when it is your go */
body.phone.myturn #meav,body.phone #meav.thinking{animation:none !important;opacity:1 !important}
body.phone.myturn #meav{box-shadow:0 0 0 3px #ffd54a}
body.phone .opp.turn .fc::after,body.phone #meav.turn::after,body.phone #mebox.turn::before{animation:none !important}
body.phone #mebox.turn{animation:none !important}body.phone #mebox.turn::before{display:none}
body.phone .think{animation:none !important}
body.phone #rack .rt.drawn .t{animation:none !important;box-shadow:0 0 0 3px #7dffb0}
/* the two zones: my live tiles on red, the Locked box on light green */
body.phone #rack.zone{background:#7a2b2e !important;border:1px solid #d77 !important;border-radius:10px !important}
body.phone #tray.zone{background:#8fd09c !important;border:1px solid #cdeed3 !important;border-radius:10px !important}
body.phone #tray .zl::before{filter:none}
/* no yellow frame round the recommended hand */
body.phone .hand.best,body.phone .hand.best:hover{box-shadow:none !important}
/* top boxes: Best now close to the avatar, Tiles needed up to three tiles */
body.phone #mebox{grid-template-columns:68px minmax(0,1fr) !important;gap:3px !important;padding:6px 6px 6px 4px !important}
body.phone #meslot{gap:4px !important;justify-content:flex-start}
body.phone #meslot #best{flex:1 1 0 !important}
body.phone #meslot #fish{flex:0 0 auto !important;min-width:96px !important}
body.phone #fish .nx{min-width:92px !important}
body.phone #fish .nxt{justify-content:flex-start;padding:0 1px}
/* the carousel: a Mine and a Best button beside the arrows, and the frame stays above the bottom buttons */
body.phone #phpos{gap:3px}
body.phone #phpos #phptxt{flex:1;text-align:center;font-size:10.5px;min-width:0}
#phpos button.jm{width:auto !important;min-width:0;padding:0 8px !important;height:30px;font:800 11px system-ui,sans-serif !important;border-radius:9px;letter-spacing:.02em}
#phmine{background:#7a5a0c !important;border:1px solid #ffd54a !important;color:#fff3c4 !important}
#phsug{background:#3b2a68 !important;border:1px solid #b79cff !important;color:#eadfff !important}
#phpos button.jm[disabled]{opacity:.35}
body:not(.phone) #phpos button.jm{width:auto !important;padding:0 12px}
/* hints off, hand chosen: the chosen hand shows in the top black box */
body.phone.noaids #best.mine{display:flex !important}
#best.mine .bb{color:#9ff0b5 !important}
/* messages: a 3-second popup directly above the All / Hints buttons, and one tab per private chat (flashing until read) */
#chattoast,#chatdm{display:none !important}
#phtoast{display:none;position:fixed;z-index:450;box-sizing:border-box;padding:8px 14px;border-radius:12px;background:#2a1d3a;border:2px solid #ffd54a;color:#fff;font:700 15px/1.25 system-ui,sans-serif;box-shadow:0 0 0 3px #ffd54a66,0 4px 16px #000c;text-align:center;pointer-events:none;animation:phnin .2s ease-out}
#phtoast.on{display:block}#phtoast.pm{border-color:#ff8a3d;box-shadow:0 0 0 3px #ff8a3d66,0 4px 16px #000c}
body.phone #phtoast{left:8px;right:8px;bottom:40px}
body:not(.phone) #phtoast{left:50%;transform:translateX(-50%);bottom:50px;max-width:460px}
#phdm{position:fixed;z-index:262;display:flex;gap:4px}#phdm:empty{display:none}
.phdmc{background:#1d3b66;color:#fff;border:1px solid #5b86c4;border-radius:12px;padding:4px 11px;font:700 12px system-ui,sans-serif;cursor:pointer;box-shadow:0 2px 8px #0008}
.phdmc.on{background:#2e6b3a;border-color:#6fcf7f}
.phdmc.fl{animation:dmfl .7s steps(1) infinite}
body.phone #phdm{left:6px;bottom:38px;flex-direction:row;flex-wrap:wrap;max-width:62vw}
body:not(.phone) #phdm{left:0;top:calc(var(--tbh,0px) + var(--gh,0px) + 138px);flex-direction:column;align-items:flex-start}
body:not(.phone) .phdmc{border-radius:0 12px 12px 0;border-left:0}
/* laptop: the wall count sits to the left of the south wall, the last discard to its right (they never overlap) */
body:not(.phone) #wallbox{min-width:150px !important}
body:not(.phone) #wallbox .wc{left:3% !important;right:auto !important;width:48% !important}
body:not(.phone) #phld{left:auto !important;right:7% !important;top:50% !important;transform:translateY(-50%) !important}
body.phone #catalog,body.phone #adv .handlist{box-sizing:border-box !important;padding-bottom:0 !important}
body:not(.phone) #wallbox #phld{right:18% !important}

/* ===== build 16 ===== */
/* hand cards: no yellow border anywhere; the i sits at the bottom right of the card on the phone */
.hand.best,.hand.best:hover{box-shadow:none !important}
body.phone .hand{position:relative}
body.phone .hand > .infob{position:absolute;right:8px;bottom:6px;z-index:3}
/* laptop cards: name, My hand, page, chance, then the tiles; description only from the i button */
body:not(.phone) #adv .hand .besttag,body:not(.phone) #adv .hand .desc2,body:not(.phone) #catalog .hand .desc2{display:none !important}
body:not(.phone) #adv .hand.showinfo .desc2,body:not(.phone) #catalog .hand.showinfo .desc2{display:block !important;flex-basis:100%;margin:2px 0 0 0}
body:not(.phone) #adv .hand .head,body:not(.phone) #catalog .hand .head{display:flex;flex-wrap:wrap;align-items:center;gap:2px 8px}
body:not(.phone) .hand .cap,body:not(.phone) .hand .row .lab{display:none !important}
body:not(.phone) .hand .infob{margin-left:auto;width:22px;height:22px;border-radius:50%;border:1px solid #6b5a8a;background:#3a2a52;color:#f4ecd0;font:700 13px/1 Georgia,serif;padding:0;cursor:pointer}
/* the red and green boxes: soft tints so they blend with the table */
body.phone #rack.zone{background:rgba(200,70,70,.22) !important;border:1px solid rgba(225,120,120,.45) !important}
body.phone #tray.zone{background:rgba(120,205,140,.18) !important;border:1px solid rgba(160,225,175,.45) !important}
/* bottom bar: Menu as wide as the friends chip, Lobby as wide as Hints */
body.phone #phmenu{left:8px !important;width:54px !important}
body.phone #phfr{right:8px !important;width:54px !important;padding:0 !important;text-align:center}
body.phone #phlb{left:66px !important;width:74px !important}
body.phone #phgc{left:144px !important;min-width:58px !important;width:58px !important;padding:0 !important;justify-content:center}
body.phone #phht{right:66px !important;width:74px !important;padding:0 !important;justify-content:center}
/* phone: the meter and "Working out best hands" sit right of the avatar, clear of the Dealer label */
body.phone #best.wk{display:flex !important;flex-direction:column;align-items:center;justify-content:center;gap:6px;margin-left:22px;padding-top:2px;background:none !important;border:0 !important;box-shadow:none !important}
body.phone #best.wk .phlm{display:flex;gap:2px;width:100%;max-width:200px;height:12px}
body.phone #best.wk .phlm i{flex:1;height:100%;border-radius:2px;background:#1c2a22;border:1px solid #2d4a39;box-sizing:border-box}
body.phone #best.wk .phwt{font-size:12px;color:#cfe3d4;white-space:nowrap}
body.phone .opp .oset.ohid{display:none !important}
body.phone .opp .oplus{position:absolute;right:4px;top:2px;z-index:6;background:#1d3b66;color:#fff;border:1px solid #5b86c4;border-radius:8px;font:700 9px/1 system-ui,sans-serif;padding:2px 4px;pointer-events:none}
/* phone: my box no longer flashes / runs a light round its border on my turn (it flickered at the corner of the screen); a steady gold edge instead */
body.phone #mebox.turn{animation:none !important;border-color:#ffd54a !important;box-shadow:0 0 0 1px #ffd54a66 !important}
body.phone #mebox.turn::before,body.phone #mebox.turn::after{animation:none !important;display:none !important}
/* Families button + pop-up; the old row of family tabs is replaced by it */
#phtabs{display:none !important}
#phfam{background:#14516b !important;border:1px solid #6fc3e8 !important;color:#dff6ff !important}
#phfamp{position:fixed;z-index:455;left:8px;right:8px;bottom:46px;max-height:56vh;overflow:auto;background:#0f2419;border:2px solid #6fc3e8;border-radius:14px;box-shadow:0 6px 24px #000d;padding:8px 10px 10px;color:#eaf6ee;font-family:system-ui,sans-serif}
#phfamp .fh{display:flex;align-items:center;justify-content:space-between;padding:0 2px 6px;font-size:14px}
#phfamp .fx{width:30px;height:30px;border-radius:50%;border:1px solid #4d6a57;background:#0a2c1e;color:#f4ecd0;font-size:18px;line-height:1;padding:0}
#phfamp .fg{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px}
#phfamp .fg button{display:flex;justify-content:space-between;align-items:center;gap:6px;text-align:left;min-height:38px;padding:4px 10px;border-radius:10px;border:1px solid #4d6a57;background:#17382a;color:#f4ecd0;font:600 13px system-ui,sans-serif}
#phfamp .fg button small{background:#0a2c1e;border-radius:9px;padding:1px 7px;color:#9fd3a8;font-size:11px}
body:not(.phone) #phfamp{left:50%;right:auto;width:560px;transform:translateX(-50%);bottom:60px}
body:not(.phone) #phfamp .fg{grid-template-columns:repeat(3,minmax(0,1fr))}
body.phone #phpos #phptxt{font-size:10px}
body.phone #phpos button.jm{padding:0 6px !important;font-size:10.5px !important}
/* phone: the My Record panel waits off-screen at the left edge; keep it fully invisible until it is opened so no corner of it can flicker into view */
body.phone:not(.tbshow) #tb{visibility:hidden !important;transition:none !important}

/* ===== build 17 ===== */
/* opponents' shown sets never take layout space: phone and laptop */
body.phone .opp .oset:not(.side){position:absolute;visibility:hidden}
body:not(.phone) .opp{position:relative}
body:not(.phone) .opp .osets{position:absolute;top:6px;bottom:6px;right:calc(var(--th) * .76 + 18px);margin:0;display:flex;flex-direction:column;justify-content:center;align-items:flex-end;gap:2px}
body:not(.phone) .opp .oset{display:inline-flex;gap:1px}
body:not(.phone) .opp .oset:not(.lap){position:absolute;visibility:hidden}
body:not(.phone) .opp .oset.lap{position:static;visibility:visible}
body:not(.phone) .opp .oset .t{--h:var(--oh,14px) !important}
body:not(.phone) .opp .oset.ohid{display:none !important}
body:not(.phone) .opp .oplus{position:absolute;right:calc(var(--th) * .76 + 18px);bottom:2px;font:700 10px system-ui,sans-serif;color:#ffd54a;background:#0009;padding:0 5px;border-radius:6px;z-index:3}
body.phone #hfp{left:0 !important;right:0 !important;width:auto !important;max-width:none !important;box-sizing:border-box;overflow-x:hidden}
body.phone #hfp > *{box-sizing:border-box;max-width:100%}
/* laptop: the description is a floating panel, it takes no space, so the tiles never resize while you read it */
body:not(.phone) #adv .hand,body:not(.phone) #catalog .hand{position:relative}
body:not(.phone) #adv .hand.showinfo .desc2,body:not(.phone) #catalog .hand.showinfo .desc2{position:absolute !important;left:12px;right:12px;top:40px;margin:0 !important;flex-basis:auto !important;z-index:20;background:#2a1f3dF2;border:1px solid #6b5a8a;border-radius:8px;padding:8px 12px;box-shadow:0 6px 18px #000a;pointer-events:none}
body:not(.phone) #adv .hand.showinfo .desc2,body:not(.phone) #catalog .hand.showinfo .desc2{white-space:normal !important;overflow:visible !important;text-overflow:clip !important;height:auto !important;max-height:none !important}

/* ===== build 18 ===== */
/* bottom bar: Menu | Lobby | (All) | Book ........ Hints | friends */
#phbk{display:none;position:fixed;bottom:6px;z-index:260;height:26px;width:50px;padding:0;border-radius:13px;background:#3a2a52;border:1px solid #8a6fb0;color:#f4ecd0;font:600 12px system-ui,sans-serif;cursor:pointer;box-shadow:0 3px 10px #0007}
body.phone.ingame #phbk{display:block}
body.phone #phmenu{left:8px !important;width:46px !important}
body.phone #phlb{left:58px !important;width:56px !important}
body.phone #phgc{left:118px !important;min-width:48px !important;width:48px !important;padding:0 !important}
body.phone #phbk{left:118px}
body.phone.online #phbk{left:170px}
body.phone #phht{right:58px !important;width:70px !important}
body.phone #phfr{right:8px !important;width:46px !important}

/* phone card: no "Your hand" star tag, no tiles-needed counts; the info text takes the freed row */
body.phone #adv .hand .besttag:not(.mjtag),body.phone .hand .tn{display:none !important}
body.phone .hand.showinfo .desc2{display:block !important;flex-basis:100%;width:100%;font-size:12px;margin-top:2px;color:#e8dcc0}
/* my Dealer label sits clear of the yellow border */
body.phone #mebox .mtop{grid-template-columns:14px var(--av,52px) 20px !important}
#phwr{margin-left:6px}
/* opponents' fishing pill */
body.phone .opp .wd.fs{background:#000 !important;color:#ff5252 !important;border-color:#ff5252 !important;white-space:nowrap;width:auto !important;max-width:none !important}

/* build 19: message envelope on the sender's avatar (phone); no chip at the bottom */
body.phone #phdm{display:none !important}
body.phone .opp .fc{position:relative;overflow:visible !important}
.dmenv{position:absolute;top:-9px;left:50%;transform:translateX(-50%);z-index:6;background:#1d3b66;color:#fff;border:1px solid #5b86c4;border-radius:9px;font:700 12px/1 system-ui,sans-serif;padding:2px 6px;box-shadow:0 2px 6px #0009;pointer-events:none}
.dmenv.fl{animation:dmfl .7s steps(1) infinite}

/* build 19 phone: one "i" under the right arrow; the card loses its bottom-right "i" */
body.phone #phinfo{display:inline-block;vertical-align:middle;margin-left:8px;width:24px !important;height:24px !important;border-radius:50% !important;border:1px solid #6b5a8a;background:#3a2a52 !important;color:#f4ecd0;font:700 13px/1 Georgia,serif !important;padding:0 !important}
body.phone .hand > .infob{display:none !important}

/* build 19: Book rows get an "i" with a floating description */
#hfp .hfh{position:relative}
#hfp .hfh .head{display:flex;flex-wrap:wrap;align-items:center;gap:4px 8px}
#hfp .hfh .infob.hfi{margin-left:auto;width:24px;height:24px;border-radius:50%;border:1px solid #6b5a8a;background:#3a2a52;color:#f4ecd0;font:700 13px/1 Georgia,serif;padding:0;cursor:pointer;flex:none}
#hfp .hfh .desc2{display:none}
#hfp .hfh.showinfo .desc2{display:block;position:absolute;left:8px;right:8px;top:38px;z-index:20;background:#2a1f3dF2;border:1px solid #6b5a8a;border-radius:8px;padding:8px 12px;font-size:12px;color:#f1e6c6;box-shadow:0 6px 18px #000a;pointer-events:none;white-space:normal}

#phabout{position:fixed;inset:0;z-index:3000;background:#000b;display:flex;align-items:center;justify-content:center;padding:16px}
#phabout .abx{background:#2a1d3a;border:2px solid #e8c66a;border-radius:16px;max-width:420px;width:100%;padding:16px 18px;color:#f4ecd0;font:14px/1.45 system-ui,sans-serif;text-align:center}
#phabout h3{margin:0 0 8px;color:#e8c66a;font:700 20px Georgia,serif}#phabout p{margin:6px 0}#phabout .abs{font-size:12px;opacity:.8;word-break:break-all}
#phabout button{margin-top:8px;height:36px;padding:0 18px;border-radius:9px;border:1px solid #6b5a8a;background:#3a2a52;color:#f4ecd0;font:600 14px system-ui;cursor:pointer}
.lpabout{text-align:center;margin:6px 0 0;font-size:12px}.lpabout a{color:#9fd3a8}
body.phone .opp .fc > :not(.dmenv){border-radius:50%;overflow:hidden;clip-path:circle(50%)}

/* admin */
#phabout .abr{display:flex;gap:8px;justify-content:center}
#phabout .abx.wide{max-width:min(96vw,760px);max-height:92vh;overflow:auto;text-align:left}
#phabout input{width:100%;box-sizing:border-box;height:36px;border-radius:8px;border:1px solid #6b5a8a;background:#1b1228;color:#f4ecd0;padding:0 10px;font:16px system-ui;margin-top:6px}
#phabout .ade{color:#ffb4a8;text-align:center}#phabout .ads{font-size:12px;opacity:.85;word-break:break-all}
#phabout .adt{overflow-x:auto;margin-top:6px}#phabout table{border-collapse:collapse;font-size:12px;min-width:560px;width:100%}
#phabout th{color:#e8c66a;text-align:left;padding:3px 6px;border-bottom:1px solid #6b5a8a;white-space:nowrap}#phabout td{padding:3px 6px;border-bottom:1px solid #3a2a52;vertical-align:top}
#phabout tr.ev td{border-bottom:1px solid #6b5a8a;font-size:11px;opacity:.9}#phabout summary{cursor:pointer;color:#9fd3a8}
#phabout td,#phabout th{padding:3px 4px}

/* build 22: one tidy line on the phone card: (i)  Name p.15  [My hand] */
body.phone #adv .hand .head,body.phone #catalog .hand.cat .head{display:flex;flex-wrap:nowrap;align-items:center;gap:0 6px;margin-bottom:4px !important}
body.phone .hand .head .hn,body.phone .hand .head .pb{display:none}
body.phone .hand .head #phinfo{order:-1;margin:0 2px 0 0;flex:none}
body.phone .hand .head > b{order:0;min-width:0;white-space:nowrap}
body.phone .hand .head .pgn{order:1;color:#ffd54a;font-size:inherit;font-weight:700;margin-left:-2px;white-space:nowrap;flex:none}
body.phone .hand .head .pickbtn{order:2;margin-left:auto;flex:none;white-space:nowrap}

/* build 23: slightly bigger hands in the carousel (tighter frames), gap overlay stays out of the way */
body.phone #adv .hand,body.phone #catalog .hand{padding:6px 6px !important}
body.phone .hand .fgrp{padding:0 3px 3px !important;border-width:1px !important;border-radius:8px !important}
body.phone .hand .finrow{gap:4px 4px !important}
#phabout.phgap{background:#0000;align-items:flex-start;pointer-events:none}#phabout.phgap .abx{pointer-events:auto;margin-top:80px;background:#241838ee}
#phabout.phgap .abr b{min-width:70px;text-align:center;align-self:center;color:#ffd54a}
body.phone .tgrp{outline-offset:1px}
#phabout.phgap::before{content:"";position:fixed;left:0;right:0;top:0;height:3px;background:#ff4fd8}

/* build 24: the top box sits almost on the top edge, so the carousel card below has room without a scroll bar */
body.phone #felt{padding-top:1px !important}
#phfr .fre{position:absolute;top:-9px;right:-3px;font-size:14px;line-height:1;color:#ffd54a;background:#0a2c1e;border:1px solid #4d6a57;border-radius:8px;padding:1px 3px;animation:dmfl 1.1s infinite}

body.phone .xl{display:none !important}
body.phone .xs{display:inline !important}

#phcp #phfv{display:none;height:150px;overflow:hidden}
#phcp.fv #phfv{display:block}
#phcp.fv .ml,#phcp.fv .qk,#phcp.fv .in{display:none !important}
#phcp.fv .hd button:not(#phcf):not(#phcx){display:none !important}
#phcp.solo #phcf{display:none !important}
#phcp #phcf{font-weight:700}
#phfr.arr,#phgc.arr{animation:dmfl 1.1s infinite;border-color:#ffd54a !important}

#phcp #phet{display:none;height:56px;overflow:hidden}
#phcp.em #phet{display:block}
#phcp.em .ml,#phcp.em .qk,#phcp.fv #phet{display:none !important}
#phcp.em.fv #phet{display:none !important}
#phcp .in #phce{background:#3a2a52 !important;color:#f4ecd0;padding:0 12px !important;font-size:18px}

#phcp .ml{max-height:104px !important}
'''
JS = r'''/* (c) 2026 Chris B (Mag00711@gmail.com). All rights reserved.
   Phone layout for the web version (see phone.css). Switches itself on at 600 px wide or narrower, only on the game table page. */
(function () {
  var D = document, R = D.documentElement, MAXW = 600, on = false;
  function $(i) { return D.getElementById(i); }
  function store(k, v) { try { if (v === undefined) { return localStorage.getItem(k); } localStorage.setItem(k, v); } catch (e) {} return null; }
  function buzz(ms) { try { if (navigator.vibrate) { navigator.vibrate(ms); } } catch (e) {} }

  /* ---------- sizes ---------- */
  var BIG = store('mjphone.big') === '1';
  function cols() { return BIG ? 5 : 7; }
  function sizeTiles() {
    var w = window.innerWidth, h = window.innerHeight, gap = 2, avail = w - 12 - 8, c = cols(), T = BIG ? 4 : 3;
    var cw = (avail - (c - 1) * gap) / c, th = Math.floor(cw / 0.76) - 1;
    var me = $('mebox'), o1 = D.querySelector('#opps .opp'), meH = me ? me.offsetHeight : 70, bandH = o1 ? o1.offsetHeight * 2 + 8 : 190;
    var minHands = h < 700 ? 156 : 176, room = h - meH - bandH - 44 - minHands - 12;
    th = Math.max(30, Math.min(th, Math.floor(h * (BIG ? 0.11 : 0.085)), Math.floor((room - 34) / (T + 0.15))));
    /* three permanent lines: my tiles take as many lines as they need from the top, the Locked box gets the rest from the bottom */
    var nr = D.querySelectorAll('#rack .rt').length, rr = Math.max(1, Math.ceil(nr / c)), tr = Math.max(1, T - rr);
    R.style.setProperty('--av', (h < 700 ? 44 : (h < 780 ? 50 : 56)) + 'px');
    R.style.setProperty('--pth', th + 'px');
    R.style.setProperty('--pcols', c);
    R.style.setProperty('--prows', rr);
    R.style.setProperty('--trows', tr);
  }

  /* ---------- top bar and side menu ---------- */
  function menuBtn(label, fn, keep) {
    var b = D.createElement('button'); b.textContent = label;
    b.onclick = function () { if (!keep) { D.body.classList.remove('pmenu'); } fn(); };
    return b;
  }
  function setT(e, t) { if (e && e.textContent !== t) { e.textContent = t; } }
  function toast(t) { var e = $('thtoast'); if (!e) { return; } e.textContent = t; e.classList.add('on'); setTimeout(function () { e.classList.remove('on'); }, 4500); }
  /* ---------- first time on a phone: Light mode on, Hints off (can be changed later in the menu) ---------- */
  function phoneDefaults() {
    try {
      if (!window.S || !S.opts || localStorage.getItem('mjphone.init')) { return; }
      localStorage.setItem('mjphone.init', '1');
      if (S.opts.hint && window.aidsToggle) { window.aidsToggle(); }
    } catch (e) {}
  }
  /* ---------- first visit: a one-time tip about Add to Home Screen (full screen, no address bar); the menu keeps the button ---------- */
  var tipShown = false;
  function tip() {
    if (tipShown || window.innerWidth > 600) { return; } tipShown = true;
    try {
      var m = parent.MJ; if (!m || (m.standalone && m.standalone()) || localStorage.getItem('mjphone.tip')) { return; }
      var ios = /iPhone|iPad|iPod/.test(navigator.userAgent);
      var d = D.createElement('div'); d.id = 'phtip';
      d.innerHTML = '<b>Tip: full screen</b><span>' + (ios ? 'Tap the Share button in Safari, then Add to Home Screen. The game then opens like an app with no address bar.' : 'Install this game as an app so it opens full screen with no address bar. You can also do it any time from the menu.') + '</span><div><button id="phtipgo">' + (ios ? 'OK' : 'Install') + '</button><button id="phtipx">Not now</button></div>';
      D.body.appendChild(d);
      var done = function () { try { localStorage.setItem('mjphone.tip', '1'); } catch (e) {} d.remove(); };
      $('phtipgo').onclick = function () { if (!ios) { m.install(); } done(); };
      $('phtipx').onclick = done;
    } catch (e) {}
  }
  var fsTried = false;
  function fullOnTap() {
    if (fsTried || window.innerWidth > 600) { return; } fsTried = true;
    try { if (parent.MJ && !(parent.MJ.standalone && parent.MJ.standalone())) { parent.MJ.goFull(); } } catch (e) {}
  }
  D.addEventListener('pointerup', fullOnTap, { capture: true, once: true });
  setTimeout(tip, 2500);
  function build() {
    if ($('phbar')) { return; }
    var bar = D.createElement('div'); bar.id = 'phbar';
    bar.innerHTML = '<button id="phmenu" aria-label="Menu">☰</button><div class="phgap" id="phgap"></div><div id="phchat"></div>';
    D.body.insertBefore(bar, D.body.firstChild);
    var back = D.createElement('div'); back.id = 'phback'; D.body.appendChild(back);
    D.body.appendChild($('phmenu'));
    $('phmenu').onclick = function () { D.body.classList.toggle('pmenu'); };
    back.onclick = function () { D.body.classList.remove('pmenu'); };
    var lt = $('ltools'); if (lt) { $('phgap').appendChild(lt); }
    var ch = $('chat'); if (ch) { $('phchat').appendChild(ch); }
    var pos = D.createElement('div'); pos.id = 'phpos'; var adv = $('adv');
    if (adv && adv.parentNode) { adv.parentNode.insertBefore(pos, adv); }

    var sc = $('sidecol'), x = D.createElement('div'); x.id = 'phextra';
    x.innerHTML = '<h4>MORE</h4>';
    x.appendChild(menuBtn('My record', function () { if (window.__tbShow) { window.__tbShow(); } }));
    x.appendChild(menuBtn('Book', function () { var t = $('hftab'); if (t) { t.click(); } }));
    x.appendChild(menuBtn('Game help', function () { if (window.openGuide) { window.openGuide('use'); } }));
    x.appendChild(menuBtn('Full screen gap', function () { window.mjGap(); }));
    x.appendChild(menuBtn('About', function () { window.mjAbout(); }));
    var bb = menuBtn(BIG ? 'Tiles: large' : 'Tiles: normal', function () {
      BIG = !BIG; store('mjphone.big', BIG ? '1' : '0'); bb.textContent = BIG ? 'Tiles: large' : 'Tiles: normal'; sizeTiles(); }, true);
    x.appendChild(bb);
    var M = function () { try { return parent.MJ; } catch (e) { return null; } };
    x.appendChild(menuBtn('Install app', function () {
      var r = M() && M().install(); var m = { ios: 'On iPhone: tap the Share button in Safari, then Add to Home Screen.', installed: 'Already installed as an app.', manual: 'Open your browser menu and choose Install app, or Add to Home screen.', prompted: '' }[r] || '';
      if (m) { toast(m); } }));
    x.appendChild(menuBtn('Multiplayer lobby', function () { D.body.classList.remove('pmenu'); lobbyGo(); }));
    x.appendChild(menuBtn('Friends', function () { if (M() && M().friends) { M().friends.open(); } }));
    x.appendChild(menuBtn('Send problem report', function () { if (M()) { M().report(); toast('A report file was saved to your downloads. Please send it to Chris.'); } }));
    x.appendChild(menuBtn('Main menu (leave game)', function () {
      if (window.confirm('Leave this game and go back to the start? Your records are kept.')) { try { parent.localStorage.removeItem('mjlast'); } catch (e) {} var m = M(); if (m) { m.mainMenu(); } }
    }));
    x.appendChild(menuBtn('Save records', function () { if (M()) { M().backup(); toast('Backup file saved to your downloads.'); } }));
    x.appendChild(menuBtn('Restore records', function () { if (M()) { M().restore(); } }));
    var sw = $('swrows'); if (sw) { var h = D.createElement('h4'); h.textContent = 'TILES'; x.appendChild(h); while (sw.firstChild) { x.appendChild(sw.firstChild); } }
    if (sc) { sc.appendChild(x); }
    /* Quit, Restart and Full screen sit at the very top of the drawer; they open the same safe confirm box as on the computer */
    if (sc) {
      var q = D.createElement('div'); q.id = 'phqr';
      var qb = function (txt, cls, fn) { var b = D.createElement('button'); b.textContent = txt; b.className = cls; b.onclick = function () { D.body.classList.remove('pmenu'); fn(); }; q.appendChild(b); };
      var ask = function (k) { try { window.menuOpen(); window.QCONF = k; window.renderCtl(); } catch (e) {} };
      qb('\u23FB Quit', 'qb', function () { ask(1); });
      qb('\u21BB Restart', 'rb', function () { ask(2); });
      qb('\u26F6 Full screen', 'fb', function () { var m = M(); if (m && m.goFull) { m.goFull(); } else { var f = $('mfull'); if (f) { f.click(); } } });
      sc.insertBefore(q, sc.firstChild);
    }
    D.addEventListener('click', function (e) { if (e.target.closest && e.target.closest('#menubtn')) { D.body.classList.remove('pmenu'); } }, true);   // Settings opens above the drawer, so close the drawer first
  }

  /* ---------- which hand card is showing ---------- */
  var cur = '', holdUntil = 0;
  var cardInfo;
  function nameOf(card) { var b = card && card.querySelector('.pickbtn'); return b ? b.getAttribute('data-n') : ''; }
  var advBusy = false;
  function keepCard() {                              // the list is rebuilt after every turn: stay on the same hand
    if (!on || advBusy || Date.now() < holdUntil) { return; }
    var hl = listEl(); if (!hl || !cur) { updatePos(); return; }
    var c = cardInfo(); if (c && nameOf(c.cards[c.i]) === cur) { updatePos(); return; }
    var cards = hl.querySelectorAll('.hand');
    for (var i = 0; i < cards.length; i++) {
      if (nameOf(cards[i]) === cur) { advBusy = true; hl.style.scrollSnapType = 'none'; hl.scrollLeft = i * (c ? c.st : hl.clientWidth + 10); hl.style.scrollSnapType = ''; advBusy = false; break; }
    }
    updatePos();
  }

  /* ---------- slide along the rack: enlarged tile above the finger, up = discard, down = lock ---------- */
  var G = null, pv = null, sheet = null, lastTap = 0;
  function tileEls(zone) { return D.querySelectorAll('#' + zone + ' .rt'); }
  function nearest(zone, x, y) {
    var best = null, bd = 1e12, els = tileEls(zone);
    for (var i = 0; i < els.length; i++) {
      var r = els[i].getBoundingClientRect();
      var dx = Math.max(0, Math.abs(x - (r.left + r.width / 2)) - r.width / 2), dy = Math.max(0, Math.abs(y - (r.top + r.height / 2)) - r.height / 2);
      var d = dx * dx + dy * dy * 0.6; if (d < bd) { bd = d; best = els[i]; }
    }
    return best;
  }
  function codeOf(el) {
    try { var f = find(+el.getAttribute('data-id')); return f ? L[f.z][f.i].c : null; } catch (e) { return null; }
  }
  function rect(id) { var e = $(id); return e ? e.getBoundingClientRect() : null; }
  function mkPreview() {
    if (pv) { return pv; }
    pv = D.createElement('div'); pv.id = 'phpv'; D.body.appendChild(pv); return pv;
  }
  function showPreview(el, x, y, label, kind) {
    var c = codeOf(el); if (!c) { return; }
    var p = mkPreview(), h = Math.round(Math.min((G && G.drag) ? 84 : 150, window.innerWidth * 0.34)), w = Math.round(h * 0.8);
    if (p.getAttribute('data-c') !== c + '|' + h) { p.innerHTML = tl(c, h) + '<div class="pvl"></div>'; p.setAttribute('data-c', c + '|' + h); }
    setT(p.querySelector('.pvl'), label || '');
    p.className = kind || ''; p.style.display = 'block';
    var left = Math.max(6, Math.min(window.innerWidth - (w + 24) - 6, x - (w + 24) / 2));
    var rr = rect('rack'), top = (G && G.drag) ? Math.max(44, y - h - 26) : Math.max(46, (rr ? rr.top : y) - h - 64);
    p.style.left = left + 'px'; p.style.top = top + 'px';
  }
  function hidePreview() { if (pv) { pv.style.display = 'none'; } }
  function mark(el) {
    var o = D.querySelectorAll('.rt.sel'); for (var i = 0; i < o.length; i++) { if (o[i] !== el) { o[i].classList.remove('sel'); } }
    if (el) { el.classList.add('sel'); }
  }
  function zoneOf(x, y) {                           // where the finger is, compared with the two rows of tiles
    var rk = rect('rack'), tr = rect('tray'); if (!rk || !tr) { return 'rack'; }
    if (y < rk.top - ((G && G.drag) ? 4 : 18)) { return 'up'; }
    if (y <= rk.bottom + 4) { return 'rack'; }
    if (y <= tr.bottom + 2) { return 'tray'; }
    return 'down';
  }
  function modeNow() {
    if (G.re) { return 'reorder'; }
    var z = zoneOf(G.x, G.y), o = G.origin, turn = !!(S && S.canDiscard);
    if (z === 'up') { return turn ? 'discard' : 'wait'; }
    if (o === 'rack') { return (z === 'tray' || z === 'down') ? 'lock' : 'pick'; }
    return (z === 'rack') ? 'unlock' : (z === 'tray' ? 'pick' : (z === 'down' ? 'pick' : 'pick'));
  }
  var LABEL = { reorder: '', discard: 'Release to DISCARD', lock: 'Release to LOCK', unlock: 'Release to UNLOCK', wait: 'Not your turn yet', pick: '' };
  /* sliding a tile sideways (only when Sort tiles auto is off) puts it where you let go, in the same row */
  function insMark() {
    var m = D.getElementById('phins');
    if (!G || !G.re) { if (m) { m.remove(); } return; }
    var z = D.getElementById(G.origin), id = +G.el.getAttribute('data-id'), ks = [], all = z ? z.querySelectorAll('.rt') : [];
    for (var i = 0; i < all.length; i++) { if (+all[i].getAttribute('data-id') !== id) { ks.push(all[i]); } }
    var ix = window.indexIn ? window.indexIn(G.origin, G.x, id) : 0, ref = ks[Math.min(ix, ks.length - 1)]; if (!ref) { return; }
    var r = ref.getBoundingClientRect(), x = ix < ks.length ? r.left - 1 : r.right + 1;
    if (!m) { m = D.createElement('div'); m.id = 'phins'; D.body.appendChild(m); }
    m.style.cssText = 'position:fixed;z-index:40;width:3px;border-radius:2px;background:#ffd54a;pointer-events:none;left:' + (x - 1) + 'px;top:' + r.top + 'px;height:' + r.height + 'px';
  }
  function refresh() {
    var m = modeNow();
    if (m !== G.mode) { if (m !== 'pick') { buzz(12); } G.mode = m; }
    var bc = D.body.classList; bc.toggle('phz-discard', G.drag && m === 'discard'); bc.toggle('phz-lock', G.drag && (m === 'lock'));
    bc.toggle('phz-unlock', G.drag && m === 'unlock'); bc.toggle('phdrag', !!G.drag);
    if (m === 'pick' && !G.drag) {
      var el = nearest(G.origin, G.x, G.y); if (el) { G.el = el; }
    }
    mark(G.el);
    if (G.el) { showPreview(G.el, G.x, G.y, LABEL[m], m); }
    insMark();
  }
  function onDown(e) {
    if (!on || e.pointerType === 'mouse' || !S || (S.swap && S.swap.pick)) { return; }
    var inRack = e.target.closest && e.target.closest('#rack'), inTray = e.target.closest && e.target.closest('#tray');
    if (!inRack && !inTray) { return; }
    closeSheet();
    var origin = inTray ? 'tray' : 'rack', el = nearest(origin, e.clientX, e.clientY); if (!el) { return; }
    e.preventDefault(); e.stopPropagation();
    G = { origin: origin, x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, t0: Date.now(), el: el, mode: 'pick', moved: false, id: e.pointerId };
    // the game redraws the rack now and then: without this the finger's events go to a tile that no longer exists and the drag never ends
    try { D.body.setPointerCapture(e.pointerId); } catch (x) {}
    refresh();
  }
  function onMove(e) {
    if (!G || e.pointerId !== G.id) { return; }
    e.preventDefault(); e.stopPropagation();
    G.x = e.clientX; G.y = e.clientY;
    if (Math.abs(G.x - G.x0) + Math.abs(G.y - G.y0) > 9) { G.moved = true; }
    // a mostly-up-or-down pull picks the tile up: it then follows the finger and is dropped on the board (discard) or the Locked row (lock)
    if (!G.drag && Math.abs(G.y - G.y0) > 14 && Math.abs(G.y - G.y0) > Math.abs(G.x - G.x0) * 0.8) { G.drag = true; buzz(10); }
    if (!G.drag && !G.re && Math.abs(G.x - G.x0) > 14 && Math.abs(G.x - G.x0) > Math.abs(G.y - G.y0) * 1.2) {
      if (S && !S.opts.autosort) { G.re = true; G.drag = true; buzz(10); }
      else if (!G.warned && S && S.opts.autosort) { G.warned = true; toast('Turn off Sort tiles to arrange them by hand'); }
    }
    refresh();
  }
  function onUp(e) {
    if (!G || e.pointerId !== G.id) { return; }
    e.preventDefault(); e.stopPropagation();
    var g = G; G = null; hidePreview(); mark(null); clearZones();
    lastTap = Date.now();
    if (g.re) {
      try { var f0 = window.find(+g.el.getAttribute('data-id')), ix0 = window.indexIn(g.origin, g.x, +g.el.getAttribute('data-id'));
        if (f0 && f0.z === g.origin) { var o0 = L[f0.z].splice(f0.i, 1)[0]; L[f0.z].splice(Math.min(ix0, L[f0.z].length), 0, o0); window.renderRack(); window.saveLayout(); } } catch (x) {}
      buzz(15); return;
    }
    if (!g.moved && Date.now() - g.t0 < 450) { toggleSel(g.el); return; }     // a plain tap: buttons instead
    var id = +g.el.getAttribute('data-id');
    if (g.mode === 'discard') { buzz(25); discardTile(id); }
    else if (g.mode === 'lock' || g.mode === 'unlock') { buzz(25); stage(id); }
  }
  function clearZones() { D.body.classList.remove('phz-discard', 'phz-lock', 'phz-unlock', 'phdrag'); var m = D.getElementById('phins'); if (m) { m.remove(); } }
  function onCancel(e) { if (G && e.pointerId === G.id) { G = null; hidePreview(); mark(null); clearZones(); } }

  /* ---------- tap on a tile: a big picture with Discard and Lock buttons (the fallback to sliding) ---------- */
  function closeSheet() { if (sheet) { sheet.remove(); sheet = null; mark(null); } }
  function openSheet(el) {
    closeSheet(); var c = codeOf(el); if (!c) { return; }
    var id = +el.getAttribute('data-id'), locked = !!el.closest('#tray'), turn = !!(S && S.canDiscard);
    sheet = D.createElement('div'); sheet.id = 'phsheet';
    var h = Math.round(Math.min(140, window.innerWidth * 0.3));
    sheet.innerHTML = '<div class="shc">' + tl(c, h) + '</div><div class="shb"></div><div class="shx">tap anywhere else to close</div>';
    var bx = sheet.querySelector('.shb');
    var d = D.createElement('button'); d.textContent = turn ? 'Discard' : 'Not your turn'; d.disabled = !turn; d.className = 'd';
    d.onclick = function () { closeSheet(); discardTile(id); };
    var l = D.createElement('button'); l.textContent = locked ? 'Unlock' : 'Lock'; l.className = 'l';
    l.onclick = function () { closeSheet(); stage(id); };
    bx.appendChild(d); bx.appendChild(l);
    D.body.appendChild(sheet); mark(el);
  }
  D.addEventListener('pointerdown', function (e) { if (sheet && !(e.target.closest && e.target.closest('#phsheet')) && !(e.target.closest && e.target.closest('#rack,#tray'))) { closeSheet(); } }, true);
  D.addEventListener('pointerdown', onDown, true);
  D.addEventListener('pointermove', onMove, { capture: true, passive: false });
  D.addEventListener('pointerup', onUp, true);
  D.addEventListener('pointercancel', onCancel, true);
  D.addEventListener('click', function (e) {          // the game's own tap and click handling is replaced on phones
    if (on && e.target.closest && e.target.closest('.rt') && !(S && S.swap && S.swap.pick)) { e.stopPropagation(); e.preventDefault(); }
  }, true);
  D.addEventListener('contextmenu', function (e) { if (on && e.target.closest && e.target.closest('.rt')) { e.preventDefault(); e.stopPropagation(); } }, true);

  /* ---------- your turn: a buzz, and a flash in the page title if you are looking elsewhere ---------- */
  var wasTurn = false, title0 = '';
  function turnWatch() {
    var t = !!(S && S.canDiscard && S.phase === 'play');
    if (t && !wasTurn) {
      buzz([30, 40, 30]);
      try { if (parent.document.hidden || !parent.document.hasFocus()) { if (!title0) { title0 = parent.document.title; } parent.document.title = '▶ Your turn'; } } catch (e) {}
    }
    if (!t || !(parent.document.hidden)) { try { if (title0 && !parent.document.hidden) { parent.document.title = title0; title0 = ''; } } catch (e) {} }
    wasTurn = t;
  }

  /* ---------- keep the screen awake while playing ---------- */
  var lock = null;
  function wake() {
    try {
      if (!navigator.wakeLock || lock || parent.document.hidden) { return; }
      navigator.wakeLock.request('screen').then(function (l) { lock = l; l.addEventListener('release', function () { lock = null; }); }).catch(function () {});
    } catch (e) {}
  }
  D.addEventListener('pointerdown', wake, true);
  try { parent.document.addEventListener('visibilitychange', function () { lock = null; if (on) { wake(); } }); } catch (e) {}

  function check() {
    var game = !!$('felt');
    var p = game && window.innerWidth <= MAXW;
    if (p && !on) { on = true; build(); D.body.classList.add('phone'); }
    else if (!p && on) { on = false; D.body.classList.remove('phone'); D.body.classList.remove('pmenu'); closeSheet(); hidePreview(); }
    if (on) { sizeTiles(); keepCard(); turnWatch(); phoneDefaults(); phoneWords(); autoPick(); }
    if (game) { extras(); if (!on) { updatePos(); } }
    var lv = $('lpver'); if (lv && lv.textContent && lv.textContent.indexOf('web build') < 0) { lv.textContent += ' \u00B7 web build 42'; }
    liteWatch(); hostNote();
  }
  var lastW = window.innerWidth;
  window.addEventListener('resize', function () {
    var a = D.activeElement;      // the on-screen keyboard only changes the height: keep the layout still while a text box is being typed in
    if (a && /^(INPUT|TEXTAREA)$/.test(a.tagName) && window.innerWidth === lastW) { return; }
    lastW = window.innerWidth; check();
  });
  window.addEventListener('orientationchange', function () { setTimeout(check, 250); });
  setInterval(check, 500);
  if (D.readyState === 'loading') { D.addEventListener('DOMContentLoaded', check); } else { setTimeout(check, 0); }
  /* =================== build 9 =================== */
  /* ---------- hands: one at a time, family tabs, arrows, keyboard ---------- */
  function listEl() {
    var a = D.querySelector('#adv .handlist'); if (a && a.offsetHeight && a.querySelector('.hand')) { return a; }
    var c = $('catalog'); if (c && c.offsetHeight && c.querySelector('.hand')) { return c; }
    return null;
  }
  cardInfo = function () {
    var hl = listEl(); if (!hl) { return null; }
    var cards = hl.querySelectorAll('.hand'); if (!cards.length) { return null; }
    var st = cards.length > 1 ? (cards[1].offsetLeft - cards[0].offsetLeft) : hl.clientWidth;
    if (!(st > 20)) { st = hl.clientWidth + 10; }
    var i = Math.max(0, Math.min(cards.length - 1, Math.round(hl.scrollLeft / st)));
    return { hl: hl, cards: cards, i: i, st: st, cat: hl.id === 'catalog' };
  };
  function goTo(i) {
    var c = cardInfo(); if (!c) { return; }
    i = Math.max(0, Math.min(c.cards.length - 1, i));
    try { c.hl.scrollTo({ left: i * c.st, behavior: 'smooth' }); } catch (e) { c.hl.scrollLeft = i * c.st; }
    setTimeout(updatePos, 350);
  }
  function stepBy(d) { var c = cardInfo(); if (c) { goTo(c.i + d); return true; } return false; }
  function families(c) {
    var out = [], n = 0, els = $('catalog').querySelectorAll('h2.grp, .hand');
    for (var k = 0; k < els.length; k++) {
      if (els[k].tagName === 'H2') { out.push({ name: (els[k].textContent || '').replace(/\s+/g, ' ').trim(), at: n }); } else { n++; }
    }
    return out.filter(function (f, k) { return f.name && (k === out.length - 1 || out[k + 1].at > f.at); });
  }
  function shortName(s) { return s.replace(/\s*[\u00B7(].*$/, '').replace(/^\d+\s*[-.:]?\s*/, '').slice(0, 22); }
  function ensurePos() {
    var p = $('phpos'); if (!p) { var ad = $('adv'); if (!ad || !ad.parentNode) { return null; } p = D.createElement('div'); p.id = 'phpos'; ad.parentNode.insertBefore(p, ad); }
    if (!$('phprev')) {
      p.innerHTML = '<button id="phprev" aria-label="Previous hand">◀</button><span id="phptxt"></span><button id="phnext" aria-label="Next hand">▶</button>';
      $('phprev').onclick = function () { stepBy(-1); }; $('phnext').onclick = function () { stepBy(1); };
    }
    if (on && !$('phinfo')) {
      var ib = D.createElement('button'); ib.id = 'phinfo'; ib.className = 'infob'; ib.textContent = 'i'; ib.setAttribute('aria-label', 'About this hand');
      ib.onclick = function (ev) {
        ev.stopPropagation(); var c = cardInfo(); if (!c) { return; }
        var card = c.cards[c.i], was = card.classList.contains('showinfo');
        for (var q = 0; q < c.cards.length; q++) { c.cards[q].classList.remove('showinfo'); }
        if (!was) { card.classList.add('showinfo'); }
      };
      p.appendChild(ib);
    }
    return p;
  }
  var tabSig = '';
  function updatePos() {
    var p = ensurePos(), c = cardInfo(); if (!p) { return; }
    var tb = $('phtabs'); if (!tb) { tb = D.createElement('div'); tb.id = 'phtabs'; }
    if (!c) { setT($('phptxt'), ''); if (tb.parentNode) { tb.remove(); } return; }
    var tgt = c.cat ? $('catalog') : $('adv');
    if (c.cat) { if (tb.nextSibling !== p) { tgt.parentNode.insertBefore(tb, tgt); } if (p.nextSibling !== tgt) { tgt.parentNode.insertBefore(p, tgt); } }
    else { if (tb.parentNode) { tb.remove(); } if (p.nextSibling !== tgt) { tgt.parentNode.insertBefore(p, tgt); } }
    if (!c.cat && !FAMMAP) { loadFam(); }
    var fam0 = famOfCard(c); setT($('phptxt'), (on ? '' : 'Hand ') + (c.i + 1) + (on ? ' / ' : ' of ') + c.cards.length + (c.cat ? '' : (on ? '' : ', best first')) + (fam0 ? ' \u00B7 ' + fam0 : ''));
    cur = nameOf(c.cards[c.i]);
    if (on) { var hd0 = c.cards[c.i].querySelector('.head'), ib0 = $('phinfo'); if (ib0 && hd0 && ib0.parentNode !== hd0) { hd0.appendChild(ib0); } }
    if (on) { var sh = c.hl.querySelectorAll('.hand.showinfo'); for (var z = 0; z < sh.length; z++) { if (sh[z] !== c.cards[c.i]) { sh[z].classList.remove('showinfo'); } } }
    if (on) { var bx = c.cat ? $('catalog') : $('adv'), hh = Math.max(110, Math.floor((bx ? bx.clientHeight : window.innerHeight - c.hl.getBoundingClientRect().top - 12) - 42)); var ht = Math.max(26, parseFloat(R.style.getPropertyValue('--pth')) || 30); R.style.setProperty('--hth', ht + 'px'); }
    if (c.cat) {
      var fam = families(c), sig = fam.map(function (f) { return f.name + f.at; }).join('|');
      if (sig !== tabSig) {
        tabSig = sig; tb.innerHTML = '';
        fam.forEach(function (f) { var b = D.createElement('button'); b.textContent = shortName(f.name); b.setAttribute('data-at', f.at); b.onclick = function () { goTo(f.at); }; tb.appendChild(b); });
      }
      var act = null, bs = tb.children;
      for (var k = 0; k < bs.length; k++) { var on1 = +bs[k].getAttribute('data-at') <= c.i; if (on1) { act = bs[k]; } bs[k].classList.remove('on'); }
      if (act) { act.classList.add('on'); try { var l = act.offsetLeft - tb.clientWidth / 2 + act.offsetWidth / 2; tb.scrollLeft = l; } catch (e) {} }
    }
  }
  D.addEventListener('keydown', function (e) {
    if (e.altKey || e.ctrlKey || e.metaKey) { return; }
    var t = e.target && e.target.tagName; if (t === 'INPUT' || t === 'TEXTAREA' || t === 'SELECT') { return; }
    if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { if (stepBy(e.key === 'ArrowRight' ? 1 : -1)) { e.preventDefault(); } }
  });
  D.addEventListener('scroll', function (e) { var t = e.target; if (t && (t.id === 'catalog' || (t.classList && t.classList.contains('handlist')))) { updatePos(); } }, true);


  /* ---------- tap tiles to pick them (up to four), then one button: Lock them all, or Discard a single tile ---------- */
  var SEL = [], bar = null, pressT = 0, pressXY = [0, 0];
  function selFind(id) { for (var i = 0; i < SEL.length; i++) { if (SEL[i] === id) { return i; } } return -1; }
  function inTray(id) { return !!D.querySelector('#tray .rt[data-id="' + id + '"]'); }
  function toggleSel(el) {
    var id = +el.getAttribute('data-id'), k = selFind(id);
    if (k >= 0) { SEL.splice(k, 1); }
    else {
      var locked = inTray(id);
      if (locked || (SEL.length && inTray(SEL[0]))) { SEL = []; }
      if (SEL.length < 4 || locked) { SEL.push(id); } else { toast('Four tiles at most: lock these first.'); }
    }
    buzz(8); selRefresh();
  }
  function selClear() { SEL = []; selRefresh(); }
  function selRefresh() {
    var all = D.querySelectorAll('#rack .rt, #tray .rt'), alive = {}, i;
    for (i = 0; i < all.length; i++) { var id = +all[i].getAttribute('data-id'); alive[id] = 1; all[i].classList.toggle('psel', selFind(id) >= 0); }
    SEL = SEL.filter(function (x) { return alive[x]; });
    if (!bar) {
      bar = D.createElement('div'); bar.id = 'phact'; D.body.appendChild(bar);
    }
    if (!SEL.length) { if (bar.className || bar.getAttribute('data-k') !== '') { bar.className = ''; bar.innerHTML = ''; bar.setAttribute('data-k', ''); } return; }
    var locked = inTray(SEL[0]), turn = !!(S && S.canDiscard && !S.paused), key = SEL.join(',') + (locked ? 'u' : '') + (turn ? 't' : '');
    if (bar.getAttribute('data-k') !== key) {
      bar.setAttribute('data-k', key); bar.innerHTML = '';
      var mk = function (txt, cls, fn, dis) { var b = D.createElement('button'); b.textContent = txt; b.className = cls || ''; b.disabled = !!dis; b.onclick = fn; bar.appendChild(b); };
      if (locked) { mk('Unlock', 'l', function () { var id = SEL[0]; selClear(); window.stage(id); }); }
      else {
        if (SEL.length === 1) { mk(turn ? 'Discard' : 'Not your turn', 'd', function () { var id = SEL[0]; selClear(); window.discardTile(id); }, !turn); }
        mk(SEL.length === 1 ? 'Lock' : 'Lock ' + SEL.length + ' tiles', 'l', function () { lockSel(); });
      }
      mk('\u2715', 'x', selClear);
    }
    bar.className = 'on';
    var rk = rect('rack') || rect('tray'); if (rk) { bar.style.bottom = Math.max(4, window.innerHeight - rk.top + 4) + 'px'; }
  }
  function lockSel() {
    var ids = SEL.slice(), codes = {};
    ids.forEach(function (id) { var e = D.querySelector('#rack .rt[data-id="' + id + '"]'); codes[id] = e ? codeOf(e) : ''; });
    ids.sort(function (a, b) { return (window.ORD[codes[a]] || 0) - (window.ORD[codes[b]] || 0); });
    SEL = []; ids.forEach(function (id) { window.stage(id); }); buzz(15); selRefresh();
  }
  D.addEventListener('pointerdown', function (e) { pressT = Date.now(); pressXY = [e.clientX, e.clientY]; }, true);
  D.addEventListener('click', function (e) {                // laptop: a plain click picks a tile (right-click still discards, click and hold still locks)
    if (on || !e.target.closest || e.button !== 0) { return; }
    var el = e.target.closest('#rack .rt, #tray .rt'); if (!el) { return; }
    if (Date.now() - pressT > 450 || Math.abs(e.clientX - pressXY[0]) + Math.abs(e.clientY - pressXY[1]) > 8) { return; }
    if (S && S.swap && S.swap.pick) { return; }
    toggleSel(el);
  }, false);
  /* the Best now box jumps to that hand in the carousel (works on tap, and does not depend on what is chosen) */
  var lastBest = 0;
  /* the hand named in the Best now box is not always the first card: use its own index */
  function bestCard(c) {
    var m = D.querySelector('#best [data-i]');
    if (m) { var k = m.getAttribute('data-b') || m.getAttribute('data-i'); for (var i = 0; i < c.cards.length; i++) { if (c.cards[i].getAttribute('data-idx') === k) { return c.cards[i]; } } }
    return c.cards[0];
  }
  function jumpBest() {
    if (Date.now() - lastBest < 400) { return; } lastBest = Date.now();
    var c = cardInfo(); if (!c || c.cat) { return; }
    jumpCard(bestCard(c));
  }
  function onBest(e) { if (e.target.closest && e.target.closest('#best') && (e.type === 'click' || e.pointerType === 'touch')) { jumpBest(); } }
  D.addEventListener('click', onBest, true);
  D.addEventListener('pointerup', onBest, true);

  /* ---------- Hints on: the best hand is picked for you at the start; if a different hand later becomes the best, the Best now box flashes ---------- */
  var APK = -1, lastHint = null;
  function autoPick() {
    if (!on || !window.S || !S.opts) { return; }
    var hint = !!S.opts.hint, best = $('best');
    if (hint !== lastHint) { if (hint) { APK = -1; } lastHint = hint; }
    if (!hint || S.phase !== 'play' || S.auto) { if (best) { best.classList.remove('stale'); } return; }
    var first = D.querySelector('#adv .handlist .hand .pickbtn'), bn = first ? first.getAttribute('data-n') : '';
    if (S.playing && S.playing.n) { if (best) { best.classList.toggle('stale', !!bn && bn !== S.playing.n); } return; }
    if (best) { best.classList.remove('stale'); }
    if (APK !== S.hand_no && first && !S.think && S.hands) { APK = S.hand_no; try { window.pickHand(first); } catch (e) {} }
  }

  /* ---------- add someone you are playing with as a friend, right at the table (a private note the chat carries, never shown as text) ---------- */
  var FQ = {}, fqBox = null, friendNames = {};
  function isFriend(name) { var f = FR(); try { return f && f.list().some(function (x) { return (x.name || '').toLowerCase() === name.toLowerCase(); }); } catch (e) { return false; } }
  function friendAsk(name) {
    var f = FR(); if (!f || !window.py_net || !name) { return; }
    window.py_net('chat', '\u0001FQ|' + f.id + '|' + (f.name || ME()), name); toast('Friend request sent to ' + name + '.');
  }
  function friendScan() {
    var f = FR(); if (!f || !window.S || !S.chat) { return; }
    var me = ME();
    S.chat.forEach(function (m) {
      var x = String(m.x || ''); if (x.charAt(0) !== '\u0001' || m.to !== me || m.n === me) { return; }
      var key = m.n + '|' + x; if (FQ[key]) { return; } FQ[key] = 1;
      var a = x.slice(1).split('|');
      if (a[0] === 'FA' && a[1]) { f.add(a[1], a[2] || m.n); toast(m.n + ' is now your friend.'); }
      if (a[0] === 'FQ' && a[1]) { askBox(m.n, a[1], a[2] || m.n); }
    });
  }
  function askBox(who, fid, fname) {
    if (fqBox) { fqBox.remove(); }
    fqBox = D.createElement('div'); fqBox.id = 'phfq';
    fqBox.innerHTML = '<span><b></b> would like to be your friend.</span><button class="y">Add</button><button class="n">No</button>';
    fqBox.querySelector('b').textContent = who;
    fqBox.querySelector('.y').onclick = function () { var f = FR(); if (f) { f.add(fid, fname); window.py_net('chat', '\u0001FA|' + f.id + '|' + (f.name || ME()), who); } fqBox.remove(); fqBox = null; toast(who + ' is now your friend.'); };
    fqBox.querySelector('.n').onclick = function () { fqBox.remove(); fqBox = null; };
    D.body.appendChild(fqBox);
  }
  /* ---------- who is who, avatars that flash, chat on the avatars ---------- */
  var GC = null, rd = {}, cpTarget = '', cpOpen = false, base = false;
  function ME() { return (window.S && S.me) || ''; }
  /* a flashing envelope on the Friends button while a friend's message is waiting */
  function unreadMark() {
    var fr = $('phfr'); if (!fr) { return; }
    var u = 0; try { u = parent.MJ.unread(); } catch (e) {}
    var has = !!fr.querySelector('.fre');
    if (u && !has) { var s = D.createElement('span'); s.className = 'fre'; s.textContent = '\u2709'; fr.appendChild(s); }
    else if (!u && has) { fr.querySelector('.fre').remove(); }
  }
  function friendBits() {
    var n = 0; try { n = parent.MJ.friendsOnline(); } catch (e) {}
    var c = $('phcf'); if (c) { var t = '\uD83D\uDC65 ' + n; if (c.textContent !== t) { c.textContent = t; } c.style.color = n ? '#46d36b' : ''; }
    var arr = false; try { arr = parent.MJ.friendsArrived(); } catch (e) {}
    ['phfr', 'phgc'].forEach(function (id) { var x = $(id); if (x) { x.classList.toggle('arr', arr); } });
  }
  setInterval(function () { if (on) { unreadMark(); friendBits(); } if (cpOpen) { try { renderPanel(); } catch (e) {} } }, 1500);
  function FR() { try { return parent.MJ && parent.MJ.friends; } catch (e) { return null; } }
  function friendsOn() {
    var o = {}, n = 0;
    try { ((FR() && FR().status && FR().status.friends) || []).forEach(function (x) { if (x.online) { n++; o[(x.name || '').toLowerCase()] = 1; } }); } catch (e) {}
    return { map: o, n: n };
  }
  function keyOf(m) { return m.to ? (m.n === ME() ? m.to : m.n) : ''; }
  function counts() {
    var L = (window.S && S.chat) || [], c = {}, me = ME();
    L.forEach(function (m) { if (m.k === 's' || m.n === me || (m.to && m.to !== me) || String(m.x).charAt(0) === '\u0001') { return; } var k = keyOf(m); c[k] = (c[k] || 0) + 1; });
    return c;
  }
  function unread() {
    var c = counts(), u = {}; if (!base) { rd[''] = c[''] || 0; base = true; }
    for (var k in c) {
      if (rd[k] === undefined) { rd[k] = 0; } if (c[k] < rd[k]) { rd[k] = c[k]; }
      if (cpOpen && cpTarget === k) { rd[k] = c[k]; } else if (c[k] > rd[k]) { u[k] = c[k] - rd[k]; }
    }
    return u;
  }
  /* ---------- private-message tabs (one per person you have swapped messages with, kept for this game) and the 3-second message popup ---------- */
  var dmSig = '', tSig = null, tLen = 0, tTimer = 0;
  function dmEnv(keys, u) {
    var ops = D.querySelectorAll('#opps .opp');
    for (var i = 0; i < ops.length; i++) {
      var nm = window.S && S.names ? S.names[i + 1] : '', fc = ops[i].querySelector('.fc'), e = ops[i].querySelector('.dmenv');
      var has = !!nm && keys.indexOf(nm) >= 0;
      if (!has || !fc) { if (e) { e.remove(); } continue; }
      if (!e) { e = D.createElement('span'); e.className = 'dmenv'; e.textContent = '\u2709'; fc.appendChild(e); }
      var cls = 'dmenv' + (u[nm] ? ' fl' : ''); if (e.className !== cls) { e.className = cls; }
    }
  }
  function dmChips(u) {
    var L = (window.S && S.chat) || [], me = ME(), keys = [], i;
    for (i = 0; i < L.length; i++) { var m = L[i]; if (!m.to || m.k === 's' || String(m.x).charAt(0) === '\u0001') { continue; } var k = keyOf(m); if (k && keys.indexOf(k) < 0) { keys.push(k); } }
    var sig = keys.map(function (k) { return k + ':' + (u[k] ? 1 : 0) + ((cpOpen && cpTarget === k) ? 'o' : ''); }).join('|');
    var box = $('phdm');
    if (!box) { box = D.createElement('div'); box.id = 'phdm'; D.body.appendChild(box); }
    if (on) { dmEnv(keys, u); }                       // phone: a small envelope on the avatar instead of a chip at the bottom
    if (sig === dmSig) { return; } dmSig = sig; box.innerHTML = '';
    keys.forEach(function (k) {
      var b = D.createElement('button'); b.className = 'phdmc' + (u[k] ? ' fl' : '') + ((cpOpen && cpTarget === k) ? ' on' : '');
      b.textContent = '\u2709 ' + k; b.onclick = function () { if (cpOpen && cpTarget === k) { closeChat(); } else { openChat(k); } }; box.appendChild(b);
    });
  }
  function dmToast() {
    var L = ((window.S && S.chat) || []).filter(function (m) { return String(m.x || '').charAt(0) !== '\u0001'; }), me = ME();
    var sig = L.length + '|' + (L.length ? L[L.length - 1].n + L[L.length - 1].x : '');
    if (tSig === null || L.length < tLen) { tSig = sig; tLen = L.length; return; }
    if (sig === tSig) { return; }
    var fresh = L.length > tLen ? L.slice(tLen) : [L[L.length - 1]]; tSig = sig; tLen = L.length;
    for (var i = fresh.length - 1; i >= 0; i--) {
      var m = fresh[i]; if (m.k === 's' || m.n === me || (m.to && m.to !== me)) { continue; }
      if (cpOpen && cpTarget === (m.to ? m.n : '')) { return; }
      var t = $('phtoast'); if (!t) { t = D.createElement('div'); t.id = 'phtoast'; D.body.appendChild(t); }
      t.textContent = (m.to ? '\u2709 ' : '\uD83D\uDCAC ') + m.n + (m.to ? ' (private)' : '') + ': ' + m.x; t.className = 'on' + (m.to ? ' pm' : '');
      clearTimeout(tTimer); tTimer = setTimeout(function () { t.className = ''; }, 3000); buzz(12); return;
    }
  }
  /* ---------- About ---------- */
  window.mjAbout = function () {
    var o = $('phabout'); if (o) { o.remove(); }
    o = D.createElement('div'); o.id = 'phabout';
    var site = ''; try { site = parent.MJ.base; } catch (e) {}
    o.innerHTML = '<div class="abx"><h3>Mah Jong by Chris</h3><p>British Mah Jong (the Players\' Companion hands), with a built-in coach and play with friends online.</p><p>web build 42</p><p>\u00A9 2026 Chris B (Mag00711@gmail.com). All rights reserved.</p>' + (site ? '<p class="abs">' + site + '</p>' : '') + '<div class="abr"><button id="phada">Admin</button><button id="phabx">Close</button></div></div>';
    D.body.appendChild(o); $('phabx').onclick = function () { o.remove(); }; o.onclick = function (e) { if (e.target === o) { o.remove(); } };
    $('phada').onclick = function () { mjAdmin(o); };
  };
  /* ---------- Full screen gap: push the game down until the whole top edge shows (set once per phone) ---------- */
  window.mjGap = function () {
    var o = D.getElementById('phabout'); if (o) { o.remove(); }
    o = D.createElement('div'); o.id = 'phabout'; o.className = 'phgap';
    var MJp; try { MJp = parent.MJ; } catch (e) { MJp = null; }
    function cur() { try { return MJp.gap(); } catch (e) { return 0; } }
    o.innerHTML = '<div class="abx gx"><h3>Full screen gap</h3><p>If the top of the game is hidden in full screen, press + until the whole yellow border at the top shows. This only needs doing once on this phone.</p><div class="abr"><button id="phgm">\u2212</button><b id="phgv"></b><button id="phgp">+</button><button id="phga">Auto</button></div><p class="ads">' + ((MJp && MJp.isFull && MJp.isFull()) ? '' : 'You are not in full screen now: switch to it (menu, Full screen) and the gap applies. ') + 'The gap only applies in full screen.</p><div class="abr"><button id="phgx">Done</button></div></div>';
    D.body.appendChild(o);
    function upd() { $('phgv').textContent = cur() + ' px'; }
    function set(v) { try { MJp.setGap(v); } catch (e) {} upd(); }
    $('phgm').onclick = function () { set(cur() - 4); }; $('phgp').onclick = function () { set(cur() + 4); }; $('phga').onclick = function () { set(0); };
    $('phgx').onclick = function () { o.remove(); }; upd();
  };
  /* ---------- Admin: the owner's visitor log (code is checked by the server; nothing is stored in the game) ---------- */
  function fmtT(t) { return t ? new Date(t * 1000).toLocaleString([], { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit', hour12: false }) : ''; }
  function fmtD(s) { s = s | 0; if (s < 60) { return s + 's'; } var m = Math.round(s / 60); return m < 60 ? m + ' min' : Math.floor(m / 60) + 'h ' + (m % 60) + 'm'; }
  function esc(x) { return String(x == null ? '' : x).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function mjAdmin(o) {
    var box = o.querySelector('.abx'), site = ''; try { site = parent.MJ.base; } catch (e) {}
    box.classList.add('wide');
    box.innerHTML = '<h3>Admin</h3><p>Type the owner code.</p><input id="phadc" type="password" inputmode="numeric" autocomplete="off" maxlength="12" placeholder="Code"><div class="abr"><button id="phadg">Show log</button><button id="phadx">Close</button></div><p id="phade" class="ade"></p>';
    $('phadx').onclick = function () { o.remove(); };
    function go() {
      var code = $('phadc').value, e = $('phade'); e.textContent = 'Asking the server\u2026 (it can take a minute if it was asleep)';
      var r; try { r = parent.MJ.admin(code); } catch (x) { e.textContent = 'Could not reach the server.'; return; }
      r.then(function (j) {
        if (!j || !j.visitors) { e.textContent = (j && j.error) || 'Could not reach the server.'; return; }
        try { localStorage.setItem('mjadmin.copy', JSON.stringify(j)); } catch (x) {}
        show(j, false);
      }).catch(function () { e.textContent = 'Could not reach the server.'; });
    }
    $('phadg').onclick = go; $('phadc').onkeydown = function (ev) { if (ev.key === 'Enter') { go(); } };
    function show(j, old) {
      var rows = j.visitors.map(function (v) {
        var ev = (v.ev || []).slice(-12).reverse().map(function (x) { return fmtT(x[0]) + ' \u2013 ' + esc(x[1]) + (x[2] ? ' ' + esc(x[2]) : ''); }).join('<br>');
        return '<tr><td><b>' + esc(v.name || '(no name yet)') + '</b>' + (v.names && v.names.length > 1 ? '<br><small>also ' + esc(v.names.slice(0, -1).join(', ')) + '</small>' : '') + '</td><td>' + esc(v.tag || '\u2013') + '</td><td>' + (v.plays ? 'Yes ' + (v.plays | 0) + 'x' : 'No') + '</td><td>' + fmtD(v.play) + '</td><td>' + fmtT(v.first) + '</td><td>' + fmtT(v.last) + '</td><td>' + (v.opens | 0) + '</td><td>' + fmtD(v.active) + '</td></tr><tr class="ev"><td colspan="8"><details><summary>history (id ' + esc(v.id) + ')</summary>' + ev + '</details></td></tr>';
      }).join('');
      box.innerHTML = '<h3>Visitor log</h3><p class="ads">' + (old ? 'Saved copy from this device. ' : '') + j.visitors.length + ' visitors \u00B7 stored: ' + esc(j.store) + (j.err ? ' \u00B7 server note: ' + esc(j.err) : '') + '</p><div class="adt"><table><tr><th>Name</th><th>Link</th><th>Played</th><th>Play time</th><th>First</th><th>Last</th><th>Opens</th><th>Open time</th></tr>' + rows + '</table></div>' +
        '<p class="ads">Make a link for a friend (it tags their visit):</p><input id="phadn" placeholder="Friend\'s name" maxlength="24"><div class="abr"><button id="phadl">Copy link</button><button id="phadx2">Close</button></div><p id="phadm" class="ads"></p>';
      $('phadx2').onclick = function () { o.remove(); };
      $('phadl').onclick = function () {
        var n = $('phadn').value.trim(); if (!n || !site) { $('phadm').textContent = 'Type a name first.'; return; }
        var u = site + '#from=' + encodeURIComponent(n); $('phadm').textContent = u;
        try { navigator.clipboard.writeText(u).then(function () { $('phadm').textContent = 'Copied: ' + u; }, function () {}); } catch (x) {}
      };
    }
  }
  /* ---------- Families button: a pop-up of family buttons (Runs, Chows, Pairs, Winds, Dragons ...) that jumps the carousel ---------- */
  var FAMMAP = null, famLoading = false;
  function loadFam() {
    if (FAMMAP || famLoading || !window.py_catalog) { return; } famLoading = true;
    window.py_catalog().then(function (h) {
      var d = D.createElement('div'); d.innerHTML = h; var map = {}, order = [], cur0 = '', els = d.querySelectorAll('h2.grp, .hand.cat');
      for (var i = 0; i < els.length; i++) {
        if (els[i].tagName === 'H2') { cur0 = shortName((els[i].textContent || '').replace(/\s+/g, ' ').trim()); if (order.indexOf(cur0) < 0) { order.push(cur0); } }
        else { var b = els[i].querySelector('.head b'); if (b) { map[b.textContent.trim()] = cur0; } }
      }
      FAMMAP = { map: map, order: order };
    }).catch(function () { famLoading = false; });
  }
  function famList() {
    var c = cardInfo(); if (!c) { return []; }
    var out = [], i;
    if (c.cat) {
      var fam = families(c); for (i = 0; i < fam.length; i++) { out.push({ name: shortName(fam[i].name), at: fam[i].at, n: (i + 1 < fam.length ? fam[i + 1].at : c.cards.length) - fam[i].at }); }
      return out;
    }
    if (!FAMMAP) { loadFam(); return null; }
    var by = {}; for (i = 0; i < c.cards.length; i++) { var f = FAMMAP.map[nameOf(c.cards[i])]; if (!f) { continue; } if (!by[f]) { by[f] = { name: f, at: i, n: 0 }; } by[f].n++; }
    FAMMAP.order.forEach(function (o) { if (by[o]) { out.push(by[o]); } });
    return out;
  }
  function famPanel(open) {
    var pn = $('phfamp');
    if (!open) { if (pn) { pn.remove(); } return; }
    if (pn) { pn.remove(); return; }
    var list = famList(); pn = D.createElement('div'); pn.id = 'phfamp';
    var hd = D.createElement('div'); hd.className = 'fh'; hd.innerHTML = '<b>Jump to a family of hands</b>'; var x = D.createElement('button'); x.className = 'fx'; x.textContent = '\u00D7'; x.onclick = function () { famPanel(false); }; hd.appendChild(x); pn.appendChild(hd);
    var g = D.createElement('div'); g.className = 'fg'; pn.appendChild(g);
    if (!list) { g.textContent = 'Loading...'; setTimeout(function () { if ($('phfamp')) { famPanel(false); famPanel(true); } }, 700); }
    else if (!list.length) { g.textContent = 'No families to show yet.'; }
    else { list.forEach(function (f) { var b = D.createElement('button'); b.innerHTML = '<b>' + f.name + '</b><small>' + f.n + '</small>'; b.onclick = function () { famPanel(false); goTo(f.at); }; g.appendChild(b); }); }
    D.body.appendChild(pn);
  }
  function famOfCard(c) {
    if (c.cat) { var fl = families(c), nm = ''; for (var k = 0; k < fl.length; k++) { if (fl[k].at <= c.i) { nm = shortName(fl[k].name); } } return nm; }
    return FAMMAP ? (FAMMAP.map[nameOf(c.cards[c.i])] || '') : '';
  }
  /* ---------- phone: dotted progress meter (same as the laptop's left meter) while the hands are being worked out ---------- */
  function workMeter() {
    var b = $('best'); if (!b || !on) { return; }
    var w = /^\s*Working/.test(b.textContent) && !b.querySelector('[data-i]');
    b.classList.toggle('wk', w); if (!w) { return; }
    var m = b.querySelector('.phlm');
    if (!m) { b.innerHTML = '<div class="phlm">' + new Array(19).join('<i></i>') + '</div><span class="phwt">Working out best hands...</span>'; m = b.querySelector('.phlm'); }
    var src = $('lmeter'); if (!src) { return; }
    for (var i = 0; i < 18 && i < m.children.length && i < src.children.length; i++) {
      var bg = src.children[i].style.background || '', sh = src.children[i].style.boxShadow || '';
      if (m.children[i].style.background !== bg) { m.children[i].style.background = bg; }
      if (m.children[i].style.boxShadow !== sh) { m.children[i].style.boxShadow = sh; }
    }
  }
  /* =================== build 12 =================== */
  var WN = ['East', 'South', 'West', 'North'];
  /* my wind and "Dealer" are written sideways beside my avatar, so the top box can be low */
  function windLabels() {
    var mt = D.querySelector('#mebox .mtop'); if (!mt || !window.S || !S.winds) { return; }
    var wl = $('phwl'), wr = $('phwr');
    if (!wl) { wl = D.createElement('span'); wl.id = 'phwl'; wl.className = 'phv'; mt.appendChild(wl); }
    if (!wr) { wr = D.createElement('span'); wr.id = 'phwr'; wr.className = 'phv'; mt.appendChild(wr); }
    var W = window.WINDN || {}, a = W[S.winds[0]] || WN[S.winds[0]] || '', b = S.dealer === 0 ? 'Dealer' : '';
    if (wl.textContent !== a) { wl.textContent = a; } if (wr.textContent !== b) { wr.textContent = b; }
  }
  /* the others' shown sets: two down the left of the avatar, two down the right, two under the name; tiles shrink to fit */
  function fitOppSets() {
    var ops = D.querySelectorAll('#opps .opp');
    for (var i = 0; i < ops.length; i++) {
      var op = ops[i], sets = op.querySelectorAll('.oset'); if (!sets.length) { var z0 = op.querySelector('.oplus'); if (z0) { z0.remove(); } continue; }
      var ch = op.clientHeight, cnt = [], k, sideOf = [], tl = 0, tr = 0, hid = 0;
      for (k = 0; k < sets.length; k++) { cnt.push(sets[k].querySelectorAll('.t').length); }
      /* tiles only run down the left and right of the avatar, at most 6 on each side; any further set is hidden and counted in a small badge */
      for (k = 0; k < sets.length; k++) {
        if (tl + cnt[k] <= 6) { sideOf.push('sl'); tl += cnt[k]; }
        else if (tr + cnt[k] <= 6) { sideOf.push('sr'); tr += cnt[k]; }
        else { sideOf.push(''); hid++; }
      }
      var hs = function (t, n) { return t ? Math.max(7, Math.min(14, Math.floor((ch - 10 - 3 * (n - 1) - t) / t))) : 14; };
      var nl = sideOf.filter(function (x) { return x === 'sl'; }).length, nr = sideOf.filter(function (x) { return x === 'sr'; }).length;
      var hL = hs(tl, nl), hR = hs(tr, nr), topL = 5, topR = 5;
      for (k = 0; k < sets.length; k++) {
        var el = sets[k], side = sideOf[k], h = side === 'sl' ? hL : hR;
        var cls = 'oset' + (el.classList.contains('cs') ? ' cs' : '') + (side ? ' side ' + side : ' ohid');
        if (el.className !== cls) { el.className = cls; }
        if (!side) { continue; }
        el.style.setProperty('--oh', h + 'px');
        if (side === 'sl') { el.style.top = topL + 'px'; topL += cnt[k] * (h + 1) + 4; }
        else { el.style.top = topR + 'px'; topR += cnt[k] * (h + 1) + 4; }
      }
      var pl = op.querySelector('.oplus');
      if (hid) { if (!pl) { pl = D.createElement('span'); pl.className = 'oplus'; op.appendChild(pl); } var tx = '+' + hid + (hid > 1 ? ' sets' : ' set'); if (pl.textContent !== tx) { pl.textContent = tx; } }
      else if (pl) { pl.remove(); }
    }
  }
  /* laptop: the others' shown sets stack in the free space right of the name and wind label, left of the last-discard slot; never under the name, never changes the box height */
  function fitOppLap() {
    var ops = D.querySelectorAll('#opps .opp');
    for (var i = 0; i < ops.length; i++) {
      var op = ops[i], sets = op.querySelectorAll('.oset'), pl = op.querySelector('.oplus');
      if (!sets.length) { if (pl) { pl.remove(); } continue; }
      var os = op.querySelector('.osets'), nm = op.querySelector('.onm'), wd = op.querySelector('.wd'), sl = op.querySelector('.oslot');
      if (!os || !nm) { continue; }
      var ob = op.getBoundingClientRect(), left = 0, right = ob.right - 8, k, w;
      try { var rg = D.createRange(); rg.selectNodeContents(nm); left = rg.getBoundingClientRect().right; } catch (e) { left = nm.getBoundingClientRect().left + 60; }
      if (wd) { left = Math.max(left, wd.getBoundingClientRect().right); }
      if (sl) { right = sl.getBoundingClientRect().left - 8; }
      var wr = Math.max(0, right - left - 6), hr = op.clientHeight - 12, n = sets.length, cnt = [], mx = 0, shown = n;
      for (k = 0; k < n; k++) { cnt.push(sets[k].querySelectorAll('.t').length); }
      var h = 0;
      while (shown > 0) {
        mx = 0; for (k = 0; k < shown; k++) { mx = Math.max(mx, cnt[k]); }
        h = Math.min(20, Math.floor((hr - 2 * (shown - 1)) / shown));
        w = h * 0.74 * mx + (mx - 1);
        if (h >= 9 && w <= wr) { break; }
        if (h >= 9) { h = Math.floor((wr - (mx - 1)) / (0.74 * mx)); if (h >= 9) { break; } }
        shown--;
      }
      for (k = 0; k < n; k++) {
        var el = sets[k], vis = k < shown, cls = 'oset' + (el.classList.contains('cs') ? ' cs' : '') + (vis ? ' lap' : ' ohid');
        if (el.className !== cls) { el.className = cls; }
        if (vis) { el.style.setProperty('--oh', h + 'px'); }
      }
      var hid = n - shown;
      if (hid) { if (!pl) { pl = D.createElement('span'); pl.className = 'oplus'; op.appendChild(pl); } var tx = '+' + hid + (hid > 1 ? ' sets' : ' set'); if (pl.textContent !== tx) { pl.textContent = tx; } }
      else if (pl) { pl.remove(); }
    }
  }
  /* the two small switches under the red button, in line with the third player's name and wind */
  function smallSwitches() {
    var mx = $('mext'); if (!mx) { return; }
    var box = $('phsw');
    if (!box) {
      box = D.createElement('div'); box.id = 'phsw';
      var mk = function (id, txt, src) { var b = D.createElement('button'); b.id = id; b.className = 'psw'; b.innerHTML = '<span>' + txt + '</span><i></i>'; b.setAttribute('aria-label', txt + ' tiles automatically'); b.onclick = function () { var e = $(src); if (e) { e.click(); } }; box.appendChild(b); };
      mk('phsw1', 'Sort', 'sortsw'); mk('phsw2', 'Lock', 'locksw');
      mx.appendChild(box);
    }
    var pairs = [['phsw1', 'sortsw'], ['phsw2', 'locksw']];
    pairs.forEach(function (p) { var b = $(p[0]), e = $(p[1]); if (b && e) { b.classList.toggle('on', e.classList.contains('on')); b.classList.toggle('dis', e.classList.contains('dis') || !!(S.online && S.online.locked && S.online.role !== 'host')); } });
  }
  /* Hints switch in the bottom bar */
  function hintsPill() {
    var h = $('phht');
    if (!h) {
      h = D.createElement('button'); h.id = 'phht'; h.setAttribute('aria-label', 'Hints on or off'); h.innerHTML = '<span>Hints</span><i></i>';
      h.onclick = function () { try { window.aidsToggle(); } catch (e) {} };
      D.body.appendChild(h);
    }
    if (window.S && S.opts) { var lk = !!(S.online && S.online.locked); h.classList.toggle('on', !!S.opts.hint && !lk); h.classList.toggle('dis', lk && S.online.role !== 'host'); }
  }
  /* the Locked row is one line: if it gets long, its tiles shrink instead of wrapping */
  var traySig = '';
  function fitTray() {
    var t = $('tray'); if (!t) { return; }
    var th = parseFloat(R.style.getPropertyValue('--pth')) || 40, sig = t.querySelectorAll('.rt').length + '|' + t.querySelectorAll('.mset').length + '|' + th + '|' + R.style.getPropertyValue('--trows') + '|' + t.clientWidth;
    if (sig === traySig) { return; } traySig = sig;
    R.style.setProperty('--tth', th + 'px');
    for (var i = 0; i < 10; i++) {
      var tr = t.getBoundingClientRect(), over = false, ch = t.children, k, r;
      for (k = 0; k < ch.length; k++) { if (ch[k].classList.contains('zl')) { continue; } r = ch[k].getBoundingClientRect(); if (r.top < tr.top - 1 || r.bottom > tr.bottom + 1 || r.right > tr.right + 1) { over = true; break; } }
      if (!over) { break; }
      R.style.setProperty('--tth', Math.max(16, Math.floor((parseFloat(R.style.getPropertyValue('--tth')) || th) * 0.92)) + 'px');
    }
  }
  D.addEventListener('click', function (e) {                  // tap the wall to hide or show the last thrown tile
    if (on && e.target.closest && e.target.closest('#wallbox')) { D.body.classList.toggle('noldisc'); }
  }, true);
  /* the host switched hints off (or on): everybody else is told for a few seconds, next to the avatar */
  var lastLk = null;
  function hostNote() {
    if (!window.S || !S.online) { lastLk = null; return; }
    var lk = !!S.online.locked;
    if (lastLk !== null && lk !== lastLk && S.online.role === 'guest') { note(lk ? 'The host has turned hints off for this game.' : 'The host has turned hints on for this game.'); }
    lastLk = lk;
    try { var lo = JSON.parse(parent.localStorage.getItem('mjlast') || 'null'); if (lo && lo.live && S.online.role === 'guest') { lo.t = Date.now(); parent.localStorage.setItem('mjlast', JSON.stringify(lo)); } } catch (e) {}
  }
  function note(txt) {
    var n = $('phnote'); if (n) { n.remove(); }
    n = D.createElement('div'); n.id = 'phnote'; n.textContent = txt; n.setAttribute('role', 'status');
    var sl = on ? $('meslot') : null;
    if (sl) { var r = sl.getBoundingClientRect(); n.style.cssText = 'left:' + Math.round(r.left) + 'px;top:' + Math.round(r.top) + 'px;width:' + Math.round(r.width) + 'px;height:' + Math.round(r.height) + 'px'; }
    D.body.appendChild(n); setTimeout(function () { if (n.parentNode) { n.remove(); } }, 5500);
  }
  /* Lobby button in the bottom bar, right of the menu button */
  function lobbyPill() {
    var b = $('phlb');
    if (!b) { b = D.createElement('button'); b.id = 'phlb'; b.textContent = 'Lobby'; b.setAttribute('aria-label', 'Multiplayer lobby'); b.onclick = lobbyGo; D.body.appendChild(b); }
    var bk = $('phbk');
    if (!bk) { bk = D.createElement('button'); bk.id = 'phbk'; bk.textContent = 'Book'; bk.setAttribute('aria-label', 'Open the book of hands'); bk.onclick = function () { var t = $('hftab'); if (t) { t.click(); } }; D.body.appendChild(bk); }
  }
  function build12() { if (!on) { return; } windLabels(); fitOppSets(); smallSwitches(); hintsPill(); lobbyPill(); fitTray(); }

  /* full screen on a phone: the browser leaves the page scrolled and the height stale, which cut off the top of the table; put it back */
  function fsFix() {
    var n = 0, go = function () {
      try { window.scrollTo(0, 0); D.documentElement.scrollTop = 0; D.body.scrollTop = 0; if (window.parent && window.parent !== window) { window.parent.scrollTo(0, 0); } } catch (e) {}
      try { window.dispatchEvent(new Event('resize')); } catch (e) {}
      if (++n < 6) { setTimeout(go, 250); }
    };
    go();
  }
  try { D.addEventListener('fullscreenchange', fsFix); if (window.parent && window.parent !== window) { window.parent.document.addEventListener('fullscreenchange', fsFix); } window.addEventListener('resize', function () { if (on && !(window.innerHeight < 100)) { clearTimeout(fsFix.t); fsFix.t = setTimeout(function () { if (window.scrollY > 0 && !(D.activeElement && /INPUT|TEXTAREA/.test(D.activeElement.tagName))) { window.scrollTo(0, 0); } }, 300); } }); } catch (e) {}
  function seatOf(name) { for (var p = 1; p < 4; p++) { if (S.names[p] === name) { return p; } } return -1; }
  function decorate() {
    if (!window.S || !S.names) { return; }
    var onl = !!S.online, ops = D.querySelectorAll('#opps .opp'), u = unread(), fo = friendsOn();
    D.body.classList.toggle('online', onl);
    for (var i = 0; i < ops.length; i++) {
      var p = i + 1, e = ops[i], d = onl && S.seatinfo && S.seatinfo[p], nm = S.names[p] || '';
      var hum = !!(d && !d.tag), cpu = !!(d && d.tag === 'computer'), gone = !!(d && d.tag === 'gone');
      e.classList.toggle('hum', hum); e.classList.toggle('cpu', cpu); e.classList.toggle('gone', gone);
      e.classList.toggle('fon', hum && !!fo.map[nm.toLowerCase()]);
      var fc = e.querySelector('.fc'), bd = e.querySelector('.badge');
      var ic = cpu ? '🖥' : (gone ? '⚠' : '');
      if (ic) { if (!bd && fc) { bd = D.createElement('span'); bd.className = 'badge'; e.appendChild(bd); } if (bd && bd.textContent !== ic) { bd.textContent = ic; } } else if (bd) { bd.remove(); }
      var n = hum ? (u[nm] || 0) : 0, cn = e.querySelector('.cn');
      e.classList.toggle('fl', n > 0);
      if (n) { if (!cn) { cn = D.createElement('span'); cn.className = 'cn'; e.appendChild(cn); } if (cn.textContent !== String(n)) { cn.textContent = n; } } else if (cn) { cn.remove(); }
    }
    var gc = GC;
    if (gc && !gc.parentNode) { D.body.appendChild(gc); }
    if (gc) { var g = u[''] || 0, gn = gc.querySelector('.cn'); gc.classList.toggle('fl', g > 0); if (g) { if (!gn) { gn = D.createElement('span'); gn.className = 'cn'; gc.appendChild(gn); } if (gn.textContent !== String(g)) { gn.textContent = g; } } else if (gn) { gn.remove(); } }
    var fr = $('phfr'); if (fr && fr.getAttribute('data-n') !== String(fo.n)) { fr.setAttribute('data-n', fo.n); fr.innerHTML = '👥 <b>' + fo.n + '</b>'; }
    unreadMark();
    var av = $('meav'); if (av) { av.classList.toggle('thinking', D.body.classList.contains('thinking')); }
    if (cpOpen) { renderPanel(); }
    dmChips(u); dmToast(); workMeter();
    selRefresh(); friendScan();
    gameExtras(); build12(); if (!on) { fitOppLap(); }
    // the little i on each hand
    var hs = D.querySelectorAll('.hand:not([data-ib])');
    for (var h = 0; h < hs.length; h++) {
      hs[h].setAttribute('data-ib', '1'); var hd = hs[h].querySelector('.head'); if (!hd || on) { continue; }
      var b = D.createElement('button'); b.className = 'infob'; b.textContent = 'i'; b.setAttribute('aria-label', 'About this hand');
      (function (card, bt) {
        bt.onclick = function (ev) { ev.stopPropagation(); card.classList.toggle('showinfo'); card.setAttribute('data-pin', card.classList.contains('showinfo') ? '1' : ''); };
        if (!on) { bt.onmouseenter = function () { card.classList.add('showinfo'); }; bt.onmouseleave = function () { if (!card.getAttribute('data-pin')) { card.classList.remove('showinfo'); } }; }
      })(hs[h], b);
      if (on) { hs[h].appendChild(b); } else { hd.appendChild(b); }
    }
  }

  /* ---------- little helpers for play: the tile you just drew glows, the last discard is shown big, your turn pulses, a health dot ---------- */
  var lastDrawn = null, drawnAt = 0, lastN = -1;
  function gameExtras() {
    if (!window.S) { return; }
    var r = D.querySelectorAll('#rack .rt'), did = window.L && window.L.drawnId;
    if (did !== lastDrawn) { lastDrawn = did; drawnAt = Date.now(); }
    var glow = !!did && Date.now() - drawnAt < 4500;
    for (var i = 0; i < r.length; i++) { r[i].classList.toggle('drawn', glow && +r[i].getAttribute('data-id') === did); }
    D.body.classList.toggle('myturn', !!(S.canDiscard && S.phase === 'play'));
    var wb = $('wallbox');
    if (wb) {
      var ld = $('phld'); if (!ld) { ld = D.createElement('div'); ld.id = 'phld'; wb.appendChild(ld); }
      var n = S.last ? S.last.n + '|' + S.last.t : '';
      if (ld.getAttribute('data-k') !== n) {
        ld.setAttribute('data-k', n);
        ld.innerHTML = S.last && window.tl ? window.tl(S.last.t, 38) + '<small></small>' : '';
        var sm = ld.querySelector('small'); if (sm) { setT(sm, (S.names[S.last.from] || '') + ' threw'); }
      }
    }
    var hd = $('phhl'), onl = !!S.online;
    if (onl && !hd) { hd = D.createElement('div'); hd.id = 'phhl'; hd.title = 'Table connection'; D.body.appendChild(hd); }
    if (hd) { hd.style.display = onl ? 'block' : 'none'; var bad = !!D.querySelector('#opps .opp.gone'); hd.className = bad ? 'amb' : 'grn'; }
  }
  function renderPanel() {
    var p = $('phcp'); if (!p) { return; }
    var me = ME(), L = (S.chat || []).filter(function (m) { return cpTarget ? (m.to && (m.n === me ? m.to : m.n) === cpTarget && (m.n === me || m.n === cpTarget)) : !m.to; }).filter(function (m) { return String(m.x).charAt(0) !== '\u0001'; });
    var sig = cpTarget + '|' + L.length + '|' + (L.length ? L[L.length - 1].x : ''); var ml = $('phcl');
    // only write when something really changed: every write is a DOM change that makes decorate() run again (it was looping while the panel was open)
    var ttl = p.classList.contains('fv') ? 'Friends' : (cpTarget ? 'Private chat with ' + cpTarget : 'Table chat (everyone)');
    if ($('phct').textContent !== ttl) { $('phct').textContent = ttl; }
    var sd = function (id, v) { var x = $(id); if (x && x.style.display !== v) { x.style.display = v; } };
    sd('phcd', cpTarget && seatOf(cpTarget) > 0 ? '' : 'none'); sd('phcg', cpTarget ? '' : 'none'); sd('phca', cpTarget && !isFriend(cpTarget) ? '' : 'none');
    if (ml.getAttribute('data-s') !== sig) {
      ml.setAttribute('data-s', sig); ml.innerHTML = '';
      L.forEach(function (m) { var d = D.createElement('div'); if (m.k === 's') { d.className = 's'; d.textContent = m.x; } else { var b = D.createElement('b'); b.textContent = m.n + ': '; if (m.n !== me && !isFriend(m.n) && S.online) { b.style.cssText = 'text-decoration:underline;cursor:pointer'; b.title = 'Send a friend request'; b.onclick = (function (nm) { return function () { friendAsk(nm); }; })(m.n); } d.appendChild(b); var sp = null; try { sp = parent.MJ.emojiSplit(m.x); } catch (e) { } if (sp) { var be = D.createElement('div'); be.style.cssText = 'font-size:54px;line-height:1.1;margin:2px 0'; be.textContent = sp.e; d.appendChild(be); if (sp.r) { d.appendChild(D.createTextNode(sp.r)); } } else { d.appendChild(D.createTextNode(m.x)); } } ml.appendChild(d); });
      ml.scrollTop = ml.scrollHeight; setTimeout(stickMl, 40);
    }
  }
  function openChat(k) {
    var p = $('phcp');
    if (!p) {
      p = D.createElement('div'); p.id = 'phcp';
      p.innerHTML = '<div class="hd"><span id="phct"></span><button id="phcg">Everyone</button><button id="phca">Add friend</button><button id="phcd">Discards</button><button id="phcf" title="Friends online">\uD83D\uDC65 0</button><button id="phcx">Close</button></div><div id="phfv"></div><div class="ml" id="phcl"></div><div class="qk" id="phcq"></div><div id="phet"></div><div class="in"><input id="phci" maxlength="200" placeholder="Type a message" enterkeyhint="send"><button id="phce" aria-label="Emoji">\uD83D\uDE0A</button><button id="phcs">Send</button></div>';
      D.body.appendChild(p);
      $('phca').onclick = function () { friendAsk(cpTarget); }; $('phcx').onclick = closeChat; $('phcf').onclick = function () { var q = $('phcp'); if (q.classList.contains('fv') && !q.classList.contains('solo')) { q.classList.remove('fv'); renderPanel(); setTimeout(stickMl, 60); setTimeout(stickMl, 250); } else { showFriends(); } }; $('phcg').onclick = function () { openChat(''); };
      $('phcd').onclick = function () { var q = seatOf(cpTarget); closeChat(); if (q > 0 && window.toggleOpen) { window.toggleOpen(q); } };
      var send = function () { var x = $('phci'), t = x.value.trim(); if (t && window.py_net) { window.py_net('chat', t, cpTarget); } x.value = ''; };
      $('phce').onclick = function () { var q = $('phcp'); if (q.classList.contains('em')) { q.classList.remove('em'); return; } q.classList.add('em'); var tb = $('phet'); if (!tb.firstChild) { try { parent.MJ.emojiTray(tb, { quick: function (t) { if (window.py_net) { window.py_net('chat', t, cpTarget); } q.classList.remove('em'); }, face: function (c) { $('phci').value += c; } }); } catch (e) { } } };
      $('phci').onfocus = function () { $('phcp').classList.remove('em'); };
      $('phcs').onclick = send; $('phci').onkeydown = function (e) { if (e.key === 'Enter') { send(); } };
      var q = window.QUICK || ['Hello!', 'Good luck', 'Well played', 'One moment'];
      q.forEach(function (t) { var b = D.createElement('button'); b.textContent = t; b.onclick = function () { if (window.py_net) { window.py_net('chat', t, cpTarget); } }; $('phcq').appendChild(b); });
    }
    p.classList.remove('fv'); p.classList.remove('solo'); cpTarget = k || ''; cpOpen = true; p.classList.add('on'); setTimeout(stickMl, 80); setTimeout(stickMl, 300); $('phcl').removeAttribute('data-s'); renderPanel(); decorate();
  }
  function stickMl() { var m = $('phcl'); if (m) { m.scrollTop = m.scrollHeight; } }
  function showFriends() {
    var p = $('phcp'); if (!p) { openChat(''); p = $('phcp'); }
    p.classList.add('fv'); p.classList.toggle('solo', !S.online); p.classList.add('on'); cpOpen = true; $('phct').textContent = 'Friends';
    try { parent.MJ.fview($('phfv')); } catch (e) {} decorate();
  }
  function friendsBtn() {
    var p = $('phcp');
    if (cpOpen && p && p.classList.contains('fv')) { closeChat(); } else { if (!p || !cpOpen) { openChat(''); } showFriends(); }
  }
  function closeChat() { cpOpen = false; var p = $('phcp'); if (p) { p.classList.remove('on'); } decorate(); }
  D.addEventListener('click', function (e) {
    if (!e.target.closest) { return; }
    var o = e.target.closest('.opp.hum');
    if (o && !e.target.closest('.dlp') && (on || e.target.closest('.fc'))) {
      var all = D.querySelectorAll('#opps .opp'), i = Array.prototype.indexOf.call(all, o), nm = S.names[i + 1];
      e.stopPropagation(); e.preventDefault(); if (cpOpen && cpTarget === nm) { closeChat(); } else { openChat(nm); }
    }
  }, true);
  function phoneWords() {
    var nx = D.querySelectorAll('#mebox .nx small'); for (var q = 0; q < nx.length; q++) { if (nx[q].textContent === 'NEXT TILES NEEDED') { nx[q].textContent = 'TILES NEEDED'; } }
    var l = D.querySelectorAll('.gsub, #hphint');
    for (var k = 0; k < l.length; k++) {
      var h = l[k].innerHTML;
      if (h.indexOf('Press <b>?</b>') >= 0) {
        l[k].innerHTML = h.replace(/Press <b>\?<\/b>, or open the menu \(.\) and choose/, 'Tap the menu button and choose').replace(/Press <b>\?<\/b> at any time\./, 'Tap the menu button for <b>Game help</b> at any time.').replace('Click to close.', 'Tap to close.');
      }
    }
  }
  function lobbyGo() {
    var s = window.S; if (!s || !window.py_net) { return; }
    var o = s.online;
    if (o && o.role === 'guest') { if (window.confirm('Leave this table and go to the multiplayer lobby?')) { try { parent.localStorage.removeItem('mjlast'); } catch (e) {} window.py_net('leave'); } return; }
    if (!o && s.phase === 'play' && !window.confirm('End this single player game and open the multiplayer lobby?')) { return; }
    window.py_net('open');
  }
  function lobbyTab() {
    var b = $('lbtab');
    if (!b) { b = D.createElement('div'); b.id = 'lbtab'; b.textContent = 'Lobby'; b.title = 'Multiplayer lobby: host or join a game with friends'; b.onclick = lobbyGo; D.body.appendChild(b); }
    var rj = $('phrj'), lr = ''; try { var lo = JSON.parse(parent.localStorage.getItem('mjlast') || 'null'); if (lo && lo.live && Date.now() - lo.t < 10 * 60e3) { lr = lo.room; } } catch (e) {}
    var showRj = !!(lr && window.S && !S.online && S.phase !== 'idle' || lr && window.S && !S.online);
    if (showRj && !rj) {
      rj = D.createElement('div'); rj.id = 'phrj'; rj.innerHTML = '<button class="go"></button><button class="x" aria-label="Forget this table">\u2715</button>'; D.body.appendChild(rj);
      rj.querySelector('.go').onclick = function () { try { parent.localStorage.setItem('mjlast', JSON.stringify({ room: lr, t: Date.now(), live: 1 })); parent.MJ.rooms.autoRoom = lr; parent.MJ.rooms.autoGo = true; } catch (e) {} window.py_net('open'); window.py_net('join'); };
      rj.querySelector('.x').onclick = function () { try { parent.localStorage.removeItem('mjlast'); } catch (e) {} };
    }
    if (rj) { rj.style.display = showRj ? 'flex' : 'none'; var gb = rj.querySelector('.go'); if (gb) { setT(gb, '\u21BB Rejoin table ' + lr); } }
    var gone = !!D.querySelector('#opps .opp.gone'), o = window.S && S.online;
    b.classList.toggle('alert', gone);
    setT(b, gone ? 'Lobby \u26A0' : (o && o.role === 'guest' ? 'Leave table' : 'Lobby'));
  }
  function extras() {
    if (!window.S || !D.getElementById('felt')) { return; }
    if (!$('phfr')) {
      var f = D.createElement('button'); f.id = 'phfr'; f.setAttribute('aria-label', 'Friends');
      f.onclick = function () { if (window.S && S.online) { try { parent.MJ.friends.open(); } catch (e) {} } else { friendsBtn(); } }; D.body.appendChild(f);
    }
    if (!GC) {
      var g = GC = D.createElement('button'); g.id = 'phgc'; g.setAttribute('aria-label', 'Table chat');
      g.innerHTML = '<span class="ic">💬</span>All'; g.onclick = function () { if (cpOpen && cpTarget === '') { closeChat(); } else { openChat(''); } };
    }
    decorate(); lobbyTab();
  }
  var decT = 0;
  new MutationObserver(function (recs) { var ours = true; for (var i = 0; i < recs.length; i++) { var t = recs[i].target, el = t && (t.nodeType === 1 ? t : t.parentNode); if (!(el && el.closest && el.closest('#phcp'))) { ours = false; break; } } if (ours) { return; } if (!decT) { decT = setTimeout(function () { decT = 0; decorate(); }, 60); } }).observe(D.documentElement, { childList: true, subtree: true });

  /* ---------- the Back button: first press closes what is open, then asks, then leaves ---------- */
  function closeOpen() {
    if (cpOpen) { closeChat(); return true; }
    if (D.body.classList.contains('pmenu')) { D.body.classList.remove('pmenu'); return true; }
    var sh = $('phsheet'); if (sh && sh.classList.contains('on')) { closeSheet(); return true; }
    return false;
  }

  /* ---------- Light mode looks after itself: on after about 30 s of slowness, off only after a few calm minutes ---------- */
  var slowSince = 0, calm = 0, autoLite = false, lastTick = Date.now(), lagAvg = 0;
  function liteWatch() {
    if (!window.S || !S.opts) { return; }
    var now = Date.now(), lag = Math.max(0, now - lastTick - 500); lastTick = now;
    lagAvg = lagAvg * 0.97 + Math.min(lag, 2000) * 0.03;
    if (!S.opts.light) {
      calm = 0;
      if (S.slow) { slowSince = slowSince || now; if (now - slowSince > 30000) { slowSince = 0; autoLite = true; try { window.setLite(); } catch (e) {} } } else { slowSince = 0; }
    } else if (autoLite) {
      if (lagAvg < 40 && !document.hidden) { calm += 500; } else { calm = 0; }
      if (calm > 240000) { calm = 0; autoLite = false; try { window.setLite(); } catch (e) {} }
    }
  }

  /* =================== build 15 =================== */
  /* the side drawer closes by itself 4 seconds after it was opened (touching it starts the 4 seconds again) */
  var drTimer = 0;
  function drawerWatch() {
    if (!D.body.classList.contains('pmenu')) { if (drTimer) { clearTimeout(drTimer); drTimer = 0; } return; }
    if (!drTimer) { drTimer = setTimeout(function () { drTimer = 0; D.body.classList.remove('pmenu'); }, 4000); }
  }
  new MutationObserver(drawerWatch).observe(D.body, { attributes: true, attributeFilter: ['class'] });
  D.addEventListener('pointerdown', function (e) { if (drTimer && e.target.closest && e.target.closest('#rtools')) { clearTimeout(drTimer); drTimer = 0; drawerWatch(); } }, true);

  /* Tiles needed: never more than three tiles, each one fully visible */
  var origFish = window.fitFish;
  window.fitFish = function () {
    if (!on) { return origFish && origFish(); }
    var f = $('fish'), c = D.querySelector('#fish .nxt'); if (!f || !c) { return; }
    var k = c.children, i; f.style.removeProperty('--fnth');
    for (i = 0; i < k.length; i++) { k[i].style.display = i < 3 ? '' : 'none'; }
    var v = k.length ? k[0].offsetHeight : 0;
    while (v > 16 && c.scrollWidth > c.clientWidth + 1) { v -= 2; f.style.setProperty('--fnth', v + 'px'); }
  };

  /* Best box / carousel: jump to the hand I am playing, or to the suggested one */
  function myCard() {
    var hl = listEl(); if (!hl) { return null; }
    var b = hl.querySelector('.hand .pickbtn.on');
    if (!b && window.S && S.playing && S.playing.n) { var all = hl.querySelectorAll('.hand .pickbtn'); for (var i = 0; i < all.length; i++) { if (all[i].getAttribute('data-n') === S.playing.n) { b = all[i]; break; } } }
    return b ? b.closest('.hand') : null;
  }
  function jumpCard(card) {
    var c = cardInfo(); if (!c || !card) { return; }
    var idx = Array.prototype.indexOf.call(c.cards, card); if (idx < 0) { return; }
    cur = nameOf(card); holdUntil = Date.now() + 900;
    c.hl.style.scrollSnapType = 'none';
    try { c.hl.scrollTo({ left: idx * c.st, behavior: 'smooth' }); } catch (e) { c.hl.scrollLeft = idx * c.st; }
    setTimeout(function () { c.hl.style.scrollSnapType = ''; c.hl.scrollLeft = idx * c.st; updatePos(); }, 520);
    card.classList.add('phhit'); setTimeout(function () { card.classList.remove('phhit'); }, 1400);
    buzz(10);
  }
  function jumpMine() { var m = myCard(); if (m) { jumpCard(m); } else { toast('Pick a hand first: press "Play this hand" on a card.'); } }
  function jumpSug() { var c = cardInfo(); if (c && !c.cat) { jumpCard(bestCard(c)); } }
  var origEnsure = ensurePos;
  ensurePos = function () {
    var p = origEnsure(); if (!p) { return p; }
    if (!$('phmine')) {
      var m = D.createElement('button'); m.id = 'phmine'; m.className = 'jm'; m.textContent = '✓ Mine'; m.setAttribute('aria-label', 'Jump to my hand');
      var g = D.createElement('button'); g.id = 'phsug'; g.className = 'jm'; g.textContent = '★ Best'; g.setAttribute('aria-label', 'Jump to the suggested hand');
      var fb = D.createElement('button'); fb.id = 'phfam'; fb.className = 'jm'; fb.textContent = 'Families'; fb.setAttribute('aria-label', 'Jump to a family of hands');
      p.insertBefore(m, $('phptxt')); p.insertBefore(fb, $('phnext')); p.insertBefore(g, $('phnext'));
      m.onclick = jumpMine; g.onclick = jumpSug; fb.onclick = function (e) { e.stopPropagation(); famPanel(true); };
    }
    return p;
  };
  function jumpButtons() {
    var m = $('phmine'), g = $('phsug'); if (!m) { return; }
    var hint = !!(window.S && S.opts && S.opts.hint), c = cardInfo();
    var dis = !myCard(), gd = (hint && c && !c.cat) ? '' : 'none'; if (m.disabled !== dis) { m.disabled = dis; } if (g.style.display !== gd) { g.style.display = gd; }
  }

  /* the top black box: with Hints on it shows the suggestion, with Hints off it shows my chosen hand once I have picked one; touching it jumps to that hand */
  function mineBox() {
    var b = $('best'); if (!b || !window.S || !S.opts) { return; }
    var hintsOff = !S.opts.hint, nm = (S.playing && S.playing.n) || '';
    if (hintsOff && nm && S.phase === 'play') {
      if (b.getAttribute('data-mine') !== nm || !b.classList.contains('mine') || !b.firstChild) {
        b.classList.add('mine'); b.setAttribute('data-mine', nm); b.innerHTML = '<div class="bb"></div><small>MY HAND</small>'; b.firstChild.textContent = '✓ ' + nm;
      }
    } else if (b.classList.contains('mine')) { b.classList.remove('mine'); b.removeAttribute('data-mine'); if (hintsOff) { b.innerHTML = ''; } }
  }
  var origJump = jumpBest;
  jumpBest = function () { var b = $('best'); if (b && b.classList.contains('mine')) { if (Date.now() - lastBest < 400) { return; } lastBest = Date.now(); jumpMine(); return; } origJump(); };

  /* the hand card in the carousel: the biggest tiles (never bigger than the rack tiles) that keep every hand on two lines */
  var fitSig = '';
  function fitHandTiles() {
    if (!on) { return; }
    var c = cardInfo(); if (!c) { return; }
    var pth = Math.max(26, parseFloat(R.style.getPropertyValue('--pth')) || 30);
    var sig = c.cards.length + '|' + c.hl.clientWidth + '|' + pth + '|' + (window.S ? S.hand_no : '') + '|' + c.cards[0].textContent.length + '|' + c.cards[c.cards.length - 1].textContent.length;
    if (sig === fitSig) { return; } fitSig = sig;
    var rows = []; for (var i = 0; i < c.cards.length; i++) { var r = c.cards[i].querySelector('.finrow'); if (r) { rows.push(r); } }
    function lines() {
      var m = 0;
      for (var a = 0; a < rows.length; a++) { var tops = {}, n = 0, ch = rows[a].children; for (var b = 0; b < ch.length; b++) { var t = Math.round(ch[b].offsetTop / 6); if (!tops[t]) { tops[t] = 1; n++; } } if (n > m) { m = n; } }
      return m;
    }
    var ht = pth; R.style.setProperty('--hth', ht + 'px');
    while (ht > 14 && lines() > 2) { ht -= 1; R.style.setProperty('--hth', ht + 'px'); }
    /* if a card only just overflows (a thin scroll bar), shave the tiles a little so the whole card shows */
    function over() { var m = 0; for (var q = 0; q < c.cards.length; q++) { var o = c.cards[q].scrollHeight - c.cards[q].clientHeight; if (o > m) { m = o; } } return m; }
    var guard = 0; while (guard++ < 14 && ht > 20 && over() > 0 && over() <= 36) { ht -= 1; R.style.setProperty('--hth', ht + 'px'); }
    R.setAttribute('data-ht', ht);
  }
  var origUpdate = updatePos;
  updatePos = function () {
    origUpdate();
    var ht = +R.getAttribute('data-ht'); if (ht) { R.style.setProperty('--hth', ht + 'px'); }
    jumpButtons(); mineBox();
    if (on) {
      var c = cardInfo();
      if (c) { var top = c.hl.getBoundingClientRect().top, hh = Math.max(110, Math.floor(window.innerHeight - top - 44)); if (Math.abs(hh - (+R.getAttribute('data-hh') || 0)) > 2) { R.setAttribute('data-hh', hh); R.style.setProperty('--handh', hh + 'px'); } }
      fitHandTiles();
    }
  };
  setInterval(function () { try { updatePos(); } catch (e) {} }, 700);

  window.MJPhone = { check: check, back: closeOpen };
})();

/* Invite sharing on the online lobby: share-sheet / WhatsApp / email / link buttons, and filling the code from an invite link. */
(function () {
  var D = document;
  function P() { try { return parent.MJ || {}; } catch (e) { return {}; } }
  function link(code) { var m = P(); return (m.base || '') + '#join=' + encodeURIComponent(code); }
  function text(name, code) {
    return 'Hi' + (name ? ' ' + name : '') + '! Come and play Mah Jong with me. Tap this link and the game opens with the invitation already filled in:\n\n' + link(code);
  }
  function copyText(t, btn, ok) {
    var done = function () { if (btn) { var o = btn.getAttribute('data-o') || btn.textContent; btn.setAttribute('data-o', o); btn.textContent = ok || 'Copied'; setTimeout(function () { btn.textContent = o; }, 1800); } };
    try { parent.navigator.clipboard.writeText(t).then(done, function () { fallback(t); done(); }); } catch (e) { fallback(t); done(); }
  }
  function fallback(t) { var a = D.createElement('textarea'); a.value = t; D.body.appendChild(a); a.select(); try { D.execCommand('copy'); } catch (e) {} a.remove(); }
  function openUrl(u) { try { window.open(u, '_blank'); } catch (e) { try { parent.open(u, '_blank'); } catch (e2) {} } }
  function mk(label, fn) { var b = D.createElement('button'); b.className = 'sm'; b.textContent = label; b.onclick = fn; return b; }
  function addButtons(ta) {
    var row = ta.nextElementSibling; if (!row || row.getAttribute('data-sh')) { return; }
    row.setAttribute('data-sh', '1');
    var box = D.createElement('div'); box.className = 'row'; box.setAttribute('data-sh', '1'); box.style.flexWrap = 'wrap';
    var st = ta.parentNode.querySelector('.st b'), name = st ? st.textContent : '';
    var code = function () { return ta.value; };
    if (P().canShare && P().canShare()) {
      box.appendChild(mk('Send invite…', function () { P().share(text(name, code()), link(code())); }));
    }
    box.appendChild(mk('WhatsApp', function () { openUrl('https://wa.me/?text=' + encodeURIComponent(text(name, code()))); }));
    box.appendChild(mk('Email', function () { openUrl('mailto:?subject=' + encodeURIComponent('Mah Jong invitation') + '&body=' + encodeURIComponent(text(name, code()))); }));
    box.appendChild(mk('Copy link', function (e) { copyText(link(code()), e.target, 'Link copied'); }));
    box.appendChild(mk('Messenger', function (e) { copyText(text(name, code()), e.target, 'Copied: paste it'); setTimeout(function () { openUrl('https://www.messenger.com/'); }, 600); }));
    box.appendChild(mk('Instagram', function (e) { copyText(text(name, code()), e.target, 'Copied: paste it'); setTimeout(function () { openUrl('https://www.instagram.com/direct/inbox/'); }, 600); }));
    row.parentNode.insertBefore(box, row.nextSibling);
  }
  setInterval(function () {
    var tas = D.querySelectorAll('textarea[readonly][id^="c"]');
    for (var i = 0; i < tas.length; i++) { if (tas[i].value && tas[i].value.length > 40) { addButtons(tas[i]); } }
    var inv = D.getElementById('inv'), j = P().joinCode;
    if (inv && j && !inv.value && !inv.getAttribute('data-j')) { inv.setAttribute('data-j', '1'); inv.value = j; try { inv.dispatchEvent(new Event('input', { bubbles: true })); } catch (e) {} }
  }, 500);
})();

/* ---------- Room codes, open tables and friends (needs the room server; see config.js) ---------- */
(function () {
  var D = document;
  function MJp() { try { return parent.MJ || null; } catch (e) { return null; } }
  function R() { var m = MJp(); return m && m.rooms && m.rooms.enabled() ? m.rooms : null; }
  function $(i) { return D.getElementById(i); }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function ver() { try { return String(S.ver || ''); } catch (e) { return ''; } }
  function inW() { return $('w'); }
  var lastInv = 0, roomVal = '', msg = '', busy = false, tables = null, tAt = 0, promptFor = '';

  function share(text, url, how, btn) {
    var m = MJp();
    if (how === 'send') { m.share(text, url); }
    else if (how === 'wa') { window.open('https://wa.me/?text=' + encodeURIComponent(text), '_blank'); }
    else if (how === 'mail') { window.open('mailto:?subject=' + encodeURIComponent('Mah Jong invitation') + '&body=' + encodeURIComponent(text)); }
    else { try { parent.navigator.clipboard.writeText(how === 'link' ? url : text); } catch (e) {} if (btn) { var o = btn.getAttribute('data-o') || btn.textContent; btn.setAttribute('data-o', o); btn.textContent = 'Copied'; setTimeout(function () { btn.textContent = o; }, 1600); }
      if (how === 'msgr') { setTimeout(function () { window.open('https://www.messenger.com/', '_blank'); }, 500); } if (how === 'ig') { setTimeout(function () { window.open('https://www.instagram.com/direct/inbox/', '_blank'); }, 500); } }
  }

  /* ----- host ----- */
  function hostTick(r) {
    var h = S.host; if (!h || h.status === 'starting' || h.status === 'nonet') { return; }
    r.inLobby();
    var occ = 0, inv = 0, offers = {}, i;
    for (i = 0; i < h.slots.length; i++) {
      var st = h.slots[i].state;
      if (st === 'linked' || st === 'seated' || st === 'connecting') { occ++; }
      if (st === 'invited') { inv++; if (h.slots[i].code) { offers[h.slots[i].id] = h.slots[i].code; } }
    }
    var free = Math.max(0, 3 - occ);
    var nms = [S.name || 'Host']; for (i = 0; i < h.slots.length; i++) { var sx = h.slots[i]; if ((sx.state === 'linked' || sx.state === 'seated' || sx.state === 'connecting') && sx.name) { nms.push(sx.name); } }
    r.setInfo({ free: free, name: S.name || '', names: nms, playing: false });
    if (!r.longMode) {
      r.setOffers(offers);
      var want = Math.min(free, 2);
      if (inv < want && Date.now() - lastInv > 1500 && r.host) { lastInv = Date.now(); try { net('invite'); } catch (e) {} }
      var reps = r.takeReplies(); for (i = 0; i < reps.length; i++) { try { net('reply', reps[i].slot, reps[i].code); } catch (e) {} }
    }
    D.body.classList.toggle('roomon', !r.longMode && !!r.host);
    if (!r.host && !r.making) { r.ensureRoom(S.name || 'Host', ver()); }
    drawRoomCard(r);
  }
  function drawRoomCard(r) {
    var w = inW(), c = $('roomcard'); if (!w) { return; }
    var key = r.longMode + '|' + r.state + '|' + (r.host ? r.host.room : '') + '|' + r.priv + '|' + !!r.making;
    if (c && c.getAttribute('data-k') === key) { return; }
    if (!c) { c = D.createElement('div'); c.id = 'roomcard'; c.className = 'card'; var f = w.querySelector('.card'); if (f && f.nextSibling) { w.insertBefore(c, f.nextSibling); } else { w.appendChild(c); } }
    c.setAttribute('data-k', key);
    var html = '<h3>Room code</h3>';
    if (r.longMode) {
      html += '<div class="sm">Using long invitation codes. <button class="sm" id="rcs">Use the lobby instead</button></div>';
    } else if (r.host) {
      var link = r.link(r.host.room);
      html += '<div class="row" style="gap:14px;flex-wrap:wrap"><label><input type="radio" name="rpv" id="rpo" ' + (r.priv ? '' : 'checked') + '> <b>Open table</b> (shown in the lobby; anyone can sit down with one tap, no code)</label>' +
        '<label><input type="radio" name="rpv" id="rpp" ' + (r.priv ? 'checked' : '') + '> <b>Private table</b> (shown in the lobby, but a code is needed)</label></div>';
      if (r.priv) {
        html += '<div style="font:700 44px/1.1 Georgia,serif;letter-spacing:.18em;text-align:center;color:#ffd54a;margin:6px 0">' + r.host.room + '</div>' +
          '<div class="row" style="justify-content:center"><button class="sm" id="rcc">Copy invite code</button></div>' +
          '<div class="sm" style="text-align:center">Send this code to your friends. They choose <b>Multiplayer</b>, pick your table in the lobby and type the code, or just tap the link below.</div>';
      } else {
        html += '<div class="sm" style="text-align:center;margin:8px 0">Your table is listed in the lobby as <b>Open</b>. Friends just tap <b>Take Seat</b>. No code to type.</div>';
      }
      html += '<div class="row" id="rcb" style="flex-wrap:wrap"></div>';
      setTimeout(function () {
        var b = $('rcb'); if (!b) { return; }
        var text = 'Come and play Mah Jong with me! Tap this link:\n\n' + link;
        var m = MJp(), defs = [['Send...', 'send'], ['WhatsApp', 'wa'], ['Email', 'mail'], ['Copy link', 'link'], ['Messenger', 'msgr'], ['Instagram', 'ig']];
        defs.forEach(function (d) { if (d[1] === 'send' && !(m.canShare && m.canShare())) { return; } var x = D.createElement('button'); x.className = 'sm'; x.textContent = d[0]; x.onclick = function () { share(text, link, d[1], x); }; b.appendChild(x); });
        var po = $('rpo'), pp = $('rpp');
        if (po) { po.onchange = function () { r.priv = false; r.setPriv && r.setPriv(); c.removeAttribute('data-k'); }; }
        if (pp) { pp.onchange = function () { r.priv = true; r.setPriv && r.setPriv(); c.removeAttribute('data-k'); }; }
        var cc = $('rcc'); if (cc) { cc.onclick = function () { try { parent.navigator.clipboard.writeText(r.host.room); } catch (e) { fallback(r.host.room); } cc.textContent = 'Copied'; setTimeout(function () { cc.textContent = 'Copy invite code'; }, 1600); }; }
      }, 0);
    } else if (r.state === 'down') {
      html += '<div class="msg">Could not reach the room server. Use the long invitation codes below, or <button class="sm" id="rcr">try again</button>.</div>';
      setTimeout(function () { var t = $('rcr'); if (t) { t.onclick = function () { r.state = 'idle'; r.ensureRoom(S.name || 'Host', ver()); c.removeAttribute('data-k'); }; } }, 0);
    } else {
      html += '<div class="st warn">Waking the room server... the first time can take up to a minute.</div>';
    }
    c.innerHTML = html;
    var s = $('rcs'); if (s) { s.onclick = function () { r.longMode = false; c.removeAttribute('data-k'); }; }
  }

  /* ----- guest ----- */
  function guestTick(r) {
    var g = S.guest, w = inW(); if (!w) { return; }
    var fresh = !g || g.status === 'rejected' || (g.status === 'lost' && !g.reply);
    if (!fresh) {
      if (g && g.reply && r.pending && !r.pending.sent) { r.sendReply(g.reply); }
      var jc = $('joincard'); if (jc) { jc.remove(); }
      var rj = !!(r.pending && g && g.status !== 'connected' && !r.longGuest);
      D.body.classList.toggle('roomjoin', rj);
      var m2 = $('rjmsg');
      if (rj && !m2) { m2 = D.createElement('div'); m2.id = 'rjmsg'; m2.className = 'st warn'; m2.textContent = 'Connecting through the room... this takes a few seconds. If it does not connect, press Cancel and try again.'; var cd = w.querySelector('.card h3'); if (cd) { cd.parentNode.insertBefore(m2, cd.nextSibling); } }
      if (!rj && m2) { m2.remove(); }
      return;
    }
    D.body.classList.remove('roomjoin'); if (r.pending && Date.now() - (r.pendingAt || 0) > 20000) { r.pending = null; }
    var m = MJp();
    if (!roomVal) { roomVal = (r.autoRoom || m.roomJoin || '').toUpperCase(); if (roomVal) { try { parent.MJ.bannerOff && parent.MJ.bannerOff(); } catch (e) {} } }
    var c = $('joincard');
    if (!c) {
      c = D.createElement('div'); c.id = 'joincard'; c.className = 'card';
      c.innerHTML = '<h3>Room code</h3><div class="row"><input id="rm" class="w" maxlength="4" placeholder="4-letter code" autocapitalize="characters" autocomplete="off" style="flex:1;text-transform:uppercase;font:700 22px Georgia,serif;letter-spacing:.2em;text-align:center">' +
        '<button class="big" id="rmgo">Join table</button></div><div id="rmmsg" class="sm"></div><div id="rmtab"></div><small>Or paste a long invitation code below.</small>';
      var f = w.querySelector('.card'); if (f && f.nextSibling) { w.insertBefore(c, f.nextSibling); } else { w.appendChild(c); }
      var inp = $('rm'); inp.value = roomVal;
      inp.oninput = function () { roomVal = inp.value.toUpperCase().replace(/[^A-Z]/g, ''); inp.value = roomVal; };
      $('rmgo').onclick = function () { go(r, roomVal); };
    }
    $('rmmsg').innerHTML = esc(msg);
    if (Date.now() - tAt > 2500 && !busy) { tAt = Date.now(); r.tables().then(function (t) { tables = t; drawTables(r); }); }
    drawTables(r);
    if (r.autoGo && roomVal.length === 4 && !busy) { r.autoGo = false; go(r, roomVal); }
    if (S.lobby === 'lost' && lastRoom() && !busy && (r.retry || 0) < 3 && Date.now() - (r.retryAt || 0) > 8000) { r.retry = (r.retry || 0) + 1; r.retryAt = Date.now(); roomVal = roomVal || lastRoom(); r.autoGo = true; }
  }
  function drawTables(r) {
    var d = $('rmtab'); if (!d) { return; }
    var key = JSON.stringify((tables || []).map(function (t) { return [t.rid, t.host, t.free, t.status, t.priv, t.names]; })) + '|' + promptFor + '|' + (tables === null) + '|' + r.state;
    if (d.getAttribute('data-k') === key) { return; } d.setAttribute('data-k', key);
    var oldI = d.querySelector('input'), keepVal = oldI ? oldI.value : '', hadFocus = !!oldI && D.activeElement === oldI;
    if (tables === null) { d.innerHTML = '<small>Looking for tables...' + (r.state === 'waking' ? ' (waking the room server, up to a minute)' : '') + '</small>'; return; }
    if (!tables.length) { d.innerHTML = '<small>No tables right now. Ask a friend to host one.</small>'; return; }
    d.innerHTML = '<h3>Lobby</h3>';
    tables.forEach(function (t) {
      var row = D.createElement('div'); row.className = 'card'; row.style.cssText = 'margin:6px 0;padding:8px';
      var stTxt = t.status === 'playing' ? 'In Progress' : (t.status === 'full' ? 'Full' : 'Open (Waiting for players)');
      var seats = (4 - (t.free || 0)) + ' / 4 Players';
      row.innerHTML = '<div><b>' + esc(t.host) + '</b> ' + (t.priv ? '<span class="sm" style="background:#6a3d00;color:#ffd9a0;padding:1px 7px;border-radius:9px">Private (Code Required)</span>' : '<span class="sm" style="background:#14532d;color:#c8f7d6;padding:1px 7px;border-radius:9px">Open</span>') + '</div>' +
        '<div class="sm">' + seats + (t.names && t.names.length ? ' &middot; ' + esc(t.names.join(', ')) : '') + ' &middot; ' + stTxt + '</div>';
      var can = t.status === 'waiting' && t.free > 0;
      var b = D.createElement('button'); b.className = 'sm'; b.textContent = 'Take Seat'; b.disabled = !can; b.style.margin = '4px 6px 0 0';
      b.onclick = function () { if (t.priv) { promptFor = t.rid; drawTables(r); } else { go(r, t.room); } };
      row.appendChild(b);
      var vb = D.createElement('button'); vb.className = 'sm'; vb.textContent = 'View'; vb.style.margin = '4px 6px 0 0';
      vb.onclick = function () { if (t.priv) { promptFor = 'v' + t.rid; drawTables(r); } else { try { parent.MJ.spec.view(t.room, '', t.host + "'s table"); } catch (e) {} } };
      row.appendChild(vb);
      if (promptFor === t.rid || promptFor === 'v' + t.rid) {
        var pr = D.createElement('div'); pr.style.marginTop = '6px';
        pr.innerHTML = '<input class="w" maxlength="4" placeholder="4-character code" autocapitalize="characters" autocomplete="off" style="width:9em;text-transform:uppercase;font:700 18px Georgia,serif;letter-spacing:.2em;text-align:center"> <button class="sm">' + (promptFor.charAt(0) === 'v' ? 'View' : 'Take Seat') + '</button> <button class="sm">Cancel</button><div class="sm" style="color:#ffb4a8"></div>';
        var inp = pr.querySelector('input'), bs = pr.querySelectorAll('button'), em = pr.querySelector('div');
        bs[0].onclick = function () { var c2 = inp.value.toUpperCase().replace(/[^A-Z]/g, ''); if (c2.length !== 4) { em.textContent = 'Type the 4-character code.'; return; } if (promptFor.charAt(0) === 'v') { promptFor = ''; try { parent.MJ.spec.view(c2, t.rid, t.host + "'s table"); } catch (e) {} drawTables(r); return; } go(r, c2, t.rid, em); };
        bs[1].onclick = function () { promptFor = ''; drawTables(r); };
        row.appendChild(pr); inp.value = keepVal; setTimeout(function () { if (hadFocus || !keepVal) { inp.focus(); } }, 0);
      }
      d.appendChild(row);
    });
  }
  function lastRoom() { try { var o = JSON.parse(parent.localStorage.getItem('mjlast') || 'null'); return (o && o.live && Date.now() - o.t < 30 * 60e3) ? o.room : ''; } catch (e) { return ''; } }
  function go(r, code, rid, em) {
    if (busy) { return; } r.joinT = Date.now();
    if (!code || code.length !== 4) { msg = 'Type the 4-letter room code.'; $('rmmsg').innerHTML = esc(msg); return; }
    busy = true; msg = r.state === 'ready' ? 'Joining...' : 'Waking the room server... the first time can take up to a minute.'; $('rmmsg').innerHTML = esc(msg);
    var nm = ($('nm') && $('nm').value) || S.name || 'Friend';
    r.take(code, nm, ver(), rid).then(function (j) {
      busy = false;
      if (j.slot) { msg = ''; try { parent.localStorage.setItem('mjlast', JSON.stringify({ room: code, t: Date.now(), live: 1 })); } catch (e) {} try { net('gjoin', nm, j.offer); } catch (e) {} return; }
      if ((j.error === 'badcode' || j.error === 'noroom') && em) { em.textContent = 'That code is not right for this table.'; }
      msg = j.error === 'badcode' ? 'That code is not right for this table.' : j.error === 'playing' ? 'That game has already started.' : j.error === 'noroom' ? 'No table has that code. Check it with your friend.' :
        j.error === 'full' ? 'That table is full (or its invitations are used up). Ask the host to try again.' :
        j.error === 'version' ? 'That table is running a different version of the game. Refresh this page to get the latest, and ask your friend to do the same.' :
        'Could not reach the room server. Try again, or use a long invitation code.';
      var m = $('rmmsg'); if (m) { m.innerHTML = esc(msg); }
    });
  }

  /* ----- start screen: a Friends button ----- */
  function chooseTick(r) {
    var w = inW(); if (!w || $('frbtn')) { return; }
    var big = w.querySelectorAll('button.big'); if (!big.length) { return; }
    var row = big[0].parentNode, b = D.createElement('button'); b.id = 'frbtn'; b.className = 'big'; b.style.background = '#46d36b'; b.style.borderColor = '#8af0a5'; b.textContent = 'Friends';
    b.onclick = function () { MJp().friends.open(); }; row.appendChild(b);
  }


  /* ----- help when the room server cannot be reached (Brave Shields is the usual cause) ----- */
  var BRAVE = false, braveAsked = false, since = 0;
  function askBrave() {
    if (braveAsked) { return; } braveAsked = true;
    try { var nb = (parent.navigator && parent.navigator.brave) || navigator.brave; if (nb && nb.isBrave) { nb.isBrave().then(function (v) { BRAVE = !!v; }); } } catch (e) {}
  }
  function braveSeen() { try { return parent.localStorage.getItem('mjbraveok') === '1'; } catch (e) { return false; } }
  function braveSet() { try { parent.localStorage.setItem('mjbraveok', '1'); } catch (e) {} }
  var STEPS = '<ol style="margin:6px 0 6px 18px;padding:0">' +
    '<li>Look at the right-hand end of the address bar and tap the <b>orange lion icon</b> <span style="display:inline-block;background:#fb542b;color:#fff;border-radius:6px;padding:0 6px;font-size:13px">&#129409;</span>.</li>' +
    '<li>Switch the big toggle at the top <b>off</b>, so it says <i>Shields are DOWN for this site</i>.</li>' +
    '<li>The page reloads. If it does not, reload it yourself and open Multiplayer again.</li></ol>' +
    '<div class="sm">This only turns Shields off for this game, not for the rest of the web.</div>';

  function specState() {
    try {
      if (S.online && S.online.role === 'host' && S.names && S.names.length === 4 && S.hand_no) {
        var ps = [], i;
        for (i = 0; i < 4; i++) { ps.push({ name: S.names[i], wind: S.winds && S.winds[i], hands: [{ count: (S.conc || [])[i] || 0, sets: (S.sets || [])[i] || [] }], disc: ((S.disc || [])[i] || []).map(function (d) { return d[0]; }) }); }
        return { kind: 'n', title: 'Classic Mah Jong', wall: S.wall, turn: S.turn, over: S.phase === 'over', msg: S.phase === 'over' ? 'This hand is finished' : '', players: ps };
      }
    } catch (e) {}
    return { kind: 'wait' };
  }
  function helpNote(r) {
    var w = inW(); askBrave(); var b = $('bravebox');
    if (!w || !(S.lobby === 'host' || S.lobby === 'join' || S.lobby === 'lost' || $('w'))) { if (b) { b.remove(); } since = 0; return; }
    if (!since) { since = Date.now(); }
    var failing = r.state === 'down' || (r.state === 'waking' && Date.now() - since > 25000) || (S.lobby === 'join' && tables === null && r.state === 'ready' && Date.now() - since > 12000);
    var mode = failing ? 'fail' : (BRAVE && !braveSeen() ? 'first' : '');
    if (!mode) { if (b) { b.remove(); } return; }
    var key = mode + '|' + BRAVE;
    if (b && b.getAttribute('data-k') === key) { return; }
    if (!b) { b = D.createElement('div'); b.id = 'bravebox'; b.className = 'card'; b.style.cssText = 'border:2px solid #e8c66a;background:#2b2410'; w.insertBefore(b, w.firstChild); }
    b.setAttribute('data-k', key);
    var h;
    if (mode === 'fail') {
      h = '<h3>Cannot reach the multiplayer server</h3>' + (BRAVE ? '<div>You are using <b>Brave</b>. Its Shields are the usual reason. To fix it:</div>' + STEPS : '<div>Check your internet connection and try again. If the server was asleep it can take up to a minute to wake up. Some privacy or ad-blocking settings can also block it: try turning them off for this site.</div>');
    } else {
      h = '<h3>Using Brave?</h3><div>Brave\'s Shields can block online play. If a table does not appear or a friend cannot join, do this:</div>' + STEPS + '<div style="margin-top:6px"><button class="sm" id="braveok">Got it</button></div>';
    }
    b.innerHTML = h;
    var ok = $('braveok'); if (ok) { ok.onclick = function () { braveSet(); b.remove(); }; }
  }

  setInterval(function () {
    var r = R(); if (!r) { return; }
    try {
      if (!window.S) { return; }
      helpNote(r);
      if (S.lobby === 'host' || (S.online && S.online.role === 'host')) { try { parent.MJ.spec.cast(specState()); } catch (e) {} }
      if (S.online) { r.retry = 0; }
      if (S.lobby === 'host') { hostTick(r); }
      else if (S.lobby === 'join' || S.lobby === 'lost') { guestTick(r); }
      else if ($('w')) { chooseTick(r); }
      if (S.online && S.online.role === 'host') { r.setInfo({ playing: true, names: (S.online.humans || []).slice(0, 4) }); }
      if (S.lobby === 'host' || (S.online && S.online.role === 'host')) { r.alive(); }
    } catch (e) {}
  }, 600);
})();
'''
