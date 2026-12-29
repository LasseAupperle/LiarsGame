"""The four phone rooms (layout B: whole table in view). One camera, one table and the same seats for every room.
Usage: python3 phone_rooms.py [herringbone speakeasy train jazz]  ->  out/ph-<room>.dc.html (game) and out/phr-<room>.dc.html (empty room)"""
import sys, os
import phone as ph
from phone import *  # noqa
import speakeasy as sp, train as tr, jazzband as jb

SEATS = dict(left=(-.92, TY - .02, 1.5), far=(0, TY - .02, 1.98), right=(.92, TY - .02, 1.5))
TABLE = dict(a=1.08, b=1.47, r=.85)
LAMPS = [(-.5, 2.42, .1), (.5, 2.42, .1)]
RY = TABLE['b'] - .085
PROPS = [('coupe', -.42, RY - .03), ('chips', .4, RY - .03), ('high', .99, -.3), ('chips', -1.02, -.3)]

def camera():
    TAB.update(**TABLE); SEATS_BEHIND.update(**SEATS)
    return Cam(pitch_deg=34, dist=9.6, f=2160, cx=PW / 2, cy=598, vshift=True)

def texts(cam):
    """Name plates, table card, pile and claim."""
    o = plate(*at(cam, 0, TY + .04, RY), 'Ada', 6, 30, 5)
    o += plate(*at(cam, -.93, TY + .04, .9), 'Sanne', 8, 40, 3) + plate(*at(cam, .9, TY + .04, .9), 'Max', 11, 55, 4, lead=True)
    x, y = at(cam, 0, TY, -.05); y += 11
    o += f'<div class="on" style="left:{x:.0f}px;top:{y:.0f}px;flex-direction:column;gap:8px">{TABLECARD}{pile(.8)}{CLAIM}</div>'
    o += plate(*at(cam, .5, TY + .04, -RY + .2), 'You', 9, 45, 0, you=True)
    return o

def finish(cam, rid, room, defs_, name, lampfn=None, empty=False):
    """Table, players and the game's texts over a room: identical in all four."""
    b = room + players_table(cam, rid, LAMPS, chairs=True, lampfn=lampfn, props=PROPS)
    b += f'<rect width="{PW}" height="{PH}" fill="url(#{rid}grade)"/>'
    if not empty: b += you_and_chair(cam, rid)
    b += f'<rect width="{PW}" height="{PH}" fill="url(#{rid}vig)"/>'
    o = texts(cam)
    miss = set(re.findall(r'url\(#([^)]+)\)', b)) - set(re.findall(r'id="([^"]+)"', b + defs_))
    assert not miss, f'{name}: no definition for {sorted(miss)}'
    return screen(name, wrap(rid, b, defs_), '' if empty else o)

def herringbone(cam, rid):
    L = dict(mirror=(0, 1.86, .56), sconces=[(-1.13, 1.86), (1.2, 1.86)], fire=(-1.835, 0), gram=(1.98, 0), firek=1.15)
    b = herringbone_room(cam, rid, L)
    x, z = -1.08, 2.85                                                         # the woman choosing a record, now behind Sanne
    b += blob(cam, rid, x, z, .3, .55) + standing(cam, rid, x, z, 'flapper', 1.68, mirror=True)
    return b, defs_all(rid) + hb.extra_defs(rid), None

def rect(): return f'<rect width="{PW}" height="{PH}"'

