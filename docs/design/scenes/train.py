"""Night train dining car background. Run: python3 train.py  ->  out/fd-train.dc.html

We look across the carriage: the far wall is the car's side with its windows, a low curved
ceiling at the top of the frame, a dining table against the wall on each side."""
import os, sys, math, random
BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE, 'lib'))
from scene import *   # noqa

WALLZ = 2.75
CEIL = 3.3
PENDANTS = [(-.5, 1.72, -.05), (.5, 1.72, -.05)]
WINDOWS = [-3.0, -1.0, 1.0, 3.0]            # window centres (x)
WIN_W, WIN_Y0, WIN_Y1 = 1.1, .92, 1.78
DTABLES = [(-3.2, 2.3), (3.2, 2.3)]          # dining tables (x, z centre)
LAMP_H = .75 + .36                           # little table lamps: top of shade

def extra_defs(rid):
    return f'''
<filter id="{rid}speed" x="-60%" y="-10%" width="220%" height="120%"><feGaussianBlur stdDeviation="1.1 .25"/></filter>
<linearGradient id="{rid}night" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#060A18"/><stop offset=".6" stop-color="#16243F"/><stop offset="1" stop-color="#34466A"/></linearGradient>
<linearGradient id="{rid}mahog" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3A160C"/><stop offset="1" stop-color="#22100A"/></linearGradient>
<linearGradient id="{rid}ceil" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3A3226"/><stop offset="1" stop-color="#6A5C46"/></linearGradient>
<linearGradient id="{rid}velvet" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#3A0A14"/><stop offset=".45" stop-color="#7A1E2B"/><stop offset=".6" stop-color="#8E2634"/><stop offset="1" stop-color="#3A0A14"/></linearGradient>
<linearGradient id="{rid}cloth" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8A8270"/><stop offset="1" stop-color="#3A352C"/></linearGradient>
<radialGradient id="{rid}lampshade" cx="50%" cy="80%" r="70%"><stop offset="0" stop-color="#FFD9A0"/><stop offset="1" stop-color="#C26A3A"/></radialGradient>
<radialGradient id="{rid}warmwall" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#FFB86A" stop-opacity=".32"/><stop offset=".5" stop-color="#FF9A4A" stop-opacity=".1"/><stop offset="1" stop-color="#FF9A4A" stop-opacity="0"/></radialGradient>
<linearGradient id="{rid}moonbeam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9FB4E0" stop-opacity=".16"/><stop offset="1" stop-color="#9FB4E0" stop-opacity="0"/></linearGradient>
<linearGradient id="{rid}frost" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#B8AE98"/><stop offset=".45" stop-color="#FFF6DE"/><stop offset="1" stop-color="#C8BEA6"/></linearGradient>'''

