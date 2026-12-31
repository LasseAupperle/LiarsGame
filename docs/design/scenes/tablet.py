"""The other screens on tablets: upright (820 x 1180, names 1-…) and on the side (1180 x 820, names 2-…).
The same windows as on a computer (windows.py), but made to fit, with touch wording, and with the game table for tablets behind them.
Usage: python3 tablet.py [names or first letters …]  ->  out/tb-<name>.dc.html"""
import windows as wi
from windows import *  # noqa
import ast

ROOMS = ast.literal_eval(re.search(r'^ROOMS = (\[.*?\)\])', open(os.path.join(ph.BASE, 'picker.py')).read(), re.M | re.S)[1])        # the names of the four rooms
S.clear(); DESK.clear()                                                          # this file has its own list of screens
UP, SI = dict(w=820, h=1180), dict(w=1180, h=820)
BASEC = '''.how p{text-wrap:balance}.talk .cth svg{width:22px!important;height:22px!important}.it{min-height:46px}.lb0 .sg button,.sg button{height:44px}.lb0 .codr .lin{height:46px}.lb0 .ct{height:auto}.b.lin,.b.big{min-height:50px}
.board .pg .tl .g small{color:#C3B093}.rooms{display:grid;grid-template-columns:1fr 1fr;gap:16px}.rooms button{padding:0;border:1.5px solid rgba(201,161,90,.35);border-radius:8px;overflow:hidden;background:#1C1013;color:#EFE3CC;text-align:left;font:600 16px 'DM Sans',sans-serif;position:relative}
.rooms img{display:block;width:100%;height:auto}.rooms span{display:block;padding:10px 14px 12px}.rooms small{display:block;font-weight:400;font-size:13px;color:#C3B093;margin-top:2px;line-height:1.35}.rooms .on{border-color:#EBCB8B;box-shadow:0 0 0 1px #EBCB8B}.rooms .on:after{content:"Chosen";position:absolute;right:10px;top:10px;background:#C9A15A;color:#1E1406;font-size:12px;font-weight:700;border-radius:5px;padding:4px 9px}
'''
UPC = BASEC + PORT + '''.st0 .fr3{flex-direction:column;gap:46px}.st0 .lft{width:560px}.box{width:480px;padding:30px 32px 20px}
.lb0{grid-template-columns:minmax(0,1fr);grid-template-rows:minmax(0,1fr) 316px}.lb0 .ct{border-left:0;border-top:1px solid rgba(201,161,90,.35);padding:0 14px}.lb0 .wn{width:760px;grid-template-columns:minmax(0,1fr) 322px;gap:26px;padding:28px 28px 28px}.lb0 .rt{padding-left:26px}
.talk{position:absolute;left:0;right:0;bottom:0;height:560px;z-index:7;background:#1A0E11;border-top:1px solid #C9A15A;display:flex;flex-direction:column;box-shadow:0 -18px 50px rgba(0,0,0,.6);padding:0 14px 6px}.talk .m{max-width:420px}.talk .ms{padding:12px 16px}
.dk>.tie,.dk>.sheet_{top:560px}'''
SIC = BASEC + '.lb0 .wn{width:846px;grid-template-columns:minmax(0,1fr) 322px;gap:26px;padding:24px 26px 26px}.lb0 .rt{padding-left:26px}.act.l{left:22px}.act.r{right:22px}.act{top:619px}'

def up(m=None, over='', on=None):
    """The game on an upright tablet: standings on top, the table, the hand, and the newest message with the message box at the bottom."""
    m = m or YOURS(); a, b = split(m); s = gs.side(m); rows = re.search(r'</div>(<div class="sr.*)<div class="tiles">', s)[1]
    if m.over: b = b.replace(m.over, '')
    menu = ph.ib('more', 'Menu'); chat = ph.ib('chat', 'Chat')
    top = gs.TOP('', m.clock).replace(menu, f'<span class="rp">Round <b>{m.round}</b></span><span class="rp">Pot <b>{gs.pot(m)}</b></span>{chat}{menu}')
    if on: top = top.replace(f'aria-label="{on}">', f'aria-label="{on}" style="background:rgba(201,161,90,.2);border-radius:8px">', 1)
    return (top + f'<div class="gr">{rows}</div><div style="position:absolute;top:176px;left:0;width:820px;height:888px;overflow:hidden" class="stage_ st2 {m.cls}">{fit(a, 820, 888, 1.2, -178, 0)}{b}</div>'
            f'<div class="ctb">{gs.msg("Sanne", "no way you have 2 👀")}<div class="wr" style="border:0;flex:1;padding:0">{gs.box()[16:-6]}</div></div>') + m.over + over
def side(m=None, over='', on=None):
    m = m or YOURS(); a, b = split(m); top = gs.TOP('', m.clock)
    if on: top = top.replace(f'aria-label="{on}">', f'aria-label="{on}" style="background:rgba(201,161,90,.2);border-radius:8px">', 1)
    return top + gs.side(m, gs.CHAT) + f'<div class="stage_ {m.cls}" style="left:300px;width:880px;height:760px">{fit(a, 880, 760, 1.027, -63, 0)}{b}</div>' + over

