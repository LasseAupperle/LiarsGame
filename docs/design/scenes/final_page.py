"""Write the four clean 'Final looks' boards (no design notes) into out/final-*.dc.html.
The jazz club comes from its published board (round 9) plus the fixes below; the others are regenerated.
Usage: python3 final_page.py [published fd-jazz.dc.html, default source/fd-jazz-r9.dc.html]"""
import os, sys, re, importlib
BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE, 'lib')); sys.path.insert(0, BASE)
from scene import *  # noqa
import jazzband

GUEST = (-4.12, 2.34)                                                         # x, z of the guest by the café table

def jazz(src, live=False):
    """The jazz club; parts that can move are marked with lay(). live: for the moving version (shadows on layers of their own)."""
    s = open(src).read()
    f0 = s.index('<div class="fr"><div class="cap">R9 · fixes')
    end = s.index('\n</div>\n</x-dc>')
    fr = s[f0:end]
    assert fr.endswith('</div>')
    fr = fr[:-len('</div>')]                           # drop the row wrapper's closing tag
    fr = fr.replace('<div class="cap">R9 · fixes</div>', '<div class="cap">Jazz club</div>', 1)
    fr = fr.replace('Jazz club · round 9', 'Jazz club', 1)
    fr = re.sub(r'<div class="camnote">.*?</div>', '', fr, count=1, flags=re.S)
    # final-looks fixes on top of round 9 (the jazz scene has no generator of its own):
    # J1 the waiter stands clear of the bassist
    old_w = '<svg x="195" y="132" width="90" height="180" viewBox="0 0 100 200" overflow="visible">'
    assert fr.count(old_w) == 1
    fr = fr.replace(old_w, '<svg x="187.5" y="120" width="85" height="170" viewBox="0 0 100 200" overflow="visible">')
    # J2/J3 the bar guests use the current figure art (drink held in a visible hand, rim on the lit side)
    for x0, kind in (('740', 'suit'),):
        m = re.search(r'<svg x="' + x0 + r'(\.\d+)?" y="[\d.]+" width="[\d.]+" height="[\d.]+" viewBox="0 0 100 200"[^>]*>', fr)
        e = fr.index('</svg>', m.end())
        fr = fr[:m.end()] + person_art(kind, 'r9', rim='#C49A6C') + fr[e:]
    # D13 less crowding at the bar: she stands on the empty side now, behind the café table, with its lamp on her glass side
    m = re.search(r'<svg x="674(\.\d+)?" y="[\d.]+"[^>]*>', fr); e = fr.index('</svg>', m.end()) + 6
    fr = fr[:m.start()] + fr[e:]
    a = '<polygon points="216.7,321.6 218.2,318.3'                              # the chair's shadow: the café table starts here
    assert fr.count(a) == 1
    cam = Cam(**CAMP)
    fr = fr.replace(a, blob(cam, 'r9', *GUEST, .3, .55) + standing(cam, 'r9', *GUEST, 'flapper', 1.68, rim='#D9A860', live='band') + a)
    # H8 the waiter too: jointed arms, a hand under his tray, shoes
    m = re.search(r'<svg x="187\.5" y="120" width="85"[^>]*>', fr)
    fr = fr[:m.end()] + person_art('waiter', 'r9', rim='#E8B070') + fr[fr.index('</svg>', m.end()):]
    # T10/T11/T13 shared fixes, taken from the current library so all four looks stay identical
    cam = Cam(**CAMP)
    def between(a, b, new):
        assert fr.count(a) == 1 and fr.count(b) == 1, (fr.count(a), fr.count(b), a[:60])
        i, j = fr.index(a), fr.index(b)
        assert i < j
        return fr[:i] + new + fr[j:]
    order = sorted(['far', 'left', 'right'], key=lambda k: -cam.depth(*SEATS_BEHIND[k]))
    x, y, s_ = place_at(cam, order[0])                                        # opponents: outline in one path
    first = chair_back(x + s_ / 2, y, s_, 'r9', cam.pt(SEATS_BEHIND[order[0]][0], .47, SEATS_BEHIND[order[0]][2])[1], s_ * .86)
    ped = pedestal(cam, 'r9'); ped = ped[:ped.index('/>') + 2]                # its first shape marks where the players end
    fr = between(first, ped, ''.join(seated_player(cam, 'r9', k) for k in order if k in SEATED))
    fns = (p3.rrect, p3.rrect_pts, p3.rrect_front_band); keep = [f.__defaults__ for f in fns]
    for f in fns: f.__defaults__ = (10,)                                      # the source still has the table with coarse corners: that text is looked up
    old = p3.poker_table(cam, 'r9', TAB['a'], TAB['b'], TAB['r'], TY, felt=('#80293A', '#561A26', '#36101A'))
    for f, d in zip(fns, keep): f.__defaults__ = d
    table = p3.poker_table(cam, 'r9', TAB['a'], TAB['b'], TAB['r'], TY, felt=('#80293A', '#561A26', '#36101A'))
    tx, ty = cam.pt(0, TY, 0)
    glow = f'<ellipse cx="{tx:.0f}" cy="{ty:.0f}" rx="330" ry="150" fill="url(#r9tablelamp)"/>'
    fr = between(old, glow, p3.table_base(cam, TAB['a'], TAB['b'], TAB['r'], TY) + table + rail_props(cam, 'r9'))                 # drinks and chips stand on the rail
    fr, n = re.subn(r'<line x1="([\d.]+)" y1="[\d.]+" x2="[\d.]+" y2="([\d.]+)" stroke="url\(#r9cordfade\)"[^>]*/>',
                    lambda m: p3.cord('r9', float(m[1]), float(m[2]) + 1.5, 1.4), fr)
    assert n == 2
    fr = redraw_glasses(fr, cam)
    you = '110 94 110 124 Z" fill="#0B0607" stroke="#D4A93E"'
    i = fr.index(you, fr.index('<svg class="scene"'))                         # the figure in the scene, not the sidebar avatar
    assert you not in fr[i + 1:]
    i = fr.rindex('<path d="', 0, i); e = fr.index('fill="#0B0607"', i)
    fr = fr[:i] + f'<path d="{YOU_BODY}" ' + fr[e:]                                     # shoulders and arms down to the elbows
    fr, n = re.subn(r'<clipPath id="r9youclip">.*?</clipPath><g clip-path="url\(#r9youclip\)">(.*?</svg>)<rect [^>]*/></g>', r'\1', fr, flags=re.S)
    assert n == 1                                                             # nothing cuts the figure off any more
    i = fr.index('<rect x="51" y="62" width="18" height="22" fill="#0B0607"/>', fr.index(YOU_BODY)); fr = fr[:i] + neck_flat('#D4A93E', 2.5) + fr[i + 59:]
    if 'you' in SLUMP:                                                        # your head hangs after a wrong call
        i = fr.index('<ellipse', fr.index(YOU_BODY)); e = fr.index('</svg>', i); fr = fr[:i] + bow('you', fr[i:e]) + fr[e:]
    # S10/S11 the barman and every head rim follow the library too
    bar = [m for m in re.finditer(r'<svg x="865\.8"[^>]*viewBox="0 0 100 200"[^>]*>', fr)]
    assert len(bar) == 2
    for m, art in reversed(list(zip(bar, barman_art('r9', 85)))):
        fr = fr[:m.end()] + art + fr[fr.index('</svg>', m.end()):]
    # ... and he stands in a gap behind the counter instead of being cut by it
    top = '<polygon points="931.4,347.6 1073.1,347.6 863.9,185.6 773.0,185.6" fill="#3A1E10" />'
    assert fr.count(top) == 1
    n0, n1 = cam.pt(3.55, 1.11, .24), cam.pt(3.55, 1.11, 3.0)
    fr = fr.replace(top, poly([(931.4, 347.6), n0, n1, (773.0, 185.6)], '#3A1E10')
                    + f'<polyline points="{P([n0, n1])}" fill="none" stroke="#8A5A34" stroke-opacity=".6" stroke-width="1"/>')
    first_bar = re.search(r'<svg x="865\.8"', fr).start()
    fr = fr[:first_bar] + bar_gap(cam, 'r9', 3.95, 3.55, 1.11, .24, 3.0) + fr[first_bar:]
    # J4-J7 band, instruments, piano, bar shelves and register come from lib/jazzband.py
    shadows, players = jazzband.band(cam, 'r9', live)
    a, b = '<g opacity="0.5" filter="url(#r9softsh)">', '<polygon points="-168.3,255.2 1148.3,255.2'                       # their shadows on the curtain
    fr = between(a, b, shadows)
    a, b = '<polygon points="298.9,229.1', '<rect x="418" y="119" width="2.4"'                                        # contact shadows + four figures, up to the microphone
    fr = between(a, b, players)
    a, b = '<circle cx="743" cy="142" r="49" fill="url(#r9candle)"/>', '<polygon points="-168.3,287.1 1148.3,287.1'       # old candelabra
    fr = between(a, b, '')
    a, b = '<polygon points="1046.7,278.7 875.8,161.2', '<polygon points="1008.6,274.8'                               # shelves; the mirror's streaks go behind the bottles
    fr = between(a, b, '')
    a = '<circle cx="882.1" cy="69.8" r="43.0" fill="url(#r9neonglow)"/>'
    assert fr.count(a) == 1
    fr = fr.replace(a, jazzband.bar_shelves(cam, 'r9') + a)
    i = fr.index('<g><path d="M796.2 195.3'); e = fr.index('</g>', i) + 4
    fr = fr[:i] + fr[e:]
    a = '<ellipse cx="906.8" cy="290.8"'                                      # first glass on the counter: they stand in front of the register
    assert fr.count(a) == 1
    fr = fr.replace(a, jazzband.cash_register(cam, 'r9') + a)
    fr = jazz_marks(fr, cam)
    html, _ = board_html([fr], 'Jazz club')
    return html

