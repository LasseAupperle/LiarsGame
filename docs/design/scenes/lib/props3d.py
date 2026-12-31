# True-3D props projected through the shared camera (no billboards).
import math
from cam import *

def ring(cam, x, z, r, y, n=40):
    return [(x + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n)) for i in range(n)]

def proj(cam, pts, y):
    return [cam.pt(px, y, pz) for px, pz in pts]

def front_arc(cam, x, z, r, n=40):
    """Points of the circle between its two silhouette edges as seen from the camera, left to right."""
    dx, dz = cam.C[0] - x, cam.C[2] - z
    mid = math.atan2(dz, dx) % (2 * math.pi)
    half = math.acos(min(1, r / math.hypot(dx, dz)))
    return [(x + r * math.cos(mid - half + 2 * half * i / n), z + r * math.sin(mid - half + 2 * half * i / n)) for i in range(n + 1)]

def barrel(cam, rid, x, z, r, h, hoops=(.05, .2, .72, .87), bulge=.16, staves=11):
    """Standing oak barrel: bulging staves, shaded round, iron hoops that follow the belly."""
    rad = lambda t: r * (1 + bulge * (1 - (2 * t - 1) ** 2))                  # radius at height fraction t
    lv = [i / 14 for i in range(15)]
    arcs = [proj(cam, front_arc(cam, x, z, rad(t), 28), t * h) for t in lv]
    outline = arcs[0] + [a[-1] for a in arcs[1:]] + arcs[-1][::-1] + [a[0] for a in arcs[-2:0:-1]]
    x0, x1 = min(p[0] for p in outline), max(p[0] for p in outline)
    g = f'{rid}brl'
    s = (f'<defs><linearGradient id="{g}" gradientUnits="userSpaceOnUse" x1="{x0:.1f}" y1="0" x2="{x1:.1f}" y2="0"><stop offset="0" stop-color="#2E1A0C"/><stop offset=".32" stop-color="#6E4524"/>'
         f'<stop offset=".5" stop-color="#7A4E2A"/><stop offset="1" stop-color="#22120A"/></linearGradient>'
         f'<linearGradient id="{g}h" gradientUnits="userSpaceOnUse" x1="{x0:.1f}" y1="0" x2="{x1:.1f}" y2="0"><stop offset="0" stop-color="#14100E"/><stop offset=".4" stop-color="#5A524A"/><stop offset="1" stop-color="#120E0C"/></linearGradient></defs>')
    s += poly(outline, f'url(#{g})')
    for k in range(1, staves):                                                # stave joints run along the belly
        i = round(28 * (.5 - .5 * math.cos(math.pi * k / staves)))
        s += f'<polyline points="{P([a[i] for a in arcs])}" fill="none" stroke="#1E1008" stroke-opacity=".75" stroke-width="1"/>'
    for t in hoops:
        t1 = t + .055
        lo = proj(cam, front_arc(cam, x, z, rad(t) * 1.012, 28), t * h); hi = proj(cam, front_arc(cam, x, z, rad(t1) * 1.012, 28), t1 * h)
        s += poly(lo + hi[::-1], f'url(#{g}h)')
        s += f'<polyline points="{P(hi)}" fill="none" stroke="#D8C8A8" stroke-opacity=".2" stroke-width=".8"/>'
    return s

def cylinder(cam, x, z, r, y0, y1, side, top, n=40, stroke=''):
    """Side band (front half, ordered) + top disc."""
    arc = front_arc(cam, x, z, r, n)
    band = proj(cam, arc, y1) + proj(cam, arc[::-1], y0)
    s = poly(band, side, stroke)
    s += poly(proj(cam, ring(cam, x, z, r, 0, n * 2), y1), top, stroke)
    return s

def pole(cam, x, z, r, y0, y1, fill, extra=''):
    a = cam.pt(x - r, y0, z); b = cam.pt(x + r, y0, z); c = cam.pt(x + r, y1, z); d = cam.pt(x - r, y1, z)
    return poly([a, b, c, d], fill, extra)

def shadow(cam, rid, x, z, r, op=.6, blur='blur2'):
    return poly(proj(cam, ring(cam, x, z, r, 0, 32), .002), '#000', f'opacity="{op}" filter="url(#{rid}{blur})"')

