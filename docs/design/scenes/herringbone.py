"""Herringbone lounge background. Run: python3 herringbone.py  ->  out/fd-herringbone.dc.html"""
import os, sys, math, random
BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE, 'lib'))
from scene import *   # noqa

WALLZ = 3.4
PENDANTS = [(-.5, 1.72, -.05), (.5, 1.72, -.05)]
FIRE = dict(x0=2.55, x1=3.75)                  # fireplace on the back wall
FIRE_LIGHT = (3.15, .45, WALLZ - .25)
FLOOR_LAMP = (-4.55, 1.62, 2.7)
SCONCES = [(-1.75, 1.75), (1.75, 1.75)]

def extra_defs(rid):
    return f'''
<filter id="{rid}blur1" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation=".9"/></filter>
<linearGradient id="{rid}green" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0A1614"/><stop offset="1" stop-color="#15281F"/></linearGradient>
<linearGradient id="{rid}wains" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3A1E10"/><stop offset="1" stop-color="#1E0E06"/></linearGradient>
<linearGradient id="{rid}marble" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8A8272"/><stop offset=".5" stop-color="#6A6456"/><stop offset="1" stop-color="#4A463C"/></linearGradient>
<radialGradient id="{rid}firelight" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#FF9A40" stop-opacity=".45"/><stop offset=".5" stop-color="#FF7A30" stop-opacity=".12"/><stop offset="1" stop-color="#FF7A30" stop-opacity="0"/></radialGradient>
<radialGradient id="{rid}warmwall" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#FFB86A" stop-opacity=".32"/><stop offset=".5" stop-color="#FF9A4A" stop-opacity=".1"/><stop offset="1" stop-color="#FF9A4A" stop-opacity="0"/></radialGradient>
<radialGradient id="{rid}mirror" cx="40%" cy="35%" r="70%"><stop offset="0" stop-color="#4A5A56"/><stop offset="1" stop-color="#141C1A"/></radialGradient>
<radialGradient id="{rid}lampshade" cx="50%" cy="85%" r="75%"><stop offset="0" stop-color="#FFF2C8"/><stop offset=".55" stop-color="#FFC878"/><stop offset="1" stop-color="#D8843A"/></radialGradient>
<radialGradient id="{rid}fireglow" cx="50%" cy="80%" r="60%"><stop offset="0" stop-color="#FFB050" stop-opacity=".9"/><stop offset=".6" stop-color="#C0501A" stop-opacity=".35"/><stop offset="1" stop-color="#3A1006" stop-opacity="0"/></radialGradient>
<linearGradient id="{rid}wallshade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity=".7"/><stop offset=".6" stop-color="#000" stop-opacity=".15"/><stop offset="1" stop-color="#000" stop-opacity=".3"/></linearGradient>'''

# ------------------------------------------------------------------ wall
def fan_wallpaper(cam, rid):
    out = []
    fw, fh = .42, .24
    row, y = 0, 1.02 + fh
    while y < 3.4:
        x = -7 + (fw / 2 if row % 2 else 0)
        while x < 7:
            for r, op in ((fw / 2, .26), (fw * .32, .16)):
                pts = [cam.pt(x + fw / 2 + r * math.cos(math.pi - math.pi * i / 10), y + r * .55 * math.sin(math.pi * i / 10), WALLZ - .001) for i in range(11)]
                out.append(f'<polyline points="{P(pts)}" fill="none" stroke="#C9A15A" stroke-opacity="{op}" stroke-width="1"/>')
            c = cam.pt(x + fw / 2, y, WALLZ - .001)
            for k in (-1, 0, 1):
                e = cam.pt(x + fw / 2 + k * fw * .18, y + fw * .22, WALLZ - .001)
                out.append(f'<line x1="{c[0]:.1f}" y1="{c[1]:.1f}" x2="{e[0]:.1f}" y2="{e[1]:.1f}" stroke="#C9A15A" stroke-opacity=".12"/>')
            x += fw
        y += fh; row += 1
    return ''.join(out)

def wall(cam, rid):
    s = poly(wall_quad(cam, -7, 7, WALLZ, 0, 3.4), f'url(#{rid}green)')
    s += fan_wallpaper(cam, rid)
    s += poly(wall_quad(cam, -7, 7, WALLZ - .002, 0, 3.4), f'url(#{rid}wallshade)')
    s += poly(wall_quad(cam, -7, 7, WALLZ - .003, 0, 1.0), f'url(#{rid}wains)')
    s += poly(wall_quad(cam, -7, 7, WALLZ - .004, .98, 1.04), '#C9A15A')
    x = -6.9
    while x < 6.9:
        s += f'<polygon points="{P(wall_quad(cam, x, x + .78, WALLZ - .005, .15, .85))}" fill="#2C1A10" stroke="#C9A15A" stroke-opacity=".45" stroke-width="1.2"/>'
        x += .9
    s += poly(wall_quad(cam, -7, 7, WALLZ - .006, 0, .12), '#140A04')
    s += f'<rect width="{W}" height="{H}" filter="url(#{rid}woodgrain)" opacity=".15"/>'
    return s

def sunburst_mirror(cam, rid):
    cx, cy = cam.pt(0, 2.12, WALLZ - .02)
    R = cam.scale(0, 2.1, WALLZ) * .42
    s = ''
    for i in range(32):                                                        # gilded rays
        t = 2 * math.pi * i / 32
        r1 = R * (1.55 if i % 2 else 1.3)
        a = (cx + R * 1.02 * math.cos(t - .05), cy + R * 1.02 * math.sin(t - .05))
        b_ = (cx + r1 * math.cos(t), cy + r1 * math.sin(t))
        c = (cx + R * 1.02 * math.cos(t + .05), cy + R * 1.02 * math.sin(t + .05))
        s += f'<polygon points="{a[0]:.1f},{a[1]:.1f} {b_[0]:.1f},{b_[1]:.1f} {c[0]:.1f},{c[1]:.1f}" fill="#C9A15A" opacity=".85"/>'
    s += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R*1.08:.1f}" fill="#8A6A30"/>'
    s += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R:.1f}" fill="url(#{rid}mirror)"/>'
    s += f'<path d="M{cx - R*.6:.1f} {cy - R*.45:.1f} Q{cx - R*.2:.1f} {cy - R*.85:.1f} {cx + R*.3:.1f} {cy - R*.75:.1f}" stroke="#fff" stroke-opacity=".18" stroke-width="{R*.08:.1f}" fill="none"/>'
    s += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R:.1f}" fill="none" stroke="#EBCB8B" stroke-width="1.5" opacity=".8"/>'
    return s

