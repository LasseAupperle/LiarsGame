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
    s = f'<circle cx="{bx:.1f}" cy="{by - sc*.05:.1f}" r="{sc*.75:.1f}" fill="url(#{rid}warmwall)"/>'
    w = sc * .14
    s += f'<path d="M{bx - w:.1f} {by:.1f} A{w:.1f} {w:.1f} 0 0 1 {bx + w:.1f} {by:.1f}Z" fill="#F7DFA8"/>'
    for k in range(-2, 3):
        e = (bx + w * math.sin(k * .5), by - w * math.cos(k * .5))
        s += f'<line x1="{bx:.1f}" y1="{by:.1f}" x2="{e[0]:.1f}" y2="{e[1]:.1f}" stroke="#C9A15A" stroke-width="1"/>'
    s += f'<rect x="{bx - w*.6:.1f}" y="{by:.1f}" width="{w*1.2:.1f}" height="{w*.25:.1f}" fill="#C9A15A"/>'
    return s

def fireplace(cam, rid):
    x0, x1 = FIRE['x0'], FIRE['x1']
    z = WALLZ - .02
    s = blob(cam, rid, (x0 + x1) / 2, WALLZ - .3, .9, .4)
    # hearth slab
    s += poly([cam.pt(x0 - .12, .04, z - .38), cam.pt(x1 + .12, .04, z - .38), cam.pt(x1 + .12, .04, z), cam.pt(x0 - .12, .04, z)], '#5A5446')
    s += poly(wall_quad(cam, x0 - .12, x1 + .12, z - .38, 0, .04), '#3A362E')
    # marble surround + mantel shelf
    s += poly(wall_quad(cam, x0, x1, z, 0, 1.12), f'url(#{rid}marble)')
    s += f'<rect width="{W}" height="{H}" filter="url(#{rid}marble2)" opacity=".18" clip-path="url(#{rid}fpclip)"/>'
    s += f'<clipPath id="{rid}fpclip"><polygon points="{P(wall_quad(cam, x0, x1, z, 0, 1.12))}"/></clipPath>'
    s += poly([cam.pt(x0 - .1, 1.12, z - .18), cam.pt(x1 + .1, 1.12, z - .18), cam.pt(x1 + .1, 1.12, z), cam.pt(x0 - .1, 1.12, z)], '#8A8272')
    s += poly(wall_quad(cam, x0 - .1, x1 + .1, z - .18, 1.06, 1.12), '#5E5A4E')
    # firebox
    s += poly(wall_quad(cam, x0 + .24, x1 - .24, z - .001, .04, .78), '#0C0604')
    fx0, fx1 = cam.pt(x0 + .34, .1, z)[0], cam.pt(x1 - .34, .1, z)[0]
    fy = cam.pt(0, .1, z)[1]; ft = cam.pt(0, .55, z)[1]
    w = fx1 - fx0
    s += f'<polygon points="{P(wall_quad(cam, x0 + .24, x1 - .24, z - .002, .04, .78))}" fill="url(#{rid}fireglow)"/>'
    s += f'<ellipse cx="{(fx0 + fx1)/2:.1f}" cy="{fy:.1f}" rx="{w*.9:.1f}" ry="{(fy - ft)*.9:.1f}" fill="url(#{rid}firelight)"/>'
    s += f'<g filter="url(#{rid}blur2)">'
    s += (f'<path d="M{fx0:.1f} {fy:.1f} Q{fx0 + w*.1:.1f} {ft + (fy-ft)*.4:.1f} {fx0 + w*.25:.1f} {ft + (fy-ft)*.55:.1f} Q{fx0 + w*.32:.1f} {ft:.1f} {fx0 + w*.45:.1f} {ft + (fy-ft)*.35:.1f} '
          f'Q{fx0 + w*.56:.1f} {ft - (fy-ft)*.1:.1f} {fx0 + w*.64:.1f} {ft + (fy-ft)*.4:.1f} Q{fx0 + w*.8:.1f} {ft + (fy-ft)*.2:.1f} {fx0 + w*.82:.1f} {ft + (fy-ft)*.6:.1f} Q{fx0 + w*.95:.1f} {ft + (fy-ft)*.5:.1f} {fx1:.1f} {fy:.1f}Z" fill="#FF8A3A"/>')
    s += (f'<path d="M{fx0 + w*.15:.1f} {fy:.1f} Q{fx0 + w*.3:.1f} {ft + (fy-ft)*.5:.1f} {fx0 + w*.42:.1f} {ft + (fy-ft)*.62:.1f} Q{fx0 + w*.5:.1f} {ft + (fy-ft)*.35:.1f} {fx0 + w*.6:.1f} {ft + (fy-ft)*.62:.1f} '
          f'Q{fx0 + w*.75:.1f} {ft + (fy-ft)*.55:.1f} {fx0 + w*.85:.1f} {fy:.1f}Z" fill="#FFD36A"/>')
    s += '</g>'
    s += (f'<path d="M{fx0 + w*.3:.1f} {fy:.1f} Q{fx0 + w*.4:.1f} {ft + (fy-ft)*.6:.1f} {fx0 + w*.5:.1f} {ft + (fy-ft)*.7:.1f} Q{fx0 + w*.6:.1f} {ft + (fy-ft)*.6:.1f} {fx0 + w*.7:.1f} {fy:.1f}Z" fill="#FFF0B0" opacity=".85" filter="url(#{rid}blur2)"/>')
    for k in range(9):
        ex = fx0 + w * (.08 + k * .105)
        s += f'<ellipse cx="{ex:.1f}" cy="{fy - 1:.1f}" rx="{w*.06:.1f}" ry="2.2" fill="{"#FF6A20" if k % 2 else "#FFB040"}"/>'
    s += f'<rect x="{fx0:.1f}" y="{fy:.1f}" width="{w:.1f}" height="4" rx="2" fill="#2A1408"/>'
    # brass fender in front
    s += f'<polyline points="{P([cam.pt(x0 + .05, .12, z - .3), cam.pt(x1 - .05, .12, z - .3)])}" stroke="#C9A15A" stroke-width="2.5" fill="none"/>'
    # clock + candlesticks on the mantel
    mx, my = cam.pt((x0 + x1) / 2, 1.12, z - .08)
    msc = cam.scale(mx, 1.12, z)
    s += f'<rect x="{mx - msc*.1:.1f}" y="{my - msc*.22:.1f}" width="{msc*.2:.1f}" height="{msc*.22:.1f}" rx="{msc*.03:.1f}" fill="#2A1A0C" stroke="#C9A15A" stroke-width="1.2"/>'
    s += f'<circle cx="{mx:.1f}" cy="{my - msc*.12:.1f}" r="{msc*.06:.1f}" fill="#E8DCC4"/><line x1="{mx:.1f}" y1="{my - msc*.12:.1f}" x2="{mx:.1f}" y2="{my - msc*.16:.1f}" stroke="#2A1A0C" stroke-width="1"/>'
    for dx in (-.42, .42):
        cx_, cy_ = cam.pt((x0 + x1) / 2 + dx, 1.12, z - .08)
        s += f'<rect x="{cx_ - 1.5:.1f}" y="{cy_ - msc*.18:.1f}" width="3" height="{msc*.18:.1f}" fill="#C9A15A"/><rect x="{cx_ - 1.6:.1f}" y="{cy_ - msc*.26:.1f}" width="3.2" height="{msc*.08:.1f}" fill="#F4EAD5"/>'
        s += f'<circle cx="{cx_:.1f}" cy="{cy_ - msc*.28:.1f}" r="{max(6, msc*.06):.1f}" fill="url(#{rid}glow)"/><ellipse cx="{cx_:.1f}" cy="{cy_ - msc*.28:.1f}" rx="1.8" ry="3.2" fill="#FFD48A"/>'
    # firelight on the floor in front of the hearth
    gx, gy = cam.pt((x0 + x1) / 2, 0, WALLZ - .9)
    s += f'<ellipse cx="{gx:.1f}" cy="{gy:.1f}" rx="{cam.scale(gx, 0, WALLZ) * 1.3:.1f}" ry="{cam.scale(gx, 0, WALLZ) * .4:.1f}" fill="url(#{rid}firelight)" opacity=".6"/>'
    return s