def rrect_pts(a, b, r, n=30):
    pts = []
    corners = [(a - r, b - r, 0), (-(a - r), b - r, 90), (-(a - r), -(b - r), 180), (a - r, -(b - r), 270)]
    for cx, cz, start in corners:
        for i in range(n + 1):
            t = math.radians(start + 90 * i / n)
            pts.append((cx + r * math.cos(t), cz + r * math.sin(t)))
    return pts

def rrect(cam, a, b, r, y, n=30):
    return proj(cam, rrect_pts(a, b, r, n), y)

def rrect_front_band(cam, a, b, r, y0, y1, n=30):
    pts = rrect_pts(a, b, r, n)
    # visible faces: outward normal pointing to the camera (z < 0 side), i.e. points on the front half
    m = len(pts)
    vis = [i for i in range(m) if pts[i][1] < -(b - r) + 1e-6 or (pts[i][1] < 0 and abs(pts[i][0]) > a - r - 1e-6)]
    # keep contiguous order: from right-front corner end to left-front corner start
    vis_pts = [pts[i] for i in sorted(vis, key=lambda i: -pts[i][0])]
    return proj(cam, vis_pts, y1) + proj(cam, vis_pts[::-1], y0)

def bentwood_chair(cam, rid, x, z, back_dir=(0, 1), col='#2A170C', seat='#4A1C12'):
    """Bentwood cafe chair, true 3D: splayed legs, thick seat, hoop back with cane panel."""
    s = shadow(cam, rid, x, z, .28, .6)
    bx, bz = back_dir
    px, pz = -bz, bx
    sc = cam.scale(x, .5, z)
    legs = [(-.17, -.17), (.17, -.17), (.17, .17), (-.17, .17)]
    legs.sort(key=lambda d: -(cam.depth(x + d[0], 0, z + d[1])))
    def leg(dx, dz):
        top = [cam.pt(x + dx * .8 - .016, .43, z + dz * .8), cam.pt(x + dx * .8 + .016, .43, z + dz * .8)]
        bot = [cam.pt(x + dx + .014, 0, z + dz), cam.pt(x + dx - .014, 0, z + dz)]
        return poly(top + bot, col)
    hx, hz = x + bx * .19, z + bz * .19
    def hoop(r, h):
        return [cam.pt(hx + px * r * math.cos(math.pi * i / 20), .47 + h * math.sin(math.pi * i / 20), hz + pz * r * math.cos(math.pi * i / 20)) for i in range(21)]
    outer, inner = hoop(.17, .44), hoop(.148, .405)
    back = f'<path d="M{P(outer).replace(" ", " L")} L{P(inner[::-1]).replace(" ", " L")} Z" fill="{col}"/>'
    in2 = hoop(.1, .3)
    cane = f'<polyline points="{P(in2)}" fill="none" stroke="{col}" stroke-width="{max(1, sc*.012):.1f}"/>'
    back_far = cam.depth(hx, .6, hz) > cam.depth(x, .6, z)
    for dx, dz in legs[:2]:
        s += leg(dx, dz)
    if back_far:
        s += cane + back
    s += cylinder(cam, x, z, .21, .42, .47, '#1E0E08', seat, n=32)
    s += f'<polygon points="{P(proj(cam, ring(cam, x, z, .205, 0, 32), .471))}" fill="none" stroke="#C9A15A" stroke-opacity=".3" stroke-width="1"/>'
    for dx, dz in legs[2:]:
        s += leg(dx, dz)
    ring_pts = proj(cam, ring(cam, x, z, .16, 0, 32), .14)
    s += f'<polygon points="{P(ring_pts)}" fill="none" stroke="{col}" stroke-width="{max(1.2, sc*.014):.1f}"/>'
    if not back_far:
        s += cane + back
    return s

