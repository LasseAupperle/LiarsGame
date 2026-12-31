"""The complete phone game screen: the same moments of play as game_screen.py, in the phone room (layout B, whole table in view).
Usage: python3 phone_game.py [speakeasy|train|herringbone] [cards 1 2 …]  (no room: the jazz club; the others write out/pg-<room>-<moment>.dc.html)  ->  out/pg-cards-{a,b,c}.dc.html (where the played cards lie) and out/pg-<moment>.dc.html"""
import sys, os, re
import game_screen as gs
import phone as ph, phone_rooms as pr
import scene as sc
from scene import *  # noqa

ZONES = {'b': {'left': (-.54, .4), 'far': (0, .67), 'right': (.54, .4), 'you': (-.34, -.84)}}
ZONES['c'] = ZONES['b']
MODE = 'b'
LOOK_ = 'jazz'                                                                   # the room everything is drawn in
at = ph.at

def seats(m):
    """Who sits where with which cards, and where their played cards lie."""
    gs.seat_players(m); sc.LIFT.update(left=17, far=12, right=17); gs.ZONE.update(ZONES['b']); gs.CARD[:] = [.23, .33, .3, .26]

def room_svg(cam, rid, m, mode):
    seats(m)
    room, d, *rest = pr.ROOMS[LOOK_][1](cam, rid); lampfn = rest[0] if rest else None
    front = rest[1] if len(rest) > 1 else ph.players_table(cam, rid, pr.LAMPS, chairs=True, lampfn=ph.NO_LAMPS, props=pr.PROPS)
    rv = m.reveal
    if mode != 'b': m.reveal = m.reveal or True                                  # the last play lies in the middle instead
    z = '' if mode == 'a' else gs.zones(cam, rid, m); m.reveal = rv
    b = unlay(room) + front + z + ''.join(ph.lamp(cam, rid, *l, fn=lampfn) for l in pr.LAMPS)
    r = f'<rect width="{ph.PW}" height="{ph.PH}"'
    b += f'{r} fill="url(#{rid}grade)"/>' + sc.you_and_chair(cam, rid) + f'{r} fill="url(#{rid}vig)"/>'
    miss = set(re.findall(r'url\(#([^)]+)\)', b)) - set(re.findall(r'\bid="([^"]+)"', b + d)); assert not miss, miss
    return ph.wrap(rid, b, d)

PLATE = {'far': 'left:195px;top:286px;transform:translate(-50%,-50%)', 'left': 'left:6px;top:324px;transform:translateY(-50%)', 'right': 'right:6px;top:324px;transform:translateY(-50%)', 'you': 'left:246px;top:532px;transform:translateY(-50%)'}
SEATX = {'left': 79, 'far': 195, 'right': 311}

def plate(m, name):
    p = gs.plate(m, name, 0, 0); return re.sub(r'style="[^"]*"', f'style="{PLATE[m.seat[name]]}"', p, count=1)

def tablecard(m, y):
    x = 195
    if m.reveal or m.called: x, y = {'right': 149, 'left': 241, 'far': 195}[m.seat[m.last]], 485    # room for the turned cards and the ribbon, from the call on
    r, su, red = gs.SUIT[m.table]
    return (f'<div class="tc{" dk_" if m.spot else ""}" style="left:{x}px;top:{y}px"><div class="cd sm {red}"><span class="r">{r}</span><span class="s">{su}</span></div><div><span class="k">Table card</span><span class="q">{m.table}s</span><span class="pot">Pot {gs.pot(m)}</span></div></div>')

def claim(m, mode):
    if not m.last or m.reveal: return ''
    n = next(p[3] for p in m.order if p[0] == m.last); seat = m.seat[m.last]
    who, what = f'{m.last} claim{"" if m.last == "You" else "s"}', f'{n} {m.table}{"" if n == 1 else "s"}'
    if mode != 'b':
        cards = ''.join(f'<div class="cd bk" style="transform:rotate({(i - (n - 1)/2)*9:.0f}deg)"></div>' for i in range(n))
        return f'<div class="mid">{cards}</div><div class="clm" style="left:195px;top:497px">{who} <b>{what}</b></div>'
    pos = {'left': 'left:82px;top:379px', 'right': 'right:82px;top:379px', 'far': 'left:0;right:0;top:375px;text-align:center', 'you': 'left:192px;top:470px'}[seat]
    return f'<div class="clm p2 {seat}{" lt_" if m.spot else ""}" style="{pos}"><span>{who}</span> <b>{what}</b></div>'