def fan_sconce(cam, rid, x, y):
    bx, by = cam.pt(x, y, WALLZ - .03)
    sc = cam.scale(x, y, WALLZ)
    R, my = sc * .75, by - sc * .05
    s = lay('wallglow' + (' g1' if x > 0 else ''), f'<circle cx="{bx:.1f}" cy="{my:.1f}" r="{R:.1f}" fill="url(#{rid}warmwall)"/>', (bx - R, my - R, bx + R, my + R))
    w = sc * .14
    s += f'<path d="M{bx - w:.1f} {by:.1f} A{w:.1f} {w:.1f} 0 0 1 {bx + w:.1f} {by:.1f}Z" fill="#F7DFA8"/>'
    for k in range(-2, 3):
        e = (bx + w * math.sin(k * .5), by - w * math.cos(k * .5))
        s += f'<line x1="{bx:.1f}" y1="{by:.1f}" x2="{e[0]:.1f}" y2="{e[1]:.1f}" stroke="#C9A15A" stroke-width="1"/>'
    s += f'<rect x="{bx - w*.6:.1f}" y="{by:.1f}" width="{w*1.2:.1f}" height="{w*.25:.1f}" fill="#C9A15A"/>'
    return s

def fire_tongue(cx_, base, h_, w_, col, op, lean, n):
    d = (f'M{-w_/2:.1f} 0 C{-w_*.75:.1f} {-h_*.35:.1f} {-w_*.1 + lean*.4:.1f} {-h_*.5:.1f} {lean:.1f} {-h_:.1f} '
         f'C{w_*.2 + lean*.6:.1f} {-h_*.6:.1f} {w_*.72:.1f} {-h_*.4:.1f} {w_/2:.1f} 0Z')
    return f'<g transform="translate({cx_:.1f} {base:.1f})"><path class="tongue t{n}" d="{d}" fill="{col}" opacity="{op}"/></g>'