def bar_stool(cam, rid, x, z):
    s = shadow(cam, rid, x, z, .26, .7)
    s += cylinder(cam, x, z, .17, 0, .025, '#1E1810', '#3A2E18', n=32)
    s += pole(cam, x, z, .022, .02, .7, '#8A6A38')
    s += pole(cam, x - .006, z, .006, .03, .69, '#F0D9A0', 'opacity=".6"')
    for k in range(3):
        t = math.radians(90 + k * 120)
        a_ = cam.pt(x + .16 * math.cos(t), .3, z + .16 * math.sin(t)); b_ = cam.pt(x + .02 * math.cos(t), .38, z + .02 * math.sin(t))
        s += f'<line x1="{a_[0]:.1f}" y1="{a_[1]:.1f}" x2="{b_[0]:.1f}" y2="{b_[1]:.1f}" stroke="#8A6A38" stroke-width="{max(1.2, cam.scale(x, .3, z) * .012):.1f}"/>'
    ringp = proj(cam, ring(cam, x, z, .16, 0, 32), .3)
    s += f'<polygon points="{P(ringp)}" fill="none" stroke="#B08A48" stroke-width="{max(1.5, cam.scale(x, .3, z) * .015):.1f}"/>'
    s += cylinder(cam, x, z, .19, .7, .78, '#2A0A0E', '#4E161A', n=32)
    s += f'<polygon points="{P(proj(cam, ring(cam, x, z, .19, 0, 32), .781))}" fill="none" stroke="#C9A15A" stroke-opacity=".7" stroke-width="1.2"/>'
    hx, hy = cam.pt(x - .06, .782, z - .06)
    s += f'<ellipse cx="{hx:.0f}" cy="{hy:.0f}" rx="{cam.scale(x, .78, z)*.08:.0f}" ry="{cam.scale(x, .78, z)*.025:.0f}" fill="#FFD9C0" opacity=".18"/>'
    return s

def cafe_table3d(cam, rid, x, z):
    s = shadow(cam, rid, x, z, .55, .6, 'blur')
    # tripod base
    for a in (90, 210, 330):
        t = math.radians(a)
        fx, fz = x + .28 * math.cos(t), z + .28 * math.sin(t)
        s += poly([cam.pt(x - .02, .1, z), cam.pt(x + .02, .1, z), cam.pt(fx + .02, 0, fz), cam.pt(fx - .02, 0, fz)], '#1A0E08')
    s += pole(cam, x, z, .035, .08, .72, '#24150C')
    s += pole(cam, x - .012, z, .008, .1, .7, '#FFD9A0', 'opacity=".12"')
    s += cylinder(cam, x, z, .4, .72, .75, '#8A6A30', '#1E1A1C', n=48)
    s += f'<polygon points="{P(proj(cam, ring(cam, x, z, .4, 0, 48), .751))}" fill="url(#{rid}marble2)" opacity=".18"/>'
    s += f'<polygon points="{P(proj(cam, ring(cam, x, z, .395, 0, 48), .752))}" fill="none" stroke="#C9A15A" stroke-opacity=".8" stroke-width="1.4"/>'
    hx_, hy_ = cam.pt(x - .12, .752, z - .1)
    s += f'<ellipse cx="{hx_:.1f}" cy="{hy_:.1f}" rx="{cam.scale(x, .75, z)*.12:.1f}" ry="{cam.scale(x, .75, z)*.03:.1f}" fill="#FFE2B0" opacity=".14"/>'
    # candle lamp + glass
    px, py = cam.pt(x, .75, z); sc = cam.scale(x, .75, z)
    s += f'<circle cx="{px:.0f}" cy="{py - sc*.1:.0f}" r="{sc*.85:.0f}" fill="url(#{rid}candle)"/>'
    s += f'<path d="M{px - sc*.04:.0f} {py:.0f} L{px - sc*.05:.0f} {py - sc*.14:.0f} Q{px:.0f} {py - sc*.2:.0f} {px + sc*.05:.0f} {py - sc*.14:.0f} L{px + sc*.04:.0f} {py:.0f}Z" fill="#F7DFA8" opacity=".55"/>'
    s += f'<ellipse cx="{px:.0f}" cy="{py - sc*.09:.0f}" rx="{sc*.012:.1f}" ry="{sc*.03:.1f}" fill="#FFF1C4"/>'
    s += place_glass(cam, 'coupe', x + .18, .75, z - .05, .7)
    return s

def tilt(cam, x, y, z):
    """How open a small level circle looks at this spot: its height divided by its width."""
    return max(.2, min(.75, (cam.pt(x, y, z - .02)[1] - cam.pt(x, y, z + .02)[1]) / (.04 * cam.scale(x, y, z))))

HELD_TILT = .4                                                                # a glass in someone's hand is higher up and further away