def gramophone(cam, rid):
    x, z = -3.45, WALLZ - .32
    s = blob(cam, rid, x, z, .45, .55)
    # cabinet (front face + top), brass handles
    s += poly(wall_quad(cam, x - .32, x + .32, z - .2, 0, .8), '#3A2212')
    s += poly([cam.pt(x - .32, .8, z - .2), cam.pt(x + .32, .8, z - .2), cam.pt(x + .32, .8, z + .2), cam.pt(x - .32, .8, z + .2)], '#4A2C16')
    for dx in (-.15, .15):
        s += f'<polygon points="{P(wall_quad(cam, x + dx - .13, x + dx + .13, z - .201, .12, .7))}" fill="none" stroke="#C9A15A" stroke-opacity=".5" stroke-width="1"/>'
    # turntable box, horn
    s += poly(wall_quad(cam, x - .2, x + .2, z - .1, .8, .92), '#2A1A0C')
    s += poly([cam.pt(x - .2, .92, z - .1), cam.pt(x + .2, .92, z - .1), cam.pt(x + .2, .92, z + .15), cam.pt(x - .2, .92, z + .15)], '#3A2414')
    s += poly(p3.proj(cam, p3.ring(cam, x, z, .14, 0, 24), .925), '#120A08')
    bx, by = cam.pt(x + .1, .95, z + .05)
    hx, hy = cam.pt(x + .05, 1.45, z + .05)
    sc = cam.scale(x, 1.2, z)
    s += f'<path d="M{bx:.1f} {by:.1f} Q{bx + sc*.05:.1f} {by - sc*.25:.1f} {hx:.1f} {hy:.1f}" stroke="#C9A15A" stroke-width="{max(2, sc*.025):.1f}" fill="none"/>'
    s += (f'<path d="M{hx - sc*.02:.1f} {hy + sc*.02:.1f} Q{hx - sc*.1:.1f} {hy - sc*.2:.1f} {hx - sc*.28:.1f} {hy - sc*.32:.1f} '
          f'Q{hx - sc*.08:.1f} {hy - sc*.44:.1f} {hx + sc*.08:.1f} {hy - sc*.36:.1f} Q{hx + sc*.04:.1f} {hy - sc*.14:.1f} {hx + sc*.03:.1f} {hy + sc*.02:.1f}Z" fill="#C9A15A"/>')
    s += f'<path d="M{hx - sc*.26:.1f} {hy - sc*.32:.1f} Q{hx - sc*.08:.1f} {hy - sc*.42:.1f} {hx + sc*.07:.1f} {hy - sc*.35:.1f}" stroke="#7A5A20" stroke-width="1.2" fill="none"/>'
    s += f'<path d="M{hx - sc*.18:.1f} {hy - sc*.28:.1f} Q{hx - sc*.1:.1f} {hy - sc*.18:.1f} {hx - sc*.02:.1f} {hy - sc*.05:.1f}" stroke="#FFE2B0" stroke-opacity=".45" stroke-width="1.4" fill="none"/>'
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
    s += f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="{sc*1.3:.1f}" fill="url(#{rid}warmwall)"/>'
    s += f'<circle cx="{tx:.1f}" cy="{ty - sc*.08:.1f}" r="{sc*.45:.1f}" fill="url(#{rid}glow)"/>'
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
    legs = [(-.33, -.18), (.33, -.18), (.33, .18), (-.33, .18)]
    back = [l for l in legs if l[1] > 0]; front = [l for l in legs if l[1] < 0]
    for dx, dz in back:
        s += p3.pole(cam, x + dx, z + dz, .01, .06, .8, '#8A6A30')
        wx, wy = cam.pt(x + dx, .04, z + dz)
        s += f'<circle cx="{wx:.1f}" cy="{wy:.1f}" r="3.2" fill="#1A120C" stroke="#8A6A30" stroke-width="1"/>'
    for yy in (.25, .78):                                                    # solid wooden shelves with an edge
        s += poly([cam.pt(x - .35, yy, z - .2), cam.pt(x + .35, yy, z - .2), cam.pt(x + .35, yy, z + .2), cam.pt(x - .35, yy, z + .2)], '#3A2414')
        s += poly([cam.pt(x - .35, yy, z - .2), cam.pt(x + .35, yy, z - .2), cam.pt(x + .35, yy - .03, z - .2), cam.pt(x - .35, yy - .03, z - .2)], '#24150A')
        s += f'<polyline points="{P([cam.pt(x - .35, yy, z - .2), cam.pt(x + .35, yy, z - .2)])}" stroke="#C9A15A" stroke-width="1.4" fill="none"/>'
    for dx, dz in front:
        s += p3.pole(cam, x + dx, z + dz, .01, .06, .8, '#C9A15A')
        wx, wy = cam.pt(x + dx, .04, z + dz)
        s += f'<circle cx="{wx:.1f}" cy="{wy:.1f}" r="4" fill="#1A120C" stroke="#C9A15A" stroke-width="1"/>'
    # a bottle on the lower shelf
    lx, ly = cam.pt(x + .12, .25, z)
    lsc = cam.scale(x, .25, z)
    s += f'<rect x="{lx - lsc*.035:.1f}" y="{ly - lsc*.2:.1f}" width="{lsc*.07:.1f}" height="{lsc*.2:.1f}" rx="{lsc*.015:.1f}" fill="#2E4A2A"/><rect x="{lx - lsc*.012:.1f}" y="{ly - lsc*.28:.1f}" width="{lsc*.024:.1f}" height="{lsc*.09:.1f}" fill="#2E4A2A"/><rect x="{lx - lsc*.03:.1f}" y="{ly - lsc*.13:.1f}" width="{lsc*.06:.1f}" height="{lsc*.05:.1f}" fill="#E8DCC4" opacity=".6"/>'
    # decanter + bottles + glasses
    bx, by = cam.pt(x - .12, .78, z)
    sc = cam.scale(x, .78, z)
    s += f'<path d="M{bx - sc*.07:.1f} {by:.1f} Q{bx - sc*.09:.1f} {by - sc*.12:.1f} {bx - sc*.025:.1f} {by - sc*.16:.1f} L{bx - sc*.02:.1f} {by - sc*.22:.1f} L{bx + sc*.02:.1f} {by - sc*.22:.1f} L{bx + sc*.025:.1f} {by - sc*.16:.1f} Q{bx + sc*.09:.1f} {by - sc*.12:.1f} {bx + sc*.07:.1f} {by:.1f}Z" fill="#CFE3E0" opacity=".4"/>'
    s += f'<path d="M{bx - sc*.075:.1f} {by - sc*.01:.1f} Q{bx - sc*.08:.1f} {by - sc*.08:.1f} {bx:.1f} {by - sc*.09:.1f} Q{bx + sc*.08:.1f} {by - sc*.08:.1f} {bx + sc*.075:.1f} {by - sc*.01:.1f}Z" fill="#9A4A1A" opacity=".85"/>'
    s += f'<circle cx="{bx:.1f}" cy="{by - sc*.25:.1f}" r="{sc*.025:.1f}" fill="#CFE3E0" opacity=".6"/>'
    gx, gy = cam.pt(x + .15, .78, z - .05)
    s += p3.glass_highball(gx, gy, sc * .9, '#9A4A1A') + p3.glass_coupe(gx + sc * .1, gy, sc * .9, '#C88A3A')
    return s