def fireplace(cam, rid):
    x0, x1 = FIRE['x0'], FIRE['x1']
    z = WALLZ - .02
    s = blob(cam, rid, (x0 + x1) / 2, WALLZ - .3, .9, .4)
    # hearth slab, all visible sides
    s += box(cam, x0 - .12, x1 + .12, 0, .04, z - .38, z, '#3A362E', '#2C2922', '#5A5446')
    # marble surround + mantel shelf
    s += poly(wall_quad(cam, x0, x1, z, 0, 1.12), f'url(#{rid}marble)')
    s += f'<rect width="{W}" height="{H}" filter="url(#{rid}marble2)" opacity=".18" clip-path="url(#{rid}fpclip)"/>'
    s += f'<clipPath id="{rid}fpclip"><polygon points="{P(wall_quad(cam, x0, x1, z, 0, 1.12))}"/></clipPath>'
    s += poly(wall_quad(cam, x0, x1, z - .001, .98, 1.06), '#000', 'opacity=".28"')        # shadow under the mantel
    s += box(cam, x0 - .1, x1 + .1, 1.06, 1.12, z - .18, z, '#5E5A4E', '#444036', '#8A8272')
    # firebox: a real recess, seen from the camera's side (far side wall, back wall, floor)
    ox0, ox1, oy0, oy1, zb = x0 + .24, x1 - .24, .04, .78, z + .34
    s += f'<clipPath id="{rid}fbox"><polygon points="{P(wall_quad(cam, ox0, ox1, z, oy0, oy1))}"/></clipPath><g clip-path="url(#{rid}fbox)">'
    s += poly(wall_quad(cam, ox0, ox1, z, oy0, oy1), '#0C0604')
    s += poly(wall_quad(cam, ox0, ox1, zb, oy0, oy1), '#2A140C')
    s += poly(side_quad(cam, ox1 if ox1 > cam.C[0] else ox0, z, zb, oy0, oy1), '#3A1C10')
    s += poly([cam.pt(ox0, oy0, z), cam.pt(ox1, oy0, z), cam.pt(ox1, oy0, zb), cam.pt(ox0, oy0, zb)], '#1E120C')
    rows = [oy0 + .074 * k for k in range(1, 10)]
    for k, yy in enumerate(rows):                                            # firebrick courses run round the corner
        s += f'<polyline points="{P([cam.pt(ox0, yy, zb), cam.pt(ox1, yy, zb), cam.pt(ox1, yy, z)])}" fill="none" stroke="#0A0403" stroke-width=".9"/>'
        for m_ in range(6):
            xx = ox0 + (m_ + (.5 if k % 2 else 0)) * .15
            if ox0 < xx < ox1:
                a_, b_ = cam.pt(xx, yy, zb), cam.pt(xx, yy - .074, zb)
                s += f'<line x1="{a_[0]:.1f}" y1="{a_[1]:.1f}" x2="{b_[0]:.1f}" y2="{b_[1]:.1f}" stroke="#0A0403" stroke-width=".9"/>'
    zf = z + .17                                                             # the fire burns in the middle of the recess
    fx0, fx1 = cam.pt(ox0 + .1, .16, zf)[0], cam.pt(ox1 - .1, .16, zf)[0]
    fy = cam.pt(0, .17, zf)[1]; ft = cam.pt(0, .56, zf)[1]
    w = fx1 - fx0
    fm, clip, q = (fx0 + fx1) / 2, f'<g clip-path="url(#{rid}fbox)">', wall_quad(cam, ox0, ox1, z, oy0, oy1)
    inside = (min(p[0] for p in q) - 1, min(p[1] for p in q) - 1, max(p[0] for p in q) + 1, max(p[1] for p in q) + 1)
    s += '</g>' + lay('fglow', f'{clip}<ellipse cx="{fm:.1f}" cy="{fy:.1f}" rx="{w*1.2:.1f}" ry="{(fy - ft)*1.9:.1f}" fill="url(#{rid}fireglow)"/></g>', inside) + clip
    a_, b_ = cam.pt(ox0 + .08, oy0, zf), cam.pt(ox1 - .08, oy0, zf)
    s += f'<ellipse cx="{(a_[0]+b_[0])/2:.1f}" cy="{a_[1]:.1f}" rx="{w*.42:.1f}" ry="4" fill="#FF7A2A" opacity=".55" filter="url(#{rid}blur2)"/>'     # embers on the floor
    H_ = fy - ft
    # three rows of tongues, dark to bright; each tongue can lick about its own foot
    n_ = 0; tongues = ''
    for col, op, row in (('#F2702A', .9, ((.14, .48, .28, -2), (.33, 1.0, .34, 1.5), (.52, 1.12, .38, -1), (.71, .95, .34, 2), (.87, .58, .26, 1))),
                         ('#FFB648', .95, ((.2, .5, .24, -1), (.37, .76, .28, 1), (.55, .92, .3, -.6), (.74, .68, .26, 1))),
                         ('#FFEFB4', .95, ((.36, .52, .2, .6), (.55, .66, .24, -.4), (.73, .46, .18, .5)))):
        for t_, hh, ww, ln in row:
            tongues += fire_tongue(fx0 + w*t_, fy + 1, H_*hh, w*ww, col, op, ln, n_ % 5); n_ += 1
    s += '</g>' + lay('fire', f'{clip}<g filter="url(#{rid}blur1)">{tongues}</g></g>', inside)
    sparks = ''.join(f'<circle class="spark k{i}" cx="{fm + (i - 1.5)*w*.13:.1f}" cy="{fy - H_*.3:.1f}" r="1" fill="#FFC060" opacity="0"/>' for i in range(4))
    s += lay('sparks', f'{clip}{sparks}</g>', inside) + clip
    # logs lying in an iron grate on feet
    lr = cam.scale(0, .15, zf) * .035
    for t0_, t1_, dy, col in ((.08, .62, -1.5, '#3A1E10'), (.4, .94, -1.2, '#442414'), (.2, .82, -5.6, '#321A0E')):
        s += f'<line x1="{fx0 + w*t0_:.1f}" y1="{fy + dy:.1f}" x2="{fx0 + w*t1_:.1f}" y2="{fy + dy - 1:.1f}" stroke="{col}" stroke-width="{lr*2:.1f}" stroke-linecap="round"/>'
        s += f'<line x1="{fx0 + w*t0_:.1f}" y1="{fy + dy - lr*.7:.1f}" x2="{fx0 + w*t1_:.1f}" y2="{fy + dy - 1 - lr*.7:.1f}" stroke="#FF8A3A" stroke-opacity=".75" stroke-width="1" stroke-linecap="round"/>'
    s += f'<line x1="{fx0 - 1:.1f}" y1="{fy + 2.6:.1f}" x2="{fx1 + 1:.1f}" y2="{fy + 2.6:.1f}" stroke="#0A0605" stroke-width="2"/>'
    for t_ in (0, .2, .4, .6, .8, 1):
        gx_ = fx0 + w*t_
        s += f'<line x1="{gx_:.1f}" y1="{fy - (6 if t_ in (0, 1) else 2):.1f}" x2="{gx_:.1f}" y2="{(a_[1] + 1) if t_ in (0, 1) else fy + 3:.1f}" stroke="#0A0605" stroke-width="1.8" stroke-linecap="round"/>'
    s += '</g>'
    q = wall_quad(cam, ox0, ox1, z, oy0, oy1)                                # lit inner edge of the marble
    s += f'<polyline points="{P([q[0], q[3], q[2], q[1]])}" fill="none" stroke="#FFB070" stroke-opacity=".35" stroke-width="1.2"/>'
    s += lay('fglow', f'<ellipse cx="{fm:.1f}" cy="{fy:.1f}" rx="{w*.95:.1f}" ry="{H_*.9:.1f}" fill="url(#{rid}firelight)" opacity=".7"/>', (fm - w, fy - H_, fm + w, fy + H_))
    # brass fender: a rail on posts round three sides of the hearth
    fz, fa, fb, fh = z - .32, x0 + .04, x1 - .04, .13
    s += f'<path d="M{P([cam.pt(fa, .042, fz), cam.pt(fb, .042, fz)]).replace(" ", " L")}" stroke="#000" stroke-opacity=".4" stroke-width="3" fill="none"/>'
    for i in range(3):                                                       # returns to the wall, then the front posts
        for ex in (fa, fb):
            p_, q_ = cam.pt(ex, .04, z - .1 * i - .02), cam.pt(ex, fh, z - .1 * i - .02)
            s += f'<line x1="{p_[0]:.1f}" y1="{p_[1]:.1f}" x2="{q_[0]:.1f}" y2="{q_[1]:.1f}" stroke="#8A6A30" stroke-width="1.2"/>'
    n_ = 13
    for i in range(n_ + 1):
        ex = fa + (fb - fa) * i / n_
        p_, q_ = cam.pt(ex, .04, fz), cam.pt(ex, fh, fz)
        s += f'<line x1="{p_[0]:.1f}" y1="{p_[1]:.1f}" x2="{q_[0]:.1f}" y2="{q_[1]:.1f}" stroke="{"#C9A15A" if i in (0, n_) else "#8A6A30"}" stroke-width="{2.2 if i in (0, n_) else 1.1}"/>'
    s += f'<polyline points="{P([cam.pt(fa, .055, fz), cam.pt(fb, .055, fz)])}" stroke="#8A6A30" stroke-width="1.6" fill="none"/>'
    s += f'<polyline points="{P([cam.pt(fa, fh, z), cam.pt(fa, fh, fz), cam.pt(fb, fh, fz), cam.pt(fb, fh, z)])}" stroke="#C9A15A" stroke-width="2.2" stroke-linejoin="round" fill="none"/>'
    s += f'<polyline points="{P([cam.pt(fa, fh + .008, fz), cam.pt(fb, fh + .008, fz)])}" stroke="#FFE2B0" stroke-opacity=".5" stroke-width=".7" fill="none"/>'
    for ex in (fa, fb):
        q_ = cam.pt(ex, fh + .02, fz)
        s += f'<circle cx="{q_[0]:.1f}" cy="{q_[1]:.1f}" r="2.2" fill="#D8B870"/>'
    # clock + candlesticks on the mantel
    mx, my = cam.pt((x0 + x1) / 2, 1.12, z - .08)
    msc = cam.scale(mx, 1.12, z)
    s += f'<rect x="{mx - msc*.1:.1f}" y="{my - msc*.22:.1f}" width="{msc*.2:.1f}" height="{msc*.22:.1f}" rx="{msc*.03:.1f}" fill="#2A1A0C" stroke="#C9A15A" stroke-width="1.2"/>'
    s += f'<circle cx="{mx:.1f}" cy="{my - msc*.12:.1f}" r="{msc*.06:.1f}" fill="#E8DCC4"/>' + clock_face(mx, my - msc*.12, msc*.06)
    for dx in (-.42, .42):
        cx_, cy_ = cam.pt((x0 + x1) / 2 + dx, 1.12, z - .08)
        s += f'<rect x="{cx_ - 1.5:.1f}" y="{cy_ - msc*.18:.1f}" width="3" height="{msc*.18:.1f}" fill="#C9A15A"/><rect x="{cx_ - 1.6:.1f}" y="{cy_ - msc*.26:.1f}" width="3.2" height="{msc*.08:.1f}" fill="#F4EAD5"/>'
        R, ym, i = max(6, msc*.06), cy_ - msc*.28, int(dx > 0)
        s += lay(f'pool p{i}', f'<circle cx="{cx_:.1f}" cy="{ym:.1f}" r="{R:.1f}" fill="url(#{rid}glow)"/>', (cx_ - R, ym - R, cx_ + R, ym + R))
        s += lay('', turn(f'<ellipse cx="{cx_:.1f}" cy="{ym:.1f}" rx="1.8" ry="3.2" fill="#FFD48A"/>', cx_, ym + 3.2, f'flame f{i}'), (cx_ - 6, ym - 9, cx_ + 6, ym + 5))
    # firelight on the floor in front of the hearth
    gx, gy = cam.pt((x0 + x1) / 2, 0, WALLZ - .9)
    rx, ry = cam.scale(gx, 0, WALLZ) * 1.3, cam.scale(gx, 0, WALLZ) * .4
    s += lay('fglow', f'<ellipse cx="{gx:.1f}" cy="{gy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="url(#{rid}firelight)" opacity=".6"/>', (gx - rx, gy - ry, gx + rx, gy + ry))
    return s