def speakeasy(cam, rid):
    rng = random.Random(18)
    wz0, sp.WALLZ = sp.WALLZ, 3.3                                              # the back wall stands closer, so board and door fit
    b = rect() + ' fill="#0C0706"/>' + sp.bricks(cam, rng, rid) + rect() + f' filter="url(#{rid}grain)" opacity=".45"/>'
    b += sp.chalkboard(Moved(cam, -.2, 0, -.2), rid)
    dx = -.86                                                                  # the door, its lamp and the doorman move in together
    b += sp.door(Moved(cam, dx), rid) + sp.caged_bulb(cam, rid, 1.875 + dx, 2.18, sp.WALLZ - .12)
    b += floor_rect(cam, -6, -4, 6, sp.WALLZ, '#24150C') + planks(cam, rng, '#3E2614', '#160C06', (-6, 6, -4, sp.WALLZ), width=.22, seam=1.9)
    b += f'<rect y="{cam.pt(0, 0, sp.WALLZ)[1]:.0f}" width="{PW}" height="{PH}" filter="url(#{rid}woodgrain)" opacity=".4"/>'
    b += poly(wall_quad(cam, -6, 6, sp.WALLZ - .02, 0, .12), '#140A06')
    # bar along the left wall: pulled into view, and only its far half (the near half would run into the table)
    old, wz = dict(sp.BAR), sp.WALLZ
    mx, mz = 2.33, .92
    bar_cam = Moved(cam, mx, mz)
    sp.WALLZ = wz - mz; sp.BAR.update(z0=1.25, z1=wz - mz - .02)
    b += sp.bar_side_wall(bar_cam, rid, rng) + sp.bar(bar_cam, rid, rng, stock=((1.45, 'coupe'),), jug=2.1)
    sp.WALLZ = wz0; sp.BAR.update(old)
    b += blob(cam, rid, 1.41, 2.9, .32, .6) + cast(cam, rid, 1.41, 2.9, 1.95, .55, (1.015, 2.18, 3.18), .45, maxlen=1.3) + standing(cam, rid, 1.41, 2.9, 'doorman', 1.9)
    return b, defs_all(rid) + sp.extra_defs(rid), sp.enamel_pendant

def train(cam, rid):
    rng = random.Random(30)
    old, tr.WALLZ = tr.WALLZ, 3.15
    b = rect() + ' fill="#0C0706"/>' + tr.wall(cam, rid, rng) + tr.luggage_racks(Moved(cam, .95, 0, -.1), rid, rng) + tr.clerestory(cam, rid) + tr.floor(cam, rid, rng)
    b += tr.dining_table(cam, rid, 1.3, 2.55, guest='suit', side=-1, second_glass=False)
    b += blob(cam, rid, -1.12, 2.65, .3, .6) + standing(cam, rid, -1.12, 2.65, 'waiter', 1.8)
    tr.WALLZ = old
    return b, defs_all(rid) + tr.extra_defs(rid), tr.tulip_pendant

def jazz(cam, rid):
    parts, d = jazz_parts(cam, rid)
    return ''.join(p[1] for p in parts), d, None

