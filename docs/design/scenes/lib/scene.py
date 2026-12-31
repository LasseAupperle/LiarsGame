"""Shared pieces for the Liars Game table scenes (one camera for everything).

Everything here was settled on the jazz-club board (round 9):
- camera: 36 deg pitch, shift lens (verticals stay vertical), dist 5.8 m, f 900, table at cy 425
- poker table 3.9 x 1.8 m with rail, racetrack and felt; opponents seated across the back so the
  table hides their lower bodies; bodies run into the far rail (no gap, no stripe)
- every person has a neck; lit gradient fill + rim light; cast shadows come from a light list
- you are seen from behind in the foreground, shoulders in gold, chair back behind you
Scene files (e.g. speakeasy.py) add the room, props, staff and guests.
"""
import math, re, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from cam import *          # noqa: E402,F401
import props3d as p3       # noqa: E402

HERE = os.path.dirname(__file__)
CAMP = dict(pitch_deg=36, dist=5.8, f=900, cy=425, vshift=True)
TAB = dict(a=1.95, b=0.9, r=0.5)
SEATS_BEHIND = {
    'left':  (-1.3, TY - 0.02, 0.9 + 0.4),
    'far':   (0.0, TY - 0.02, 0.9 + 0.4),
    'right': (1.3, TY - 0.02, 0.9 + 0.4),
}
LOOK = {'left': ('#C8414B', 'cloche'), 'far': ('#2E9C93', 'top'), 'right': ('#4A78E0', 'bowler'), 'you': ('#D4A93E', 'fedora')}
HELD = {}                      # seat -> number of cards that player holds; empty: no arms and cards (the empty room looks)
SEATED = ['left', 'far', 'right']  # the opponents at the table: two sit left and right, one sits opposite you
LIFT = {}                      # seat -> how much higher the hands are held (phone: the name plates stand in front)
SLUMP = set()                  # seats whose player lets the head hang (the loser of a Liar call)
OFFLINE = set()                # seats of players who lost their connection: faded, with a dashed outline
INK = '#0A0506'
RIM = '#E8B070'

# ---------------------------------------------------------------- hats + silhouettes
HATS = {
    'fedora': '<path d="M30 37 Q60 30 90 37 Q60 44 30 37Z" fill="C"/><path d="M43 36 L46 17 Q53 13 60 17 Q67 13 74 17 L77 36 Z" fill="C"/><rect x="44" y="29" width="32" height="5" fill="#000" opacity=".4"/>',
    'bowler': '<path d="M34 38 Q60 32 86 38 Q60 43 34 38Z" fill="C"/><path d="M42 37 A18 19 0 0 1 78 37 Z" fill="C"/><rect x="42" y="31" width="36" height="5" fill="#000" opacity=".4"/>',
    'top': '<path d="M33 37 Q60 31 87 37 Q60 42 33 37Z" fill="C"/><path d="M45 36 L46 6 L74 6 L75 36 Z" fill="C"/><rect x="45" y="27" width="30" height="6" fill="#000" opacity=".4"/>',
    'cloche': '<path d="M37 47 Q36 22 60 21 Q84 22 83 47 Q72 40 60 40 Q48 40 37 47Z" fill="C"/><path d="M39 40 Q60 33 81 40 L81 44 Q60 37 39 44Z" fill="#000" opacity=".35"/><circle cx="74" cy="37" r="4" fill="#F4EAD5"/>',
    'cap': '<path d="M40 38 Q41 23 60 22 Q76 22 79 32 L95 37 Q85 42 70 40 L40 40Z" fill="C"/><path d="M79 33 L95 37" stroke="#000" stroke-opacity=".35" stroke-width="2"/><circle cx="60" cy="23" r="2.5" fill="#000" opacity=".4"/>',
    'boater': '<path d="M27 37 Q60 33 93 37 Q60 42 27 37Z" fill="C"/><rect x="43" y="22" width="34" height="15" rx="2" fill="C"/><rect x="43" y="29" width="34" height="5" fill="#0B0607" opacity=".6"/>',
    'beret': '<ellipse cx="57" cy="31" rx="25" ry="10" transform="rotate(-10 57 31)" fill="C"/><circle cx="57" cy="20" r="3" fill="C"/><path d="M38 37 Q58 41 78 32" stroke="#000" stroke-opacity=".35" stroke-width="2" fill="none"/>',
    'flapper': '<path d="M41 40 Q60 30 79 40" stroke="C" stroke-width="5" fill="none"/><path d="M76 37 Q93 18 83 0 Q80 16 71 34Z" fill="C"/><circle cx="74" cy="37" r="4" fill="#F4EAD5"/>',
}

def hat(name, color):
    return HATS[name].replace('"C"', f'"{color}"')

YOU_BODY = 'M30 166 C14 163 8 146 10 124 C10 94 30 80 60 80 C90 80 110 94 110 124 C112 146 106 163 90 166'      # shoulders, upper arms, elbows
def bow(key, head): return f'<g transform="translate(0 6) rotate(11 60 78)">{head}</g>' if key in SLUMP else head

def neck_flat(color, w):
    """Neck with its two sides drawn, from the jaw to the shoulders: on a dark background the head would float without them."""
    return ('<rect x="51" y="62" width="18" height="22" fill="#0B0607"/>'
            f'<path d="M51 66 V81 M69 66 V81" fill="none" stroke="{color}" stroke-width="{w}"/>')

def fig_flat(color, hatname, x, y, size):
    """Flat silhouette (used for you, seen from behind)."""
    body = (f'<path d="{YOU_BODY}" fill="#0B0607" stroke="{color}" stroke-width="2.5" stroke-linejoin="round"/>' + neck_flat(color, 2.5))
    head = f'<ellipse cx="60" cy="50" rx="19" ry="22" fill="#0B0607" stroke="{color}" stroke-width="2.5"/>{hat(hatname, color)}'
    return (f'<svg x="{x:.0f}" y="{y:.0f}" width="{size:.0f}" height="{size:.0f}" viewBox="0 0 120 120" overflow="visible">'
            f'<ellipse cx="60" cy="122" rx="56" ry="8" fill="#000" opacity=".35"/>{body}{bow('you', head)}</svg>')

def fig_lit(rid, color, hatname, x, y, size, ext=124, key=None):
    """Lit silhouette for the seated opponents. ext: art y down to which the body runs on (the table's
    far rail). The coloured outline is ONE open path, so shoulders and sides can never step apart."""
    bust = 'C10 94 30 80 60 80 C90 80 110 94 110 124'
    body = (f'<path d="M10 124 {bust} Z" fill="url(#{rid}figlit)"/>'
            f'<rect x="10" y="123.8" width="100" height="{ext - 123.8:.2f}" fill="url(#{rid}figlow)"/>'
            f'<path d="M10 {ext:.2f} L10 124 {bust} L110 {ext:.2f}" fill="none" stroke="{color}" stroke-width="2.5"/>'
            f'<rect x="51" y="62" width="18" height="22" fill="#0E0809"/>'
            f'<path d="M23 95 Q34 86 49 84" stroke="#FFE2A8" stroke-opacity=".16" stroke-width="2" fill="none" stroke-linecap="round"/>')
    head = f'<ellipse cx="60" cy="50" rx="19" ry="22" fill="url(#{rid}facelit)" stroke="{color}" stroke-width="2.5"/>'
    return (f'<svg x="{x:.2f}" y="{y:.2f}" width="{size:.2f}" height="{size:.2f}" viewBox="0 0 120 120" overflow="visible">'
            f'{body}{bow(key, head + hat(hatname, color))}</svg>')

def place_at(cam, key):
    X, Y, Z = SEATS_BEHIND[key]
    sx, sy = cam.pt(X, Y, Z)
    size = cam.scale(X, Y, Z) * FIG_M
    return sx - size / 2, sy - size * (112 / 120), size

