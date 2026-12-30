"""The complete desktop game screen, drawn in a room of final_page.py: seats in turn order, cards in hand, play zones, buttons, scores, chat.
Usage: python3 game_screen.py  ->  out/gs-chat-{a,b,c,d}.dc.html (four places for the chat, jazz club)"""
import os, re, html as H_
import final_page as fp
import phone as ph                                                               # icons and the crown
import scene as sc
from scene import *  # noqa

# one moment of play, used by every board: your turn, Sanne has just claimed two queens
PLAYERS = [dict(n=1, name='Max', seat='far', score=11, cards=4, played=1, look=('#4A78E0', 'bowler')), dict(n=2, name='Sanne', seat='right', score=8, cards=3, played=2, look=('#C8414B', 'cloche')),
           dict(n=3, name='You', seat='you', score=9, cards=5, look=('#D4A93E', 'fedora')), dict(n=4, name='Ada', bot=True, seat='left', score=6, cards=5, look=('#2E9C93', 'top'))]
TURN = 'You'
LEAD = max(PLAYERS, key=lambda p: p['score'])['name']
TALK = [('Max', 'brb, phone'), ('You', 'all Queens, promise'), ('Sanne', 'no way you have 2 👀')]
NAMEC = {'Max': '#8FB0FF', 'Sanne': '#FF8F92', 'Ada': '#6CCFC6', 'You': '#1E1406'}       # chat names: light enough on the dark bubble

def use_players():
    sc.LOOK.update({p['seat']: p['look'] for p in PLAYERS})
    sc.HELD.update({p['seat']: p['cards'] for p in PLAYERS if p['seat'] != 'you'})