HEAD = {'left': (79, 250), 'far': (195, 215), 'right': (311, 250), 'you': (195, 575)}
def spot(m):
    """Only the players in the duel stay lit."""
    if not m.spot: return ''
    g = ','.join(f'radial-gradient(ellipse 125px {120 if m.seat[n] == "you" else 190}px at {HEAD[m.seat[n]][0]}px {HEAD[m.seat[n]][1] + (0 if m.seat[n] == "you" else 40)}px,transparent 50%,#000 100%)' for n in m.spot)
    return f'<div class="spot" style="-webkit-mask:{g};-webkit-mask-composite:source-in;mask:{g};mask-composite:intersect"></div>'

RX = {'left': 122, 'far': 195, 'right': 268}
def reveal(m):
    if not m.reveal: return ''
    x = RX[m.seat[m.last]]; n = len(m.reveal); o = ''
    for i, (r, su, c, good) in enumerate(m.reveal):
        d = 'M3.5 8.5 6.6 11.5 12.5 5' if good else 'M4.5 4.5l7 7M11.5 4.5l-7 7'
        o += (f'<div class="cd rv {c}" style="transform:rotate({(i - (n - 1)/2)*7:.0f}deg)"><span class="r">{r}</span><span class="s">{su}</span><i class="{"ok" if good else "ko"}"><svg viewBox="0 0 16 16" aria-hidden="true">'
              f'<path d="{d}" fill="none" stroke="#140B0D" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg></i></div>')
    o = f'<div class="rvs" style="left:{x}px;top:343px">{o}</div>'
    if m.verdict: o += f'<div class="rib2 {"bad_" if m.gain[m.last] < 0 else "good_"}" style="left:{x - (x - 195)*.04:.0f}px;top:441px">{m.verdict}</div>'
    return o

CALLED = ('<svg class="fly" viewBox="0 0 390 700" aria-hidden="true"><path d="M224 514 Q244 474 278 456" fill="none" stroke="#FF8A78" stroke-width="3" stroke-dasharray="6 6" stroke-linecap="round"/></svg><div class="liar" style="left:322px;top:434px">Liar!</div>')

def bubble(m):
    if not m.bubble: return ''
    seat = m.seat[m.bubble[0]]; pos = {'left': 'left:8px', 'right': 'right:8px', 'far': 'left:195px;transform:translateX(-50%)'}[seat]
    tail = {'left': 'left:71px', 'right': 'right:71px', 'far': 'left:50%'}[seat]
    return f'<div class="bub" style="{pos};bottom:{700 - (142 if seat == "far" else 180)}px">{m.bubble[1]}<u style="{tail}"></u></div>'

def hand(m):
    n = len(m.hand); o = ''
    for i, (r, su, c) in enumerate(m.hand):
        k = i - (n - 1)/2; sel = i in m.sel
        o += f'<div class="cd {"bk" if m.hidden else c}{" sel" if sel else ""}" style="transform:translateY({k*k*2.5 - (18 if sel else 0):.0f}px) rotate({k*6:.0f}deg)">' + ('' if m.hidden else f'<span class="r">{r}</span><span class="s">{su}</span>') + '</div>'
    return f'<div class="hand">{o}</div>' + ('<button class="show">Show my cards</button>' if m.hidden and m.turn else '')

def top(m, on=''):
    clock = f'<span class="tclk">{m.clock}</span>' if m.clock else f'<span class="rd">Round {m.round}</span>'
    b = lambda n, l: ph.ib(n, l).replace('class="ib"', f'class="ib{" ion" if n == on else ""}{" bdg" if n == "chat" and m.bubble and on != n else ""}"')
    return f'<div class="topbar"><div class="code">Table <b>K7Q2X</b></div><div class="ics">{clock}{b("stats", "Standings")}{b("chat", "Chat")}{b("more", "Menu")}</div></div>'