def chair_back(cx, y, s, rid, seat_y, w):
    top = y + s * .12
    btn = ''
    for j in range(3):
        for i in range(4 - (j % 2)):
            bx = cx - w * .27 + (i + (j % 2) * .5) * w * .18
            by = top + w * .32 + j * w * .17
            btn += f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="{max(1.2, s/70):.1f}" fill="#1E0A06"/>'
    return (f'<path d="M{cx - w/2:.0f} {seat_y:.0f} L{cx - w/2:.0f} {top + w*.3:.0f} Q{cx - w/2:.0f} {top - w*.04:.0f} {cx:.0f} {top - w*.06:.0f} Q{cx + w/2:.0f} {top - w*.04:.0f} {cx + w/2:.0f} {top + w*.3:.0f} L{cx + w/2:.0f} {seat_y:.0f}Z" fill="#2A170C"/>'
            f'<path d="M{cx - w*.42:.0f} {seat_y:.0f} L{cx - w*.42:.0f} {top + w*.3:.0f} Q{cx - w*.42:.0f} {top + w*.03:.0f} {cx:.0f} {top + w*.02:.0f} Q{cx + w*.42:.0f} {top + w*.03:.0f} {cx + w*.42:.0f} {top + w*.3:.0f} L{cx + w*.42:.0f} {seat_y:.0f}Z" fill="url(#{rid}leather)"/>'
            f'{btn}<path d="M{cx - w*.46:.0f} {top + w*.3:.0f} Q{cx - w*.46:.0f} {top - w*.01:.0f} {cx:.0f} {top - w*.02:.0f} Q{cx + w*.46:.0f} {top - w*.01:.0f} {cx + w*.46:.0f} {top + w*.3:.0f}" fill="none" stroke="#C9A15A" stroke-opacity=".7" stroke-width="{max(1, s/80):.1f}"/>')

def seated_player(cam, rid, key):
    """Chair back, lit bust and the body continuing straight down to the table's far rail."""
    color, hatname = LOOK[key]
    X, Y, Z = SEATS_BEHIND[key]
    x, y, s = place_at(cam, key)
    cx = x + s / 2
    seat_y = cam.pt(X, .47, Z)[1]
    out = chair_back(cx, y, s, rid, seat_y, s * .86)
    bot = cam.pt(X, TY + .04, TAB['b'])[1] + 1.5
    ext = (bot - y) / s * 120
    off = key in OFFLINE
    if off: out += '<g opacity=".5" stroke-dasharray="5 5">'
    out += fig_lit(rid, color, hatname, x, y, s, ext=ext, key=key)
    return out + hands(rid, key, x, y, s, ext) + '</g>' * off

def hands(rid, key, x, y, s, ext):
    if not HELD.get(key): return ''
    return (f'<svg x="{x:.2f}" y="{y - s*LIFT.get(key, 0)/120:.2f}" width="{s:.2f}" height="{s:.2f}" viewBox="0 0 120 120" overflow="visible">{holding(rid, LOOK[key][0], HELD[key], ext)}</svg>')

def holding(rid, color, n, ext):
    """Forearms resting on the rail, two hands and a fan of n cards seen from the back (120 x 120 figure box)."""
    sleeve = lambda sg: ' '.join(f'{60 + sg*x:.1f},{y:.1f}' for x, y in ((49, 131), (45, 124), (20, 120.5), (15, 131), (30, ext), (50, ext)))
    s = ''
    for sg in (-1, 1):                                                        # upper edge of the forearm in the player's colour
        s += f'<polygon points="{sleeve(sg)}" fill="#1C100D"/><path d="M{60 + sg*46} 125.5 Q{60 + sg*40} 121.5 {60 + sg*19} 120.8" fill="none" stroke="{color}" stroke-width="2.2" stroke-linecap="round"/>'
    step = 13 if n > 3 else 15; w, h = 18, 26
    for i in range(n):
        a = (i - (n - 1) / 2) * step
        s += (f'<g transform="translate(60 138) rotate({a:.1f}) translate(0 {-11 - h})"><rect x="{-w/2}" width="{w}" height="{h}" rx="2" fill="#F4EAD5" stroke="#1A0B0C" stroke-width=".7"/>'
              f'<rect x="{-w/2 + 1.7}" y="1.7" width="{w - 3.4}" height="{h - 3.4}" rx="1" fill="#6A1F2C"/><path d="M0 5 L4.6 {h/2} L0 {h - 5} L-4.6 {h/2}Z" fill="none" stroke="#D9A95C" stroke-width=".9"/></g>')
    for sg in (-1, 1):                                                        # fingers over the backs of the cards
        g = f'translate({60 + sg*14} 126) scale({sg} 1)'
        s += (f'<g transform="{g}"><path d="M8 9 Q9 -1 3 -3.6 Q-2 -6.4 -6.6 -4.6 Q-9.4 -3.4 -8 -1.2 Q-10.6 .6 -8.8 2.6 Q-10.4 4.6 -8 6.2 Q-8.4 9 -5 9.4 L4 11Z" fill="{SKIN}" stroke="{color}" stroke-width="1.6" stroke-linejoin="round"/>'
              f'<path d="M-7.6 -1.2 L-1.4 -.8 M-8.2 2.6 L-1.8 2.8 M-7.6 6.2 L-2 6.2" stroke="#120807" stroke-width="1" stroke-linecap="round"/></g>')
    return s

# ---------------------------------------------------------------- standing people (100 x 200 box, feet at y=200)
# Rim light lies ON the edge of the head: these are pieces of the head outlines themselves.
HEAD_RIM = {
    'suit': 'M59.25 12.75 C60.75 16 61 20 60 24 C59 28 57.25 30.75 54.6 32.4',        # hat covers the top
    'flapper': 'M59 13.25 C60.25 16.25 60.5 20 60 24 C59 27.5 57.5 30.25 55.25 32',
    'bare': 'M53 4 C61 6 63 14 62 22 C61 26 59.25 28.75 56.6 30.4',
    'doorman': 'M38.34 28.6 C33.75 26 32.25 20 33 14',                                # lit from his other side
}

def limb(pts, ws):
    """Tapered limb through pts (screen) with widths ws: list of svg shape bodies (fill added by the caller)."""
    out = []
    for (p, q, w0, w1) in zip(pts, pts[1:], ws, ws[1:]):
        L = math.hypot(q[0] - p[0], q[1] - p[1]) or 1
        nx, ny = -(q[1] - p[1]) / L, (q[0] - p[0]) / L
        out.append(f'<polygon points="{p[0]+nx*w0/2:.2f},{p[1]+ny*w0/2:.2f} {q[0]+nx*w1/2:.2f},{q[1]+ny*w1/2:.2f} {q[0]-nx*w1/2:.2f},{q[1]-ny*w1/2:.2f} {p[0]-nx*w0/2:.2f},{p[1]-ny*w0/2:.2f}"')
    for p, w in zip(pts[:-1], ws):
        out.append(f'<circle cx="{p[0]:.2f}" cy="{p[1]:.2f}" r="{w/2:.2f}"')
    return out

