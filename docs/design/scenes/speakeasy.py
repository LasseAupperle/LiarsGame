"""Speakeasy back room background. Run: python3 speakeasy.py  ->  out/fd-speakeasy.dc.html"""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'lib'))
from scene import *   # noqa
BASE = os.path.dirname(os.path.abspath(__file__))

WALLZ = 3.9
PENDANTS = [(-.5, 1.72, -.05), (.5, 1.72, -.05)]
DOOR = dict(x0=1.45, x1=2.3, h=2.1)
DOOR_BULB = (1.875, 2.3, WALLZ - .12)
BAR = dict(back=-3.55, front=-3.05, z0=0.3, z1=3.0, h=1.05, wall=-4.0)
BAR_GLOW = (-3.9, 1.8, 1.65)
BTABLE = (3.5, 2.85)
CANDLE = (BTABLE[0], 1.07, BTABLE[1])

def extra_defs(rid):
    return f'''
<linearGradient id="{rid}enamel" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#14261A"/><stop offset=".4" stop-color="#2E5A3C"/><stop offset=".6" stop-color="#3E7050"/><stop offset="1" stop-color="#14261A"/></linearGradient>
<radialGradient id="{rid}warmwall" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#FFB86A" stop-opacity=".34"/><stop offset=".5" stop-color="#FF9A4A" stop-opacity=".1"/><stop offset="1" stop-color="#FF9A4A" stop-opacity="0"/></radialGradient>
<linearGradient id="{rid}wallshade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity=".78"/><stop offset=".55" stop-color="#000" stop-opacity=".3"/><stop offset="1" stop-color="#000" stop-opacity=".35"/></linearGradient>
<linearGradient id="{rid}sidewall" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#000" stop-opacity=".65"/><stop offset="1" stop-color="#000" stop-opacity=".2"/></linearGradient>
<linearGradient id="{rid}slot" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFE0A0"/><stop offset="1" stop-color="#FF9A40"/></linearGradient>
<linearGradient id="{rid}haze" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3A2A30" stop-opacity=".0"/><stop offset=".7" stop-color="#3A2A30" stop-opacity=".18"/><stop offset="1" stop-color="#3A2A30" stop-opacity="0"/></linearGradient>'''

# ------------------------------------------------------------------ walls
def bricks(cam, rng, rid):
    out = []
    bw, bh, gap = .3, .1, .014
    # back wall plane
    out.append(poly(wall_quad(cam, -6, 6, WALLZ, 0, 4.4), '#2A130E'))
    row = 0
    y = 0.0
    while y < 4.4:
        x = -6 - (bw / 2 if row % 2 else 0)
        while x < 6:
            c = jitter('#5A281E', rng, .45)
            if rng.random() < .06:
                c = mix(c, '#3A2A22', .5)          # soot-stained brick
            out.append(poly(wall_quad(cam, x + gap, x + bw - gap, WALLZ, y + gap, y + bh - gap), c))
            x += bw
        y += bh
        row += 1
    out.append(poly(wall_quad(cam, -6, 6, WALLZ - .002, 0, 4.4), f'url(#{rid}wallshade)'))
    return ''.join(out)

