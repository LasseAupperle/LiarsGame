"""The four phone rooms (layout B: whole table in view). One camera, one table and the same seats for every room.
Usage: python3 phone_rooms.py [herringbone speakeasy train jazz]  ->  out/ph-<room>.dc.html"""
import sys, os
import phone as ph
from phone import *  # noqa
import speakeasy as sp, train as tr, jazzband as jb
from candle import candle, flame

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

def finish(cam, rid, room, defs_, name, lampfn=None, table=None):
    """Table, players and the game's texts over a room: the same in all four; a room may bring its own table (drinks, candles)."""
    table = table or players_table(cam, rid, LAMPS, chairs=True, lampfn=ph.NO_LAMPS, props=PROPS)
    b = unlay(room) + table + ''.join(lamp(cam, rid, *l, fn=lampfn) for l in LAMPS)
    b += f'<rect width="{PW}" height="{PH}" fill="url(#{rid}grade)"/>'
    b += you_and_chair(cam, rid)
    b += f'<rect width="{PW}" height="{PH}" fill="url(#{rid}vig)"/>'
    miss = set(re.findall(r'url\(#([^)]+)\)', b)) - set(re.findall(r'id="([^"]+)"', b + defs_))
    assert not miss, f'{name}: no definition for {sorted(miss)}'
    return screen(name, wrap(rid, b, defs_), texts(cam))

def herringbone(cam, rid):
    L = dict(mirror=(0, 1.86, .56), sconces=[(-1.13, 1.86), (1.2, 1.86)], fire=(-1.835, 0), gram=(1.9, 0), firek=1.15)
    b = herringbone_room(cam, rid, L)
    x, z = -.9, 2.85                                                         # the woman choosing a record, now behind Sanne
    b += blob(cam, rid, x, z, .3, .55) + standing(cam, rid, x, z, 'flapper', 1.68, mirror=True, live='dance band')
    return b, defs_all(rid) + hb.extra_defs(rid), None

def rect(): return f'<rect width="{PW}" height="{PH}"'

def wall_shelf(cam, rid, xa, xb, yb):
    """Short shelf flat on the back wall between barman and chalkboard: three bottles and a jug, two brackets under the board."""
    k, d, t = cam.scale(0, 1.5, sp.WALLZ), 5, 3.2                              # px per metre; depth of the board as you see it; its thickness
    s = f'<rect x="{xa + 2}" y="{yb - 30}" width="{xb - xa}" height="46" rx="6" fill="#000" opacity=".4" filter="url(#{rid}blur2)"/>'
    for x in (xa + 8, xb - 8):                                                 # brackets
        s += f'<path d="M{x} {yb + t + 9} L{x} {yb + t}" stroke="#0E0A08" stroke-width="2.6" stroke-linecap="round"/><path d="M{x - .8} {yb + t + 9} L{x - .8} {yb + t + 1}" stroke="#5A4A3C" stroke-width=".7"/>'
    s += poly([(xa + 1, yb - d), (xb - 1, yb - d), (xb, yb), (xa, yb)], '#4A2E18') + f'<rect x="{xa}" y="{yb}" width="{xb - xa}" height="{t}" fill="#6A4224"/><path d="M{xa} {yb + .4} H{xb}" stroke="#C08A50" stroke-opacity=".6" stroke-width=".8"/>'
    y = yb - 2.2
    s += p3.bottle(xa + 6, y, k, .24, .055, '#2E4A2A', .3) + p3.bottle(xa + 16.5, y, k, .2, .058, '#7A4A1A', .3) + p3.jug(xa + 30, y, k, .17, .095, .3, text=False) + p3.bottle(xb - 6, y, k, .25, .055, '#6A3A1A', .3)
    return s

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
    b += sp.bar_side_wall(bar_cam, rid, rng, shelves=()) + wall_shelf(cam, rid, 50, 98, 109) + sp.bar(bar_cam, rid, rng, stock=((1.45, 'coupe'),), jug=None)
    sp.WALLZ = wz0; sp.BAR.update(old)
    b += blob(cam, rid, 1.41, 2.9, .32, .6) + cast(cam, rid, 1.41, 2.9, 1.95, .55, (1.015, 2.18, 3.18), .45, maxlen=1.3) + standing(cam, rid, 1.41, 2.9, 'doorman', 1.9, live='band')
    return b, defs_all(rid) + sp.extra_defs(rid), sp.enamel_pendant, with_ashtray(cam, rid)[0]

# the round end on a phone: a narrower car, so the picture shows three panes and the curve
END = dict(xw=2.1, ze=3.25, bow=.9, g0=.86, g1=1.86, edges=[-2.0, -.95, .95, 2.0], bench=2.1, hy=88, bot=176, L=0, R=PW, moon=(516, 68, 13), z0=26.0, size=(PW, PH), k=1.5)

def train(cam, rid):
    rng = random.Random(30)
    b = rect() + ' fill="#0C0706"/>' + tr.floor(cam, rid, END) + tr.round_end(cam, rid, rng, END) + f'<rect width="{PW}" height="400" filter="url(#{rid}woodgrain)" opacity=".1"/>'
    b += tr.dining_table(cam, rid, 1.3, 2.5, guest='suit', side=-1, second_glass=False)
    b += blob(cam, rid, -1.09, 2.65, .3, .6) + standing(cam, rid, -1.09, 2.65, 'waiter', 1.8, live='balance band')
    return b, defs_all(rid) + tr.extra_defs(rid), tr.tulip_pendant