def arm(pts, ws, fill, lit=None, rim=RIM, rim_op=.6, outline='#050203', seam=False, fore=False):
    """Jointed arm: tapered pieces with one dark edge, no ring at the shoulder.
    lit: +1/-1 puts the rim on the outer edge to the right/left of the upper arm.
    fore=True lets that rim run on along the forearm.
    seam=True keeps the edge around the shoulder (a shirt sleeve coming out of a waistcoat)."""
    parts = limb(pts, ws)
    s = ''.join(q + f' fill="{outline}" stroke="{outline}" stroke-width="1.5" stroke-linejoin="round"/>' for q in parts)
    s += ''.join(q + f' fill="{fill}"/>' for q in parts)
    if not seam:
        s += f'<circle cx="{pts[0][0]}" cy="{pts[0][1]}" r="{ws[0]/2 + .8:.2f}" fill="{fill}"/>'
    if lit:
        d = ''
        for k in range(2 if fore else 1):
            (ax, ay), (bx, by) = pts[k], pts[k + 1]
            L = math.hypot(bx - ax, by - ay); nx, ny = -(by - ay) / L, (bx - ax) / L
            if nx * lit < 0:
                nx, ny = -nx, -ny
            d += f'{"L" if d else "M"}{ax + nx*ws[k]*.45:.2f} {ay + ny*ws[k]*.45:.2f} L{bx + nx*ws[k+1]*.45:.2f} {by + ny*ws[k+1]*.45:.2f} '
        s += (f'<path d="{d}" stroke="{rim}" stroke-linejoin="round" '
              f'stroke-width="1.5" stroke-opacity="{rim_op}" fill="none" stroke-linecap="round"/>')
    return s

def _neck(x, y, w, h, fill):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>'

SKIN = '#3E2A22'

def fist(x, y, ang, k=1.0, flip=1):
    """Closed hand; (x, y) is the wrist, the fingers point along `ang` (degrees, 0 = screen right)."""
    return (f'<g transform="translate({x} {y}) rotate({ang}) scale({k} {k * flip})">'
            f'<path d="M0 -3.4 L5.4 -4 Q10.9 -4.4 10.8 -2.4 Q12 -1 10.6 .2 Q11.2 1.8 9.4 2.6 Q9 4.2 6 4 L0 3.2Z" fill="{SKIN}" stroke="#0A0504" stroke-width=".7"/>'
            f'<path d="M5.8 -2 L10.4 -2 M5.8 .2 L10.4 .2 M5.8 2.2 L9.2 2.4" stroke="#0A0504" stroke-width=".6"/></g>')

def cuff(p, q, w, col='#CFC6B4', sw=2.0):
    """Band across the end of the forearm p -> q (q = wrist)."""
    L = math.hypot(q[0] - p[0], q[1] - p[1]); dx, dy = (q[0] - p[0]) / L, (q[1] - p[1]) / L
    return f'<line x1="{q[0] - dy*w/2:.2f}" y1="{q[1] + dx*w/2:.2f}" x2="{q[0] + dy*w/2:.2f}" y2="{q[1] - dx*w/2:.2f}" stroke="{col}" stroke-width="{sw}"/>'

def turn(body, px, py, cls):
    """body can rotate about (px, py); the page's CSS animates the class."""
    return f'<g transform="translate({px:.2f} {py:.2f})"><g class="{cls}"><g transform="translate({-px:.2f} {-py:.2f})">{body}</g></g></g>'

def playing(pts, ws, fill, hand, cls, lit=None, rim=RIM, rim_op=.6, seam=False):
    """An arm with its hand. Forearm and hand turn about the elbow; outlines go under both fills, so the elbow shows no seam."""
    edge = lambda ps: ''.join(q + ' fill="#050203" stroke="#050203" stroke-width="1.5" stroke-linejoin="round"/>' for q in ps)
    full = lambda ps: ''.join(q + f' fill="{fill}"/>' for q in ps)
    up, fore = limb(pts[:2], ws[:2]), limb(pts[1:], ws[1:])
    e = pts[1]
    s = edge(up) + turn(edge(fore), *e, cls) + full(up) + ('' if seam else f'<circle cx="{pts[0][0]}" cy="{pts[0][1]}" r="{ws[0]/2 + .8:.2f}" fill="{fill}"/>')
    s += turn(full(fore) + hand, *e, cls)
    if lit:
        (ax, ay), (bx, by) = pts[0], pts[1]
        L = math.hypot(bx - ax, by - ay); nx, ny = -(by - ay) / L, (bx - ax) / L
        if nx * lit < 0: nx, ny = -nx, -ny
        s += f'<path d="M{ax + nx*ws[0]*.45:.2f} {ay + ny*ws[0]*.45:.2f} L{bx + nx*ws[1]*.45:.2f} {by + ny*ws[1]*.45:.2f}" stroke="{rim}" stroke-width="1.5" stroke-opacity="{rim_op}" fill="none" stroke-linecap="round"/>'
    return s

def lay(cls, svg, box=None, origin=None):
    """Mark a part that motion.py puts on a layer of its own. cls: its css classes, box: x0, y0, x1, y1 on the canvas,
    origin: the point the whole layer turns about. Parts must not contain other parts. Still pictures drop the marks (unlay)."""
    nums = lambda v: ','.join(f'{q:.1f}' for q in v) if v else ''
    return f'<!--lay {cls}|{nums(box)}|{nums(origin)}-->{svg}<!--/lay-->'

def unlay(s):
    return re.sub(r'<!--/?(?:lay|win)[^>]*-->', '', s)

def pieces(s):
    """[(cls or None, svg, box, origin)] in drawing order; cls None = everything between the marked parts."""
    out, at = [], 0
    for m in re.finditer(r'<!--lay ([^|]*)\|([^|]*)\|([^-]*(?:-[\d.][^-]*)*)-->(.*?)<!--/lay-->', s, re.S):
        assert '<!--lay' not in m[4], 'a part inside a part: ' + m[1]
        if s[at:m.start()].strip(): out.append((None, s[at:m.start()], None, None))
        f = lambda t: tuple(map(float, t.split(','))) if t else None
        out.append((m[1], m[4], f(m[2]), f(m[3]))); at = m.end()
    if s[at:].strip(): out.append((None, s[at:], None, None))
    return out

def scaled(s, a, b, k):
    """Everything in s moved so that point a lands on b, k times as large; marked parts stay marked."""
    t = f'<g transform="translate({b[0]:.1f} {b[1]:.1f}) scale({k}) translate({-a[0]:.1f} {-a[1]:.1f})">'
    p = lambda v: v and tuple(b[i % 2] + (q - a[i % 2]) * k for i, q in enumerate(v))
    return ''.join(lay(c, t + q + '</g>', p(box), p(o)) if c is not None else t + q + '</g>' for c, q, box, o in pieces(s))

def hung(cam, svg, x, y, z, i):
    """A lamp on its cord, swinging from a point above the picture."""
    X, Y = cam.pt(x, y, z)
    return lay(f'lamp l{i}', svg, (X - 160, 0, X + 160, Y + 200), (X, Y))

def table_lights(cam, x):
    """Marks for what only the moving rooms have over the table: the felt glowing along, and smoke from the cigarette on the far rail."""
    tx, ty = cam.pt(0, TY, 0); sx, sy = cam.pt(x + .07, TY + .036 + .022, TAB['b'] - .095)
    return lay('felt', '', (tx - 330, ty - 150, tx + 330, ty + 150)) + lay('smoke', '', (sx - 1, sy - 1, sx + 1, sy + 1), (sx, sy))

def head_on(neck, chin, F, body, cls):
    """Neck first, in the shade of the chin; then the head, which can nod about the jaw."""
    x, y, w, h = neck
    return _neck(x, y, w, h, F) + f'<rect x="{x}" y="{chin - 5}" width="{w}" height="7.5" fill="#050203" opacity=".45"/>' + turn(body, x + w / 2, chin - 2, 'nod ' + cls)