def horn(rid, bx, by, hx, hy, sc):
    """Flower horn: a swan neck that widens into a fluted brass bell; you look into it from the front."""
    mx, my, R, sq, rot = hx - sc*.17, hy - sc*.29, sc*.225, .84, math.radians(-16)      # middle of the mouth, its radius, how open it looks, its tilt
    at = lambda t, r: (mx + R*r*(math.cos(t)*math.cos(rot) - sq*math.sin(t)*math.sin(rot)), my + R*r*(math.cos(t)*math.sin(rot) + sq*math.sin(t)*math.cos(rot)))
    N = 9                                                                      # petals
    rim = lambda t: 1 - .085 * (1 - abs(math.sin(N * t / 2)) ** .55)
    mouth = [at(2*math.pi*i/180, rim(2*math.pi*i/180)) for i in range(180)]
    # neck: from the tone arm up, thin to wide, into the back of the bell
    p0, p1, p2, p3_ = (bx, by), (bx + sc*.12, by - sc*.3), (hx + sc*.2, hy - sc*.02), (mx + sc*.05, my + sc*.03)
    L, Q = [], []
    for i in range(25):
        t = i / 24; u = 1 - t
        x = u**3*p0[0] + 3*u*u*t*p1[0] + 3*u*t*t*p2[0] + t**3*p3_[0]; y = u**3*p0[1] + 3*u*u*t*p1[1] + 3*u*t*t*p2[1] + t**3*p3_[1]
        dx = 3*(u*u*(p1[0]-p0[0]) + 2*u*t*(p2[0]-p1[0]) + t*t*(p3_[0]-p2[0])); dy = 3*(u*u*(p1[1]-p0[1]) + 2*u*t*(p2[1]-p1[1]) + t*t*(p3_[1]-p2[1]))
        d = math.hypot(dx, dy) or 1; w = sc * (.011 + .024*t + .13*max(0, t - .52)**1.6*2.2)
        L.append((x - dy/d*w, y + dx/d*w)); Q.append((x + dy/d*w, y - dx/d*w))
    thr = at(.35, .2)                                                          # the throat lies a little to the side the neck comes from
    s = (f'<defs><radialGradient id="{rid}hornin" gradientUnits="userSpaceOnUse" cx="{mx:.1f}" cy="{my:.1f}" r="{R:.1f}" fx="{thr[0]:.1f}" fy="{thr[1]:.1f}"><stop offset="0" stop-color="#140904"/><stop offset=".2" stop-color="#3A2110"/><stop offset=".62" stop-color="#8E6A32"/><stop offset="1" stop-color="#D2AC64"/></radialGradient>'
         f'<linearGradient id="{rid}hornout" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#C9A15A"/><stop offset=".55" stop-color="#A47E3E"/><stop offset="1" stop-color="#6A4A20"/></linearGradient></defs>')
    s += poly(L + Q[::-1], f'url(#{rid}hornout)')
    s += f'<polyline points="{P(L[2:20])}" fill="none" stroke="#FFE2B0" stroke-opacity=".4" stroke-width="1"/>'
    s += poly([(x + sc*.012, y + sc*.012) for x, y in mouth], '#6A4A20') + poly(mouth, f'url(#{rid}hornin)')
    for i in range(N):                                                         # creases between the petals, each petal lit on one side
        t = 2*math.pi*i/N; a, b, c, e = at(t, .3), at(t, rim(t)), at(t + .22, .95), at(t + .1, .45)
        s += f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#4A2E12" stroke-opacity=".75" stroke-width="1"/><line x1="{e[0]:.1f}" y1="{e[1]:.1f}" x2="{c[0]:.1f}" y2="{c[1]:.1f}" stroke="#FFE2B0" stroke-opacity=".28" stroke-width="1.2"/>'
    return s + f'<polygon points="{P(mouth)}" fill="none" stroke="#E8CB8A" stroke-width="1.3" stroke-linejoin="round"/>'