def redraw_glasses(fr, cam):
    """The drinks on the bar and the guest table are still flat in the source: same spots, current glasses."""
    E, n = r'[^>]*/>', '([\\d.]+)'
    foot = rf'<ellipse cx="{n}" cy="{n}" rx="{n}" ry="[\d.]+" fill="#CFE3E0" opacity="\.5"/><line{E}<path{E}<path{E}'
    at = lambda y: .55 if y > 300 else max(.4, .4 + (y - 215) / 1000)         # further away you look flatter over the counter
    fr, a = re.subn(foot + rf'<ellipse{E}<circle{E}<path{E}', lambda m: p3.glass_coupe(float(m[1]), float(m[2]), float(m[3]) / .0385, e=at(float(m[2]))), fr)
    fr, b = re.subn(foot + rf'<line{E}<circle{E}<path{E}', '', fr)                       # the one in front of the cash register is gone (D13)
    fr, c = re.subn(rf'<path d="M{n} {n} L[\d.]+ [\d.]+ L[\d.]+ [\d.]+ L{n} {n}Z" fill="#CFE3E0" opacity="\.25"/><path{E}<rect{E}<line{E}',
                    lambda m: p3.glass_highball((float(m[1]) + float(m[3])) / 2, float(m[2]), (float(m[3]) - float(m[1])) / .0675, e=at(float(m[2]))), fr)
    print('glasses redrawn', a, b, c)
    return fr