def shoe(cx, turn, k=1.0):
    """Polished shoe seen from the front and a little above; turn = toes out (- left, + right)."""
    t = turn
    return (f'<g transform="translate({cx} 0) scale({k} 1)"><path d="M-4.6 190.5 C-5.8 194 {-6 + t:.1f} 197.6 {-4.6 + t:.1f} 199.8 Q{t:.1f} 202.6 {4.6 + t:.1f} 199.8 C{6 + t:.1f} 197.6 5.8 194 4.6 190.5Z" fill="#1C1210" stroke="#050203" stroke-width=".8"/>'
            f'<path d="M{-3.2 + t:.1f} 197.4 Q{t:.1f} 195.2 {3.2 + t:.1f} 197.4" stroke="#8A6A50" stroke-opacity=".7" stroke-width=".9" fill="none"/>'
            f'<path d="M-5.2 191.4 Q0 193.6 5.2 191.4" stroke="#050203" stroke-width="1.2" fill="none"/></g>')

def pump(cx, turn):
    """Lady's T-strap shoe from the front, with the foot in it."""
    t = turn
    return (f'<path d="M{cx - 2.6} 188 Q{cx - 4 + t:.1f} 193 {cx - 3.6 + t:.1f} 197.6 Q{cx + t:.1f} 202 {cx + 3.6 + t:.1f} 197.6 Q{cx + 4 + t:.1f} 193 {cx + 2.6} 188Z" fill="{SKIN}"/>'
            f'<path d="M{cx - 3.7 + t:.1f} 194.6 Q{cx + t:.1f} 197.4 {cx + 3.7 + t:.1f} 194.6 L{cx + 3.6 + t:.1f} 197.6 Q{cx + t:.1f} 202 {cx - 3.6 + t:.1f} 197.6Z" fill="#8A6A30"/>'
            f'<path d="M{cx - 2.9 + t*.4:.1f} 190 L{cx + 2.9 + t*.4:.1f} 190 M{cx + t*.4:.1f} 190 L{cx + t:.1f} 196" stroke="#8A6A30" stroke-width="1"/>')