def bar_side_wall(cam, rid, rng):
    """Left side wall behind the bar (plane x = BAR['wall']), brick + shelves of bottles and jugs."""
    xw = BAR['wall']
    out = [poly(side_quad(cam, xw, -1, WALLZ, 0, 4.4), '#24100C')]
    bw, bh = .3, .1
    row, y = 0, 0.0
    while y < 4.4:
        z = -1 - (bw / 2 if row % 2 else 0)
        while z < WALLZ:
            c = jitter('#5A281E', rng, .5)
            z1_ = min(z + bw - .014, WALLZ)                                   # the last brick is cut at the corner
            if z1_ - z > .03:
                out.append(poly(side_quad(cam, xw + .001, z + .014, z1_, y + .014, y + bh - .014), c))
            z += bw
        y += bh; row += 1
    out.append(poly(side_quad(cam, xw + .002, -1, WALLZ, 0, 4.4), f'url(#{rid}sidewall)'))
    # the corner itself: both walls darken into it
    for k, op in ((.28, .16), (.14, .2), (.05, .3)):
        out.append(poly(side_quad(cam, xw + .003, WALLZ - k, WALLZ, 0, 4.4), '#000', f'opacity="{op}"'))
        out.append(poly(wall_quad(cam, xw, xw + k, WALLZ - .003, 0, 4.4), '#000', f'opacity="{op}"'))
    # shelves: boards standing out from the wall on iron brackets, stock in front of its own shadow
    DEP, TH = .15, .035
    for sy in (1.4, 1.85):
        sz0, sz1 = BAR['z0'] + .2, BAR['z1'] - .06
        out.append(poly(side_quad(cam, xw + .004, sz0, sz1 + .04, sy - .17, sy - TH), '#000', f'opacity=".42" filter="url(#{rid}blur2)"'))
        out.append(poly([cam.pt(xw, sy, sz0), cam.pt(xw + DEP, sy, sz0), cam.pt(xw + DEP, sy, sz1), cam.pt(xw, sy, sz1)], '#3C2413'))
        items = []
        z = BAR['z0'] + .3
        while z < BAR['z1'] - .2:
            bx, by = cam.pt(xw + .075, sy, z)
            sc = cam.scale(xw + .075, sy, z)
            items.append(f'<ellipse cx="{bx + sc*.02:.1f}" cy="{by:.1f}" rx="{sc*.07:.1f}" ry="{sc*.022:.1f}" fill="#000" opacity=".45"/>')
            if rng.random() < .3:   # stoneware jug with handle
                w, h = sc * .16, sc * .2
                items.append(f'<path d="M{bx - w*.5:.1f} {by:.1f} Q{bx - w*.55:.1f} {by - h*.7:.1f} {bx - w*.2:.1f} {by - h*.8:.1f} L{bx - w*.12:.1f} {by - h:.1f} L{bx + w*.12:.1f} {by - h:.1f} L{bx + w*.2:.1f} {by - h*.8:.1f} Q{bx + w*.55:.1f} {by - h*.7:.1f} {bx + w*.5:.1f} {by:.1f}Z" fill="#B8A88A"/>'
                           f'<path d="M{bx - w*.5:.1f} {by - h*.35:.1f} L{bx + w*.5:.1f} {by - h*.35:.1f} L{bx + w*.5:.1f} {by:.1f} L{bx - w*.5:.1f} {by:.1f}Z" fill="#6A4A2A"/>'
                           f'<path d="M{bx + w*.18:.1f} {by - h*.85:.1f} Q{bx + w*.7:.1f} {by - h*.8:.1f} {bx + w*.45:.1f} {by - h*.45:.1f}" stroke="#8A7A60" stroke-width="{max(1, sc*.015):.1f}" fill="none"/>'
                           f'<text x="{bx:.1f}" y="{by - h*.48:.1f}" text-anchor="middle" font-family="DM Sans,sans-serif" font-weight="800" font-size="{h*.18:.1f}" fill="#3A2A1A">XXX</text>')
                z += .22
            else:
                h = sc * (.22 + rng.random() * .1); w = sc * .07
                col = rng.choice(['#5A3A12', '#2E4A2A', '#7A4A1A', '#3A2A1A', '#6A5A2A', '#7A3A1A'])
                items.append(f'<path d="M{bx-w*.18:.1f} {by-h:.1f} L{bx+w*.18:.1f} {by-h:.1f} L{bx+w*.18:.1f} {by-h*.62:.1f} Q{bx+w*.5:.1f} {by-h*.55:.1f} {bx+w*.5:.1f} {by-h*.45:.1f} L{bx+w*.5:.1f} {by:.1f} L{bx-w*.5:.1f} {by:.1f} L{bx-w*.5:.1f} {by-h*.45:.1f} Q{bx-w*.5:.1f} {by-h*.55:.1f} {bx-w*.18:.1f} {by-h*.62:.1f}Z" fill="{col}"/>'
                           f'<rect x="{bx-w*.4:.1f}" y="{by-h*.4:.1f}" width="{w*.15:.1f}" height="{h*.3:.1f}" fill="#fff" opacity=".25"/>'
                           f'<rect x="{bx-w*.35:.1f}" y="{by-h*.3:.1f}" width="{w*.7:.1f}" height="{h*.18:.1f}" fill="#E8DCC4" opacity=".55"/>')
                z += .15 + rng.random() * .05
        # far to near, each with a contact shadow on the board
        pairs = [items[k] + items[k + 1] for k in range(0, len(items), 2)]
        for art in reversed(pairs):
            out.append(art)
        out.append(poly(side_quad(cam, xw + DEP, sz0, sz1, sy - TH, sy), '#5E3A1E'))
        a_, b_ = cam.pt(xw + DEP, sy, sz0), cam.pt(xw + DEP, sy, sz1)
        out.append(f'<line x1="{a_[0]:.1f}" y1="{a_[1]:.1f}" x2="{b_[0]:.1f}" y2="{b_[1]:.1f}" stroke="#C08A50" stroke-opacity=".55" stroke-width="1.1"/>')
        for zb in (.75, 1.45, 2.15, 2.8):                                     # iron brackets
            t0, t1, t2 = cam.pt(xw + .005, sy - TH, zb), cam.pt(xw + DEP - .02, sy - TH, zb), cam.pt(xw + .005, sy - .19, zb)
            out.append(f'<path d="M{t2[0]:.1f} {t2[1]:.1f} L{t0[0]:.1f} {t0[1]:.1f} L{t1[0]:.1f} {t1[1]:.1f} Q{t0[0] + 1:.1f} {t0[1] + 2:.1f} {t2[0]:.1f} {t2[1]:.1f}Z" fill="#17110E" stroke="#17110E" stroke-width="1.6" stroke-linejoin="round"/>')
    gx, gy = cam.pt(*BAR_GLOW)
    out.append(f'<circle cx="{gx:.1f}" cy="{gy:.1f}" r="{cam.scale(*BAR_GLOW) * 1.3:.1f}" fill="url(#{rid}warmwall)"/>')
    return ''.join(out)

