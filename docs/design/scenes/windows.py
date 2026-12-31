"""The start screens, lobby, windows and results in the current style: new versions of the older boards ("FINAL" rows D and E, and the chosen windows of row H).
Built from the parts of missing.py. Usage: python3 windows.py [names or first letters …]  ->  out/wi-<name>.dc.html; prints the size of every board"""
import missing as mi
from missing import *  # noqa

S.clear(); DESK.clear()                                                          # this file has its own list of screens
mi.CSS = mi.CSS.replace('.wn .big,', '.wn .big,.st0 .big,').replace('.wn .lin,', '.wn .lin,.st0 .lin,')                 # the start screen has no window around it
mi.CSS += '''
.pop2 .kk{display:block;margin-top:2px}
.pop3 svg{width:22px;height:22px;flex:none}.it{white-space:nowrap}.err span,.op small,.fld .sm2{text-wrap:balance}
.wn{z-index:7}.logo{width:190px!important;height:150px!important}.scr h1.nm,.wn h1.nm,.st0 h1.nm{font:italic 700 46px/1.1 'Playfair Display',serif;margin:10px 0 0;color:#EBCB8B}
.spn{width:20px;height:20px;border-radius:50%;border:2.5px solid #5A4630;border-top-color:#EBCB8B;box-sizing:border-box;display:inline-block;vertical-align:-4px;margin-right:10px}
.st0{position:absolute;inset:0;background:#140B0D;color:#EFE3CC}.st0 .fr3{position:absolute;inset:20px;border:1px solid rgba(201,161,90,.55);display:flex;align-items:center;justify-content:center;gap:110px}.st0 p{margin:0;font-size:16px;line-height:1.5}.st0 .lft{display:flex;flex-direction:column;align-items:center;text-align:center;width:430px}
.box{width:420px;box-sizing:border-box;background:#1F1215;border:1px solid rgba(201,161,90,.6);outline:1px solid rgba(201,161,90,.25);outline-offset:6px;padding:26px 28px 16px;display:flex;flex-direction:column;gap:11px}
.back{display:flex;align-items:center;gap:12px;border:1.5px solid #C9A15A;border-radius:8px;background:rgba(201,161,90,.13);padding:10px 10px 10px 14px;text-align:left;width:100%;box-sizing:border-box;flex:none}.back span{flex:1;font-size:15px;font-weight:700}.back small{display:block;font-size:13px;font-weight:400;color:#D9CBB0;margin-top:2px}

.links{display:flex;flex-wrap:wrap;justify-content:center;gap:0 2px}.links button{height:44px;border:0;background:none;color:#EBCB8B;font:600 14px 'DM Sans',sans-serif;padding:0 6px;white-space:nowrap}
.op{display:flex;align-items:center;gap:14px;border:1.5px solid rgba(201,161,90,.35);border-radius:8px;padding:7px 14px;min-height:62px;background:none;color:#EFE3CC;text-align:left;width:100%;box-sizing:border-box;font:600 16px 'DM Sans',sans-serif}.op small{display:block;font-weight:400;font-size:13px;color:#C3B093;margin-top:1px;line-height:1.35}.op i{width:20px;height:20px;border-radius:50%;border:2px solid #8F7C62;box-sizing:border-box;flex:none}.op.on{border-color:#C9A15A;background:rgba(201,161,90,.13)}.op.on i{border:6px solid #EBCB8B}.ops{display:grid;gap:9px}
.tb{display:flex;align-items:center;gap:12px;min-height:70px;border-bottom:1px solid rgba(201,161,90,.2);font-size:14px;flex:none}.tb .c{font:700 20px 'Playfair Display',serif;letter-spacing:.14em;color:#EBCB8B}.tb .g{flex:1;min-width:0;line-height:1.45}.tb small{font-size:13px;color:#C3B093;display:block}.tb.f .c{color:#A8977E}.tb.f{color:#B8A78D}.tb .sm3{width:84px;padding:0}.tb.d{display:grid;grid-template-columns:130px 1fr 90px 84px;min-height:62px;font-size:15px}.tb.hd0{min-height:34px}.tb.f .fu{width:84px;text-align:center;font-weight:600}
.lb0{position:absolute;left:0;right:0;top:60px;bottom:0;display:grid;grid-template-columns:minmax(0,1fr) 300px;background:#140B0D}.lb0 .mid0{position:relative}.lb0 .wn{z-index:1;width:900px;padding:24px 28px 26px;display:grid;grid-template-columns:minmax(0,1fr) 340px;gap:28px;align-items:stretch}.lb0 .wn>div{display:flex;flex-direction:column}.lb0 .rt{border-left:1px solid rgba(201,161,90,.25);padding-left:28px}.lb0 .fld{margin-bottom:12px}.lb0 .codr{display:flex;align-items:center;gap:8px;margin:12px 0 6px}.lb0 .codr .cod{font-size:27px;flex:1}.lb0 .codr .lin{width:auto;height:44px;font-size:13px;padding:0 14px}
.lb0 .ct{border-top:0;border-left:1px solid rgba(201,161,90,.25);background:#1A0E11;height:740px}.lb0 .sg button{height:40px}.lb0 .rows{padding:0}.ro{display:flex;justify-content:space-between;gap:12px;padding:13px 0;border-bottom:1px solid rgba(201,161,90,.18);font-size:15px}.ro b{font-weight:600}
.pr small.bad{color:#FF9A8A}.pop3{position:absolute;z-index:8;width:270px;background:#1F1215;border:1px solid #C9A15A;border-radius:8px;padding:6px 12px;box-shadow:0 18px 40px rgba(0,0,0,.7);box-sizing:border-box}
.tabw{padding:0;display:grid;grid-template-columns:200px minmax(0,1fr);height:600px;align-items:stretch}.tabw .tabs0{border-right:1px solid rgba(201,161,90,.3);padding:26px 14px;display:flex;flex-direction:column;gap:4px}.tabw .tabs0 h1{font-size:27px;padding:0 12px 14px}.tabw .tabs0 button{height:46px;border:0;border-left:3px solid transparent;border-radius:5px;background:none;color:#D9CBB0;font:600 16px 'DM Sans',sans-serif;text-align:left;padding:0 14px}.tabw .tabs0 .on{background:rgba(201,161,90,.18);color:#EBCB8B;border-left-color:#C9A15A}.tabw .pg{padding:20px 30px 20px;display:flex;flex-direction:column}.tabw .pgh{margin-right:-6px;display:flex;align-items:center;justify-content:space-between;margin-bottom:4px}.tabw .pgh h2{color:#EFE3CC}
.ky{display:grid;grid-template-columns:150px 1fr;align-items:center;min-height:52px;border-bottom:1px solid rgba(201,161,90,.18);font-size:15.500px}.ky span{display:flex;align-items:center;gap:7px}kbd{min-width:32px;height:32px;box-sizing:border-box;padding:0 9px;border:1px solid #C9A15A;border-bottom-width:3px;border-radius:6px;background:#140B0D;color:#EBCB8B;font:700 14px 'DM Sans',sans-serif;display:inline-flex;align-items:center;justify-content:center}
.bal p{text-wrap:balance}.lt2{display:grid;grid-template-columns:1fr 1fr;gap:18px;align-items:center;margin-top:4px}.lt2 p{margin:0!important}.nt1{height:52px;align-items:center;padding:0 4px 0 14px}.nt1 .g{display:flex;align-items:baseline;gap:9px;white-space:nowrap}.nt1 b{margin:0}.nt1 .i{margin:0}.nt1>svg{margin:0}.nt1 .av{--f:32px}.how h2{font-size:19px;margin-bottom:3px}.how p{font-size:15px;line-height:1.45;text-wrap:pretty}.how p+p{margin-top:6px}.how section{margin-bottom:15px}.sct{display:grid;grid-template-columns:1.500fr 1fr 1fr 1fr;font-size:14.500px;margin-top:5px;text-align:center}.sct>*{padding:7px 0;border-bottom:1px solid rgba(201,161,90,.18)}.sct>:nth-child(4n+1){text-align:left}.sct i{font-style:normal;font-size:13px;color:#C3B093}.sct .p{color:#A6E3A8;font-weight:700}.sct .n{color:#FFB0A6;font-weight:700}
.wdr{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px}.wdr button{border:1.5px solid rgba(201,161,90,.3);border-radius:8px;background:#1C1013;color:#EFE3CC;font:600 13px 'DM Sans',sans-serif;padding:7px 0 7px;display:flex;flex-direction:column;align-items:center;gap:3px}.wdr .on{border-color:#EBCB8B;background:rgba(201,161,90,.18);box-shadow:0 0 0 1px #EBCB8B}.sht .wdr svg,.wn .wdr svg{width:50px;height:50px}.cols{display:grid;grid-template-columns:repeat(8,minmax(36px,1fr));justify-items:center}.cols button{width:100%;min-width:36px;height:44px;padding:0;border:0;background:none;display:flex;align-items:center;justify-content:center}.cols i{width:34px;height:34px;border-radius:50%;display:flex;align-items:center;justify-content:center;font:700 15px 'DM Sans',sans-serif;box-sizing:border-box}.cols .on i{box-shadow:0 0 0 3px #1F1215,0 0 0 5px #EBCB8B}.cols .tk{background:#1C1013!important;border:3px solid;color:#EFE3CC}
.sht .cols svg,.wn .cols svg{width:27px;height:27px}
.conf i{position:absolute;width:7px;height:14px;border-radius:1px}.fr2 .conf,.wn .conf{position:absolute;inset:0;overflow:hidden;pointer-events:none}
.lb0 .res>div{display:grid}.lb0 .res .ctr{display:flex;flex-direction:column;align-items:center}.lb0 .res>.aw>div{padding:12px 14px}
'''
HATN = [('fedora', 'Fedora'), ('bowler', 'Bowler'), ('top', 'Top hat'), ('cloche', 'Cloche'), ('cap', 'Flat cap'), ('boater', 'Boater'), ('beret', 'Beret'), ('flapper', 'Flapper')]
COLN = [('#D4A93E', 'Gold', ''), ('#C8414B', 'Red', 'Sanne'), ('#2E9C93', 'Teal', 'Ada'), ('#4A78E0', 'Blue', 'Max'), ('#3F9A4E', 'Green', ''), ('#9A6AD6', 'Purple', ''), ('#D9773A', 'Orange', ''), ('#E8DFC8', 'Cream', '')]