# ------------------------------------------------------------------ walls
def clerestory(cam, rid):
    """Tall salon car: a row of small clerestory windows and a brass cornice above the luggage racks."""
    y0, y1 = 2.48, 2.78
    rng = random.Random(77)
    xs = [-6.275 + .75 * i for i in range(17)]
    quads = [wall_quad(cam, x, x + .55, WALLZ - .002, y0, y1) for x in xs]
    top_, bot_ = cam.pt(0, y1, WALLZ)[1], cam.pt(0, y0, WALLZ)[1]
    # one continuous night sky behind the whole row
    s = f'<clipPath id="{rid}cler">' + ''.join(f'<polygon points="{P(q)}"/>' for q in quads) + f'</clipPath><g clip-path="url(#{rid}cler)">'
    s += f'<rect x="0" y="{top_:.1f}" width="{W}" height="{bot_ - top_:.1f}" fill="url(#{rid}night)"/>'
    for i in range(64):
        s += f'<circle cx="{rng.random()*W:.1f}" cy="{top_ + rng.random()*(bot_ - top_)*.9:.1f}" r="{.35 + rng.random()**2*.75:.2f}" fill="#fff" opacity="{.25 + rng.random()*.5:.2f}"/>'
    for cx_, cw in ((250, 210), (640, 150), (905, 170)):                      # thin moonlit cloud drifting across several panes
        s += f'<ellipse cx="{cx_}" cy="{bot_ - 7:.1f}" rx="{cw/2}" ry="4.5" fill="#8FA4D0" opacity=".16" filter="url(#{rid}blur2)"/>'
    s += '</g>'
    for i, (x, q) in enumerate(zip(xs, quads)):
        if i % 5 != 2:                                                        # each pane catches the lamplight differently
            gx, gw_, go = .04 + rng.random() * .3, 2 + rng.random() * 5, .04 + rng.random() * .05
            g0, g1 = cam.pt(x + gx, y1 - .02, WALLZ - .003), cam.pt(x + gx + .12, y0 + .02, WALLZ - .003)
            s += f'<line x1="{g0[0]:.1f}" y1="{g0[1]:.1f}" x2="{g1[0]:.1f}" y2="{g1[1]:.1f}" stroke="#fff" stroke-opacity="{go:.3f}" stroke-width="{gw_:.1f}"/>'
        s += f'<polygon points="{P(q)}" fill="none" stroke="#8A6A30" stroke-opacity=".6" stroke-width="1.2"/>'
        m = cam.pt(x + .275, y0, WALLZ - .003), cam.pt(x + .275, y1, WALLZ - .003)
        s += f'<line x1="{m[0][0]:.1f}" y1="{m[0][1]:.1f}" x2="{m[1][0]:.1f}" y2="{m[1][1]:.1f}" stroke="#8A6A30" stroke-opacity=".4" stroke-width="1"/>'
    for yy, w_ in ((2.9, 3.5), (2.96, 1.5)):
        a_, b_ = cam.pt(-7, yy, WALLZ - .01), cam.pt(7, yy, WALLZ - .01)
        s += f'<line x1="{a_[0]:.1f}" y1="{a_[1]:.1f}" x2="{b_[0]:.1f}" y2="{b_[1]:.1f}" stroke="#C9A15A" stroke-width="{w_}"/>'
    return s

def landscape(cam, rid, rng):
    """One continuous moonlit landscape far behind the wall, seen through every window. The hills, the poles and the streaks
    repeat every T units and are drawn twice, so that motion.py can let each of them roll past at its own speed without a seam."""
    T = W
    s = f'<rect width="{W}" height="{H}" fill="url(#{rid}night)"/>'
    mx, my = cam.pt(1.25, 1.62, WALLZ)
    for i in range(90):
        x_, y_, r_, o_ = rng.random()*W, rng.random()*170, .5 + rng.random()*.7, .25 + rng.random()*.5
        if math.hypot(x_ - mx, y_ - my) > 30:                                 # the moon outshines the stars near it
            s += f'<circle cx="{x_:.0f}" cy="{y_:.0f}" r="{r_:.1f}" fill="#fff" opacity="{o_:.2f}"/>'
    s += f'<defs><radialGradient id="{rid}moonglow"><stop offset="0" stop-color="#F4EAD5" stop-opacity=".34"/><stop offset=".4" stop-color="#C8D0E8" stop-opacity=".12"/><stop offset="1" stop-color="#C8D0E8" stop-opacity="0"/></radialGradient></defs>'
    s += f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="62" fill="url(#{rid}moonglow)"/><circle cx="{mx:.1f}" cy="{my:.1f}" r="15" fill="#F4EAD5"/><circle cx="{mx - 4:.1f}" cy="{my - 3:.1f}" r="3.5" fill="#D8CFC0" opacity=".6"/>'
    base = cam.pt(0, 1.18, WALLZ)[1]; low = cam.pt(0, WIN_Y0, WALLZ)[1] + 6
    wave = lambda x, period, ph=0: math.sin(2 * math.pi * max(1, round(T / period)) * x / T + ph)
    roll = lambda cls, q, top: lay('roll ' + cls, q + f'<g transform="translate({T} 0)">{q}</g>', (0, top, 2 * T, low))
    hill = lambda f, col: f'<polygon points="0,{low:.0f} ' + ' '.join(f'{x},{f(x):.0f}' for x in [*range(0, T, 10), T]) + f' {T},{low:.0f}" fill="{col}"/>'
    ridge = lambda x: base - 26 - 14*wave(x, 383) - 9*wave(x, 145)
    farms = [(4 + rng.random()*(T - 8), rng.random()) for i in range(12)]     # far farmhouse lights, always on the hill, never in the sky
    s += roll('far', hill(ridge, '#070B16') + ''.join(f'<circle cx="{x:.0f}" cy="{ridge(x) + 5 + r*9:.0f}" r="1.3" fill="#FFC870" opacity=".8"/>' for x, r in farms), base - 60)
    s += roll('near', hill(lambda x: base - 4 - 8*wave(x, 232, 1) - 5*wave(x, 69), '#020307'), base - 24)
    st = ''
    for i in range(28):                                                       # motion streaks, low over the fields: never above the ridge
        y = base - 1 + rng.random() * 24; w_ = 30 + rng.random()*90; x = rng.random()*(T - w_)
        st += f'<rect x="{x:.0f}" y="{y:.0f}" width="{w_:.0f}" height="1.2" fill="#BFD0F0" opacity="{.08+rng.random()*.14:.2f}"/>'
    s += roll('streak', st, base - 6)
    top = max(base - 70, cam.pt(0, WIN_Y1, WALLZ)[1] + 5)                      # the crossarm stays below the top of the glass
    n = max(1, round(T / 480))                                                # telegraph poles, blurred by speed
    s += roll('poles', ''.join(f'<g filter="url(#{rid}speed)" opacity=".85"><rect x="{x + 60:.0f}" y="{top:.0f}" width="4" height="{base + 10 - top:.0f}" fill="#05070D"/><rect x="{x + 50:.0f}" y="{top + 4:.0f}" width="24" height="3" fill="#05070D"/></g>' for x in (k * T / n for k in range(n))), base - 78)
    return s