def door(cam, rid):
    x0, x1, h = DOOR['x0'], DOOR['x1'], DOOR['h']
    z = WALLZ - .01
    s = poly(wall_quad(cam, x0 - .1, x1 + .1, z, 0, h + .12), '#1A0E08')          # frame
    s += poly(wall_quad(cam, x0, x1, z - .002, 0, h), '#3A2414')
    X = x0
    while X < x1 - .01:                                                       # planks
        s += f'<polygon points="{P(wall_quad(cam, X, X + .14, z - .003, 0, h))}" fill="none" stroke="#1E1008" stroke-width="1.2"/>'
        X += .14
    for yb in (.35, 1.75):                                                    # iron straps + studs
        s += poly(wall_quad(cam, x0, x1, z - .004, yb, yb + .07), '#1A1614')
        for i in range(7):
            px, py = cam.pt(x0 + .07 + i * (x1 - x0 - .14) / 6, yb + .035, z - .005)
            s += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="2.1" fill="#4A4440"/>'
    # peephole slot, open, warm light behind, two bars
    slot = wall_quad(cam, x0 + .27, x1 - .27, z - .005, 1.45, 1.58)
    s += poly(slot, f'url(#{rid}slot)')
    # its glow lies on the door; whoever passes and the bars stand dark in front of it
    sx, sy = cam.pt((x0 + x1) / 2, 1.5, z)
    s += f'<ellipse cx="{sx:.1f}" cy="{sy:.1f}" rx="{cam.scale(sx, 1.5, z) * .5:.1f}" ry="{cam.scale(sx, 1.5, z) * .22:.1f}" fill="url(#{rid}glow)" opacity=".7"/>'
    # someone walks past on the other side now and then: a head and shoulders, waiting out of sight beside the slot
    ax, ay = min(p[0] for p in slot), min(p[1] for p in slot); bx, by = max(p[0] for p in slot), max(p[1] for p in slot); sh = by - ay
    hx = ax - sh * .95
    s += lay('peep', f'<clipPath id="{rid}peep"><polygon points="{P(slot)}"/></clipPath><g clip-path="url(#{rid}peep)"><path class="passer" style="--w:{bx - ax + sh*2.1:.0f}px" d="M{hx - sh*.42:.1f} {ay + sh*.5:.1f} a{sh*.42:.1f} {sh*.4:.1f} 0 0 1 {sh*.84:.1f} 0 l0 {sh*.1:.1f} q{sh*.36:.1f} {sh*.12:.1f} {sh*.4:.1f} {sh*.6:.1f} l{-sh*1.64:.1f} 0 q{sh*.04:.1f} {-sh*.48:.1f} {sh*.4:.1f} {-sh*.6:.1f}Z" fill="#2A1208"/></g>', (ax - 2, ay - 2, bx + 2, by + 2))
    for i in (1, 2):
        xx = x0 + .27 + i * (x1 - x0 - .54) / 3
        s += poly(wall_quad(cam, xx - .006, xx + .006, z - .006, 1.45, 1.58), '#1A1210')
    s += poly(wall_quad(cam, x0 + .24, x1 - .24, z - .007, 1.42, 1.45), '#2A1E16')
    hx, hy = cam.pt(x1 - .14, 1.0, z - .01)                                   # ring handle
    s += f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="5" fill="none" stroke="#6A5A40" stroke-width="2"/>'
    # stencil over the door
    tx, ty = cam.pt((x0 + x1) / 2, 1.9, z - .005)
    s += f'<text x="{tx:.1f}" y="{ty:.1f}" text-anchor="middle" font-family="Playfair Display,serif" font-weight="700" font-size="{cam.scale((x0 + x1) / 2, 1.9, z) * .14:.1f}" fill="#E8DCC4" opacity=".6" letter-spacing="1.5">No. 18</text>'
    return s

