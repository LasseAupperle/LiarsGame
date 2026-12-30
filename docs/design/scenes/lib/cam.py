# One true camera for floor, walls, table and players. World: x right, y up, z away from you.
import math, random

W, H = 980, 740

class Cam:
    def __init__(self, pitch_deg, dist, f, cx=490, cy=360, target=(0, 0.75, 0), vshift=False):
        p = math.radians(pitch_deg)
        self.p, self.f, self.cx, self.cy = p, f, cx, cy
        self.va = p
        tx, ty, tz = target
        self.C = (tx, ty + dist * math.sin(p), tz - dist * math.cos(p))
        if vshift:
            # shift lens: keep the sensor vertical so vertical lines stay vertical;
            # same viewpoint, same table angle, image shifted so the table lands at cy
            self.p = 0.0
            self.fw = (0, 0, 1)
            self.up = (0, 1, 0)
            self.f = f * math.cos(p)
            yc = (ty - self.C[1]); zc = (tz - self.C[2])
            self.cy = cy + self.f * yc / zc
        else:
            self.fw = (0, -math.sin(p), math.cos(p))
            self.up = (0, math.cos(p), math.sin(p))

    def cam(self, X, Y, Z):
        v = (X - self.C[0], Y - self.C[1], Z - self.C[2])
        xc = v[0]
        yc = v[1] * self.up[1] + v[2] * self.up[2]
        zc = v[1] * self.fw[1] + v[2] * self.fw[2]
        return xc, yc, zc

    def pt(self, X, Y, Z):
        xc, yc, zc = self.cam(X, Y, Z)
        zc = max(zc, 0.05)
        return (self.cx + self.f * xc / zc, self.cy - self.f * yc / zc)

    def depth(self, X, Y, Z):
        return self.cam(X, Y, Z)[2]

    def scale(self, X, Y, Z):
        return self.f / max(self.cam(X, Y, Z)[2], 0.05)

    def horizon(self):
        return self.cy - self.f * math.tan(self.p)

def P(pts):
    return ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts)

def poly(pts, fill, extra=''):
    return f'<polygon points="{P(pts)}" fill="{fill}" {extra}/>'

def mix(c1, c2, t):
    a = [int(c1[i:i+2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i+2], 16) for i in (1, 3, 5)]
    return '#' + ''.join(f'{round(a[i] + (b[i]-a[i]) * t):02x}' for i in range(3))

def jitter(col, rng, amt=0.12):
    return mix(col, '#000000', rng.random() * amt) if rng.random() < .5 else mix(col, '#ffffff', rng.random() * amt * .5)

def onscreen(pts, pad=40):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return max(xs) > -pad and min(xs) < W + pad and max(ys) > -pad and min(ys) < H + pad

# ---------- floor & room in world coordinates ----------
def floor_rect(cam, x0, z0, x1, z1, fill, extra=''):
    return poly([cam.pt(x0, 0, z0), cam.pt(x1, 0, z0), cam.pt(x1, 0, z1), cam.pt(x0, 0, z1)], fill, extra)

def clip_rect(pts, x0, x1, z0, z1):
    """Cut a convex polygon (x, z) off along the edges of a rectangle."""
    for ax, lim, sg in ((0, x0, 1), (0, x1, -1), (1, z0, 1), (1, z1, -1)):
        out = []
        for p, q in zip(pts, pts[1:] + pts[:1]):
            a, b = sg * (p[ax] - lim), sg * (q[ax] - lim)
            if a >= 0: out.append(p)
            if a * b < 0:
                t = a / (a - b)
                out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
        pts = out
        if not pts: break
    return pts

def herringbone(cam, rng, base, dark, room, w=0.09, L=0.45, vary=.3):
    x0, x1, z0, z1 = room
    out = []
    c = math.sqrt(.5)
    for s_ in range(-30, 30):
        for k in range(-80, 80):
            ox, oy = s_ * L + k * w, -s_ * L + k * w
            for rect in ([(ox, oy), (ox+L, oy), (ox+L, oy+w), (ox, oy+w)], [(ox, oy+w), (ox+w, oy+w), (ox+w, oy+w+L), (ox, oy+w+L)]):
                wp = [(c*(a - b), c*(a + b)) for a, b in rect]
                if max(p[0] for p in wp) < x0 or min(p[0] for p in wp) > x1 or max(p[1] for p in wp) < z0 or min(p[1] for p in wp) > z1:
                    continue
                wp = clip_rect(wp, x0, x1, z0, z1)                             # cut the plank off at the wall, straight
                if len(wp) < 3: continue
                if cam.depth(sum(p[0] for p in wp)/len(wp), 0, sum(p[1] for p in wp)/len(wp)) < 0.3: continue
                sp = [cam.pt(x, 0, z) for x, z in wp]
                if not onscreen(sp): continue
                out.append(poly(sp, jitter(base, rng, vary), f'stroke="{dark}" stroke-width=".7"'))
    return ''.join(out)

