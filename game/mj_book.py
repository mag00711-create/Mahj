# (c) 2026 Chris B (Mag00711@gmail.com). All rights reserved.
"""
mj_book.py - how the book (Thompson & Maloney, The Mah Jong Player's Companion) groups its hands.
The book is cross-filed: a hand is listed in every chapter it fits. These lists follow the book's own
Full Synopsis (pages 56-61) and Index of Special Hands (pages 65-66), so names and page numbers match the printed book.
Everything in the Families view, the Book, and the Choosing a hand lessons reads from here.
"""

# every page where the book shows the hand (Index of Special Hands). Hands the book names in its Full Synopsis but
# does not illustrate show the Synopsis page instead (see NOT_ILLUSTRATED).
PAGES = {
    "All Honours": [44], "All Pair": [22], "All Pair Honours": [22, 44], "All Pair Jade": [23, 32, 52],
    "All Pair Ruby Jade": [23, 32, 53], "All Winds and Dragons": [46], "Apple Blossom": [19, 33], "Big Robert": [14],
    "Chinese Odds": [49], "Chop Suey": [18, 26], "Chow Chow": [15], "Chow Mein": [18, 26], "Civil War": [30],
    "Confused Gates": [9, 51], "Crazy Chows": [16], "Dragon's Breath": [24, 31], "Dragon's Gates": [12, 34],
    "Dragon's Tail": [12, 41], "Dragon's Teeth": [12, 33], "Dragonette": [24, 39], "Dragonfly": [31],
    "Five Odd Honours": [11, 38], "Four Blessings": [30], "Gates of Heaven": [9, 49], "Gertie's Garter": [14, 20, 50],
    "Golden Gates": [25, 34], "Grand Sequence": [11, 40], "Green Jade": [35, 53], "Greta's Dragon": [13, 38],
    "Greta's Garden": [13, 38], "Guardian Dragons": [10, 39], "Guardian Winds": [10, 39], "Hachi Ban": [10, 25, 30, 32],
    "Heads and Tails": [45, 51], "Heavenly Twins": [21, 48], "Hovering Angel": [17, 41], "Imperial Jade": [36, 52],
    "Knitting": [20, 50], "Lillypilly": [36], "Lily of the Valley": [36, 52], "Little Brother": [17],
    "Little Robert": [16], "Moon at Bottom of Well": [15, 47], "Numbers Doubled": [43], "Numbers in Parallel": [43],
    "Ordinary Mah Jong": [42], "Purity": [48], "Red Coral": [35], "Red Lantern": [13, 40], "Red Lily": [37, 54],
    "Red Waratah": [34], "Royal Ruby": [37, 54], "Ruby Jade": [37, 54], "Run, Pung & Pair": [9, 47],
    "Seven Brothers": [29], "Seven Twins": [22], "Sparrow's Sanctuary": [21, 49, 53], "Sunrise": [42], "Sunset": [42],
    "The Professors": [19], "Three Great Scholars": [33], "Three Philosophers": [15], "Three Sisters": [29],
    "Triple Knitting": [20, 51], "Unique Wonder": [44], "White Opal": [35], "Windfall": [24, 27], "Windvane": [28],
    "Windy Chow": [18, 26], "Windy Dragons": [25, 46], "Windy Nines": [28, 45], "Windy Ones": [28, 45],
    "Wriggly Dragon": [11, 31], "Wriggly Snake": [10, 27], "Yin Yang": [14, 50], "Robin": [60],
    "Up You Go": [57], "Down You Go": [57], "Dragon's Run": [59], "Odds and Evens": [60], "Blue Mountains": [60],
    "White Elephant": [60], "Driven Snow": [60], "Dragon's Scales": [60],
}

# listed in the book's Full Synopsis but not illustrated (the book marks them N/A or N/T)
NOT_ILLUSTRATED = {"Up You Go", "Down You Go", "Dragon's Run", "Odds and Evens", "Blue Mountains", "White Elephant",
                   "Driven Snow", "Dragon's Scales", "Robin"}