def gramophone(cam, rid):
    x, z = -3.45, WALLZ - .32
    s = blob(cam, rid, x, z, .45, .55)
    # cabinet with its right-hand side in view, two panelled doors with knobs
    s += box(cam, x - .32, x + .32, .05, .8, z - .2, z + .2, '#3A2212', '#24140A', '#4A2C16')
    s += poly(wall_quad(cam, x - .3, x + .3, z - .19, 0, .05), '#120905')                   # recessed plinth
    s += poly(side_quad(cam, x + .3, z - .19, z + .2, 0, .05), '#0C0603')
    s += f'<polygon points="{P(side_quad(cam, x + .32, z - .14, z + .14, .12, .7))}" fill="none" stroke="#C9A15A" stroke-opacity=".28" stroke-width="1"/>'
    for dx in (-.15, .15):
        s += f'<polygon points="{P(wall_quad(cam, x + dx - .13, x + dx + .13, z - .201, .12, .7))}" fill="none" stroke="#C9A15A" stroke-opacity=".5" stroke-width="1"/>'
        kx, ky = cam.pt(x + dx * .2, .43, z - .21)
        s += f'<circle cx="{kx:.1f}" cy="{ky:.1f}" r="1.5" fill="#C9A15A"/>'
    for (ax, az), (bx_, bz) in (((x - .32, z - .2), (x + .32, z - .2)), ((x + .32, z - .2), (x + .32, z + .2))):
        a_, b_ = cam.pt(ax, .8, az), cam.pt(bx_, .8, bz)
        s += f'<line x1="{a_[0]:.1f}" y1="{a_[1]:.1f}" x2="{b_[0]:.1f}" y2="{b_[1]:.1f}" stroke="#7A4E2A" stroke-width="1"/>'
    # turntable box; the record fits on it, with a crank on the side
    s += poly([cam.pt(x - .22, .801, z - .13), cam.pt(x + .23, .801, z - .13), cam.pt(x + .25, .801, z + .17), cam.pt(x - .2, .801, z + .17)], '#000', 'opacity=".35"')
    zc = z + .025
    s += box(cam, x - .2, x + .2, .8, .92, zc - .15, zc + .15, '#2E1B0E', '#1C1008', '#4A2E1A')
    s += f'<polyline points="{P([cam.pt(x - .2, .92, zc - .15), cam.pt(x + .2, .92, zc - .15), cam.pt(x + .2, .92, zc + .15)])}" fill="none" stroke="#C9A15A" stroke-opacity=".55" stroke-width="1"/>'
    k0, k1, k2 = cam.pt(x + .2, .86, zc), cam.pt(x + .26, .86, zc), cam.pt(x + .26, .92, zc)
    s += f'<polyline points="{P([k0, k1, k2])}" fill="none" stroke="#C9A15A" stroke-width="1.6" stroke-linejoin="round"/><circle cx="{k2[0]:.1f}" cy="{k2[1]:.1f}" r="1.7" fill="#4A2414"/>'
    rx_ = x - .04
    s += p3.cylinder(cam, rx_, zc, .125, .92, .932, '#050302', '#120A08')
    s += f'<polygon points="{P(p3.proj(cam, p3.ring(cam, rx_, zc, .09, 0, 32), .933))}" fill="none" stroke="#5A4A40" stroke-opacity=".7" stroke-width=".7"/>'
    c0, ax_, az_ = cam.pt(rx_, .933, zc), cam.pt(rx_ + .1, .933, zc), cam.pt(rx_, .933, zc + .1)
    flat = f'matrix({ax_[0] - c0[0]:.3f} {ax_[1] - c0[1]:.3f} {az_[0] - c0[0]:.3f} {az_[1] - c0[1]:.3f} {c0[0]:.2f} {c0[1]:.2f})'      # one unit = 10 cm on the record
    s += lay('band', f'<g transform="{flat}"><g class="spin"><circle r=".42" fill="#8A2A2E"/><path d="M-.3 -.08 A.31 .31 0 0 1 .3 -.08Z" fill="#E8DCC4"/><path d="M-.2 .16 L.2 .16" stroke="#E8DCC4" stroke-width=".07"/><path d="M.55 0 L1.15 0" stroke="#6A5A50" stroke-opacity=".55" stroke-width=".05"/></g></g>',
             (c0[0] - 1.3*(ax_[0] - c0[0]), c0[1] - 16, c0[0] + 1.3*(ax_[0] - c0[0]), c0[1] + 16))
    bx, by = cam.pt(x + .15, .92, z + .1)                                      # the horn stands on the back corner of the box
    hx, hy = cam.pt(x + .05, 1.45, z + .05)
    sc = cam.scale(x, 1.2, z)
    s += f'<ellipse cx="{bx:.1f}" cy="{by:.1f}" rx="{sc*.035:.1f}" ry="{sc*.016:.1f}" fill="#8A6A30"/>'
    t0, t1 = cam.pt(x + .15, .99, z + .1), cam.pt(rx_ + .085, .945, zc - .045)       # tone arm from the horn's foot to the record
    s += f'<path d="M{t0[0]:.1f} {t0[1]:.1f} Q{(t0[0]+t1[0])/2:.1f} {t0[1]-1:.1f} {t1[0]:.1f} {t1[1]:.1f}" stroke="#C9A15A" stroke-width="1.5" fill="none"/><circle cx="{t1[0]:.1f}" cy="{t1[1]:.1f}" r="1.9" fill="#D8C08A"/>'
    s += horn(rid, bx, by, hx, hy, sc)
    # a small stack of record sleeves lying flat on the floor beside the cabinet, slightly fanned
    import math as _m
    cx_, cz_ = x - .6, z - .02
    s += blob(cam, rid, cx_, cz_, .22, .45)
    for i, (col, ang) in enumerate((('#6A1E22', -.12), ('#1E3A4A', .1), ('#8A6A30', -.03))):
        y = .012 * (i + 1); hw = .155
        ca, sa = _m.cos(ang), _m.sin(ang)
        c = [(cx_ + ca * dx - sa * dz, cz_ + sa * dx + ca * dz) for dx, dz in ((-hw, -hw), (hw, -hw), (hw, hw), (-hw, hw))]
        s += poly([cam.pt(px, y - .012, pz) for px, pz in (c[0], c[1])] + [cam.pt(px, y, pz) for px, pz in (c[1], c[0])], '#140C08')
        s += poly([cam.pt(px, y, pz) for px, pz in c], col)
        if i == 2:                                                          # label circle of the top sleeve
            s += poly(p3.proj(cam, p3.ring(cam, cx_, cz_, .05, 0, 18), y + .001), '#E8DCC4', 'opacity=".55"')
    return s