def planks(cam, rng, base, dark, room, width=0.14, seam=1.4):
    x0, x1, z0, z1 = room
    out = []
    X = x0
    while X < x1:
        z = z0 - rng.random() * seam
        while z < z1:
            z2 = z + seam * (0.6 + rng.random() * 0.7)
            za, zb = max(z, z0), min(z2, z1)
            if zb > za:
                sp = [cam.pt(X, 0, za), cam.pt(X + width, 0, za), cam.pt(X + width, 0, zb), cam.pt(X, 0, zb)]
                if onscreen(sp): out.append(poly(sp, jitter(base, rng, .26), f'stroke="{dark}" stroke-width=".8"'))
            z = z2
        X += width
    return ''.join(out)

def checker(cam, c1, c2, room, size=0.5, stroke='none'):
    x0, x1, z0, z1 = room
    out = []
    i = 0
    z = z0
    while z < z1:
        X = x0; j = 0
        while X < x1:
            sp = [cam.pt(X, 0, z), cam.pt(X + size, 0, z), cam.pt(X + size, 0, min(z + size, z1)), cam.pt(X, 0, min(z + size, z1))]
            if onscreen(sp): out.append(poly(sp, c1 if (i + j) % 2 == 0 else c2, f'stroke="{stroke}" stroke-width=".6"'))
            X += size; j += 1
        z += size; i += 1
    return ''.join(out)

def circle_floor(cam, cx, cz, r, y=0, n=72):
    return [cam.pt(cx + r * math.cos(2 * math.pi * i / n), y, cz + r * math.sin(2 * math.pi * i / n)) for i in range(n)]

def oval(cam, a, b, y, n=96, cx=0, cz=0):
    # stadium-like superellipse for the table
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        ct, st = math.cos(t), math.sin(t)
        e = 0.35
        x = a * math.copysign(abs(ct) ** e, ct)
        z = b * math.copysign(abs(st) ** (1), st)
        pts.append(cam.pt(cx + x, y, cz + z))
    return pts

def wall_quad(cam, x0, x1, z, y0, y1):
    return [cam.pt(x0, y0, z), cam.pt(x1, y0, z), cam.pt(x1, y1, z), cam.pt(x0, y1, z)]

def side_quad(cam, x, z0, z1, y0, y1):
    return [cam.pt(x, y0, z0), cam.pt(x, y0, z1), cam.pt(x, y1, z1), cam.pt(x, y1, z0)]

def box(cam, x0, x1, y0, y1, z0, z1, front, side, top=None):
    """Upright box with every face the camera can see: the side facing the middle of the room, top, front (z0 = nearest)."""
    s = ''
    if x1 < cam.C[0]: s += poly(side_quad(cam, x1, z0, z1, y0, y1), side)
    if x0 > cam.C[0]: s += poly(side_quad(cam, x0, z0, z1, y0, y1), side)
    if top and y1 < cam.C[1]:
        s += poly([cam.pt(x0, y1, z0), cam.pt(x1, y1, z0), cam.pt(x1, y1, z1), cam.pt(x0, y1, z1)], top)
    return s + poly(wall_quad(cam, x0, x1, z0, y0, y1), front)

# ---------- table ----------
TA, TB, TY = 1.8, 0.84, 0.76   # half-width, half-depth, height (m)