def jazz_parts(cam, rid, mv=False):
    """The stage of the jazz club: same band art as on desktop, moved together to fit the narrow frame.
    A list of (name, svg, box) from back to front, so that motion.py can put moving pieces on layers of their own."""
    parts = []
    rng = random.Random(11)
    src = open(os.path.join(BASE, 'source', 'fd-jazz-r9.dc.html')).read()
    src = src[src.index('<svg class="scene"', src.index('R9 · fixes')):]
    d = ''.join(re.findall(r'<defs>(.*?)</defs>', src[:src.index('<polygon')], re.S)).replace('r9', rid)
    st, front, cur = .22, 2.95, 4.35                                           # stage height, its front edge, the curtain
    b = rect() + ' fill="#08040A"/>'
    x, k = -3.2, 0
    while x < 3.2:                                                             # curtain folds, running up out of the picture
        w = .17 + rng.random() * .16
        b += poly(wall_quad(cam, x, x + w, cur, st, 4.2), f'url(#{rid}fold{k % 3})'); x += w; k += 1
    b += poly(wall_quad(cam, -3.2, 3.2, cur - .001, st, 4.2), f'url(#{rid}curtainlight)')
    b += poly(wall_quad(cam, -3.2, 3.2, cur - .002, st, st + .06), '#8A6A30', 'opacity=".75"')
    x = -3.2
    while x < 3.2:
        p, q = cam.pt(x, st, cur - .003), cam.pt(x, st + .06, cur - .003); x += .045
        b += f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="#C9A15A" stroke-opacity=".6" stroke-width="1"/>'
    parts.append(('curtain', b, None))
    hx, hy = cam.pt(0, 1.3, cur); b = f'<ellipse cx="{hx:.0f}" cy="{hy:.0f}" rx="420" ry="190" fill="url(#{rid}haze)"/>'
    parts.append(('haze', b, None))
    # the band
    def fig(art, x, z, h=1.8):
        fx, fy = cam.pt(x, st, z); u = cam.scale(x, st, z) * h
        return jb.art_box(fx - u / 4, fy - u, u / 2, u, art), (fx, fy)
    pno_cam = Moved(cam, 1.02 - (jb.PX - .3), -.12, st - jb.PY)
    legs, body = jb.pianist(pno_cam, rid, mv)
    figs = [fig(jb.drummer(rid, mv), .27, 3.98), (legs + jb.piano(pno_cam, rid) + body, pno_cam.pt(jb.PX + .5, jb.PY, 3.7)),
            fig(jb.bassist(rid, mv), -1.36, 3.6), fig(jb.saxophonist(rid, mv), -.53, 3.5)]
    names = ('drummer', 'piano', 'bassist', 'sax')
    shs = [jb.on_curtain(re.sub(r'<polygon [^>]*class="noshadow"[^>]*/>|<clipPath.*?</clipPath>', '', a, flags=re.S), f, dx=30, dy=-24) for a, f in figs]
    if mv:                                                                     # one shadow per musician, so it can move along; motion.py fades them together
        parts += [('shadow-' + n, f'<g filter="url(#{rid}softsh)">{q}</g>', (f[0] - 150, 0, f[0] + (330 if n == 'piano' else 200), f[1] + 20)) for n, q, (_, f) in zip(names, shs, figs)]
    else:
        parts.append(('shadows', f'<g opacity=".5" filter="url(#{rid}softsh)">{"".join(shs)}</g>', None))
    # stage floor and front
    b = poly([cam.pt(-3.2, st, front), cam.pt(3.2, st, front), cam.pt(3.2, st, cur), cam.pt(-3.2, st, cur)], '#3A2212')
    b += f'<g>{planks(Moved(cam, 0, 0, st), rng, "#4A2E18", "#1E1008", (-3.2, 3.2, front, cur), width=.16, seam=1.2)}</g>'
    for x, z in ((-1.36, 3.6), (-.53, 3.5), (.27, 3.9), (1.15, 3.6)):
        px, py = cam.pt(x, st, z); u = cam.scale(x, st, z)
        b += f'<ellipse cx="{px:.0f}" cy="{py:.0f}" rx="{u*.62:.0f}" ry="{u*.3:.0f}" fill="url(#{rid}spotpool)"/><ellipse cx="{px:.0f}" cy="{py:.0f}" rx="{u*.3:.0f}" ry="{u*.07:.0f}" fill="#000" opacity=".55" filter="url(#{rid}blur2)"/>'
    parts.append(('stage', b + jb.defs(rid), None))
    parts += [(n, a.replace(' class="noshadow"', ''), (f[0] - 170, 0, f[0] + (330 if n == 'piano' else 170), f[1] + 20)) for n, (a, f) in zip(names, figs)]
    parts.append(('candles', jb.candelabra(pno_cam, rid), None))
    b = poly(wall_quad(cam, -3.2, 3.2, front, 0, st), '#2A170C') + poly(wall_quad(cam, -3.2, 3.2, front - .001, st - .035, st), '#C9A15A')
    # club floor
    b += floor_rect(cam, -6, -4, 6, front, '#24150C') + planks(cam, rng, '#3E2614', '#160C06', (-6, 6, -4, front), width=.18, seam=1.7)
    b += f'<rect y="{cam.pt(0, 0, front)[1]:.0f}" width="{PW}" height="{PH}" filter="url(#{rid}woodgrain)" opacity=".4"/>'
    for x in (-1.6, -.49, .49, 1.6):                                           # footlights, where the chairs leave them in sight
        px, py = cam.pt(x, st + .01, front + .03)
        b += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="16" fill="url(#{rid}glow)" opacity=".7"/><path d="M{px - 6:.1f} {py + 2:.1f} A6 6 0 0 1 {px + 6:.1f} {py + 2:.1f}Z" fill="#FFE7B8"/>'
    parts.append(('floor', b, None))
    return parts, defs_all(rid) + d

ROOMS = {'jazz': ('Jazz club', jazz), 'herringbone': ('Herringbone lounge', herringbone), 'speakeasy': ('Speakeasy back room', speakeasy), 'train': ('Night train', train)}

if __name__ == '__main__':
    setup(hb, sp, tr, jb)
    for k in sys.argv[1:] or ROOMS:
        name, fn = ROOMS[k]
        for pre, empty in (('ph', False),):
            cam = camera(); rid = 'p' + k[0]
            room, d, lampfn = fn(cam, rid)
            open(os.path.join(BASE, 'out', f'{pre}-{k}.dc.html'), 'w').write(finish(cam, rid, room, d, name, lampfn, empty))
    print('ok')
