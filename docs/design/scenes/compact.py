"""The compact table on phones: the same game as phone_game.py with less room picture and larger cards in your hand.
Usage: python3 compact.py [options | set | <moment numbers …>]  ->  out/cp-opt-{a,b,c}[-caught].dc.html (three ways to do it) and out/cp-<name>.dc.html (every moment in one of them)
a: close to the table (the desktop camera, moved in, so the players sit in a row); b: player cards in a row; c: a list, everyone's played cards in their own row"""
import sys, os, re
import game_screen as gs, phone_game as pg, phone as ph
import scene as sc
from scene import Cam, CAMP

K, OY = .86, 163                                                                 # how far the camera moves in; the first line of the room that is in the picture
X = {'left': 63, 'far': 195, 'right': 327}                                       # the three places in a row
STRIP = 150                                                                      # height of the room above the table

def felt(w=390, h=560):
    """The table from close by: leather rail with its seam, wood, gold line and felt; the sides run out of the picture."""
    arc = lambda y, d: f'M-40 {y + d} Q{w/2} {y - d} {w + 40} {y + d} V{h} H-40Z'
    return (f'<svg class="felt" width="{w}" height="{h}" viewBox="0 0 {w} {h}" aria-hidden="true"><defs><radialGradient id="cpf" cx=".5" cy=".3" r=".75"><stop offset="0" stop-color="#8E3F49"/><stop offset=".5" stop-color="#672432"/><stop offset="1" stop-color="#3B111B"/></radialGradient>'
            '<linearGradient id="cpl" x2="0" y2="1"><stop offset="0" stop-color="#4A3024"/><stop offset=".045" stop-color="#1D110D"/></linearGradient><linearGradient id="cpw" x2="0" y2="1"><stop offset="0" stop-color="#9A6238"/><stop offset=".03" stop-color="#54301A"/></linearGradient></defs>'
            f'<path d="{arc(9, 7)}" fill="url(#cpl)"/><path d="M-40 27 Q{w/2} 13 {w + 40} 27" fill="none" stroke="#8A6A4A" stroke-width="1" stroke-dasharray="4 3" opacity=".75"/><path d="{arc(33, 7)}" fill="url(#cpw)"/><path d="{arc(43, 7)}" fill="#C9A15A"/><path d="{arc(44.5, 7)}" fill="url(#cpf)"/>'
            f'<path d="M-40 {61} Q{w/2} 47 {w + 40} 61" fill="none" stroke="#D9A08A" stroke-opacity=".28" stroke-width="1"/></svg>')

def back(n, last, cls=''):
    k = lambda i: i - (n - 1)/2
    return f'<div class="pc {"lst" if last else "old"} {cls}">' + ''.join(f'<div class="cd bk" style="transform:rotate({k(i)*7 + (5 if n == 1 else 0):.0f}deg);{"margin-left:-29px" if n > 3 and i else ""}"></div>' for i in range(n)) + '</div>'
def words(m):
    n = next(p[3] for p in m.order if p[0] == m.last)
    return f'{m.last} claim{"" if m.last == "You" else "s"}', f'{n} {m.table}{"" if n == 1 else "s"}'
def turned(m):
    n = len(m.reveal); o = ''
    for i, (r, su, c, good) in enumerate(m.reveal):
        d = 'M3.5 8.5 6.6 11.5 12.5 5' if good else 'M4.5 4.5l7 7M11.5 4.5l-7 7'
        o += (f'<div class="cd rv {c}" style="transform:rotate({(i - (n - 1)/2)*6:.0f}deg)"><span class="r">{r}</span><span class="s">{su}</span><i class="{"ok" if good else "ko"}"><svg viewBox="0 0 16 16" aria-hidden="true">'
              f'<path d="{d}" fill="none" stroke="#140B0D" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg></i></div>')
    rib = f'<div class="rib2 {"bad_" if m.gain[m.last] < 0 else "good_"}">{m.verdict}</div>' if m.verdict else ''
    return f'<div class="tur"><div class="rvs">{o}</div>{rib}</div>'