def caged_bulb(cam, rid, x, y, z):
    bx, by = cam.pt(x, y, z)
    sc = cam.scale(x, y, z)
    r = sc * .05
    R = sc * 1.1
    s = lay('bulb', f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="{R:.1f}" fill="url(#{rid}warmwall)"/><circle cx="{bx:.1f}" cy="{by:.1f}" r="{sc * .3:.1f}" fill="url(#{rid}glow)"/>', (bx - R, by - R, bx + R, by + R))
    s += f'<rect x="{bx - r*.5:.1f}" y="{by - r*2.4:.1f}" width="{r:.1f}" height="{r*.9:.1f}" fill="#3A3028"/>'
    s += f'<line x1="{bx:.1f}" y1="{by - r*2.4:.1f}" x2="{bx:.1f}" y2="{by - r*4:.1f}" stroke="#1A1410" stroke-width="2"/>'
    s += lay('bulb glass', f'<ellipse cx="{bx:.1f}" cy="{by:.1f}" rx="{r*.75:.1f}" ry="{r:.1f}" fill="#FFF2C8"/>', (bx - r, by - r*1.2, bx + r, by + r*1.2))
    for dx in (-.7, 0, .7):
        s += f'<path d="M{bx + dx*r:.1f} {by - r*1.5:.1f} Q{bx + dx*r*1.6:.1f} {by:.1f} {bx + dx*r:.1f} {by + r*1.2:.1f}" stroke="#2A2420" stroke-width="1.2" fill="none"/>'
    s += f'<path d="M{bx - r:.1f} {by - r*.2:.1f} L{bx + r:.1f} {by - r*.2:.1f}" stroke="#2A2420" stroke-width="1.2"/>'
    return s

def candle_wall_shadows(cam, rid):
    """Guests between the candle and the back wall throw big soft shadows up the bricks."""
    lx, ly, lz = CANDLE
    gx, gy = cam.pt(lx, 1.35, WALLZ - .02)
    rx, ry = cam.scale(lx, 1.3, WALLZ) * 1.3, cam.scale(lx, 1.3, WALLZ) * .95
    out = lay('pool p0', f'<ellipse cx="{gx:.1f}" cy="{gy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="url(#{rid}warmwall)"/>', (gx - rx, gy - ry, gx + rx, gy + ry))
    out += f'<g opacity=".24" filter="url(#{rid}blur2)">'
    for gx, gz, kind, hgt in ((3.22, 3.32, 'flapper', 1.68), (3.82, 3.3, 'suit', 1.8)):
        sc_ = (WALLZ - .01 - lz) / (gz - lz)
        def onwall(px, py):
            return (lx + sc_ * (px - lx), ly + sc_ * (py - ly))
        fx, fy = onwall(gx, 0); hx, hy = onwall(gx, hgt)
        a = cam.pt(fx, fy, WALLZ - .01); b_ = cam.pt(hx, hy, WALLZ - .01)
        hpx = a[1] - b_[1]; w = hpx * .5
        art = re.sub(r'fill="[^"]+"', 'fill="#000"', person_art(kind, rid))
        art = re.sub(r'stroke="[^"]+"', 'stroke="none"', art)
        art = re.sub(r' class="[^"]+"', '', art)                              # the shadows stand still at every level
        if kind == 'suit':                                                    # matches the mirrored figure
            art = f'<g transform="translate(100 0) scale(-1 1)">{art}</g>'
        out += f'<svg x="{a[0] - w/2:.1f}" y="{b_[1]:.1f}" width="{w:.1f}" height="{hpx:.1f}" viewBox="0 0 100 200" overflow="visible">{art}</svg>'
    return out + '</g>'

def chalkboard(cam, rid):
    z = WALLZ - .01
    x0, x1, y0, y1 = -.62, .62, 1.5, 2.3
    s = poly(wall_quad(cam, x0 - .05, x1 + .05, z, y0 - .05, y1 + .05), '#4A2E18')
    s += poly(wall_quad(cam, x0, x1, z - .002, y0, y1), '#1E2420')
    sc = cam.scale(0, (y0 + y1) / 2, z)
    for txt, yy, sz, fam in [('Tonight', 2.15, .11, 'Playfair Display,serif'), ('Gin Rickey · 15¢', 1.93, .075, 'DM Sans,sans-serif'),
                             ("Bee's Knees · 20¢", 1.78, .075, 'DM Sans,sans-serif'), ('Mind the door', 1.6, .06, 'Playfair Display,serif')]:
        tx, ty = cam.pt(0, yy, z - .003)
        it = ' font-style="italic"' if 'Playfair' in fam else ''
        s += f'<text x="{tx:.1f}" y="{ty:.1f}" text-anchor="middle" font-family="{fam}"{it} font-weight="700" font-size="{sc*sz:.1f}" fill="#E8E8DC" opacity=".72">{txt}</text>'
    s += f'<path d="M{cam.pt(-.4, 2.07, z)[0]:.1f} {cam.pt(-.4, 2.07, z)[1]:.1f} L{cam.pt(.4, 2.07, z)[0]:.1f} {cam.pt(.4, 2.07, z)[1]:.1f}" stroke="#E8E8DC" stroke-opacity=".4" stroke-width="1"/>'
    return s

# ------------------------------------------------------------------ props
def barrel_end(cam, rid, x, y, z, r, tap=False, label=''):
    """A barrel lying on its side, round end facing the camera (plane z = const projects as a circle)."""
    cx, cy = cam.pt(x, y, z)
    R = cam.scale(x, y, z) * r
    s = f'<ellipse cx="{cx:.1f}" cy="{cy + R*.95:.1f}" rx="{R*1.05:.1f}" ry="{R*.16:.1f}" fill="#000" opacity=".5"/>'
    # body seen slightly from above: a band behind the end
    tb = cam.pt(x, y + r, z + .45)
    s += f'<path d="M{cx - R:.1f} {cy:.1f} L{cx - R:.1f} {tb[1] + R:.1f} Q{cx:.1f} {tb[1] - R*.05:.1f} {cx + R:.1f} {tb[1] + R:.1f} L{cx + R:.1f} {cy:.1f}Z" fill="#4A2C16"/>'
    s += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R:.1f}" fill="#7A5230"/>'
    for i in range(-3, 4):                                                    # head planks
        yy = cy + i * R * .27
        half = math.sqrt(max(0, R * R - (i * R * .27) ** 2))
        s += f'<line x1="{cx - half:.1f}" y1="{yy:.1f}" x2="{cx + half:.1f}" y2="{yy:.1f}" stroke="#4A2E16" stroke-width="1"/>'
    s += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R:.1f}" fill="none" stroke="#2A2420" stroke-width="{max(2, R*.12):.1f}"/>'
    s += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R*.9:.1f}" fill="none" stroke="#000" stroke-opacity=".3" stroke-width="{max(1, R*.06):.1f}"/>'
    s += f'<path d="M{cx - R*.6:.1f} {cy - R*.65:.1f} A{R*.9:.1f} {R*.9:.1f} 0 0 1 {cx + R*.55:.1f} {cy - R*.68:.1f}" stroke="#FFD08A" stroke-opacity=".22" stroke-width="{max(1.5, R*.08):.1f}" fill="none"/>'
    if label:
        s += f'<text x="{cx:.1f}" y="{cy + R*.12:.1f}" text-anchor="middle" font-family="DM Sans,sans-serif" font-weight="800" font-size="{R*.34:.1f}" fill="#E8DCC4" opacity=".55">{label}</text>'
    if tap:
        s += f'<rect x="{cx - R*.08:.1f}" y="{cy + R*.35:.1f}" width="{R*.16:.1f}" height="{R*.3:.1f}" fill="#B08A48"/><rect x="{cx - R*.18:.1f}" y="{cy + R*.33:.1f}" width="{R*.36:.1f}" height="{R*.07:.1f}" fill="#C9A15A"/>'
    return s

