"""Scenery that rolls past the windows of the last carriage. One description in metres, two ways to show it:
still = projected into the picture as svg, live = the same shapes on planes in css 3D, which slide away from us.
We look back along the train, so everything outside moves away: down the track, and along the side windows towards the end.
motion.py asks for the live version by name (LIVE), wherever a drawing holds lay('scenery <name>', still)."""
import math
from cam import P

LIVE = {}
F, HC = 1000, 1.44                            # the view on the track: focal length in px, height of the eye above the rails in m
SG, SP = 60, 150                              # px per metre on the planes: poles / side windows
GR = 20                                       # px per metre on the ground; more makes the moving room slow and shows nothing extra
DG, DP = 7.2, 21.6                            # the ground repeats after 4 sleepers, the poles after 21.6 m
NEAR = 9.8                                    # where the ground planes begin; no larger than what the glass shows, or the browser gets slow
TS = 3.9                                      # the view in the side windows repeats after 3.9 m

CSS = '''
/* night train: the world outside slides away behind the train */
.outw{position:absolute;overflow:hidden;transform-origin:0 0}.outw div{position:absolute;transform-origin:0 0}.outw svg{position:absolute;display:block;overflow:visible}
.outw .away{transform-style:preserve-3d;will-change:transform;animation:recede calc(var(--t)*var(--v,1)) linear infinite}@keyframes recede{to{transform:translate3d(0,0,var(--d))}}
.outw .past{will-change:transform;animation:goby calc(var(--t)*var(--v,1)) linear infinite}@keyframes goby{to{transform:translate3d(var(--d),0,0)}}
.lv-lively{--v:.45}
'''