def tcard(m, st=''):
    r, su, red = gs.SUIT[m.table]
    return f'<div class="tc" style="{st}"><div class="cd sm {red}"><span class="r">{r}</span><span class="s">{su}</span></div><div><span class="k">Table card</span><span class="q">{m.table}s</span></div><span class="pot">Pot {gs.pot(m)}</span></div>'
def put(p, st): return re.sub(r'style="[^"]*"', f'style="{st}"', p, count=1)

def people(svg):
    """Leave out everyone who stands so far up that the top bar would cut off the head (and their shadow on the curtain)."""
    out = lambda m: '' if m[2] and float(m[2].split(',')[1]) < OY and re.search(r'band|butler|shadow|drum|piano|sax|bass', m[1]) and 'dust' not in m[1] else m[0]
    return re.sub(r'<!--lay ([^|]*)\|([^|]*)\|(?:(?!-->).)*-->.*?<!--/lay-->', out, svg, flags=re.S)

# ------------------------------------------------------------------ A · close to the table
def close(cam, m, look='jazz', svg=None):
    if svg: return laid(m, svg)
    keep = sc.rail_props; sc.rail_props = gs.fp.rail_props = lambda *a: ''; un, gs.unlay = gs.unlay, lambda q: q; jb = gs.fp.jazzband; band = jb.band; jb.band = lambda *a: ('', band(*a)[1])
    head, svg = gs.scene_svg(cam, m, look); sc.rail_props = gs.fp.rail_props = keep; gs.unlay = un; jb.band = band      # no glasses: the rail is drawn from closer by
    return laid(m, sc.unlay(people(svg)))
def laid(m, svg):
    """The room picture as a strip, and the table with everything on it."""
    svg = svg.replace('class="scene"', f'class="scene" style="position:absolute;left:{195 - 490*K:.1f}px;top:{-OY*K:.1f}px;transform-origin:0 0;transform:scale({K})"', 1); o = ''
    if m.turn and m.turn != 'You': o += f'<div class="lit" style="left:{X[m.seat[m.turn]]}px;top:90px"></div>'
    b = ''
    for name in [*[p[0] for p in m.order], *[p[0] for p in m.out]]:
        s = m.seat[name]; b += put(gs.plate(m, name, 0, 0), 'right:14px;left:auto;top:480px;transform:translateY(-50%)' if s == 'you' else f'left:{X[s]}px;top:{STRIP + 24}px;transform:translate(-50%,-50%)')
    for name, _, _, n in m.order:
        s = m.seat[name]; last = name == m.last
        if n and not (last and m.reveal):
            b += f'<div class="z{" zy" if s == "you" else ""}" style="left:{X[s] if s != "you" else 90}px;top:{STRIP + 88 if s != "you" else 470}px">{back(n, last)}' + ('<div class="clm2"><span>{}</span><b>{}</b></div>'.format(*words(m)) if last and not m.reveal else '') + '</div>'
    x = X[m.seat[m.last]] if m.last and m.reveal else 0
    if m.spot:
        hs = [(X[m.seat[n]], 118) if n != 'You' else (195, 640) for n in m.spot] + ([(x, STRIP + 104)] if m.reveal else [(X[m.seat[m.last]], STRIP + 92)])
        g = ','.join(f'radial-gradient(ellipse 120px 105px at {a}px {c}px,transparent 50%,#000 100%)' for a, c in hs)
        b += f'<div class="spot" style="-webkit-mask:{g};-webkit-mask-composite:source-in;mask:{g};mask-composite:intersect"></div>'
    half = max(37*len(m.reveal or ()) + 12, 94)
    if m.reveal: b += f'<div style="position:absolute;z-index:2;left:{min(max(x, half), 390 - half)}px;top:{STRIP + 62}px">{turned(m)}</div>'
    if m.called: b += f'<div class="liar" style="left:{X[m.seat[m.last]] - 26}px;top:{STRIP + 192}px">Liar!</div>'
    if m.bubble:
        s = m.seat[m.bubble[0]]; tail = {'left': 'left:55px', 'right': 'right:55px', 'far': 'left:50%'}[s]
        b += f'<div class="bub" style="{ {"left": "left:8px", "right": "right:8px", "far": "left:195px;transform:translateX(-50%)"}[s] };top:8px">{m.bubble[1]}<u style="{tail}"></u></div>'
    return f'<div class="strip">{svg}{o}</div><div class="tbl" style="top:{STRIP - 12}px">{felt()}</div>{tcard(m, f"left:195px;top:{(STRIP + 222) if not m.reveal else STRIP + 246}px")}{b}'