def _ell(x, y, rx, e, **k):
    return f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{rx * e:.1f}" ' + ' '.join(f'{a.replace("_", "-")}="{v}"' for a, v in k.items()) + '/>'

def _rim(x, y, r, e, w):
    """Glass rim: a thin ring, brighter along the near edge."""
    return (_ell(x, y, r, e, fill='#E6F2F0', fill_opacity='.07', stroke='#DCEBE8', stroke_opacity='.5', stroke_width=f'{w:.1f}') +
            f'<path d="M{x - r*.94:.1f} {y + r*e*.34:.1f} A{r:.1f} {r*e:.1f} 0 0 0 {x + r*.6:.1f} {y + r*e*.8:.1f}" stroke="#fff" stroke-opacity=".6" stroke-width="{w:.1f}" fill="none"/>')

def glass_coupe(x, y, s, liquid='#C88A3A', garnish='#9E1A1A', e=HELD_TILT):
    """Coupe, ~0.16 m tall. s = pixels per metre, (x, y) = middle of the foot, e = how open circles look there (tilt)."""
    w, h = s * .11, s * .16
    r, yr = w * .5, y - h                                                      # rim
    rl, yl = w * .45, y - h * .93                                              # surface of the drink
    ys, lw = y - h * .5, max(.6, w * .05)                                      # bottom of the bowl
    bowl = lambda r_, y_, b: f'M{x - r_:.1f} {y_:.1f} C{x - r_*.96:.1f} {y_ + (b - y_)*.75:.1f} {x - r_*.45:.1f} {b:.1f} {x:.1f} {b:.1f} C{x + r_*.45:.1f} {b:.1f} {x + r_*.96:.1f} {y_ + (b - y_)*.75:.1f} {x + r_:.1f} {y_:.1f} A{r_:.1f} {r_*e:.1f} 0 0 0 {x - r_:.1f} {y_:.1f}Z'
    return (_ell(x, y, w*.36, e, fill='#CFE3E0', fill_opacity='.3', stroke='#CFE3E0', stroke_opacity='.5', stroke_width=f'{lw*.8:.1f}') +
            f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x:.1f}" y2="{ys:.1f}" stroke="#CFE3E0" stroke-opacity=".75" stroke-width="{max(.8, w*.06):.1f}"/>'
            f'<path d="{bowl(r, yr, ys)}" fill="#CFE3E0" opacity=".24"/><path d="{bowl(rl, yl, ys - h*.03)}" fill="{liquid}" opacity=".92"/>' +
            _ell(x, yl, rl, e, fill='#F0C070', opacity='.55') +
            f'<circle cx="{x + w*.16:.1f}" cy="{yl - w*.04:.1f}" r="{w*.09:.1f}" fill="{garnish}"/>' + _rim(x, yr, r, e, lw) +
            f'<path d="M{x - w*.43:.1f} {yr + h*.13:.1f} Q{x - w*.36:.1f} {yr + h*.36:.1f} {x - w*.16:.1f} {yr + h*.44:.1f}" stroke="#fff" stroke-opacity=".5" stroke-width="{lw:.1f}" fill="none"/>')

def glass_martini(x, y, s, liquid='#E8E4C8', e=HELD_TILT):
    w, h = s * .12, s * .17
    r, yr = w * .5, y - h
    rl, yl = w * .42, y - h * .92
    ys, lw = y - h * .47, max(.6, w * .045)
    cone = lambda r_, y_, b: f'M{x - r_:.1f} {y_ + r_*e*.3:.1f} L{x:.1f} {b:.1f} L{x + r_:.1f} {y_ + r_*e*.3:.1f} L{x + r_:.1f} {y_:.1f} A{r_:.1f} {r_*e:.1f} 0 0 0 {x - r_:.1f} {y_:.1f}Z'
    return (_ell(x, y, w*.34, e, fill='#CFE3E0', fill_opacity='.3', stroke='#CFE3E0', stroke_opacity='.5', stroke_width=f'{lw*.8:.1f}') +
            f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x:.1f}" y2="{ys:.1f}" stroke="#CFE3E0" stroke-opacity=".75" stroke-width="{max(.8, w*.05):.1f}"/>'
            f'<path d="{cone(r, yr, ys)}" fill="#CFE3E0" opacity=".24"/><path d="{cone(rl, yl, ys - h*.03)}" fill="{liquid}" opacity=".6"/>' +
            _ell(x, yl, rl, e, fill='#F6F2DC', opacity='.4') +
            f'<circle cx="{x + w*.02:.1f}" cy="{yl + w*.06:.1f}" r="{w*.085:.1f}" fill="#7A8A32"/>'
            f'<line x1="{x - w*.08:.1f}" y1="{yl + w*.14:.1f}" x2="{x + w*.42:.1f}" y2="{yr - w*.2:.1f}" stroke="#B08A48" stroke-width="{max(.6, w*.035):.1f}"/>' + _rim(x, yr, r, e, lw) +
            f'<path d="M{x - w*.4:.1f} {yr + h*.13:.1f} L{x - w*.12:.1f} {yr + h*.4:.1f}" stroke="#fff" stroke-opacity=".45" stroke-width="{lw:.1f}"/>')