shape = lambda pts, fill, o=1: f'<polygon points="{P(pts)}" fill="{fill}"' + (f' opacity="{o:.2f}"' if o != 1 else '') + '/>'
path = lambda polys: ' '.join('M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in p) + 'Z' for p in polys)

def box(html, size, k, polys):
    """The glass: only what lies inside these polygons shows, on a layer just as large as the glass. k: picture px per css px."""
    X, Y = [x for p in polys for x, _ in p], [y for p in polys for _, y in p]
    x0, y0, x1, y1 = max(0, math.floor(min(X))), max(0, math.floor(min(Y))), min(size[0], math.ceil(max(X))), min(size[1], math.ceil(max(Y)))
    return (f'<div class="outw" style="left:{x0/k:.3f}px;top:{y0/k:.3f}px;width:{x1 - x0}px;height:{y1 - y0}px;clip-path:path(\'{path([[(x - x0, y - y0) for x, y in p] for p in polys])}\');' + (f'transform:scale({1/k:.5f});' if k != 1 else '')
            + f'" aria-hidden="true"><div style="left:{-x0}px;top:{-y0}px;width:{size[0]}px;height:{size[1]}px">{html}</div></div>')

# ------------------------------------------------------------------ behind the train
def strips(rng):
    """Moonlight in thin strips on the fields: (x, z, length)."""
    out = []
    for i in range(6):
        d = -1 if i % 2 else 1; out.append((d*(2.6 + rng.random()*3.4), DG*(i + rng.random()*.7)/6, 1.4 + rng.random()*2.4))
    return out

def track(rid, vx, hy, bot, panes, size, k, rng, z0=23.0, far=92):
    """The track, its sleepers, the poles and wires, seen from the last window. Returns the still svg; leaves the live version in LIVE."""
    pt = lambda x, h, z: (vx + F*x/z, hy + F*(HC - h)/z); zn = F*HC/(bot - hy)
    st, sl, wires, poles = strips(rng), [], [], []
    ground = []
    for r in range(int(far/DG) + 1):
        for x, z, l in st: a = NEAR + r*DG + z; ground.append(([(x - l/2, a), (x + l/2, a), (x + l/2, a + .34), (x - l/2, a + .34)], '#5A6E98', .24))
        for i in range(4): a = NEAR + r*DG + 1.8*i; ground.append(([(-1.06, a), (1.06, a), (1.06, a + .62), (-1.06, a + .62)], '#36435F', 1))
    PX, PH_, ARM = 4.8, 3.25, .55
    zs = [z0 + DP*i for i in range(-1, 6)]
    for a, b in zip(zs, zs[1:]):
        for sg in (-1, 1): wires.append((sg*(PX - ARM*.8), [(a + (b - a)*i/14, PH_ - .22 - .42*4*(i/14)*(1 - i/14)) for i in range(15)]))
    post = lambda sg: [([(sg*PX - .06, 0), (sg*PX + .06, 0), (sg*PX + .045, PH_), (sg*PX - .045, PH_)], '#04060C', 1), ([(sg*PX - ARM, PH_ - .3), (sg*PX + ARM, PH_ - .3), (sg*PX + ARM, PH_ - .2), (sg*PX - ARM, PH_ - .2)], '#04060C', 1)]
    bed = f'<polygon points="{P([(vx - 1, hy), (vx + 1, hy), (vx + (bot - hy)*.92, bot), (vx - (bot - hy)*.92, bot)])}" fill="#1C253A"/>'
    rails = ''.join(f'<polygon points="{vx + d*.4:.1f},{hy} {vx + d*((bot - hy)*.5 - 1.7):.1f},{bot} {vx + d*((bot - hy)*.5 + 1.7):.1f},{bot}" fill="#B9C7E4"/>' for d in (-1, 1))
    haze = f'<rect x="0" y="{hy}" width="{size[0]}" height="38" fill="url(#{rid}haze)"/>'         # far away everything melts into the dark
    # still
    s = bed
    for pts, c, o in ground:
        if pts[2][1] > zn: s += shape([pt(x, 0, max(z, zn*.98)) for x, z in pts], c, o)
    s += haze + rails
    for x, w in wires:
        w = [pt(x, h, z) for z, h in w]; s += f'<polyline points="{P(w)}" fill="none" stroke="#04060C" stroke-width=".9" stroke-opacity=".8"/>'
    for z in zs[:0:-1]:
        for sg in (-1, 1): s += ''.join(shape([pt(x, h, z) for x, h in pts], c) for pts, c, o in post(sg))
    # live
    svg = lambda x0, y0, x1, y1, q: f'<svg viewBox="{x0:.0f} {y0:.0f} {x1 - x0:.0f} {y1 - y0:.0f}" width="{x1 - x0:.0f}" height="{y1 - y0:.0f}" style="left:0;top:0">{q}</svg>'
    flat = lambda q: f'<svg viewBox="0 0 {size[0]} {size[1]}" width="{size[0]}" height="{size[1]}" style="left:0;top:0">{q}</svg>'
    view = lambda q: f'<div style="left:0;top:0;width:{size[0]}px;height:{size[1]}px;perspective:{F}px;perspective-origin:{vx}px {hy}px"><div style="left:{vx}px;top:{hy}px;transform-style:preserve-3d">{q}</div></div>'
    go = lambda d, t, q: f'<div class="away band" style="--d:{-d*SG:.0f}px;--t:{t}s">{q}</div>'
    gz = NEAR + (int(far/DG) + 1)*DG; g = ''.join(shape([(x*GR, -z*GR) for x, z in pts], c, o) for pts, c, o in ground)
    wr = lambda sg: f'<div style="transform:translate3d({SG*sg*(PX - ARM*.8):.1f}px,0,{F}px) rotateY(90deg) translate({SG*zs[0]:.0f}px,{SG*(HC - PH_):.0f}px)">' + svg(SG*zs[0], SG*(HC - PH_), zs[-1]*SG, SG*(HC - PH_ + 1), ''.join(f'<polyline points="{P([(z*SG, SG*(HC - h)) for z, h in w])}" fill="none" stroke="#04060C" stroke-width="2" stroke-opacity=".8"/>' for x, w in wires if x*sg > 0)) + '</div>'
    ps = ''.join(f'<div style="transform:translate3d({SG*(sg*PX - .6):.0f}px,{SG*(HC - PH_ - .1):.0f}px,{F - SG*z:.0f}px)">' + svg(SG*(sg*PX - .6), SG*(HC - PH_ - .1), SG*(sg*PX + .6), SG*HC, ''.join(shape([(x*SG, SG*(HC - h)) for x, h in pts], c) for pts, c, o in post(sg))) + '</div>' for z in zs[::-1] for sg in (-1, 1))
    LIVE[rid + 'track'] = box(flat(bed) + view(go(DG, 3.6, f'<div style="transform:translate3d(0,{SG*HC:.1f}px,{F}px) rotateX(90deg) scale({SG/GR:g}) translate({-GR*6.8:.0f}px,{-gz*GR:.0f}px)">' + svg(-GR*6.8, -gz*GR, GR*6.8, -NEAR*GR, g) + '</div>')) + flat(haze + rails) + view(go(DP, 10.8, wr(-1) + wr(1) + ps)), size, k, panes)
    return s

# ------------------------------------------------------------------ beside the train
def side(cam, rid, sg, x, y0, quads, size, k, rng, zmin, zmax):
    """What the windows of one long side show: hills, dark fields, streaks and now and then a pole, on the plane of the wall."""
    w = lambda z, y: cam.pt(sg*x, y, z); pi2 = 2*math.pi/TS; zs = [zmin - TS + (zmax - zmin + TS)*i/90 for i in range(91)]
    far = lambda z: 1.3 + .07*math.sin(2*pi2*z + sg) + .03*math.sin(4*pi2*z); near = lambda z: 1.1 + .04*math.sin(3*pi2*z + 2*sg)
    a0 = zmin - TS
    hill = lambda f, c: [([(z, f(z)) for z in zs] + [(zmax, y0 - .06), (a0, y0 - .06)], c, 1)]
    st = [(rng.random()*TS, y0 + .05 + rng.random()*.13, .16 + rng.random()*.3, .1 + rng.random()*.14) for i in range(13)]
    streak = [([(a0 + r*TS + z, y), (a0 + r*TS + z + l, y), (a0 + r*TS + z + l, y + .008), (a0 + r*TS + z, y + .008)], '#BFD0F0', o) for r in range(3) for z, y, l, o in st]
    pole = [([(z - .02, y0 - .05), (z + .02, y0 - .05), (z + .02, 1.8), (z - .02, 1.8)], '#04060C', .9) for r in range(3) for z in [1.28 - TS + r*TS]]
    layers = [(hill(far, '#0A1020'), 60), (hill(near, '#030509'), 21), (streak, 5.4), (pole, 10.8)]
    s = ''.join(shape([w(z, y) for z, y in pts], c, o) for L, t in layers for pts, c, o in L if max(p[0] for p in pts) > zmin - .5 for pts in [[(max(z, zmin - .5), y) for z, y in pts]])
    cz, cy = cam.C[2], cam.C[1]; q = ''
    for L, t in layers:
        a, b = (a0 - cz)*SP, (zmax + TS - cz)*SP
        q += f'<div class="past band" style="--d:{TS*SP:.0f}px;--t:{t}s"><svg viewBox="{a:.0f} 0 {b - a:.0f} 800" width="{b - a:.0f}" height="800" style="left:{a:.0f}px;top:0">' + ''.join(shape([((z - cz)*SP, (cy - y)*SP) for z, y in pts], c, o) for pts, c, o in L) + '</svg></div>'
    LIVE[f'{rid}side{sg}'] = box(f'<div style="left:0;top:0;width:{size[0]}px;height:{size[1]}px;perspective:{cam.f:.2f}px;perspective-origin:{cam.cx}px {cam.cy:.2f}px"><div style="left:{cam.cx}px;top:{cam.cy:.2f}px;transform:translate3d({sg*x*SP:.1f}px,0,{cam.f:.2f}px) rotateY(90deg)">{q}</div></div>', size, k, quads)
    return s