def person_art(kind, rid, rim=RIM, extra='', arms=True):
    """Full standing figures in the house style: lit gradient fill, neck, two jointed arms with hands,
    legs with shoes, rim light on one side. Light comes from screen right (the doorman: from the left).
    kinds: 'suit' (fedora, drink in one hand, the other in his pocket), 'flapper' (headband, coupe, hand on
    hip), 'doorman' (big, arms folded, flat cap), 'waiter' (tray on one hand, napkin over that arm).
    arms=False drops arms, hands and glass, for seated figures whose arms are drawn separately."""
    F = f'url(#{rid}musink)'
    DK, LT = '#2A1C18', '#30211C'                                              # sleeves away from / towards the light
    head = head_on((42, 27, 11, 17), 34.5, F, f'<path d="M44 34 C36 34 33 26 34 18 C35 8 44 4 51 6 C59 8 62 16 60 24 C58 32 53 35 44 34Z" fill="{F}"/>'
                   f'<path d="M32 12 Q47 6 64 12 Q48 16 32 12Z" fill="#0D0809"/><path d="M38 12 L40 0 Q47 -3 51 0 Q55 -3 59 0 L61 12Z" fill="#0D0809"/><path d="M39 8 L61 8" stroke="#5A3A2A" stroke-width="2"/><path d="{HEAD_RIM['suit']}" stroke="{rim}" stroke-width="1.6" fill="none" opacity=".75"/>', 'h-suit')
    if kind == 'suit':
        a_ = ''
        if arms:
            a_ = (arm([(33.5, 51.5), (24.5, 79), (31, 97)], [12.5, 10.5, 9], DK)                       # hand in his pocket
                  + f'<path d="M27.6 98.4 L35 95.8 L38.6 101.4 L30 105Z" fill="{SKIN}" stroke="#0A0504" stroke-width=".7"/>' + cuff((24.5, 79), (31, 97), 8.8)
                  + f'<path d="M27.4 105.4 L41 100 L43 112 L29 112Z" fill="#160C0D"/><path d="M27.4 105.2 L41 99.8" stroke="#6A5044" stroke-width="1.1"/>'
                  + playing([(62.5, 51.5), (72.5, 80), (60, 74.5)], [12.5, 10.5, 8.5], LT, p3.glass_highball(52.5, 81, 125, '#B8782A') + cuff((72.5, 80), (60.4, 74.7), 8.4) + fist(59.6, 74.4, 186, .92, -1), 'sip s-suit', lit=1, rim=rim))
        return (f'<ellipse cx="50" cy="199" rx="28" ry="4" fill="#000" opacity=".6"/>{head}'
                f'{shoe(40, -1.2)}{shoe(55, 1.2)}'
                f'<path d="M30 46 Q48 36 64 46 L68 112 L62 118 L60 193 L50 193 L48 128 L45 193 L35 193 L32 118 L27 112Z" fill="{F}"/>'
                f'<path d="M42 46 L48 64 L54 46Z" fill="#D8CFC0" opacity=".7"/><path d="M46 48 L48 58 L50 48Z" fill="#5A1A20"/>'
                f'<path d="{"M65.8 74" if arms else "M64 46"} L68 112" stroke="{rim}" stroke-width="1.6" fill="none" opacity=".75"/>{a_}{extra}')
    if kind == 'flapper':
        h2 = head_on((45, 28, 8, 15), 35, F, f'<path d="M46 34 C38 34 36 26 37 18 C38 9 46 5 52 7 C59 9 61 16 60 24 C58 31 54 35 46 34Z" fill="{F}"/>'
                     f'<path d="M37 16 Q48 8 60 16" stroke="#C9A15A" stroke-width="2.5" fill="none"/><path d="M58 14 Q66 2 62 -8 Q60 4 54 12Z" fill="#E8E1D0" opacity=".8"/><path d="{HEAD_RIM['flapper']}" stroke="{rim}" stroke-width="1.6" fill="none" opacity=".75"/>', 'h-flap')
        hem = lambda t: (28 * (1 - t) ** 2 + 100 * t * (1 - t) + 70 * t * t, 150 + 12 * t * (1 - t))   # the skirt's lower edge
        fr = ''.join(f'<path d="M{hem(i/20)[0]:.1f} {hem(i/20)[1]:.1f} l{(i - 10)*.09:.1f} {9.5 + (i % 2)*1.5}" stroke="#C9A15A" stroke-opacity=".6" stroke-width=".9"/>' for i in range(21))
        a_ = ''
        if arms:
            a_ = (arm([(38, 50), (25.5, 70), (34.5, 90)], [7.6, 6.4, 5], '#33221C')                     # hand on her hip
                  + cuff((25.5, 70), (33.6, 88), 5.4, '#C9A15A', 1.2) + fist(34.2, 89.4, 28, .74)
                  + playing([(58.5, 50), (66.5, 74), (76, 65)], [7.6, 6.4, 4.8], SKIN, p3.glass_coupe(80.4, 69.4, 125, '#C88A3A') + cuff((66.5, 74), (75, 66), 5.2, '#C9A15A', 1.2) + fist(75.6, 65.2, -20, .72, -1), 'sip', lit=1, rim=rim))
        return (f'<ellipse cx="50" cy="199" rx="24" ry="4" fill="#000" opacity=".6"/>{h2}'
                f'<path d="M40.4 150 Q39.6 168 42.4 190 L47.6 190 Q49.4 168 48.4 150Z M52 150 Q51.2 168 53.4 190 L58.6 190 Q61.2 168 60.2 150Z" fill="#2A1C18"/>{pump(45, -.8)}{pump(56, .8)}'
                f'<path d="M36 44 Q48 38 60 44 L62 100 L70 150 Q50 156 28 150 L36 100Z" fill="{F}"/>{fr}'
                f'<path d="M28 150 Q50 156 70 150" stroke="#C9A15A" stroke-opacity=".75" stroke-width="1.4" fill="none"/>'
                f'<path d="M35.8 104 Q49 109 62.6 104" stroke="#C9A15A" stroke-opacity=".45" stroke-width="1.6" fill="none"/>'
                f'<path d="M60.4 {"54" if arms else "44"} L62 100 {"L69.4 146" if arms else ""}" stroke="{rim}" stroke-width="1.6" fill="none" opacity=".75"/>{a_}{extra}')
    if kind == 'doorman':
        # rim light on his LEFT (the side his light comes from); arms folded across the chest
        return (f'<ellipse cx="50" cy="199" rx="34" ry="5" fill="#000" opacity=".6"/>{shoe(34, -1.4, 1.45)}{shoe(64, 1.4, 1.45)}'
                + head_on((41, 24, 14, 18), 31, F, f'<path d="M44 30 C35 30 32 22 33 14 C34 4 44 0 51 2 C60 4 63 12 61 20 C59 28 54 31 44 30Z" fill="{F}"/><path d="M30 8 Q31 -4 48 -5 Q62 -5 66 4 L80 8 Q70 13 56 11 L30 11Z" fill="#1A1210"/><path d="M66 5 L80 8" stroke="#000" stroke-opacity=".4" stroke-width="1.5"/><path d="{HEAD_RIM['doorman']}" stroke="{rim}" stroke-width="1.6" fill="none" opacity=".75"/>', 'h-door') +
                f'<path d="M20 44 Q48 32 78 44 L82 120 L76 124 L72 193 L56 193 L52 130 L46 130 L42 193 L26 193 L22 124 L16 120Z" fill="{F}"/>'
                f'<path d="M42 44 L48 58 L54 44Z" fill="#D8CFC0" opacity=".55"/>'
                # folded arms: his right arm goes under, the left one crosses over it and holds the upper arm; they rise and fall with his breath
                + turn(arm([(25, 51), (17.5, 82), (66, 76.5)], [13, 11.5, 9], DK, lit=-1, rim=rim)
                + arm([(74, 51), (82, 80), (36, 72)], [13, 11.5, 9], LT)
                + f'<path d="M66 71.5 L40 67.8" stroke="{rim}" stroke-width="1.3" stroke-opacity=".5" fill="none" stroke-linecap="round"/>'
                f'<path d="M36.5 67.3 L34.3 76.3" stroke="#CFC6B4" stroke-width="2.2"/>'
                f'<path d="M34.5 67.4 Q29 65.4 24.5 66.2 Q21 67 21.2 69 Q19.8 70 20.6 71.8 Q20 73.4 21.6 74.4 Q22.4 76.6 26 76.4 Q30 76.8 32.6 76Z" fill="#4A3228" stroke="#0A0504" stroke-width=".7"/>'
                f'<path d="M21.6 69.2 L28 69.6 M21 71.9 L28 72 M22 74.5 L28 74.2" stroke="#0A0504" stroke-width=".7" fill="none"/>', 49, 100, 'breath') +
                f'<path d="M18.2 92 L16.6 118" stroke="{rim}" stroke-width="1.6" fill="none" opacity=".75"/>{extra}')
    if kind == 'waiter':
        h3 = head_on((44, 25, 10, 18), 33, F, f'<path d="M46 32 C38 32 35 24 36 16 C37 6 46 2 53 4 C61 6 63 14 62 22 C60 30 55 33 46 32Z" fill="{F}"/><path d="{HEAD_RIM['bare']}" stroke="{rim}" stroke-width="1.6" fill="none" opacity=".6"/>', 'h-wait')
        ty = 60.5                                                              # tray height
        return (f'<ellipse cx="50" cy="199" rx="30" ry="4" fill="#000" opacity=".6"/>{h3}{shoe(39, -1.2)}{shoe(53, 1.2)}'
                f'<path d="M30 44 Q48 34 64 44 L66 112 L60 118 L58 193 L48 193 L47 124 L44 193 L34 193 L32 116 L28 110Z" fill="{F}"/>'
                f'<path d="M40 44 L48 70 L56 44Z" fill="#E8E1D0" opacity=".85"/><path d="M42 45.6 L48 48.4 L54 45.6 L54 51.4 L48 48.8 L42 51.4Z" fill="#0B0607"/>'
                # tray arm: elbow at his side, open hand under the tray, napkin over the forearm
                + turn(arm([(33.5, 50.5), (21.5, 80), (6.5, 68.5)], [12.5, 10.5, 8.5], DK) + cuff((21.5, 80), (7, 69), 8.4)
                + f'<path d="M11.2 64.6 L18.4 70.2 L19.6 93.4 Q17.2 95.6 15 93.8 Q12.8 95.4 10.6 93.2Z" fill="#D8D0BE"/><path d="M14.4 68.4 L14.8 93 M17 70.4 L17.6 92" stroke="#8A8272" stroke-width=".7"/>'
                f'<path d="M7.4 72.4 Q1.6 71.6 -.6 67.4 L-5.4 {ty + 2.4} L12 {ty + 2.4} Q11.4 66 9.6 68.4Z" fill="{SKIN}" stroke="#0A0504" stroke-width=".7"/>'
                f'<path d="M-1.6 {ty + 3} L.8 67.2 M2.4 {ty + 3} L3.4 67 M6.4 {ty + 3} L6 67" stroke="#0A0504" stroke-width=".6"/>'
                f'<ellipse cx="4" cy="{ty + 1}" rx="21" ry="6" fill="#8A8A86"/><ellipse cx="4" cy="{ty}" rx="19" ry="5" fill="#D8D8D0"/>'
                f'{p3.glass_coupe(-4, ty, 110, "#C88A3A")}{p3.glass_martini(5.5, ty, 105)}{p3.glass_coupe(15, ty, 110, "#9E2A2B", "#F4EAD5")}', 33.5, 50.5, 'tray')
                # the other arm hangs at his side
                + arm([(61.8, 50.5), (69.5, 79), (67.6, 103)], [12.5, 10.5, 8.5], LT, lit=1, rim=rim, fore=True)
                + f'<path d="M64 104.4 L71.2 104.8 Q72.6 109.6 71.4 114.2 Q70.4 117.2 68 117 Q64.8 116.6 64.4 112.6 Q62.2 111.6 62.6 108Z" fill="{SKIN}" stroke="#0A0504" stroke-width=".7"/>'
                f'<path d="M66.8 111.6 L66.9 116.4 M69.2 111.6 L69.2 116.4" stroke="#0A0504" stroke-width=".6"/>' + cuff((69.5, 79), (67.5, 104), 8.6)
                + extra)
    raise ValueError(kind)

def standing(cam, rid, x, z, kind, height=1.8, y0=0.0, rim=RIM, extra='', mirror=False, arms=True, live=None):
    """mirror=True flips the figure so its rim light (and held drink) face the other way."""
    sx, sy = cam.pt(x, y0, z)
    hpx = cam.scale(x, y0, z) * height
    w = hpx * .5
    art = person_art(kind, rid, rim, extra, arms)
    if mirror:
        art = f'<g transform="translate(100 0) scale(-1 1)">{art}</g>'
    s = f'<svg x="{sx - w/2:.1f}" y="{sy - hpx:.1f}" width="{w:.1f}" height="{hpx:.1f}" viewBox="0 0 100 200" overflow="visible">{art}</svg>'
    return s if live is None else lay(live, s, (sx - w*.8, sy - hpx*1.08, sx + w*.8, sy + hpx*.04), (sx, sy))      # live: css classes of the layer it moves on