# (id, title, book pages, plain one-line description for a beginner, [hands])
FAMILIES = [
    ("runs", "Runs", "pages 9-14",
     "A long run, usually 1 to 9 in one suit, plus a few extra sets. Your tiles were dealt in a row.",
     ["Run, Pung & Pair", "Gates of Heaven", "Confused Gates", "Wriggly Snake", "Hachi Ban", "Guardian Winds",
      "Wriggly Dragon", "Five Odd Honours", "Guardian Dragons", "Grand Sequence", "Dragon's Tail", "Dragon's Gates",
      "Dragon's Teeth", "Greta's Garden", "Greta's Dragon", "Red Lantern", "Gertie's Garter", "Yin Yang",
      "Big Robert"]),
    ("chows", "Chows", "pages 15-19",
     "Hands built from chows (three in a row), often one in each suit. You were dealt lots of runs of three.",
     ["Moon at Bottom of Well", "Three Philosophers", "Crazy Chows", "Little Robert", "Windy Chow", "Chop Suey",
      "Chow Mein", "Hovering Angel", "Little Brother", "Apple Blossom", "The Professors", "Chow Chow"]),
    ("pairs", "Pairs", "pages 20-25",
     "Hands made mostly of pairs. You were dealt lots of pairs.",
     ["Gertie's Garter", "Knitting", "Triple Knitting", "Sparrow's Sanctuary", "Heavenly Twins", "Seven Twins",
      "All Pair", "All Pair Honours", "Golden Gates", "All Pair Jade", "All Pair Ruby Jade", "Dragonette", "Windfall",
      "Dragon's Breath", "Hachi Ban", "Windy Dragons"]),
    ("winds", "Winds", "pages 26-30",
     "Hands that need East, South, West and North (or sets of them). You were dealt several winds.",
     ["Windy Chow", "Chop Suey", "Chow Mein", "Wriggly Snake", "Windfall", "Windy Ones", "Windy Nines", "Windvane",
      "Three Sisters", "Seven Brothers", "Hachi Ban", "Civil War", "Up You Go", "Down You Go", "Four Blessings"]),
    ("dragons", "Dragons", "pages 31-37",
     "Hands that need the Red, Green or White dragons. You were dealt a dragon pair or pung.",
     ["Wriggly Dragon", "Dragon's Breath", "Dragonfly", "All Pair Jade", "All Pair Ruby Jade", "Hachi Ban",
      "Dragon's Teeth", "Apple Blossom", "Golden Gates", "Dragon's Gates", "Three Great Scholars", "Green Jade",
      "Red Coral", "White Opal", "Imperial Jade", "Lily of the Valley", "Lillypilly", "Red Waratah", "Ruby Jade",
      "Royal Ruby", "Red Lily"]),
    ("allhon", "All Honours", "pages 44-46",
     "Almost every tile is a wind, a dragon, a 1 or a 9. You were dealt lots of honours and ends.",
     ["Unique Wonder", "All Pair Honours", "All Honours", "Windy Dragons", "All Winds and Dragons", "Windy Ones",
      "Windy Nines", "Heads and Tails", "Four Blessings", "Three Great Scholars"]),
    ("windsuits", "Winds and/or Dragons with Suits", "pages 38-43",
     "Some winds or dragons mixed with ordinary suit sets. A good place to start when you hold a few honours.",
     ["Five Odd Honours", "Greta's Garden", "Greta's Dragon", "Dragonette", "Guardian Winds", "Guardian Dragons",
      "Red Lantern", "Grand Sequence", "Dragon's Run", "Dragon's Tail", "Ordinary Mah Jong", "Hovering Angel",
      "Sunrise", "Sunset", "Numbers in Parallel", "Numbers Doubled"]),
    ("onesuit", "One Suit", "pages 47-49",
     "Every tile from one suit. You were dealt mostly one suit.",
     ["Chow Chow", "Run, Pung & Pair", "Gates of Heaven", "Moon at Bottom of Well", "Heavenly Twins",
      "Sparrow's Sanctuary", "Purity", "Chinese Odds"]),
    ("twosuits", "Two Suits", "page 50",
     "The same pattern copied in two suits.", ["Knitting", "Gertie's Garter", "Yin Yang"]),
    ("threesuits", "Three Suits", "page 51",
     "The same pattern in all three suits.",
     ["Triple Knitting", "Confused Gates", "Odds and Evens", "Heads and Tails", "Robin"]),
    ("bamboo", "Bamboo Suit", "pages 52-54",
     "Green and red Bamboos with the dragons: Green goes with Bamboo.",
     ["Sparrow's Sanctuary", "All Pair Ruby Jade", "All Pair Jade", "Green Jade", "Imperial Jade",
      "Lily of the Valley", "Red Lily", "Royal Ruby", "Ruby Jade"]),
    ("circle", "Circle Suit", "page 60",
     "Circles with the White dragon (White goes with Circles).",
     ["Moon at Bottom of Well", "Lillypilly", "White Opal", "Blue Mountains", "White Elephant", "Dragon's Teeth"]),
    ("character", "Character Suit", "page 60",
     "Characters with the Red dragon (Red goes with Characters).",
     ["Red Coral", "Driven Snow", "Dragon's Scales", "Dragon's Teeth"]),
    ("pungs", "Pungs and Kongs", "page 61",
     "Hands built from pungs and kongs. Pungs can be picked up from discards.",
     ["Ordinary Mah Jong", "Imperial Jade", "Chinese Odds", "Purity", "Green Jade", "Red Lily", "Lillypilly",
      "White Opal", "Ruby Jade", "Red Coral", "Royal Ruby", "Lily of the Valley", "Dragonfly", "Sunrise", "Sunset",
      "Windy Ones", "Windy Nines", "Numbers in Parallel", "Red Waratah", "Windvane", "Numbers Doubled",
      "Three Sisters", "Seven Brothers", "All Honours", "Three Great Scholars", "Heads and Tails",
      "All Winds and Dragons", "Four Blessings"]),
]