def barrel_rack(cam, rid):
    z = 3.55
    s = ''
    for xa, xb in ((-3.75, -1.85),):
        for yb in (.0, .58):
            s += poly([cam.pt(xa, yb + .04, z - .08), cam.pt(xb, yb + .04, z - .08), cam.pt(xb, yb + .1, z - .08), cam.pt(xa, yb + .1, z - .08)], '#2A1A0C')
    s += blob(cam, rid, -2.8, z, .9, .55)
    for x, lab in ((-3.4, 'GIN'), (-2.78, 'RYE'), (-2.16, '')):
        s += barrel_end(cam, rid, x, .38, z - .08, .3, tap=(lab == 'RYE'), label=lab)
    for x, lab in ((-3.09, ''), (-2.47, 'XXX')):
        s += barrel_end(cam, rid, x, .96, z - .02, .3, label=lab)
    return s

def crate(cam, x0, x1, y0, y1, z, label=''):
    d = .45
    s = box(cam, x0, x1, y0, y1, z, z + d, '#7A5A33', '#4E381E', '#8A6A40')
    xs = x1 if x1 < cam.C[0] else x0                                          # the end that faces the middle of the room
    for i in range(1, 4):
        a, b_ = cam.pt(xs, y0 + (y1 - y0) * i / 4, z), cam.pt(xs, y0 + (y1 - y0) * i / 4, z + d)
        s += f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b_[0]:.1f}" y2="{b_[1]:.1f}" stroke="#2A1C0C" stroke-width="1"/>'
    s += f'<polygon points="{P(side_quad(cam, xs, z, z + d, y0, y1))}" fill="none" stroke="#2E2010" stroke-width="2" stroke-linejoin="round"/>'
    for i in range(1, 3):                                                     # boards of the lid
        a, b_ = cam.pt(x0, y1, z + d * i / 3), cam.pt(x1, y1, z + d * i / 3)
        s += f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b_[0]:.1f}" y2="{b_[1]:.1f}" stroke="#5A4224" stroke-width="1"/>'
    for i in range(1, 4):
        yy = y0 + (y1 - y0) * i / 4
        a = cam.pt(x0, yy, z); b_ = cam.pt(x1, yy, z)
        s += f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b_[0]:.1f}" y2="{b_[1]:.1f}" stroke="#4A3318" stroke-width="1"/>'
    a, b_, c, d = cam.pt(x0, y0, z), cam.pt(x1, y1, z), cam.pt(x1, y0, z), cam.pt(x0, y1, z)
    sw = max(2, cam.scale(x0, y0, z) * .04)
    s += f'<path d="M{a[0]:.1f} {a[1]:.1f} L{b_[0]:.1f} {b_[1]:.1f} M{c[0]:.1f} {c[1]:.1f} L{d[0]:.1f} {d[1]:.1f}" stroke="#4A3318" stroke-width="{sw:.1f}"/>'
    s += f'<polygon points="{P(wall_quad(cam, x0, x1, z, y0, y1))}" fill="none" stroke="#4A3318" stroke-width="{sw:.1f}"/>'
    if label:
        tx, ty = cam.pt((x0 + x1) / 2, (y0 + y1) / 2 - .03, z - .001)
        s += f'<text x="{tx:.1f}" y="{ty:.1f}" text-anchor="middle" font-family="DM Sans,sans-serif" font-weight="800" font-size="{cam.scale(tx, y0, z) * .09:.1f}" fill="#2A1A0A" opacity=".75">{label}</text>'
    return s