A = f"""
.strip{{position:absolute;left:0;top:0;width:390px;height:{STRIP + 10}px;overflow:hidden}}.tbl{{position:absolute;left:0}}.felt{{display:block}}.z{{position:absolute;transform:translate(-50%,-50%);display:flex;flex-direction:column;align-items:center;gap:9px;height:62px;z-index:1}}.clm2{{display:flex;flex-direction:column;align-items:center;font-size:14px;line-height:1.25;color:#FFF6E6;white-space:nowrap}}.zy{{transform:translate(-65px,-50%);flex-direction:row;gap:12px}}.zy .clm2{{align-items:flex-start}}.pl .nt{{display:none}}.pl[style*="480px"] .nt{{display:inline}}.clm2 b{{font-size:17px;color:#FFEDC0}}
.room:after{{content:"";position:absolute;left:0;right:0;bottom:0;height:230px;background:linear-gradient(transparent,rgba(12,6,7,.8));pointer-events:none}}.bub{{z-index:3}}
"""

# ------------------------------------------------------------------ B · player cards in a row
def tiles(cam, m, look='jazz'):
    o = ''
    for name in sorted([n for n in m.seat if n != 'You'], key=lambda n: X[m.seat[n]]):
        p = next(p for p in [*m.order, *m.out] if p[0] == name); last = name == m.last; play = p in m.order
        no = [q[0] for q in m.order].index(name) + 1 if play else None; g = m.gain.get(name)
        o += (f'<div class="tile{" on" if name == m.turn else ""}{" hl" if last and not m.reveal else ""}">{f"<span class=no>{no}</span>" if no else ""}{ph.CROWN if name in m.leads else ""}{gs.who(name, name in m.bots, name == m.offline, 58)}<b>{name}</b>'
              f'<span class="ln"><span class="sc">{p[1]}</span>' + (f'<span class="gn {"up" if g > 0 else "dn"}">{"+" if g > 0 else "−"}{abs(g)}</span>' if g else f'<span class="cnt">{p[2]}</span>' if play else f'<span class="nt">{p[3]}</span>')
              + f'</span><i style="width:{m.pct(p[1])}%"></i></div>')
    mid = turned(m) if m.reveal else ''
    if not m.reveal and m.last: a, c = words(m); mid = f'<div class="say2"><span>{a}</span><b>{c}</b></div>{back(next(p[3] for p in m.order if p[0] == m.last), True)}'
    elif not m.reveal: mid = '<div class="say2" style="align-items:center;flex:1"><span>Nothing played yet</span></div>'
    if m.called: mid += '<div class="liar" style="left:214px;top:50%">Liar!</div>'
    bub = ''
    if m.bubble: s = m.seat[m.bubble[0]]; bub = f'<div class="bub" style="{ {"left": "left:12px", "right": "right:12px", "far": "left:195px;transform:translateX(-50%)"}[s] };top:6px">{m.bubble[1]}<u style="{ {"left": "left:50px", "right": "right:50px", "far": "left:50%"}[s] }"></u></div>'
    you = put(gs.plate(m, 'You', 0, 0), 'right:16px;left:auto;top:470px;transform:translateY(-50%)')
    return f'<div class="tls" style="grid-template-columns:repeat({len(m.seat) - 1},118px)">{o}</div>{bub}<div class="pan2">{tcard(m)}<div class="orn2"><i></i><b></b><i></i></div><div class="mid2">{mid}</div></div>{you}'
