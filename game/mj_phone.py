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
body.phone #phfr{position:fixed;right:64px;bottom:10px;z-index:260;height:46px;padding:0 12px;border-radius:23px;background:#0a2c1e;border:2px solid #4d6a57;color:#f4ecd0;font:600 14px system-ui,sans-serif;box-shadow:0 3px 10px #0008}
body.phone #phfr b{color:#46d36b}
body.phone #phgc{display:none;margin:2px auto 0;width:46px;height:46px;border-radius:50%;border:2px solid #6b5a8a;background:#3a2a52;color:#f4ecd0;font:600 9px system-ui;padding:0;flex:none;position:relative}
body.phone.online #phgc{display:block}
body.phone #phgc .ic{font-size:18px;display:block;line-height:1}
/* who is who */
body.phone .opp .fc{box-shadow:0 0 0 3px #3a4a40}
body.phone .opp.hum .fc{box-shadow:0 0 0 3px #46d36b}
body.phone .opp.cpu .fc{box-shadow:0 0 0 2px #8a8a8a;outline:2px dashed #8a8a8a;outline-offset:2px}
body.phone .opp.gone .fc{filter:grayscale(1) opacity(.55);box-shadow:0 0 0 3px #c0392b}
body.phone .opp.fon .fc{box-shadow:0 0 0 3px #46d36b,0 0 10px #46d36b}
body.phone .opp .badge{position:absolute;right:6px;top:30px;width:18px;height:18px;border-radius:50%;background:#222;border:1px solid #888;font-size:11px;line-height:16px;text-align:center}
body.phone .opp.fl .fc{animation:phfl .7s infinite alternate}
@keyframes phfl{from{box-shadow:0 0 0 3px #ffd54a}to{box-shadow:0 0 0 6px #ffd54a,0 0 16px #ffd54a}}
body.phone .opp .cn,body.phone #phgc .cn{position:absolute;right:2px;top:-2px;min-width:18px;height:18px;border-radius:9px;background:#e74c3c;color:#fff;font:700 11px/18px system-ui;text-align:center;padding:0 4px}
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
    var w = window.innerWidth, h = window.innerHeight, c = cols();
    var cw = (w - 16 - 8 - (c - 1) * 3) / c;
    var th = Math.floor(cw / 0.76) - 1;
    th = Math.max(40, Math.min(th, Math.floor(h * (BIG ? 0.1 : 0.066))));
    R.style.setProperty('--pth', th + 'px');
    R.style.setProperty('--pcols', c);
  }

  /* ---------- top bar and side menu ---------- */
  function menuBtn(label, fn, keep) {
    var b = D.createElement('button'); b.textContent = label;
    b.onclick = function () { if (!keep) { D.body.classList.remove('pmenu'); } fn(); };
    return b;
  }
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
    x.appendChild(menuBtn('Hand finder', function () { var t = $('hftab'); if (t) { t.click(); } }));
    x.appendChild(menuBtn('Game help', function () { if (window.openGuide) { window.openGuide('use'); } }));
    var bb = menuBtn(BIG ? 'Tiles: large' : 'Tiles: normal', function () {
      BIG = !BIG; store('mjphone.big', BIG ? '1' : '0'); bb.textContent = BIG ? 'Tiles: large' : 'Tiles: normal'; sizeTiles(); }, true);
    x.appendChild(bb);
    var M = function () { try { return parent.MJ; } catch (e) { return null; } };
    x.appendChild(menuBtn('Install app', function () {
      var r = M() && M().install(); var m = { ios: 'On iPhone: tap the Share button in Safari, then Add to Home Screen.', installed: 'Already installed as an app.', manual: 'Open your browser menu and choose Install app, or Add to Home screen.', prompted: '' }[r] || '';
      if (m) { toast(m); } }));
    x.appendChild(menuBtn('Friends', function () { if (M() && M().friends) { M().friends.open(); } }));
    x.appendChild(menuBtn('Send problem report', function () { if (M()) { M().report(); toast('A report file was saved to your downloads. Please send it to Chris.'); } }));
    x.appendChild(menuBtn('Main menu (leave game)', function () {
      if (window.confirm('Leave this game and go back to the start? Your records are kept.')) { var m = M(); if (m) { m.mainMenu(); } }
    }));
    x.appendChild(menuBtn('Save records', function () { if (M()) { M().backup(); toast('Backup file saved to your downloads.'); } }));
    x.appendChild(menuBtn('Restore records', function () { if (M()) { M().restore(); } }));
    var sw = $('swrows'); if (sw) { var h = D.createElement('h4'); h.textContent = 'TILES'; x.appendChild(h); while (sw.firstChild) { x.appendChild(sw.firstChild); } }
    if (sc) { sc.appendChild(x); }
  }

  /* ---------- which hand card is showing ---------- */
  var cur = '';
  var cardInfo;
  function nameOf(card) { var b = card && card.querySelector('.pickbtn'); return b ? b.getAttribute('data-n') : ''; }
  var advBusy = false;
  function keepCard() {                              // the list is rebuilt after every turn: stay on the same hand
    if (!on || advBusy) { return; }
    var hl = D.querySelector('#adv .handlist'); if (!hl || !cur) { updatePos(); return; }
    var c = cardInfo(); if (c && nameOf(c.cards[c.i]) === cur) { updatePos(); return; }
    var cards = hl.querySelectorAll('.hand');
    for (var i = 0; i < cards.length; i++) {
      if (nameOf(cards[i]) === cur) { advBusy = true; hl.style.scrollSnapType = 'none'; hl.scrollLeft = i * (hl.clientWidth + 10); hl.style.scrollSnapType = ''; advBusy = false; break; }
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
    p.querySelector('.pvl').textContent = label || '';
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
    var z = zoneOf(G.x, G.y), o = G.origin, turn = !!(S && S.canDiscard);
    if (z === 'up') { return turn ? 'discard' : 'wait'; }
    if (o === 'rack') { return (z === 'tray' || z === 'down') ? 'lock' : 'pick'; }
    return (z === 'rack') ? 'unlock' : (z === 'tray' ? 'pick' : (z === 'down' ? 'pick' : 'pick'));
  }
  var LABEL = { discard: 'Release to DISCARD', lock: 'Release to LOCK', unlock: 'Release to UNLOCK', wait: 'Not your turn yet', pick: '' };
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
  }
  function onDown(e) {
    if (!on || e.pointerType === 'mouse' || !S || (S.swap && S.swap.pick)) { return; }
    var inRack = e.target.closest && e.target.closest('#rack'), inTray = e.target.closest && e.target.closest('#tray');
    if (!inRack && !inTray) { return; }
    closeSheet();
    var origin = inTray ? 'tray' : 'rack', el = nearest(origin, e.clientX, e.clientY); if (!el) { return; }
    e.preventDefault(); e.stopPropagation();
    G = { origin: origin, x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, t0: Date.now(), el: el, mode: 'pick', moved: false, id: e.pointerId };
    refresh();
  }
  function onMove(e) {
    if (!G || e.pointerId !== G.id) { return; }
    e.preventDefault(); e.stopPropagation();
    G.x = e.clientX; G.y = e.clientY;
    if (Math.abs(G.x - G.x0) + Math.abs(G.y - G.y0) > 9) { G.moved = true; }
    // a mostly-up-or-down pull picks the tile up: it then follows the finger and is dropped on the board (discard) or the Locked row (lock)
    if (!G.drag && Math.abs(G.y - G.y0) > 14 && Math.abs(G.y - G.y0) > Math.abs(G.x - G.x0) * 0.8) { G.drag = true; buzz(10); }
    refresh();
  }
  function onUp(e) {
    if (!G || e.pointerId !== G.id) { return; }
    e.preventDefault(); e.stopPropagation();
    var g = G; G = null; hidePreview(); mark(null); clearZones();
    lastTap = Date.now();
    if (!g.moved && Date.now() - g.t0 < 450) { openSheet(g.el); return; }     // a plain tap: buttons instead
    var id = +g.el.getAttribute('data-id');
    if (g.mode === 'discard') { buzz(25); discardTile(id); }
    else if (g.mode === 'lock' || g.mode === 'unlock') { buzz(25); stage(id); }
  }
  function clearZones() { D.body.classList.remove('phz-discard', 'phz-lock', 'phz-unlock', 'phdrag'); }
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
    if (on) { sizeTiles(); keepCard(); turnWatch(); phoneDefaults(); extras(); }
    liteWatch();
  }
  window.addEventListener('resize', check);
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
    var p = $('phpos'); if (!p) { return null; }
    if (!$('phprev')) {
      p.innerHTML = '<button id="phprev" aria-label="Previous hand">◀</button><span id="phptxt"></span><button id="phnext" aria-label="Next hand">▶</button>';
      $('phprev').onclick = function () { stepBy(-1); }; $('phnext').onclick = function () { stepBy(1); };
    }
    return p;
  }
  var tabSig = '';
  function updatePos() {
    var p = ensurePos(), c = cardInfo(); if (!p) { return; }
    var tb = $('phtabs'); if (!tb) { tb = D.createElement('div'); tb.id = 'phtabs'; }
    if (!c) { $('phptxt').textContent = ''; if (tb.parentNode) { tb.remove(); } return; }
    var tgt = c.cat ? $('catalog') : $('adv');
    if (c.cat) { if (tb.nextSibling !== p) { tgt.parentNode.insertBefore(tb, tgt); } if (p.nextSibling !== tgt) { tgt.parentNode.insertBefore(p, tgt); } }
    else { if (tb.parentNode) { tb.remove(); } if (p.nextSibling !== tgt) { tgt.parentNode.insertBefore(p, tgt); } }
    $('phptxt').textContent = 'Hand ' + (c.i + 1) + ' of ' + c.cards.length + (c.cat ? '' : ', best first');
    cur = nameOf(c.cards[c.i]);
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
    if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { if (on && stepBy(e.key === 'ArrowRight' ? 1 : -1)) { e.preventDefault(); } }
  });
  D.addEventListener('scroll', function (e) { var t = e.target; if (on && t && (t.id === 'catalog' || (t.classList && t.classList.contains('handlist')))) { updatePos(); } }, true);

  /* ---------- who is who, avatars that flash, chat on the avatars ---------- */
  var GC = null, rd = {}, cpTarget = '', cpOpen = false, base = false;
  function ME() { return (window.S && S.me) || ''; }
  function FR() { try { return parent.MJ && parent.MJ.friends; } catch (e) { return null; } }
  function friendsOn() {
    var o = {}, n = 0;
    try { ((FR() && FR().status && FR().status.friends) || []).forEach(function (x) { if (x.online) { n++; o[(x.name || '').toLowerCase()] = 1; } }); } catch (e) {}
    return { map: o, n: n };
  }
  function keyOf(m) { return m.to ? (m.n === ME() ? m.to : m.n) : ''; }
  function counts() {
    var L = (window.S && S.chat) || [], c = {}, me = ME();
    L.forEach(function (m) { if (m.k === 's' || m.n === me || (m.to && m.to !== me)) { return; } var k = keyOf(m); c[k] = (c[k] || 0) + 1; });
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
      if (ic) { if (!bd && fc) { bd = D.createElement('span'); bd.className = 'badge'; e.appendChild(bd); } if (bd) { bd.textContent = ic; } } else if (bd) { bd.remove(); }
      var n = hum ? (u[nm] || 0) : 0, cn = e.querySelector('.cn');
      e.classList.toggle('fl', n > 0);
      if (n) { if (!cn) { cn = D.createElement('span'); cn.className = 'cn'; e.appendChild(cn); } cn.textContent = n; } else if (cn) { cn.remove(); }
    }
    var gc = GC, op = $('opps');
    if (gc && op && gc.parentNode !== op) { op.appendChild(gc); }
    if (gc) { var g = u[''] || 0, gn = gc.querySelector('.cn'); gc.classList.toggle('fl', g > 0); if (g) { if (!gn) { gn = D.createElement('span'); gn.className = 'cn'; gc.appendChild(gn); } gn.textContent = g; } else if (gn) { gn.remove(); } }
    var fr = $('phfr'); if (fr) { fr.innerHTML = '👥 <b>' + fo.n + '</b>'; }
    var av = $('meav'); if (av) { av.classList.toggle('thinking', D.body.classList.contains('thinking')); }
    if (cpOpen) { renderPanel(); }
    // the little i on each hand
    var hs = D.querySelectorAll('.hand:not([data-ib])');
    for (var h = 0; h < hs.length; h++) {
      hs[h].setAttribute('data-ib', '1'); var hd = hs[h].querySelector('.head'); if (!hd) { continue; }
      var b = D.createElement('button'); b.className = 'infob'; b.textContent = 'i'; b.setAttribute('aria-label', 'About this hand');
      (function (card, bt) { bt.onclick = function (ev) { ev.stopPropagation(); card.classList.toggle('showinfo'); }; })(hs[h], b);
      hd.appendChild(b);
    }
  }
  function renderPanel() {
    var p = $('phcp'); if (!p) { return; }
    var me = ME(), L = (S.chat || []).filter(function (m) { return cpTarget ? (m.to && (m.n === me ? m.to : m.n) === cpTarget && (m.n === me || m.n === cpTarget)) : !m.to; });
    var sig = cpTarget + '|' + L.length + '|' + (L.length ? L[L.length - 1].x : ''); var ml = $('phcl');
    $('phct').textContent = cpTarget ? 'Private chat with ' + cpTarget : 'Table chat (everyone)';
    $('phcd').style.display = cpTarget && seatOf(cpTarget) > 0 ? '' : 'none';
    $('phcg').style.display = cpTarget ? '' : 'none';
    if (ml.getAttribute('data-s') !== sig) {
      ml.setAttribute('data-s', sig); ml.innerHTML = '';
      L.forEach(function (m) { var d = D.createElement('div'); if (m.k === 's') { d.className = 's'; d.textContent = m.x; } else { var b = D.createElement('b'); b.textContent = m.n + ': '; d.appendChild(b); d.appendChild(D.createTextNode(m.x)); } ml.appendChild(d); });
      ml.scrollTop = ml.scrollHeight;
    }
  }
  function openChat(k) {
    var p = $('phcp');
    if (!p) {
      p = D.createElement('div'); p.id = 'phcp';
      p.innerHTML = '<div class="hd"><span id="phct"></span><button id="phcg">Everyone</button><button id="phcd">Discards</button><button id="phcx">Close</button></div><div class="ml" id="phcl"></div><div class="qk" id="phcq"></div><div class="in"><input id="phci" maxlength="200" placeholder="Type a message" enterkeyhint="send"><button id="phcs">Send</button></div>';
      D.body.appendChild(p);
      $('phcx').onclick = closeChat; $('phcg').onclick = function () { openChat(''); };
      $('phcd').onclick = function () { var q = seatOf(cpTarget); closeChat(); if (q > 0 && window.toggleOpen) { window.toggleOpen(q); } };
      var send = function () { var x = $('phci'), t = x.value.trim(); if (t && window.py_net) { window.py_net('chat', t, cpTarget); } x.value = ''; };
      $('phcs').onclick = send; $('phci').onkeydown = function (e) { if (e.key === 'Enter') { send(); } };
      var q = window.QUICK || ['Hello!', 'Good luck', 'Well played', 'One moment'];
      q.forEach(function (t) { var b = D.createElement('button'); b.textContent = t; b.onclick = function () { if (window.py_net) { window.py_net('chat', t, cpTarget); } }; $('phcq').appendChild(b); });
    }
    cpTarget = k || ''; cpOpen = true; p.classList.add('on'); $('phcl').removeAttribute('data-s'); renderPanel(); decorate();
  }
  function closeChat() { cpOpen = false; var p = $('phcp'); if (p) { p.classList.remove('on'); } decorate(); }
  D.addEventListener('click', function (e) {
    if (!on || !e.target.closest) { return; }
    var o = e.target.closest('.opp.hum');
    if (o && !e.target.closest('.dlp')) {
      var all = D.querySelectorAll('#opps .opp'), i = Array.prototype.indexOf.call(all, o), nm = S.names[i + 1];
      e.stopPropagation(); e.preventDefault(); if (cpOpen && cpTarget === nm) { closeChat(); } else { openChat(nm); }
    }
  }, true);
  function extras() {
    if (!$('phmenu')) { return; }
    if (!$('phfr')) {
      var f = D.createElement('button'); f.id = 'phfr'; f.setAttribute('aria-label', 'Friends');
      f.onclick = function () { try { parent.MJ.friends.open(); } catch (e) {} }; D.body.appendChild(f);
    }
    if (!GC) {
      var g = GC = D.createElement('button'); g.id = 'phgc'; g.setAttribute('aria-label', 'Table chat');
      g.innerHTML = '<span class="ic">💬</span>All'; g.onclick = function () { if (cpOpen && cpTarget === '') { closeChat(); } else { openChat(''); } };
    }
    decorate();
  }
  var decT = 0;
  new MutationObserver(function () { if (on && !decT) { decT = setTimeout(function () { decT = 0; decorate(); }, 60); } }).observe(D.documentElement, { childList: true, subtree: true });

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
  var lastInv = 0, roomVal = '', msg = '', busy = false, tables = null, tAt = 0;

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
    r.setInfo({ free: free, name: S.name || '' });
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
    var key = r.longMode + '|' + r.state + '|' + (r.host ? r.host.room : '') + '|' + r.wantOpen + '|' + !!r.making;
    if (c && c.getAttribute('data-k') === key) { return; }
    if (!c) { c = D.createElement('div'); c.id = 'roomcard'; c.className = 'card'; var f = w.querySelector('.card'); if (f && f.nextSibling) { w.insertBefore(c, f.nextSibling); } else { w.appendChild(c); } }
    c.setAttribute('data-k', key);
    var html = '<h3>Room code</h3>';
    if (r.longMode) {
      html += '<div class="sm">Using long invitation codes. <button class="sm" id="rcs">Use a room code instead</button></div>';
    } else if (r.host) {
      var link = r.link(r.host.room);
      html += '<div style="font:700 44px/1.1 Georgia,serif;letter-spacing:.18em;text-align:center;color:#ffd54a;margin:6px 0">' + r.host.room + '</div>' +
        '<div class="sm" style="text-align:center">Friends choose <b>Join a game</b> and type this code, or tap the link you send them. They connect by themselves: no long codes.</div>' +
        '<div class="row" id="rcb" style="flex-wrap:wrap"></div>' +
        '<div class="row"><label><input type="checkbox" id="rco" ' + (r.wantOpen ? 'checked' : '') + '> Show this table in the list of open tables (anyone can join)</label></div>' +
        '<div class="row"><button class="sm lnk" id="rcl">Use long invitation codes instead</button></div>';
      setTimeout(function () {
        var b = $('rcb'); if (!b) { return; }
        var text = 'Come and play Mah Jong with me! Tap this link, or choose Join a game and type the room code ' + r.host.room + ':\n\n' + link;
        var m = MJp(), defs = [['Send...', 'send'], ['WhatsApp', 'wa'], ['Email', 'mail'], ['Copy link', 'link'], ['Messenger', 'msgr'], ['Instagram', 'ig']];
        defs.forEach(function (d) { if (d[1] === 'send' && !(m.canShare && m.canShare())) { return; } var x = D.createElement('button'); x.className = 'sm'; x.textContent = d[0]; x.onclick = function () { share(text, link, d[1], x); }; b.appendChild(x); });
        var o = $('rco'); if (o) { o.onchange = function () { r.setOpen(o.checked); c.removeAttribute('data-k'); }; }
        var l = $('rcl'); if (l) { l.onclick = function () { r.longMode = true; c.removeAttribute('data-k'); D.body.classList.remove('roomon'); }; }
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
    if (Date.now() - tAt > 4000 && !busy) { tAt = Date.now(); r.tables().then(function (t) { tables = t; drawTables(r); }); }
    drawTables(r);
  }
  function drawTables(r) {
    var d = $('rmtab'); if (!d) { return; }
    var key = JSON.stringify(tables);
    if (d.getAttribute('data-k') === key) { return; } d.setAttribute('data-k', key);
    if (tables === null) { d.innerHTML = '<small>Looking for open tables...' + (r.state === 'waking' ? ' (waking the room server, up to a minute)' : '') + '</small>'; return; }
    if (!tables.length) { d.innerHTML = '<small>No open tables right now. Ask your friend for their room code.</small>'; return; }
    d.innerHTML = '<h3>Open tables</h3>';
    tables.forEach(function (t) {
      var b = D.createElement('button'); b.className = 'sm'; b.style.margin = '3px 6px 3px 0'; b.textContent = t.host + ' (' + t.free + ' seat' + (t.free > 1 ? 's' : '') + ' free)';
      b.onclick = function () { go(r, t.room); }; d.appendChild(b);
    });
  }
  function go(r, code) {
    if (busy) { return; }
    if (!code || code.length !== 4) { msg = 'Type the 4-letter room code.'; $('rmmsg').innerHTML = esc(msg); return; }
    busy = true; msg = r.state === 'ready' ? 'Joining...' : 'Waking the room server... the first time can take up to a minute.'; $('rmmsg').innerHTML = esc(msg);
    var nm = ($('nm') && $('nm').value) || S.name || 'Friend';
    r.take(code, nm, ver()).then(function (j) {
      busy = false;
      if (j.slot) { msg = ''; try { net('gjoin', nm, j.offer); } catch (e) {} return; }
      msg = j.error === 'noroom' ? 'No table has that code. Check it with your friend.' :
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

  setInterval(function () {
    var r = R(); if (!r) { return; }
    try {
      if (!window.S) { return; }
      if (S.lobby === 'host') { hostTick(r); }
      else if (S.lobby === 'join' || S.lobby === 'lost') { guestTick(r); }
      else if ($('w')) { chooseTick(r); }
      if (S.lobby === 'host' || (S.online && S.online.role === 'host')) { r.alive(); }
    } catch (e) {}
  }, 600);
})();
'''