LOGO = ('<svg class="logo" viewBox="0 0 190 150" aria-hidden="true"><g transform="rotate(9 122 76)"><rect x="82" y="18" width="78" height="112" rx="9" fill="#F4EAD5"/><rect x="88" y="24" width="66" height="100" rx="5" fill="#5A1A25"/><g fill="none" stroke="#C9A15A" stroke-width="1.500"><path d="M121 38 L142 74 L121 110 L100 74Z"/><path d="M121 53 L133 74 L121 95 L109 74Z"/></g></g>'
        '<g transform="rotate(-11 70 80)"><rect x="32" y="22" width="78" height="112" rx="9" fill="#F4EAD5"/><text x="42" y="48" font-family="Playfair Display,serif" font-weight="700" font-size="24" fill="#9E2A2B">Q</text><path d="M71 104 C58 93 51 85 51 76 C51 68 57 64 62 64 C67 64 70 67 71 71 C72 67 75 64 80 64 C85 64 91 68 91 76 C91 85 84 93 71 104Z" fill="#9E2A2B"/></g></svg>')
SPIN = '<span class="spn"></span>'
def lobbyd(host=True, seats='full'):
    """The desktop lobby: players on the left, table settings (or what the host chose) on the right, chat beside it."""
    more = lambda n: ib('dots', f'Options for {n}') if host else ''
    look = ib('hat', 'Change your look')
    rows = (prow('Lasse', '(you)' if host else '', '<span class="tag2">Host</span>' + (look if host else '')) + prow('Sanne', '' if host else '(you)', more('Sanne') or look)
            + prow('Ada', '', '<span class="tag2 lv">Normal</span>' + (ib('close', 'Remove Ada') if host else '')) + prow('Max', '', more('Max')))
    if seats == 'open': rows = OPENROWS
    if seats == 'free': rows = rows[:rows.rindex('<div class="pr">')] + FREE
    left = (f'<div style="display:flex;justify-content:space-between;align-items:baseline"><h1 style="font-size:29px">The Lobby</h1><span class="mu" style="font-size:14px">{"4" if seats == "full" else "3"} of 4 seats</span></div>'
            f'<div class="codr"><span class="cod" aria-label="Table code">K7Q2X</span>{btn("lin", "Copy", "copy")}{btn("lin", "Invite", "share")}</div>{rows}<div class="fill" style="min-height:16px"></div>{ROOMTILE}<div style="height:12px"></div>'
            + (btn('big', 'Deal the cards') if host else f'<div style="height:52px;display:flex;align-items:center;justify-content:center;font-size:15px">{pg.dots("Waiting for Lasse to deal")}</div>'))
    right = '<h2 style="margin-bottom:12px">Table settings</h2>' + (SETTINGS if host else ''.join(f'<div class="ro"><span class="mu">{a}</span><b>{b}</b></div>' for a, b in (('Game', 'First to 20 points'), ('Turn timer', '30 seconds'), ('Bots', 'Normal'), ('Who can join', 'Private'))) + '<p class="mu sm2" style="margin-top:14px">Only Lasse, the host, can change these.</p>')
    talk = gs.msgs([('Max', 'hi all 👋'), ('Sanne', 'ready when you are')]) if host and seats == 'full' else gs.msgs([('Sanne', 'nice room 🎷'), ('You', 'one seat left, who else?')]) if host else gs.msgs([('Max', 'hi all 👋'), ('You', 'ready when you are')])
    return (gs.TOP().replace(ph.ib('more', 'Menu'), '<button class="txt" style="width:auto">Leave the lobby</button>').replace('TABLE <b class="h" style="color:#EBCB8B;letter-spacing:.16em;font-size:16px">K7Q2X</b>', '')
            + f'<div class="lb0"><div class="mid0"><div class="wn"><div>{left}</div><div class="rt">{right}</div></div></div><div class="ct">{gs.head()}<div class="ms">{talk}</div>{gs.box()}</div></div>')
OPENROWS = (prow('Lasse', '(you)', '<span class="tag2">Host</span>' + ib('hat', 'Change your look')) + prow('Sanne', '', ib('dots', 'Options for Sanne'), off=True).replace('Sanne</span>', 'Sanne<small class="bad" style="display:block">Seat held for 0:48</small></span>')
            + prow('Ada', '', '<span class="tag2 lv">Normal</span>' + ib('close', 'Remove Ada')) + '<div class="pr"><span class="open"></span><span class="g" style="font-weight:400;color:#D9CBB0">Free seat</span><button class="sm3 l">Add a bot</button></div>')
def lobbyp_open():
    s = lobby(); a = s.index('<div class="pr">'); b = s.index('<div class="fill">', a); return s[:a] + OPENROWS + s[b:]
def win(x, w, st='', cls=''): return DM + f'<div class="wn {cls}" role="dialog" style="width:{w}px;{st}">{x}</div>'
def title(t): return f'<div style="display:flex;align-items:center;justify-content:space-between;margin:-8px -10px 12px 0"><h1 style="font-size:28px">{t}</h1>{ib("close", "Close")}</div>'