def barman_art(rid, ty, rim='#FFB070'):
    """Barman behind a counter whose top is at art y = ty: (body, arms). Light comes from his left (screen right)."""
    F = f'url(#{rid}musink)'
    body = (head_on((44, 25, 10, 18), 33, F, f'<path d="M46 32 C38 32 35 24 36 16 C37 6 46 2 53 4 C61 6 63 14 62 22 C60 30 55 33 46 32Z" fill="{F}"/>'
            f'<path d="M36.3 14.5 C37 6 46 2 53 4 C58.2 5.3 60.6 9.2 61.2 13.6 Q50 7.6 36.3 14.5Z" fill="#0B0607"/>'
            f'<path d="{HEAD_RIM['bare']}" stroke="{rim}" stroke-opacity=".6" stroke-width="1.7" fill="none"/>', 'h-bar') +
            f'<path d="M28 44 Q48 34 68 44 L70 120 L66 198 L30 198 L26 120Z" fill="{F}"/>'
            # waistcoat: shirt front in the V, lapels, buttons; long apron from the waist
            f'<path d="M39.5 42 L48 69 L56.5 42 Q48 39 39.5 42Z" fill="#CFC6B4" opacity=".85"/>'
            f'<path d="M39.5 42 L48 69 L56.5 42" fill="none" stroke="#6A4A40" stroke-opacity=".8" stroke-width="1.3"/><path d="M48 69 L48 101" stroke="#050203" stroke-width="1"/>'
            + ''.join(f'<circle cx="50.4" cy="{by}" r="1.1" fill="#B08A48"/>' for by in (74, 82, 90, 98)) +
            f'<path d="M27.6 103 Q48 107 69 103 L67.6 198 L29.6 198Z" fill="#5A5248"/><path d="M27.6 103 Q48 107 69 103" stroke="#8A8070" stroke-width="1.4" fill="none"/>'
            f'<path d="M42 47 L48 50 L54 47 L54 53 L48 50 L42 53Z" fill="#0B0607"/>')
    sleeve, skin = '#4E443B', '#3E2A22'                                       # white shirt sleeves in the half-dark
    y = ty
    left = (arm([(29.5, 52), (19, y - 7), (36.5, y - 9)], [10, 9, 7.5], '#40372F', seam=True)
            # the glass he polishes
            + f'<path d="M42.5 {y - 3:.1f} L41.5 {y - 25:.1f} A6.25 2.4 0 0 1 54 {y - 25:.1f} L53 {y - 3:.1f} A5.25 2 0 0 1 42.5 {y - 3:.1f}Z" fill="#CFE3E0" opacity=".38"/>'
            f'<ellipse cx="47.75" cy="{y - 25:.1f}" rx="6.1" ry="2.4" fill="none" stroke="#fff" stroke-opacity=".6" stroke-width=".9"/><path d="M44 {y - 22:.1f} L44.6 {y - 6:.1f}" stroke="#fff" stroke-opacity=".45" stroke-width="1"/>'
            f'<path d="M37 {y - 12.8:.1f} L37 {y - 5.4:.1f}" stroke="#E8E1D0" stroke-opacity=".75" stroke-width="1.8"/>'
            f'<path d="M37.6 {y - 12.4:.1f} L43 {y - 13:.1f} Q48.5 {y - 13.4:.1f} 48.4 {y - 11.4:.1f} Q49.6 {y - 10:.1f} 48.2 {y - 8.8:.1f} Q48.8 {y - 7.2:.1f} 47 {y - 6.4:.1f} Q46.6 {y - 4.8:.1f} 43.6 {y - 5:.1f} L37.6 {y - 5.8:.1f}Z" fill="{skin}" stroke="#0A0504" stroke-width=".7"/>'
            f'<path d="M43.4 {y - 11:.1f} L48 {y - 11:.1f} M43.4 {y - 8.8:.1f} L48 {y - 8.8:.1f} M43.4 {y - 6.8:.1f} L46.8 {y - 6.6:.1f}" stroke="#0A0504" stroke-width=".6"/>')
    hand = (f'<path d="M50 {y - 17:.1f} Q56 {y - 19:.1f} 60 {y - 14:.1f} Q62 {y - 7:.1f} 58.5 {y - .5:.1f} L55 {y - 3:.1f} L52 {y + .5:.1f} L49.5 {y - 5:.1f}Z" fill="#CFC6B4" stroke="#7A7264" stroke-width=".6"/>'                       # cloth in his other hand
            f'<path d="M60.4 {y - 13.2:.1f} L60.4 {y - 5.8:.1f}" stroke="#E8E1D0" stroke-opacity=".75" stroke-width="1.8"/>'
            f'<path d="M59.8 {y - 12.8:.1f} L55.4 {y - 13.6:.1f} Q51.6 {y - 13.4:.1f} 52 {y - 11.6:.1f} Q50.6 {y - 10.2:.1f} 52 {y - 9:.1f} Q51.4 {y - 7.6:.1f} 53.4 {y - 7:.1f} L59.8 {y - 6.4:.1f}Z" fill="{skin}" stroke="#0A0504" stroke-width=".7"/>'
            f'<path d="M52.4 {y - 11.4:.1f} L56.6 {y - 11.2:.1f} M52.2 {y - 9.1:.1f} L56.6 {y - 9:.1f}" stroke="#0A0504" stroke-width=".6"/>')
    arms = (left + playing([(67, 52), (78, y - 7), (60, y - 9.5)], [10, 9, 7.5], sleeve, hand, 'polish', lit=1, rim=rim, seam=True)
            + f'<path d="M20.2 {y - 20.6:.1f} L29 {y - 17.8:.1f} M77 {y - 20.6:.1f} L68.2 {y - 17.8:.1f}" stroke="#16100E" stroke-width="2"/>')   # sleeve garters
    return body, arms

def bar_gap(cam, rid, xwall, xback, top, z0, z1):
    """Dark gap behind a counter (between wall and the counter's back edge); fades out towards its far end."""
    pts = [cam.pt(xback, top, z0), cam.pt(xback, top, z1), cam.pt(xwall, top, z1), cam.pt(xwall, top, z0)]
    ya, yb = pts[1][1], cam.pt(xback, top, z1 - 1.1)[1]
    return (f'<defs><linearGradient id="{rid}gap" gradientUnits="userSpaceOnUse" x1="0" y1="{ya:.1f}" x2="0" y2="{yb:.1f}"><stop offset="0" stop-color="#070403" stop-opacity="0"/>'
            f'<stop offset="1" stop-color="#070403" stop-opacity=".78"/></linearGradient></defs>' + poly(pts, f'url(#{rid}gap)'))

def barman(cam, rid, x, z, counter_h, rim='#FFB070'):
    """Barman standing behind a counter: body svg (draw before the counter) and arms svg (after it)."""
    fx, fy = cam.pt(x, 0, z)
    hpx = cam.scale(x, 0, z) * 1.82
    wb = hpx * .5
    body, arms = barman_art(rid, 200 - counter_h / 1.82 * 200, rim)
    box = f'x="{fx - wb/2:.1f}" y="{fy - hpx:.1f}" width="{wb:.1f}" height="{hpx:.1f}" viewBox="0 0 100 200" overflow="visible"'
    b4 = (fx - wb*.6, fy - hpx*1.03, fx + wb*.6, fy + 4)
    return lay('band', f'<svg {box}>{body}</svg>', b4), lay('band', f'<svg {box}>{arms}</svg>', b4)

# ---------------------------------------------------------------- light + shadow
def cast(cam, rid, x, z, h, w, light, op, y0=0.0, maxlen=2.2, zmax=None, blur='blur2'):
    """Soft shadow of an object (width w, top at height h) on the plane y=y0, from a point light."""
    lx, ly, lz = light
    if ly <= h + .05:
        return ''
    t = (ly - y0) / (ly - h)
    tx, tz = lx + t * (x - lx), lz + t * (z - lz)
    dx, dz = tx - x, tz - z
    L = math.hypot(dx, dz)
    if L < 1e-3:
        return ''
    if L > maxlen:
        tx, tz = x + dx / L * maxlen, z + dz / L * maxlen
    if zmax is not None and tz > zmax:
        k = (zmax - z) / (tz - z) if tz != z else 1
        tx, tz = x + (tx - x) * k, zmax
    nx, nz = -(tz - z), (tx - x)
    n = math.hypot(nx, nz) or 1
    nx, nz = nx / n, nz / n
    pts = [cam.pt(x + nx * w / 2, y0 + .002, z + nz * w / 2), cam.pt(x - nx * w / 2, y0 + .002, z - nz * w / 2),
           cam.pt(tx - nx * w * .75, y0 + .002, tz - nz * w * .75), cam.pt(tx + nx * w * .75, y0 + .002, tz + nz * w * .75)]
    return f'<polygon points="{P(pts)}" fill="url(#{rid}shadowfade)" opacity="{op}" filter="url(#{rid}{blur})"/>'