FAM_BY_ID = {f[0]: f for f in FAMILIES}


def families_of(name):
    """ids of every family the book lists this hand in, in book order"""
    return [f[0] for f in FAMILIES if name in f[4]]


def pages_text(name):
    pg = PAGES.get(name) or []
    return ", ".join(str(p) for p in pg)


# page range of each chapter (to show the page in THAT chapter first)
RANGES = {"runs": (9, 14), "chows": (15, 19), "pairs": (20, 25), "winds": (26, 30), "dragons": (31, 37),
          "windsuits": (38, 43), "allhon": (44, 46), "onesuit": (47, 49), "twosuits": (50, 50), "threesuits": (51, 51),
          "bamboo": (52, 54), "circle": (60, 60), "character": (60, 60), "pungs": (61, 61)}


def page_in(fid, name):
    pg = PAGES.get(name) or [0]
    a, b = RANGES.get(fid, (0, 999))
    for p in pg:
        if a <= p <= b:
            return p
    return min(pg)


FAM_CSS = """
.fam .fbar{position:sticky;top:0;z-index:5;background:#1e2b22;padding:6px 0 8px;border-bottom:1px solid #3a5443;margin-bottom:6px}
.fam .frow1{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:2px 0}
.fam .flab{color:#b9c9bd;font-size:12px;text-transform:uppercase;letter-spacing:.08em;margin-right:2px}
.fam .fbtn{background:#2b3d31;color:#eee;border:1px solid #4d6a57;border-radius:14px;padding:4px 12px;font-size:13px;cursor:pointer}
.fam .fbtn.on{background:#1f5a2e;border-color:#39ff6a}.fam .fbtn:hover{border-color:#ffd54a}
.fam .fchips .fbtn{font-size:12px;padding:2px 9px}
.fam h3.fh{margin:16px 0 2px;color:#ffd54a;font-size:19px;border-bottom:1px solid #3a5443;padding-bottom:3px}
.fam h3.fh small{color:#aab;font-weight:400;font-size:13px;margin-left:6px}
.fam .fd{color:#c5d0c8;font-size:14px;font-style:italic;margin:2px 0 6px}
.fam .frow{display:flex;align-items:center;gap:10px;background:#2b3d31;border:1px solid transparent;border-radius:8px;padding:8px 12px;margin:4px 0;cursor:pointer}
.fam .frow:hover{border-color:#ffd54a}.fam .frow.open{border-color:#39ff6a;border-bottom-left-radius:0;border-bottom-right-radius:0;margin-bottom:0}
.fam .fn{font-weight:700;color:#fff;min-width:150px}.fam .fpg{color:#9fd3a8;font-size:13px;min-width:92px}
.fam .fbar2{flex:1;min-width:60px;height:8px;background:#14201a;border-radius:4px;overflow:hidden}
.fam .fbar2 i{display:block;height:100%;background:linear-gradient(90deg,#2e9c4a,#9be37b)}
.fam .ftg{font-size:11px;color:#ffd54a;border:1px solid #6b5a1e;border-radius:10px;padding:0 7px;white-space:nowrap}
.fam .ftg.g{color:#9fd3a8;border-color:#3a6b4b}
.fam .frk{font-size:12px;color:#9fb3a5;min-width:70px;text-align:right}
.fam .fcard{background:#243329;border:1px solid #39ff6a;border-top:0;border-radius:0 0 8px 8px;padding:6px 10px 10px;margin-bottom:6px}
.fam .fcard .card{background:none;border:0;padding:0}
.fam .fmore{font-size:12px;color:#aab;margin-top:2px}
@media(max-width:760px){.fam .fbar2,.fam .frk{display:none}.fam .fn{min-width:0}}
"""