# ------------------------------------------------------------------ start
CONN = lambda: f'{LOGO}<h1 class="nm">Liars Game</h1>{ORN}<p style="font-weight:600;font-size:17px">{SPIN}Taking you to the table…</p>'
SLOW = '<p class="mu" style="font-size:14px;text-wrap:balance">When nobody has played for a while, starting up can take a minute.</p>'
BACKIN = '<div class="back"><span>Your game is still on<small>Table K7Q2X · Round IV</small></span><button class="sm3">Rejoin</button></div>'
STARTB = btn('lin', 'New table') + btn('lin', 'Join with a code') + btn('lin', 'Browse open tables')
LNK = '<div class="links"><button>How to play</button><button>Your look</button><button>Your record</button><button>Settings</button></div>'
P('a1-connect', 'Connecting', lambda: framed(f'<div class="fill"></div>{CONN()}<div style="height:18px;flex:none"></div>{SLOW}<div style="flex:1.2"></div>'))
D('a1-connect-desktop', 'Connecting', lambda: f'<div class="st0"><div class="fr3"><div class="lft">{CONN()}<div style="height:14px"></div>{SLOW}</div></div></div>')
P('a2-menu', 'Start screen, with a game to go back to', lambda: framed(f'{BACKIN}<div class="fill"></div>{LOGO}<h1 class="nm">Liars Game</h1>{ORN}<p>A game of bluffing and deception</p><div class="fill"></div><div style="width:100%;display:flex;flex-direction:column;gap:10px">{STARTB}</div><div style="margin:8px -14px -14px">{LNK}</div>'))
D('a2-menu-desktop', 'Start screen, with a game to go back to', lambda: f'<div class="st0"><div class="fr3"><div class="lft">{LOGO}<h1 class="nm" style="font-size:62px">Liars Game</h1>{ORN}<p style="font-size:18px">A game of bluffing and deception</p></div><div class="box">{BACKIN}{STARTB}{LNK}</div></div></div>')
op = lambda t, d, on: f'<button class="op{" on" if on else ""}" role="radio" aria-checked="{"true" if on else "false"}"><i></i><span>{t}<small>{d}</small></span></button>'
MODES = op('Standard', 'First to 20 points', 0) + op('Short', 'First to 10 points', 0) + op('Timed', 'Most points when time is up', 1)
MINS = '<div class="stp" style="margin:0 0 16px"><span>Minutes</span><span><button aria-label="Less">−</button><b>15</b><button aria-label="More">+</button></span></div>'
LOOKT = lambda n='You', t='Gold fedora': f'<button class="tl">{fig(n, 46)}<span class="g">{t}<small>From your last game</small></span><span style="color:#EBCB8B;font-size:14px;padding-right:6px">Change</span></button>'
gs.LOOKS.setdefault('Lasse', gs.LOOKS['You'])
LATER = '<p class="mu" style="margin:0 0 14px;font-size:14px;text-wrap:balance">In the lobby you choose the turn timer, the bots and who can join.</p>'
P('a3-new', 'New table, a timed game chosen', lambda: scr(hd('New table') + f'<div class="bod">{fld("Your name", "<div class=inp2>Lasse</div>")}{fld("Your look", LOOKT())}{fld("Game", f"<div class=ops role=radiogroup>{MODES}</div>")}{MINS}<div class="fill"></div>{LATER}{btn("big", "Open the table")}</div>'))
D('a3-new-desktop', 'New table, a timed game chosen', lambda: dwin(f'{wh("New table")}<div style="display:grid;grid-template-columns:1fr 1fr;gap:18px">{fld("Your name", "<div class=inp2 style=height:64px>Lasse</div>")}{fld("Your look", LOOKT())}</div>{fld("Game", f"<div class=ops role=radiogroup style=grid-template-columns:repeat(3,1fr)>{MODES}</div>")}{MINS}<div class="lt2">{LATER}{btn("big", "Open the table")}</div>', 760), extra='.op{min-height:74px}')
JOIN = lambda: ('<div class="fld"><span class="kk">Table code</span><div class="inp2 code">K7Q2X</div></div><div class="fld"><span class="kk">Your name</span><div class="inp2 er">Sanne</div><span class="err">' + I['warn'] + '<span>Someone at this table is already called Sanne. Choose another name.</span></span></div>'
        '<p class="mu" style="font-size:14px">Has the game started? Then you get cards from the next round.</p>')
P('a4-join', 'Join with a code, name already taken', lambda: scr(hd('Join a table') + f'<div class="bod">{JOIN()}<div class="fill"></div>{btn("big", "Take a seat")}{btn("txt", "Browse open tables")}</div>'))
D('a4-join-desktop', 'Join with a code, name already taken', lambda: dwin(f'{wh("Join a table")}{JOIN()}<div style="height:20px"></div>{two(btn("lin", "Browse open tables"), btn("big", "Take a seat"))}', 500))
OPEN = [('M4T8P', 'Standard', 'waiting', 2, 1), ('B3RN4', 'Short', 'round II', 3, 0), ('Q9TTA', 'Timed, 15 min', 'waiting', 1, 1), ('ZZ8LM', 'Standard', 'round V', 4, 0)]
def tables(desk=False):
    o = ''
    for c, g, st, n, w in OPEN:
        act = '<span class="fu">Full</span>' if n == 4 else f'<button class="sm3{"" if w else " l"}" aria-label="Join {c}">Join</button>'
        o += (f'<div class="tb d{" f" if n == 4 else ""}"><span class="c">{c}</span><span>{g}, {st}</span><span>{n} of 4</span>{act}</div>' if desk else f'<div class="tb{" f" if n == 4 else ""}"><span class="g"><span class="c">{c}</span><small>{g} · {n} of 4 players · {st}</small></span>{act}</div>')
    return o
NOLIKE = '<p class="mu" style="font-size:14px;text-wrap:balance">No table you like? Start one and add bots, or invite friends.</p>'
P('a5-browse', 'Open tables', lambda: scr(hd('Open tables', right=ib('reload', 'Look again')) + f'<div class="bod" style="padding-top:4px">{tables()}<div class="fill"></div><div style="text-align:center;margin-bottom:14px">{NOLIKE}</div>{btn("big", "Start a table")}<div style="height:10px;flex:none"></div>{btn("lin", "Join with a code")}</div>'))
D('a5-browse-desktop', 'Open tables', lambda: dwin(f'{wh("Open tables", AGAIN(), 6)}<div class="tb d hd0"><small>Table code</small><small>Game</small><small>Players</small><span></span></div>{tables(True)}<div style="height:18px"></div>{NOLIKE}<div style="height:14px"></div>{two(btn("lin", "Join with a code"), btn("big", "Start a table"))}', 720))

# ------------------------------------------------------------------ lobby
D('b1-lobby-desktop', 'Lobby, host', lambda: lobbyd())
D('b2-guest-desktop', 'Lobby, guest', lambda: lobbyd(False))
P('b3-seats', 'Lobby with a free seat and a player offline', lambda: scr(lobbyp_open().replace('4 of 4', '3 of 4')))
D('b3-seats-desktop', 'Lobby with a free seat and a player offline', lambda: lobbyd(seats='open'))
OPTD = lambda: (lobbyd().replace('aria-label="Options for Max"', 'aria-label="Options for Max" style="background:rgba(201,161,90,.2);border-radius:8px"') + f'<div class="pop3" role="menu" aria-label="Max" style="right:739px;top:506px"><button class="it">{I["host"]}Make Max the host</button><button class="it r">{I["out"]}Remove from the table</button></div>')
D('b4-player-desktop', 'Options for a player, host', OPTD)
D('b5-remove-desktop', 'Remove a player', lambda: lobbyd() + DM + dialog('Remove Max?', '<p>Max leaves the table, and can come back in 10 minutes at the earliest.</p>' + two(btn('big', 'Cancel'), btn('red2', 'Remove')), 'left:420px;right:auto;width:440px', fig('Max')))
def looks():
    hats = ''.join(f'<button class="{"on" if k == "fedora" else ""}" aria-pressed="{"true" if k == "fedora" else "false"}">{gs.avatar(("#D4A93E", k))}{t}</button>' for k, t in HATN)
    cols = ''.join(f'<button class="{"on" if k == 0 else ""}" aria-label="{n}{", taken by " + w if w else ""}"{" disabled" if w and w != "Ada" else ""}><i class="{"tk" if w else ""}" style="{"border-color" if w else "background"}:{c}">{gs.avatar(gs.LOOKS[w]) if w else ""}</i></button>' for k, (c, n, w) in enumerate(COLN))
    return f'{fld("Hat", f"<div class=wdr>{hats}</div>")}{fld("Colour", f"<div class=cols>{cols}</div><span class=sm2 style=color:#D9CBB0>A ring with a figure: that player has this colour. A bot, like Ada, gives its colour up for you.</span>")}'
