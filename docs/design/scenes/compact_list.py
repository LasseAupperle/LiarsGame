"""The compact table on phones, option C as chosen: a list with everyone's played cards in their own row, in every moment of play and in all four room looks.
Usage: python3 compact_list.py [moment numbers | rooms | aids | more | side]  ->  out/cl-<name>.dc.html. The parts (cards, table card, sizes) come from compact.py."""
import sys, re
from urllib.parse import quote
import compact as cp, game_screen as gs, phone_game as pg, phone as ph, missing as mi
from compact import turned, back, words, tcard, C

svgbg = lambda w, h, x: f'url("data:image/svg+xml,{quote(f"""<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}' viewBox='0 0 {w} {h}'>{x}</svg>""")}")'
folds = ("<defs><linearGradient id='f'><stop offset='0' stop-color='#C77BA8' stop-opacity='0'/><stop offset='.42' stop-color='#C77BA8' stop-opacity='.075'/><stop offset='.7' stop-color='#C77BA8' stop-opacity='.02'/><stop offset='1' stop-color='#C77BA8' stop-opacity='0'/></linearGradient></defs>"
         "<rect width='78' height='10' fill='url(#f)'/><rect x='78' width='52' height='10' fill='url(#f)'/>")
brick = "<path d='M0 0H56M0 22H56M0 44H56M14 0V22M42 22V44' stroke='#E7B08E' stroke-opacity='.085' stroke-width='1.6' fill='none'/>"
panel = "<path d='M9 12H121V118H9Z M17 20H113V110H17Z' stroke='#E3B765' stroke-opacity='.1' stroke-width='1.2' fill='none'/>"
herring = "<path d='M0 20L20 0L40 20M0 40L20 20L40 40M0 60L20 40L40 60M0 80L20 60L40 80' stroke='#D9C08A' stroke-opacity='.085' stroke-width='1.4' fill='none'/>"
WALL = {'jazz': ('#26101F', '#150A12', svgbg(130, 10, folds)), 'speakeasy': ('#2A150F', '#150B09', svgbg(56, 44, brick)),      # each room's own wall, very soft, behind the list
        'train': ('#101A30', '#0C0D18', svgbg(130, 130, panel)), 'herringbone': ('#0E2424', '#0B1313', svgbg(40, 80, herring))}
def wall(look):
    a, b, p = WALL[look]; return f'.room{{background:{p},linear-gradient({a},{b} 82%)!important}}'

def rows(m):
    o = ''; ps = [*m.order, *m.out]
    for i, p in enumerate(ps):
        name, score, left, n = p; play = p in m.order; last = name == m.last; g = m.gain.get(name); shown = last and m.reveal
        note = f'<small>{left} cards</small>' if play and name != 'You' and not shown and left else '' if play else f'<small>{n}</small>'
        if m.offline == name: note = '<small class="bad">1:42</small>'
        cards = '' if not play or not n else turned(m) if shown else back(n, last)
        if last and not m.reveal: what = f'<span class="cw">{"claim" if name == "You" else "claims"} <b>{words(m)[1]}</b></span>'
        elif shown: what = f'<span class="cw vd {"" if not m.verdict else "bad" if m.gain[name] < 0 else "good"}">{m.verdict or f"claimed <b>{words(m)[1]}</b>"}</span>'
        else: what = f'<div class=bar><i style="width:{m.pct(score)}%"></i></div>'
        far = m.spot and name not in m.spot
        o += (f'<div class="rw{" on" if name == m.turn else ""}{" hl" if last else ""}{" off_" if far else ""}{"" if play else " dim"}">{f"<b class=no>{i + 1}</b>" if play else "<b class=no style=border-style:dashed>–</b>"}{gs.who(name, name in m.bots, name == m.offline, 44)}'
              f'<div class="g"><div class="sn{" yo" if name == "You" else ""}"><span class="nm">{name}</span>{ph.CROWN if name in m.leads else ""}{note}</div>{what}</div><span class="rc">{cards}</span>'
              + (f'<span class="gn {"up" if g > 0 else "dn"}">{"+" if g > 0 else "−"}{abs(g)}</span>' if g else '') + f'<span class="pts_">{score}</span>' + ('<div class="liar">Liar!</div>' if last and m.called else '') + '</div>')
    card = tcard(m)
    pot = re.search(r'<span class="pot">.*?</span>', card)[0]
    card = card.replace(pot, f'<span class="pg_">{pot}<small>{m.goal}</small></span>')
    say = f'<div class="nw">{gs.msg(*m.bubble, m.bubble[0] in m.bots)}</div>' if m.bubble else ''                  # the newest message, for a moment, under the list
    return f'<div class="tcb{" off_" if m.spot else ""}">{card}</div><div class="rws">{o}</div>{say}'

L = C + '\n'.join(l for l in gs.CSS.split('\n') if l.startswith(('.mr', '.sn', '.sr'))) + """
.rw{position:relative;background:rgba(14,7,9,.42)}.rw.on{background:rgba(201,161,90,.2)}.rw .sn{display:flex;align-items:center;gap:6px;white-space:nowrap}.rw .sn small{margin:0;font-size:13px}.nm{overflow:hidden;text-overflow:ellipsis;min-width:0}.rw .av{flex:none}.rw .pts_{font:700 26px 'Playfair Display',serif;color:#EFE3CC;text-align:right}.rw.dim>.g,.rw.dim>.av{opacity:.75}
.off_{filter:brightness(.4) saturate(.7)}.cw.good{color:#A6E3A8}.cw.vd{white-space:normal;line-height:1.2;font-weight:600}.rw .liar{left:300px;top:76%;font-size:23px;z-index:4}.rw:has(.liar){z-index:3}.rw small.bad{color:#FF9A8A}.rw.on .bar{background:rgba(0,0,0,.38)}.rc .tur .rvs{gap:4px}.rc .rvs .cd+.cd+.cd,.rc .rvs:has(.cd:nth-child(3)) .cd+.cd{margin-left:-13px}.rc .rvs .jk .r{font-size:9px}
.pg_{margin-left:auto;display:flex;flex-direction:column;align-items:flex-end;gap:5px}.pg_ .pot{margin:0!important}.pg_ small{font-size:12.5px;color:#EAD6B6}.tcb .tc{width:auto;margin:0!important;align-items:center}.tcb .pg_{display:flex!important;align-items:flex-end!important}.pg_ .pot,.pg_ small{align-self:flex-end!important}
.rd{margin-right:9px}.nw{position:absolute;left:14px;right:14px;top:447px;z-index:1}.nw .m{font-size:14px}.nw .mr{align-items:flex-end}.gone .room{top:100px}.gone .rws,.gone .tcb{filter:saturate(.35) brightness(.6)}.liar{z-index:4}
"""
NOTE = 'left:14px;right:14px;top:500px'                                          # a message stands under the list, where the newest chat message is: it never covers the table card
MENUTOP = lambda t: re.sub(r'<button class="ib[^>]*aria-label="Standings".*?</button>', '', t, flags=re.S)       # the list is the standings, so that button is not needed
def screen(m, bar, over='', on=''): return f'<div class="ph {m.cls}">{MENUTOP(pg.top(m, on))}<div class="room">{rows(m)}</div>{pg.hand(m)}<div class="bar_">{bar}</div>{over}</div>'
def css(look='jazz', x=''): return cp.BASE + L + wall(look) + x
def page(cap, body, look='jazz', x='', w=390, h=844): return mi.phone_page(cap, body, w, h, css(look, x))[0]
def save(name, h):
    miss = set(re.findall(r'url\(#([^)]+)\)', h)) - set(re.findall(r'\bid="([^"]+)"', h)); assert not miss, miss
    open(f'{ph.BASE}/out/cl-{name}.dc.html', 'w').write(h); print('cl-' + name, flush=True)

SHORT = '.ph{height:694px;zoom:%s;clip-path:inset(0)}.tcb{height:72px}.tcb .cd.sm{width:42px;height:58px}.rws{top:73px}.rw{height:69px}.rc .cd.bk{width:35px;height:49px}.hand .cd{width:84px;height:121px;margin:0 -12px}.hand{bottom:92px}.eye{height:54px;width:54px;margin:-9px -11px -9px -4px}.ib{width:46px;height:46px}'
TINY = '.ib{width:54px;height:54px}.rw .sn{font-size:18.5px}.rw .sn small,.pg_ small{font-size:15px}.cw,.cw b{font-size:16px!important}.k{font-size:13px}.pot{font-size:16px!important}.b{font-size:16px;letter-spacing:.02em}.b small{font-size:14.5px}.clk,.ch_{font-size:17px}.yt{font-size:23px}.rw .no{width:21px;height:21px;font-size:13px}'
BIG = '.rw .sn{font-size:21px}.rw .sn small{font-size:16px}.cw{font-size:17px!important}.cw b{font-size:18px}.rw .pts_{font-size:31px!important;width:38px}.rw .no{width:22px;height:22px;font-size:14px}.q{font-size:31px}.tcb .pot{font-size:18px}.pg_ small{font-size:15px}.hand .cd{width:98px;height:142px;margin:0 -17px}.hand .cd .r{font-size:32px}.hand .cd .s{font-size:48px}.hand .cd.jk .r{font-size:17px}'
HC = '.room{background:#000!important}.tcb{background:#000;border-bottom:2px solid #FFD97A}.rw{background:#000;border-bottom:1.5px solid #8A8A8A}.rw.on{background:#33290F;box-shadow:inset 5px 0 0 #FFD97A}.pot{background:#000}.rw .sn small,.pg_ small,.rw .pts_{color:#fff}.pc.old{opacity:.85}.bar{background:#444}.bar i{background:#FFD97A}'
def aside(m, bar, over='', on=''):
    """On its side: the list on the left; the code, your cards and the buttons on the right."""
    top = f'<div class="pnt"><span class="code"><b>K7Q2X</b></span>{mi.ICS(*mi.ALLI[1:])}</div>'
    if on: top = mi.lit(top)
    return f'<div class="ph {m.cls}"><div class="room">{rows(m)}</div><div class="pn">{top}<div class="hw">{pg.hand(m)}</div><div class="pnb">{bar}</div></div>{over}</div>'
SMALL = '.rc .pc:has(.cd:nth-child(4)) .cd+.cd{margin-left:-19px!important}.gone .yt,.gone .gap{display:none}.gone .pnb .ch_{text-align:left;margin-right:auto!important}.pnb .row{gap:5px!important}.yt{font-size:17px!important}.pnb .ch_{font-size:13px}.pnb .eye{margin:0 -9px 0 -13px!important}.rw .crown{width:15px;flex:none}.rw{gap:7px!important;padding:0 9px 0 8px!important}.rw .av{--f:36px}.rw .sn{font-size:15px!important;gap:5px}.rw .sn small{font-size:12px}.cw{font-size:13px!important}.cw b{font-size:13.5px!important}.rc .cd.bk{width:25px!important;height:36px!important;margin:0 -2px}.rc .rvs .cd{width:29px!important;height:42px!important}.rc .rv .r{font-size:12px}.rc .rv .s{font-size:14px!important}.rw .pts_{font-size:22px!important;width:26px!important}.pg_{gap:1px!important}.tcb .pot{font-size:13px!important;padding:2px 9px 3px!important}.pg_ small{font-size:11.5px}'
def ASIDE(w, h):
    """Sizes for a phone on its side, w x h: the table card and four rows fill the height exactly."""
    s = h < 350; p = 262 if s else 300; t = 52 if s else 63; r = (h - t)//4; cw, ch, b = (56, 80, 45) if s else (62, 90, 50)
    side = mi.SIDE[mi.SIDE.index('.pn{'):]
    return side + (f'.ph{{width:{w}px;height:{h}px}}.room{{position:absolute;left:0;top:0;bottom:0;right:auto;width:{w - p}px;height:auto;overflow:hidden}}.tcb{{height:{t}px;box-sizing:border-box;padding:0 14px}}.tcb .cd.sm{{width:{34 if s else 40}px;height:{44 if s else 53}px}}.tcb .cd.sm .r{{font-size:15px}}.tcb .cd.sm .s{{font-size:20px}}{'.tcb .k{display:none}' if s else ''}.q{{font-size:25px}}'
        f'.rws{{top:{t}px}}.rw{{height:{r}px;gap:9px;padding:0 12px 0 10px}}.rw .sn{{font-size:16px}}.rw .bar{{width:76px}}.rc .cd.bk{{width:33px;height:46px}}.rc .rvs .cd{{width:36px;height:50px}}.rc .rv .s{{font-size:18px}}.rw .pts_{{font-size:24px;width:29px}}.rw .liar{{left:auto;right:44px;top:62%;font-size:20px}}.nw{{display:none}}'
        f'.pn .show{{left:50%;top:50%;bottom:auto;transform:translate(-50%,-50%)}}.gone .room{{top:0}}.lost{{left:auto;right:0;width:{p - 1}px;top:{44 if s else 48}px;height:32px;border-top:0;font-size:13px}}.gone .hw{{padding-top:30px}}.two_{{font-size:11.5px;line-height:1.25;white-space:nowrap}}.gone .pnb .row{{gap:6px}}.pn{{width:{p - 1}px}}.pnt{{height:{44 if s else 48}px}}.hw{{position:absolute;left:0;right:0;top:{44 if s else 48}px;bottom:{2*b + (42 if s else 56)}px;display:flex;align-items:center;justify-content:center;padding-top:{4 if s else 8}px}}.pn .hand{{position:static;padding:0}}.pn .hand .cd{{width:{cw}px;height:{ch}px;margin:0 -7px}}.pn .hand .cd .r{{font-size:20px;top:5px;left:7px}}.pn .hand .cd .s{{font-size:29px;padding-top:8px}}.pn .hand .jk .r{{font-size:12px}}'
        f'{SMALL if s else ''}.pnb{{bottom:{6 if s else 12}px}}.pnb .row{{height:{30 if s else 38}px;padding:0}}.pnb{{left:12px;right:12px}}.bts{{gap:6px;padding:0}}.bts .b{{flex:none;height:{b}px;width:100%}}.b{{font-size:13.5px}}.b small{{margin-top:1px}}')
def NOTE_S(w, h): return f'right:10px;width:{242 if h < 350 else 280}px;top:{45 if h < 350 else 52}px'                   # a message: one line, between the menu button and your cards
ONEL = '.toast{align-items:center;padding:0 0 0 10px;gap:7px}.toast b{font-size:15.5px;letter-spacing:-.01em;line-height:1.1;white-space:normal;text-wrap:wrap}.toast .g{flex:1;min-width:0}.toast b,.toast>svg,.toast .i{margin:0}.toast .i{width:44px;height:44px}.pn .hw{padding-top:35px}'
NAMES = '.rw .sn{display:block;font-size:16px;line-height:1.15;white-space:normal}.rw .sn small{display:block;margin-top:1px}.rw .crown{margin-left:6px}.cw{margin-top:1px}.rw .bar{margin-top:5px}'

if __name__ == '__main__':
    want = sys.argv[1:]; M = {k.split('-')[0]: (k, *v) for k, v in gs.MOMENTS.items()}; do = lambda *k: not want or any(x in want for x in k)
    for n, (k, cap, m) in M.items():
        if do(n): save(k, page(cap, screen(m, pg.BARS[n], pg.overs(n, m))))
    if do('side'):
        S1, S2 = (667, 375), (568, 320); sp = lambda k, cap, body, wh, x='', look='jazz': save(k, page(cap, body, look, ASIDE(*wh) + x, *wh))
        sp('30-side', '30 · Small phone on its side, 667 × 375', aside(M['1'][2], pg.BARS['1']), S1)
        sp('31-side-small', '31 · Smallest phone on its side, 568 × 320', aside(M['1'][2], pg.BARS['1']), S2)
        sp('32-side-caught', '32 · On its side: caught bluffing, new scores', aside(M['13'][2], pg.BARS['13'], ''), S1)
        sp('33-side-host', '33 · On its side: a message', aside(gs.first(sel=(), bubble=None), pg.BARS['2'], mi.toast(NOTE_S(*S2), 'host', 'You are the host now', ''), 'more'), S2, ONEL)
        sp('35-side-caught-small', '35 · Smallest phone on its side: caught bluffing', aside(M['13'][2], pg.BARS['13'], ''), S2)
        sp('36-side-offline', '36 · Smallest phone on its side: you are offline', aside(M['10'][2], pg.BARS['10'], pg.overs('10', M['10'][2])), S2)
        far = mi.longm()
        sp('34-side-names', '34 · On its side: names of 20 letters', aside(far, pg.BARS['1']), S2, NAMES + '.rw .sn{font-size:13.5px!important;line-height:1.1;letter-spacing:-.025em}.rw .sn small{line-height:1.15;margin:0}.rw .crown{margin-left:3px;width:13px}.rw .bar{margin-top:3px}.cw{margin-top:0;line-height:1.15}')
    for look in ('speakeasy', 'train', 'herringbone'):
        for n in M:
            if do('rooms', look): save(f'{look}-{M[n][0]}', page(M[n][1], screen(M[n][2], pg.BARS[n], pg.overs(n, M[n][2])), look))
    you = lambda m=None, bar=pg.MINE: screen(m or mi.YOURS(), bar)
    if do('more'):
        save('19-chat', page('19 · Chat open', screen(gs.first(sel=()), pg.MINE, pg.chat_sheet(), 'chat')))
        three = [('Q', '♠', '', True), ('K', '♦', 'red', False), ('JKR', '★', 'jk', True)]; src = M['13'][2]
        m3 = gs.Moment(**{**gs.CALLED, 'order': [('Max', 12, 4, 1), ('Sanne', 7, 2, 3), ('You', 13, 5, 0), ('Ada', 7, 5, 0)]}, reveal=three, verdict='Caught bluffing', gain=src.gain, slump=('Sanne',), newpot=2)
        save('20-three-cards', page('20 · Three cards turned over', screen(m3, pg.BARS['13'])))
        save('21-ask', page('21 · Asking before a Liar call', screen(gs.first(sel=(), bubble=None), pg.BARS['2'], pg.DIM + mi.dialog('Call Liar on Sanne?', '<p>Sanne claims <b>2 Queens</b>.<br>Right: <b>+4</b> for you. Wrong: <b>−1</b>.</p>' + mi.two(mi.btn('lin', 'Not yet'), mi.btn('red2', 'Call Liar')), 'top:62%', mi.fig('Sanne')))))
        save('22-menu', page('22 · Menu in the game, host', screen(M['9'][2], pg.BARS['9'], mi.DM + mi.menusheet(), 'more')))
    if do('more'): save('24-tap', page('24 · The host taps a player', screen(gs.first(sel=(), bubble=None), pg.BARS['2'], mi.DM + mi.sheet('Sanne', f'<button class="it">{mi.I["host"]}Make Sanne the host</button><button class="it r">{mi.I["out"]}Remove from the table</button>', fig_=mi.fig('Sanne')))))
    if do('more'):
        gone = gs.Moment([('Sanne', 8, 3, 2), ('You', 9, 5, 0), ('Ada', 6, 5, 0)], 'You', 'Sanne', sel=())
        save('25-message', page('25 · A message during the game', screen(gone, pg.BARS['2'], mi.toast(NOTE, mi.I['out'], 'Max was removed', 'They can come back in 10 minutes.'))))
        save('26-message-four', page('26 · A message, four players', screen(gs.first(sel=(), bubble=None), pg.BARS['2'], mi.toast(NOTE, 'host', 'Sanne is the host now', 'They can make you the host again.'))))
    if do('more'):
        far = mi.longm(); far.sel = (); save('28-message-long', page('28 · A message with a name of 20 letters', screen(far, pg.BARS['2'], mi.toast(NOTE, 'host', mi.LONG['Sanne'] + ' is the host now', 'They can make you the host again.')), 'jazz', NAMES))
    if do('more'): save('29-made-host', page('29 · Another player made you the host', screen(gs.first(sel=(), bubble=None), pg.BARS['2'], mi.toast(NOTE, 'host', 'You are the host now', 'Max made you the host. The tools are in the ⋯ menu.'), 'more')))
    if do('more'): save('27-message-small', page('27 · A message on a small phone, 375 × 667', screen(gs.first(sel=(), bubble=None), pg.BARS['2'], mi.toast(NOTE.replace('500px', '409px'), 'host', 'Sanne is the host now', '')), 'jazz', SHORT % .9617 + '.toast{align-items:center;padding:2px 4px 2px 14px}.toast b,.toast>svg,.toast .i{margin:0}.toast .i{width:46px;height:46px}', 375, 667))        # no room for two lines: only the first
    if do('more'): save('23-settings', page('23 · Settings: display, Compact chosen', mi.setpage(0, mi.DISPLAY.replace(mi.TABLESET, mi.sgs(*mi.TABLESET_, 1)))))
    for k, cap, fn, x, w, h in (('small', 'Small phone, 375 × 667', you, SHORT % .9617, 375, 667), ('smallest', 'Smallest phone, 320 × 568', you, SHORT % .8206 + TINY, 320, 568), ('large', 'Text size: Larger', you, mi.BIGP + BIG, 390, 844),
                                ('contrast', 'High contrast', lambda: you(bar=pg.MINE.replace('#5A4630', '#777').replace('#EBCB8B', '#FFD97A')), mi.HC + HC, 390, 844),
                                ('names', 'Names of 20 letters', lambda: you(mi.longm('L'), pg.bar_says("Alexandrina Winterly's turn", pg.dots('They can call Bartholomeus Janssen, or play'), eye=True)), NAMES, 390, 844)):
        if do('aids', k): save(k, page(cap, fn(), 'jazz', x, w, h))