def bar_turn(sec, call=True, play='Choose cards', on=False, right='', off=False):
    ring = gs.clock_ring(sec) if sec else ''
    left = f'<button class="b {"wait" if off else "no_"}"{" disabled" if off else ""}>Call Liar<small>Right +4 · Wrong −1</small></button>' if call else ''
    return (f'<div class="row"><span class="yt">Your turn</span>{ring}<span class="gap"></span>{right}</div>'
            f'<div class="bts">{left}<button class="b {"yes" if on else "wait"}"{"" if on else " disabled"}>{play}<small>1 to 3 cards</small></button></div>')
def chosen(t): return f'<span class="ch_">{t}</span>{gs.EYE}'
def bar_says(head, body, extra='', eye=False):
    """eye: you hold cards, so they can be hidden; the button stands in the same place as in your turn."""
    return f'<div class="tell"><b>{head}</b><span>{body}</span>{extra}</div>' + (f'<span class="eyw">{gs.EYE}</span>' if eye else '')

def phone(cam, m, bar, mode=MODE, over='', on='', svg=None):
    """svg: a room that is drawn already (the moving ones)."""
    rid = 'pg'
    svg = svg or room_svg(cam, rid, m, mode); o = ''
    if m.turn and m.turn != 'You': o += f'<div class="lit" style="left:{SEATX[m.seat[m.turn]]}px;top:{215 if m.seat[m.turn] != "far" else 180}px"></div>'
    o += ''.join(plate(m, p[0]) for p in [*m.order, *m.out])
    o += tablecard(m, 432 if mode == 'b' else 378) + claim(m, mode) + spot(m) + reveal(m) + (CALLED if m.called else '') + bubble(m)
    return f'<div class="ph {m.cls}">{top(m, on)}<div class="room">{svg}{o}</div>{hand(m)}<div class="bar_">{bar}</div>{over}</div>'