def wall(cam, rid, rng):
    s = ''
    # window openings show the landscape through a clip path
    clips = ''.join(f'<polygon points="{P(wall_quad(cam, cx - WIN_W/2, cx + WIN_W/2, WALLZ, WIN_Y0, WIN_Y1))}"/>' for cx in WINDOWS)
    s += f'<clipPath id="{rid}win">{clips}</clipPath><!--win--><g clip-path="url(#{rid}win)">{landscape(cam, rid, rng)}</g><!--/win-->'
    # mahogany panels around the windows
    edges = [-7]
    for cx in WINDOWS:
        edges += [cx - WIN_W/2, cx + WIN_W/2]
    edges.append(7)
    for i in range(0, len(edges), 2):
        s += poly(wall_quad(cam, edges[i], edges[i+1], WALLZ, 0, CEIL), f'url(#{rid}mahog)')
    s += poly(wall_quad(cam, -7, 7, WALLZ, 0, WIN_Y0), f'url(#{rid}mahog)')
    s += poly(wall_quad(cam, -7, 7, WALLZ, WIN_Y1, CEIL), f'url(#{rid}mahog)')
    # marquetry panels under the windows, with a lighter inlay
    x = -6.9
    while x < 6.9:
        s += f'<polygon points="{P(wall_quad(cam, x, x + .82, WALLZ - .002, .16, .78))}" fill="none" stroke="#C9A15A" stroke-opacity=".4" stroke-width="1.2"/>'
        cx, cy = cam.pt(x + .41, .47, WALLZ - .003)
        sc = cam.scale(x, .47, WALLZ)
        s += f'<path d="M{cx:.1f} {cy - sc*.18:.1f} L{cx + sc*.18:.1f} {cy:.1f} L{cx:.1f} {cy + sc*.18:.1f} L{cx - sc*.18:.1f} {cy:.1f}Z" fill="#6A3A1E" opacity=".55"/>'
        x += .92
    s += f'<rect width="{W}" height="{H}" filter="url(#{rid}woodgrain)" opacity=".18"/>'
    # brass window frames + sill, and a reflection streak on the glass
    drapes = rods = ''
    for cx in WINDOWS:
        q = wall_quad(cam, cx - WIN_W/2, cx + WIN_W/2, WALLZ - .004, WIN_Y0, WIN_Y1)
        s += f'<polygon points="{P(q)}" fill="none" stroke="#C9A15A" stroke-width="3.5"/>'
        a = cam.pt(cx - WIN_W/2 + .1, WIN_Y1 - .08, WALLZ - .005); b_ = cam.pt(cx - WIN_W/2 + .4, WIN_Y0 + .1, WALLZ - .005)
        s += f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b_[0]:.1f}" y2="{b_[1]:.1f}" stroke="#fff" stroke-opacity=".06" stroke-width="10"/>'
        s += poly([cam.pt(cx - WIN_W/2 - .06, WIN_Y0, WALLZ - .01), cam.pt(cx + WIN_W/2 + .06, WIN_Y0, WALLZ - .01),
                   cam.pt(cx + WIN_W/2 + .06, WIN_Y0 - .04, WALLZ - .1), cam.pt(cx - WIN_W/2 - .06, WIN_Y0 - .04, WALLZ - .1)], '#4A2412')
        s += f'<polyline points="{P([cam.pt(cx - WIN_W/2 - .06, WIN_Y0 - .04, WALLZ - .1), cam.pt(cx + WIN_W/2 + .06, WIN_Y0 - .04, WALLZ - .1)])}" stroke="#C9A15A" stroke-opacity=".7" stroke-width="1.5" fill="none"/>'
        # tied-back velvet curtains on both sides, rod above
        for sg in (-1, 1):
            ex = cx + sg * (WIN_W/2 + .02)
            top = cam.pt(ex, WIN_Y1 + .07, WALLZ - .03); tie = cam.pt(ex - sg*.12, WIN_Y0 + .35, WALLZ - .04); bot = cam.pt(ex + sg*.05, WIN_Y0 - .02, WALLZ - .04)
            out_ = cam.pt(ex + sg*.2, WIN_Y1 + .07, WALLZ - .03); out_b = cam.pt(ex + sg*.18, WIN_Y0 - .02, WALLZ - .04)
            drapes += f'<path d="M{top[0]:.1f} {top[1]:.1f} Q{tie[0] - sg*6:.1f} {(top[1] + tie[1])/2:.1f} {tie[0]:.1f} {tie[1]:.1f} Q{bot[0]:.1f} {(tie[1] + bot[1])/2:.1f} {bot[0]:.1f} {bot[1]:.1f} L{out_b[0]:.1f} {out_b[1]:.1f} L{out_[0]:.1f} {out_[1]:.1f}Z" fill="url(#{rid}velvet)"/>'
            drapes += f'<ellipse cx="{tie[0] + sg*4:.1f}" cy="{tie[1]:.1f}" rx="5" ry="2.5" fill="#C9A15A"/>'
        rl, rr = cam.pt(cx - WIN_W/2 - .22, WIN_Y1 + .07, WALLZ - .03), cam.pt(cx + WIN_W/2 + .22, WIN_Y1 + .07, WALLZ - .03)
        rods += f'<line x1="{rl[0]:.1f}" y1="{rl[1]:.1f}" x2="{rr[0]:.1f}" y2="{rr[1]:.1f}" stroke="#C9A15A" stroke-width="2.5"/>'
    y0 = cam.pt(0, WIN_Y1 + .07, WALLZ - .03)[1]
    s += lay('drapes band', drapes, (0, y0 - 2, W, cam.pt(0, WIN_Y0 - .1, WALLZ - .04)[1] + 4), (W/2, y0)) + rods
    # brass sconces between the windows
    for i, x in enumerate((-2.0, 0.0, 2.0)):
        bx, by = cam.pt(x, 1.55, WALLZ - .03)
        sc = cam.scale(x, 1.55, WALLZ)
        R = sc * .6
        s += lay(f'wallglow w{i}', f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="{R:.1f}" fill="url(#{rid}warmwall)"/>', (bx - R, by - R, bx + R, by + R))
        s += f'<rect x="{bx - 1.5:.1f}" y="{by:.1f}" width="3" height="{sc*.12:.1f}" fill="#8A6A30"/>'
        s += f'<path d="M{bx - sc*.06:.1f} {by:.1f} Q{bx:.1f} {by - sc*.16:.1f} {bx + sc*.06:.1f} {by:.1f}Z" fill="url(#{rid}frost)"/>'
    s += poly(wall_quad(cam, -7, 7, WALLZ - .01, 0, .1), '#140804')
    return s

def luggage_racks(cam, rid, rng):
    """Brass racks above the windows with suitcases and a hatbox."""
    y, z0, z1 = 2.04, WALLZ - .36, WALLZ
    s = poly([cam.pt(-7, y, z0), cam.pt(7, y, z0), cam.pt(7, y, z1), cam.pt(-7, y, z1)], '#2A170C')
    zz = z0 + .06
    while zz < z1:                                                            # slats of the shelf
        a = cam.pt(-7, y + .001, zz); b_ = cam.pt(7, y + .001, zz)
        s += f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b_[0]:.1f}" y2="{b_[1]:.1f}" stroke="#4A2E18" stroke-width="1"/>'
        zz += .07
    s += poly([cam.pt(-7, y, z0), cam.pt(7, y, z0), cam.pt(7, y - .035, z0), cam.pt(-7, y - .035, z0)], '#5A3A1E')
    items = [(-3.6, .62, .26, '#4A2E1E'), (-2.7, .5, .2, '#2A3A4A'), (-1.4, .7, .3, '#5A3A20'), (.3, .44, .3, '#6A1E22'),
             (1.0, .58, .22, '#3A2A1A'), (2.4, .66, .28, '#4A3A2A'), (3.4, .4, .18, '#2A2A3A')]
    for x, w, h, col in items:
        zf = z0 + .04
        s += box(cam, x, x + w, y + .02, y + .02 + h, zf, zf + .3, col, mix(col, '#000000', .4), mix(col, '#ffffff', .1))
        xs = x + w if x + w < cam.C[0] else x                                  # lid seam and leather corners on the visible end
        if (x + w) * x > 0:
            a, b_ = cam.pt(xs, y + .02 + h * .72, zf), cam.pt(xs, y + .02 + h * .72, zf + .3)
            s += f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b_[0]:.1f}" y2="{b_[1]:.1f}" stroke="#000" stroke-opacity=".45" stroke-width="1"/>'
        hx, hy = cam.pt(x + w/2, y + .02 + h * .82, zf - .001)
        s += f'<path d="M{hx - 6:.1f} {hy:.1f} Q{hx:.1f} {hy - 6:.1f} {hx + 6:.1f} {hy:.1f}" stroke="#C9A15A" stroke-width="1.6" fill="none"/>'
        for fx in (.12, .88):
            a = cam.pt(x + w*fx, y + .02, zf - .001); b_ = cam.pt(x + w*fx, y + .02 + h, zf - .001)
            s += f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b_[0]:.1f}" y2="{b_[1]:.1f}" stroke="#000" stroke-opacity=".35" stroke-width="2"/>'
    a = cam.pt(-7, y + .14, z0 - .01); b_ = cam.pt(7, y + .14, z0 - .01)         # one brass guard rail
    s += f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b_[0]:.1f}" y2="{b_[1]:.1f}" stroke="#C9A15A" stroke-width="2.2"/>'
    for x in range(-6, 7):
        a = cam.pt(x, y, z0 - .01); b_ = cam.pt(x, y + .14, z0 - .01)
        s += f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b_[0]:.1f}" y2="{b_[1]:.1f}" stroke="#C9A15A" stroke-width="1.4"/>'
    a = cam.pt(-7, y - .017, z0 - .002); b_ = cam.pt(7, y - .017, z0 - .002)
    s += f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b_[0]:.1f}" y2="{b_[1]:.1f}" stroke="#C9A15A" stroke-width="1.4" stroke-opacity=".7"/>'
    for x in range(-6, 7, 2):                                                 # brackets: from the wall below, up to the shelf front
        a = cam.pt(x, y - .22, WALLZ); b_ = cam.pt(x, y, z0)
        s += f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b_[0]:.1f}" y2="{b_[1]:.1f}" stroke="#8A6A30" stroke-width="2"/>'
    return s

