"""Night train, more depth: three views to choose from (review D10).  Usage: python3 train_depth.py  ->  out/td-{a,b,c}.dc.html
A looks down the carriage to a door, B down the last carriage to its round glass end, C keeps the view on the side wall and adds the two end walls."""
import os, sys, math, random
BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE, 'lib'))
from scene import *   # noqa
import train as tr

XW, ZN, ZE = 3.1, -1.3, 5.2                  # half width of the car, nearest and farthest point of the side walls
YC, YB = 2.25, 2.2                           # the roof curve starts at YC and is YB high (its top is above the camera, so we see the inside)
WZ = [.55, 2.15, 3.75]                       # window centres along the side walls
WW, WY0, WY1 = 1.05, .95, 1.72
RY, RD = 2.04, .36                           # luggage rack: height, depth
PIERS = [-.3, 1.35, 2.95, 4.6]               # wall lamps between the windows

line = lambda a, b, col, w, o=1: f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{col}" stroke-width="{w:.2f}"' + (f' stroke-opacity="{o}"' if o != 1 else '') + '/>'
pl = lambda pts, col, w, o=1: f'<polyline points="{P(pts)}" fill="none" stroke="{col}" stroke-width="{w:.2f}" stroke-opacity="{o}"/>'
cove = lambda t: (XW * math.cos(t), YC + YB * math.sin(t))

def defs2(cam, rid):
    far = cam.pt(-XW, 0, ZE)[0]
    g = lambda n, a, b, st: f'<linearGradient id="{rid}{n}" gradientUnits="userSpaceOnUse" x1="{a:.0f}" y1="0" x2="{b:.0f}" y2="0">' + ''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in st) + '</linearGradient>'
    wood, roof = ((0, '#1C0B07'), (.45, '#34170D'), (1, '#4A2413')), ((0, '#160A0C'), (.5, '#2C1518'), (1, '#40201F'))
    s = g('wl', 0, far, wood) + g('wr', W, W - far, wood) + g('cl', 0, far, roof) + g('cr', W, W - far, roof)
    return s + f'''<linearGradient id="{rid}endw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4E2614"/><stop offset="1" stop-color="#34180D"/></linearGradient>
<radialGradient id="{rid}next" cx="50%" cy="45%" r="75%"><stop offset="0" stop-color="#F0B266"/><stop offset=".45" stop-color="#9A5A2C"/><stop offset="1" stop-color="#3A1A10"/></radialGradient>
<radialGradient id="{rid}mglow"><stop offset="0" stop-color="#F4EAD5" stop-opacity=".4"/><stop offset=".4" stop-color="#C8D0E8" stop-opacity=".14"/><stop offset="1" stop-color="#C8D0E8" stop-opacity="0"/></radialGradient>
<linearGradient id="{rid}bench" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8E2634"/><stop offset="1" stop-color="#4A0F1A"/></linearGradient>'''

