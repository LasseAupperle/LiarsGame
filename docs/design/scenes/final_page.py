"""Write the four clean 'Final looks' boards (no design notes) into out/final-*.dc.html.
The jazz club comes from its published board (round 9) plus the fixes below; the others are regenerated.
Usage: python3 final_page.py [published fd-jazz.dc.html, default source/fd-jazz-r9.dc.html]"""
import os, sys, re, importlib
BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE, 'lib')); sys.path.insert(0, BASE)
from scene import *  # noqa

def jazz(src):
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
    for x0, kind in (('674', 'flapper'), ('740', 'suit')):
        m = re.search(r'<svg x="' + x0 + r'(\.\d+)?" y="[\d.]+" width="[\d.]+" height="[\d.]+" viewBox="0 0 100 200"[^>]*>', fr)
        e = fr.index('</svg>', m.end())
        fr = fr[:m.end()] + person_art(kind, 'r9', rim='#C49A6C') + fr[e:]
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
    fr = between(first, ped, ''.join(seated_player(cam, 'r9', k) for k in order))
    table = p3.poker_table(cam, 'r9', TAB['a'], TAB['b'], TAB['r'], TY, felt=('#80293A', '#561A26', '#36101A'))
    tx, ty = cam.pt(0, TY, 0)
    glow = f'<ellipse cx="{tx:.0f}" cy="{ty:.0f}" rx="330" ry="150" fill="url(#r9tablelamp)"/>'
    fr = between(table, glow, p3.table_base(cam, TAB['a'], TAB['b'], TAB['r'], TY) + table + rail_props(cam, 'r9'))                 # drinks and chips stand on the rail
    fr, n = re.subn(r'<line x1="([\d.]+)" y1="[\d.]+" x2="[\d.]+" y2="([\d.]+)" stroke="url\(#r9cordfade\)"[^>]*/>',
                    lambda m: p3.cord('r9', float(m[1]), float(m[2]) + 1.5, 1.6, y0=float(m[2]) - 30, o0=0), fr)
    assert n == 2                                                             # cords fade out below the drum and its lettering
    you = '110 94 110 124 Z" fill="#0B0607" stroke="#D4A93E"'
    i = fr.index(you, fr.index('<svg class="scene"'))                         # the figure in the scene, not the sidebar avatar
    assert you not in fr[i + 1:]
    fr = fr[:i] + you.replace(' Z"', '"') + fr[i + len(you):]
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
    for old, kind, n in (('M58 6 C66 10 64 26 58 30', 'suit', 1), ('M60 4 C66 10 64 24 60 28', 'bare', 1)):   # bassist; sax
        assert fr.count(f'<path d="{old}" stroke="#E8B070"') == n, (old, fr.count(f'<path d="{old}" stroke="#E8B070"'))
        fr = fr.replace(f'<path d="{old}" stroke="#E8B070"', f'<path d="{HEAD_RIM[kind]}" stroke="#E8B070"')
    drum = '<path d="M60 32 C66 38 64 52 60 56" stroke="#E8B070"'              # drummer: the same head, 28 lower
    assert fr.count(drum) == 1
    fr = fr.replace(drum, '<path transform="translate(0 28)" d="M60.9 10.75 C62.25 14 63 18 62 22 C61 26 59.25 28.75 56.6 30.4" stroke="#E8B070"')
    html, _ = board_html([fr], 'Jazz club')
    return html

def build(mod, name, rid):
    m = importlib.import_module(mod)
    cam = Cam(**CAMP)
    html, _ = board_html([frame_html(name, m.scene(cam, rid), cam, '', name)], name)
    return html

if __name__ == '__main__':
    out = os.path.join(BASE, 'out'); os.makedirs(out, exist_ok=True)
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, 'source', 'fd-jazz-r9.dc.html')
    open(os.path.join(out, 'final-jazz.dc.html'), 'w').write(jazz(src))
    for mod, name, rid, fn in (('speakeasy', 'Speakeasy back room', 'fs', 'final-speakeasy'),
                               ('train', 'Night train dining car', 'ft', 'final-train'),
                               ('herringbone', 'Herringbone lounge', 'fh', 'final-herringbone')):
        open(os.path.join(out, fn + '.dc.html'), 'w').write(build(mod, name, rid))
    print('ok')