def glass_highball(x, y, s, liquid='#B8782A', e=HELD_TILT):
    """Whisky tumbler, ~0.1 m tall: you look down into it, onto the drink and an ice cube."""
    r0, r1, h = s * .036, s * .042, s * .1
    yr, yl, yb = y - h, y - h * .56, y - h * .12                               # rim, surface of the drink, top of the thick glass bottom
    ra = lambda y_: r0 + (r1 - r0) * (y - y_) / h - s * .0025                  # inside radius at that height
    lw = max(.6, r1 * .1)
    cup = lambda ya, r_a, y_, r_b: f'M{x - r_b:.1f} {y_:.1f} L{x - r_a:.1f} {ya:.1f} A{r_a:.1f} {r_a*e:.1f} 0 0 0 {x + r_a:.1f} {ya:.1f} L{x + r_b:.1f} {y_:.1f} A{r_b:.1f} {r_b*e:.1f} 0 0 0 {x - r_b:.1f} {y_:.1f}Z'
    rl, k = ra(yl), r1 * .44
    ix, iy = x + r1 * .16, yl + rl * e * .1                                    # ice cube: top face and two sides, half under the surface
    top = [(ix - k, iy), (ix - k*.1, iy + k*e*.95), (ix + k, iy + k*e*.1), (ix + k*.1, iy - k*e*.85)]
    d = k * .5
    return (_ell(x + r0*.25, y + r0*.12, r0*1.5, e, fill='#000', opacity='.35') + f'<path d="{cup(y, r0, yr, r1)}" fill="#CFE3E0" opacity=".22"/>'
            f'<path d="{cup(yb, ra(yb), yl, rl)}" fill="{liquid}" opacity=".9"/>' + _ell(x, yl, rl, e, fill='#E8A84E', opacity='.75') +
            poly([top[0], top[1], (top[1][0], top[1][1] + d), (top[0][0], top[0][1] + d)], '#fff', 'opacity=".2"') + poly([top[1], top[2], (top[2][0], top[2][1] + d), (top[1][0], top[1][1] + d)], '#fff', 'opacity=".12"') +
            poly(top, '#fff', 'opacity=".5"') + _rim(x, yr, r1, e, lw) +
            f'<path d="M{x - r0:.1f} {y:.1f} A{r0:.1f} {r0*e:.1f} 0 0 0 {x + r0:.1f} {y:.1f}" stroke="#E6F2F0" stroke-opacity=".35" stroke-width="{lw:.1f}" fill="none"/>'
            f'<line x1="{x - r1*.84:.1f}" y1="{yr + r1*e*.75:.1f}" x2="{x - r0*.84:.1f}" y2="{y - h*.06:.1f}" stroke="#fff" stroke-opacity=".45" stroke-width="{lw:.1f}"/>')

GLASS = {'coupe': glass_coupe, 'martini': glass_martini, 'high': glass_highball}

def place_glass(cam, kind, x, y, z, k=1.0, **kw):
    """A drink standing at (x, y, z), seen from the camera's own angle."""
    gx, gy = cam.pt(x, y, z)
    return GLASS[kind](gx, gy, cam.scale(x, y, z) * k, e=tilt(cam, x, y, z), **kw)