B = """
.room{background:radial-gradient(ellipse at 50% 30%,#241318,#140B0D 70%)}.tls{position:absolute;left:0;right:0;top:44px;display:grid;gap:8px;justify-content:center}.tile{position:relative;height:138px;border:1px solid rgba(201,161,90,.4);border-radius:8px;background:#1F1215;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;padding-bottom:12px;box-sizing:border-box;overflow:hidden}.tile>b{font-size:15px;margin-top:6px}.tile>.no{position:absolute;left:7px;top:7px}.tile>.crown{position:absolute;right:8px;top:9px}.tile.on{border-color:#EBCB8B;background:#33221C;box-shadow:0 0 18px rgba(235,203,139,.35)}.tile.hl{border-color:#EBCB8B}.tile .ln{display:flex;align-items:center;gap:8px;margin-top:1px}.tile .sc{font:700 21px/1.1 'Playfair Display',serif;color:#EBCB8B}.tile>i{position:absolute;left:0;bottom:0;height:3px;background:#C9A15A}
.pan2{position:absolute;left:18px;right:18px;top:204px;height:222px;border:1px solid rgba(201,161,90,.6);outline:1px solid rgba(201,161,90,.25);outline-offset:4px;border-radius:10px;background:radial-gradient(ellipse at 50% 35%,#7E3340,#5A1E2B 60%,#3B111B);padding:14px 18px;box-sizing:border-box;display:flex;flex-direction:column}.pan2 .tc{position:static;transform:none}.pan2 .pot{margin-left:auto}.orn2{display:flex;align-items:center;gap:9px;margin:11px 0}.orn2 i{flex:1;height:1px;background:rgba(201,161,90,.55)}.orn2 b{width:7px;height:7px;background:#C9A15A;transform:rotate(45deg)}
.mid2{position:relative;flex:1;display:flex;align-items:center;justify-content:space-between}.say2{display:flex;flex-direction:column}.say2 span{font-size:15px;color:#F1DCCB}.say2 b{font:700 27px/1.15 'Playfair Display',serif;color:#FFEDC0}.mid2 .tur{margin:0 auto;transform:none!important;position:relative}.mid2 .cd.bk{width:60px;height:86px}.mid2 .tur{flex-direction:row;gap:14px}.mid2 .cd.rv{width:62px;height:86px}.mid2 .rib2{font-size:11.5px;padding:0 13px;letter-spacing:.06em}.mid2:has(.tur){align-items:flex-start}.bub{z-index:3}
"""

# ------------------------------------------------------------------ C · a list, everyone's cards in their own row
def rows(cam, m, look='jazz'):
    o = ''; ps = [*m.order, *m.out]
    for p in ps:
        name, sc_, left, n = p; play = p in m.order; last = name == m.last; g = m.gain.get(name)
        note = f'<small>{left} cards</small>' if play and name != 'You' else '' if play else f'<small>{n}</small>'
        if last and m.reveal: note = ''
        if m.offline == name: note = '<small class="bad">1:42</small>'
        r = ('' if not play else turned(m) if last and m.reveal else back(n, last) if n else '')
        what = '<span class="cw">{} <b>{}</b></span>'.format('claims' if name != 'You' else 'claim', words(m)[1]) if last and not m.reveal else f'<span class="cw {"bad" if m.gain[name] < 0 else ""}">{m.verdict}</span>' if last and m.verdict else ''
        o += (f'<div class="rw{" on" if name == m.turn else ""}{" hl" if last else ""}">{f"<b class=no>{ps.index(p) + 1}</b>" if play else "<b class=no style=border-style:dashed></b>"}{gs.who(name, name in m.bots, name == m.offline, 44)}'
              f'<div class="g"><div class="sn{" yo" if name == "You" else ""}">{name}{ph.CROWN if name in m.leads else ""}{note}</div>{what or f"<div class=bar><i style=width:{m.pct(sc_)}%></i></div>"}</div><span class="rc">{r}</span>'
              + (f'<span class="gn {"up" if g > 0 else "dn"}">{"+" if g > 0 else "−"}{abs(g)}</span>' if g else '') + f'<span class="pts_">{sc_}</span></div>')
    return f'<div class="tcb">{tcard(m)}</div><div class="rws">{o}</div>' + ('<div class="liar" style="left:250px;top:210px">Liar!</div>' if m.called else '')