CALM = lambda: gs.first(sel=(), bubble=None, left=gs.yours(28), right=gs.CHOOSE)
TOUCH = lambda x: x.replace('As on phone', 'As on this tablet').replace('Click', 'Tap')
SETS = (DISPLAY[:DISPLAY.index(sgs('Table', 'Compact leaves more room for the cards.', ('Whole table', 'Compact'), 0))], SOUND, TOUCH(ACCESS))      # no "whole table or compact": on a tablet both fit
def settings(k, w):
    n = ('Display', 'Sound', 'Accessibility')
    return win('<div class="tabs0"><h1>Settings</h1>' + ''.join(f'<button class="{"on" if i == k else ""}" aria-pressed="{"true" if i == k else "false"}">{t}</button>' for i, t in enumerate(n))
               + f'</div><div class="pg"><div class="pgh"><h2 style="font-size:24px">{n[k]}</h2>{ib("close", "Close")}</div>{SETS[k]}<div class="fill"></div><p class="mu sm2">Remembered on this device.</p></div>', w, '', 'tabw')
MENU = lambda: f'<div class="pop2" role="menu" aria-label="Menu" style="width:350px;padding:14px 16px 8px">{table_menu()}</div>'
PIC = lambda k: 'data:image/jpeg;base64,' + base64.b64encode(open(os.path.join(SRC, f'pick-{k}.jpg'), 'rb').read()).decode()
def rooms(w):
    cards = ''.join(f'<button class="{"on" if d else ""}" aria-pressed="{"true" if d else "false"}"><img src="{PIC(k)}" alt=""><span>{n}<small>{t}</small></span></button>' for k, n, t, d in ROOMS)
    return win(f'{title("Your room")}<p class="mu" style="margin:-8px 0 16px">Only you see it. Everyone picks their own. The game goes on.</p><div class="rooms">{cards}</div><div style="display:grid;grid-template-columns:1fr 170px;gap:24px;align-items:end;margin-top:20px"><div><b style="display:block;margin-bottom:7px">Background motion</b>{seg(("Off", "Lights", "Calm", "Lively"), 2)}</div>{btn("big", "Done")}</div>', w, 'padding:28px 32px 28px')
def looksw(w, fw, f):
    return win(f'{title("Your look")}<div style="display:grid;grid-template-columns:{fw}px 1fr;gap:26px"><div style="display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;background:radial-gradient(118px 170px at 50% 42%,rgba(212,169,62,.17),transparent)">{fig("You", f)}<h2 style="margin-top:12px">Lasse</h2><p>Gold fedora</p><p class="mu sm2" style="margin-top:10px;text-wrap:balance">Everyone at the table sees it. Remembered for your next game.</p></div><div>{looks()}{two(btn("lin", "Surprise me"), btn("big", "Done"))}</div></div>', w)
def rules(w): return win(f'{title("How to play")}<div class="how" style="display:grid;grid-template-columns:1fr 1.150fr;gap:0 34px"><div>{rule(RULES[:3])}</div><div>{rule(RULES[3:])}</div></div>', w, 'padding-bottom:16px')
def ask(t, x, f='', y=640, x0=190, w=440): return DM + dialog(t, x, f'left:{x0}px;right:auto;width:{w}px;top:{y}px', f)
def start(size=62): return f'<div class="st0"><div class="fr3"><div class="lft">{LOGO}<h1 class="nm" style="font-size:{size}px">Liars Game</h1>{ORN}<p style="font-size:18px">A game of bluffing and deception</p></div><div class="box">{BACKIN}{STARTB}{LNK}</div></div></div>'
def newt(w): return dwin(f'<h1 style="font-size:30px;margin-bottom:18px">New table</h1><div style="display:grid;grid-template-columns:1fr 1fr;gap:18px">{fld("Your name", "<div class=inp2 style=height:62px>Lasse</div>")}{fld("Your look", LOOKT())}</div>{fld("Game", f"<div class=ops role=radiogroup style=grid-template-columns:repeat(3,1fr)>{MODES}</div>")}{MINS}{LATER}{two(btn("lin", "Back"), btn("big", "Open the table"))}', w)
def joint(): return dwin(f'<h1 style="font-size:30px;margin-bottom:20px">Join a table</h1>{JOIN()}<div style="height:20px"></div>{two(btn("lin", "Browse open tables"), btn("big", "Take a seat"))}', 500)
def browse(w): return dwin(f'<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:8px"><h1 style="font-size:30px">Open tables</h1><button class="sm3 l" style="display:flex;align-items:center;gap:9px">{I["reload"].replace("<svg ", "<svg style=width:18px;height:18px ")}Look again</button></div><div class="tb d hd0"><small>Table code</small><small>Game</small><small>Players</small><span></span></div>{tables(True)}<div style="height:18px"></div>{NOLIKE}<div style="height:14px"></div>{two(btn("lin", "Join with a code"), btn("big", "Start a table"))}', w)
def rec(w, c): return dwin(f'{rechead("On this device since 14 November", ib("close", "Close"))}{record(w=c)}{KEEP}<button class="txt" style="width:auto;align-self:flex-start;padding:0;color:#FF9A8A;margin-bottom:-14px">Erase my record</button>', w)
OFF = '<p>The seat is held for another 1:42. Only you, the host, see this question.</p>' + two(btn('lin', 'Wait'), btn('big', 'Bot plays'))
WONC = [(3, 9, '#EBCB8B', 24), (9, 5, '#C8414B', -30), (20, 6.5, '#F4EAD5', 60), (34, 4, '#C9A15A', 20), (50, 7, '#C8414B', -44), (66, 4, '#EBCB8B', -18), (80, 7, '#F4EAD5', 48), (91, 4, '#C9A15A', 12), (96, 11, '#C8414B', 40)]
won = lambda: resultd('Lasse', '<b>20 points</b> · you won!', WON, WNIGHT, [('Sanne', 'gg!'), ('Max', 'rematch?')], conf(WONC))