def crates(cam, rid):
    s = blob(cam, rid, -1.5, 3.62, .55, .5)
    s += crate(cam, -1.85, -1.15, 0, .5, 3.4, 'MAPLE SYRUP')
    s += crate(cam, -1.75, -1.25, .5, .88, 3.48, 'TONIC')
    return s

def barrel_table(cam, rid):
    x, z = BTABLE
    s = blob(cam, rid, x, z, .45, .6)
    s += p3.barrel(cam, rid, x, z, .27, .95)
    lip = p3.front_arc(cam, x, z, .285, 28)                                   # shadow the table top throws on the staves
    s += poly(p3.proj(cam, lip, .95) + p3.proj(cam, lip, .87)[::-1], '#000', 'opacity=".4"')
    s += p3.cylinder(cam, x, z, .42, .95, 1.0, '#3A2412', '#5A3A22', n=48)
    s += f'<polygon points="{P(p3.proj(cam, p3.ring(cam, x, z, .41, 0, 48), 1.001))}" fill="none" stroke="#2A1A0C" stroke-width="1"/>'
    return s

def barrel_table_props(cam, rid):
    x, z = BTABLE
    s = ''
    # candle in a bottle
    bx, by = cam.pt(x, 1.0, z)
    sc = cam.scale(x, 1.0, z)
    s += lay('pool p0', f'<circle cx="{bx:.1f}" cy="{by - sc*.12:.1f}" r="{sc*.9:.1f}" fill="url(#{rid}candle)"/>', (bx - sc*.9, by - sc*1.02, bx + sc*.9, by + sc*.78))
    s += f'<path d="M{bx - sc*.035:.1f} {by:.1f} L{bx - sc*.035:.1f} {by - sc*.06:.1f} L{bx - sc*.012:.1f} {by - sc*.09:.1f} L{bx + sc*.012:.1f} {by - sc*.09:.1f} L{bx + sc*.035:.1f} {by - sc*.06:.1f} L{bx + sc*.035:.1f} {by:.1f}Z" fill="#2E4A2A"/>'
    s += f'<path d="M{bx - sc*.012:.1f} {by - sc*.09:.1f} L{bx - sc*.016:.1f} {by - sc*.06:.1f} M{bx + sc*.012:.1f} {by - sc*.09:.1f} L{bx + sc*.018:.1f} {by - sc*.05:.1f}" stroke="#EDE3CC" stroke-width="1.4"/>'
    s += f'<rect x="{bx - sc*.01:.1f}" y="{by - sc*.14:.1f}" width="{sc*.02:.1f}" height="{sc*.05:.1f}" fill="#EDE3CC"/>'
    s += lay('', turn(f'<ellipse cx="{bx:.1f}" cy="{by - sc*.16:.1f}" rx="{sc*.012:.1f}" ry="{sc*.026:.1f}" fill="#FFE2A0"/>', bx, by - sc*.137, 'flame f0'), (bx - 8, by - sc*.16 - 10, bx + 8, by - sc*.16 + 8))
    gx, gy = cam.pt(x - .2, 1.0, z - .1)
    s += p3.glass_highball(gx, gy, sc * .9, '#B8782A')
    gx, gy = cam.pt(x + .22, 1.0, z - .05)
    s += p3.glass_coupe(gx, gy, sc * .9, '#C88A3A')
    return s