CSS = re.search(r'body\{.*?\n\.cap\{[^}]*\}', ph.CSS, re.S)[0] + '''
.ph{width:390px;height:844px;background:#140B0D;position:relative;overflow:hidden}button{font-family:inherit}
''' + '\n'.join(l for l in ph.CSS.split('\n') if l.startswith(('.topbar', '.code', '.ib', '.room'))) + '\n' + '\n'.join(l for l in gs.CSS.split('\n') if l.startswith(('.pl{', '.plate', '.no{', '.crown', '.cd{', '.cd.', '.tc{', '.clm', '.bub', '.b.wait', '.dots', '.lit', '.tclk', '.gn', '.dimmer', '.spot', '.rvs', '.rib2', '.fly', '.liar', '.bad_', '.over_', '.rib{', '.m{'))) + '''
.no{font:700 11px 'DM Sans',sans-serif;width:18px;height:18px;border-radius:50%;border:1px solid #C9A15A;color:#EBCB8B;background:#140B0D;display:flex;align-items:center;justify-content:center;flex:none;box-sizing:border-box}
.pl{transform:none}.plate{font-size:13px;gap:5px;height:28px;padding:0 6px 1px 4px}.plate .sc{font-size:17px}.ics{display:flex;align-items:center}.rd{font:italic 700 13px 'Playfair Display',serif;color:#BBA98E;margin-right:8px}.tclk{font-size:14px;padding:3px 9px;margin-right:4px}.bdg{position:relative}.bdg:after{content:"";position:absolute;right:7px;top:9px;width:9px;height:9px;border-radius:50%;background:#E0604F;border:2px solid #140B0D}.ion{background:rgba(201,161,90,.2);border-radius:8px}
.cd{width:64px;height:92px;border-radius:8px}.cd .r{font-size:20px;top:6px;left:8px}.cd .s{font-size:32px}.cd.jk .r{font-size:12px}.cd.bk{border-width:3px}
.cd.sm{width:44px;height:60px}.cd.sm .r{font-size:15px}.cd.sm .s{font-size:22px}
.tc{left:195px;gap:10px}.k{font-size:11px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:#EAD6B6}.q{font:italic 700 24px/1.05 'Playfair Display',serif;color:#F6EBD6}.pot{margin-top:7px;width:max-content;padding:1px 9px 2px;border-radius:4px;background:rgba(20,11,13,.6);border:1px solid #C9A15A;font-weight:700;font-size:13px;color:#EBCB8B}
.clm.p2{transform:none}.clm.p2.you{line-height:1.35}.clm.p2.you b{display:block}.clm.p2.left{text-align:left}.clm.p2.right{text-align:right}.clm.p2 b{font-size:15px;color:#FFEDC0}.clm.p2{color:#FFF6E6}
.mid{position:absolute;left:0;right:0;top:414px;display:flex;justify-content:center;z-index:1}.mid .cd{width:50px;height:70px;margin:0 -6px}
.bub:after{display:none}.bub{transform:none}.bub u{position:absolute;bottom:-7px;margin:0 -7px;border:7px solid transparent;border-top-color:#F4EAD5;border-bottom:0}
.hand{position:absolute;left:0;right:0;bottom:108px;display:flex;justify-content:center;z-index:2}.hand .cd{margin:0 -4px}
.show{position:absolute;left:50%;bottom:134px;transform:translateX(-50%);z-index:3;height:44px;padding:0 18px;border-radius:22px;border:1px solid #C9A15A;background:#140B0D;color:#EBCB8B;font-weight:700;font-size:14px;box-shadow:0 6px 18px rgba(0,0,0,.6);white-space:nowrap}
.bar_{position:absolute;left:0;right:0;bottom:0;height:122px;box-sizing:border-box;padding:6px 14px 18px;background:#1A0E11;border-top:1px solid rgba(201,161,90,.35);z-index:3;box-shadow:0 -8px 20px rgba(0,0,0,.45)}
.row{height:36px;display:flex;align-items:center;gap:10px}.yt{font:italic 700 20px 'Playfair Display',serif;color:#EBCB8B}.gap{flex:1}.ch_{font-size:14px;font-weight:600}.ch_.two_{font-size:13px;line-height:1.25;text-align:right}.clk{font-weight:700;font-size:14px;display:inline-flex;align-items:center;gap:6px}.clk svg{width:18px;height:18px}
.eye{width:44px;height:44px;margin:-4px -6px -4px -4px;border:0;background:none;color:#EBCB8B;padding:0;display:flex;align-items:center;justify-content:center}.eye svg{width:22px;height:22px}.eyw{position:absolute;right:14px;top:6px;height:36px;display:flex;align-items:center}
.bts{display:flex;gap:10px;margin-top:4px}.b{flex:1;height:56px;border-radius:6px;font-weight:700;font-size:14px;letter-spacing:.08em;text-transform:uppercase;white-space:nowrap;padding:0;box-sizing:border-box}.b small{display:block;font-size:12px;font-weight:500;letter-spacing:0;text-transform:none;margin-top:3px}.yes{flex:1.2;background:#C9A15A;color:#1E1406;border:0}.no_{background:transparent;color:#FF9A8A;border:2px solid #E0604F}.b.wait{flex:1.2}.b.no_ small{color:#E9C9BE}
.fly{width:390px;height:700px}.liar{font-size:24px}.rib2{font-size:12.5px;letter-spacing:.07em;padding:0 13px;height:28px}.cd.rv{width:46px;height:64px}.cd.rv .r{font-size:16px}.cd.rv .s{font-size:23px}.nx{width:220px;height:5px;border-radius:3px;background:#3A2A20;overflow:hidden}.nx i{display:block;height:100%;background:#C9A15A}
.gone .room svg,.gone .pl,.gone .tc,.gone .clm{filter:saturate(.35) brightness(.6)}.gone .hand .cd{filter:brightness(.62)}.lost{position:absolute;left:0;right:0;top:56px;height:44px;background:#7A1F2B;border-bottom:1px solid #E0604F;display:flex;align-items:center;justify-content:center;gap:8px;font-size:14px;color:#FFEDE6;z-index:4}.lost svg{filter:none}
.ph>.dimmer{top:56px;z-index:4}.tie,.seating{z-index:5}.tie{position:absolute;left:24px;right:24px;top:419px;width:auto;transform:none;background:#1F1215;border:1px solid #C9A15A;outline:1px solid rgba(201,161,90,.3);outline-offset:6px;padding:38px 20px 17px;text-align:center;box-shadow:0 24px 60px rgba(0,0,0,.7)}.tie h3{margin:0 0 10px;font:italic 700 22px 'Playfair Display',serif;color:#EBCB8B}.tie p{margin:0;font-size:15px;line-height:1.5}
.seating{position:absolute;left:50%;top:400px;margin-left:-138px;transform:rotate(-2deg);width:276px;box-sizing:border-box;background:#F4EAD5;color:#1D1410;border-radius:10px;padding:15px 20px 13px;box-shadow:0 20px 50px rgba(0,0,0,.75),inset 0 0 0 5px #F4EAD5,inset 0 0 0 6px #B88F48}.seating h3{margin:0 0 7px;text-align:center;font:italic 700 22px 'Playfair Display',serif}.seating div{display:flex;align-items:center;gap:11px;height:44px;border-top:1px solid #D9C7A2;font-size:16px;font-weight:600}.seating .no{background:#1D1410}.seating small{margin-left:auto;font-weight:400;font-size:13px;color:#5E4A34}.seating p{margin:0;font-size:14px;text-align:center;border-top:1px solid #D9C7A2;padding-top:10px}
.sheet{position:absolute;left:0;right:0;bottom:0;z-index:5;background:#1F1215;border-top:1px solid #C9A15A;border-radius:18px 18px 0 0;padding:8px 0 0;box-shadow:0 -16px 40px rgba(0,0,0,.6);display:flex;flex-direction:column}.sheet:before{content:"";width:38px;height:4px;border-radius:2px;background:#6A5A48;align-self:center}.sh_{display:flex;align-items:baseline;justify-content:space-between;padding:12px 20px 8px;font-size:13px;color:#BBA98E}.sh_ b{font:italic 700 23px 'Playfair Display',serif;color:#EBCB8B}
.shc{align-items:center;padding:8px 10px 6px 20px}.shc span{margin:3px 8px 0 auto}.shc .ib{flex:none}
.sheet .ms{display:flex;flex-direction:column;gap:9px;padding:8px 20px 12px;flex:1;justify-content:flex-end}.sheet .m{font-size:15px;max-width:250px}.em{display:flex;gap:8px;padding:0 20px}.em button{flex:1;height:44px;border-radius:6px;border:1px solid rgba(201,161,90,.35);background:#17100F;font-size:20px;padding:0}.wr_{display:flex;gap:8px;padding:12px 20px 24px}.wr_ input{flex:1;min-width:0;height:48px;box-sizing:border-box;border-radius:6px;border:1px solid rgba(201,161,90,.4);background:#140B0D;color:#EFE3CC;padding:0 14px;font:16px 'DM Sans',sans-serif}.wr_ input::placeholder{color:#BBA98E}.wr_ button{height:48px;padding:0 18px;border:0;border-radius:6px;background:#C9A15A;color:#1E1406;font-weight:700;font-size:13px;letter-spacing:.08em;text-transform:uppercase}
.sr{display:flex;align-items:center;gap:12px;height:60px;padding:0 20px 0 17px;border-top:1px solid rgba(201,161,90,.15)}.sr.on{background:rgba(201,161,90,.13);box-shadow:inset 3px 0 0 #C9A15A}
'''+ '\n'.join(l for l in gs.CSS.split('\n') if l.startswith(('.sm_', '.av{', '.bar{'))) + '''
.tell{height:98px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:7px;text-align:center}.tell b{font:italic 700 22px 'Playfair Display',serif;color:#EBCB8B}.tell span{font-size:14px}
'''

