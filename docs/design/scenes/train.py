"""Night train: the last carriage. Run: python3 train.py  ->  out/fd-train.dc.html

We look down a short dining car to its round glass end: the track runs away behind the train, a velvet bench stands
under the glass, one row of dining tables along the side windows. What moves outside comes from lib/rolling.py."""
import os, sys, math, random
BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE, 'lib'))
from scene import *   # noqa
import rolling

PENDANTS = [(-.5, 1.72, -.05), (.5, 1.72, -.05)]
XW, ZN, ZE = 3.1, -1.3, 3.0                  # half width of the car, nearest and farthest point of the side walls
YC, YB = 2.25, 2.2                           # the roof curve starts at YC and is YB high (its top is above the camera, so we see the inside)
WZ, WW, WY0, WY1 = [.5, 2.05], 1.05, .95, 1.72    # windows along the side walls: centres, width, bottom and top
RY, RD, RACK_END = 2.04, .36, 2.62           # luggage rack: height, depth, where it stops
PIERS = [1.35]                               # wall lamps between the windows
DTABLES = [(-2.55, 1.95), (2.55, 1.95)]      # dining tables (x, z centre)
STEWARD = (1.74, 2.8)
SIT = -.42                                   # a standing figure lowered by this much sits on the .46 m seat
# the round end: half width of the car, where it starts, how far it bulges, bottom and top of the glass, posts, half the bench;
# in picture px: horizon and lower edge of the view, left and right edge, the moon (x, y, r)
ROUND = dict(xw=XW, ze=ZE, bow=.9, g0=.86, g1=2.42, edges=[-2.9, -1.95, -.74, .74, 1.95, 2.9], bench=2.2, hy=112, bot=196, L=190, R=790, moon=(634, 72, 13), z0=23.0, size=(W, H), k=1)

line = lambda a, b, col, w, o=1: f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{col}" stroke-width="{w:.2f}"' + (f' stroke-opacity="{o}"' if o != 1 else '') + '/>'
pl = lambda pts, col, w, o=1: f'<polyline points="{P(pts)}" fill="none" stroke="{col}" stroke-width="{w:.2f}" stroke-opacity="{o}"/>'
cove = lambda t: (XW * math.cos(t), YC + YB * math.sin(t))

def extra_defs(rid):
    return f'''
<linearGradient id="{rid}night" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#060A18"/><stop offset=".6" stop-color="#16243F"/><stop offset="1" stop-color="#34466A"/></linearGradient>
<linearGradient id="{rid}velvet" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#3A0A14"/><stop offset=".45" stop-color="#7A1E2B"/><stop offset=".6" stop-color="#8E2634"/><stop offset="1" stop-color="#3A0A14"/></linearGradient>
<linearGradient id="{rid}cloth" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8A8270"/><stop offset="1" stop-color="#3A352C"/></linearGradient>
<radialGradient id="{rid}lampshade" cx="50%" cy="80%" r="70%"><stop offset="0" stop-color="#FFD9A0"/><stop offset="1" stop-color="#C26A3A"/></radialGradient>
<radialGradient id="{rid}warmwall" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#FFB86A" stop-opacity=".32"/><stop offset=".5" stop-color="#FF9A4A" stop-opacity=".1"/><stop offset="1" stop-color="#FF9A4A" stop-opacity="0"/></radialGradient>
<linearGradient id="{rid}frost" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#B8AE98"/><stop offset=".45" stop-color="#FFF6DE"/><stop offset="1" stop-color="#C8BEA6"/></linearGradient>
<linearGradient id="{rid}endw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4E2614"/><stop offset="1" stop-color="#34180D"/></linearGradient>
<radialGradient id="{rid}mglow"><stop offset="0" stop-color="#F4EAD5" stop-opacity=".4"/><stop offset=".4" stop-color="#C8D0E8" stop-opacity=".14"/><stop offset="1" stop-color="#C8D0E8" stop-opacity="0"/></radialGradient>
<linearGradient id="{rid}haze" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0E1628"/><stop offset=".42" stop-color="#0E1628" stop-opacity=".92"/><stop offset="1" stop-color="#0E1628" stop-opacity="0"/></linearGradient>
<linearGradient id="{rid}bench" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8E2634"/><stop offset="1" stop-color="#4A0F1A"/></linearGradient>'''

def wall_defs(cam, rid):
    far = cam.pt(-XW, 0, ZE)[0]
    g = lambda n, a, b, st: f'<linearGradient id="{rid}{n}" gradientUnits="userSpaceOnUse" x1="{a:.0f}" y1="0" x2="{b:.0f}" y2="0">' + ''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in st) + '</linearGradient>'
    wood, roof = ((0, '#1C0B07'), (.45, '#34170D'), (1, '#4A2413')), ((0, '#160A0C'), (.5, '#2C1518'), (1, '#40201F'))
    s = g('wl', 0, far, wood) + g('wr', W, W - far, wood) + g('cl', 0, far, roof) + g('cr', W, W - far, roof)
    return s