def bar(cam, rid, rng, stock=((.9, 'coupe'), (1.55, 'high'), (2.4, 'martini')), jug=2.75):
    """Rough plank bar along the left wall; its front faces the room (plane x = BAR['front'])."""
    xb, xf, z0, z1, hgt = BAR['back'], BAR['front'], BAR['z0'], BAR['z1'], BAR['h']
    s = ''
    body, arms = barman(cam, rid, -3.78, 1.75, hgt + .05)
    # the gap he stands in, between wall and counter: it drops into the dark
    s += bar_gap(cam, rid, BAR['wall'], xb, hgt + .06, z0 - .06, z1)
    s += body
    s += poly([cam.pt(xb, hgt, z0), cam.pt(xf, hgt, z0), cam.pt(xf, hgt, z1), cam.pt(xb, hgt, z1)], '#3A1E10')
    s += poly(side_quad(cam, xf, z0, z1, 0, hgt), '#3A2210')
    z = z0
    while z < z1 - .01:                                                        # vertical planks
        s += f'<polygon points="{P(side_quad(cam, xf + .002, z, z + .16, .12, hgt - .05))}" fill="{jitter("#4A2A14", rng, .3)}" stroke="#1E1008" stroke-width="1"/>'
        z += .16
    s += poly(side_quad(cam, xf + .004, z0, z1, 0, .12), '#1E1008')
    # near end of the bar, facing the camera
    end = [cam.pt(xb - .4, 0, z0), cam.pt(xf, 0, z0), cam.pt(xf, hgt, z0), cam.pt(xb - .4, hgt, z0)]
    s += poly(end, f'url(#{rid}barend)')
    s += f'<line x1="{cam.pt(xf, 0, z0)[0]:.1f}" y1="{cam.pt(xf, 0, z0)[1]:.1f}" x2="{cam.pt(xf, hgt, z0)[0]:.1f}" y2="{cam.pt(xf, hgt, z0)[1]:.1f}" stroke="#FFD9A0" stroke-opacity=".18" stroke-width="1.5"/>'
    # thick plank top with overhang
    ox, th = .06, .06
    s += poly([cam.pt(xf + ox, hgt, z0 - ox), cam.pt(xf + ox, hgt, z1), cam.pt(xf + ox, hgt + th, z1), cam.pt(xf + ox, hgt + th, z0 - ox)], '#5A3018')
    s += poly([cam.pt(xb - .4, hgt, z0 - ox), cam.pt(xf + ox, hgt, z0 - ox), cam.pt(xf + ox, hgt + th, z0 - ox), cam.pt(xb - .4, hgt + th, z0 - ox)], '#6A3A1E')
    s += poly([cam.pt(xb, hgt + th, z0 - ox), cam.pt(xf + ox, hgt + th, z0 - ox), cam.pt(xf + ox, hgt + th, z1), cam.pt(xb, hgt + th, z1)], '#4A2614')
    s += f'<polyline points="{P([cam.pt(xb, hgt + th, z0 - ox), cam.pt(xb, hgt + th, z1)])}" fill="none" stroke="#8A5A34" stroke-opacity=".6" stroke-width="1"/>'
    s += f'<polyline points="{P([cam.pt(xb - .4, hgt + th, z0 - ox), cam.pt(xf + ox, hgt + th, z0 - ox), cam.pt(xf + ox, hgt + th, z1)])}" fill="none" stroke="#FFD9A0" stroke-opacity=".25" stroke-width="1.4"/>'
    s += cast(cam, rid, -3.78, 1.75, 1.82, .5, (-3.98, 2.0, 1.7), .38, y0=hgt + th, maxlen=.62)
    s += arms
    ty = hgt + th
    for z, kind in stock:
        gx, gy = cam.pt(xf - .16, ty, z); gs = cam.scale(xf, ty, z)
        s += {'coupe': p3.glass_coupe, 'high': p3.glass_highball, 'martini': p3.glass_martini}[kind](gx, gy, gs)
    # a stoneware jug on the counter
    jx, jy = cam.pt(xf - .2, ty, jug); js = cam.scale(xf, ty, jug)
    w, h = js * .16, js * .22
    s += f'<path d="M{jx - w*.5:.1f} {jy:.1f} Q{jx - w*.55:.1f} {jy - h*.7:.1f} {jx - w*.2:.1f} {jy - h*.8:.1f} L{jx - w*.12:.1f} {jy - h:.1f} L{jx + w*.12:.1f} {jy - h:.1f} L{jx + w*.2:.1f} {jy - h*.8:.1f} Q{jx + w*.55:.1f} {jy - h*.7:.1f} {jx + w*.5:.1f} {jy:.1f}Z" fill="#B8A88A"/><path d="M{jx - w*.5:.1f} {jy - h*.35:.1f} L{jx + w*.5:.1f} {jy - h*.35:.1f} L{jx + w*.5:.1f} {jy:.1f} L{jx - w*.5:.1f} {jy:.1f}Z" fill="#6A4A2A"/>'
    return s

def bar_stools(cam, rid):
    items = []
    for z in (2.55, 1.75, .95):
        x = BAR['front'] + .32
        items.append((cam.depth(x, 0, z), cast(cam, rid, x, z, .78, .36, BAR_GLOW, .4, maxlen=1.1) + p3.bar_stool(cam, rid, x, z)))
    return items