def table_svg(cam, rid, felt=('#6E2230', '#4E1722', '#36101A')):
    rim_top = oval(cam, TA + .12, TB + .12, TY)
    rim_bot = oval(cam, TA + .12, TB + .12, TY - .07)
    felt_pts = oval(cam, TA, TB, TY + .005)
    inner = oval(cam, TA - .08, TB - .08, TY + .006)
    # front band (visible lower half): build polygon from bottom of rim front
    n = len(rim_top)
    front = [rim_top[i] for i in range(n) if math.sin(2*math.pi*i/n) <= 0]
    frontb = [rim_bot[i] for i in range(n) if math.sin(2*math.pi*i/n) <= 0]
    s = f'''<defs><radialGradient id="{rid}felt" cx="50%" cy="40%" r="60%"><stop offset="0" stop-color="{felt[0]}"/><stop offset=".62" stop-color="{felt[1]}"/><stop offset="1" stop-color="{felt[2]}"/></radialGradient>
<linearGradient id="{rid}rim" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5A3A20"/><stop offset="1" stop-color="#1E120A"/></linearGradient></defs>'''
    shadow = oval(cam, TA + .35, TB + .35, 0.0)
    s += poly(shadow, '#000', f'opacity=".55" filter="url(#{rid}blur)"')
    s += poly(front + frontb[::-1], '#1A0F08')
    s += poly(rim_top, f'url(#{rid}rim)')
    s += f'<clipPath id="{rid}rimclip"><polygon points="{P(rim_top)}"/></clipPath><clipPath id="{rid}feltclip"><polygon points="{P(felt_pts)}"/></clipPath>'
    s += f'<rect width="{W}" height="{H}" filter="url(#{rid}woodgrain)" clip-path="url(#{rid}rimclip)" opacity=".7"/>'
    s += f'<polygon points="{P(oval(cam, TA + .065, TB + .065, TY + .002))}" fill="none" stroke="#C9A15A" stroke-opacity=".55" stroke-width="1.3"/>'
    s += poly(felt_pts, f'url(#{rid}felt)')
    s += f'<rect width="{W}" height="{H}" filter="url(#{rid}grain)" clip-path="url(#{rid}feltclip)" opacity=".55"/>'
    s += f'<polygon points="{P(oval(cam, TA - .025, TB - .025, TY + .006))}" fill="none" stroke="#000" stroke-opacity=".35" stroke-width="1" stroke-dasharray="3 3"/>'
    s += f'<polygon points="{P(inner)}" fill="none" stroke="#C9A15A" stroke-opacity=".55" stroke-width="1.5"/>'
    s += f'<polygon points="{P(rim_top)}" fill="none" stroke="#000" stroke-opacity=".5" stroke-width="1"/>'
    return s

SEATS = {  # world positions of the anchor (chest at table height), facing the table
    'you':   (0.0, TY - 0.02, -(TB + 0.55)),
    'left':  (-(TA + 0.42), TY - 0.02, 0.05),
    'far':   (0.0, TY - 0.02, TB + 0.42),
    'right': (TA + 0.42, TY - 0.02, 0.05),
}
FIG_M = 0.85   # metres covered by the 120-unit silhouette viewBox

def seat_box(cam, key):
    X, Y, Z = SEATS[key]
    sx, sy = cam.pt(X, Y, Z)
    size = cam.scale(X, Y, Z) * FIG_M
    return sx, sy, size

def defs(rid):
    return f'''<filter id="{rid}blur" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="10"/></filter>
<filter id="{rid}blur2" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.5"/></filter>
<filter id="{rid}grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="3"/><feColorMatrix type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .3 0"/></filter>
<filter id="{rid}woodgrain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.004 0.12" numOctaves="3" seed="9"/><feColorMatrix type="matrix" values="0 0 0 0 .15  0 0 0 0 .08  0 0 0 0 .03  0 0 0 .6 -.1"/></filter>
<radialGradient id="{rid}glow"><stop offset="0" stop-color="#FFD48A" stop-opacity=".6"/><stop offset=".35" stop-color="#FFC060" stop-opacity=".2"/><stop offset="1" stop-color="#FFB040" stop-opacity="0"/></radialGradient>
<radialGradient id="{rid}pool" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#FFD98C" stop-opacity=".30"/><stop offset=".5" stop-color="#FFB45A" stop-opacity=".09"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
<radialGradient id="{rid}vig" cx="50%" cy="48%" r="72%"><stop offset=".5" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".8"/></radialGradient>'''

def lamp_pool(cam, rid, r=2.6):
    pts = circle_floor(cam, 0, 0, r, y=0)
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    return f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{(max(xs)-min(xs))/2:.0f}" ry="{(max(ys)-min(ys))/2:.0f}" fill="url(#{rid}pool)"/>'