# ------------------------------------------------------------------ the car
def moon(rid, x, y, r):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r*4:.1f}" fill="url(#{rid}mglow)"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#F4EAD5"/><circle cx="{x - r*.27:.1f}" cy="{y - r*.2:.1f}" r="{r*.24:.1f}" fill="#D8CFC0" opacity=".6"/>'

def side_wall(cam, rid, sg, rng):
    """One long wall: panels, windows with curtains on a night landscape, wall lamps and the roof curve with its ribs."""
    w = lambda z, y, d=0: cam.pt(sg * (XW - d), y, z)
    lr = 'l' if sg < 0 else 'r'
    s = poly([w(ZN, 0), w(ZE, 0), w(ZE, YC), w(ZN, YC)], f'url(#{rid}w{lr})')
    T = [i * .11 for i in range(9)]
    for a, b in zip(T, T[1:]):                                                 # the roof curve, a little darker the higher it gets
        (xa, ya), (xb, yb) = cove(a), cove(b)
        s += poly([cam.pt(sg*xa, ya, ZN), cam.pt(sg*xa, ya, ZE), cam.pt(sg*xb, yb, ZE), cam.pt(sg*xb, yb, ZN)], f'url(#{rid}c{lr})') + poly([cam.pt(sg*xa, ya, ZN), cam.pt(sg*xa, ya, ZE), cam.pt(sg*xb, yb, ZE), cam.pt(sg*xb, yb, ZN)], '#000', f'opacity="{a*.45:.2f}"')
    # small roof windows lie in the curve
    z = -.62
    while z < ZE - .5:
        q = [cam.pt(sg*cove(t)[0], cove(t)[1], zz) for t, zz in ((.13, z), (.13, z + .5), (.27, z + .5), (.27, z))]
        s += poly(q, '#1A2A4A')
        for i in range(4): u, v = .1 + .8*((i*.37 + z*.61) % 1), .15 + .7*((i*.53 + z*.29 + (sg > 0)*.4) % 1); c = cam.pt(sg*cove(.13 + .14*v)[0], cove(.13 + .14*v)[1], z + .5*u); s += f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="{.6 + .25*(i % 3):.2f}" fill="#fff" opacity="{.35 + .12*(i % 4):.2f}"/>'
        s += f'<polygon points="{P(q)}" fill="none" stroke="#C9A15A" stroke-opacity=".6" stroke-width="1.1"/>'
        m = [cam.pt(sg*cove(t)[0], cove(t)[1], z + .25) for t in (.13, .27)]; s += line(*m, '#C9A15A', .9, .4)
        z += .8
    z = -.72
    while z < ZE:                                                              # brass-edged ribs bend with the roof
        r0, r1 = [[cam.pt(sg*(cove(t)[0] - .02), cove(t)[1], zz) for t in T] for zz in (z, z + .07)]
        s += poly(r0 + r1[::-1], '#5A3218') + pl(r0, '#C9A15A', 1.2, .6); z += .8
    for y_, wd in ((YC, 2.6), (YC - .07, 1.2)): s += line(w(ZN, y_, .01), w(ZE, y_, .01), '#C9A15A', wd, .85)
    # panels under the windows
    z = -.95
    while z < ZE - .3:
        s += f'<polygon points="{P([w(z, .16), w(z + .66, .16), w(z + .66, .78), w(z, .78)])}" fill="none" stroke="#C9A15A" stroke-opacity=".38" stroke-width="1.2"/>'
        s += poly([w(z + .33, .64), w(z + .5, .47), w(z + .33, .3), w(z + .16, .47)], '#7A4422', 'opacity=".5"'); z += .8
    s += poly([w(ZN, 0, .01), w(ZE, 0, .01), w(ZE, .1, .01), w(ZN, .1, .01)], '#140804')
    s += line(w(ZN, .86, .01), w(ZE, .86, .01), '#C9A15A', 1.4, .6)
    glass = [[w(z, y) for z, y in ((c - WW/2, WY0), (c + WW/2, WY0), (c + WW/2, WY1), (c - WW/2, WY1))] for c in WZ]
    s += f'<clipPath id="{rid}sw{lr}">' + ''.join(f'<polygon points="{P(q)}"/>' for q in glass) + '</clipPath>'
    for cz, q in zip(WZ, glass):
        s += poly(q, f'url(#{rid}night)')
        for i in range(12): a = w(cz - WW/2 + .03 + rng.random()*(WW - .06), 1.42 + rng.random()*.28); s += f'<circle cx="{a[0]:.1f}" cy="{a[1]:.1f}" r="{.5 + rng.random()*.6:.1f}" fill="#fff" opacity="{.3 + rng.random()*.5:.2f}"/>'
    s += lay(f'scenery {rid}side{sg}', f'<g clip-path="url(#{rid}sw{lr})">' + rolling.side(cam, rid, sg, XW, WY0, glass, (W, H), 1, rng, WZ[0] - WW/2, WZ[-1] + WW/2) + '</g>')
    for k, (cz, q) in enumerate(zip(WZ, glass)):
        z0, z1 = cz - WW/2, cz + WW/2; curtains = ''
        s += poly([w(z0 + .12, WY1), w(z0 + .3, WY1), w(z0 + .5, WY0), w(z0 + .32, WY0)], '#fff', 'opacity=".05"')
        s += f'<polygon points="{P(q)}" fill="none" stroke="#C9A15A" stroke-width="{3.4 - k*.8:.1f}"/>'
        s += poly([w(z0 - .06, WY0 - .01), w(z1 + .06, WY0 - .01), w(z1 + .06, WY0 - .05, .1), w(z0 - .06, WY0 - .05, .1)], '#5A2E18') + line(w(z0 - .06, WY0 - .05, .1), w(z1 + .06, WY0 - .05, .1), '#C9A15A', 1.4, .8)
        for e in (-1, 1):                                                      # tied-back curtains, folds and all
            ze = cz + e*(WW/2 + .02); y0, y1 = WY0 - .04, WY1 + .05
            prof = lambda t: ze - e*(.24*(1 - t/.62)**1.5 if t < .62 else .05*math.sin((t - .62)/.38*math.pi/2))
            inn = [w(prof(i/20), y1 + (y0 - y1)*i/20, .05) for i in range(21)]
            out = [w(ze + e*.17, y1 + (y0 - y1)*i/20, .05) for i in range(21)]
            c_ = poly(inn + out[::-1], '#7A1E2B')
            for f, c, o in ((.25, '#3A0A14', .7), (.55, '#A83444', .55), (.8, '#3A0A14', .7)):
                c_ += pl([(a[0] + (b[0] - a[0])*f, a[1] + (b[1] - a[1])*f) for a, b in zip(inn, out)], c, 1.6 + 1.4*(k == 0), o)
            c_ += poly([inn[11], out[10], out[11], inn[12]], '#B08A45') + pl([inn[12], out[11]], '#3A0A14', 1, .7)   # the sash lies around the velvet
            xs, ys = zip(*(inn + out)); curtains += lay('drapes band', c_, (min(xs) - 4, min(ys), max(xs) + 4, max(ys) + 2), ((inn[0][0] + out[0][0])/2, (inn[0][1] + out[0][1])/2))
        s += curtains + line(w(z0 - .24, WY1 + .06, .06), w(z1 + .24, WY1 + .06, .06), '#C9A15A', 2.8 - k*.6)
    for z in PIERS:
        a = w(z, 1.42, .07); k = cam.scale(sg*XW, 1.42, z); R = k*.62
        s += f'<circle cx="{a[0]:.1f}" cy="{a[1]:.1f}" r="{R:.1f}" fill="url(#{rid}warmwall)"/>' + line((a[0], a[1]), (a[0], a[1] + k*.13), '#8A6A30', k*.03)
        s += f'<path d="M{a[0] - k*.06:.1f} {a[1]:.1f} Q{a[0]:.1f} {a[1] - k*.17:.1f} {a[0] + k*.06:.1f} {a[1]:.1f}Z" fill="url(#{rid}frost)"/>'
    return s

def rack(cam, rid, sg):
    """Brass luggage rack along the wall, drawn from the far end towards us."""
    ZE = RACK_END
    xo, xi = sg*XW, sg*(XW - RD)
    q = lambda x, y, z: cam.pt(x, y, z)
    s = poly([q(xi, RY, ZN), q(xi, RY, ZE), q(xo, RY, ZE), q(xo, RY, ZN)], '#2A170C')
    for i in range(1, 6): x = xo + (xi - xo)*i/6; s += line(q(x, RY, ZN), q(x, RY, ZE), '#50321A', 1)
    items = [(2.0, .62, .22, '#2A3A4A'), (.75, .8, .3, '#5A3A20'), (-.35, .6, .22, '#3A2A1A')] if sg < 0 else \
            [(1.95, .7, .3, '#4A2E1E'), (.9, .55, .24, '#6A1E22'), (-.4, .75, .28, '#2A3A4A')]
    for z, L, h, col in [i for i in items if i[0] + i[1] < ZE - .1]:
        a, b = sorted((sg*(XW - .04), sg*(XW - .32)))
        s += box(cam, a, b, RY, RY + h, z, z + L, mix(col, '#000000', .35), col, mix(col, '#ffffff', .1))
        xf = sg*(XW - .322)
        for f in (.16, .84): s += line(q(xf, RY, z + L*f), q(xf, RY + h, z + L*f), '#000', 1.8, .35)
        s += line(q(xf, RY + h*.74, z), q(xf, RY + h*.74, z + L), '#000', 1, .4)
        c = [q(xf, RY + h*(.5 + .16*math.sin(math.pi*i/8)), z + L*(.4 + .2*i/8)) for i in range(9)]; s += pl(c, '#C9A15A', 1.6)
    s += poly([q(xi, RY, ZN), q(xi, RY, ZE), q(xi, RY - .035, ZE), q(xi, RY - .035, ZN)], '#6A4422') + line(q(xi, RY - .035, ZN), q(xi, RY - .035, ZE), '#C9A15A', 1.2, .7)
    s += line(q(xi, RY + .13, ZN), q(xi, RY + .13, ZE), '#C9A15A', 2)
    s += line(q(xi, RY - .03, ZE), q(xi, RY + .13, ZE), '#C9A15A', 1.8) + line(q(xi, RY + .13, ZE), q(xo, RY + .13, ZE), '#C9A15A', 1.6) + line(q(xi, RY - .02, ZE), q(xo, RY - .02, ZE), '#C9A15A', 1.4)
    z = -.72
    while z < ZE:
        s += line(q(xi, RY, z), q(xi, RY + .13, z), '#C9A15A', 1.4) + line(q(xo, RY - .24, z), q(xi, RY - .02, z), '#8A6A30', 2); z += .8
    return s

def round_end(cam, rid, rng, E=ROUND):
    """The round glass end close behind the players: stars, moon, hills and track behind the glass, a velvet bench under it."""
    XW, ZE, BOW, hy, bot, L, R, (mx, my, mr) = [E[k] for k in ('xw', 'ze', 'bow', 'hy', 'bot', 'L', 'R', 'moon')]
    zz = lambda x: ZE + BOW*math.cos(math.pi*x/(2*XW)); N = 62; xs = [-XW + 2*XW*i/N for i in range(N + 1)]
    r = lambda y, d=0, m=XW: [cam.pt(x*(1 - d/XW), y, zz(x) - d) for x in xs if abs(x) <= m + 1e-6]
    G0, G1, edges = E['g0'], E['g1'], E['edges']
    s = poly(r(0) + r(3.6)[::-1], f'url(#{rid}endw)'); panes = []
    for a, b in zip(edges, edges[1:]):
        X = [a + .05 + (b - a - .1)*i/12 for i in range(13)]; panes.append([cam.pt(x, G0, zz(x)) for x in X] + [cam.pt(x, G1, zz(x)) for x in X[::-1]])
    s += f'<clipPath id="{rid}pan">' + ''.join(f'<polygon points="{P(p)}"/>' for p in panes) + f'</clipPath><g clip-path="url(#{rid}pan)"><rect x="{L}" y="0" width="{R - L}" height="{hy + 8}" fill="url(#{rid}night)"/>'
    for i in range(85):
        x, y = L + rng.random()*(R - L), 30 + rng.random()*(hy - 50)
        if math.hypot(x - mx, y - my) > 36: s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{.5 + rng.random()*.8:.1f}" fill="#fff" opacity="{.3 + rng.random()*.5:.2f}"/>'
    s += moon(rid, mx, my, mr)
    ridge = lambda x, k, a: hy - a - a*.7*math.sin(x/47 + k) - a*.4*math.sin(x/19 + 2*k)
    for k, a, c in ((.6, 11, '#141D33'), (2.4, 5, '#0C1322')): s += f'<polygon points="{L},{hy + 2} ' + ' '.join(f'{x},{ridge(x, k, a):.1f}' for x in range(L, R + 1, 6)) + f' {R},{hy + 2}" fill="{c}"/>'
    s += f'<rect x="{L}" y="{hy}" width="{R - L}" height="190" fill="#0E1628"/>'
    s += '</g>' + lay(f'scenery {rid}track', f'<g clip-path="url(#{rid}pan)">' + rolling.track(rid, cam.cx, hy, bot, panes, E['size'], E['k'], rng, E['z0']) + '</g>') + f'<g clip-path="url(#{rid}pan)">'
    for m, o in ((-2.45, .05), (-1.2, .045), (.15, .035), (1.05, .05), (2.35, .05)): s += poly([cam.pt(m + .1, G1, zz(m)), cam.pt(m + .34, G1, zz(m)), cam.pt(m + .1, G0, zz(m)), cam.pt(m - .14, G0, zz(m))], '#fff', f'opacity="{o}"')
    s += '</g>' + ''.join(f'<polygon points="{P(p)}" fill="none" stroke="#C9A15A" stroke-width="2.6"/>' for p in panes)
    s += pl(r(G1 + .12), '#C9A15A', 2.4, .85) + pl(r(G1 + .18), '#C9A15A', 1.1, .6) + pl(r(.8), '#C9A15A', 1.6, .8)
    for x in edges[1:-1]:                                          # small brass studs where the posts meet the rail
        c = cam.pt(x, G1 + .12, zz(x) - .02); s += f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="3" fill="#E0B868"/>'
    q = P(r(0) + [cam.pt(XW, 0, ZE - .02), cam.pt(-XW, 0, ZE - .02)]); tile = .31; z = -4 + tile*math.floor((ZE + 4)/tile)
    s += f'<clipPath id="{rid}bow"><polygon points="{q}"/></clipPath><g clip-path="url(#{rid}bow)">'
    k = round((z + 4)/tile)                                                     # same tiles as the rest of the floor, in step with it
    for i in range(k, k + 5):
        for j in range(int(2*XW/tile) + 1):
            x = -XW + j*tile; s += poly([cam.pt(x, 0, -4 + i*tile), cam.pt(x + tile, 0, -4 + i*tile), cam.pt(x + tile, 0, -4 + (i + 1)*tile), cam.pt(x, 0, -4 + (i + 1)*tile)], '#4A1018' if (i + j) % 2 == 0 else '#3E0D15')
    s += '</g>' + poly(r(0) + r(.1)[::-1], '#140804')
    M = E['bench']; b = lambda y, d: r(y, d, M)                                        # bench: shadow, front, seat, back, buttons
    s += poly(b(0, .5) + b(0, .72)[::-1], '#000', 'opacity=".35"') + poly(b(0, .5) + b(.07, .5)[::-1], '#140804') + poly(b(.07, .5) + b(.42, .5)[::-1], '#43101B')
    s += poly(b(.42, .5) + b(.45, .1)[::-1], '#8A2433') + poly(b(.45, .1) + b(.8, .03)[::-1], f'url(#{rid}bench)') + pl(b(.45, .1), '#2A0810', 2, .7) + pl(b(.42, .5), '#C06070', 1.6, .5) + pl(b(.09, .5), '#C9A15A', 1.3, .7) + pl(b(.8, .03), '#C9A15A', 2, .9)
    sh = lambda x, y, d: cam.pt(x*(1 - d/XW), y, zz(x) - d); n = 12
    for i in range(1, n): x = -M + 2*M*i/n; s += line(sh(x, .79, .03), sh(x, .46, .1), '#3A0A14', 1.3, .8) + line(sh(x, .45, .1), sh(x, .42, .5), '#5A1420', 1, .7)
    for i in range(n): c = sh(-M + 2*M*(i + .5)/n, .63, .06); s += f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="1.7" fill="#3A0A14"/><circle cx="{c[0] - .5:.1f}" cy="{c[1] - .6:.1f}" r=".7" fill="#D08090" opacity=".7"/>'
    for sg in (-1, 1): x = sg*M; s += pl([sh(x, .8, .03), sh(x, .45, .1), sh(x, .42, .5), sh(x, .07, .5)], '#C9A15A', 1.8, .8)      # brass edge at both ends
    return s

def floor(cam, rid, E=ROUND):
    XW, ZE = E['xw'], E['ze']
    s = floor_rect(cam, -XW, ZN - 2, XW, ZE, '#3A0C14') + checker(cam, '#4A1018', '#3E0D15', (-XW, XW, -4, ZE), size=.31)
    for i in range(-4, 5):
        z = -3.7
        while z < ZE:
            c = cam.pt(i*.62, .002, z); k = cam.scale(0, 0, z); s += f'<ellipse cx="{c[0]:.1f}" cy="{c[1]:.1f}" rx="{k*.035:.1f}" ry="{k*.022:.1f}" fill="#C9A15A" opacity=".28"/>'; z += .62
    for sg in (-1, 1):
        s += poly([cam.pt(sg*(XW - .24), .001, -4), cam.pt(sg*(XW - .24), .001, ZE), cam.pt(sg*(XW - .28), .001, ZE), cam.pt(sg*(XW - .28), .001, -4)], '#C9A15A', 'opacity=".5"')
        s += poly([cam.pt(sg*XW, .001, -4), cam.pt(sg*XW, .001, ZE), cam.pt(sg*(XW - .5), .001, ZE), cam.pt(sg*(XW - .5), .001, -4)], '#000', 'opacity=".22"')
    s += f'<clipPath id="{rid}fl"><polygon points="{P([cam.pt(-XW, 0, -3), cam.pt(-XW, 0, ZE), cam.pt(XW, 0, ZE), cam.pt(XW, 0, -3)])}"/></clipPath><rect width="{W}" height="{H}" filter="url(#{rid}grain)" opacity=".7" clip-path="url(#{rid}fl)"/>'
    return s

# ------------------------------------------------------------------ the guests
def diner_arms(cam, rid, x, z, zg, d, guest, hs):
    """Two jointed arms: shoulder -> elbow at the table's far edge -> wrist on the cloth, then cuff and hand.
    hs: side (-1/1) of the hand that holds the glass, the side of the table lamp."""
    gx, gy = cam.pt(x, SIT, zg); gh = cam.scale(x, SIT, zg) * 1.8; u = gh / 200       # u: one unit of the figure art
    mir = hs < 0
    lo, hi = (39.5, 56.5) if guest == 'flapper' else (35, 60)                              # shoulder joints in the art
    if mir:
        lo, hi = 100 - hi, 100 - lo
    wsh, wel, wwr = (8, 6.6, 4.8) if guest == 'flapper' else (10.5, 9, 6.8)
    g = f'{rid}arm{int((x + 9) * 10)}'
    s = ''
    for sg in (-hs, hs):
        sh = (gx + ((lo if sg < 0 else hi) - 50) * u, gy - gh + (50 if guest == 'flapper' else 52) * u)
        el = cam.pt(x + sg * .2, .775, z + d - .06)
        holds = sg == hs
        wr = cam.pt(x + sg * .13, .795, z - .035) if holds else cam.pt(x + sg * .1, .775, z + .03)
        shapes = limb([sh, el, wr], [wsh * u, wel * u, wwr * u])
        s += f'<defs><linearGradient id="{g}{sg}" gradientUnits="userSpaceOnUse" x1="0" y1="{sh[1]:.1f}" x2="0" y2="{wr[1]:.1f}"><stop offset="0" stop-color="#33211C"/><stop offset="1" stop-color="#1A0F0E"/></linearGradient></defs>'
        # soft contact shadow of the forearm on the cloth
        for k_ in (1.0, 1.5, 2.0):
            s += f'<line x1="{el[0]:.1f}" y1="{el[1] + 2.5*u:.1f}" x2="{wr[0]:.1f}" y2="{wr[1] + 3*u:.1f}" stroke="#000" stroke-opacity=".11" stroke-width="{wwr*u*k_:.1f}" stroke-linecap="round"/>'
        s += ''.join(q + ' fill="#050203" stroke="#050203" stroke-width="1.4" stroke-linejoin="round"/>' for q in shapes)
        s += ''.join(q + f' fill="url(#{g}{sg})"/>' for q in shapes)
        s += f'<circle cx="{sh[0]:.2f}" cy="{sh[1]:.2f}" r="{wsh*u/2 + .8:.2f}" fill="#33211C"/>'         # the shoulder runs into the body: no outline there
        if holds:                                                                      # rim on the lamp side only
            def off(p, q, w0, w1):
                L = math.hypot(q[0] - p[0], q[1] - p[1]); nx, ny = -(q[1] - p[1]) / L, (q[0] - p[0]) / L
                if nx * hs < 0:
                    nx, ny = -nx, -ny
                return (p[0] + nx*w0*.42, p[1] + ny*w0*.42), (q[0] + nx*w1*.42, q[1] + ny*w1*.42)
            a0, a1 = off(sh, el, wsh*u, wel*u); b0, b1 = off(el, wr, wel*u, wwr*u)
            s += f'<path d="M{a0[0]:.1f} {a0[1]:.1f} L{a1[0]:.1f} {a1[1]:.1f} Q{el[0] + hs*wel*u*.5:.1f} {el[1] + wel*u*.3:.1f} {b0[0]:.1f} {b0[1]:.1f} L{b1[0]:.1f} {b1[1]:.1f}" stroke="{RIM}" stroke-opacity=".6" stroke-width="1" fill="none" stroke-linecap="round"/>'
        # cuff (suit) or bracelet (flapper) across the wrist
        L = math.hypot(wr[0] - el[0], wr[1] - el[1]); dx, dy = (wr[0] - el[0]) / L, (wr[1] - el[1]) / L
        cw, cl, cc = (wwr*u*.54, 2.2*u, '#CFC6B4') if guest == 'suit' else (wwr*u*.52, 1.1*u, '#C9A15A')
        s += f'<line x1="{wr[0] - dy*cw:.2f}" y1="{wr[1] + dx*cw:.2f}" x2="{wr[0] + dy*cw:.2f}" y2="{wr[1] - dx*cw:.2f}" stroke="{cc}" stroke-width="{cl:.2f}"/>'
        ang = math.degrees(math.atan2(dy, dx))
        flip = -1 if (sg < 0) else 1                                                   # palm down: the thumb is on the body side
        k = u * (.92 if guest == 'flapper' else 1.08)
        if holds:
            # glass stands on the cloth, the fingers close around its stem
            bx, by = cam.pt(x + sg * .085, .762, z - .1); gs = cam.scale(x, .76, z) * .9
            s += p3.glass_coupe(bx, by, gs, '#C88A3A' if guest == 'flapper' else '#B8782A', e=p3.tilt(cam, x, .762, z))
            hx, hy = bx, by - gs * .055
            s += f'<path d="M{wr[0] - dy*wwr*u*.36:.2f} {wr[1] + dx*wwr*u*.36:.2f} L{hx - hs*1.5*k:.2f} {hy + 3*k:.2f} L{hx - hs*3.2*k:.2f} {hy + .6*k:.2f} L{hx - hs*2.6*k:.2f} {hy - 2.4*k:.2f} L{wr[0] + dy*wwr*u*.36:.2f} {wr[1] - dx*wwr*u*.36:.2f}Z" fill="#241612" stroke="#241612" stroke-width="{1.6*k:.2f}" stroke-linejoin="round"/>'
            for j in (-.9, 1.0):                                                       # creases between the fingers
                s += f'<line x1="{hx - hs*3.4*k:.2f}" y1="{hy + j*k:.2f}" x2="{hx + hs*.6*k:.2f}" y2="{hy + (j - .3)*k:.2f}" stroke="#0A0504" stroke-width=".7"/>'
        else:
            # flat hand resting on the cloth: palm, four fingers, thumb
            s += (f'<g transform="translate({wr[0] + dx*.8*u:.2f} {wr[1] + dy*.8*u:.2f}) rotate({ang:.1f}) scale({k:.3f} {k*flip:.3f})">'
                  f'<path d="M0 -2.4 Q3 -3.6 6 -3.2 L11 -2.6 Q12.4 -2.2 11.6 -1.3 L12.6 -.9 Q13.6 -.2 12.4 .5 L12.2 1.1 Q12.6 2 11.2 2.1 L9.6 2.8 Q8.6 3.4 6 3 Q4.6 5 6.6 6 Q6.8 7.4 5 6.9 Q2 5.8 1.4 3 L0 2.4Z" fill="#241612" stroke="#0A0504" stroke-width=".5"/>'
                  f'<path d="M7 -1.3 L11.6 -1.3 M7 .4 L12.2 .6 M7 1.9 L10.8 2" stroke="#0A0504" stroke-width=".5" fill="none"/></g>')
    return s

def dining_chair(cam, rid, x, z):
    """Tall upholstered train-dining chair back (seen from the front, behind the sitter)."""
    w = .5
    b = wall_quad(cam, x - w/2, x + w/2, z, .45, 1.32)
    tl, tr = cam.pt(x - w/2, 1.32, z), cam.pt(x + w/2, 1.32, z)
    top = cam.pt(x, 1.4, z)
    s = f'<path d="M{b[0][0]:.1f} {b[0][1]:.1f} L{tl[0]:.1f} {tl[1]:.1f} Q{top[0]:.1f} {top[1] - 6:.1f} {tr[0]:.1f} {tr[1]:.1f} L{b[1][0]:.1f} {b[1][1]:.1f}Z" fill="#2A170C"/>'
    i = wall_quad(cam, x - w/2 + .05, x + w/2 - .05, z - .005, .5, 1.28)
    s += poly(i, f'url(#{rid}velvet)')
    s += f'<polygon points="{P(i)}" fill="none" stroke="#C9A15A" stroke-opacity=".5" stroke-width="1"/>'
    return s

def table_lamp(cam, rid, x, y, z):
    bx, by = cam.pt(x, y, z)
    sc = cam.scale(x, y, z)
    sh = sc * .16; sw = sc * .12
    R, my = sc * .9, by - sc * .3
    s = lay('wallglow ' + ('g3' if x > 0 else 'g1'), f'<circle cx="{bx:.1f}" cy="{my:.1f}" r="{R:.1f}" fill="url(#{rid}warmwall)"/>', (bx - R, my - R, bx + R, my + R))
    s += f'<rect x="{bx - 1.6:.1f}" y="{by - sc*.24:.1f}" width="3.2" height="{sc*.24:.1f}" fill="#C9A15A"/>'
    s += f'<ellipse cx="{bx:.1f}" cy="{by:.1f}" rx="{sc*.05:.1f}" ry="{sc*.015:.1f}" fill="#8A6A30"/>'
    s += f'<path d="M{bx - sw*.5:.1f} {by - sc*.36:.1f} L{bx + sw*.5:.1f} {by - sc*.36:.1f} L{bx + sw:.1f} {by - sc*.2:.1f} L{bx - sw:.1f} {by - sc*.2:.1f}Z" fill="url(#{rid}lampshade)"/>'
    for i in range(9):                                                        # silk fringe
        fx = bx - sw + i * sw / 4
        s += f'<line x1="{fx:.1f}" y1="{by - sc*.2:.1f}" x2="{fx:.1f}" y2="{by - sc*.17:.1f}" stroke="#C26A3A" stroke-width="1"/>'
    return s

def dining_table(cam, rid, x, z, guest=None, side=1, mirror=False, second_glass=True):
    """Small table against the wall: white cloth to the floor, fringed lamp, place settings.
    guest: (kind, hat) of a seated guest behind it (lower body hidden by the cloth)."""
    a, d = .34, .28
    s = blob(cam, rid, x, z, .55, .55)
    zg = z + .48
    cz = zg + .08                                                             # chair back plane
    LEG, SEAT = '#24140A', .46
    if guest:
        # chair: back legs, back panel, seat, (front legs come later, nearer than the table's back legs)
        s += blob(cam, rid, x, cz - .2, .32, .45)
        for lx in (x - .21, x + .21):
            s += p3.pole(cam, lx, cz - .02, .016, 0, SEAT, LEG)
        s += dining_chair(cam, rid, x, cz)
        seat = [cam.pt(x - .24, SEAT, cz), cam.pt(x + .24, SEAT, cz), cam.pt(x + .24, SEAT, cz - .44), cam.pt(x - .24, SEAT, cz - .44)]
        s += poly(seat, f'url(#{rid}velvet)')
        s += poly([cam.pt(x - .24, SEAT, cz - .44), cam.pt(x + .24, SEAT, cz - .44), cam.pt(x + .24, SEAT - .06, cz - .44), cam.pt(x - .24, SEAT - .06, cz - .44)], '#3A1418')
        # seated guest: the figure lowered so the hips sit on the seat, clipped at the table top
        cut = cam.pt(x, .76, z - d)[1]
        clip_id = f'{rid}dg{int((x + 9) * 10)}'
        gx, gy = cam.pt(x, SIT, zg); gh = cam.scale(x, SIT, zg) * 1.8
        s += lay('band', f'<clipPath id="{clip_id}"><rect x="0" y="0" width="{W}" height="{cut:.1f}"/></clipPath><g clip-path="url(#{clip_id})">'
                 + standing(cam, rid, x, zg, guest, 1.8, y0=SIT, mirror=mirror, arms=False) + '</g>', (gx - gh*.4, gy - gh*1.08, gx + gh*.4, cut))
    # table back legs
    for lx in (x - a + .06, x + a - .06):
        s += p3.pole(cam, lx, z + d - .06, .018, 0, .76, '#2A170C')
    if guest:
        # chair front legs
        for lx in (x - .21, x + .21):
            s += p3.pole(cam, lx, cz - .42, .016, 0, SEAT - .06, LEG)
        # lower legs + shoes under the table (thighs and knees are hidden by the cloth)
        kz = z + .04
        lw = .045 if guest == 'flapper' else .055
        for lx in (x - .09, x + .09):
            s += poly([cam.pt(lx - lw, .5, kz), cam.pt(lx + lw, .5, kz), cam.pt(lx + lw * .8, .06, kz - .0), cam.pt(lx - lw * .8, .06, kz - .0)], '#1A1012')
            rx_ = lx + (-lw if mirror else lw) * .8
            p0, p1 = cam.pt(rx_, .45, kz), cam.pt(rx_, .08, kz)
            s += f'<line x1="{p0[0]:.1f}" y1="{p0[1]:.1f}" x2="{p1[0]:.1f}" y2="{p1[1]:.1f}" stroke="{RIM}" stroke-opacity=".35" stroke-width="1"/>'
            shoe = [cam.pt(lx - lw, .07, kz + .01), cam.pt(lx + lw, .07, kz + .01), cam.pt(lx + lw * .95, .035, kz - .08),
                    cam.pt(lx + lw * .5, .01, kz - .12), cam.pt(lx - lw * .5, .01, kz - .12), cam.pt(lx - lw * .95, .035, kz - .08)]
            s += poly(shoe, '#0A0608')
            hs = -1 if mirror else 1                                              # highlight on the lamp side
            hl = [cam.pt(lx + hs * lw * .85, .06, kz), cam.pt(lx + hs * lw * .8, .03, kz - .08), cam.pt(lx + hs * lw * .3, .015, kz - .115)]
            s += f'<polyline points="{P(hl)}" fill="none" stroke="#8A6A50" stroke-opacity=".55" stroke-width="1"/>'
            s += blob(cam, rid, lx, kz - .08, .07, .5)
    # table front legs (behind the short front cloth, visible below its hem)
    for lx in (x - a + .06, x + a - .06):
        s += p3.pole(cam, lx, z - d + .06, .018, 0, .52, '#2A170C')
    top = [cam.pt(x - a, .76, z - d), cam.pt(x + a, .76, z - d), cam.pt(x + a, .76, z + d), cam.pt(x - a, .76, z + d)]
    s += poly(top, '#9C9482')
    hem = .5
    front = [cam.pt(x - a, .76, z - d), cam.pt(x + a, .76, z - d), cam.pt(x + a, hem, z - d - .01), cam.pt(x - a, hem, z - d - .01)]
    s += poly(front, f'url(#{rid}cloth)')
    sidex = x + side * a
    s += poly([cam.pt(sidex, .76, z - d), cam.pt(sidex, .76, z + d), cam.pt(sidex, hem, z + d), cam.pt(sidex, hem, z - d - .01)], '#4A443A')
    # scalloped hem
    n = 8
    pts = []
    for k in range(n + 1):
        px_ = x - a + k * 2 * a / n
        pts.append(cam.pt(px_, hem - (.025 if k % 2 else 0), z - d - .01))
    s += f'<polyline points="{P(pts)}" fill="none" stroke="#8A8272" stroke-width="1.2"/>'
    for k in range(1, 4):
        fx = x - a + k * 2 * a / 4
        p0, p1 = cam.pt(fx, .72, z - d - .003), cam.pt(fx, hem + .02, z - d - .01)
        s += f'<line x1="{p0[0]:.1f}" y1="{p0[1]:.1f}" x2="{p1[0]:.1f}" y2="{p1[1]:.1f}" stroke="#6A6252" stroke-opacity=".5" stroke-width="1.2"/>'
    for px_ in (-.25, .25):
        cx, cy = cam.pt(x + px_, .762, z - .05)
        sc = cam.scale(x, .76, z)
        s += f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{sc*.075:.1f}" ry="{sc*.027:.1f}" fill="#D8D2C4" stroke="#C9A15A" stroke-opacity=".6" stroke-width="1"/>'
    if guest:
        s += diner_arms(cam, rid, x, z, zg, d, guest, -side)
    if second_glass: s += p3.place_glass(cam, 'martini', x + side * .29, .76, z + .11, .9)
    s += table_lamp(cam, rid, x - side * .3, .76, z + .2)
    return s

# ------------------------------------------------------------------ scene
def scene(cam, rid):
    rng = random.Random(30); r = f'<rect width="{W}" height="{H}" fill="url(#{rid}'
    b = f'<svg class="scene" viewBox="0 0 {W} {H}" width="{W}" height="{H}" aria-hidden="true"><defs>{defs_all(rid)}{extra_defs(rid)}{wall_defs(cam, rid)}</defs><rect width="{W}" height="{H}" fill="#0C0706"/>'
    b += floor(cam, rid) + round_end(cam, rid, rng) + side_wall(cam, rid, -1, rng) + side_wall(cam, rid, 1, rng)
    T = [i*.08 for i in range(9)]                                               # where roof and walls meet the round end
    for sg in (-1, 1): q = [cam.pt(sg*cove(t)[0], cove(t)[1], ZE) for t in T]; e = cam.pt(sg*XW, 0, ZE), cam.pt(sg*XW, YC, ZE); b += pl(q, '#5A3218', 7) + pl(q, '#C9A15A', 1.6, .85) + line(*e, '#5A3218', 5) + line(*e, '#C9A15A', 1.4, .7)
    b += f'<rect width="{W}" height="300" filter="url(#{rid}woodgrain)" opacity=".1"/>' + rack(cam, rid, -1) + rack(cam, rid, 1)
    b += blob(cam, rid, *STEWARD, .3, .6) + standing(cam, rid, *STEWARD, 'waiter', 1.8, live='balance band')
    b += dining_table(cam, rid, *DTABLES[0], guest='flapper', side=1, mirror=True) + dining_table(cam, rid, *DTABLES[1], guest='suit', side=-1)
    b += lamp_pool(cam, rid, r=2.3) + table_block(cam, rid, PENDANTS, pendant_fn=tulip_pendant) + r + 'grade)"/>'
    return b + you_and_chair(cam, rid) + r + 'vig)"/></svg>'

def tulip_pendant(cam, rid, x, y, z):
    """Frosted-glass tulip on a short brass rod from the low ceiling."""
    cx_, cy_ = cam.pt(x, y, z)
    sc = cam.scale(x, y, z)
    w, h = sc * .12, sc * .16
    s = p3.cord(rid, cx_, cy_ - h * 1.1, 1.8)
    s += f'<circle cx="{cx_:.1f}" cy="{cy_ - h*.4:.1f}" r="{sc*.8:.1f}" fill="url(#{rid}glow)" opacity=".5"/>'
    s += f'<path d="M{cx_ - w*.35:.1f} {cy_ - h:.1f} L{cx_ + w*.35:.1f} {cy_ - h:.1f} Q{cx_ + w*1.1:.1f} {cy_ - h*.5:.1f} {cx_ + w:.1f} {cy_:.1f} Q{cx_:.1f} {cy_ + h*.12:.1f} {cx_ - w:.1f} {cy_:.1f} Q{cx_ - w*1.1:.1f} {cy_ - h*.5:.1f} {cx_ - w*.35:.1f} {cy_ - h:.1f}Z" fill="url(#{rid}frost)"/>'
    for k in (-.5, 0, .5):
        s += f'<path d="M{cx_ + k*w*.5:.1f} {cy_ - h*.95:.1f} Q{cx_ + k*w*1.2:.1f} {cy_ - h*.4:.1f} {cx_ + k*w*.9:.1f} {cy_:.1f}" stroke="#C8BEA6" stroke-width="1" fill="none"/>'
    s += f'<rect x="{cx_ - w*.4:.1f}" y="{cy_ - h*1.12:.1f}" width="{w*.8:.1f}" height="{h*.14:.1f}" rx="{h*.05:.1f}" fill="#C9A15A"/>'
    ty = cam.pt(x, .78, z)[1]
    s += f'<path d="M{cx_ - w*.9:.1f} {cy_:.1f} L{cx_ + w*.9:.1f} {cy_:.1f} L{cx_ + w*3.6:.1f} {ty:.1f} L{cx_ - w*3.6:.1f} {ty:.1f}Z" fill="url(#{rid}cone)" opacity=".5"/>'
    return s

if __name__ == '__main__':
    cam = Cam(**CAMP)
    frames = [frame_html('Night train', unlay(scene(cam, 't1')), cam, 'The last carriage of the night train.', 'Night train')]
    html, w = board_html(frames, 'Night train')
    os.makedirs(os.path.join(BASE, 'out'), exist_ok=True)
    open(os.path.join(BASE, 'out', 'fd-train.dc.html'), 'w').write(html)
    print(w, len(html))