def jazz_marks(fr, cam):
    """Mark what can move besides the band: lights, flames, staff and guests, and the hanging lamps."""
    def mark(a, b, cls, box, origin=None, art=lambda q: q):                     # from a up to (not including) b
        nonlocal fr
        assert fr.count(a) == 1, (fr.count(a), a)
        i = fr.index(a); j = fr.index(b, i + len(a))
        fr = fr[:i] + lay(cls, art(fr[i:j]), box, origin) + fr[j:]
    a = '<ellipse cx="490" cy="119" rx="520" ry="160"'
    mark(a, '<', 'spots', None)
    m = re.search(r'<circle cx="(\d+)" cy="250" r="7" fill="url\(#r9glow\)"/>', fr)       # footlights: one weak old row of bulbs
    mark(m[0], '<rect width="980" height="297"', 'foots', (110, 240, 860, 260))
    a = '<circle cx="137" cy="261" r="94" fill="url(#r9candle)"/>'                 # the little lamp on the guest table
    mark(a, '<', 'pool p1', (43, 167, 231, 355))
    mark('<ellipse cx="137" cy="263" rx="1.3" ry="3.3"', '<', '', (129, 253, 145, 271), art=lambda q: turn(q, 137, 266.3, 'flame f2'))
    a = '<circle cx="882.1" cy="69.8" r="43.0" fill="url(#r9neonglow)"/>'
    mark(a, '<defs><linearGradient id="r9gap"', 'neon', (834, 22, 930, 118))
    for x, w, h, cls in (('187.5', 85, 170, 'band butler'), ('740.0', 110.8, 221.7, 'band'), ('865.8', 102.8, 205.7, 'band'), ('865.8', 102.8, 205.7, 'band')):
        m = next(m for m in re.finditer(rf'<svg x="{re.escape(x)}[\d.]*" y="([\d.]+)" width="{w}"[^>]*viewBox="0 0 100 200"[^>]*>', fr) if fr[m.start() - 3:m.start()] != '-->')
        e = fr.index('</svg>', m.end()) + 6; x_, y_ = float(re.match(r'<svg x="([\d.]+)', m[0])[1]), float(m[1])
        fr = fr[:m.start()] + lay(cls, fr[m.start():e], (x_ - w*.3, y_ - h*.08, x_ + w*1.3, y_ + h*1.04)) + fr[e:]
    a = '<circle cx="387" cy="155" r="2.3"'                                        # specks of dust in the stage light
    i = fr.index(a); j = fr.index('<ellipse cx="490" cy="745"', i); dust = fr[i:j]; fr = fr[:i] + fr[j:]
    w = '<!--lay band butler|'; assert fr.count(w) == 1                            # ... behind the people on the club floor
    fr = fr.replace(w, lay('dust band', dust) + w)
    mark('<path d="M837 227 T833 213', '<ellipse cx="490" cy="745"', 'curl band', (770, 90, 890, 250), (837, 227))      # smoke from the bar
    glow = f'<ellipse cx="{cam.pt(0, TY, 0)[0]:.0f}" cy="{cam.pt(0, TY, 0)[1]:.0f}" rx="330" ry="150" fill="url(#r9tablelamp)"/>'
    assert fr.count(glow) == 1
    fr = fr.replace(glow, glow + table_lights(cam, -.44))
    for i, (key, x, end) in enumerate((('411', 411.6, '<defs><linearGradient id="r9cord568"'), ('568', 568.4, '<rect width="980" height="740" fill="url(#r9grade)"'))):
        mark(f'<defs><linearGradient id="r9cord{key}"', end, f'lamp l{i}', (x - 160, 0, x + 160, 480), (x, 278.6))
    return fr

def build(mod, name, rid):
    m = importlib.import_module(mod)
    cam = Cam(**CAMP)
    html, _ = board_html([frame_html(name, m.scene(cam, rid), cam, '', name)], name)
    return html

if __name__ == '__main__':
    out = os.path.join(BASE, 'out'); os.makedirs(out, exist_ok=True)
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, 'source', 'fd-jazz-r9.dc.html')
    open(os.path.join(out, 'final-jazz.dc.html'), 'w').write(unlay(jazz(src)))
    for mod, name, rid, fn in (('speakeasy', 'Speakeasy back room', 'fs', 'final-speakeasy'),
                               ('train', 'Night train', 'ft', 'final-train'),
                               ('herringbone', 'Herringbone lounge', 'fh', 'final-herringbone')):
        open(os.path.join(out, fn + '.dc.html'), 'w').write(unlay(build(mod, name, rid)))
    print('ok')