def moon(rid, x, y, r):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r*4:.1f}" fill="url(#{rid}mglow)"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#F4EAD5"/><circle cx="{x - r*.27:.1f}" cy="{y - r*.2:.1f}" r="{r*.24:.1f}" fill="#D8CFC0" opacity=".6"/>'

def side_wall(cam, rid, sg, rng, with_moon=False):
    """One long wall: panels, three windows with curtains on a night landscape, wall lamps and the roof curve with its ribs."""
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
    for k, cz in enumerate(WZ):
        z0, z1 = cz - WW/2, cz + WW/2; q = [w(z0, WY0), w(z1, WY0), w(z1, WY1), w(z0, WY1)]; n = f'{rid}sw{lr}{k}'
        xs = [p[0] for p in q]; ys = [p[1] for p in q]
        s += f'<clipPath id="{n}"><polygon points="{P(q)}"/></clipPath><g clip-path="url(#{n})">'
        s += poly(q, f'url(#{rid}night)')
        for i in range(12):
            a = w(z0 + rng.random()*WW, 1.42 + rng.random()*.3); s += f'<circle cx="{a[0]:.1f}" cy="{a[1]:.1f}" r="{.5 + rng.random()*.6:.1f}" fill="#fff" opacity="{.3 + rng.random()*.5:.2f}"/>'
        if with_moon and k == 0:
            a = w(cz + .12, 1.5); s += moon(rid, a[0], a[1], 13)
        hill = lambda f, col: poly([w(z0 + WW*i/16, f(z0 + WW*i/16)) for i in range(17)] + [w(z1, WY0 - .05), w(z0, WY0 - .05)], col)
        s += hill(lambda z: 1.3 + .07*math.sin(z*2.6 + sg) + .03*math.sin(z*7), '#0A1020') + hill(lambda z: 1.1 + .04*math.sin(z*4 + 2*sg), '#030509')
        for i in range(5):
            zz, yy = z0 + rng.random()*WW*.6, 1.0 + rng.random()*.12; s += line(w(zz, yy), w(zz + .35, yy), '#BFD0F0', 1.1, .2)
        s += poly([w(z0 + .12, WY1), w(z0 + .3, WY1), w(z0 + .5, WY0), w(z0 + .32, WY0)], '#fff', 'opacity=".05"') + '</g>'
        s += f'<polygon points="{P(q)}" fill="none" stroke="#C9A15A" stroke-width="{3.4 - k*.8:.1f}"/>'
        s += poly([w(z0 - .06, WY0 - .01), w(z1 + .06, WY0 - .01), w(z1 + .06, WY0 - .05, .1), w(z0 - .06, WY0 - .05, .1)], '#5A2E18') + line(w(z0 - .06, WY0 - .05, .1), w(z1 + .06, WY0 - .05, .1), '#C9A15A', 1.4, .8)
        for e in (-1, 1):                                                      # tied-back curtains, folds and all
            ze = cz + e*(WW/2 + .02); y0, y1 = WY0 - .04, WY1 + .05
            prof = lambda t: ze - e*(.24*(1 - t/.62)**1.5 if t < .62 else .05*math.sin((t - .62)/.38*math.pi/2))
            inn = [w(prof(i/20), y1 + (y0 - y1)*i/20, .05) for i in range(21)]
            out = [w(ze + e*.17, y1 + (y0 - y1)*i/20, .05) for i in range(21)]
            s += poly(inn + out[::-1], '#7A1E2B')
            for f, c, o in ((.25, '#3A0A14', .7), (.55, '#A83444', .55), (.8, '#3A0A14', .7)):
                s += pl([(a[0] + (b[0] - a[0])*f, a[1] + (b[1] - a[1])*f) for a, b in zip(inn, out)], c, 1.6 + 1.4*(k == 0), o)
            s += poly([inn[11], out[10], out[11], inn[12]], '#B08A45') + pl([inn[12], out[11]], '#3A0A14', 1, .7)   # the sash lies around the velvet
        s += line(w(z0 - .24, WY1 + .06, .06), w(z1 + .24, WY1 + .06, .06), '#C9A15A', 2.8 - k*.6)
    for z in [p for p in PIERS[1:] if p < ZE - .2]:
        a = w(z, 1.42, .07); k = cam.scale(sg*XW, 1.42, z); R = k*.62
        s += f'<circle cx="{a[0]:.1f}" cy="{a[1]:.1f}" r="{R:.1f}" fill="url(#{rid}warmwall)"/>' + line((a[0], a[1]), (a[0], a[1] + k*.13), '#8A6A30', k*.03)
        s += f'<path d="M{a[0] - k*.06:.1f} {a[1]:.1f} Q{a[0]:.1f} {a[1] - k*.17:.1f} {a[0] + k*.06:.1f} {a[1]:.1f}Z" fill="url(#{rid}frost)"/>'
    return s

def rack(cam, rid, sg, end=None):
    """Brass luggage rack along the wall, drawn from the far end towards us. end: where it stops (z)."""
    ZE = end or globals()["ZE"]
    xo, xi = sg*XW, sg*(XW - RD)
    q = lambda x, y, z: cam.pt(x, y, z)
    s = poly([q(xi, RY, ZN), q(xi, RY, ZE), q(xo, RY, ZE), q(xo, RY, ZN)], '#2A170C')
    for i in range(1, 6): x = xo + (xi - xo)*i/6; s += line(q(x, RY, ZN), q(x, RY, ZE), '#50321A', 1)
    items = [(4.2, .55, .24, '#5A3A20'), (3.1, .7, .3, '#6A1E22'), (2.0, .62, .22, '#2A3A4A'), (.75, .8, .3, '#5A3A20'), (-.35, .6, .22, '#3A2A1A')] if sg < 0 else \
            [(4.3, .5, .2, '#2A3A4A'), (3.3, .66, .28, '#4A3A2A'), (1.95, .7, .3, '#4A2E1E'), (.9, .55, .24, '#6A1E22'), (-.4, .75, .28, '#2A3A4A')]
    for z, L, h, col in [i for i in items if i[0] + i[1] < ZE - .1]:
        a, b = sorted((sg*(XW - .04), sg*(XW - .32)))
        s += box(cam, a, b, RY, RY + h, z, z + L, mix(col, '#000000', .35), col, mix(col, '#ffffff', .1))
        xf = sg*(XW - .322)
        for f in (.16, .84): s += line(q(xf, RY, z + L*f), q(xf, RY + h, z + L*f), '#000', 1.8, .35)
        s += line(q(xf, RY + h*.74, z), q(xf, RY + h*.74, z + L), '#000', 1, .4)
        c = [q(xf, RY + h*(.5 + .16*math.sin(math.pi*i/8)), z + L*(.4 + .2*i/8)) for i in range(9)]; s += pl(c, '#C9A15A', 1.6)
    s += poly([q(xi, RY, ZN), q(xi, RY, ZE), q(xi, RY - .035, ZE), q(xi, RY - .035, ZN)], '#6A4422') + line(q(xi, RY - .035, ZN), q(xi, RY - .035, ZE), '#C9A15A', 1.2, .7)
    s += line(q(xi, RY + .13, ZN), q(xi, RY + .13, ZE), '#C9A15A', 2)
    if end: s += line(q(xi, RY - .03, ZE), q(xi, RY + .13, ZE), '#C9A15A', 1.8) + line(q(xi, RY + .13, ZE), q(xo, RY + .13, ZE), '#C9A15A', 1.6) + line(q(xi, RY - .02, ZE), q(xo, RY - .02, ZE), '#C9A15A', 1.4)
    z = -.72
    while z < ZE:
        s += line(q(xi, RY, z), q(xi, RY + .13, z), '#C9A15A', 1.4) + line(q(xo, RY - .24, z), q(xi, RY - .02, z), '#8A6A30', 2); z += .8
    return s

def end_shape(cam, z):
    T = [i*.08 for i in range(12)]
    a = [cam.pt(-cove(t)[0], cove(t)[1], z) for t in T]; b = [cam.pt(cove(t)[0], cove(t)[1], z) for t in T]
    return [cam.pt(-XW, 0, z)] + a + b[::-1] + [cam.pt(XW, 0, z)], a, b

def door_end(cam, rid):
    """End wall with the door to the next car; through its glass that car runs on, lit."""
    e = lambda x, y, d=0: cam.pt(x, y, ZE - d); k = cam.scale(0, 1, ZE)
    q, a, b = end_shape(cam, ZE)
    s = poly(q, f'url(#{rid}endw)') + pl(a, '#C9A15A', 2.6, .8) + pl(b, '#C9A15A', 2.6, .8)
    s += line(e(-XW, .86), e(XW, .86), '#C9A15A', 1.2, .6) + line(e(-XW, 2.3), e(XW, 2.3), '#C9A15A', 2, .7)
    for sg in (-1, 1):
        for x0, x1 in ((.78, 1.62), (1.78, 2.86)):
            for y0, y1 in ((.14, .76), (.98, 2.16)): s += f'<polygon points="{P([e(sg*x0, y0), e(sg*x1, y0), e(sg*x1, y1), e(sg*x0, y1)])}" fill="none" stroke="#C9A15A" stroke-opacity=".5" stroke-width="1.1"/>'
        c = e(sg*2.32, 1.6)                                                     # inlaid fan in the wide panel
        for i in range(7):
            t = math.pi*(.12 + .76*i/6); s += line((c[0], c[1] + k*.3), (c[0] + k*.42*math.cos(t), c[1] + k*.3 - k*.62*math.sin(t)), '#B07A3A', 1.2, .55)
        x, y = e(sg*1.2, 1.55); R = k*.95
        s += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{R:.1f}" fill="url(#{rid}warmwall)"/><rect x="{x - 1.4:.1f}" y="{y:.1f}" width="2.8" height="{k*.16:.1f}" fill="#8A6A30"/><path d="M{x - k*.09:.1f} {y:.1f} Q{x:.1f} {y - k*.25:.1f} {x + k*.09:.1f} {y:.1f}Z" fill="url(#{rid}frost)"/>'
    r = lambda x0, x1, y0, y1, f, ex='': poly([e(x0, y0), e(x1, y0), e(x1, y1), e(x0, y1)], f, ex)
    s += r(-.62, .62, 0, 2.2, '#24100A') + r(-.55, .55, 0, 2.13, '#5A2E18') + f'<polygon points="{P([e(-.62, 0), e(-.62, 2.2), e(.62, 2.2), e(.62, 0)])}" fill="none" stroke="#C9A15A" stroke-width="1.8"/>'
    A = lambda R, dy=0: [e(R*math.cos(math.pi*i/20), 1.62 + R*math.sin(math.pi*i/20) + dy) for i in range(21)]
    glass = [e(.38, .92)] + A(.38) + [e(-.38, .92)]
    s += f'<clipPath id="{rid}dg"><polygon points="{P(glass)}"/></clipPath><g clip-path="url(#{rid}dg)">' + poly(glass, f'url(#{rid}next)')
    v = cam.pt(0, 1.75, 40); f = lambda x, y, t: (e(x, y)[0]*(1 - t) + v[0]*t, e(x, y)[1]*(1 - t) + (e(0, 1.35)[1])*t)
    for sg in (-1, 1):                                                          # the next car: its floor, tables and lamps getting smaller
        s += poly([f(sg*.5, .7, 0), f(sg*.12, .7, 0), f(sg*.12, .7, .75), f(sg*.5, .7, .75)], '#4A1018')
        for t in (.0, .35, .6):
            p = f(sg*.27, 1.28, t); z_ = (1 - t); s += f'<ellipse cx="{p[0]:.1f}" cy="{p[1] + 9*z_:.1f}" rx="{8*z_:.1f}" ry="{2.4*z_:.1f}" fill="#E8DCC4"/><path d="M{p[0] - 4*z_:.1f} {p[1] + 2*z_:.1f} L{p[0] + 4*z_:.1f} {p[1] + 2*z_:.1f} L{p[0] + 2.2*z_:.1f} {p[1] - 4*z_:.1f} L{p[0] - 2.2*z_:.1f} {p[1] - 4*z_:.1f}Z" fill="#FFE2B0"/>'
    s += '</g>' + f'<polygon points="{P(glass)}" fill="none" stroke="#E0B868" stroke-width="1.8"/>' + line(e(0, .92), e(0, 2.0), '#C9A15A', 1.1, .8)
    s += f'<polygon points="{P([e(-.38, .16), e(.38, .16), e(.38, .74), e(-.38, .74)])}" fill="none" stroke="#C9A15A" stroke-opacity=".65" stroke-width="1.1"/>' + line(e(.45, .98), e(.45, 1.18), '#E8CB8A', 2.6)
    x, y = e(0, 2.42); s += f'<rect x="{x - 44:.1f}" y="{y - 8:.1f}" width="88" height="15" rx="2" fill="#1A0C08" stroke="#C9A15A" stroke-width="1"/><text x="{x:.1f}" y="{y + 3.4:.1f}" text-anchor="middle" font-family="DM Sans,sans-serif" font-weight="700" font-size="8.500" letter-spacing="1.6" fill="#EBCB8B">DINING CAR</text>'
    return s + r(-XW, XW, 0, .1, '#140804') + r(-.55, .55, 0, .07, '#C9A15A', 'opacity=".6"')

def glass_end(cam, rid, rng):
    """Round end of the last car: tall panes all around, the track running away behind the train, a velvet bench under the glass."""
    zz = lambda x: ZE + 1.15*math.cos(math.pi*x/(2*XW)); N = 48
    xs = [-XW + 2*XW*i/N for i in range(N + 1)]; r = lambda y, d=0, lo=-XW, hi=XW: [cam.pt(x*(1 - d/XW), y, zz(x) - d) for x in xs if lo - 1e-6 <= x <= hi + 1e-6]
    s = poly(r(0) + r(3.6)[::-1], f'url(#{rid}endw)')
    G0, G1 = .84, 2.3; edges = [-2.86, -1.86, -.68, .68, 1.86, 2.86]; panes = []
    for a, b in zip(edges, edges[1:]):
        X = [a + .045 + (b - a - .09)*i/10 for i in range(11)]; panes.append([cam.pt(x, G0, zz(x)) for x in X] + [cam.pt(x, G1, zz(x)) for x in X[::-1]])
    s += f'<clipPath id="{rid}pan">' + ''.join(f'<polygon points="{P(p)}"/>' for p in panes) + f'</clipPath><g clip-path="url(#{rid}pan)">'
    top, bot, hy = 0, 135, 72; s += f'<rect x="200" y="{top}" width="580" height="{hy + 8}" fill="url(#{rid}night)"/>'
    for i in range(70):
        x, y = 215 + rng.random()*550, rng.random()*(hy - 14)
        if math.hypot(x - 592, y - 43) > 34: s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{.5 + rng.random()*.7:.1f}" fill="#fff" opacity="{.3 + rng.random()*.5:.2f}"/>'
    s += moon(rid, 592, 43, 11)
    s += '<polygon points="200,80 ' + ' '.join(f'{x},{hy - 9 - 7*math.sin(x/38) - 5*math.sin(x/17):.1f}' for x in range(200, 790, 8)) + ' 790,80" fill="#0A1020"/>'
    s += f'<rect x="200" y="{hy}" width="580" height="80" fill="#0C1322"/>'
    s += f'<polygon points="488,{hy} 492,{hy} 560,{bot} 420,{bot}" fill="#1A2234"/>'
    for i in range(16):                                                         # sleepers closer together the further away
        t = (i/15)**2.1; y = hy + 1.5 + (bot - hy)*t; h = (bot - hy)*t; s += line((490 - h*.72, y), (490 + h*.72, y), '#2C3850', .7 + 3*t)
    for d in (-1, 1): s += line((490 + d*.6, hy), (490 + d*(bot - hy)*.5, bot), '#A9B9DA', 1.8) + line((490 + d*17, hy), (490 + d*230, bot), '#1E2A42', 1.2)
    for d in (-1, 1):
        for t in (.12, .3, .75):                                                # telegraph poles beside the track
            x = 490 + d*(14 + 190*t); y = hy + 50*t; h = 16 + 62*t; s += line((x, y), (x, y - h), '#05070D', 1 + 2.4*t) + line((x - 3 - 8*t, y - h + 4), (x + 3 + 8*t, y - h + 4), '#05070D', 1 + 1.6*t)
    s += '</g>'
    for p in panes: s += f'<polygon points="{P(p)}" fill="none" stroke="#C9A15A" stroke-width="2.2"/>'
    for a, b in zip(edges, edges[1:]):
        m = (a + b)/2; q = [cam.pt(m - .3, G1, zz(m)), cam.pt(m - .12, G1, zz(m)), cam.pt(m + .1, G0, zz(m)), cam.pt(m - .08, G0, zz(m))]; s += poly(q, '#fff', 'opacity=".04"')
    s += pl(r(2.42), '#C9A15A', 2.2, .8) + pl(r(.84), '#C9A15A', 2, .9)
    hi = lambda y, d: r(y, d)                                                  # the floor runs on to the bench; then bench back, seat, front
    s += poly(hi(0, .5) + [cam.pt(XW, 0, ZE - .6), cam.pt(-XW, 0, ZE - .6)], '#44101A')
    s += poly(hi(.44, .06) + hi(.82, .02)[::-1], f'url(#{rid}bench)') + poly(hi(.42, .5) + hi(.42, .05)[::-1], '#8E2634') + poly(hi(.08, .5) + hi(.42, .5)[::-1], '#3E0D18') + pl(hi(.42, .5), '#C9A15A', 1.3, .7) + pl(hi(.82, .02), '#C9A15A', 1.4, .8) + poly(hi(0, .5) + hi(.08, .5)[::-1], '#140804')
    for x in [-2.7 + .45*i for i in range(13)]: s += line(cam.pt(x, .8, zz(x) - .03), cam.pt(x*.985, .46, zz(x) - .07), '#3A0A14', 1.1, .8)
    return s

BOW = .9                                      # how far the round end bulges out

def round_end(cam, rid, rng):
    """The short last carriage: the round glass end stands close behind the players. Track, hills and moon behind the glass, a velvet bench under it."""
    zz = lambda x: ZE + BOW*math.cos(math.pi*x/(2*XW)); N = 62; xs = [-XW + 2*XW*i/N for i in range(N + 1)]
    r = lambda y, d=0, m=XW: [cam.pt(x*(1 - d/XW), y, zz(x) - d) for x in xs if abs(x) <= m + 1e-6]
    G0, G1 = .86, 2.42; edges = [-2.9, -1.95, -.74, .74, 1.95, 2.9]
    s = poly(r(0) + r(3.6)[::-1], f'url(#{rid}endw)'); panes = []
    for a, b in zip(edges, edges[1:]):
        X = [a + .05 + (b - a - .1)*i/12 for i in range(13)]; panes.append([cam.pt(x, G0, zz(x)) for x in X] + [cam.pt(x, G1, zz(x)) for x in X[::-1]])
    hy, bot, L, R = 112, 196, 190, 790; mx, my = 616, 72
    s += f'<clipPath id="{rid}pan">' + ''.join(f'<polygon points="{P(p)}"/>' for p in panes) + f'</clipPath><g clip-path="url(#{rid}pan)"><rect x="{L}" y="0" width="{R - L}" height="{hy + 8}" fill="url(#{rid}night)"/>'
    for i in range(85):
        x, y = L + rng.random()*(R - L), 30 + rng.random()*(hy - 50)
        if math.hypot(x - mx, y - my) > 36: s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{.5 + rng.random()*.8:.1f}" fill="#fff" opacity="{.3 + rng.random()*.5:.2f}"/>'
    s += moon(rid, mx, my, 13)
    ridge = lambda x, k, a: hy - a - a*.7*math.sin(x/47 + k) - a*.4*math.sin(x/19 + 2*k)
    for k, a, c in ((.6, 11, '#141D33'), (2.4, 5, '#0C1322')): s += f'<polygon points="{L},{hy + 2} ' + ' '.join(f'{x},{ridge(x, k, a):.1f}' for x in range(L, R + 1, 6)) + f' {R},{hy + 2}" fill="{c}"/>'
    s += f'<rect x="{L}" y="{hy}" width="{R - L}" height="110" fill="#0E1628"/>'
    for i in range(9):                                                          # moonlight lies in long strips over the fields
        t = ((i + 1)/9)**1.8; y = hy + (bot - hy)*t
        for d in (-1, 1): x0 = 490 + d*(26 + 95*t + rng.random()*50); s += line((x0, y), (x0 + d*(40 + 110*t), y), '#5A6E98', .8 + 1.6*t, .22)
    h = bot - hy; s += f'<polygon points="489,{hy} 491,{hy} {490 + h*.92:.0f},{bot} {490 - h*.92:.0f},{bot}" fill="#1C253A"/>'
    for i in range(1, 19):                                                      # sleepers: closer together the further away
        t = (i/18)**2.3; y = hy + h*t; s += line((490 - h*t*.72, y), (490 + h*t*.72, y), '#36435F', .6 + 4*t)
    for d in (-1, 1): s += f'<polygon points="{490 + d*.5},{hy} {490 + d*(h*.5 - 1.6):.1f},{bot} {490 + d*(h*.5 + 1.6):.1f},{bot}" fill="#B9C7E4"/>'
    for d in (-1, 1):
        tops = []
        for t in (.05, .12, .26, .6):                                           # telegraph poles beside the track, joined by a wire
            x = 490 + d*(12 + 330*t); y = hy + 60*t; q = 14 + 95*t; tops.append((x, y - q + 4 + 3*t)); w_ = 1 + 3*t
            s += line((x, y), (x, y - q), '#04060C', w_) + line((x - 3 - 11*t, y - q + 4 + 3*t), (x + 3 + 11*t, y - q + 4 + 3*t), '#04060C', .9 + 2*t)
        for a, b in zip(tops, tops[1:]): s += f'<path d="M{a[0]:.1f} {a[1]:.1f} Q{(a[0] + b[0])/2:.1f} {(a[1] + b[1])/2 + 5:.1f} {b[0]:.1f} {b[1]:.1f}" fill="none" stroke="#04060C" stroke-width=".9" opacity=".8"/>'
    for m, o in ((-2.45, .05), (-1.2, .045), (.15, .035), (1.05, .05), (2.35, .05)): s += poly([cam.pt(m + .1, G1, zz(m)), cam.pt(m + .34, G1, zz(m)), cam.pt(m + .1, G0, zz(m)), cam.pt(m - .14, G0, zz(m))], '#fff', f'opacity="{o}"')
    s += '</g>' + ''.join(f'<polygon points="{P(p)}" fill="none" stroke="#C9A15A" stroke-width="2.6"/>' for p in panes)
    s += pl(r(2.54), '#C9A15A', 2.4, .85) + pl(r(2.6), '#C9A15A', 1.1, .6) + pl(r(.8), '#C9A15A', 1.6, .8)
    for x in (-1.95, 1.95, -.74, .74):                                          # small brass studs where the posts meet the rail
        c = cam.pt(x, 2.54, zz(x) - .02); s += f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="3" fill="#E0B868"/>'
    q = P(r(0) + [cam.pt(XW, 0, ZE - .02), cam.pt(-XW, 0, ZE - .02)]); tile = .31; z = -4 + tile*math.floor((ZE + 4)/tile)
    s += f'<clipPath id="{rid}bow"><polygon points="{q}"/></clipPath><g clip-path="url(#{rid}bow)">'
    k = round((z + 4)/tile)                                                     # same tiles as the rest of the floor, in step with it
    for i in range(k, k + 5):
        for j in range(20):
            x = -XW + j*tile; s += poly([cam.pt(x, 0, -4 + i*tile), cam.pt(x + tile, 0, -4 + i*tile), cam.pt(x + tile, 0, -4 + (i + 1)*tile), cam.pt(x, 0, -4 + (i + 1)*tile)], '#4A1018' if (i + j) % 2 == 0 else '#3E0D15')
    s += '</g>' + poly(r(0) + r(.1)[::-1], '#140804')
    M = 2.2; b = lambda y, d: r(y, d, M)                                        # bench: shadow, front, seat, back, buttons
    s += poly(b(0, .5) + b(0, .72)[::-1], '#000', 'opacity=".35"') + poly(b(0, .5) + b(.07, .5)[::-1], '#140804') + poly(b(.07, .5) + b(.42, .5)[::-1], '#43101B')
    s += poly(b(.42, .5) + b(.45, .1)[::-1], '#8A2433') + poly(b(.45, .1) + b(.8, .03)[::-1], f'url(#{rid}bench)') + pl(b(.45, .1), '#2A0810', 2, .7) + pl(b(.42, .5), '#C06070', 1.6, .5) + pl(b(.09, .5), '#C9A15A', 1.3, .7) + pl(b(.8, .03), '#C9A15A', 2, .9)
    sh = lambda x, y, d: cam.pt(x*(1 - d/XW), y, zz(x) - d); n = 12
    for i in range(1, n): x = -M + 2*M*i/n; s += line(sh(x, .79, .03), sh(x, .46, .1), '#3A0A14', 1.3, .8) + line(sh(x, .45, .1), sh(x, .42, .5), '#5A1420', 1, .7)
    for i in range(n): c = sh(-M + 2*M*(i + .5)/n, .63, .06); s += f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="1.7" fill="#3A0A14"/><circle cx="{c[0] - .5:.1f}" cy="{c[1] - .6:.1f}" r=".7" fill="#D08090" opacity=".7"/>'
    for sg in (-1, 1): x = sg*M; s += pl([sh(x, .8, .03), sh(x, .45, .1), sh(x, .42, .5), sh(x, .07, .5)], '#C9A15A', 1.8, .8)      # brass edge at both ends
    return s

def last_car(cam, rid):
    """Chosen by the user: B, but short, with one row of tables and little empty floor behind the players."""
    global ZE, WZ
    ZE, WZ = 3.0, [.5, 2.05]; rng = random.Random(30); b = open_(rid, cam)
    b += floor2(cam, rid, 'round') + round_end(cam, rid, rng) + side_wall(cam, rid, -1, rng) + side_wall(cam, rid, 1, rng)
    _, l, r = end_shape(cam, ZE); b += ''.join(pl(q[:9], '#5A3218', 7) + pl(q[:9], '#C9A15A', 1.6, .85) for q in (l, r)) + ''.join(line(cam.pt(x, 0, ZE), cam.pt(x, YC, ZE), '#5A3218', 5) + line(cam.pt(x, 0, ZE), cam.pt(x, YC, ZE), '#C9A15A', 1.4, .7) for x in (-XW, XW))
    b += f'<rect width="{W}" height="300" filter="url(#{rid}woodgrain)" opacity=".1"/>' + rack(cam, rid, -1, 2.62) + rack(cam, rid, 1, 2.62)
    b += blob(cam, rid, *STEWARD, .3, .6) + standing(cam, rid, *STEWARD, 'waiter', 1.8, live='balance band')
    b += tr.dining_table(cam, rid, -2.55, 1.95, guest='flapper', side=1, mirror=True) + tr.dining_table(cam, rid, 2.55, 1.95, guest='suit', side=-1)
    return b + close(cam, rid)
STEWARD = (1.74, 2.8)

def floor2(cam, rid, end, moonside=0):
    s = floor_rect(cam, -XW, ZN - 2, XW, ZE, '#3A0C14') + checker(cam, '#4A1018', '#3E0D15', (-XW, XW, -4, ZE), size=.31)
    for i in range(-4, 5):
        z = -3.7
        while z < ZE:
            c = cam.pt(i*.62, .002, z); k = cam.scale(0, 0, z); s += f'<ellipse cx="{c[0]:.1f}" cy="{c[1]:.1f}" rx="{k*.035:.1f}" ry="{k*.022:.1f}" fill="#C9A15A" opacity=".28"/>'; z += .62
    for sg in (-1, 1):
        s += poly([cam.pt(sg*(XW - .24), .001, -4), cam.pt(sg*(XW - .24), .001, ZE), cam.pt(sg*(XW - .28), .001, ZE), cam.pt(sg*(XW - .28), .001, -4)], '#C9A15A', 'opacity=".5"')
        s += poly([cam.pt(sg*XW, .001, -4), cam.pt(sg*XW, .001, ZE), cam.pt(sg*(XW - .5), .001, ZE), cam.pt(sg*(XW - .5), .001, -4)], '#000', 'opacity=".22"')
    s += f'<clipPath id="{rid}fl"><polygon points="{P([cam.pt(-XW, 0, -3), cam.pt(-XW, 0, ZE), cam.pt(XW, 0, ZE), cam.pt(XW, 0, -3)])}"/></clipPath><rect width="{W}" height="{H}" filter="url(#{rid}grain)" opacity=".7" clip-path="url(#{rid}fl)"/>'
    if moonside:
        for cz in WZ[:2]:
            s += poly([cam.pt(moonside*(XW - .05), 0, cz - .5), cam.pt(moonside*(XW - .05), 0, cz + .5), cam.pt(moonside*(XW - 1.3), 0, cz + .2), cam.pt(moonside*(XW - 1.3), 0, cz - .8)], '#9FB4E0', 'opacity=".07"')
    return s

def open_(rid, cam): return f'<svg class="scene" viewBox="0 0 {W} {H}" width="{W}" height="{H}" aria-hidden="true"><defs>{defs_all(rid)}{tr.extra_defs(rid)}{defs2(cam, rid)}</defs><rect width="{W}" height="{H}" fill="#0C0706"/>'
def close(cam, rid):
    r = f'<rect width="{W}" height="{H}" fill="url(#{rid}'
    return lamp_pool(cam, rid, r=2.3) + table_block(cam, rid, tr.PENDANTS, pendant_fn=tr.tulip_pendant) + r + 'grade)"/>' + you_and_chair(cam, rid) + r + 'vig)"/></svg>'

def long_view(cam, rid, end):
    rng = random.Random(30); b = open_(rid, cam)
    if end == 'glass': b += glass_end(cam, rid, rng)
    else: b += door_end(cam, rid)
    b += side_wall(cam, rid, -1, rng) + side_wall(cam, rid, 1, rng, end == 'door')
    b += f'<rect width="{W}" height="300" filter="url(#{rid}woodgrain)" opacity=".13"/>'
    b += floor2(cam, rid, end, 1 if end == 'door' else 0)
    b += rack(cam, rid, -1) + rack(cam, rid, 1)
    X = 2.55
    for sg in (-1, 1): b += tr.dining_table(cam, rid, sg*X, 4.25, side=-sg, second_glass=False)
    wx, wz = (1.5, 3.5); b += blob(cam, rid, wx, wz, .3, .6) + standing(cam, rid, wx, wz, 'waiter', 1.8, live='balance band')
    b += tr.dining_table(cam, rid, -X, 2.05, guest='flapper', side=1, mirror=True) + tr.dining_table(cam, rid, X, 2.05, guest='suit', side=-1)
    return b + close(cam, rid)

def corner_view(cam, rid):
    """Today's view on the side wall, now closed off by the car's two end walls and with the roof curving over."""
    rng = random.Random(30); b = open_(rid, cam); X, Z = 3.85, tr.WALLZ
    b += tr.wall(cam, rid, rng) + tr.luggage_racks(cam, rid, rng) + tr.clerestory(cam, rid)
    ribs = ''
    for i in range(-4, 6):                                                      # ribs that bend towards us with the roof
        x = i*.75 - .375; c = [(2.42 + .8*math.sin(t*.11), Z - .02 - .9*(1 - math.cos(t*.11))) for t in range(0, 12)]
        a = [cam.pt(x - .04, y, z) for y, z in c]; d = [cam.pt(x + .04, y, z) for y, z in c]; ribs += poly(a + d[::-1], '#5A3218') + pl(a, '#C9A15A', 1.1, .6) + poly([cam.pt(x - .06, 2.34, Z - .03), cam.pt(x + .06, 2.34, Z - .03), cam.pt(x + .05, 2.44, Z - .05), cam.pt(x - .05, 2.44, Z - .05)], '#C9A15A')
    ribs = line(cam.pt(-7, 2.4, Z - .02), cam.pt(7, 2.4, Z - .02), '#C9A15A', 1.6, .8) + ribs
    b += ribs + tr.floor(cam, rid, rng)
    for sg in (-1, 1):
        w = lambda z, y, d=0: cam.pt(sg*(X - d), y, z); lr = 'l' if sg < 0 else 'r'
        top = [(2.42 + .8*math.sin(t*.11), Z - .9*(1 - math.cos(t*.11))) for t in range(0, 14)]
        b += poly([w(-1.5, 0), w(Z, 0), w(Z, 2.42)] + [w(z, y) for y, z in top] + [w(-1.5, 3.6)], '#2E140C') + pl([w(Z, 0), w(Z, 2.42)] + [w(z, y) for y, z in top], '#C9A15A', 2, .8)
        b += line(w(-1.5, .86), w(Z, .86), '#C9A15A', 1.4, .6) + poly([w(-1.5, 0, .01), w(Z, 0, .01), w(Z, .1, .01), w(-1.5, .1, .01)], '#140804')
        d0, d1 = .75, 1.75                                                      # door in the end wall, lit car behind it
        b += poly([w(d0 - .08, 0, .01), w(d1 + .08, 0, .01), w(d1 + .08, 2.2, .01), w(d0 - .08, 2.2, .01)], '#1A0B07') + poly([w(d0, 0, .02), w(d1, 0, .02), w(d1, 2.12, .02), w(d0, 2.12, .02)], '#5A2E18')
        A = [w(1.25 + .34*math.cos(math.pi*i/16), 1.62 + .34*math.sin(math.pi*i/16), .03) for i in range(17)]; g = [w(1.59, .95, .03)] + A + [w(.91, .95, .03)]
        b += poly(g, f'url(#{rid}next)') + f'<polygon points="{P(g)}" fill="none" stroke="#E0B868" stroke-width="2"/>' + line(w(1.25, .95, .03), w(1.25, 1.96, .03), '#C9A15A', 1.4)
        b += f'<polygon points="{P([w(d0 - .08, 0, .01), w(d1 + .08, 0, .01), w(d1 + .08, 2.2, .01), w(d0 - .08, 2.2, .01)])}" fill="none" stroke="#C9A15A" stroke-width="2"/>' + line(w(.84, 1.0, .05), w(.84, 1.2, .05), '#E8CB8A', 3)
        b += f'<polygon points="{P([w(.91, .18, .03), w(1.59, .18, .03), w(1.59, .78, .03), w(.91, .78, .03)])}" fill="none" stroke="#C9A15A" stroke-opacity=".6" stroke-width="1.2"/>'
        a = w(2.25, 1.55, .06); k = cam.scale(X, 1.55, 2.25); b += f'<circle cx="{a[0]:.1f}" cy="{a[1]:.1f}" r="{k*.7:.1f}" fill="url(#{rid}warmwall)"/><path d="M{a[0] - k*.06:.1f} {a[1]:.1f} Q{a[0]:.1f} {a[1] - k*.17:.1f} {a[0] + k*.06:.1f} {a[1]:.1f}Z" fill="url(#{rid}frost)"/>' + line(a, (a[0], a[1] + k*.12), '#8A6A30', 3)
    b += tr.dining_table(cam, rid, -3.1, 2.3, guest='flapper', side=1, mirror=True) + tr.dining_table(cam, rid, 3.1, 2.3, guest='suit', side=-1)
    b += blob(cam, rid, 2.3, 2.25, .3, .6) + standing(cam, rid, 2.3, 2.25, 'waiter', 1.8, live='balance band')
    return b + close(cam, rid)

OPTIONS = {'a': ('A · Down the carriage', lambda c: long_view(c, 'ft', 'door')), 'b': ('B · The last carriage', lambda c: long_view(c, 'ft', 'glass')), 'c': ('C · Today\'s view with end walls', lambda c: corner_view(c, 'ft')), 'd': ('Night train', lambda c: last_car(c, 'ft'))}

if __name__ == '__main__':
    import game_screen as gs
    cam = Cam(**CAMP); m = gs.first(); old = tr.scene
    for k, (name, fn) in OPTIONS.items():
        tr.scene = lambda c, rid, fn=fn: fn(c)
        top, svg = gs.scene_svg(cam, m, 'train')
        gs.save('x', top, name, gs.TOP() + gs.side(m, gs.CHAT) + gs.room(cam, svg, m)); os.replace(os.path.join(BASE, 'out', 'gs-x.dc.html'), os.path.join(BASE, 'out', f'td-{k}.dc.html'))
    print('ok')