def bottle(x, y, sc, h, w, col, e=HELD_TILT, label='#E8DCC4'):
    """Standing bottle with a round foot; h and w in metres."""
    H_, r = sc * h, sc * w / 2
    return (_ell(x + r*.3, y + r*.1, r*1.35, e, fill='#000', opacity='.45') +
            f'<path d="M{x - r*.36:.1f} {y - H_:.1f} L{x + r*.36:.1f} {y - H_:.1f} L{x + r*.36:.1f} {y - H_*.62:.1f} Q{x + r:.1f} {y - H_*.55:.1f} {x + r:.1f} {y - H_*.45:.1f} L{x + r:.1f} {y:.1f} A{r:.1f} {r*e:.1f} 0 0 1 {x - r:.1f} {y:.1f} L{x - r:.1f} {y - H_*.45:.1f} Q{x - r:.1f} {y - H_*.55:.1f} {x - r*.36:.1f} {y - H_*.62:.1f}Z" fill="{col}"/>'
            f'<path d="M{x - r:.1f} {y - H_*.36:.1f} A{r:.1f} {r*e:.1f} 0 0 0 {x + r:.1f} {y - H_*.36:.1f} L{x + r:.1f} {y - H_*.12:.1f} A{r:.1f} {r*e:.1f} 0 0 1 {x - r:.1f} {y - H_*.12:.1f}Z" fill="{label}" opacity=".7"/>'
            f'<rect x="{x - r*.36:.1f}" y="{y - H_*1.03:.1f}" width="{r*.72:.1f}" height="{H_*.1:.1f}" rx=".6" fill="#1A100A"/>'
            f'<line x1="{x - r*.6:.1f}" y1="{y - H_*.46:.1f}" x2="{x - r*.6:.1f}" y2="{y - H_*.05:.1f}" stroke="#fff" stroke-opacity=".25" stroke-width="{max(.6, r*.2):.1f}"/>')

def jug(x, y, sc, h=.22, w=.16, e=HELD_TILT, text=True):
    """Stoneware jug: cream top, brown dipped foot, one ear."""
    H_, r = sc * h, sc * w / 2
    ring_ = lambda yy, rr, sw: f'A{rr:.1f} {rr*e:.1f} 0 0 {sw}'
    s = (_ell(x + r*.2, y + r*.08, r*1.25, e, fill='#000', opacity='.45') +
         f'<path d="M{x + r*.36:.1f} {y - H_*.86:.1f} Q{x + r*1.4:.1f} {y - H_*.84:.1f} {x + r*.94:.1f} {y - H_*.5:.1f}" stroke="#8A7A60" stroke-width="{max(1.2, sc*.016):.1f}" fill="none"/>'
         f'<path d="M{x - r:.1f} {y:.1f} Q{x - r*1.1:.1f} {y - H_*.7:.1f} {x - r*.4:.1f} {y - H_*.8:.1f} L{x - r*.24:.1f} {y - H_:.1f} L{x + r*.24:.1f} {y - H_:.1f} L{x + r*.4:.1f} {y - H_*.8:.1f} Q{x + r*1.1:.1f} {y - H_*.7:.1f} {x + r:.1f} {y:.1f} {ring_(y, r, 1)} {x - r:.1f} {y:.1f}Z" fill="#B8A88A"/>'
         f'<path d="M{x - r*1.02:.1f} {y - H_*.35:.1f} {ring_(y, r, 0)} {x + r*1.02:.1f} {y - H_*.35:.1f} L{x + r:.1f} {y:.1f} {ring_(y, r, 1)} {x - r:.1f} {y:.1f}Z" fill="#6A4A2A"/>' +
         _ell(x, y - H_, r*.24, e, fill='#3A2A1A', stroke='#D0C2A4', stroke_width='.8'))
    if text: s += f'<text x="{x:.1f}" y="{y - H_*.44:.1f}" text-anchor="middle" font-family="DM Sans,sans-serif" font-weight="800" font-size="{H_*.18:.1f}" fill="#3A2A1A">XXX</text>'
    return s