C = """
.room{background:#140B0D}.tcb{position:absolute;left:0;right:0;top:0;height:88px;background:radial-gradient(ellipse at 50% 20%,#7E3340,#5A1E2B 55%,#3B111B);border-bottom:1px solid #C9A15A;display:flex;align-items:center;padding:0 18px}.tcb .tc{position:static;transform:none;flex:1}.tcb .pot{margin-left:auto}.rws{position:absolute;left:0;right:0;top:89px}.rw{height:88px;display:flex;align-items:center;gap:11px;padding:0 16px 0 12px;border-bottom:1px solid rgba(201,161,90,.2);box-sizing:border-box}.rw.on{background:rgba(201,161,90,.14);box-shadow:inset 3px 0 0 #C9A15A}.rw .g{flex:1;min-width:0}.rw .sn{font-size:17px}.rw .bar{width:90px}.cw{display:block;font-size:14px;margin-top:3px;white-space:nowrap}.cw b{color:#FFEDC0;font-size:15px}
.rc .tur{transform:none}.rc .rvs .cd{width:42px;height:58px}.cw{font-size:13.5px!important}.rc .rv .r{font-size:15px;top:4px;left:5px}.rc .rv .s{font-size:21px;padding:4px 0 0}.rc .rv i{transform:scale(.8);bottom:-10px}.rc .cd.bk{width:40px;height:56px}.rc .rib2{display:none}.pts_{font-size:26px;width:32px}
"""

OPT = {'a': (close, A, 'A · Close to the table'), 'b': (tiles, B, 'B · Player cards in a row'), 'c': (rows, C, 'C · List with the played cards')}
BASE = """
.hand .cd{width:90px;height:130px;margin:0 -14px}.hand .cd .r{font-size:28px;top:8px;left:10px}.hand .cd .s{font-size:44px;padding-top:12px}.hand .cd.jk .r{font-size:15px}.hand{bottom:116px}.cd.bk{background:repeating-linear-gradient(45deg,rgba(201,161,90,.5) 0 1px,transparent 1px 8px),repeating-linear-gradient(-45deg,rgba(201,161,90,.5) 0 1px,transparent 1px 8px),#5A1A25}
.pc{display:flex;justify-content:center;flex:none}.pc .cd{width:44px;height:62px;margin:0 -3px;border-width:3px;border-radius:6px;box-shadow:0 3px 8px rgba(0,0,0,.5)}.pc.old{opacity:.55}.pc.lst .cd{outline:2px solid #EBCB8B;outline-offset:1px}
.tc{gap:12px;white-space:nowrap}.tc .pot{margin:0 0 0 8px;align-self:center;font-size:15px;padding:4px 11px 5px}.cd.sm{width:50px;height:70px}.cd.sm .r{font-size:17px}.cd.sm .s{font-size:25px}.q{font-size:27px}
.tur{display:flex;flex-direction:column;align-items:center;gap:20px;transform:translateX(-50%)}.tur .rvs{position:static;transform:none;gap:6px}.tur .cd.rv{width:70px;height:98px}.tur .rv .r{font-size:22px}.tur .rv .s{font-size:36px}.tur .rib2{position:static;transform:rotate(-1deg)}.liar{z-index:4}.show{bottom:166px}
"""

SHORT = '.ph{height:694px;zoom:%s;clip-path:inset(0)}.room{top:12px;clip-path:inset(44px 0 0)}.topbar{position:relative;z-index:2}.hand .cd{width:84px;height:121px;margin:0 -12px}.hand{bottom:92px}.eye{height:54px;width:54px;margin:-9px -11px -9px -4px}.ib{width:46px;height:46px}.tc{margin-top:-34px}.pl[style*="480px"]{top:398px!important}.zy{top:392px!important}'
TINY = '.plate{font-size:15px;height:32px}.plate .sc{font-size:19px}.clm2{font-size:16px}.clm2 b{font-size:18px}.k{font-size:13px}.pot{font-size:16px}.b{font-size:16px;letter-spacing:.02em}.b small{font-size:14px}.clk,.ch_{font-size:17px}.yt{font-size:23px}.ib{width:54px;height:54px}'
BIG = """.pl:not([style*="480px"]) .plate{font-size:15.5px;height:34px;gap:4px;padding:0 5px 1px 3px}.pl:not([style*="480px"]) .plate .sc{font-size:21px}.pl:not([style*="480px"]) .cnt{font-size:15px;padding:1px 5px}.pl:not([style*="480px"]) .no{width:19px;height:19px;font-size:12px}.pl:not([style*="480px"]) .plate :is(.bt,.crown){width:15px}
.pl[style*="480px"]{top:428px!important}.zy{top:428px!important}.clm2{font-size:18px}.clm2 b{font-size:21px}.tc{margin-top:0}.tc .pot{font-size:18px}.hand .cd{width:98px;height:142px;margin:0 -17px}.hand .cd .r{font-size:32px}.hand .cd .s{font-size:48px}.hand .cd.jk .r{font-size:17px}"""
HC = '.felt{filter:saturate(.6) brightness(.5)}.pot{background:#000}'
NAMES = '.plate .n{max-width:none}.pl:not([style*="480px"]) .plate{flex-wrap:wrap;width:126px;height:46px;gap:0 5px;align-content:center;padding:0 5px 3px 5px}.pl:not([style*="480px"]) .plate .n{flex:1 1 calc(100% - 44px);min-width:0;overflow:hidden;text-overflow:ellipsis}.pl:not([style*="480px"]) .plate .sc{margin-left:23px}'