P('b6-look', 'Your look', lambda: scr(lobby() + DM + sheet('Your look', f'<div style="display:flex;align-items:center;gap:16px;margin:-4px 0 12px">{fig("You", 96)}<p><b style="font-size:17px">Gold fedora</b><br><span class="mu" style="font-size:14px">Everyone at the table sees it. Remembered for your next game.</span></p></div>{looks()}{two(btn("lin", "Surprise me"), btn("big", "Done"))}')))
D('b6-look-desktop', 'Your look', lambda: lobbyd() + win(f'{title("Your look")}<div style="display:grid;grid-template-columns:240px 1fr;gap:34px"><div style="display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;background:radial-gradient(118px 170px at 50% 42%,rgba(212,169,62,.17),transparent)">{fig("You", 210)}<h2 style="margin-top:12px">Lasse</h2><p>Gold fedora</p><p class="mu sm2" style="margin-top:10px">Everyone at the table sees it.<br>Remembered for your next game.</p></div><div>{looks()}{two(btn("lin", "Surprise me"), btn("big", "Done"))}</div></div>', 860))
P('b7-short', 'Short messages', lambda: scr(lobby() + toasts('left:16px;right:16px;top:497px', 'left:16px;right:16px;top:555px')))
def note(st, i, head, more=''): return f'<div class="toast nt1" role="status" style="{st}">{I.get(i, i)}<span class="g"><b>{head}</b>{more}</span>{ib("close", "Close")}</div>'
def toasts(a, b): return note(a, 'tick', 'Table code copied') + note(b, fig('Max'), 'Max joined', '4 of 4 seats')      # one line each, where nothing is hidden: phone under the players, computer above the window
D('b7-short-desktop', 'Short messages', lambda: lobbyd() + toasts('left:178px;width:304px;top:84px', 'left:498px;width:304px;top:84px'))

# ------------------------------------------------------------------ inviting
D('c1-invite-desktop', 'Invite', lambda: lobbyd(seats='free') + win(title('Invite to the table') + INVITE.replace('margin-bottom:12px', 'margin:-8px 0 14px'), 480, 'padding-bottom:22px'))
def joind():
    f = lambda n, l: f'<div>{fig(n)}{l}</div>'
    return dwin(f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:36px"><div><span class="kk">You\'re invited</span><h1 class="bigt" style="margin:4px 0 14px;font-size:36px">Lasse\'s table</h1><div class="pill"><span>First to 20</span><span>30 s turns</span><span>1 seat free</span></div><div class="fgs" style="margin:22px 0 14px;padding:20px 8px 16px">{f("Lasse", "Lasse")}{f("Sanne", "Sanne")}{f("Ada", "Ada")}<div><u></u>You?</div></div><p class="mu">Lasse, Sanne and Ada are waiting in the lobby.</p></div>'
        f'<div>{fld("Your name", "<div class=inp2>Max</div>")}{fld("Your look", LOOKT("Max", "Blue bowler"))}<div style="height:24px"></div>{btn("big", "Take a seat")}{btn("txt", "Not now")}</div></div>', 860)
D('c2-invited-desktop', 'Opening the invite link', joind)
for n, k in enumerate(LINKS): D(f'c{n + 3}-{k}-desktop', LINKS[k][1], lambda k=k: dmsg(message(thin(I[LINKS[k][0]]), *LINKS[k][1:])))

# ------------------------------------------------------------------ windows in the game
G0 = lambda: dgame(gs.first(sel=(), bubble=None, left=gs.yours(28), right=gs.CHOOSE))
REMEMBER = '<p class="mu sm2">Remembered on this device.</p>'
def tabs(k, x):
    n = ('Display', 'Sound', 'Accessibility', 'Controls')
    return G0() + win('<div class="tabs0"><h1>Settings</h1>' + ''.join(f'<button class="{"on" if i == k else ""}" aria-pressed="{"true" if i == k else "false"}">{t}</button>' for i, t in enumerate(n))
                      + f'</div><div class="pg"><div class="pgh"><h2 style="font-size:24px">{n[k]}</h2>{ib("close", "Close")}</div>{x}<div class="fill"></div>{"" if k == 3 else REMEMBER}</div>', 860, 'height:620px', 'tabw')
KEYS = [(('1', 'to', '5'), 'Choose a card, or put it back'), (('Enter',), 'Play the chosen cards'), (('L',), 'Call Liar'), (('H',), 'Hide or show your cards'), (('S',), 'Sound on or off'), (('C',), 'Copy the table code'), (('?',), 'Open this list')]
D('d1-display-desktop', 'Settings: display', lambda: tabs(0, DISPLAY.replace(TABLESET, '').replace('Tap to change', 'Click to change')))
D('d2-sound-desktop', 'Settings: sound', lambda: tabs(1, SOUND.replace('first tap', 'first click')))
D('d3-access-desktop', 'Settings: accessibility', lambda: tabs(2, ACCESS.replace('As on phone', 'As on this device')))
D('d4-keys-desktop', 'Settings: controls', lambda: tabs(3, '<p class="mu" style="font-size:14px;margin-bottom:6px">Everything also works with the keyboard.</p>' + ''.join(f'<div class="ky"><span>{"".join(x if x == "to" else f"<kbd>{x}</kbd>" for x in k)}</span>{t}</div>' for k, t in KEYS)))
D('e1-menu-desktop', 'Menu in the game, host', lambda: dgame(M('9'), f'<div class="pop2" role="menu" aria-label="Menu" style="width:350px;padding:14px 16px 8px">{table_menu("Click")}</div>').replace('aria-label="Menu">', 'aria-label="Menu" style="background:rgba(201,161,90,.2);border-radius:8px">', 1))
D('e2-offline-desktop', 'A player is offline, host', lambda: dgame(M('9'), DM + dialog('Max is offline', '<p>The seat is held for another 1:42. Only you, the host, see this question.</p>' + two(btn('lin', 'Wait'), btn('big', 'Bot plays')), ABOVE, fig('Max', off=True))))
D('e3-ask-desktop', 'Asking before a Liar call', lambda: G0() + DM + dialog('Call Liar on Sanne?', '<p>Sanne claims <b>2 Queens</b>. <br>Right: <b>+4</b> for you. Wrong: <b>−1</b>.</p>' + two(btn('lin', 'Not yet'), btn('red2', 'Call Liar')), ABOVE, fig('Sanne')))
cell = lambda *a: ''.join(f'<span class="{"p" if x[0] == "+" else "n" if x[0] == "−" else ""}">{x}</span>' for x in a)
SCORES = '<div class="sct"><i>The cards were</i><i>Caller</i><i>Accused</i><i>Others</i>' + cell('a bluff', '+1 and pot', '−1', '+1') + cell('honest', '−1', '+1', '+1') + '</div>'
RULES = [('The deck', '<p>20 cards: 6 Aces, 6 Kings, 6 Queens and 2 Jokers. A Joker always counts as the table card.</p>'), ('Each round', '<p>One table card is chosen: Ace, King or Queen. Everyone gets 5 cards.</p>'),
         ('Your turn', '<p>Play 1 to 3 cards face down. You always claim that they are the table card, true or not. Or call Liar on the player before you.</p><p>If your time runs out, a random card is played.</p>'), ('Calling Liar', SCORES + '<p style="margin-top:8px">Nobody can call Liar on the last cards of a round.</p>'),
         ('The bonus pot', '<p>The pot grows by 1 after a round without a call, and everyone gets 1 point. After any call it shrinks&nbsp;by&nbsp;1.</p>'), ('Winning', '<p>The first to 20 points wins, or 10 in a short game. In a timed game, whoever has the most points wins. After a tie, the leaders play on. Points never&nbsp;go&nbsp;below&nbsp;0.</p>')]
rule = lambda a: ''.join(f'<section><h2>{t}</h2>{x}</section>' for t, x in a)
P('e4-rules', 'How to play', lambda: scr(hd('How to play', 'close', ll='Close') + f'<div class="bod how" style="padding-bottom:0">{rule(RULES)}</div>'))
D('e4-rules-desktop', 'How to play', lambda: G0() + win(f'{title("How to play")}<div class="how" style="display:grid;grid-template-columns:1fr 1.150fr;gap:0 40px"><div>{rule(RULES[:3])}</div><div>{rule(RULES[3:])}</div></div>', 860, 'padding-bottom:16px'))
CONF_LEAVE = '<p>You give up your seat and your points. The others play on.</p>' + two(btn('big', 'Stay'), btn('red2', 'Leave'))
P('e5-leave', 'Leave the table?', lambda: pgame(gs.first(sel=(), bubble=None), pg.BARS['2'], pg.DIM + dialog('Leave the table?', CONF_LEAVE, UNDER)))
D('e5-leave-desktop', 'Leave the table?', lambda: G0() + DM + dialog('Leave the table?', CONF_LEAVE, ABOVE))