FAM_JS = r"""
function famInit(){
 var el=document.getElementById('famdata');if(!el){return;}var D=JSON.parse(el.textContent);var G='fam',S='easy',Q='';
 var root=document.getElementById('famlist'),bar=document.getElementById('fambar'),open={};
 var rank={};D.hands.map(function(h,i){return i;}).sort(function(a,b){return D.hands[b].a-D.hands[a].a;}).forEach(function(i,k){rank[i]=k+1;});
 function sorter(fid){return function(a,b){var x=D.hands[a],y=D.hands[b];
  if(S=='easy'){return y.a-x.a||x.n.localeCompare(y.n);}
  if(S=='az'){return x.n.localeCompare(y.n);}
  var px=fid&&x.pf[fid]?x.pf[fid]:x.p[0],py=fid&&y.pf[fid]?y.pf[fid]:y.p[0];return px-py||x.n.localeCompare(y.n);};}
 function row(i,fid){var h=D.hands[i],mx=D.max||1;var pg=fid&&h.pf[fid]?h.pf[fid]:h.p[0];var others=h.p.filter(function(p){return p!=pg;});
  var pt='p. '+pg+(others.length?' <small style="color:#788">(also '+others.join(', ')+')</small>':'');
  return '<div class="frow" data-i="'+i+'" data-n="'+h.n.toLowerCase()+'"><span class="fn">'+h.n+'</span><span class="fpg">'+pt+'</span>'+
   '<span class="fbar2" title="How often the trainer finds this hand easy"><i style="width:'+Math.max(3,Math.round(100*h.a/mx))+'%"></i></span>'+
   '<span class="frk">easy #'+rank[i]+'</span>'+(h.e?'<span class="ftg">pungs may be picked up</span>':'<span class="ftg g">concealed</span>')+(h.ni?'<span class="ftg g">not pictured in the book</span>':'')+'</div><div class="fcardw" data-w="'+i+'"></div>';}
 function render(){var h='';
  if(G=='fam'){D.fams.forEach(function(f){var ids=f.hands.slice().sort(sorter(f.id));
    h+='<h3 class="fh" id="f_'+f.id+'">'+f.title+'<small>'+f.pages+' &middot; '+ids.length+' hands</small></h3><div class="fd">'+f.desc+'</div>'+ids.map(function(i){return row(i,f.id);}).join('');});}
  else{var ids=D.hands.map(function(x,i){return i;}).sort(sorter(null));h+=ids.map(function(i){return row(i,null);}).join('');}
  root.innerHTML=h;Object.keys(open).forEach(function(i){var r=root.querySelectorAll('.frow[data-i="'+i+'"]');r.forEach(function(e){e.classList.add('open');e.nextSibling.innerHTML='<div class="fcard">'+D.cards[i]+'</div>';});});
  filter();}
 function filter(){var q=Q.toLowerCase();root.querySelectorAll('.frow').forEach(function(e){var ok=e.getAttribute('data-n').indexOf(q)>=0;e.style.display=ok?'':'none';e.nextSibling.style.display=ok?'':'none';});
  root.querySelectorAll('h3.fh').forEach(function(hh){var n=hh.nextSibling.nextSibling,any=false;while(n&&n.tagName!='H3'){if(n.classList&&n.classList.contains('frow')&&n.style.display!='none'){any=true;}n=n.nextSibling;}hh.style.display=any?'':'none';hh.nextSibling.style.display=any?'':'none';});}
 function bars(){var h='<div class="frow1"><span class="flab">Show</span><button class="fbtn'+(G=='fam'?' on':'')+'" data-g="fam">By family</button><button class="fbtn'+(G=='all'?' on':'')+'" data-g="all">One list</button>'+
  '<span class="flab" style="margin-left:10px">Order</span><button class="fbtn'+(S=='easy'?' on':'')+'" data-s="easy">Easiest first</button><button class="fbtn'+(S=='book'?' on':'')+'" data-s="book">Book page</button><button class="fbtn'+(S=='az'?' on':'')+'" data-s="az">A-Z</button></div>';
  if(G=='fam'){h+='<div class="frow1 fchips">'+D.fams.map(function(f){return '<button class="fbtn" data-j="'+f.id+'">'+f.title+'</button>';}).join('')+'</div>';}
  bar.innerHTML=h;}
 bar.onclick=function(e){var b=e.target.closest('button');if(!b){return;}
  if(b.dataset.g){G=b.dataset.g;}if(b.dataset.s){S=b.dataset.s;}
  if(b.dataset.j){var t=document.getElementById('f_'+b.dataset.j);if(t){t.scrollIntoView({block:'start'});var sc=t.closest('.wb');if(sc){sc.scrollTop-=60;}}return;}
  bars();render();};
 root.onclick=function(e){var r=e.target.closest('.frow');if(!r){return;}var i=r.getAttribute('data-i');
  if(open[i]){delete open[i];}else{open[i]=1;}
  root.querySelectorAll('.frow[data-i="'+i+'"]').forEach(function(x){var on=!!open[i];x.classList.toggle('open',on);x.nextSibling.innerHTML=on?'<div class="fcard">'+D.cards[i]+'</div>':'';});};
 window.famFilter=function(q){Q=q||'';filter();};
 bars();render();}
"""