def oval_floor(cam, cx, cz, rx, rz, y, n=96):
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
    b += herringbone(cam, rng, '#4E321C', '#20120A', (-7, 7, -3.2, WALLZ))
    b += f'<rect y="{cam.pt(0, 0, WALLZ)[1]:.0f}" width="{W}" height="{H}" filter="url(#{rid}woodgrain)" opacity=".35"/>'
    b += rug(cam, rid)
    b += fireplace(cam, rid)
    b += gramophone(cam, rid)
    b += floor_lamp(cam, rid)
    # woman choosing a record at the gramophone (floor lamp on her left: mirrored so the rim faces it)
    x, z = -2.85, 2.85
    b += blob(cam, rid, x, z, .3, .55)
    b += cast(cam, rid, x, z, 1.68, .4, (FLOOR_LAMP[0], 1.9, FLOOR_LAMP[2]), .3, maxlen=1.2, zmax=WALLZ - .05)
    b += standing(cam, rid, x, z, 'flapper', 1.68, mirror=True)
    # butler beside the fireplace, trolley in front of him; the fire is on his right
    b += blob(cam, rid, 4.05, 2.75, .3, .6)
    b += cast(cam, rid, 4.05, 2.75, 1.8, .45, (FIRE_LIGHT[0], 1.9, FIRE_LIGHT[2]), .3, maxlen=1.0)
    b += standing(cam, rid, 4.05, 2.75, 'waiter', 1.8, mirror=True)
    b += drinks_trolley(cam, rid, 3.12, 1.0)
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