def poker_table(cam, rid, a, b, r, y, felt=('#6E2230', '#4E1722', '#36101A')):
    rail_w, track_w = .17, .09
    s = f'''<defs><radialGradient id="{rid}felt" cx="50%" cy="45%" r="62%"><stop offset="0" stop-color="{felt[0]}"/><stop offset=".62" stop-color="{felt[1]}"/><stop offset="1" stop-color="{felt[2]}"/></radialGradient>
<linearGradient id="{rid}leatherrail" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3A2018"/><stop offset=".5" stop-color="#1E0F0A"/><stop offset="1" stop-color="#0E0605"/></linearGradient>
<linearGradient id="{rid}apron" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4A2614"/><stop offset="1" stop-color="#140904"/></linearGradient>
<linearGradient id="{rid}track" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6A3418"/><stop offset="1" stop-color="#3A1A0C"/></linearGradient></defs>'''
    # floor shadow
    # shadow straight under the table (lamps hang above it): soft wide + tight dark core
    s += poly(rrect(cam, a + .08, b + .04, r + .08, .002), '#000', f'opacity=".45" filter="url(#{rid}blur)"')
    s += poly(rrect(cam, a - .25, b - .2, max(.1, r - .25), .003), '#000', f'opacity=".7" filter="url(#{rid}blur)"')
    # apron (wood) and rail side, front faces
    s += poly(rrect_front_band(cam, a - .05, b - .05, r - .05, y - .13, y - .03), f'url(#{rid}apron)')
    s += poly(rrect_front_band(cam, a, b, r, y - .03, y + .035), f'url(#{rid}leatherrail)')
    # rail top (padded leather)
    outer = rrect(cam, a, b, r, y + .035)
    inner_rail = rrect(cam, a - rail_w, b - rail_w, r - rail_w, y + .035)
    s += f'<path d="M{P(outer).replace(" ", " L")} Z M{P(inner_rail[::-1]).replace(" ", " L")} Z" fill="url(#{rid}leatherrail)" fill-rule="evenodd"/>'
    mid = rrect(cam, a - rail_w * .45, b - rail_w * .45, r - rail_w * .45, y + .04)
    s += f'<polygon points="{P(mid)}" fill="none" stroke="#FFD9B0" stroke-opacity=".16" stroke-width="3"/>'
    for off in (.025, rail_w - .025):
        st_ = rrect(cam, a - off, b - off, r - off, y + .036)
        s += f'<polygon points="{P(st_)}" fill="none" stroke="#C9A15A" stroke-opacity=".35" stroke-width=".9" stroke-dasharray="3 3"/>'
    # wood racetrack
    tr_out = rrect(cam, a - rail_w, b - rail_w, r - rail_w, y + .012)
    tr_in = rrect(cam, a - rail_w - track_w, b - rail_w - track_w, r - rail_w - track_w, y + .012)
    s += f'<clipPath id="{rid}trackclip"><path d="M{P(tr_out).replace(" ", " L")} Z M{P(tr_in[::-1]).replace(" ", " L")} Z" clip-rule="evenodd"/></clipPath>'
    s += f'<path d="M{P(tr_out).replace(" ", " L")} Z M{P(tr_in[::-1]).replace(" ", " L")} Z" fill="url(#{rid}track)" fill-rule="evenodd"/>'
    s += f'<rect width="{W}" height="{H}" filter="url(#{rid}woodgrain)" clip-path="url(#{rid}trackclip)" opacity=".8"/>'
    s += f'<polygon points="{P(rrect(cam, a - rail_w - .02, b - rail_w - .02, r - rail_w - .02, y + .013))}" fill="none" stroke="#FFE2B0" stroke-opacity=".22" stroke-width="1.5"/>'
    # felt
    fp = rrect(cam, a - rail_w - track_w, b - rail_w - track_w, r - rail_w - track_w, y)
    s += f'<clipPath id="{rid}feltclip"><polygon points="{P(fp)}"/></clipPath>'
    s += poly(fp, f'url(#{rid}felt)')
    s += f'<rect width="{W}" height="{H}" filter="url(#{rid}grain)" clip-path="url(#{rid}feltclip)" opacity=".5"/>'
    s += f'<polygon points="{P(fp)}" fill="none" stroke="#C9A15A" stroke-opacity=".75" stroke-width="1.4"/>'
    inner_line = rrect(cam, a - rail_w - track_w - .1, b - rail_w - track_w - .1, max(.05, r - rail_w - track_w - .1), y + .001)
    s += f'<polygon points="{P(inner_line)}" fill="none" stroke="#C9A15A" stroke-opacity=".35" stroke-width="1"/>'
    # inner shadow of the rail onto the felt (far side)
    s += f'<polygon points="{P(fp)}" fill="none" stroke="#000" stroke-opacity=".35" stroke-width="6" clip-path="url(#{rid}feltclip)"/>'
    return s