def floor(cam, rid, rng):
    s = floor_rect(cam, -7, -4, 7, WALLZ, '#3A0C14')
    s += checker(cam, '#4A1018', '#3E0D15', (-7, 7, -4, WALLZ), size=.3)
    # small gold medallion in every other tile
    z = -1.4
    while z < WALLZ:
        X = -5.4
        while X < 5.4:
            cx, cy = cam.pt(X + .15, .002, z + .15)
            sc = cam.scale(X, 0, z)
            s += f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{sc*.035:.1f}" ry="{sc*.022:.1f}" fill="#C9A15A" opacity=".28"/>'
            X += .6
        z += .6
    s += poly([cam.pt(-7, .001, WALLZ - .3), cam.pt(7, .001, WALLZ - .3), cam.pt(7, .001, WALLZ - .26), cam.pt(-7, .001, WALLZ - .26)], '#C9A15A', 'opacity=".45"')
    s += f'<rect y="{cam.pt(0, 0, WALLZ)[1]:.0f}" width="{W}" height="{H}" filter="url(#{rid}grain)" opacity=".7"/>'
    # cool moonlight falling in through the windows
    for cx in WINDOWS:
        q = [cam.pt(cx - WIN_W/2, 0, WALLZ - .02), cam.pt(cx + WIN_W/2, 0, WALLZ - .02), cam.pt(cx + WIN_W/2 + .3, 0, WALLZ - 1.4), cam.pt(cx - WIN_W/2 + .3, 0, WALLZ - 1.4)]
        s += poly(q, f'url(#{rid}moonbeam)')
    return s