# ------------------------------------------------------------------ results
WON = [('I', 'Lasse', 20), ('II', 'Ada', 15), ('III', 'Sanne', 13), ('IV', 'Max', 11)]                # possible under the rules: 15 rounds, 6 calls, 3 right
WNIGHT = [('liar', 'Liar of the Night', 'Sanne', 'most bluffs nobody called'), ('eagle', 'Eagle Eye', 'Lasse', '2 of 2 calls right'), ('trig', 'Trigger Happy', 'Max', '3 Liar calls'), ('choir', 'Choirboy', 'Ada', 'most honest plays')]
award = lambda a: '<div class="aw">' + ''.join(f'<div><span class="md">{MED[k]}</span><span><b>{t}</b><small>{by(w)}{d}</small></span></div>' for k, t, w, d in a) + '</div>'
def conf(pts): return '<div class="conf" aria-hidden="true">' + ''.join(f'<i style="left:{x}%;top:{y}%;background:{c};transform:rotate({r}deg)"></i>' for x, y, c, r in pts) + '</div>'
PIECES = [(9, 5, '#EBCB8B', 24), (20, 11, '#C8414B', -30), (31, 3.500, '#F4EAD5', 60), (68, 4, '#C9A15A', -18), (80, 10, '#EBCB8B', 48), (90, 4.500, '#C8414B', 12), (13, 17, '#F4EAD5', -52), (87, 17, '#C9A15A', 70)]
P('f1-won', 'Result: you won', lambda: framed(conf(PIECES) + WINNER('Lasse') + f'<span class="kk" style="margin:10px 0 0">Tonight\'s winner</span>{wname("Lasse", 40)}<p style="margin:4px 0 8px"><b>20 points</b> · you won!</p>{ranks(WON)}<h2 style="margin:18px 0 10px">Awards of the night</h2>{award(WNIGHT)}<div class="fill"></div>{btn("big", "Rematch")}<div class="two" style="margin:6px 0 -14px">{btn("txt", "Game stats")}{btn("txt", "Leave")}</div>'), extra=RESP)
def resultd(name, line, ranking, awards, talk, c=''):
    left = f'<div class="ctr" style="justify-content:center;position:relative">{WINNER(name)}<span class="kk" style="margin:12px 0 0">Tonight\'s winner</span>{wname(name, 54)}<p style="font-size:17px;margin-top:4px">{line}</p></div>'
    x = (f'<div style="display:grid;grid-template-columns:270px minmax(0,1fr);gap:30px">{left}<div>{ranks(ranking)}</div></div><h2 style="margin:22px 0 12px;text-align:center">Awards of the night</h2>{award(awards)}'
         f'<div style="display:grid;grid-template-columns:1.500fr 1fr 1fr;gap:10px;margin-top:22px">{btn("big", "Rematch")}{btn("lin", "Game stats")}{btn("lin", "Leave")}</div>')
    return gs.TOP().replace(ph.ib('more', 'Menu'), '') + f'<div class="lb0"><div class="mid0">{c}<div class="wn res" style="display:block;width:800px;padding:26px 30px">{x}</div></div><div class="ct">{gs.head()}<div class="ms">{gs.msgs(talk)}</div>{gs.box()}</div></div>'
D('f1-won-desktop', 'Result: you won', lambda: resultd('Lasse', '<b>20 points</b> · you won!', WON, WNIGHT, [('Sanne', 'gg!'), ('Max', 'rematch?')], conf([(3, 9, '#EBCB8B', 24), (9, 5, '#C8414B', -30), (20, 6.500, '#F4EAD5', 60), (34, 4, '#C9A15A', 20), (50, 7, '#C8414B', -44), (66, 4, '#EBCB8B', -18), (80, 7, '#F4EAD5', 48), (91, 4, '#C9A15A', 12), (96, 11, '#C8414B', 40), (2.500, 27, '#C9A15A', -52), (96.500, 31, '#EBCB8B', 70), (3.500, 46, '#F4EAD5', 15), (95.500, 52, '#C9A15A', -35)])))
RES2 = lambda: resultd('Max', '<b>20 points</b> · you came second', FINAL, NIGHT, [('Sanne', '??? nobody caught me 😎'), ('Max', 'rematch?')])
D('f2-result-desktop', 'Result: someone else won', RES2)
STATD = lambda: ('<p class="mu" style="margin:-8px 0 10px">First to 20 · 16 rounds · 7 Liar calls</p>' + stat('', 'Cards played', 'Caught bluffing', 'Calls right', cls='h2_') + ''.join(stat(stname(n), a, b, c) for n, a, b, c in STATS)
    + f'<div class="bal" style="display:grid;grid-template-columns:1fr 1.250fr;gap:14px;margin-top:22px"><div style="border:1px solid rgba(201,161,90,.4);border-radius:8px;padding:14px 16px"><span class="kk" style="display:block;height:20px;line-height:20px">Biggest pot</span><p style="margin-top:4px">You won <b>5 extra points</b> with one call.</p></div><div style="border:1px solid rgba(201,161,90,.4);border-radius:8px;padding:14px 16px"><span class="kk" style="display:flex;align-items:center;gap:8px;height:20px;line-height:20px"><span style="flex:1">Your bluffs</span><span style="display:flex;align-items:center;gap:6px;letter-spacing:0;text-transform:none;font-weight:500">{I["lock"].replace("<svg ", "<svg style=width:15px;height:15px ")}only you see this</span></span><p style="margin-top:4px">You bluffed <b>8 times</b>, and <b>6</b> got away.</p></div></div><p class="mu sm2" style="margin-top:16px">Nobody sees how often someone else bluffed.</p>')
D('f3-stats-desktop', 'Game stats', lambda: RES2() + win(title('Game stats') + STATD(), 760))
D('f4-record-desktop', 'Your record', lambda: dwin(f'{recwin("On this device since 14 November")}{record(w=4)}{KEEP}<button class="txt" style="width:auto;align-self:flex-start;padding:0;color:#FF9A8A;margin-bottom:-14px">Erase my record</button>', 900))
AWAY = message(CARDS3, 'The game has ended', '<p style="margin-bottom:16px">The game at table <b>K7Q2X</b> finished while you were away. Max won.</p>' + ranks(), btn('big', 'Back to the menu'))
P('f5-away', 'The game ended while you were away', lambda: pmsg(AWAY))
D('f5-away-desktop', 'The game ended while you were away', lambda: dmsg(AWAY))

# ------------------------------------------------------------------ the host during the game: tap a player
mi.CSS += """
.pl.sel_ .plate{border-color:#EBCB8B;box-shadow:0 0 0 2px #EBCB8B,0 0 22px rgba(235,203,139,.55)}.pop3{width:max-content;min-width:270px}.pop3.at_{transform:translateX(-50%)}.pop3.at_ .it{height:44px;padding:0 6px 0 2px}.pop3.at_:before{content:"";position:absolute;left:50%;top:-8px;margin-left:-8px;border:8px solid transparent;border-top:0;border-bottom-color:#C9A15A}.pop3.at_:after{content:"";position:absolute;left:50%;top:-6px;margin-left:-7px;border:7px solid transparent;border-top:0;border-bottom-color:#1F1215}
.els{align-items:flex-start;flex-wrap:wrap;gap:11px;padding:12px 14px;margin-bottom:14px;border-color:rgba(201,161,90,.6)}.els>svg{color:#EBCB8B;margin-top:1px}.els p{flex:1;min-width:0;font-size:14px!important;line-height:1.4!important;color:#D9CBB0;text-align:left;text-wrap:balance}.els p b{text-wrap:balance}.els p b{display:block;font-size:15px;color:#EFE3CC;margin-bottom:2px}.els .sm3{align-self:center}
.scr>.bod:has(+.ft){overflow-y:auto;padding-bottom:0;scrollbar-width:none}.scr>.ft{flex:none;padding:0 20px 20px}.scr>.ft:has(.txt){padding-bottom:18px}
"""
DOTAP = lambda n: f'<button class="it">{I["host"]}Make {n} the host</button>'
DOBOT = lambda n: f'<button class="it">{I["bot"]}Let a bot play for {n}</button>'
DOOUT = f'<button class="it r">{I["out"]}Remove from the table</button>'
def picked(h, n):
    """The name plate of the player who was tapped, lit up."""
    a = h.index(f'<span class="n">{n}</span>'); a = h.rindex('<div class="pl', 0, a); return h[:a] + '<div class="pl sel_' + h[a + len('<div class="pl'):]