def blob(cam, rid, x, z, r, op, y=0.0, blur='blur2'):
    return poly(circle_floor(cam, x, z, r, y=y + .003, n=36), '#000', f'opacity="{op}" filter="url(#{rid}{blur})"')

def pedestal(cam, rid):
    top = cam.pt(0, TY - .1, 0)
    bot = cam.pt(0, .06, 0)
    sc = cam.scale(0, .4, 0)
    w = sc * .14
    s = poly(oval(cam, .5, .36, .0, n=48), '#120A06')
    s += poly(oval(cam, .42, .3, .07, n=48), '#2A170C')
    s += f'<polygon points="{P(oval(cam, .44, .32, .072, n=48))}" fill="none" stroke="#C9A15A" stroke-opacity=".55" stroke-width="1.2"/>'
    s += (f'<path d="M{bot[0]-w*1.1:.1f} {bot[1]:.1f} Q{bot[0]-w*.45:.1f} {bot[1]-sc*.1:.1f} {bot[0]-w*.45:.1f} {(bot[1]+top[1])/2:.1f} L{top[0]-w*.6:.1f} {top[1]:.1f} L{top[0]+w*.6:.1f} {top[1]:.1f} '
          f'L{bot[0]+w*.45:.1f} {(bot[1]+top[1])/2:.1f} Q{bot[0]+w*.45:.1f} {bot[1]-sc*.1:.1f} {bot[0]+w*1.1:.1f} {bot[1]:.1f}Z" fill="url(#{rid}pedwood)"/>')
    s += f'<rect x="{bot[0]-w*2:.1f}" y="{top[1]:.1f}" width="{w*4:.1f}" height="{bot[1]-top[1]:.1f}" fill="url(#{rid}underfade)"/>'
    return s

# ---------------------------------------------------------------- table props
def chip_stack(cam, x, y, z, n, col):
    s = ''
    for i in range(n):
        y0 = y + i * .008
        s += p3.cylinder(cam, x, z, .03, y0, y0 + .007, mix(col, '#000000', .35), col, n=16)
        arc = [cam.pt(x + .03 * math.cos(math.pi + math.pi * k / 12), y0 + .0035, z + .03 * math.sin(math.pi + math.pi * k / 12)) for k in range(13)]
        s += f'<polyline points="{P(arc)}" fill="none" stroke="#F4EAD5" stroke-width="{max(.8, cam.scale(x, y, z)*.004):.1f}" stroke-dasharray="1.6 1.6" opacity=".85"/>'
    s += f'<polygon points="{P(p3.proj(cam, p3.ring(cam, x, z, .018, 0, 16), y + n * .008 + .0005))}" fill="none" stroke="#F4EAD5" stroke-opacity=".6" stroke-width=".8"/>'
    return s

def ashtray(cam, rid, x, y, z):
    s = p3.cylinder(cam, x, z, .05, y, y + .015, '#2A2A2E', '#4A4A50', n=24)
    s += poly(p3.proj(cam, p3.ring(cam, x, z, .032, 0, 24), y + .016), '#141416')
    a = cam.pt(x - .01, y + .02, z); b_ = cam.pt(x + .07, y + .022, z - .01)
    s += f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b_[0]:.1f}" y2="{b_[1]:.1f}" stroke="#EFE3CC" stroke-width="{max(1.2, cam.scale(x, y, z)*.008):.1f}"/>'
    s += f'<circle cx="{b_[0]:.1f}" cy="{b_[1]:.1f}" r="{max(1, cam.scale(x, y, z)*.004):.1f}" fill="#FF7A3A"/>'
    return s

def rail_z(x, inset=.085):
    """z of the middle of the far rail at x, following the rounded table corners."""
    a, b, r = TAB['a'], TAB['b'], TAB['r']
    dx = abs(x) - (a - r)
    return b - inset if dx <= 0 else (b - r) + math.sqrt(max(0, (r - inset) ** 2 - dx * dx))

def rail_props(cam, rid):
    b = TAB['b']
    y = TY + .036
    zb = b - .17 * .5
    s = ''
    for key, x, glass, extra in [('left', -1.3, 'coupe', 'chips'), ('far', 0.0, 'martini', 'ash'), ('right', 1.3, 'high', 'chips')]:
        if key not in SEATED: continue
        s += p3.place_glass(cam, glass, x + .38, y, rail_z(x + .38))
        if extra == 'chips':
            s += chip_stack(cam, x - .4, y, rail_z(x - .4) + .01, 3, '#E8DCC4') + chip_stack(cam, x - .46, y, rail_z(x - .46), 4, '#9E2A2B')
        else:
            s += ashtray(cam, rid, x - .44, y, zb)
    zn = -zb
    s += p3.place_glass(cam, 'high', 1.25, y, zn)
    s += chip_stack(cam, -.6, y, zn, 5, '#1E1A1C') + chip_stack(cam, -.54, y, zn + .012, 3, '#9E2A2B')
    return s

# ---------------------------------------------------------------- you
def you_box(cam):
    X, Y, Z = 0.0, .74, -(TAB['b'] + .45)
    sx, sy = cam.pt(X, Y, Z)
    size = cam.scale(X, Y, Z) * FIG_M
    return sx - size / 2, sy - size * (112 / 120), size

def your_chair(cam, rid):
    z = -(TAB['b'] + .56)
    n = 20
    arch = [cam.pt(.27 * math.cos(math.pi * i / n), .66 + .14 * math.sin(math.pi * i / n), z) for i in range(n + 1)]
    outer = [cam.pt(.29, .2, z)] + arch + [cam.pt(-.29, .2, z)]
    inner = [cam.pt(.22 * math.cos(math.pi * i / n), .66 + .1 * math.sin(math.pi * i / n), z - .005) for i in range(n + 1)]
    s = poly(outer, '#2A170C')
    s += poly([cam.pt(.22, .23, z - .005)] + inner + [cam.pt(-.22, .23, z - .005)], f'url(#{rid}leather)')
    for i in range(1, n, 2):
        px, py = cam.pt(.25 * math.cos(math.pi * i / n), .66 + .12 * math.sin(math.pi * i / n), z - .006)
        s += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{max(1.2, cam.scale(0, .9, z) * .008):.1f}" fill="#C9A15A" opacity=".8"/>'
    hl = [cam.pt(.2 * math.cos(math.pi * i / n), .66 + .09 * math.sin(math.pi * i / n), z - .007) for i in range(4, n - 3)]
    s += f'<polyline points="{P(hl)}" fill="none" stroke="#FFD9A0" stroke-opacity=".22" stroke-width="3"/>'
    return s

def you_and_chair(cam, rid):
    color, hatname = LOOK['you']
    x, y, s = you_box(cam)
    out = fig_flat(color, hatname, x, y, s)                                   # the chair back stands in front of the lower back
    return out + your_chair(cam, rid)