def page(cap, body):
    return ('<!doctype html>\n<html>\n<head>\n<meta charset="utf-8">\n<script src="./support.js"></script>\n</head>\n<body>\n<x-dc>\n<helmet>\n'
            f'<title>{cap}</title>\n<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&amp;family=Playfair+Display:ital,wght@0,700;1,700&amp;display=swap">\n<style>\n{CSS}\n</style>\n</helmet>\n<div class="bd0"><div class="cap">{cap}</div>{body}</div>\n</x-dc>\n'
            '<script type="text/x-dc" data-dc-script data-props=\'{"$preview":{"width":470,"height":960}}\'>\nclass Component extends DCLogic {\n  renderVals() {\n    return {};\n  }\n}\n</script>\n</body>\n</html>\n')

def save(name, cap, body): open(os.path.join(ph.BASE, 'out', f'pg-{"" if LOOK_ == "jazz" else LOOK_ + "-"}{name}.dc.html'), 'w').write(page(cap, body))

MINE = bar_turn(24, play='Play 2 as Queens', on=True, right=chosen('2 chosen'))
NEXT = lambda n, head, body, n_=True: bar_says(head, body, f'<div class="nx"><i style="width:{100 - n*25}%"></i></div>', eye=n_)
DIM = '<div class="dimmer"></div>'
def dots(t): return f'<i class="dots"><u></u><u></u><u></u></i>{t}'