def flat_card(cam, rid, x, z, ang, face=None, w=.2, h=.29):
    """A card lying on the felt, in the table's perspective."""
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang)); y = TY + .004
    q = lambda k, dy=0: [cam.pt(x + (a*w/2*k)*ca - (b*(h/2 - w/2*(1 - k)))*sa, y + dy, z + (a*w/2*k)*sa + (b*(h/2 - w/2*(1 - k)))*ca) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
    s = f'<polygon points="{P([(a + 1, b + 3) for a, b in q(1)])}" fill="#000" opacity=".4"/><polygon points="{P(q(1))}" fill="#F4EAD5" stroke="#F4EAD5" stroke-width="2" stroke-linejoin="round"/>'
    s += f'<polygon points="{P(q(.82))}" fill="#6A1F2C"/>'
    at = lambda a, b: cam.pt(x + a*w*ca - b*h*sa, y, z + a*w*sa + b*h*ca)
    for r in (.33, .2): s += f'<polygon points="{P([at(0, r), at(r, 0), at(0, -r), at(-r, 0)])}" fill="none" stroke="#D9A95C" stroke-width=".9"/>'
    return s

ZONE = {'left': (-1.02, .2), 'far': (.04, .2), 'right': (1.1, .13), 'you': (-.75, -.42)}
def zones(cam, rid):
    """Each player's cards of this round in front of them; the last play, the one you can call, stands out."""
    s = ''
    for p in PLAYERS:
        x, z = ZONE[p['seat']]; n = p.get('played', 0); last = p['name'] == 'Sanne'
        a, b = .33, .21
        if last:
            c = [cam.pt(x + u, TY + .003, z + v) for u, v in ((-a, b), (a, b), (a, -b), (-a, -b))]
            s += f'<polygon points="{P(c)}" fill="#EBCB8B" fill-opacity=".1" stroke="#EBCB8B" stroke-opacity=".9" stroke-width="1.6" stroke-linejoin="round"/>'
        cards = ''.join(flat_card(cam, rid, x + (i - (n - 1)/2)*.2, z, (i - (n - 1)/2)*-10 + (6 if n == 1 else 0)) for i in range(n))
        s += cards if last else f'<g opacity=".55">{cards}</g>'
    return s

def scene_svg(cam):
    use_players()
    html = unlay(fp.jazz(os.path.join(fp.BASE, 'source', 'fd-jazz-r9.dc.html')))
    a = html.index('<svg class="scene"'); s = html[a:html.index('url(#r9vig)"/></svg>', a) + len('url(#r9vig)"/></svg>')]
    glow = f'<ellipse cx="{cam.pt(0, TY, 0)[0]:.0f}" cy="{cam.pt(0, TY, 0)[1]:.0f}" rx="330" ry="150" fill="url(#r9tablelamp)"/>'; assert s.count(glow) == 1
    return html[:html.index('<body>')], s.replace(glow, zones(cam, 'r9') + glow)

def plate(p, x, y):
    you = p['name'] == 'You'; on = p['name'] == TURN
    return (f'<div class="pl" style="left:{x:.0f}px;top:{y:.0f}px"><span class="plate{" me" if on else ""}"><b class="no">{p["n"]}</b>{ph.CROWN if p["name"] == LEAD else ""}<span class="n">{p["name"]}</span><span class="sc">{p["score"]}</span>'
            + ('' if you else f'<span class="cnt" aria-label="{p["cards"]} cards left">{p["cards"]}</span>') + f'<i style="width:{p["score"]*5}%"></i></span></div>')

def avatar(look):
    c, h = look
    return (f'<svg width="38" height="38" viewBox="0 8 120 116" aria-hidden="true"><path d="M10 124 C10 94 30 80 60 80 C90 80 110 94 110 124" fill="#0B0607" stroke="{c}" stroke-width="4"/><rect x="51" y="62" width="18" height="22" fill="#0B0607"/>'
            f'<ellipse cx="60" cy="50" rx="19" ry="22" fill="#0B0607" stroke="{c}" stroke-width="4"/>{hat(h, c)}</svg>')

def side(chat=''):
    rows = ''
    for p in PLAYERS:
        on = p['name'] == TURN
        rows += (f'<div class="sr{" on" if on else ""}"><b class="no">{p["n"]}</b>{avatar(p["look"])}<div class="sm_"><div class="sn">{p["name"]}{ph.CROWN if p["name"] == LEAD else ""}{"<em>Turn</em>" if on else ""}<small>{"bot · " if p.get("bot") else ""}{p["cards"]} cards</small></div>'
                 f'<div class="bar"><i style="width:{p["score"]*5}%"></i></div></div><span class="pts_">{p["score"]}</span></div>')
    return (f'<div class="side_"><div class="sh"><span class="ti">Turn order</span><span class="muted">first to 20</span></div>{rows}'
            f'<div class="tiles"><div><small>Round</small><b>IV</b></div><div><small>Bonus pot</small><b>3</b></div></div>{chat}</div>')

def msgs(talk=TALK):
    return ''.join(f'<div class="m{" mine" if w == "You" else ""}"><b style="color:{NAMEC[w]}">{w}</b>{t}</div>' for w, t in talk)
def box(n=''): return f'<div class="wr"><input aria-label="Message" placeholder="Message…"><button class="go">Send</button></div>'

CARDS = [('Q', '♥', 'red sel'), ('K', '♠', ''), ('A', '♦', 'red'), ('JKR', '★', 'jk'), ('Q', '♣', 'sel')]
def hand():
    o = ''
    for i, (r, s, c) in enumerate(CARDS):
        k = i - 2
        o += f'<div class="cd {c}" style="transform:translateY({abs(k)*abs(k)*3 - (20 if "sel" in c else 0)}px) rotate({k*5}deg)"><span class="r">{r}</span><span class="s">{s}</span></div>'
    return f'<div class="hand">{o}</div>'

def actions():
    return ('<div class="act l"><div class="ah">Your turn <span class="clk"><svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="8" fill="none" stroke="#5A4630" stroke-width="3"/><circle cx="10" cy="10" r="8" fill="none" stroke="#EBCB8B" stroke-width="3" stroke-dasharray="40 60" transform="rotate(-90 10 10)"/></svg>24 s</span></div>'
            '<button class="b no_">Call Liar</button><div class="as">Right <b>+4</b> · Wrong <b>−1</b></div></div>'
            '<div class="act r"><div class="ah2">2 cards selected</div><button class="b yes">Play 2 as Queens</button><div class="as">Choose 1 to 3 cards</div></div>')

def room(cam, svg, dx=0):
    z = .9 - .085; o = ''
    for p in PLAYERS:
        if p['seat'] == 'you': x, y = cam.pt(.6, TY + .045, -z + .02)
        else: X, Y, Z = SEATS_BEHIND[p['seat']]; x, y = cam.pt(X, TY + .045, z); y += 27; x = cam.pt(X, Y, Z)[0]
        o += plate(p, x, y)
    x, y = cam.pt(0, TY, -.2)
    o += ('<div class="tc" style="left:%.0fpx;top:%.0fpx"><div class="cd sm red"><span class="r">Q</span><span class="s">♥</span></div><div><span class="k">Table card</span><span class="q">Queens</span><span class="pot">Pot 3</span></div></div>' % (x - 34, y + 5))
    x, y = cam.pt(ZONE['right'][0], TY, ZONE['right'][1] - .21); o += f'<div class="clm" style="left:{x:.0f}px;top:{y + 13:.0f}px"><span>Sanne claims</span> <b>2 Queens</b></div>'
    x, y = cam.pt(1.3, TY, 1.3); o += f'<div class="bub" style="left:{x + 6:.0f}px;top:222px">{TALK[-1][1]}</div>'
    return f'<div class="stage_" style="left:{300 + dx}px">{svg}{o}{hand()}{actions()}</div>'

TOP = lambda chat: (f'<div class="top"><div style="display:flex;align-items:center;gap:22px"><span class="h" style="font-size:24px;font-weight:700;font-style:italic;color:#EBCB8B">Liars Game</span><span class="muted" style="font-size:12px;letter-spacing:.14em">TABLE <b class="h" style="color:#EBCB8B;letter-spacing:.16em;font-size:16px">K7Q2X</b></span></div>'
                    f'<div style="display:flex">{chat}{ph.ib("more", "Menu")}</div></div>')

CSS = '''
.stage_{position:absolute;top:60px;width:980px;height:740px;overflow:hidden}.stage_:after{content:"";position:absolute;left:0;right:0;bottom:0;height:150px;background:linear-gradient(transparent,rgba(12,6,7,.82) 62%);pointer-events:none}
.side_{position:absolute;left:0;top:60px;bottom:0;width:300px;box-sizing:border-box;background:#1A0E11;border-right:1px solid rgba(201,161,90,.25);display:flex;flex-direction:column;z-index:2}
.sh{display:flex;justify-content:space-between;align-items:baseline;padding:16px 20px 8px;font-size:13px}.ti{font:italic 700 20px 'Playfair Display',serif;color:#EBCB8B}
.sr{display:flex;align-items:center;gap:10px;height:58px;padding:0 20px 0 14px;box-sizing:border-box;border-bottom:1px solid rgba(201,161,90,.15)}.sr.on{background:rgba(201,161,90,.13);box-shadow:inset 3px 0 0 #C9A15A}
.no{font:700 11px 'DM Sans',sans-serif;width:18px;height:18px;border-radius:50%;border:1px solid #C9A15A;color:#EBCB8B;background:#140B0D;display:flex;align-items:center;justify-content:center;flex:none;box-sizing:border-box}
.sm_{flex:1;min-width:0}.sn{display:flex;align-items:center;gap:7px;font-weight:600;font-size:15px}.sn small{font-weight:400;font-size:12px;color:#BBA98E}.sn em{font:800 10px 'DM Sans',sans-serif;letter-spacing:.12em;text-transform:uppercase;color:#1E1406;background:#C9A15A;border-radius:3px;padding:2px 6px}
.bar{height:5px;border-radius:3px;background:#3A2A20;margin-top:7px;overflow:hidden}.bar i{display:block;height:100%;background:#C9A15A;border-radius:3px}.pts_{font:700 23px 'Playfair Display',serif;width:30px;text-align:right}
.crown{width:16px;height:12px;flex:none}
.tiles{display:grid;grid-template-columns:1fr 1fr;gap:10px;padding:14px 20px}.tiles div{border:1px solid rgba(201,161,90,.35);border-radius:6px;padding:7px 12px;display:flex;align-items:baseline;justify-content:space-between}.tiles small{font-size:12px;color:#BBA98E}.tiles b{font:italic 700 20px 'Playfair Display',serif}
.pl{position:absolute;transform:translate(-50%,-50%);z-index:1}.plate{position:relative;display:flex;align-items:center;gap:7px;height:30px;box-sizing:border-box;background:rgba(20,11,13,.94);padding:0 8px 1px 5px;border-radius:5px;border:1px solid rgba(201,161,90,.5);white-space:nowrap;font-size:14px}
.plate i{position:absolute;left:0;bottom:0;height:2px;background:#C9A15A;border-radius:0 0 0 4px}.plate .n{font-weight:600}.plate .sc{font:700 18px/1 'Playfair Display',serif;color:#EBCB8B}.cnt{background:#F4EAD5;color:#1D1410;font-size:12px;font-weight:700;border-radius:3px;padding:1px 6px;line-height:16px}
.plate.me{border-color:#EBCB8B;box-shadow:0 0 0 2px rgba(235,203,139,.35),0 0 22px rgba(235,203,139,.45)}.me .n{color:#EBCB8B}
.cd{width:78px;height:112px;border-radius:9px;background:#F4EAD5;color:#1D1410;box-shadow:0 6px 16px rgba(0,0,0,.6);position:relative;flex:none;font-family:'Playfair Display',serif;box-sizing:border-box}.cd .r{position:absolute;top:7px;left:9px;font-weight:700;font-size:23px;line-height:1}.cd .s{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:38px}
.cd.sm{width:46px;height:62px;border-radius:6px}.sm .r{font-size:16px;top:5px;left:6px}.sm .s{font-size:23px;padding-top:8px}.cd.red{color:#9E2A2B}.jk{background:#F7E7C2}.cd.jk .r{font:700 13px 'DM Sans',sans-serif;letter-spacing:.06em;padding-top:2px}.sel{outline:3px solid #EBCB8B;outline-offset:2px}
.hand{position:absolute;left:0;right:0;bottom:22px;display:flex;justify-content:center;z-index:2}.hand .cd{margin:0 -5px}
.act{position:absolute;bottom:24px;width:214px;text-align:center;z-index:2}.act.l{left:66px}.act.r{right:66px}.b{width:100%;height:54px;border-radius:6px;font:700 14px 'DM Sans',sans-serif;letter-spacing:.1em;text-transform:uppercase;white-space:nowrap;padding:0 6px}.yes{background:#C9A15A;color:#1E1406;border:0}.no_{background:rgba(20,11,13,.88);color:#FF9A8A;border:2px solid #E0604F}
.ah{font:italic 700 25px 'Playfair Display',serif;color:#EBCB8B;height:36px;display:flex;align-items:center;justify-content:center;gap:12px;white-space:nowrap;text-shadow:0 1px 6px #000}.clk{font:700 14px 'DM Sans',sans-serif;color:#EFE3CC;display:inline-flex;align-items:center;gap:6px}.clk svg{width:18px;height:18px}
.ah2{height:36px;display:flex;align-items:center;justify-content:center;font-size:15px;font-weight:600;color:#F1E4CD;text-shadow:0 1px 6px #000}.as{font-size:13px;color:#D9CBB0;margin-top:9px;text-shadow:0 1px 4px #000}.as b{color:#F1E4CD}
.tc{position:absolute;transform:translate(-50%,-50%) scaleY(.92);display:flex;align-items:center;gap:12px}.tc span{display:block}.tc .r,.tc .s{display:flex}.k{font-size:11px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:#EAD6B6}.q{font:italic 700 28px/1.05 'Playfair Display',serif;color:#F6EBD6}.pot{margin-top:3px;width:max-content;padding:1px 9px 2px;border-radius:4px;background:rgba(20,11,13,.6);border:1px solid #C9A15A;font-weight:700;font-size:13px;color:#EBCB8B}
.clm{position:absolute;transform:translate(-50%,-50%);font-size:14px;color:#F1E4CD;white-space:nowrap;text-shadow:0 1px 4px #000,0 0 8px rgba(0,0,0,.6)}.clm b{color:#FFE2A0}
.bub{position:absolute;transform:translate(-50%,-100%);background:#F4EAD5;color:#1D1410;font-size:14px;font-weight:500;padding:7px 12px;border-radius:12px;white-space:nowrap;box-shadow:0 4px 14px rgba(0,0,0,.55);z-index:2}.bub:after{content:"";position:absolute;left:50%;bottom:-7px;margin-left:-7px;border:7px solid transparent;border-top-color:#F4EAD5;border-bottom:0}
.m{align-self:flex-start;max-width:210px;padding:7px 11px;border-radius:10px;background:#2B1D1F;font-size:14px;line-height:1.35}.m b{display:block;font-size:12px}.mine{align-self:flex-end;background:#C9A15A;color:#1E1406}
.ms{flex:1;min-height:0;display:flex;flex-direction:column;justify-content:flex-end;gap:8px;padding:10px 16px;overflow:hidden}.wr{display:flex;gap:8px;padding:10px 16px 14px;border-top:1px solid rgba(201,161,90,.2)}.wr input{flex:1;min-width:0;height:44px;box-sizing:border-box;border-radius:6px;border:1px solid rgba(201,161,90,.4);background:#140B0D;color:#EFE3CC;padding:0 12px;font:15px 'DM Sans',sans-serif}.wr input::placeholder{color:#BBA98E}.go{height:44px;padding:0 14px;border:0;border-radius:6px;background:#C9A15A;color:#1E1406;font:700 13px 'DM Sans',sans-serif;letter-spacing:.08em;text-transform:uppercase}
.ct{display:flex;flex-direction:column;flex:1;min-height:0;border-top:1px solid rgba(201,161,90,.3)}.cth{display:flex;align-items:center;justify-content:space-between;padding:12px 20px 0}
.pan{position:absolute;right:0;top:60px;bottom:0;width:300px;box-sizing:border-box;background:rgba(26,14,17,.96);border-left:1px solid rgba(201,161,90,.4);box-shadow:-18px 0 40px rgba(0,0,0,.5);display:flex;flex-direction:column;z-index:4}
.flo{position:absolute;left:16px;top:16px;width:268px;background:rgba(20,11,13,.84);border:1px solid rgba(201,161,90,.35);border-radius:10px;z-index:3;display:flex;flex-direction:column}.flo .ms{padding:12px}.flo .wr{padding:8px 12px 12px}.flo .m{padding:5px 10px}
.bdg{position:relative}.bdg:after{content:"";position:absolute;right:7px;top:9px;width:9px;height:9px;border-radius:50%;background:#E0604F;border:2px solid #140B0D}.ibon{background:rgba(201,161,90,.18);border-radius:8px}
'''
TALKB = f'<div class="ms">{msgs()}</div>{box()}'
def head(x=''): return f'<div class="cth"><span class="ti">Table talk</span>{x}</div>'

def options(cam, svg):
    chat = ph.ib('chat', 'Chat')
    narrow = '<style>.nar .act{width:150px;bottom:24px}.nar .act.l{left:158px}.nar .act.r{right:158px}.nar .b{font-size:12px;letter-spacing:.03em}.nar .ah{font-size:20px;gap:7px;white-space:nowrap}.nar .clk{font-size:13px}.nar .act.l,.nar .act.r{width:154px}.nar .hand .cd{margin:0 -7px}</style>'
    return {
        'a': ('A · Chat under the turn order, always open', TOP('') + side(f'<div class="ct">{head()}{TALKB}</div>') + room(cam, svg)),
        'b': ('B · Chat behind the icon: whole room when closed, looks like D when open', TOP(chat.replace('class="ib"', 'class="ib bdg"')) + side() + room(cam, svg)),
        'c': ('C · Small chat window in the corner of the room', TOP('') + side() + room(cam, svg).replace('<div class="hand">', f'<div class="flo">{TALKB}</div><div class="hand">')),
        'd': ('D · Chat column on the right, room cut narrower', TOP('') + side() + f'<div class="nar">{narrow}<div style="position:absolute;left:300px;top:0;width:680px;height:800px;overflow:hidden">{room(cam, svg).replace("left:300px", "left:-150px")}</div></div><div class="pan" style="background:#1A0E11;box-shadow:none">{head()}{TALKB}</div>'),
    }

def page(headhtml, cap, body, h=916):
    headhtml = re.sub(r'<title>[^<]*</title>', f'<title>{cap}</title>', headhtml)
    return (headhtml + '<body>\n<x-dc>\n' + HELM.replace('</style>', CSS + '</style>', 1) + f'<div class="board"><div class="fr"><div class="cap">{cap}</div><div class="dk">{body}</div></div></div>\n</x-dc>\n'
            '<script type="text/x-dc" data-dc-script data-props=\'{"$preview":{"width":1360,"height":HGT}}\'>\nclass Component extends DCLogic {\n  renderVals() {\n    return {};\n  }\n}\n</script>\n</body>\n</html>\n'.replace('HGT', str(h)))

HEAD_FILE = open(os.path.join(sc.HERE, 'page_head.html')).read()
HELM = HEAD_FILE[HEAD_FILE.index('<helmet>'):HEAD_FILE.index('</helmet>') + 9]

if __name__ == '__main__':
    cam = Cam(**CAMP)
    top, svg = scene_svg(cam)
    for k, (cap, body) in options(cam, svg).items():
        h = page(top, cap, body)
        miss = set(re.findall(r'url\(#([^)]+)\)', h)) - set(re.findall(r'\bid="([^"]+)"', h)); assert not miss, miss
        open(os.path.join(fp.BASE, 'out', f'gs-chat-{k}.dc.html'), 'w').write(h); print(k, len(h))