# ---------------------------------------------------------------- defs
def defs_all(rid):
    return defs(rid) + f'''
<linearGradient id="{rid}musink" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3A2620"/><stop offset=".35" stop-color="#140A0A"/><stop offset="1" stop-color="#08040A"/></linearGradient>
<linearGradient id="{rid}figlit" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0B0607"/><stop offset=".6" stop-color="#140B0A"/><stop offset="1" stop-color="#3A2014"/></linearGradient>
<radialGradient id="{rid}facelit" cx="50%" cy="85%" r="70%"><stop offset="0" stop-color="#2E1A12"/><stop offset="1" stop-color="#0B0607"/></radialGradient>
<linearGradient id="{rid}figlow" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3A2014"/><stop offset="1" stop-color="#140A08"/></linearGradient>
<linearGradient id="{rid}leather" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7A3424"/><stop offset=".5" stop-color="#5A2216"/><stop offset="1" stop-color="#2E0F08"/></linearGradient>
<linearGradient id="{rid}shadowfade" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#000" stop-opacity=".9"/><stop offset="1" stop-color="#000" stop-opacity=".25"/></linearGradient>
<linearGradient id="{rid}cordfade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0E0806" stop-opacity="0"/><stop offset="1" stop-color="#0E0806" stop-opacity="1"/></linearGradient>
<linearGradient id="{rid}pedwood" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#140A05"/><stop offset=".45" stop-color="#3A2212"/><stop offset="1" stop-color="#140A05"/></linearGradient>
<linearGradient id="{rid}underfade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity=".75"/><stop offset="1" stop-color="#000" stop-opacity=".15"/></linearGradient>
<linearGradient id="{rid}shade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#3A2A10"/><stop offset=".35" stop-color="#C08A30"/><stop offset=".55" stop-color="#E8B860"/><stop offset="1" stop-color="#4A3010"/></linearGradient>
<linearGradient id="{rid}cone" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFE2A8" stop-opacity=".35"/><stop offset="1" stop-color="#FFE2A8" stop-opacity="0"/></linearGradient>
<radialGradient id="{rid}tablelamp" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#FFD9A0" stop-opacity=".24"/><stop offset="1" stop-color="#FFD9A0" stop-opacity="0"/></radialGradient>
<radialGradient id="{rid}candle"><stop offset="0" stop-color="#FFE2A0" stop-opacity=".85"/><stop offset=".25" stop-color="#FFB860" stop-opacity=".25"/><stop offset="1" stop-color="#FF9A40" stop-opacity="0"/></radialGradient>
<linearGradient id="{rid}grade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1A1840" stop-opacity=".22"/><stop offset=".55" stop-color="#1A1840" stop-opacity=".05"/><stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient>
<filter id="{rid}marble2" x="0" y="0" width="100%" height="100%"><feTurbulence type="turbulence" baseFrequency="0.05 0.12" numOctaves="3" seed="4"/><feColorMatrix type="matrix" values="0 0 0 0 .9  0 0 0 0 .88  0 0 0 0 .84  -1.2 0 0 0 1"/></filter>
<filter id="{rid}dof" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="5"/></filter>
<linearGradient id="{rid}barend" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#3A1C0E"/><stop offset="1" stop-color="#1E0E06"/></linearGradient>'''

# ---------------------------------------------------------------- table + players block (identical in every background)
def table_block(cam, rid, pendants, pendant_fn=None):
    """Contact shadows, chair shadows from the pendants, seated opponents, pedestal, poker table,
    rail props, table glow and the pendant lamps themselves."""
    b = ''
    for k in SEATED:
        X, Y, Z = SEATS_BEHIND[k]
        b += blob(cam, rid, X, Z, .42, .65)
        for L in pendants:
            b += cast(cam, rid, X, Z + .1, 1.15, .62, L, .22, maxlen=1.6)
    for k in sorted(SEATED, key=lambda k: -cam.depth(*SEATS_BEHIND[k])):
        b += seated_player(cam, rid, k)
    b += pedestal(cam, rid)
    b += p3.table_base(cam, TAB['a'], TAB['b'], TAB['r'], TY)
    b += p3.poker_table(cam, rid, TAB['a'], TAB['b'], TAB['r'], TY, felt=('#80293A', '#561A26', '#36101A'))
    b += rail_props(cam, rid)
    tx, ty = cam.pt(0, TY, 0)
    b += f'<ellipse cx="{tx:.0f}" cy="{ty:.0f}" rx="330" ry="150" fill="url(#{rid}tablelamp)"/>'
    b += table_lights(cam, -.44)
    for i, (x, y, z) in enumerate(pendants):
        b += hung(cam, (pendant_fn or p3.pendant)(cam, rid, x, y, z), x, y, z, i)
    return b

# ---------------------------------------------------------------- page
def overlays_html(cam):
    b = TAB['b']
    x, y = cam.pt(0, TY, 0.05)
    s = cam.scale(0, TY, 0) / 190
    out = (f'<div style="position: absolute; left: {x:.0f}px; top: {y:.0f}px; transform: translate(-50%, -50%) scale({s:.2f}, {s*math.sin(cam.va)*1.6:.2f}); text-align: center">'
           f'<div style="font-size: 12px; font-weight: 700; letter-spacing: .16em; color: #D9CBB0">TABLE CARD</div><div class="h" style="font-size: 34px; font-weight: 700">Queens</div><div class="muted" style="font-size: 13px">Pot · 3</div></div>')
    rail_z = b - .085
    for k, n in {'far': 'Ada · bot', 'left': 'Sanne', 'right': 'Max'}.items():
        X, Y, Z = SEATS_BEHIND[k]
        px, py = cam.pt(X, TY + .045, rail_z)
        out += f'<span class="plaque" style="left: {px:.0f}px; top: {py:.0f}px">{n}</span>'
    px, py = cam.pt(.42, TY + .045, -rail_z)
    out += f'<span class="plaque" style="left: {px:.0f}px; top: {py:.0f}px">You</span>'
    hx, hy, hs = you_box(cam)
    cx, top = hx + hs / 2, min(hy + hs * .82, 668)
    out += f'<div style="position: absolute; left: {cx - 100:.0f}px; top: {top:.0f}px; display: flex">'
    for r, su, a, red in [('Q', '♥', -14, True), ('K', '♠', -5, False), ('A', '♦', 4, True), ('Q', '♣', 13, False)]:
        out += f'<div class="card{" red" if red else ""}" style="margin-left: -16px; transform: rotate({a}deg) translateY({abs(a)*.7:.0f}px)"><span class="r">{r}</span><span class="s">{su}</span></div>'
    return out + '</div>'

def frame_html(caption, scene_svg, cam, note='', title_right=''):
    top = open(os.path.join(HERE, 'frame_top.html')).read()
    top = top.replace('<div class="cap">R9 · fixes</div>', f'<div class="cap">{caption}</div>')
    top = re.sub(r'(<span class="muted" style="font-size: 13px">)[^<]*(</span></div>\s*<div class="side">)', lambda m: m.group(1) + title_right + m.group(2), top, count=1)
    note_html = f'<div class="camnote">{note}</div>' if note else ''
    return top + scene_svg + overlays_html(cam) + '</div>\n' + note_html + '</div></div>'

def board_html(frames, title):
    head = open(os.path.join(HERE, 'page_head.html')).read()
    head = re.sub(r'<title>[^<]*</title>', f'<title>{title}</title>', head)
    n = len(frames)
    Wd = 80 + n * 1280 + (n - 1) * 60
    body = '<div class="board">\n<div style="display: flex; gap: 60px">' + ''.join(frames) + '</div>\n</div>'
    tail = ('\n</x-dc>\n<script type="text/x-dc" data-dc-script data-props=\'{"$preview":{"width":%d,"height":916}}\'>\n'
            'class Component extends DCLogic {\n  renderVals() {\n    return {};\n  }\n}\n</script>\n</body>\n</html>\n') % Wd
    return head + body + tail, Wd