# ------------------------------------------------------------------ scene
def scene(cam, rid):
    rng = random.Random(18)
    b = f'<svg class="scene" viewBox="0 0 {W} {H}" width="{W}" height="{H}" aria-hidden="true"><defs>{defs_all(rid)}{extra_defs(rid)}</defs>'
    b += f'<rect width="{W}" height="{H}" fill="#0C0706"/>'
    b += bricks(cam, rng, rid)
    b += f'<rect width="{W}" height="{H}" filter="url(#{rid}grain)" opacity=".45"/>'
    b += chalkboard(cam, rid)
    b += door(cam, rid)
    b += caged_bulb(cam, rid, *DOOR_BULB)
    b += candle_wall_shadows(cam, rid)
    # floor: worn wide planks
    b += floor_rect(cam, -6, -4, 6, WALLZ, '#24150C')
    b += planks(cam, rng, '#3E2614', '#160C06', (-6, 6, -4, WALLZ), width=.22, seam=1.9)
    b += f'<rect y="{cam.pt(0, 0, WALLZ)[1]:.0f}" width="{W}" height="{H}" filter="url(#{rid}woodgrain)" opacity=".4"/>'
    b += poly(wall_quad(cam, -6, 6, WALLZ - .02, 0, .12), '#140A06')        # skirting
    # light pools on the floor
    for (lx, ly, lz), r, op in ((DOOR_BULB, 1.4, .5), (BAR_GLOW, 1.5, .35)):
        pts = circle_floor(cam, lx if lx > -3.8 else -3.0, lz - .4, r, y=0)
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        b += f'<ellipse cx="{(min(xs)+max(xs))/2:.0f}" cy="{(min(ys)+max(ys))/2:.0f}" rx="{(max(xs)-min(xs))/2:.0f}" ry="{(max(ys)-min(ys))/2:.0f}" fill="url(#{rid}pool)" opacity="{op}"/>'
    b += bar_side_wall(cam, rid, rng)
    b += crates(cam, rid)
    b += barrel_rack(cam, rid)
    # doorman beside the door (light from the bulb above: shadow falls forward)
    b += blob(cam, rid, 2.62, 3.45, .32, .6)
    b += cast(cam, rid, 2.62, 3.45, 1.95, .55, DOOR_BULB, .45, maxlen=1.3)
    b += standing(cam, rid, 2.62, 3.45, 'doorman', 1.95, live='band')
    # bar with barman, stools, everything near the bar sorted by depth
    b += bar(cam, rid, rng)
    for _, svg_ in sorted(bar_stools(cam, rid), key=lambda t: -t[0]):
        b += svg_
    # guests at the barrel table (behind it), then the table and its props
    for gx, gz, kind in ((3.22, 3.32, 'flapper'), (3.82, 3.3, 'suit')):
        b += blob(cam, rid, gx, gz, .3, .55)
        b += cast(cam, rid, gx, gz, 1.75, .4, PENDANTS[1], .3, maxlen=1.4)
        b += standing(cam, rid, gx, gz, kind, 1.8 if kind == 'suit' else 1.68, mirror=(kind == 'suit'), live='band')
    b += barrel_table(cam, rid)
    b += barrel_table_props(cam, rid)
    b += lamp_pool(cam, rid, r=2.3)
    b += table_block(cam, rid, PENDANTS, pendant_fn=enamel_pendant)
    b += f'<rect width="{W}" height="{H}" fill="url(#{rid}grade)"/>'
    b += you_and_chair(cam, rid)
    b += f'<rect width="{W}" height="{H}" fill="url(#{rid}vig)"/></svg>'
    return b

def enamel_pendant(cam, rid, x, y, z):
    """Green enamel dome shade, white inside, brass cap; cord fades into the dark."""
    cx_, cy_ = cam.pt(x, y, z)
    sc = cam.scale(x, y, z)
    w, h = sc * .17, sc * .12
    s = p3.cord(rid, cx_, cy_ - h * 1.3, 1.6)
    s += f'<circle cx="{cx_:.1f}" cy="{cy_ + sc*.02:.1f}" r="{sc*.9:.1f}" fill="url(#{rid}glow)" opacity=".5"/>'
    s += f'<path d="M{cx_ - w:.1f} {cy_:.1f} Q{cx_ - w*.9:.1f} {cy_ - h*1.1:.1f} {cx_:.1f} {cy_ - h*1.15:.1f} Q{cx_ + w*.9:.1f} {cy_ - h*1.1:.1f} {cx_ + w:.1f} {cy_:.1f}Z" fill="url(#{rid}enamel)"/>'
    s += f'<path d="M{cx_ - w*.55:.1f} {cy_ - h*.75:.1f} Q{cx_ - w*.3:.1f} {cy_ - h*1.02:.1f} {cx_ + w*.05:.1f} {cy_ - h*1.08:.1f}" stroke="#BFE0C8" stroke-opacity=".35" stroke-width="{max(1, sc*.01):.1f}" fill="none"/>'
    s += f'<rect x="{cx_ - w*.14:.1f}" y="{cy_ - h*1.35:.1f}" width="{w*.28:.1f}" height="{h*.25:.1f}" rx="{h*.06:.1f}" fill="#C9A15A"/>'
    s += f'<ellipse cx="{cx_:.1f}" cy="{cy_:.1f}" rx="{w:.1f}" ry="{w*.15:.1f}" fill="#F4EAD5"/>'
    s += f'<ellipse cx="{cx_:.1f}" cy="{cy_:.1f}" rx="{w*.45:.1f}" ry="{w*.07:.1f}" fill="#FFF8E0"/>'
    ty = cam.pt(x, .78, z)[1]
    s += f'<path d="M{cx_ - w*.9:.1f} {cy_:.1f} L{cx_ + w*.9:.1f} {cy_:.1f} L{cx_ + w*3.2:.1f} {ty:.1f} L{cx_ - w*3.2:.1f} {ty:.1f}Z" fill="url(#{rid}cone)" opacity=".5"/>'
    return s

if __name__ == '__main__':
    cam = Cam(**CAMP)
    frames = [frame_html('S1 · Speakeasy back room', scene(cam, 's1'), cam,
                         'Brick back room: hidden door with lit peephole and doorman, chalkboard menu, plank bar with barman, barrels, crates, barrel table with two guests.',
                         'Speakeasy back room · round 1')]
    html, w = board_html(frames, 'Speakeasy back room')
    os.makedirs(os.path.join(BASE, 'out'), exist_ok=True)
    open(os.path.join(BASE, 'out', 'fd-speakeasy.dc.html'), 'w').write(html)
    print(w, len(html))