def jazz(cam, rid):
    parts, d = jazz_parts(cam, rid)
    svg = lambda sh: ''.join(p[1] for p in parts if p[0].startswith('shadow-') == sh)
    i = next(n for n, p in enumerate(parts) if p[0] == 'stage')
    room = ''.join(p[1] for p in parts[:i] if not p[0].startswith('shadow-')) + f'<g opacity=".58">{svg(True)}</g>' + ''.join(p[1] for p in parts[i:])
    front, lights, _ = jazz_table(cam, rid)
    u = cam.scale(1.03, TY, .1)
    for i, (x, y) in enumerate(lights):
        front += (f'<radialGradient id="{rid}cw{i}"><stop offset="0" stop-color="#FFAA50" stop-opacity=".32"/><stop offset="1" stop-color="#FFAA50" stop-opacity="0"/></radialGradient>'
                  f'<ellipse cx="{x + (.12 - .24*i)*u:.1f}" cy="{y + u*.13:.1f}" rx="{u*.42:.1f}" ry="{u*.25:.1f}" fill="url(#{rid}cw{i})"/><circle cx="{x:.1f}" cy="{y - u*.05:.1f}" r="{u*.26:.1f}" fill="url(#{rid}cw{i})"/>{flame(x, y, u, i + 1)}')
    return room, d, None, front

def jazz_table(cam, rid):
    """Players and table with the drinks, two candles and an ashtray. Returns (svg, tops of the candles, tip of the cigarette)."""
    front, tip = with_ashtray(cam, rid)
    lights = [candle(cam, x, .1) for x in (-1.035, 1.035)]
    return front + ''.join(c for c, _ in lights), [t for _, t in lights], tip

def with_ashtray(cam, rid):
    """The table as in every room, with an ashtray in place of one stack of chips. Returns (svg, tip of the cigarette)."""
    tray, tip = ashtray(cam, .42, RY - .03)
    return players_table(cam, rid, LAMPS, chairs=True, lampfn=ph.NO_LAMPS, props=[p for p in PROPS if p[:2] != ('chips', .4)]) + (tray if 'far' in SEATED else ''), tip

def ashtray(cam, x, z):
    """Glass ashtray with a cigarette. Returns (svg, glowing tip)."""
    u = cam.scale(x, TY, z); X, Y = cam.pt(x, TY + .036, z)
    s = f'<ellipse cx="{X:.1f}" cy="{Y + 1:.1f}" rx="{u*.078:.1f}" ry="{u*.034:.1f}" fill="#000" opacity=".4"/><path d="M{X - u*.07:.1f} {Y - u*.03:.1f} L{X - u*.058:.1f} {Y:.1f} Q{X:.1f} {Y + u*.03:.1f} {X + u*.058:.1f} {Y:.1f} L{X + u*.07:.1f} {Y - u*.03:.1f}Z" fill="#5E6E6C"/>'
    s += f'<ellipse cx="{X:.1f}" cy="{Y - u*.03:.1f}" rx="{u*.07:.1f}" ry="{u*.028:.1f}" fill="#A9B8B2"/><ellipse cx="{X:.1f}" cy="{Y - u*.028:.1f}" rx="{u*.054:.1f}" ry="{u*.019:.1f}" fill="#2C3534"/>'
    tx, ty = X - u * .012, Y - u * .042
    s += f'<path d="M{X + u*.1:.1f} {Y - u*.062:.1f} L{tx:.1f} {ty:.1f}" stroke="#E8DCC4" stroke-width="{u*.02:.1f}"/><path d="M{X + u*.1:.1f} {Y - u*.062:.1f} l{-u*.036:.1f} {u*.0064:.1f}" stroke="#B4713A" stroke-width="{u*.02:.1f}"/><circle cx="{tx:.1f}" cy="{ty:.1f}" r="{u*.0115:.1f}" fill="#FF7A3A"/>'
    return s, (tx, ty)

def jazz_parts(cam, rid):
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
    legs, body = jb.pianist(pno_cam, rid)
    figs = [fig(jb.drummer(rid), .27, 3.98), (legs + jb.piano(pno_cam, rid) + body, pno_cam.pt(jb.PX + .5, jb.PY, 3.7)),
            fig(jb.bassist(rid), -1.36, 3.6), fig(jb.saxophonist(rid), -.53, 3.5)]
    names = ('drummer', 'piano', 'bassist', 'sax')
    shs = [jb.on_curtain(re.sub(r'<polygon [^>]*class="noshadow"[^>]*/>|<clipPath.*?</clipPath>', '', a, flags=re.S), f, dx=30, dy=-24) for a, f in figs]
    shs = [re.sub(r'<g class="right-cymbal">.*?</g>(<circle [^>]*/>)?</g>', '', q) for q in shs]   # its shadow would stick out beside the pianist's head
    # one shadow per musician, so it can move along; they are faded together, so overlaps do not get darker
    parts += [('shadow-' + n, f'<g filter="url(#{rid}softsh)">{q}</g>', (f[0] - 150, 0, f[0] + (330 if n == 'piano' else 200), f[1] + 20)) for n, q, (_, f) in zip(names, shs, figs)]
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
        cam = camera(); rid = 'p' + k[0]
        room, d, *rest = fn(cam, rid)
        open(os.path.join(BASE, 'out', f'ph-{k}.dc.html'), 'w').write(finish(cam, rid, room, d, name, *rest))
    print('ok')