def U_(n, cap, fn, x=''): D('1-' + n, cap + ' · tablet upright', fn, extra=UPC + x, **UP)
def S_(n, cap, fn, x=''): D('2-' + n, cap + ' · tablet on its side', fn, extra=SIC + x, **SI)
WNRES = '.lb0 .wn.res{width:752px!important}'
U_('a1-start', 'Start screen', lambda: start(68))
U_('a2-new', 'New table', lambda: newt(748), '.op{height:74px}')
U_('a3-join', 'Join with a code, name already taken', joint)
U_('a4-browse', 'Open tables', lambda: browse(720))
U_('a5-invited', 'Opening the invite link', lambda: joind().replace('width:860px', 'width:748px').replace('gap:36px', 'gap:30px'))
U_('b1-lobby', 'Lobby, host', lobbyd)
U_('b2-guest', 'Lobby, guest', lambda: lobbyd(False))
U_('b3-look', 'Your look', lambda: lobbyd() + looksw(760, 200, 180), '.wn .wdr svg{width:46px;height:46px}')
U_('b4-invite', 'Invite', lambda: lobbyd() + win(title('Invite to the table') + INVITE.replace('margin-bottom:12px', 'margin:-8px 0 14px'), 480, 'padding-bottom:22px'))
U_('c1-reveal', 'Caught bluffing', lambda: up(M('13')))
U_('c2-waiting', 'Another player\'s turn', lambda: up(M('3')))
U_('c3-seats', 'New round, new seats', lambda: up(M('16')))
U_('c4-menu', 'Menu in the game, host', lambda: up(M('9'), MENU(), 'Menu'))
U_('c5-chat', 'Table talk opened', lambda: up(None, DM + f'<div class="talk" role="dialog" aria-label="Table talk">{gs.head(ib("close", "Close"))}<div class="ms">{gs.msgs([("Max", "hi all 👋"), ("Sanne", "ready when you are"), ("Ada", "good luck, everyone"), *gs.TALK])}</div>{gs.box()}</div>', 'Chat'))
U_('c6-offline', 'A player is offline, host', lambda: up(M('9'), ask('Max is offline', OFF, fig('Max'))))
U_('d1-rooms', 'Your room', lambda: up(CALM(), rooms(740)))
U_('d2-display', 'Settings: display', lambda: up(CALM(), settings(0, 760)))
U_('d3-sound', 'Settings: sound', lambda: up(CALM(), settings(1, 760)))
U_('d4-access', 'Settings: accessibility', lambda: up(CALM(), settings(2, 760)), '.tabw .pg{padding-top:14px;padding-bottom:14px}')
U_('d5-rules', 'How to play', lambda: up(CALM(), rules(760)))
U_('e1-won', 'Result: you won', won, WNRES)
U_('e2-result', 'Result: someone else won', RES2, WNRES)
U_('e3-stats', 'Game stats', lambda: RES2() + win(title('Game stats') + STATD(), 748), WNRES)
U_('e4-record', 'Your record', lambda: rec(720, 2))
U_('e5-message', 'The game ended while you were away', lambda: dmsg(AWAY))
S_('a1-start', 'Start screen', start)
S_('b1-lobby', 'Lobby, host', lobbyd)
S_('b2-guest', 'Lobby, guest', lambda: lobbyd(False))
S_('b3-look', 'Your look', lambda: lobbyd() + looksw(860, 240, 210))
S_('c1-reveal', 'Caught bluffing', lambda: side(M('13')))
S_('c2-menu', 'Menu in the game, host', lambda: side(M('9'), MENU(), 'Menu'))
S_('d1-rooms', 'Your room', lambda: side(CALM(), rooms(700)))
S_('d2-display', 'Settings: display', lambda: side(CALM(), settings(0, 860)))
S_('d3-access', 'Settings: accessibility', lambda: side(CALM(), settings(2, 860)), '.tabw .pg{padding-top:14px;padding-bottom:14px}')
S_('e1-won', 'Result: you won', won)
S_('e2-record', 'Your record', lambda: rec(900, 4))

if __name__ == '__main__': mi.main('tb')