def table_base(cam, a, b, r, y):
    """Solid body under the rail: closes the slit between the raised rail and the lower wood ring."""
    return poly(rrect(cam, a - .03, b - .03, r - .03, y + .03), '#1C0E08')

def cord(rid, x, y1, w=2.0, y0=0.0, o0=.7):
    """Cloth lamp cord from the lamp cap (y1) up to y0, fading from solid to opacity o0.
    A thin rect, not a line: a bounding-box gradient paints nothing on a line without width."""
    g = f'{rid}cord{int(x)}'
    return (f'<defs><linearGradient id="{g}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6E5434" stop-opacity="{o0}"/>'
            f'<stop offset="1" stop-color="#8A6A40"/></linearGradient>'
            f'<linearGradient id="{g}e" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#050303" stop-opacity="{o0}"/><stop offset="1" stop-color="#050303"/></linearGradient></defs>'
            f'<rect x="{x - w/2 - .6:.1f}" y="{y0:.1f}" width="{w + 1.2:.1f}" height="{y1 - y0:.1f}" fill="url(#{g}e)" opacity=".45"/>'
            f'<rect x="{x - w/2:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{y1 - y0:.1f}" fill="url(#{g})"/>')

def pendant(cam, rid, x, y, z):
    """Deco pendant lamp: brass cap, amber glass shade, glowing underside, cord to the ceiling."""
    s = ''
    cx_, cy_ = cam.pt(x, y, z)
    sc = cam.scale(x, y, z)
    s += cord(rid, cx_, cy_ - sc*.185, 1.6)
    s += f'<circle cx="{cx_:.1f}" cy="{cy_ + sc*.02:.1f}" r="{sc*.9:.1f}" fill="url(#{rid}glow)" opacity=".55"/>'
    # shade: bell shape
    w, h = sc * .17, sc * .17
    s += (f'<path d="M{cx_ - w*.18:.1f} {cy_ - h:.1f} L{cx_ + w*.18:.1f} {cy_ - h:.1f} Q{cx_ + w*.3:.1f} {cy_ - h*.55:.1f} {cx_ + w:.1f} {cy_:.1f} '
          f'L{cx_ - w:.1f} {cy_:.1f} Q{cx_ - w*.3:.1f} {cy_ - h*.55:.1f} {cx_ - w*.18:.1f} {cy_ - h:.1f}Z" fill="url(#{rid}shade)"/>')
    s += f'<path d="M{cx_ - w*.55:.1f} {cy_ - h*.3:.1f} Q{cx_:.1f} {cy_ - h*.42:.1f} {cx_ + w*.55:.1f} {cy_ - h*.3:.1f}" stroke="#C9A15A" stroke-width="{max(1, sc*.008):.1f}" fill="none" opacity=".8"/>'
    s += f'<rect x="{cx_ - w*.22:.1f}" y="{cy_ - h*1.12:.1f}" width="{w*.44:.1f}" height="{h*.16:.1f}" rx="{h*.05:.1f}" fill="#C9A15A"/>'
    s += f'<ellipse cx="{cx_:.1f}" cy="{cy_:.1f}" rx="{w:.1f}" ry="{w*.14:.1f}" fill="#FFE7B8"/>'
    s += f'<ellipse cx="{cx_:.1f}" cy="{cy_:.1f}" rx="{w*.5:.1f}" ry="{w*.07:.1f}" fill="#FFF8E0"/>'
    s += f'<path d="M{cx_ - w*.6:.1f} {cy_ - h*.15:.1f} Q{cx_ - w*.45:.1f} {cy_ - h*.6:.1f} {cx_ - w*.12:.1f} {cy_ - h*.85:.1f}" stroke="#FFE2B0" stroke-opacity=".5" stroke-width="{max(1, sc*.01):.1f}" fill="none"/>'
    # soft light cone down to the table
    ty = cam.pt(x, .78, z)[1]
    s += f'<path d="M{cx_ - w*.9:.1f} {cy_:.1f} L{cx_ + w*.9:.1f} {cy_:.1f} L{cx_ + w*3.2:.1f} {ty:.1f} L{cx_ - w*3.2:.1f} {ty:.1f}Z" fill="url(#{rid}cone)" opacity=".5"/>'
    return s