def panel_html(T, card_fn, stats):
    """The Families view: cross-filed lists, a sort toggle (easiest / book page / A-Z) and tap-to-open hand cards."""
    import json
    from html import escape
    st = (stats or {}).get("hands", {})
    hands, cards = [], {}
    for i, h in enumerate(T.HANDS):
        name = h[0]
        pf = {fid: page_in(fid, name) for fid in families_of(name)}
        hands.append({"n": name, "p": PAGES.get(name) or [0], "pf": pf, "e": bool(h[2]),
                      "a": float(st.get(name, {}).get("avg", 0) or 0), "ni": name in NOT_ILLUSTRATED})
        try:
            cards[i] = card_fn(i)
        except Exception:
            cards[i] = ""
    idx = {h[0]: i for i, h in enumerate(T.HANDS)}
    fams = [{"id": f[0], "title": f[1], "pages": f[2], "desc": f[3], "hands": [idx[n] for n in f[4] if n in idx]}
            for f in FAMILIES]
    mx = max([x["a"] for x in hands] + [0.0001])
    data = json.dumps({"fams": fams, "hands": hands, "cards": cards, "max": mx}).replace("</", "<\\/")
    return ('<div class="fam"><div class="fbar" id="fambar"></div><div id="famlist"></div></div>'
            f'<script type="application/json" id="famdata">{data}</script><style>{FAM_CSS}</style>')


MIXED_NOTE = ('<div class="mxn" style="font-size:12px;color:#ffd54a;margin:2px 0 4px">'
              '<b>Mixed chow</b> = three numbers in a row, one from each suit, like 3 Bamboo, 4 Character, 5 Circle.</div>')


def mixed_note(desc):
    """One line explaining mixed chows, for hand cards whose description uses them."""
    return MIXED_NOTE if "mixed" in (desc or "").lower() else ""