def floor_lamp(cam, rid):
    x, y, z = FLOOR_LAMP
    fx, fy = cam.pt(x, 0, z)
    tx, ty = cam.pt(x, y, z)
    sc = cam.scale(x, y, z)
    s = blob(cam, rid, x, z, .3, .5)
    s += lay('wallglow g2', f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="{sc*1.3:.1f}" fill="url(#{rid}warmwall)"/>'
             f'<circle cx="{tx:.1f}" cy="{ty - sc*.08:.1f}" r="{sc*.45:.1f}" fill="url(#{rid}glow)"/>', (tx - sc*1.3, ty - sc*1.3, tx + sc*1.3, ty + sc*1.3))
    pool = circle_floor(cam, x, z, .85, y=.003)
    xs = [p[0] for p in pool]; ys = [p[1] for p in pool]
    s += f'<ellipse cx="{(min(xs)+max(xs))/2:.1f}" cy="{(min(ys)+max(ys))/2:.1f}" rx="{(max(xs)-min(xs))/2:.1f}" ry="{(max(ys)-min(ys))/2:.1f}" fill="url(#{rid}pool)"/>'
    s += f'<rect x="{fx - 2:.1f}" y="{ty:.1f}" width="4" height="{fy - ty:.1f}" fill="#8A6A30"/>'
    s += f'<ellipse cx="{fx:.1f}" cy="{fy:.1f}" rx="{sc*.16:.1f}" ry="{sc*.04:.1f}" fill="#8A6A30"/>'
    w, h = sc * .24, sc * .2
    s += f'<path d="M{tx - w*.55:.1f} {ty - h:.1f} L{tx + w*.55:.1f} {ty - h:.1f} L{tx + w:.1f} {ty:.1f} L{tx - w:.1f} {ty:.1f}Z" fill="url(#{rid}lampshade)"/>'
    s += f'<path d="M{tx - w*.95:.1f} {ty:.1f} L{tx + w*.95:.1f} {ty:.1f} L{tx + w*2.2:.1f} {fy - sc*.05:.1f} L{tx - w*2.2:.1f} {fy - sc*.05:.1f}Z" fill="url(#{rid}cone)" opacity=".35"/>'
    s += f'<ellipse cx="{tx:.1f}" cy="{ty:.1f}" rx="{w*.95:.1f}" ry="{w*.12:.1f}" fill="#FFF2C8" opacity=".85"/>'
    for i in range(13):
        fx2 = tx - w + i * w / 6
        s += f'<line x1="{fx2:.1f}" y1="{ty:.1f}" x2="{fx2:.1f}" y2="{ty + sc*.04:.1f}" stroke="#C27A3A" stroke-width="1.2"/>'
    return s