def under(x, *b): return f'<div class="pop3 at_" role="menu" style="left:{x}px;top:445px">{"".join(b)}</div>'      # on the felt under the plate: no player is covered
CALM = lambda **k: gs.first(**{**dict(sel=(), bubble=None, left=gs.yours(28), right=gs.CHOOSE), **k})
def gone(): return Moment([('Sanne', 8, 3, 2), ('You', 9, 5, 0), ('Ada', 6, 5, 0)], 'You', 'Sanne', sel=(), left=gs.yours(28), right=gs.CHOOSE)
def pair(): return Moment([('Sanne', 8, 3, 2), ('You', 9, 5, 0)], 'You', 'Sanne', sel=(), talk=[('Sanne', 'just the two of us?'), ('You', 'looks like it')], left=gs.yours(28), right=gs.CHOOSE)
ASKOUT = '<p>Max loses the points, and can come back in 10 minutes at the earliest.</p>' + two(btn('big', 'Cancel'), btn('red2', 'Remove'))
ASKEND = '<p>Sanne can come back in 10 minutes at the earliest. Only you are left, so the game ends <b>without a winner</b>.</p>' + two(btn('big', 'Cancel'), btn('red2', 'Remove'))
OUTDONE = (I['out'], 'Max was removed', 'They can come back in 10 minutes.')
HANDED = (I['host'], 'Sanne is the host now', 'They can make you the host again.')
MADEHOST = 'You are the host now', 'Max made you the host. The tools are in the ⋯ menu.'
P('g1-tap', 'The host taps a player', lambda: pgame(CALM(), pg.BARS['2'], DM + sheet('Sanne', DOTAP('Sanne') + DOOUT, fig_=fig('Sanne'))))
P('g2-tap-offline', 'The host taps a player who is offline', lambda: pgame(M('9'), pg.BARS['9'], DM + sheet('Max', DOBOT('Max') + DOOUT, fig_=fig('Max', off=True))))
P('g3-remove', 'Remove a player during the game', lambda: pgame(CALM(), pg.BARS['2'], pg.DIM + dialog('Remove Max?', ASKOUT, UNDER, fig('Max'))))
P('g4-remove-last', 'Remove the last other player', lambda: pgame(pair(), pg.BARS['2'], pg.DIM + dialog('Remove Sanne?', ASKEND, UNDER, fig('Sanne'))))
P('g5-gone', 'A player was removed, everyone sees this', lambda: pgame(gone(), pg.BARS['2'], toast('left:16px;right:16px;top:66px', *OUTDONE)))
P('g6-handed', 'You made someone else the host', lambda: pgame(CALM(), pg.BARS['2'], toast('left:16px;right:16px;top:66px', *HANDED)))
D('g1-tap-desktop', 'The host clicks a player', lambda: picked(dgame(CALM()), 'Sanne') + under(948, DOTAP('Sanne'), DOOUT))
D('g2-tap-offline-desktop', 'The host clicks a player who is offline', lambda: picked(dgame(M('9')), 'Max') + under(790, DOBOT('Max'), DOOUT))
D('g3-remove-desktop', 'Remove a player during the game', lambda: dgame(CALM()) + DM + dialog('Remove Max?', ASKOUT, ABOVE, fig('Max')))
D('g4-remove-last-desktop', 'Remove the last other player', lambda: dgame(pair()) + DM + dialog('Remove Sanne?', ASKEND, 'left:400px;right:auto;width:780px;top:168px', fig('Sanne')))
D('g5-gone-desktop', 'A player was removed, everyone sees this', lambda: dgame(gone(), toast('left:610px;top:76px;width:360px', *OUTDONE)))
D('g6-handed-desktop', 'You made someone else the host', lambda: dgame(CALM(), toast('left:610px;top:76px;width:360px', *HANDED)))
P('g7-made-host', 'Another player made you the host', lambda: pgame(CALM(), pg.BARS['2'], toast('left:60px;right:10px;top:62px', 'host', *MADEHOST, '<u style="right:4px"></u>'), on='more'))
D('g7-made-host-desktop', 'Another player made you the host', lambda: lit(dgame(CALM(), toast('right:12px;top:66px;width:350px', 'host', *MADEHOST, '<u style="right:16px"></u>'))))
def LONGN(): m = mi.longm(left=gs.yours(28), right=gs.CHOOSE); m.sel = (); return m
P('g8-long', 'Player options, a name of 20 letters', lambda: pgame(LONGN(), pg.BARS['2'], DM + sheet(mi.LONG['Max'], DOTAP(mi.LONG['Max']) + DOOUT, fig_=fig('Max'))), extra=mi.NAMES)
D('g8-long-desktop', 'Player options, a name of 20 letters', lambda: picked(dgame(LONGN()), mi.LONG['Max']) + under(790, DOTAP(mi.LONG['Max']), DOOUT), extra=mi.NAMES)
D('g9-lobby-long-desktop', 'Lobby, options for a player with a name of 20 letters', lambda: re.sub(r'\bMax\b', mi.LONG['Max'], OPTD()))

# ------------------------------------------------------------------ a seat at another table
def other(code, act): return f'<div class="back els">{I["warn"]}<p><b>You still have a seat at table {code}</b>If you {act}, you lose that seat and your points.</p><button class="sm3 l">Rejoin</button></div>'
MAXS = lambda act: other('M4T8P', act)
MINE_ = lambda act: other('K7Q2X', act)
def put(h, before, x): i = h.rindex(before); return h[:i] + x + h[i:]
SEAT = '<button class="big">Take a seat'
def foot(h, before, x):
    """On a phone the notice and the main button stay at the bottom; the rest scrolls behind them."""
    i = h.rindex(before); return h[:i] + '</div><div class="ft">' + x + h[i:]
INVITED = lambda: foot(scr(joinpage()), SEAT, MAXS('sit down here'))
P('h1-invited', 'Invite link, with a seat at another table', INVITED)
RUNNING = lambda: put(pmsg(message(thin(I[LINKS['link-running'][0]]), *LINKS['link-running'][1:])), SEAT, MAXS('sit down here'))
P('h2-running', 'The game has started, with a seat at another table', RUNNING)
JOIN2 = JOIN().replace('K7Q2X', 'M4T8P').replace('<div class="inp2 er">Sanne</div>', '<div class="inp2">Lasse</div>'); JOIN2 = JOIN2[:JOIN2.index('<span class="err">')] + JOIN2[JOIN2.index('</span></span>') + 14:]
MODE1 = op('Standard', 'First to 20 points', 1) + op('Short', 'First to 10 points', 0) + op('Timed', 'Most points when time is up', 0)
NEWT = lambda: scr(hd('New table') + f'<div class="bod">{fld("Your name", "<div class=inp2>Lasse</div>")}{fld("Your look", LOOKT())}{fld("Game", f"<div class=ops role=radiogroup>{MODE1}</div>")}<div class="fill"></div>{LATER}</div><div class="ft">{MINE_("open a new table")}{btn("big", "Open the table")}</div>')
P('h3-new', 'New table, with a seat at another table', NEWT)
JOINT = lambda: scr(hd('Join a table') + f'<div class="bod">{JOIN2}<div class="fill"></div></div><div class="ft">{MINE_("sit down here")}{btn("big", "Take a seat")}{btn("txt", "Browse open tables")}</div>')
P('h4-join', 'Join with a code, with a seat at another table', JOINT)
D('h1-invited-desktop', 'Invite link, with a seat at another table', lambda: put(joind().replace('<div style="height:24px"></div>', '<div style="height:4px"></div>'), SEAT, MAXS('sit down here')))
D('h2-running-desktop', 'The game has started, with a seat at another table', lambda: put(dmsg(message(thin(I[LINKS['link-running'][0]]), *LINKS['link-running'][1:])), SEAT, MAXS('sit down here')))
D('h3-new-desktop', 'New table, with a seat at another table', lambda: dwin(f'{wh("New table")}<div style="display:grid;grid-template-columns:1fr 1fr;gap:18px">{fld("Your name", "<div class=inp2 style=height:64px>Lasse</div>")}{fld("Your look", LOOKT())}</div>{fld("Game", f"<div class=ops role=radiogroup style=grid-template-columns:repeat(3,1fr)>{MODE1}</div>")}{MINE_("open a new table")}<div class="lt2">{LATER}{btn("big", "Open the table")}</div>', 760), extra='.op{min-height:74px}')
D('h4-join-desktop', 'Join with a code, with a seat at another table', lambda: dwin(f'{wh("Join a table")}{JOIN2}<div style="height:18px"></div>{MINE_("sit down here")}{two(btn("lin", "Browse open tables"), btn("big", "Take a seat"))}', 500))