# ------------------------------------------------------------------ dining tables
SIT = -.42                                   # a standing figure lowered by this much sits on the .46 m seat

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
            s += p3.glass_coupe(bx, by, gs, '#C88A3A' if guest == 'flapper' else '#B8782A')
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
    gx, gy = cam.pt(x + side * .29, .76, z + .11)
    if second_glass: s += p3.glass_martini(gx, gy, cam.scale(x, .76, z) * .9)
    s += table_lamp(cam, rid, x - side * .3, .76, z + .2)
    return s

# ------------------------------------------------------------------ scene
def scene(cam, rid):
    rng = random.Random(30)
    b = f'<svg class="scene" viewBox="0 0 {W} {H}" width="{W}" height="{H}" aria-hidden="true"><defs>{defs_all(rid)}{extra_defs(rid)}</defs>'
    b += f'<rect width="{W}" height="{H}" fill="#0C0706"/>'
    b += wall(cam, rid, rng)
    b += luggage_racks(cam, rid, rng)
    b += clerestory(cam, rid)
    b += floor(cam, rid, rng)
    b += dining_table(cam, rid, *DTABLES[0], guest='flapper', side=1, mirror=True)
    b += dining_table(cam, rid, *DTABLES[1], guest='suit', side=-1)
    # steward with a tray, standing in the aisle next to the right-hand table
    sx, sz = 2.35, 2.25
    b += blob(cam, rid, sx, sz, .3, .6)
    b += cast(cam, rid, sx, sz, 1.8, .45, (3.2, LAMP_H, 2.46), .3, maxlen=1.0)
    b += standing(cam, rid, sx, sz, 'waiter', 1.8, live='balance band')
    b += lamp_pool(cam, rid, r=2.3)
    b += table_block(cam, rid, PENDANTS, pendant_fn=tulip_pendant)
    b += f'<rect width="{W}" height="{H}" fill="url(#{rid}grade)"/>'
    b += you_and_chair(cam, rid)
    b += f'<rect width="{W}" height="{H}" fill="url(#{rid}vig)"/></svg>'
    return b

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
    frames = [frame_html('T1 · Night train dining car', scene(cam, 't1'), cam,
                         'Across a Pullman salon car: windows on a moonlit landscape, velvet curtains, luggage racks, clerestory windows, dining tables with fringed lamps, a steward.',
                         'Night train dining car · round 1')]
    html, w = board_html(frames, 'Night train dining car')
    os.makedirs(os.path.join(BASE, 'out'), exist_ok=True)
    open(os.path.join(BASE, 'out', 'fd-train.dc.html'), 'w').write(html)
    print(w, len(html))
