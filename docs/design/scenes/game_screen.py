"""The complete desktop game screen, drawn in a room of final_page.py: seats in turn order, cards in hand, play zones, buttons, scores, chat.
Usage: python3 game_screen.py [speakeasy|train|herringbone] [chat 1 2 …]  (no room: the jazz club; the others write out/gs-<room>-<moment>.dc.html)  ->  out/gs-chat-{a,b,c,d}.dc.html (four places for the chat; A was chosen) and out/gs-<moment>.dc.html"""
import os, re, importlib, html as H_
import final_page as fp
import phone as ph                                                               # icons and the crown
import scene as sc
from scene import *  # noqa

LOOKS = {'Max': ('#4A78E0', 'bowler'), 'Sanne': ('#C8414B', 'cloche'), 'You': ('#D4A93E', 'fedora'), 'Ada': ('#2E9C93', 'top')}
TALK = [('Ada', 'Told you so'), ('Max', 'lucky bot 😄'), ('Sanne', '2 real Queens 👀')]      # Sanne has just played; a bot only speaks after a Liar call it was part of
PLAYED = [*TALK[1:], ('You', 'all Queens, promise'), ('Sanne', 'no way you have 2 👀')]   # you have played too
CAUGHT = [*TALK[1:], ('Max', 'busted 😂'), ('Sanne', 'ok, you got me')]
NAMEC = {'Max': '#8FB0FF', 'Sanne': '#FF8F92', 'Ada': '#6CCFC6', 'You': '#1E1406'}       # chat names: light enough on the dark bubble
SUIT = {'Queen': ('Q', '♥', 'red'), 'King': ('K', '♠', '')}
HAND = [('Q', '♥', 'red'), ('K', '♠', ''), ('A', '♦', 'red'), ('JKR', '★', 'jk'), ('Q', '♣', '')]

class Moment:
    """One moment of play. order: (name, score, cards left, cards played this round), first player first; out: players who only watch."""
    def __init__(self, order, turn, last=None, table='Queen', pot=3, round_='IV', hand=HAND, sel=(), hidden=False, goal='first to 20', clock='', out=(), offline=None, bubble=None, left='', right='', over='', cls='', reveal=None, verdict='', gain=None, slump=(), spot=(), called=False, newpot=None, talk=None):
        self.order, self.turn, self.last, self.table, self.pot, self.round, self.hand, self.sel, self.hidden = order, turn, last, table, pot, round_, hand, sel, hidden
        self.goal, self.clock, self.out, self.offline, self.bubble, self.left, self.right, self.over, self.cls = goal, clock, list(out), offline, bubble, left, right, over, cls
        self.reveal, self.verdict, self.gain, self.slump, self.spot, self.called, self.newpot = reveal, verdict, gain or {}, slump, spot, called, newpot
        self.talk = talk or TALK                                               # what was said at the table up to this moment
        names = [o[0] for o in order]
        if 'You' in names: k = names.index('You'); ring = names[k + 1:] + names[:k]           # the next player sits on your left
        else: ring = names
        ring += [o[0] for o in out if o[0] != 'You']
        self.seat = dict(zip(ring, {1: ('far',), 2: ('left', 'right'), 3: ('left', 'far', 'right')}[len(ring)])); self.seat['You'] = 'you'
        self.bots = ('Ada',); self.top = max(o[1] for o in [*order, *out]); self.leads = [o[0] for o in [*order, *out] if o[1] == self.top]
    def pct(self, score): return min(100, score * 5 if '20' in self.goal else round(100 * score / max(1, self.top)))