# ------------------------------------------------------------------ the same on small phones: the top line and the main button always stay in view
DOWN = 'url("data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 width=%2726%27 height=%2726%27 viewBox=%270 0 24 24%27 fill=%27none%27 stroke=%27%23EBCB8B%27 stroke-width=%272.2%27 stroke-linecap=%27round%27 stroke-linejoin=%27round%27%3E%3Cpath d=%27M6 9l6 6 6-6%27/%3E%3C/svg%3E")'
LINE = '.ft:before{content:"";position:absolute;left:0;right:0;bottom:100%;height:46px;background:' + DOWN + ' center bottom 1px no-repeat,linear-gradient(transparent,#140B0D 19px);pointer-events:none}.ft{position:relative;border-top:0!important;padding-top:12px!important;z-index:1}.ft .els{margin-bottom:10px}'       # only where something scrolls behind it; the arrow is the one of the menu
MORE = '.sht.mn:after{content:"";position:absolute;left:0;right:0;bottom:0;height:62px;background:' + DOWN + ' center bottom 4px no-repeat,linear-gradient(transparent,#1F1215 26px);pointer-events:none}'       # the arrow has a strip of its own
SLIM = '.bod>.els{margin-bottom:12px;flex:none}.fgs{padding-left:4px;padding-right:4px}.fgs div{font-size:12px;letter-spacing:-.02em}.els>svg{display:none}.els{padding:10px 12px}.els .sm3{padding:0 14px}.ft{padding-bottom:8px!important}'
LARGE = '.mn .it{font-size:20px;height:auto;min-height:54px}.mn .tl{font-size:19px}.mn .tl small,.mn .sm2{font-size:16px!important}.mn .stp b{font-size:19px!important}.mn .sg button{font-size:17px}.mn .kk{font-size:14px;letter-spacing:.1em}'      # text size "Larger": the choices go under their label when they no longer fit beside it
SIDEP = '.hd2{height:46px}.bod{display:grid;grid-template-columns:1fr 1fr;gap:0 18px;align-content:start;padding-top:12px!important}.bod>.els{grid-column:1/3;margin:0 0 12px;padding:9px 14px}.bod .inp2,.bod .tl{height:auto;min-height:64px}.ft{display:grid;grid-template-columns:1fr 300px;gap:14px;align-items:center;border-top:1px solid rgba(201,161,90,.3);padding:10px 20px 12px!important}.ft .els{margin:0;padding:8px 14px}'      # on its side: two columns, and the notice beside the button
SNEW = '.ops{grid-template-columns:repeat(3,1fr)}.bod>.fld:nth-of-type(3),.bod>.mu{grid-column:1/3}.bod>.els~.fld:nth-of-type(3){grid-column:auto}.bod>.els~.fld:nth-of-type(4){grid-column:1/3}.bod>.mu{margin:0 0 12px!important}'
SINV = '.bod>.kk{grid-row:2}.bod>h1{grid-row:3}.bod>.pill{grid-row:4}.bod>.fgs{grid-row:5;margin:12px 0!important}.bod>.fld{grid-area:2/2/5/3;margin:0}.bod>.fld+.fld{grid-area:5/2;margin:12px 0 0}.bod>.fill{display:none}'
ONE = '.ft{grid-template-columns:1fr}.ft:has(.txt){grid-template-columns:1fr 130px}'                                  # only the button stays: the notice went to the top of the page
def ontop(h):
    """Little room: the notice goes to the top of the page and scrolls along, so that it is still seen first."""
    i = h.index('<div class="back els">'); j = h.index('</button></div>', i) + 15; n = h[i:j]; h = h[:i] + h[j:]; k = h.index('>', h.index('<div class="bod"')) + 1; return h[:k] + n + h[k:]
def RUNTOP():
    h = RUNNING(); i = h.index('<div class="back els">'); j = h.index('</button></div>', i) + 15; n = h[i:j]; h = h[:i] + h[j:]; k = h.index('<div class="fr2">') + 17; return h[:k] + n + h[k:]
RTOP = '.fr2{padding:12px 16px}.fr2>.els{margin:0;width:100%;box-sizing:border-box;padding:9px 14px}.fr2 .ico2{display:none}.fr2>div:last-child{display:grid!important;grid-template-columns:1fr 130px;gap:14px!important;align-items:center}.fr2 .txt{margin:0}'
BIGT = '.scr .kk{font-size:14px;letter-spacing:.1em}.scr h1{font-size:25px}.inp2,.op{font-size:20px}.scr .tl{font-size:18px}.scr .tl small,.op small,.scr .mu{font-size:16px!important}.els p{font-size:17px!important}.els p b{font-size:18.500px}.els .sm3{font-size:15px}.scr .big{font-size:17px}'      # text size "Larger" on a page
size = lambda w, h: f'.ph{{width:{w}px;height:{h}px}}'
def S_(k, cap, fn, w, h, x=''): P(k, cap, fn, w=w, h=h, extra=x)
menuon = lambda: pgame(M('9'), pg.BARS['9'], DM + mi.menusheet(), on='more')
S_('i1-menu-375', 'Menu on a small phone, 375 × 667', menuon, 375, 667, mi.SHORT % .9617 + '.sht.mn{zoom:1.0398}' + MORE)
S_('i2-menu-320', 'Menu on the smallest phone, 320 × 568', menuon, 320, 568, mi.SHORT % .8206 + '.sht.mn{zoom:1.2186}.mn .sg button{font-size:13px}' + MORE)
S_('i3-new-375', 'New table on a small phone, 375 × 667', NEWT, 375, 667, size(375, 667) + LINE)
S_('i4-new-320', 'New table on the smallest phone, 320 × 568', lambda: ontop(NEWT()), 320, 568, size(320, 568) + LINE + SLIM + '.bod{padding-top:10px}.bod .fld{margin-bottom:9px;gap:5px}.bod .inp2{height:46px}.bod .tl{min-height:56px;padding:4px 10px}.op{min-height:56px;padding:5px 14px}')
S_('i7-menu-large-320', 'Menu with larger text, on the smallest phone, scrolled down', menuon, 320, 568, mi.SHORT % .8206 + '.sht.mn{zoom:1.2186}' + LARGE + '.ma>:first-child{margin-top:-346px}')
S_('i8-invited-long-320', 'Invite link, the host has a name of 20 letters', lambda: ontop(INVITED()).replace('Lasse', mi.LONG['Ada']), 320, 568, size(320, 568) + LINE + SLIM)
S_('i9-new-side', 'New table, phone on its side, 844 × 390', NEWT, 844, 390, size(844, 390) + SIDEP + SNEW)
S_('i10-invited-side', 'Invite link, phone on its side, 844 × 390', INVITED, 844, 390, size(844, 390) + SIDEP + SINV + '.ft{grid-template-columns:1fr 200px 110px}')
MSIDE = mi.SIDE + '.sht.mn{max-height:calc(100% - 8px)}.scl{display:grid;grid-template-columns:1fr 1fr;gap:0 40px;align-items:start;padding-bottom:12px}.ma,.mb{display:flex;flex-direction:column}.ma{padding-top:4px}.scl>.hr{display:none}.mn .it{height:44px}.mn .tip{margin-top:2px}.mn .shh{margin-bottom:0}.mn .tl{min-height:58px}'
MENUS = lambda: lit(mi.sideways()) + DM + mi.menusheet()
D('i11-menu-side', 'Menu, phone on its side, 844 × 390', MENUS, w=844, h=390, extra=MSIDE)
S_('i12-new-large-320', 'New table with larger text, on the smallest phone', lambda: ontop(NEWT()), 320, 568, size(320, 568) + LINE + SLIM + BIGT + '.els .sm3{flex:1 0 100%;height:46px}')
S_('i13-new-large-side', 'New table with larger text, phone on its side', lambda: ontop(NEWT()), 844, 390, size(844, 390) + SIDEP + SNEW + LINE + BIGT + ONE)
S_('i14-join-side', 'Join with a code, phone on its side', JOINT, 844, 390, size(844, 390) + SIDEP + '.ft{grid-template-columns:1fr 160px 190px}.bod>.sm2,.bod>.mu{grid-column:1/3}')
S_('i15-running-side', 'The game has started, phone on its side', RUNNING, 844, 390, size(844, 390) + '.fr2{padding:20px}.fr2 .els{margin:0;padding:8px 14px}.fr2>div:last-child{display:grid!important;grid-template-columns:1fr 190px 100px;gap:14px!important;align-items:center}.fr2 .txt{margin:0}')
S_('i16-new-side-small', 'New table, small phone on its side, 667 × 375', lambda: ontop(NEWT()), 667, 375, size(667, 375) + SIDEP + SNEW + LINE + ONE)
S_('i17-invited-side-small', 'Invite link, smallest phone on its side, 568 × 320', lambda: ontop(INVITED()), 568, 320, size(568, 320) + SIDEP + SINV + LINE + ONE)
D('i18-menu-side-small', 'Menu, small phone on its side, 667 × 375', MENUS, w=667, h=375, extra=MSIDE + MORE + '.mn .sg button{font-size:13px}')
BELOW = 'left:104px;width:340px;bottom:10px'                                                                         # at the bottom of the table: only your own back is covered
SBOX = '.dlg{left:50%;right:auto;width:440px;top:auto;bottom:18px;transform:translateX(-50%);padding:18px 22px 18px;gap:8px}.sht{left:50%;right:auto;width:440px;box-sizing:border-box;transform:translateX(-50%);padding-bottom:12px}'
sided = lambda: mi.sideways(CALM(), pg.BARS['2'])
D('i19-message-side', 'A message, phone on its side', lambda: sided() + toast(BELOW, *HANDED), w=844, h=390, extra=mi.SIDE)
D('i20-made-host-side', 'Another player made you the host, phone on its side', lambda: lit(sided()) + toast(BELOW, 'host', *MADEHOST), w=844, h=390, extra=mi.SIDE)
D('i21-tap-side', 'The host taps a player, phone on its side', lambda: sided() + DM + sheet('Sanne', DOTAP('Sanne') + DOOUT, fig_=fig('Sanne')), w=844, h=390, extra=mi.SIDE + SBOX)
D('i22-remove-side', 'Remove a player, phone on its side', lambda: sided() + DM + dialog('Remove Max?', ASKOUT, '', fig('Max')), w=844, h=390, extra=mi.SIDE + SBOX)
S_('i5-invited-320', 'Invite link on the smallest phone, 320 × 568', lambda: ontop(INVITED()), 320, 568, size(320, 568) + LINE + SLIM)
S_('i6-running-320', 'The game has started, on the smallest phone, 320 × 568', RUNNING, 320, 568, size(320, 568) + SLIM + '.fr2{padding:14px 14px 6px}.fr2 .ico2{display:none}.fr2 .bigt{font-size:25px}.fr2 .els{margin-bottom:0}')