def drinks_trolley(cam, rid, x, z):
    s = blob(cam, rid, x, z, .45, .55)
    BR, DB = '#C9A15A', '#8A6A30'
    def caster(px, pz, col):
        """Small brass castor: fork and a rubber tyre standing on the floor."""
        cx, cy = cam.pt(px, .036, pz); r = cam.scale(px, .036, pz) * .036
        fx, fy = cam.pt(px, .095, pz)
        return (f'<ellipse cx="{cx:.1f}" cy="{cy + r:.1f}" rx="{r*1.5:.1f}" ry="{r*.45:.1f}" fill="#000" opacity=".6"/>'
                f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{r*.82:.1f}" ry="{r:.1f}" fill="#0E0A08" stroke="#3A322C" stroke-width=".8"/>'
                f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{r*.46:.1f}" ry="{r*.56:.1f}" fill="#4A3A22"/><circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r*.22:.1f}" fill="{col}"/>'
                f'<path d="M{fx - r*.62:.1f} {fy + 1.4:.1f} L{cx - r*.3:.1f} {cy:.1f} M{fx + r*.62:.1f} {fy + 1.4:.1f} L{cx + r*.3:.1f} {cy:.1f}" stroke="{col}" stroke-width="1.1"/>'
                f'<rect x="{fx - r*.8:.1f}" y="{fy - .4:.1f}" width="{r*1.6:.1f}" height="2" rx=".8" fill="{col}"/>')
    def leg(dx, dz, col):
        tx, ty = cam.pt(x + dx, .815, z + dz)
        return caster(x + dx, z + dz, col) + p3.pole(cam, x + dx, z + dz, .01, .09, .81, col) + f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="2.3" fill="{col}"/>'
    def stand(px, y, pz, r, op=.5):                                          # contact shadow of something standing on a shelf
        c = p3.proj(cam, p3.ring(cam, px + r * .35, pz, r * 1.25, 0, 20), y + .001)
        return poly(c, '#000', f'opacity="{op}"')
    def bottle(px, y, pz, h, r, glass, label, neck='#2A1A10'):
        bx, by = cam.pt(px, y, pz); u = cam.scale(px, y, pz)
        w, hh = r * u, h * u; e = w * .32
        body = (f'M{bx - w:.1f} {by:.1f} L{bx - w:.1f} {by - hh*.55:.1f} C{bx - w:.1f} {by - hh*.68:.1f} {bx - w*.36:.1f} {by - hh*.68:.1f} {bx - w*.34:.1f} {by - hh*.8:.1f} L{bx - w*.34:.1f} {by - hh:.1f} '
                f'L{bx + w*.34:.1f} {by - hh:.1f} L{bx + w*.34:.1f} {by - hh*.8:.1f} C{bx + w*.36:.1f} {by - hh*.68:.1f} {bx + w:.1f} {by - hh*.68:.1f} {bx + w:.1f} {by - hh*.55:.1f} L{bx + w:.1f} {by:.1f} Q{bx:.1f} {by + e:.1f} {bx - w:.1f} {by:.1f}Z')
        return (stand(px, y, pz, r) + f'<path d="{body}" fill="{glass}"/>'
                f'<path d="M{bx - w:.1f} {by - hh*.42:.1f} Q{bx:.1f} {by - hh*.42 + e:.1f} {bx + w:.1f} {by - hh*.42:.1f} L{bx + w:.1f} {by - hh*.14:.1f} Q{bx:.1f} {by - hh*.14 + e:.1f} {bx - w:.1f} {by - hh*.14:.1f}Z" fill="{label}"/>'
                f'<path d="M{bx - w*.42:.1f} {by - hh*.9:.1f} L{bx - w*.42:.1f} {by - hh*1.02:.1f} L{bx + w*.42:.1f} {by - hh*1.02:.1f} L{bx + w*.42:.1f} {by - hh*.9:.1f}Z" fill="{neck}"/>'
                f'<path d="M{bx - w*.68:.1f} {by - hh*.06:.1f} L{bx - w*.68:.1f} {by - hh*.54:.1f}" stroke="#fff" stroke-opacity=".3" stroke-width="{max(.8, w*.16):.1f}" stroke-linecap="round"/>')
    for dx, dz in ((-.33, .18), (.33, .18)):
        s += leg(dx, dz, DB)
    for yy in (.25, .78):                                                    # wooden shelves: top, front edge and the end facing the room
        s += box(cam, x - .35, x + .35, yy - .03, yy, z - .2, z + .2, '#24150A', '#1A0E06', '#3A2414')
        s += f'<polyline points="{P([cam.pt(x - .35, yy, z + .2), cam.pt(x - .35, yy, z - .2), cam.pt(x + .35, yy, z - .2)])}" stroke="{BR}" stroke-width="1.4" fill="none" stroke-linejoin="round"/>'
        if yy == .25:
            s += poly([cam.pt(x - .35, yy + .001, z - .06), cam.pt(x + .35, yy + .001, z - .06), cam.pt(x + .35, yy + .001, z + .2), cam.pt(x - .35, yy + .001, z + .2)], '#000', 'opacity=".25"')   # shaded by the upper shelf
            s += bottle(x - .1, yy, z + .03, .3, .036, '#5A2E14', '#C9B890')
            s += bottle(x + .13, yy, z, .29, .037, '#2E4A2A', '#A8A084', '#8A2A2E')
    for dx, dz in ((-.33, -.18), (.33, -.18)):
        s += leg(dx, dz, BR)
    # decanter: foot, drink inside the glass, stopper sitting in the neck
    dxw, dzw = x - .17, z - .04
    bx, by = cam.pt(dxw, .78, dzw); sc = cam.scale(x, .78, z)
    s += stand(dxw, .78, dzw, .07, .45)
    body = (f'M{bx - sc*.062:.1f} {by:.1f} C{bx - sc*.1:.1f} {by - sc*.07:.1f} {bx - sc*.075:.1f} {by - sc*.13:.1f} {bx - sc*.024:.1f} {by - sc*.155:.1f} L{bx - sc*.02:.1f} {by - sc*.21:.1f} L{bx - sc*.03:.1f} {by - sc*.222:.1f} '
            f'L{bx + sc*.03:.1f} {by - sc*.222:.1f} L{bx + sc*.02:.1f} {by - sc*.21:.1f} L{bx + sc*.024:.1f} {by - sc*.155:.1f} C{bx + sc*.075:.1f} {by - sc*.13:.1f} {bx + sc*.1:.1f} {by - sc*.07:.1f} {bx + sc*.062:.1f} {by:.1f} Q{bx:.1f} {by + sc*.02:.1f} {bx - sc*.062:.1f} {by:.1f}Z')
    ly = by - sc * .088
    s += f'<clipPath id="{rid}dec"><path d="{body}"/></clipPath><path d="{body}" fill="#CFE3E0" opacity=".34"/>'
    s += f'<g clip-path="url(#{rid}dec)"><rect x="{bx - sc*.1:.1f}" y="{ly:.1f}" width="{sc*.2:.1f}" height="{sc*.12:.1f}" fill="#9A4A1A" opacity=".9"/></g>'
    s += f'<ellipse cx="{bx:.1f}" cy="{ly:.1f}" rx="{sc*.079:.1f}" ry="{sc*.014:.1f}" fill="#D8803A" opacity=".85"/>'
    s += f'<path d="{body}" fill="none" stroke="#E8F4F2" stroke-opacity=".35" stroke-width=".9"/><path d="M{bx - sc*.056:.1f} {by - sc*.025:.1f} Q{bx - sc*.07:.1f} {by - sc*.08:.1f} {bx - sc*.034:.1f} {by - sc*.128:.1f}" stroke="#fff" stroke-opacity=".5" stroke-width="1.3" fill="none" stroke-linecap="round"/>'
    s += (f'<path d="M{bx - sc*.017:.1f} {by - sc*.2:.1f} L{bx - sc*.02:.1f} {by - sc*.226:.1f} L{bx + sc*.02:.1f} {by - sc*.226:.1f} L{bx + sc*.017:.1f} {by - sc*.2:.1f}Z" fill="#CFE3E0" opacity=".6"/>'
          f'<path d="M{bx:.1f} {by - sc*.285:.1f} L{bx + sc*.03:.1f} {by - sc*.252:.1f} L{bx + sc*.012:.1f} {by - sc*.224:.1f} L{bx - sc*.012:.1f} {by - sc*.224:.1f} L{bx - sc*.03:.1f} {by - sc*.252:.1f}Z" fill="#A9BDBA"/>'
          f'<path d="M{bx:.1f} {by - sc*.285:.1f} L{bx - sc*.03:.1f} {by - sc*.252:.1f} L{bx - sc*.004:.1f} {by - sc*.25:.1f}Z" fill="#E8F4F2" opacity=".8"/>')
    for px, pz, r in ((x + .26, z + .05, .03),):
        s += stand(px, .78, pz, r, .42)
    s += p3.place_glass(cam, 'coupe', x + .26, .78, z + .05, .9) + p3.place_glass(cam, 'high', x + .07, .78, z - .08, .9, liquid='#9A4A1A')
    return s