CARD = [.2, .29, .6, .33]                                                        # width, height, step between more than three cards, half the width of a zone
def flat_card(cam, rid, x, z, ang):
    """A card lying on the felt, in the table's perspective."""
    w, h = CARD[:2]
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang)); y = TY + .004
    q = lambda k, dy=0: [cam.pt(x + (a*w/2*k)*ca - (b*(h/2 - w/2*(1 - k)))*sa, y + dy, z + (a*w/2*k)*sa + (b*(h/2 - w/2*(1 - k)))*ca) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
    s = f'<polygon points="{P([(a + 1, b + 3) for a, b in q(1)])}" fill="#000" opacity=".4"/><polygon points="{P(q(1))}" fill="#F4EAD5" stroke="#F4EAD5" stroke-width="2" stroke-linejoin="round"/>'
    s += f'<polygon points="{P(q(.82))}" fill="#6A1F2C"/>'
    at = lambda a, b: cam.pt(x + a*w*ca - b*h*sa, y, z + a*w*sa + b*h*ca)
    for r in (.33, .2): s += f'<polygon points="{P([at(0, r), at(r, 0), at(0, -r), at(-r, 0)])}" fill="none" stroke="#D9A95C" stroke-width=".9"/>'
    return s

ZONE = {'left': (-1.2, .15), 'far': (0, .225), 'right': (1.2, .15), 'you': (-1.17, -.4)}
def zones(cam, rid, m):
    """Each player's cards of this round in front of them; the last play, the one that can be called, stands out."""
    s = ''
    for name, _, _, n in m.order:
        x, z = ZONE[m.seat[name]]; last = name == m.last; step = CARD[0]*(1 if n < 4 else CARD[2])
        if last and m.reveal: continue                                       # the turned cards are drawn on top
        if last:
            d = .18 if m.seat[name] == 'you' or m.seat[name] == 'far' and CARD[0] == .2 else .21         # little room between the name plate and the table card, and before the wooden rim
            c = [cam.pt(x + u, TY + .003, z + v) for u, v in ((-CARD[3], d), (CARD[3], d), (CARD[3], -d), (-CARD[3], -d))]
            s += f'<polygon points="{P(c)}" fill="#EBCB8B" fill-opacity=".1" stroke="#EBCB8B" stroke-opacity=".9" stroke-width="1.6" stroke-linejoin="round"/>'
        cards = ''.join(flat_card(cam, rid, x + (i - (n - 1)/2)*step, z, (i - (n - 1)/2)*(-10 if n < 4 else -6) + (6 if n == 1 else 0)) for i in range(n))
        s += cards if last else f'<g opacity=".55">{cards}</g>'
    return s

def seat_players(m):
    """Tell the figure library who sits where, with which cards."""
    sc.LOOK.update({seat: LOOKS[n] for n, seat in m.seat.items()})
    sc.HELD.clear(); sc.HELD.update({m.seat[n]: c for n, _, c, _ in m.order if n != 'You'})
    sc.SEATED[:] = [k for k in ('left', 'far', 'right') if k in m.seat.values()]; sc.SLUMP.clear(); sc.SLUMP.update(m.seat[n] for n in m.slump)
    sc.OFFLINE.clear(); sc.OFFLINE.update({m.seat[m.offline]} if m.offline else set())

def soft(s, rid):
    """The lamps' light without hard edges: with an empty seat behind the table they would leave a dark wedge between them."""
    f = f'<filter id="{rid}softcone" x="-40%" y="-10%" width="180%" height="120%"><feGaussianBlur stdDeviation="16 5"/></filter>'
    s, n = re.subn(rf'fill="url\(#{rid}cone\)" opacity="(0?\.5)"', rf'fill="url(#{rid}cone)" opacity="\1" filter="url(#{rid}softcone)"', s); assert n == 2, n
    return s.replace('<defs>', '<defs>' + f, 1)

def scene_svg(cam, m, look='jazz', live=False):
    """(page head, drawing). live: for the moving rooms, with the marks of lay() and the musicians' shadows on layers of their own."""
    seat_players(m); un = (lambda q: q) if live else unlay
    if look != 'jazz':
        rid = 'f' + look[0]; s = un(importlib.import_module(look).scene(cam, rid)); x, y = cam.pt(0, TY, 0)
        glow = f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="330" ry="150" fill="url(#{rid}tablelamp)"/>'; assert s.count(glow) == 1
        return HEAD_FILE[:HEAD_FILE.index('<body>')], soft(s.replace(glow, zones(cam, rid, m) + glow), rid)
    html = un(fp.jazz(os.path.join(fp.BASE, 'source', 'fd-jazz-r9.dc.html'), live=live))
    a = html.index('<svg class="scene"'); s = html[a:html.index('url(#r9vig)"/></svg>', a) + len('url(#r9vig)"/></svg>')]
    glow = f'<ellipse cx="{cam.pt(0, TY, 0)[0]:.0f}" cy="{cam.pt(0, TY, 0)[1]:.0f}" rx="330" ry="150" fill="url(#r9tablelamp)"/>'; assert s.count(glow) == 1
    return html[:html.index('<body>')], soft(s.replace(glow, zones(cam, 'r9', m) + glow), 'r9')

def plate(m, name, x, y):
    k = next((i for i, o in enumerate(m.order) if o[0] == name), None); o = m.order[k] if k is not None else next(o for o in m.out if o[0] == name)
    on = name == m.turn; off = name == m.offline
    no = f'<b class="no">{k + 1}</b>' if k is not None else ''
    tail = f'<span class="cnt" aria-label="{o[2]} cards left">{o[2]}</span>' if name != 'You' and k is not None else ''
    if m.gain: tail = gained(m, name)
    if k is None: tail = f'<span class="nt">{o[3]}</span>'
    if off: no += '<svg class="wf" viewBox="0 0 20 16" aria-hidden="true"><path d="M3 6a10 10 0 0 1 14 0M6 9.4a5.6 5.6 0 0 1 8 0M10 13h.01M3 1l14 14" fill="none" stroke="#FF9A8A" stroke-width="1.9" stroke-linecap="round"/></svg>'
    lit = '' if not m.spot else ' lt_' if name in m.spot else ' dk_'                 # in a Liar call a plate is lit or dark as a whole
    return (f'<div class="pl{" you_" if name == "You" else ""}{lit}" style="left:{x:.0f}px;top:{y:.0f}px"><span class="plate{" me" if on else ""}{" yo" if name == "You" else ""}{" dim" if k is None else ""}">{no}{BOT if name in m.bots and not off else ""}{ph.CROWN if name in m.leads else ""}<span class="n">{name}</span><span class="sc">{o[1]}</span>{tail}'
            f'<i style="width:{m.pct(o[1])}%"></i></span></div>')

def gained(m, name):
    g = m.gain.get(name); return '' if g is None else f'<span class="gn {"up" if g > 0 else "dn"}">{"+" if g > 0 else "−"}{abs(g)}</span>'

def avatar(look):
    c, h = look
    return (f'<svg class="fig" width="38" height="38" viewBox="0 8 120 116" aria-hidden="true"><path d="M10 124 C10 94 30 80 60 80 C90 80 110 94 110 124" fill="#0B0607" stroke="{c}" stroke-width="4"/>{sc.neck_flat(c, 4)}'
            f'<ellipse cx="60" cy="50" rx="19" ry="22" fill="#0B0607" stroke="{c}" stroke-width="4"/>{hat(h, c)}</svg>')

BOT = '<svg class="bt" viewBox="0 0 24 24" role="img" aria-label="bot"><path d="M4.500 8.500h15v10.500h-15zM12 8.500V4.500M9 13.500h.01M15 13.500h.01" fill="none" stroke="currentColor" stroke-width="2.600" stroke-linecap="round" stroke-linejoin="round"/></svg>'
def who(name, bot=False, off=False, size=None):
    """A player in any list: the hat figure, with a label when a bot plays or the player is offline."""
    tag = '<b class="bad">offline</b>' if off else '<b>bot</b>' if bot else ''
    return f'<span class="av"{f' style="--f:{size}px"' if size else ""}>{avatar(LOOKS[name])}{tag}</span>'

def pot(m): return m.pot if m.newpot is None else f'{m.pot} → {m.newpot}'

def side(m, chat=''):
    rows = ''
    for i, (name, score, cards, _) in enumerate([*m.order, *m.out]):
        on = name == m.turn; playing = i < len(m.order)
        sub = f'{cards} card{"" if cards == 1 else "s"}' if playing else _
        if m.gain: sub = gained(m, name)
        if name == m.offline: sub = '<span class="bad">1:42</span>'
        rows += (f'<div class="sr{" on" if on else ""}{"" if playing else " dim"}"><b class="no{"" if playing else " non"}">{i + 1 if playing else "–"}</b>{who(name, name in m.bots, name == m.offline)}<div class="sm_"><div class="sn{" yo" if name == "You" else ""}">{name}{ph.CROWN if name in m.leads else ""}{"<em>Turn</em>" if on else ""}<small>{sub}</small></div>'
                 f'<div class="bar"><i style="width:{m.pct(score)}%"></i></div></div><span class="pts_">{score}</span></div>')
    return (f'<div class="side_"><div class="sh"><span class="ti">Turn order</span><span class="muted">{m.goal}</span></div>{rows}'
            f'<div class="tiles"><div><small>Round</small><b>{m.round}</b></div><div><small>Bonus pot</small><b>{pot(m)}</b></div></div>{chat}</div>')

def msg(w, t, bot=False):
    """One chat message, with the sender's figure beside it (your own stands on the right, without a figure)."""
    m = f'<div class="m{" mine" if w == "You" else ""}"><b style="color:{NAMEC[w]}">{w}</b>{t}</div>'
    return m if w == 'You' else f'<div class="mr">{who(w, bot, size=36)}{m}</div>'
BOTS = {'Ada'}
def msgs(talk=TALK): return ''.join(msg(w, t, w in BOTS) for w, t in talk)
def box(n=''): return f'<div class="wr"><input aria-label="Message" placeholder="Message…"><button class="go">Send</button></div>'

def hand(m):
    o = ''; n = len(m.hand)
    for i, (r, su, c) in enumerate(m.hand):
        k = i - (n - 1) / 2; sel = i in m.sel
        face = f'<span class="r">{r}</span><span class="s">{su}</span>'
        o += f'<div class="cd {"bk" if m.hidden else c}{" sel" if sel else ""}" style="transform:translateY({k*k*3 - (20 if sel else 0):.0f}px) rotate({k*5:.1f}deg)">{"" if m.hidden else face}</div>'
    return f'<div class="hand">{o}</div>' + ('<button class="show">Show my cards</button>' if m.hidden and m.turn else '')

EYE = '<button class="eye" aria-label="Hide my cards"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12Z" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="12" cy="12" r="3" fill="none" stroke="currentColor" stroke-width="1.8"/></svg></button>'
def clock_ring(sec, of=30):
    return f'<span class="clk"><svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="8" fill="none" stroke="#5A4630" stroke-width="3"/><circle cx="10" cy="10" r="8" fill="none" stroke="#EBCB8B" stroke-width="3" stroke-dasharray="{50.27*sec/of:.0f} 60" transform="rotate(-90 10 10)"/></svg>{sec} s</span>'
def yours(sec=24, call='<button class="b no_">Call Liar</button>', note='Right <b>+4</b> · Wrong <b>−1</b>'):
    return f'<div class="ah">Your turn {clock_ring(sec) if sec else ""}</div>{call}<div class="as">{note}</div>'
def play(head, label, note, on=True, eye=True):
    return f'<div class="ah2">{head}{EYE if eye else ""}</div><button class="b {"yes" if on else "wait"}"{"" if on else " disabled"}>{label}</button><div class="as">{note}</div>'
def wait(head, body, dots=False):
    """Not your turn: your cards can still be hidden, with the button in the same place as in your turn."""
    return f'<div class="ah2">Your cards{EYE}</div>' + says(head, body, dots).replace('class="say"', 'class="say lo"')
def says(head, body, dots=False):
    return f'<div class="say"><b>{head}</b><span>{"<i class=dots><u></u><u></u><u></u></i>" if dots else ""}{body}</span></div>'

def room(cam, svg, m):
    z = .9 - .085; o = ''
    if m.turn and m.turn != 'You':                                              # the lamp falls on whoever has the turn
        X, Y, Z = SEATS_BEHIND[m.seat[m.turn]]; x, y = cam.pt(X, Y, Z); o += f'<div class="lit" style="left:{x:.0f}px;top:{y - 40:.0f}px"></div>'
    for name in [*[p[0] for p in m.order], *[p[0] for p in m.out]]:
        if name == 'You': x, y = 556, cam.pt(0, TY + .045, -z + .02)[1]                    # from its left edge, so a longer plate stays clear of the hat
        else: X, Y, Z = SEATS_BEHIND[m.seat[name]]; x, y = cam.pt(X, TY + .045, z); y += 24; x = cam.pt(X, Y, Z)[0]
        o += plate(m, name, x, y)
    x, y = cam.pt(0, TY, -.2); r, su, red = SUIT[m.table]
    o += (f'<div class="tc{" dk_" if m.spot else ""}" style="left:{x - 34:.0f}px;top:{y + 9:.0f}px"><div class="cd sm {red}"><span class="r">{r}</span><span class="s">{su}</span></div><div><span class="k">Table card</span><span class="q">{m.table}s</span><span class="pot">Pot {pot(m)}</span></div></div>')
    if m.last and not m.reveal:
        n = next(p[3] for p in m.order if p[0] == m.last); seat = m.seat[m.last]; X, Z = ZONE[seat]; beside = seat == 'far'                                       # no room below the cards of the middle seat
        x, y = cam.pt(X + .36, TY, Z) if beside else cam.pt(X, TY, Z + (.18 if seat == 'you' else -.21))
        if seat == 'you': y -= 26
        o += f'<div class="clm{" asd" if beside else ""}{" lt_" if m.spot else ""}" style="left:{x + 6*beside:.0f}px;top:{y + (2 if beside else 13):.0f}px"><span>{m.last} claim{"" if m.last == "You" else "s"}</span> <b>{n} {m.table}{"" if n == 1 else "s"}</b></div>'
    if m.spot:                                                                  # the lamps light only these players
        holes = []
        for n in m.spot:
            X, Y, Z = SEATS_BEHIND.get(m.seat[n], (0, 0, 0)); x, y = (490, 560) if n == 'You' else (cam.pt(X, Y, Z)[0], 350)
            holes.append(f'radial-gradient(ellipse {150 if n == "You" else 165}px {130 if n == "You" else 185}px at {x:.0f}px {y:.0f}px,transparent 45%,#000 100%)')
        o += f'<div class="spot" style="-webkit-mask:{",".join(holes)};-webkit-mask-composite:source-in;mask:{",".join(holes)};mask-composite:intersect"></div>'
    if m.reveal:
        x, y = cam.pt(*[(X, TY, Z) for X, Z in [ZONE[m.seat[m.last]]]][0]); n = len(m.reveal); cards = ''
        for i, (r_, su, c, good) in enumerate(m.reveal):
            mark = f'<i class="{"ok" if good else "ko"}"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="{"M3.5 8.5 6.6 11.5 12.5 5" if good else "M4.5 4.5l7 7M11.5 4.5l-7 7"}" fill="none" stroke="#140B0D" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg></i>'
            cards += f'<div class="cd rv {c}" style="transform:rotate({(i - (n - 1)/2)*8:.0f}deg)"><span class="r">{r_}</span><span class="s">{su}</span>{mark}</div>'
        o += f'<div class="rvs" style="left:{x:.0f}px;top:382px">{cards}</div>'
        if m.verdict: o += f'<div class="rib2 {"bad_" if m.gain[m.last] < 0 else "good_"}" style="left:{x + 12:.0f}px;top:485px">{m.verdict}</div>'
    if m.called:
        o += '<svg class="fly" viewBox="0 0 980 740" aria-hidden="true"><path d="M532 503 Q580 487 634 489" fill="none" stroke="#FF8A78" stroke-width="3" stroke-dasharray="6 6" stroke-linecap="round"/></svg><div class="liar" style="left:684px;top:488px">Liar!</div>'
    if m.bubble: x, y = cam.pt(SEATS_BEHIND[m.seat[m.bubble[0]]][0], TY, 1.3); o += f'<div class="bub" style="left:{x + 6:.0f}px;top:222px">{m.bubble[1]}</div>'
    return f'<div class="stage_ {m.cls}" style="left:300px">{svg}{o}{hand(m)}<div class="act l">{m.left}</div><div class="act r">{m.right}</div>{m.over}</div>'

TOP = lambda chat='', clock='': (f'<div class="top"><div style="display:flex;align-items:center;gap:22px"><span class="h" style="font-size:24px;font-weight:700;font-style:italic;color:#EBCB8B">Liars Game</span><span class="muted" style="font-size:12px;letter-spacing:.14em">TABLE <b class="h" style="color:#EBCB8B;letter-spacing:.16em;font-size:16px">K7Q2X</b></span>{f"<span class=tclk>{clock}</span>" if clock else ""}</div>'
                    f'<div style="display:flex">{chat}{ph.ib("more", "Menu")}</div></div>')

CSS = '''
.stage_{position:absolute;top:60px;width:980px;height:740px;overflow:hidden}.stage_:after{content:"";position:absolute;left:0;right:0;bottom:0;height:150px;background:linear-gradient(transparent,rgba(12,6,7,.82) 62%);pointer-events:none}
.side_{position:absolute;left:0;top:60px;bottom:0;width:300px;box-sizing:border-box;background:#1A0E11;border-right:1px solid rgba(201,161,90,.25);display:flex;flex-direction:column;z-index:2}
.sh{display:flex;justify-content:space-between;align-items:baseline;padding:16px 20px 8px;font-size:13px}.ti{font:italic 700 20px 'Playfair Display',serif;color:#EBCB8B}
.sr{display:flex;align-items:center;gap:10px;height:58px;padding:0 20px 0 14px;box-sizing:border-box;border-bottom:1px solid rgba(201,161,90,.15)}.sr.on{background:rgba(201,161,90,.13);box-shadow:inset 3px 0 0 #C9A15A}
.no{font:700 11px 'DM Sans',sans-serif;width:18px;height:18px;border-radius:50%;border:1px solid #C9A15A;color:#EBCB8B;background:#140B0D;display:flex;align-items:center;justify-content:center;flex:none;box-sizing:border-box}
.av{position:relative;display:inline-block;width:var(--f,38px);height:var(--f,38px);flex:none}.av>svg.fig{display:block;width:100%;height:100%;margin:0}.av.av>b{margin:0;position:absolute;left:50%;bottom:-6px;transform:translateX(-50%);font:700 10px/14px 'DM Sans',sans-serif;background:#140B0D;border:1px solid #6A5236;color:#D9CBB0;border-radius:3px;padding:0 4px}.av.av>b.bad{color:#FF9A8A;border-color:#A04438}.sn small{white-space:nowrap}.sm_{flex:1;min-width:0}.sn{display:flex;align-items:center;gap:7px;font-weight:600;font-size:15px}.sn small{font-weight:400;font-size:12px;color:#BBA98E}.sn em{font:800 10px 'DM Sans',sans-serif;letter-spacing:.12em;text-transform:uppercase;color:#1E1406;background:#C9A15A;border-radius:3px;padding:2px 6px}
.bar{height:5px;border-radius:3px;background:#3A2A20;margin-top:7px;overflow:hidden}.bar i{display:block;height:100%;background:#C9A15A;border-radius:3px}.pts_{font:700 23px 'Playfair Display',serif;width:30px;text-align:right}
.crown{width:16px;height:12px;flex:none}
.tiles{display:grid;grid-template-columns:1fr 1.32fr;gap:10px;padding:14px 20px}.tiles div{border:1px solid rgba(201,161,90,.35);border-radius:6px;padding:7px 10px;display:flex;align-items:baseline;justify-content:space-between}.tiles small{font-size:12px;color:#BBA98E}.tiles b{font:italic 700 20px 'Playfair Display',serif;white-space:nowrap}.tiles small{white-space:nowrap}
.pl{position:absolute;transform:translate(-50%,-50%);z-index:1}.pl.you_{transform:translate(0,-50%)}.pl.lt_,.pl.dk_,.clm.lt_{z-index:2}.pl.dk_{filter:brightness(.38) saturate(.8)}.tc.dk_{z-index:2;filter:brightness(.34) saturate(.8)}.deal .pl.you_{visibility:hidden}.plate{position:relative;display:flex;align-items:center;gap:7px;height:30px;box-sizing:border-box;background:rgba(20,11,13,.94);padding:0 8px 1px 5px;border-radius:5px;border:1px solid rgba(201,161,90,.5);white-space:nowrap;font-size:14px}
.plate i{position:absolute;left:0;bottom:0;height:2px;background:#C9A15A;border-radius:0 0 0 4px}.plate .n{font-weight:600}.plate .sc{font:700 18px/1 'Playfair Display',serif;color:#EBCB8B}.cnt{background:#F4EAD5;color:#1D1410;font-size:12px;font-weight:700;border-radius:3px;padding:1px 6px;line-height:16px}
.plate.me{border-color:#EBCB8B;box-shadow:0 0 0 2px rgba(235,203,139,.35),0 0 22px rgba(235,203,139,.45)}.plate.yo .n,.sn.yo{color:#EBCB8B}.bt{width:16px;height:16px;flex:none;color:#D9CBB0;margin:0 -2px}
.cd{width:78px;height:112px;border-radius:9px;background:#F4EAD5;color:#1D1410;box-shadow:0 6px 16px rgba(0,0,0,.6);position:relative;flex:none;font-family:'Playfair Display',serif;box-sizing:border-box}.cd .r{position:absolute;top:7px;left:9px;font-weight:700;font-size:23px;line-height:1}.cd .s{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:38px}
.cd.sm{width:46px;height:62px;border-radius:6px}.sm .r{font-size:16px;top:5px;left:6px}.sm .s{font-size:23px;padding-top:8px}.cd.red{color:#9E2A2B}.jk{background:#F7E7C2}.cd.jk .r{font:700 13px 'DM Sans',sans-serif;letter-spacing:.06em;padding-top:2px}.sel{outline:3px solid #EBCB8B;outline-offset:2px}
.hand{position:absolute;left:0;right:0;bottom:22px;display:flex;justify-content:center;z-index:2}.hand .cd{margin:0 -5px}
.act{position:absolute;top:599px;width:214px;text-align:center;z-index:2}.act.l{left:66px}.act.r{right:66px}.b{width:100%;height:54px;border-radius:6px;font:700 14px 'DM Sans',sans-serif;letter-spacing:.1em;text-transform:uppercase;white-space:nowrap;padding:0 6px}.yes{background:#C9A15A;color:#1E1406;border:0}.no_{background:rgba(20,11,13,.88);color:#FF9A8A;border:2px solid #E0604F}
.ah{font:italic 700 25px 'Playfair Display',serif;color:#EBCB8B;height:36px;display:flex;align-items:center;justify-content:center;gap:12px;white-space:nowrap;text-shadow:0 1px 6px #000}.clk{font:700 14px 'DM Sans',sans-serif;color:#EFE3CC;display:inline-flex;align-items:center;gap:6px}.clk svg{width:18px;height:18px}
.ah2{height:36px;display:flex;align-items:center;justify-content:center;font-size:15px;font-weight:600;color:#F1E4CD;text-shadow:0 1px 6px #000}.as{font-size:13px;color:#D9CBB0;margin-top:9px;text-shadow:0 1px 4px #000}.as b{color:#F1E4CD}
.tc{position:absolute;transform:translate(-50%,-50%) scaleY(.92);display:flex;align-items:center;gap:12px}.tc span{display:block}.tc .r,.tc .s{display:flex}.k{font-size:11px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:#EAD6B6}.q{font:italic 700 26px/1.05 'Playfair Display',serif;color:#F6EBD6}.pot{margin-top:6px;width:max-content;padding:1px 9px 2px;border-radius:4px;background:rgba(20,11,13,.6);border:1px solid #C9A15A;font-weight:700;font-size:13px;color:#EBCB8B}
.clm{position:absolute;transform:translate(-50%,-50%);font-size:14px;color:#F1E4CD;white-space:nowrap;text-shadow:0 1px 4px #000,0 0 8px rgba(0,0,0,.6)}.clm b{color:#FFE2A0}.clm.asd{transform:translate(0,-50%);line-height:1.3}.clm.asd b{display:block}
.bub{position:absolute;transform:translate(-50%,-100%);background:#F4EAD5;color:#1D1410;font-size:14px;font-weight:500;padding:7px 12px;border-radius:12px;white-space:nowrap;box-shadow:0 4px 14px rgba(0,0,0,.55);z-index:2}.bub:after{content:"";position:absolute;left:50%;bottom:-7px;margin-left:-7px;border:7px solid transparent;border-top-color:#F4EAD5;border-bottom:0}
.m{align-self:flex-start;max-width:210px;padding:7px 11px;border-radius:10px;background:#2B1D1F;font-size:14px;line-height:1.35}.m b{display:block;font-size:12px}.mr{align-self:flex-start;display:flex;align-items:flex-end;gap:9px;max-width:100%}.mr .m{align-self:auto;border-bottom-left-radius:3px}.mine{align-self:flex-end;background:#C9A15A;color:#1E1406}
.ms{flex:1;min-height:0;display:flex;flex-direction:column;justify-content:flex-end;gap:8px;padding:10px 16px;overflow:hidden}.wr{display:flex;gap:8px;padding:10px 16px 14px;border-top:1px solid rgba(201,161,90,.2)}.wr input{flex:1;min-width:0;height:44px;box-sizing:border-box;border-radius:6px;border:1px solid rgba(201,161,90,.4);background:#140B0D;color:#EFE3CC;padding:0 12px;font:15px 'DM Sans',sans-serif}.wr input::placeholder{color:#BBA98E}.go{height:44px;padding:0 14px;border:0;border-radius:6px;background:#C9A15A;color:#1E1406;font:700 13px 'DM Sans',sans-serif;letter-spacing:.08em;text-transform:uppercase}
.ct{display:flex;flex-direction:column;flex:1;min-height:0;border-top:1px solid rgba(201,161,90,.3)}.cth{display:flex;align-items:center;justify-content:space-between;padding:12px 20px 0}
.pan{position:absolute;right:0;top:60px;bottom:0;width:300px;box-sizing:border-box;background:rgba(26,14,17,.96);border-left:1px solid rgba(201,161,90,.4);box-shadow:-18px 0 40px rgba(0,0,0,.5);display:flex;flex-direction:column;z-index:4}
.flo{position:absolute;left:16px;top:16px;width:268px;background:rgba(20,11,13,.84);border:1px solid rgba(201,161,90,.35);border-radius:10px;z-index:3;display:flex;flex-direction:column}.flo .ms{padding:12px}.flo .wr{padding:8px 12px 12px}.flo .m{padding:5px 10px}
.cd.bk{background:repeating-linear-gradient(45deg,rgba(201,161,90,.5) 0 1px,transparent 1px 9px),repeating-linear-gradient(-45deg,rgba(201,161,90,.5) 0 1px,transparent 1px 9px),#5A1A25;border:5px solid #F4EAD5}.show{position:absolute;left:50%;bottom:64px;transform:translateX(-50%);z-index:3;height:44px;padding:0 18px;border-radius:22px;border:1px solid #C9A15A;background:#140B0D;color:#EBCB8B;font:700 14px 'DM Sans',sans-serif;box-shadow:0 6px 18px rgba(0,0,0,.6)}
.b.wait{background:#33251B;color:#D9C3A0;border:1px solid #6A5236}.eye{width:32px;height:32px;margin-left:10px;border-radius:8px;border:1px solid rgba(201,161,90,.5);background:rgba(20,11,13,.8);color:#EBCB8B;padding:0;display:flex;align-items:center;justify-content:center}.eye svg{width:18px;height:18px}
.say{padding-top:36px;display:flex;flex-direction:column;gap:6px;text-shadow:0 1px 6px #000}.say b{font:italic 700 22px/30px 'Playfair Display',serif;color:#EBCB8B}.say span{font-size:14px;line-height:1.4;color:#EFE3CC;white-space:nowrap}
.say.lo{padding-top:0}
.stage_ .rib2{transform:translateX(-50%) translateY(-50%) rotate(-2deg);height:28px}
.dots{display:inline-flex;gap:4px;margin-right:9px;vertical-align:middle}.dots u{width:6px;height:6px;border-radius:50%;background:#EBCB8B}.dots u:nth-child(2){opacity:.65}.dots u:nth-child(3){opacity:.35}
.lit{position:absolute;width:260px;height:260px;margin:-130px 0 0 -130px;border-radius:50%;background:radial-gradient(circle,rgba(255,214,150,.17),rgba(255,214,150,.08) 45%,transparent 70%)}
.plate.dim{border-color:rgba(201,161,90,.3)}.plate.dim .n,.plate.dim .sc{color:#CDBBA0}.plate.dim{padding-left:9px}.nt{font-size:12px;color:#CDBBA0}.wf{width:17px;height:14px;flex:none}.sr.dim .sn,.sr.dim .pts_{color:#B8A78D}.sr.dim svg{opacity:.7}.non{border-color:#5A4630;color:#B8A78D}.bad{color:#FF9A8A;font-weight:600}
.tclk{font:700 17px 'DM Sans',sans-serif;font-variant-numeric:tabular-nums;color:#F6EBD6;border:1px solid #C9A15A;border-radius:6px;padding:4px 12px;background:rgba(201,161,90,.1)}
.dimmer{position:absolute;inset:0;background:rgba(10,5,6,.45);z-index:3}.tie{position:absolute;left:50%;top:44px;transform:translateX(-50%);width:430px;box-sizing:border-box;background:#1F1215;border:1px solid #C9A15A;outline:1px solid rgba(201,161,90,.3);outline-offset:6px;padding:36px 28px 20px;text-align:center;z-index:4;box-shadow:0 24px 60px rgba(0,0,0,.7)}.tie h3{margin:0 0 10px;font:italic 700 26px 'Playfair Display',serif;color:#EBCB8B}.tie p{margin:0;font-size:15px;line-height:1.5}
.rib{position:absolute;left:50%;top:-22px;transform:translateX(-50%);background:linear-gradient(#EBCB8B,#B88F48);color:#1E1406;font:700 17px 'Playfair Display',serif;letter-spacing:.14em;text-transform:uppercase;padding:9px 34px;clip-path:polygon(0 0,100% 0,94% 50%,100% 100%,0 100%,6% 50%);white-space:nowrap}
.gone .scene,.gone .pl,.gone .tc,.gone .clm{filter:saturate(.35) brightness(.6)}.gone .hand .cd{filter:brightness(.62)}.lost{position:absolute;left:0;right:0;top:0;height:48px;background:#7A1F2B;border-bottom:1px solid #E0604F;display:flex;align-items:center;justify-content:center;gap:9px;font-size:15px;z-index:5;color:#FFEDE6}
.gn{font:700 13px/18px 'DM Sans',sans-serif;border-radius:3px;padding:0 6px}.up{background:#1F3A24;color:#A6E3A8}.dn{background:#4A1A1C;color:#FFB0A6}.sn .gn{font-size:14px;line-height:20px}
.spot{position:absolute;inset:0;background:rgba(8,4,5,.74);z-index:1}.rvs{position:absolute;transform:translateX(-50%);display:flex;gap:4px;z-index:2}.cd.rv{width:54px;height:74px;border-radius:6px}.rv .r{font-size:18px;top:5px;left:7px}.rv .s{font-size:27px;padding-bottom:2px}.cd.rv.jk .r{font-size:11px}.rv i{position:absolute;left:50%;bottom:-9px;margin-left:-11px;width:22px;height:22px;border-radius:50%;box-sizing:border-box;border:2px solid #140B0D;display:flex;align-items:center;justify-content:center}.rv i svg{width:14px;height:14px}.ok{background:#8FD694}.ko{background:#F0705F}
.rib2{position:absolute;transform:translateX(-50%) translateY(-50%) rotate(2deg);height:30px;padding:0 30px;display:flex;align-items:center;font:800 14px 'DM Sans',sans-serif;letter-spacing:.14em;text-transform:uppercase;white-space:nowrap;clip-path:polygon(0 0,100% 0,94% 50%,100% 100%,0 100%,6% 50%);z-index:2}.bad_{background:linear-gradient(#B8333A,#8A1F2C);color:#FFF1E6;box-shadow:inset 0 2px 0 #EBCB8B,inset 0 -2px 0 #EBCB8B}.good_{background:linear-gradient(#EBCB8B,#B88F48);color:#1E1406}
.fly{position:absolute;inset:0;width:980px;height:740px;z-index:2}.liar{position:absolute;transform:translate(-50%,-50%) rotate(-5deg);background:#E0604F;color:#1D0A08;font:italic 700 26px 'Playfair Display',serif;padding:3px 16px 7px;border-radius:7px;z-index:2;box-shadow:0 6px 18px rgba(0,0,0,.6)}
.over_ .hand .cd{filter:brightness(.5)}.nx{width:170px;height:5px;border-radius:3px;background:#3A2A20;margin:4px auto 0;overflow:hidden}.nx i{display:block;height:100%;background:#C9A15A}
.seating{position:absolute;left:50%;top:394px;transform:translateX(-50%) rotate(-2deg);width:300px;box-sizing:border-box;background:#F4EAD5;color:#1D1410;border-radius:10px;padding:16px 22px 14px;z-index:4;box-shadow:0 20px 50px rgba(0,0,0,.75),inset 0 0 0 5px #F4EAD5,inset 0 0 0 6px #B88F48}.seating h3{margin:0 0 8px;text-align:center;font:italic 700 23px 'Playfair Display',serif}.seating div{display:flex;align-items:center;gap:12px;height:46px;border-top:1px solid #D9C7A2;font-size:16px;font-weight:600}.seating .no{background:#1D1410}.seating small{margin-left:auto;font-weight:400;font-size:13px;color:#5E4A34}.seating p{margin:9px 0 0;font-size:14px;text-align:center;border-top:1px solid #D9C7A2;padding-top:10px}
.bdg{position:relative}.bdg:after{content:"";position:absolute;right:7px;top:9px;width:9px;height:9px;border-radius:50%;background:#E0604F;border:2px solid #140B0D}.ibon{background:rgba(201,161,90,.18);border-radius:8px}
'''
TALKB = f'<div class="ms">{msgs()}</div>{box()}'
def head(x=''): return f'<div class="cth"><span class="ti">Table talk</span>{x}</div>'
def chat(m): return f'<div class="ct">{head()}<div class="ms">{msgs(m.talk)}</div>{box()}</div>'

BASIC = [('Max', 11, 4, 1), ('Sanne', 8, 3, 2), ('You', 9, 5, 0), ('Ada', 6, 5, 0)]
def first(**k):
    return Moment(**{**dict(order=BASIC, turn='You', last='Sanne', sel=(0, 4), bubble=TALK[-1], left=yours(), right=play('2 cards chosen', 'Play 2 as Queens', 'Choose 1 to 3 cards')), **k})
WIFI = '<svg class="wf" viewBox="0 0 20 16" aria-hidden="true"><path d="M3 6a10 10 0 0 1 14 0M6 9.4a5.6 5.6 0 0 1 8 0M10 13h.01M3 1l14 14" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/></svg>'
AFTER = [('Max', 11, 4, 1), ('Sanne', 8, 3, 2), ('You', 9, 3, 2), ('Ada', 6, 5, 0)]
CHOOSE = play('Your cards', 'Choose cards', '1 to 3 cards, played as Queens', on=False)

def nxt(n, body, eye=True): return (f'<div class="ah2">Your cards{EYE}</div>' if eye else '') + f'<div class="say{" lo" if eye else ""}"><b>Next round in {n} s</b><span>{body}</span><div class="nx"><i style="width:{100 - n*25}%"></i></div></div>'
def seating(m):
    rows = ''.join(f'<div><b class="no">{i + 1}</b>{who(o[0], o[0] in m.bots)}{o[0]}<small>{"starts" if i == 0 else ""}</small></div>' for i, o in enumerate(m.order))
    return f'<div class="dimmer"></div><div class="seating"><h3>Round {m.round}</h3>{rows}<p>Table card: <b>{m.table}s</b></p></div>'
CALLED = dict(order=BASIC, turn=None, last='Sanne', cls='over_')
BLUFF = [('Q', '♠', '', True), ('K', '♦', 'red', False)]
NEXT = [('You', 13, 5, 0), ('Ada', 7, 5, 0), ('Sanne', 7, 5, 0), ('Max', 12, 5, 0)]
DEAL = Moment(NEXT, None, None, table='King', pot=2, round_='V', talk=CAUGHT, hidden=True, cls='deal'); DEAL.over = seating(DEAL)

MOMENTS = {
    '1-turn': ('1 · Your turn, cards chosen', first()),
    '2-choose': ('2 · Your turn, nothing chosen yet', first(sel=(), bubble=None, left=yours(28), right=CHOOSE)),
    '3-waiting': ('3 · Another player\'s turn', Moment(AFTER, 'Ada', 'You', hand=HAND[1:4], left=says('Ada\'s turn', 'Ada can call you, or play', True), talk=PLAYED, right=wait('Up next', 'Max, then Sanne, then you'))),
    '4-first': ('4 · New round: you start', Moment([('You', 13, 5, 0), ('Ada', 7, 5, 0), ('Sanne', 7, 5, 0), ('Max', 12, 5, 0)], 'You', None, table='King', pot=2, round_='V', talk=CAUGHT, hand=[('K', '♥', 'red'), ('A', '♣', ''), ('Q', '♠', ''), ('Q', '♦', 'red'), ('K', '♣', '')], sel=(0,),
                left=yours(30, '', 'You start this round.<br>There is nothing to call yet.'), right=play('1 card chosen', 'Play 1 as King', 'Choose 1 to 3 cards'))),
    '5-hidden': ('5 · Your cards hidden', first(sel=(), hidden=True, bubble=None, left=yours(19), right=play('Your cards are hidden', 'Choose cards', 'Show your cards to play', on=False, eye=False))),
    '6-joined': ('6 · You joined during a round', Moment([('Max', 11, 4, 1), ('Sanne', 8, 3, 2), ('Ada', 6, 5, 0)], 'Ada', 'Sanne', talk=[('Sanne', '2 real Queens 👀'), ('You', 'hi all 👋'), ('Max', 'welcome!')], hand=[], out=[('You', 0, 0, 'next round')], left=says('Ada\'s turn', 'Watch and chat meanwhile', True), right=says('Welcome', 'You get cards in the next round'))),
    '7-timed': ('7 · Timed game', first(goal='most points wins', clock='2:41', bubble=None)),
    '8-tie': ('8 · Time is up: tiebreak', Moment([('Sanne', 14, 5, 0), ('Max', 14, 5, 0)], None, None, pot=1, round_='IX', talk=[('Max', '14 each!'), ('You', 'good luck, you two'), ('Sanne', 'bring it on 😏')], hand=[], goal='most points wins', clock='0:00', out=[('You', 12, 0, 'watching'), ('Ada', 10, 0, 'watching')],
                over='<div class="dimmer"></div><div class="tie"><div class="rib">Time\'s up</div><h3>Sanne and Max are tied on 14</h3><p>They play on until one of them leads.<br>You can watch and chat.</p></div>')),
    '9-offline': ('9 · A player is offline', Moment([('Max', 11, 4, 1), ('Sanne', 8, 3, 2), ('You', 9, 3, 2), ('Ada', 6, 4, 1)], 'Max', 'Ada', hand=HAND[1:4], offline='Max', talk=[*PLAYED[2:], ('Max', 'brb, phone')], left=says('Max is offline', 'A card is played for Max in 12 s'), right=wait('Seat held', 'for another 1:42'))),
    '10-you-offline': ('10 · You are offline', first(sel=(), bubble=None, cls='gone', left=yours(0, '<button class="b wait" disabled>Call Liar</button>', 'After 15 s offline, a random card<br>is played for you'), right=play('Your cards', 'Choose cards', 'Waiting for the connection', on=False),
                over=f'<div class="lost">{WIFI}<b>Connection lost.</b> Reconnecting…</div>')),
    '11-call': ('11 · You call Liar', Moment(**CALLED, called=True, spot=('Sanne', 'You'), left=says('You call Sanne', 'The table goes quiet'), right=wait('Cards up', 'Sanne claimed 2 Queens'))),
    '12-flip': ('12 · The cards turn over', Moment(**CALLED, spot=('Sanne',), reveal=BLUFF, left=says('Let\'s see…', 'Sanne claimed 2 Queens'), right=wait('One is a King', 'That was a bluff'))),
    '13-caught': ('13 · Caught bluffing, new scores', Moment(**{**CALLED, 'order': [('Max', 12, 4, 1), ('Sanne', 7, 3, 2), ('You', 13, 5, 0), ('Ada', 7, 5, 0)]}, reveal=BLUFF, verdict='Caught bluffing', gain={'Max': 1, 'Sanne': -1, 'You': 4, 'Ada': 1}, slump=('Sanne',), newpot=2, talk=CAUGHT,
                left=says('+4 for you', '1 point and the pot of 3'), right=nxt(3, 'New seats, new cards'))),
    '14-honest': ('14 · Told the truth, new scores', Moment(**{**CALLED, 'order': [('Max', 12, 4, 1), ('Sanne', 9, 3, 2), ('You', 8, 5, 0), ('Ada', 7, 5, 0)]}, reveal=[('Q', '♠', '', True), ('JKR', '★', 'jk', True)], verdict='Told the truth', gain={'Max': 1, 'Sanne': 1, 'You': -1, 'Ada': 1}, slump=('You',), newpot=2, talk=[*TALK[1:], ('Max', 'told the truth 😮'), ('Sanne', 'told you 😏')],
                left=says('−1 for you', 'A Joker counts as a Queen'), right=nxt(3, 'New seats, new cards'))),
    '15-nocall': ('15 · Round without a call', Moment([('Max', 12, 0, 5), ('Sanne', 9, 0, 5), ('You', 10, 0, 5), ('Ada', 7, 0, 5)], None, None, hand=[], newpot=4, talk=[*PLAYED[2:], ('Max', 'nobody dares? 😄')], gain={'Max': 1, 'Sanne': 1, 'You': 1, 'Ada': 1},
                left=says('Nobody called', 'Everyone gets 1 point'), right=nxt(3, 'The pot grows to 4', eye=False))),
    '16-seats': ('16 · Dealer\'s card: new order', DEAL),
    '17-three': ('17 · Table with 3 players', Moment([('Sanne', 8, 3, 2), ('You', 9, 5, 0), ('Ada', 6, 5, 0)], 'You', 'Sanne', talk=[TALK[0], ('You', 'we\'ll get you next time'), TALK[-1]], sel=(0, 4), left=yours(), right=play('2 cards chosen', 'Play 2 as Queens', 'Choose 1 to 3 cards'))),
    '18-two': ('18 · Table with 2 players', Moment([('Sanne', 8, 3, 2), ('You', 9, 5, 0)], 'You', 'Sanne', talk=[('Sanne', 'just the two of us'), ('You', 'no mercy 😏'), TALK[-1]], sel=(0, 4), left=yours(), right=play('2 cards chosen', 'Play 2 as Queens', 'Choose 1 to 3 cards'))),
}

def options(cam):
    m = first(); top, svg = scene_svg(cam, m); icon = ph.ib('chat', 'Chat'); r = room(cam, svg, m)
    narrow = '<style>.nar .act{width:150px}.nar .act.l{left:158px}.nar .act.r{right:158px}.nar .b{font-size:12px;letter-spacing:.03em}.nar .ah{font-size:20px;gap:7px;white-space:nowrap}.nar .clk{font-size:13px}.nar .act.l,.nar .act.r{width:154px}.nar .hand .cd{margin:0 -7px}</style>'
    return top, {
        'a': ('A · Chat under the turn order, always open', TOP('') + side(m, chat(m)) + r),
        'b': ('B · Chat behind the icon: whole room when closed, looks like D when open', TOP(icon.replace('class="ib"', 'class="ib bdg"')) + side(m) + r),
        'c': ('C · Small chat window in the corner of the room', TOP('') + side(m) + r.replace('<div class="hand">', f'<div class="flo">{TALKB}</div><div class="hand">')),
        'd': ('D · Chat column on the right, room cut narrower', TOP('') + side(m) + f'<div class="nar">{narrow}<div style="position:absolute;left:300px;top:0;width:680px;height:800px;overflow:hidden">{r.replace("left:300px", "left:-150px")}</div></div><div class="pan" style="background:#1A0E11;box-shadow:none">{head()}{TALKB}</div>'),
    }

def page(headhtml, cap, body, h=916):
    headhtml = re.sub(r'<title>[^<]*</title>', f'<title>{cap}</title>', headhtml)
    return (headhtml + '<body>\n<x-dc>\n' + HELM.replace('</style>', CSS + '</style>', 1) + f'<div class="board"><div class="fr"><div class="cap">{cap}</div><div class="dk">{body}</div></div></div>\n</x-dc>\n'
            '<script type="text/x-dc" data-dc-script data-props=\'{"$preview":{"width":1360,"height":@HGT@}}\'>\nclass Component extends DCLogic {\n  renderVals() {\n    return {};\n  }\n}\n</script>\n</body>\n</html>\n'.replace('@HGT@', str(h)))

HEAD_FILE = open(os.path.join(sc.HERE, 'page_head.html')).read()
HELM = HEAD_FILE[HEAD_FILE.index('<helmet>'):HEAD_FILE.index('</helmet>') + 9]

def save(name, top, cap, body):
    h = page(top, cap, body)
    miss = set(re.findall(r'url\(#([^)]+)\)', h)) - set(re.findall(r'\bid="([^"]+)"', h)); assert not miss, miss
    open(os.path.join(fp.BASE, 'out', f'gs-{name}.dc.html'), 'w').write(h)

if __name__ == '__main__':
    import sys
    cam = Cam(**CAMP); want = sys.argv[1:]; look = want.pop(0) if want and want[0] in ('speakeasy', 'train', 'herringbone') else 'jazz'; pre = '' if look == 'jazz' else look + '-'
    if look == 'jazz' and ('chat' in want or not want):
        top, o = options(cam)
        for k, (cap, body) in o.items(): save('chat-' + k, top, cap, body)
    for k, (cap, m) in MOMENTS.items():
        if want and k.split('-')[0] not in want: continue
        top, svg = scene_svg(cam, m, look); save(pre + k, top, cap, TOP('', m.clock) + side(m, chat(m)) + room(cam, svg, m))
    print('ok')