# ------------------------------------------------------------------ the lobby and the result where there is little room
HOSTL = lambda: foot(scr(mi.lobby()), '<button class="big', '')
LSIDE = '.hd2{height:46px}.bod{display:grid;grid-template-columns:1fr 1fr;gap:0 22px;align-content:start;padding:6px 20px 0!important}.bod>div:nth-child(2){grid-area:1/1;padding:0 2px 2px!important}.pr{grid-column:1;height:50px}.codep{grid-area:1/2/3/3;display:grid;grid-template-columns:auto 1fr;gap:2px 16px;padding:9px 14px;align-content:center;margin:4px 4px 10px}.codep .two{grid-area:1/2/3/3;margin:0}.codep .cod{font-size:28px}.codep .lin{padding:0 6px}.fill{display:none}.bod>div:last-child{grid-area:3/2/7/3;margin:0!important}.ft{padding:10px 20px 12px!important}'
S_('i23-lobby-side', 'Lobby, phone on its side, 844 × 390', HOSTL, 844, 390, size(844, 390) + LSIDE)
S_('i24-lobby-side-small', 'Lobby, smallest phone on its side, 568 × 320', HOSTL, 568, 320, size(568, 320) + LSIDE + LINE + '.codep .lin svg{display:none}.codep .cod{font-size:22px}.tl>svg:first-child{margin:0 6px!important}.codep{gap:2px 10px;padding:9px 10px}.codep .two{gap:6px}.codep .lin{font-size:12px;letter-spacing:.04em}')
S_('i25-lobby-320', 'Lobby on the smallest phone, 320 × 568', HOSTL, 320, 568, size(320, 568) + LINE + '.ft{padding:0 16px 8px!important}')
def ended(name, line, r, a, x=''):
    """The result with a part that scrolls and buttons that stay."""
    return framed(x + f'<div class="rb"><div class="rw1">{WINNER(name)}<span class="kk" style="margin:10px 0 0">Tonight\'s winner</span>{wname(name, 40)}<p style="margin:4px 0 8px">{line}</p></div><div class="rw2">{ranks(r)}</div><h2>Awards of the night</h2>{a}</div><div class="ft">{btn("big", "Rematch")}{btn("txt", "Game stats")}{btn("txt", "Leave")}</div>')
LOST = lambda: ended('Max', '<b>20 points</b> · you came second', FINAL, award(NIGHT))
RB = '.fr2{padding:0;overflow:hidden}.rb{flex:1;min-height:0;width:100%;box-sizing:border-box;overflow-y:auto;scrollbar-width:none;padding:16px 15px 0}.rb h2{margin:16px 0 10px}.rw1{display:flex;flex-direction:column;align-items:center}.fr2 .ft{width:100%;box-sizing:border-box}.fr2 .ft .txt{margin:0}'
RSIDE = RB + '.rb{display:grid;grid-template-columns:1fr 1fr;gap:0 28px;align-content:start;align-items:center;padding:10px 20px 0}.rb h2{grid-column:1/3;margin:8px 0 7px}.rb .aw{grid-column:1/3}.rk{height:37px}.fr2 .win_ .av{--f:66px!important}.rw1 .kk{margin-top:6px!important}.rw1 .bigt{font-size:32px!important}.rw1 p{margin:2px 0 0!important}.fr2 .ft{display:grid;grid-template-columns:1fr 150px 110px;gap:10px;padding:8px 20px 10px!important}'
S_('i26-result-side', 'Result, phone on its side, 844 × 390', LOST, 844, 390, size(844, 390) + RSIDE + '.rb .aw{grid-template-columns:repeat(4,1fr)}.aw>div{padding:5px 8px;gap:8px}.rk{height:34px}.fr2 .win_ .av{--f:56px!important}.rb{padding-top:8px}.rb h2{margin:5px 0 6px}.aw small{line-height:1.2}')
S_('i27-result-side-small', 'Result, smallest phone on its side, 568 × 320', LOST, 568, 320, size(568, 320) + RSIDE + LINE + '.fr2{inset:8px}')
S_('i28-result-320', 'Result on the smallest phone, 320 × 568', LOST, 320, 568, size(320, 568) + RB + LINE + '.fr2{inset:8px}.fr2 .ft{display:grid;grid-template-columns:1fr 1fr;gap:0;padding:0 14px 2px!important}.fr2 .ft .big{grid-column:1/3}.fr2 .txt{font-size:13px}.rk{height:42px}.fr2 .win_ .av{--f:84px!important}.aw{grid-template-columns:1fr}')
S_('i29-running-side-small', 'The game has started, smallest phone on its side, 568 × 320', RUNTOP, 568, 320, size(568, 320) + RTOP + '.fr2{inset:7px}')
S_('i30-join-side-small', 'Join with a code, smallest phone on its side, 568 × 320', lambda: ontop(JOINT()), 568, 320, size(568, 320) + SIDEP + LINE + '.bod>.sm2,.bod>.mu{grid-column:1/3;padding-bottom:14px}.ft{grid-template-columns:1fr 200px}')
S_('i31-join-large-side', 'Join with a code, larger text, phone on its side', lambda: ontop(JOINT()), 844, 390, size(844, 390) + SIDEP + BIGT + '.bod>.sm2,.bod>.mu{grid-column:1/3}.scr .txt{font-size:17px}.ft{grid-template-columns:1fr 270px}')
S_('i32-running-large-side', 'The game has started, larger text, phone on its side', RUNTOP, 844, 390, size(844, 390) + RTOP + BIGT + '.scr .bigt{font-size:35px}.fr2>p{font-size:18.5px}.scr .txt{font-size:17px}.fr2>.els{width:100%}')

if __name__ == '__main__': mi.main('wi')