def clock_face(x, y, r):
    """Hour marks and two hands at ten past ten."""
    at = lambda deg, k: (x + r * k * math.sin(math.radians(deg)), y - r * k * math.cos(math.radians(deg)))
    ln = lambda deg, a, b, w: '<line x1="{:.1f}" y1="{:.1f}" x2="{:.1f}" y2="{:.1f}" stroke="#1A0E06" stroke-width="{:.2f}" stroke-linecap="round"/>'.format(*at(deg, a), *at(deg, b), w)
    return ''.join(ln(d, .8, .9, r*.09) for d in (0, 90, 180, 270)) + ln(305, 0, .5, r*.17) + ln(60, 0, .74, r*.12) + f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r*.1:.2f}" fill="#1A0E06"/>'

def oval_floor(cam, cx, cz, rx, rz, y, n=240):
    return [cam.pt(cx + rx * math.cos(2 * math.pi * i / n), y, cz + rz * math.sin(2 * math.pi * i / n)) for i in range(n)]

def rug(cam, rid):
    cz, RX, RZ = .15, 2.75, 1.7
    s = poly(oval_floor(cam, 0, cz, RX + .05, RZ + .05, .004), '#000', f'opacity=".35" filter="url(#{rid}blur)"')
    for k, c in ((1, '#3A1218'), (.977, '#C9A15A'), (.962, '#2A0E12'), (.84, '#5C1A26'), (.825, '#C9A15A'), (.81, '#4A1520')):
        s += poly(oval_floor(cam, 0, cz, RX * k, RZ * k, .006), c)
    for i in range(56):
        t_ = 2 * math.pi * i / 56
        a_ = cam.pt(RX * .84 * math.cos(t_), .007, cz + RZ * .84 * math.sin(t_)); e = cam.pt(RX * .955 * math.cos(t_), .007, cz + RZ * .955 * math.sin(t_))
        s += f'<line x1="{a_[0]:.1f}" y1="{a_[1]:.1f}" x2="{e[0]:.1f}" y2="{e[1]:.1f}" stroke="#C9A15A" stroke-opacity=".4" stroke-width="1.2"/>'
    s += f'<clipPath id="{rid}rugclip"><polygon points="{P(oval_floor(cam, 0, cz, RX, RZ, .006))}"/></clipPath><rect width="{W}" height="{H}" filter="url(#{rid}grain)" opacity=".35" clip-path="url(#{rid}rugclip)"/>'
    return s

# ------------------------------------------------------------------ scene
def scene(cam, rid):
    rng = random.Random(7)
    b = f'<svg class="scene" viewBox="0 0 {W} {H}" width="{W}" height="{H}" aria-hidden="true"><defs>{defs_all(rid)}{extra_defs(rid)}</defs>'
    b += f'<rect width="{W}" height="{H}" fill="#0A0806"/>'
    b += wall(cam, rid)
    b += sunburst_mirror(cam, rid)
    for x, y in SCONCES:
        b += fan_sconce(cam, rid, x, y)
    b += floor_rect(cam, -7, -4, 7, WALLZ, '#3A2414')
    b += herringbone(cam, rng, '#4A2F1B', '#2A190E', (-7, 7, -3.2, WALLZ), vary=.13)
    b += f'<rect y="{cam.pt(0, 0, WALLZ)[1]:.0f}" width="{W}" height="{H}" filter="url(#{rid}woodgrain)" opacity=".35"/>'
    b += rug(cam, rid)
    b += fireplace(cam, rid)
    b += gramophone(cam, rid)
    b += floor_lamp(cam, rid)
    # woman choosing a record at the gramophone (floor lamp on her left: mirrored so the rim faces it)
    x, z = -2.64, 2.85
    b += blob(cam, rid, x, z, .3, .55)
    b += cast(cam, rid, x, z, 1.68, .4, (FLOOR_LAMP[0], 1.9, FLOOR_LAMP[2]), .3, maxlen=1.2, zmax=WALLZ - .05)
    b += standing(cam, rid, x, z, 'flapper', 1.68, mirror=True, live='dance band')
    # butler beside the fireplace, trolley in front of him; the fire is on his right
    b += blob(cam, rid, 4.12, 2.75, .3, .6)
    b += cast(cam, rid, 4.12, 2.75, 1.8, .45, (FIRE_LIGHT[0], 1.9, FIRE_LIGHT[2]), .3, maxlen=1.0)
    b += standing(cam, rid, 4.12, 2.75, 'waiter', 1.8, mirror=True, live='band butler')
    b += drinks_trolley(cam, rid, 3.06, .82)
    b += lamp_pool(cam, rid, r=2.3)
    b += table_block(cam, rid, PENDANTS)
    b += f'<rect width="{W}" height="{H}" fill="url(#{rid}grade)"/>'
    b += you_and_chair(cam, rid)
    b += f'<rect width="{W}" height="{H}" fill="url(#{rid}vig)"/></svg>'
    return b

if __name__ == '__main__':
    cam = Cam(**CAMP)
    frames = [frame_html('H1 · Herringbone lounge', scene(cam, 'h1'), cam,
                         'Green deco lounge: fan wallpaper, sunburst mirror, marble fireplace, gramophone with a guest choosing a record, fringed floor lamp, oak herringbone with an oval deco rug, butler with drinks trolley.',
                         'Herringbone lounge · round 1')]
    html, w = board_html(frames, 'Herringbone lounge')
    os.makedirs(os.path.join(BASE, 'out'), exist_ok=True)
    open(os.path.join(BASE, 'out', 'fd-herringbone.dc.html'), 'w').write(html)
    print(w, len(html))