def screen(cam, m, bar, opt='a', over='', on='', look='jazz', **k):
    fn = OPT[opt][0]
    return f'<div class="ph {m.cls}">{pg.top(m, on)}<div class="room">{fn(cam, m, look, **k)}</div>{pg.hand(m)}<div class="bar_">{bar}</div>{over}</div>'
def page(cap, body, opt='a', extra=''): return pg.page(cap, body).replace('</style>', BASE + OPT[opt][1] + extra + '</style>', 1)
def save(name, h):
    miss = set(re.findall(r'url\(#([^)]+)\)', h)) - set(re.findall(r'\bid="([^"]+)"', h)); assert not miss, (name, miss)
    open(os.path.join(ph.BASE, 'out', f'cp-{name}.dc.html'), 'w').write(h); print('cp-' + name, flush=True)

if __name__ == '__main__':
    cam = Cam(**CAMP); want = sys.argv[1:]; M = {k.split('-')[0]: (k, *v) for k, v in gs.MOMENTS.items()}
    if not want or 'options' in want:
        for o in OPT:
            for n, suf, what in (('1', '', 'your turn'), ('13', '-caught', 'caught bluffing')): save(f'opt-{o}{suf}', page(f'{OPT[o][2]}: {what}', screen(cam, M[n][2], pg.BARS[n], o), o))
    for n, (k, cap, m) in M.items():
        if not want or 'set' in want or n in want: save(k, page(cap, screen(cam, m, pg.BARS[n], over=pg.overs(n, m))))
    for k in ('speakeasy', 'train', 'herringbone'):
        for n in ('1', '13'):
            if not want or k in want: save(f'{k}-{M[n][0]}', page(M[n][1], screen(cam, M[n][2], pg.BARS[n], look=k)))
    import missing as mi                                                         # reading aids and small phones, as for the whole table
    you = lambda m=None, bar=pg.MINE: screen(cam, m or mi.YOURS(), bar)
    def contrast():
        m = mi.YOURS(); b, d = mi.plain_room(cam, 'hc', m)
        return screen(cam, m, pg.MINE.replace('#5A4630', '#777').replace('#EBCB8B', '#FFD97A'), svg=f'<svg class="scene" width="980" height="740" viewBox="0 0 980 740" aria-hidden="true"><defs>{d}</defs>{sc.unlay(b)}</svg>')
    for k, cap, fn, x, w, h in (('small', 'Compact on a small phone, 375 × 667', you, SHORT % .9617, 375, 667), ('smallest', 'Compact on the smallest phone, 320 × 568', you, SHORT % .8206 + TINY, 320, 568),
                                ('large', 'Compact, text size: Larger', you, mi.BIGP + BIG, 390, 844), ('contrast', 'Compact, high contrast', contrast, mi.HC + HC, 390, 844),
                                ('names', 'Compact, names of 20 letters', lambda: you(mi.longm('L'), pg.bar_says("Alexandrina Winterly's turn", pg.dots('They can call Bartholomeus Janssen, or play'))), mi.NAMES + NAMES, 390, 844)):
        if not want or k in want or 'aids' in want: save(k, mi.phone_page(cap, fn(), w, h, BASE + A + x)[0])