def sheet_head(t, x=''): return f'<div class="sh_ shc"><b>{t}</b>{x}{ph.ib("close", "Close")}</div>'
def chat_sheet():
    return (DIM + f'<div class="sheet" role="dialog" aria-label="Table talk" style="height:440px">{sheet_head("Table talk")}<div class="ms">' + gs.msgs()
            + '</div><div class="em">' + ''.join(f'<button>{e}</button>' for e in '😂👀🤥😏👍🔥') + '</div><div class="wr_"><input aria-label="Message" placeholder="Message…"><button>Send</button></div></div>')
def standings(m):
    rows = re.search(r'</div>(<div class="sr.*)<div class="tiles">', gs.side(m))[1]
    return DIM + f'<div class="sheet" role="dialog" aria-label="Turn order">{sheet_head("Turn order", f"<span>{m.goal}</span>")}{rows}<div class="sh_" style="padding:14px 20px 28px;border-top:1px solid rgba(201,161,90,.15)"><span>Round {m.round}</span><span>Bonus pot {m.pot}</span></div></div>'

BARS = {                                                                         # what stands under the table, and what lies over the screen
    '1': MINE, '2': bar_turn(28, right=gs.EYE), '3': bar_says('Ada\'s turn', dots('Ada can call you, or play'), eye=True),
    '4': bar_turn(30, call=False, play='Play 1 as King', on=True, right=chosen('1 chosen')), '5': bar_turn(19, right='<span class="ch_">Cards hidden</span>'),
    '6': bar_says('Ada\'s turn', dots('You get cards in the next round')), '7': MINE, '8': bar_says('Tiebreak', 'Sanne and Max play on'),
    '9': bar_says('Max is offline', 'A card is played for Max in 12 s.<br>The seat is held for another 1:42.', eye=True), '10': bar_turn(0, off=True, right='<span class="ch_ two_">After 15 s offline, a random<br>card is played for you</span>' + gs.EYE),
    '11': bar_says('You call Sanne', 'Sanne claimed 2 Queens', eye=True), '12': bar_says('One is a King', 'That was a bluff', eye=True), '13': NEXT(3, '+4 for you', '1 point and the pot of 3<br>Next round in 3 s'),
    '14': NEXT(3, '−1 for you', 'A Joker counts as a Queen<br>Next round in 3 s'), '15': NEXT(3, 'Nobody called', 'Everyone gets 1 point<br>Next round in 3 s', False), '16': bar_says('New round', 'New seats, new cards'), '17': MINE, '18': MINE}
def overs(n, m):
    if n == '8': return DIM + '<div class="tie"><div class="rib">Time\'s up</div><h3>Sanne and Max are tied on 14</h3><p>They play on until one of them leads.<br>You can watch and chat.</p></div>'
    if n == '10': return f'<div class="lost">{gs.WIFI}<b>Connection lost.</b> Reconnecting…</div>'
    if n == '16': return gs.seating(m)
    return ''

if __name__ == '__main__':
    ph.setup(ph.hb, pr.sp, pr.tr, pr.jb); cam = pr.camera(); want = sys.argv[1:]
    if want and want[0] in pr.ROOMS: LOOK_ = want.pop(0)
    if LOOK_ == 'jazz' and ('cards' in want or not want):
        for k, cap in (('a', 'A · Last play in the middle'), ('b', 'B · Cards in front of each player'), ('c', 'C · Middle, earlier cards small')):
            save('cards-' + k, cap, phone(cam, gs.first(), MINE, k))
    for k, (cap, m) in gs.MOMENTS.items():
        n = k.split('-')[0]
        if want and n not in want: continue
        save(k, cap, phone(cam, m, BARS[n], over=overs(n, m)))
    if not want or '19' in want: save('19-chat', '19 · Chat open', phone(cam, gs.first(sel=()), MINE, over=chat_sheet(), on='chat'))
    if not want or '20' in want: save('20-standings', '20 · Standings open', phone(cam, gs.first(sel=(), bubble=None), MINE, over=standings(gs.first()), on='stats'))
    print('ok')
