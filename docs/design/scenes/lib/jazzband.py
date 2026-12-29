"""The jazz club's stage band, grand piano, bar shelves and cash register (used by final_page.jazz).
World: stage floor at y = STAGE, from z = 3.05 (footlights) to the curtain at z = 4.5; bar wall at x = 4."""
import math, random, re
from cam import *
import props3d as p3
from scene import arm, fist, cuff, shoe, limb, SKIN

STAGE, CURTAIN = .34, 4.5
RIMC = '#E8B070'
DK, LT = '#241816', '#2C1E1A'
# the band is lit from the left of the stage: rims on the left, shadows on the curtain to the right
HEAD_L = 'M43.6 31.6 C37.9 30.6 35.1 23.3 36 16 C36.5 11.4 38.6 8 41.4 5.9'

def head(F, hat=''):
    s = (f'<path d="M46 32 C38 32 35 24 36 16 C37 6 46 2 53 4 C61 6 63 14 62 22 C60 30 55 33 46 32Z" fill="{F}"/><rect x="44" y="25" width="10" height="18" fill="{F}"/>')
    rim = HEAD_L if not hat else 'M43.6 31.6 C38.4 30.8 35.4 23.6 35.8 16.6'
    if hat == 'fedora':
        s += ('<path d="M31 14 Q48 7 66 14 Q49 18.5 31 14Z" fill="#0D0809"/><path d="M37.5 13 L39.5 1 Q46 -2 50 1 Q54 -2 58.5 1 L60.5 13Z" fill="#0D0809"/><path d="M38.3 9.4 L60 9.4" stroke="#5A4A3A" stroke-width="2"/>')
    elif hat == 'porkpie':
        s += ('<path d="M32 13 Q49 7 65 13 Q49 17.5 32 13Z" fill="#0D0809"/><path d="M37.5 12.4 L38.5 3.4 Q49 .4 58.6 3.4 L59.6 12.4Z" fill="#0D0809"/><path d="M39 3.6 Q49 6.2 58 3.6" stroke="#2A2020" stroke-width="1" fill="none"/><path d="M38 9.2 Q49 11 59.2 9.2" stroke="#5A2A2A" stroke-width="2.2" fill="none"/>')
    else:
        s += '<path d="M36.3 14.5 C37 6 46 2 53 4 C58.2 5.3 60.6 9.2 61.2 13.6 Q50 7.6 36.3 14.5Z" fill="#0B0607"/>'
    return s + f'<path d="{rim}" stroke="{RIMC}" stroke-width="1.6" fill="none" opacity=".75"/>'

def bow_tie():
    return '<path d="M42 45.4 L48.6 48.2 L55 45.4 L55 51.2 L48.6 48.6 L42 51.2Z" fill="#0B0607"/>'

def flat_hand(x, y, ang, k=1.0, flip=1):
    """Hand lying on something, seen from above; (x, y) is the wrist."""
    return (f'<g transform="translate({x:.2f} {y:.2f}) rotate({ang:.1f}) scale({k} {k * flip})">'
            f'<path d="M0 -2.4 Q3 -3.6 6 -3.2 L11 -2.6 Q12.4 -2.2 11.6 -1.3 L12.6 -.9 Q13.6 -.2 12.4 .5 L12.2 1.1 Q12.6 2 11.2 2.1 L9.6 2.8 Q8.6 3.4 6 3 Q4.6 5 6.6 6 Q6.8 7.4 5 6.9 Q2 5.8 1.4 3 L0 2.4Z" fill="{SKIN}" stroke="#0A0504" stroke-width=".6"/>'
            f'<path d="M7 -1.3 L11.6 -1.3 M7 .4 L12.2 .6 M7 1.9 L10.8 2" stroke="#0A0504" stroke-width=".5" fill="none"/></g>')

def art_box(x, y, w, h, body):
    return f'<svg x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" viewBox="0 0 100 200" overflow="visible">{body}</svg>'

def on_curtain(art, foot, dx=24, dy=-15, k=1.04):
    """The same drawing as one flat shadow, thrown up and to the right on the curtain."""
    s = re.sub(r'<text.*?</text>', '', art)
    s = re.sub(r'\b(fill|stroke)="(?!none)[^"]*"', r'\1="#000"', s)
    s = re.sub(r' (opacity|fill-opacity|stroke-opacity)="[^"]*"', '', s)
    fx, fy = foot
    return f'<g transform="translate({fx + dx:.1f} {fy + dy:.1f}) scale({k}) translate({-fx:.1f} {-fy:.1f})">{s}</g>'

# ------------------------------------------------------------------ moving parts (mv=True): the same drawing, cut at its joints
def turn(body, px, py, cls):
    """body can rotate about (px, py); the page's CSS animates the class."""
    return f'<g transform="translate({px:.2f} {py:.2f})"><g class="{cls}"><g transform="translate({-px:.2f} {-py:.2f})">{body}</g></g></g>'

def playing(pts, ws, fill, hand, mv, cls, under='', lit=None, rim=RIMC, rim_op=.6):
    """An arm with its hand. When mv, forearm and hand turn about the elbow; outlines go under both fills, so the elbow shows no seam."""
    if not mv:
        return arm(pts, ws, fill, lit=lit, rim=rim, rim_op=rim_op) + hand
    edge = lambda ps: ''.join(q + ' fill="#050203" stroke="#050203" stroke-width="1.5" stroke-linejoin="round"/>' for q in ps)
    full = lambda ps: ''.join(q + f' fill="{fill}"/>' for q in ps)
    up, fore = limb(pts[:2], ws[:2]), limb(pts[1:], ws[1:])
    e = pts[1]
    s = edge(up) + turn(edge(fore), *e, cls) + full(up) + f'<circle cx="{pts[0][0]}" cy="{pts[0][1]}" r="{ws[0]/2 + .8:.2f}" fill="{fill}"/>'
    s += turn(full(fore) + under + hand, *e, cls)
    if lit:
        (ax, ay), (bx, by) = pts[0], pts[1]
        L = math.hypot(bx - ax, by - ay); nx, ny = -(by - ay) / L, (bx - ax) / L
        if nx * lit < 0: nx, ny = -nx, -ny
        s += f'<path d="M{ax + nx*ws[0]*.45:.2f} {ay + ny*ws[0]*.45:.2f} L{bx + nx*ws[1]*.45:.2f} {by + ny*ws[1]*.45:.2f}" stroke="{rim}" stroke-width="1.5" stroke-opacity="{rim_op}" fill="none" stroke-linecap="round"/>'
    return s

def neck_first(h, F):
    """The same head with its neck behind the chin instead of over it."""
    neck = f'<rect x="44" y="25" width="10" height="18" fill="{F}"/>'
    assert neck in h
    return neck + '<rect x="44" y="28" width="10" height="7.5" fill="#050203" opacity=".45"/>', h.replace(neck, '')

def nod(F, hat, mv, who):
    """The head. When mv, only the head moves, about the jaw; the neck stays still."""
    if not mv:
        return head(F, hat)
    neck, h = neck_first(head(F, hat), F)
    return neck + turn(h, 49, 31, 'nod ' + who)

# ------------------------------------------------------------------ bassist
def bassist(rid, mv=False):
    F = f'url(#{rid}musink)'
    s = shoe(39, -1.4) + shoe(56, 1.4)
    s += f'<path d="M30 46 Q48 36 64 46 L68 112 L62 118 L61 193 L51 193 L48 128 L44 193 L34 193 L32 118 L27 112Z" fill="{F}"/>'
    s += '<path d="M42 43.6 L48.6 64 L55 43.6Z" fill="#D8CFC0" opacity=".75"/>' + bow_tie()
    s += f'<path d="M28.6 78 L27.2 111" stroke="{RIMC}" stroke-width="1.4" opacity=".55"/>' + nod(F, 'fedora', mv, 'n-bass')
    # left arm reaches round behind the neck of the bass
    s += arm([(62.5, 52), (84, 71), (76.5, 46)], [12, 10, 8], DK) + cuff((84, 71), (77, 47.6), 8)
    b = '<g transform="translate(70 40) rotate(9)">'
    b += '<path d="M-1 119 L1 119 L.6 157 L-.6 157Z" fill="#8A7A60"/><circle cx="0" cy="119.6" r="2" fill="#1A0E08"/>'
    # body: shoulders sloping into the neck, waist, wide lower bout; side thickness on the right
    body = 'M-2.6 28 C-6 33 -18 34 -18.5 46 C-18.8 56 -12.5 58 -12.6 66 C-12.8 74 -24 77 -24 94 C-24 112 -12 120.5 0 120.5 C12 120.5 24 112 24 94 C24 77 12.8 74 12.6 66 C12.5 58 18.8 56 18.5 46 C18 34 6 33 2.6 28Z'
    b += f'<path d="{body}" transform="translate(2.6 .8)" fill="#3A1A0A"/><path d="{body}" fill="#6A3414"/><path d="{body}" fill="url(#{rid}bassglow)"/>'
    b += '<path d="M-17 47 C-17 55 -11 58 -11 66 C-11 75 -22.4 78 -22.4 94 C-22.4 110 -11 118.8 0 118.8 C11 118.8 22.4 110 22.4 94 C22.4 78 11 75 11 66 C11 58 17 55 17 47" fill="none" stroke="#2E1206" stroke-width=".8" opacity=".8"/>'
    b += f'<path d="M-2.6 28 C-6 33 -18 34 -18.5 46 C-18.8 56 -12.5 58 -12.6 66 C-12.8 74 -24 77 -24 94 C-24 104 -20 111.4 -14.4 115.6" fill="none" stroke="{RIMC}" stroke-width="1.6" opacity=".7"/>'
    b += '<path d="M-8.6 76 C-12.4 78 -6.4 88 -10.4 91 M8.6 76 C12.4 78 6.4 88 10.4 91" stroke="#140804" stroke-width="1.7" fill="none" stroke-linecap="round"/>'
    # neck, pegbox and scroll in one piece, fingerboard over the body
    b += ('<path d="M-1.9 30 L-1.5 -30 Q-2.6 -34 -2.8 -40 Q-3 -47.4 2 -47.6 Q6 -47.4 5.8 -43.6 Q5.4 -40.8 2.8 -41.4 Q3.2 -36 1.7 -30 L1.9 30Z" fill="#4A2410" stroke="#140A06" stroke-width=".6"/>'
          '<path d="M3.9 -44.2 Q2 -45.6 .8 -43.6 Q.4 -41.4 2.6 -41.4" stroke="#140A06" stroke-width=".8" fill="none"/>'
          '<path d="M-6.4 -38.6 L-1.8 -38 M-6 -33.4 L-1.6 -33 M6.2 -36.6 L2 -36.4 M5.8 -31.8 L1.8 -31.8" stroke="#C9A15A" stroke-width="1.5" stroke-linecap="round"/>'
          '<path d="M-1.7 -30 L1.7 -30 L3.3 64 L-3.3 64Z" fill="#120A08"/>')
    b += '<path d="M-6.4 86 L6.4 86 L5 89.4 L2.4 89.4 L2 92.6 L-2 92.6 L-2.4 89.4 L-5 89.4Z" fill="#D8C8A4"/><path d="M-3 98 L3 98 L2.2 116 L-2.2 116Z" fill="#120A08"/>'
    b += '<path d="M-1.2 -30 L-2.6 86 L-2 98 M-.4 -30 L-.9 86 L-.7 98 M.4 -30 L.9 86 L.7 98 M1.2 -30 L2.6 86 L2 98" stroke="#D8CFC0" stroke-width=".4" opacity=".75" fill="none"/></g>'
    s += b
    # fingers of that hand come round the neck and press the strings
    s += f'<g transform="translate(70 40) rotate(9)"><path d="M5.8 1.4 Q8.6 5 6.4 9.8 L2.6 10.4 L2.4 1Z" fill="{SKIN}" stroke="#0A0504" stroke-width=".6"/>'
    s += ''.join(f'<path d="M5.2 {y} L-1.4 {y - .7:.1f}" stroke="#0A0504" stroke-width="3.1" stroke-linecap="round"/><path d="M5.4 {y} L-1.4 {y - .7:.1f}" stroke="{SKIN}" stroke-width="2.1" stroke-linecap="round"/>' for y in (1.8, 4.4, 7, 9.5)) + '</g>'
    # right arm in front, plucking the strings
    a = arm([(33, 52), (21.5, 82), (49, 100)], [12.5, 10.5, 8.5], LT, lit=-1, rim=RIMC, rim_op=.6) + cuff((21.5, 82), (48.4, 99.6), 8.4) + fist(49.4, 100.2, 20, .95)
    s += turn(a, 33, 52, 'pluck') if mv else a                                  # from the shoulder: the hand crosses the strings
    return s

# ------------------------------------------------------------------ saxophonist
def saxophonist(rid, mv=False):
    F = f'url(#{rid}musink)'
    # bar stool behind him
    s = ('<path d="M30 134 L25 198 M68 134 L73 198" stroke="#24140A" stroke-width="3.4" stroke-linecap="round"/><path d="M38 134 L36.6 188 M60 134 L61.4 188" stroke="#160C06" stroke-width="2.6"/>'
         '<path d="M27.6 170 L70.6 170" stroke="#24140A" stroke-width="2.4"/><path d="M25 127 Q49 122.6 73 127 L73 133.4 Q49 138 25 133.4Z" fill="#4A1C18"/><path d="M25 127 Q49 122.6 73 127" stroke="#8A6A30" stroke-width="1" fill="none"/>')
    s += shoe(33.5, -2) + shoe(64.5, 2)
    trousers = '#1E1414'
    s += arm([(41, 122), (31.5, 147), (33.5, 191)], [16, 13, 9.6], trousers, lit=-1, rim=RIMC, rim_op=.5, fore=True)
    s += arm([(56, 122), (66, 147), (64.5, 191)], [16, 13, 9.6], '#1A1112')
    lap, s = s, ''                                                              # from the lap up he can lean
    s += f'<path d="M30 46 Q48 36 64 46 L66 104 L67 125 Q58 132 49.4 124 Q40 132 29 125 L29 104Z" fill="{F}"/><path d="M29 125 Q40 132 49.4 124 Q58 132 67 125" stroke="#3A2A26" stroke-width="1" fill="none"/>'      # jacket over the lap
    s += '<path d="M42 43.6 L48.6 64 L55 43.6Z" fill="#D8CFC0" opacity=".75"/><path d="M47 45.4 L50.2 45.4 L51.4 62 L48.6 67 L45.9 62Z" fill="#7A1C28"/>'
    s += f'<path d="M29.6 88 L29.2 104 L30.6 120" stroke="{RIMC}" stroke-width="1.4" opacity=".55" fill="none"/>' + (''.join(neck_first(head(F, 'porkpie'), F)) if mv else head(F, 'porkpie'))
    s += '<path d="M40 41 Q46 60 57.5 62 M57 41 Q60 52 58.5 62" stroke="#0A0504" stroke-width="1.2" fill="none"/>'      # neck strap
    s += arm([(62.5, 52), (81, 76), (68, 60)], [12, 10, 8], DK) + cuff((81, 76), (68.6, 60.8), 7.8)
    # saxophone: mouthpiece at the lips, curved neck, tube widening into the bow and the bell
    g = f'url(#{rid}brass)'
    s += ('<path d="M48 21.6 L52.8 22.8" stroke="#0A0606" stroke-width="2.6" stroke-linecap="round"/>'
          f'<path d="M52.4 22.7 Q58.6 22.6 58.9 35.4" stroke="#C9963E" stroke-width="2.8" fill="none" stroke-linecap="round"/><path d="M57 35 L60.8 35 L60.8 38 L57 38Z" fill="#E8C070"/>')
    s += (f'<path d="M57.2 37.6 L60.6 37.6 L65.4 96 Q66 104 70.4 104 Q74.6 103.4 74 95 Q73.4 88 69.6 82.6 Q77 79.6 85.4 82 Q80.4 88 80.8 96 Q81.4 112.4 69.6 112.4 Q58.4 112 58 98Z" fill="{g}" stroke="#4A2E0C" stroke-width=".8" stroke-linejoin="round"/>'
          '<ellipse cx="77.4" cy="82" rx="8" ry="2.5" transform="rotate(-2 77.4 82)" fill="#3A2408" stroke="#F4D58A" stroke-width="1"/>'
          f'<path d="M57.8 40 L59.6 98 Q60.4 108.6 69 110.8" stroke="#FFE7B0" stroke-width="1.1" fill="none" opacity=".75"/>')
    s += ''.join(f'<ellipse cx="{x}" cy="{y}" rx="1.9" ry="1.5" fill="#F4D58A" stroke="#5A3A10" stroke-width=".5"/>' for x, y in ((59.6, 46), (61.2, 66), (61.8, 71.5), (62.8, 89), (63.2, 94)))
    s += '<path d="M64.6 64 L66.6 92" stroke="#8A6420" stroke-width="1"/>'
    s += fist(68.4, 60.4, 206, .8, -1)
    s += arm([(33, 52), (24, 82), (50, 82.5)], [12.5, 10.5, 8.5], LT, lit=-1, rim=RIMC, rim_op=.6) + cuff((24, 82), (49.6, 82.5), 8.4) + fist(50.4, 82.4, -6, .95)
    return lap + (turn(s, 48, 124, 'lean') if mv else s)

# ------------------------------------------------------------------ drummer and kit
def drummer(rid, mv=False):
    F = f'url(#{rid}musink)'
    def cymbal(cx, cy, rx, tilt):
        return (f'<g transform="rotate({tilt} {cx} {cy})"><ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="3.4" fill="#B48A44"/><ellipse cx="{cx}" cy="{cy - .6}" rx="{rx*.96:.1f}" ry="2.7" fill="#C9A15A"/><ellipse cx="{cx}" cy="{cy - 1.4}" rx="{rx*.24:.1f}" ry="1.7" fill="#E0BC74"/>'
                f'<path d="M{cx - rx*.86:.1f} {cy - .8} Q{cx - rx*.3:.1f} {cy - 3.2} {cx + rx*.2:.1f} {cy - 3}" stroke="#FFF2C8" stroke-width=".8" fill="none" opacity=".8"/></g><circle cx="{cx}" cy="{cy - 3.4}" r="1.2" fill="#8A7A60"/>')
    def tripod(cx, y0, w=11):
        return (f'<path d="M{cx} {y0} L{cx} 186" stroke="#6A5E50" stroke-width="2"/><path d="M{cx} 178 L{cx - w} 198 M{cx} 178 L{cx + w} 198 M{cx} 178 L{cx + 1.6} 200" stroke="#5A4E42" stroke-width="1.8" stroke-linecap="round" fill="none"/>'
                f'<circle cx="{cx}" cy="178" r="1.8" fill="#8A7A60"/>')
    def drum(cx, top, rx, h, col):
        ry = rx * .24
        lugs = ''.join(f'<path d="M{cx + rx*k:.1f} {top + 1 + ry*math.sqrt(1-k*k):.1f} l0 {h}" stroke="#C9A15A" stroke-width="1" opacity=".8"/>' for k in (-.72, -.1, .55))
        return (f'<path d="M{cx - rx} {top} L{cx - rx} {top + h} Q{cx} {top + h + ry*2:.1f} {cx + rx} {top + h} L{cx + rx} {top}Z" fill="{col}"/><path d="M{cx - rx + .8} {top + 2} L{cx - rx + .8} {top + h}" stroke="{RIMC}" stroke-width="1.2" opacity=".6"/>{lugs}'
                f'<path d="M{cx - rx} {top + h} Q{cx} {top + h + ry*2:.1f} {cx + rx} {top + h}" stroke="#C9A15A" stroke-width="1.6" fill="none"/>'
                f'<ellipse cx="{cx}" cy="{top}" rx="{rx}" ry="{ry:.1f}" fill="#D8CFC0" stroke="#C9A15A" stroke-width="1.6"/>')
    s = tripod(-4, 90) + cymbal(-4, 88, 19, -4) + tripod(106, 82) + cymbal(106, 80, 21, 6)
    # drummer behind the kit, on his stool
    s += f'<path d="M30 74 Q48 64 64 74 L67 132 L28 132Z" fill="{F}"/><g transform="translate(0 28)"><path d="M42 43.6 L48.6 62 L55 43.6Z" fill="#D8CFC0" opacity=".7"/>{bow_tie()}{nod(F, '', mv, 'n-drum')}</g>'
    # snare on its stand (left), floor tom on three legs (right)
    if mv: s += drum(48.5, 111, 16, 9, '#5A2018')                              # its stand is behind the bass drum
    else: s += '<path d="M17 130 L17 176" stroke="#6A5E50" stroke-width="2"/><path d="M17 172 L6 198 M17 172 L27 197 M5 134 L17 146 L29 134" stroke="#5A4E42" stroke-width="1.8" fill="none" stroke-linecap="round"/>' + drum(17, 119, 15, 9, '#5A2018')
    s += '<path d="M69.4 150 L68.6 198 M98.6 150 L99.6 198 M84 160 L84 200" stroke="#6A5E50" stroke-width="2" stroke-linecap="round"/>' + drum(84, 124, 15, 34, '#5A2018')
    # bass drum with hoop, claws and spurs
    s += '<path d="M20 176 L10 199 M80 176 L90 199" stroke="#6A5E50" stroke-width="2.2" stroke-linecap="round"/>'
    s += '<circle cx="50" cy="161" r="38" fill="#3A0E16"/><circle cx="50" cy="161" r="34.6" fill="#E8DCC4"/><circle cx="50" cy="161" r="34.6" fill="none" stroke="#C9A15A" stroke-width="2.4"/>'
    s += ''.join(f'<path d="M{50 + 33*math.cos(t):.1f} {161 + 33*math.sin(t):.1f} L{50 + 38.4*math.cos(t):.1f} {161 + 38.4*math.sin(t):.1f}" stroke="#E0BC74" stroke-width="2"/>' for t in [math.pi/8 + math.pi/4*i for i in range(8)])
    s += f'<path d="M14.4 172 A37.4 37.4 0 0 1 32 128.2" stroke="{RIMC}" stroke-width="1.4" fill="none" opacity=".6"/>'
    s += '<text x="50" y="167" text-anchor="middle" font-family="Playfair Display,serif" font-style="italic" font-weight="700" font-size="17" fill="#7A1C28">Liars</text>'
    # arms and sticks: one on the snare, one on the ride cymbal
    stick = lambda d: f'<path d="{d}" stroke="#D8B070" stroke-width="1.7" stroke-linecap="round"/>'
    if not mv: s += stick('M7.4 94 L-3.4 83.6 M88.6 94 L99.6 78.6')
    if mv:                                                                     # elbows out, forearm and stick in one line down onto the snare in front of him
        def striking(sh, el, wr, tip, ws, fill, lit, cls, flip):
            t = math.atan2(tip[1] - wr[1], tip[0] - wr[0]); c, n = math.cos(t), math.sin(t)
            d = f'M{wr[0] - 3*c:.1f} {wr[1] - 3*n:.1f} L{tip[0]} {tip[1]}'
            hand = f'<path d="{d}" stroke="#1A0C06" stroke-width="2.6" stroke-linecap="round"/>' + stick(d) + fist(*wr, math.degrees(t), .74, flip)
            return playing([sh, el, wr], ws, fill, cuff(el, wr, 7) + turn(hand, *wr, cls), True, cls + '-arm', lit=lit)
        s += striking((33, 80), (8.5, 95), (26, 101.6), (47.5, 110.6), [11.5, 9.6, 7.4], LT, -1, 'hitl', 1)
        return s + striking((62.5, 80), (87.5, 94.5), (71, 101.6), (50.5, 112), [11.5, 9.6, 7.4], DK, None, 'hitr', -1)
    s += playing([(33, 80), (21, 106), (10.4, 96.4)], [11.5, 9.6, 7.8], LT, cuff((21, 106), (11.2, 97.1), 7.6) + fist(10.8, 96.8, 224, .8, -1), mv, 'tapl', stick('M7.4 94 L-3.4 83.6'), lit=-1)
    s += playing([(62.5, 80), (76, 105), (86.4, 95.4)], [11.5, 9.6, 7.8], DK, cuff((76, 105), (85.6, 96), 7.6) + fist(86, 95.8, -46, .8), mv, 'tapr', stick('M88.6 94 L99.6 78.6'))
    return s

# ------------------------------------------------------------------ pianist + grand piano
PX, PY = 1.94, STAGE                                    # keyboard end of the piano
ZN, ZF = 3.2, 4.32                                      # treble (near) and bass (far) side
YB, YK, YT = PY + .60, PY + .72, PY + .97               # case bottom, keys, case top

def bez(p0, p1, p2, p3_, n=10):
    return [tuple((1-t)**3*a + 3*(1-t)**2*t*b + 3*(1-t)*t*t*c + t**3*d for a, b, c, d in zip(p0, p1, p2, p3_)) for t in [i/n for i in range(1, n+1)]]

def _near_edge():
    a = PX + .24
    pts = [(a, ZN), (a + .34, ZN)]
    pts += bez(pts[-1], (a + .62, ZN), (a + .6, ZN + .4), (a + .88, ZN + .44))
    pts += bez(pts[-1], (a + 1.16, ZN + .48), (a + 1.24, ZN + .66), (a + 1.24, ZN + .84))
    pts += bez(pts[-1], (a + 1.24, ZF - .08), (a + 1.2, ZF), (a + 1.08, ZF), 6)
    return pts

def piano(cam, rid):
    """Grand piano seen from the front and above: keyboard on the left, curved treble side towards the room, lid up."""
    a = PX + .24
    near = _near_edge(); plan = near + [(a, ZF)]
    W = lambda x, y, z: cam.pt(x, y, z)
    s = poly([W(x, PY + .003, z) for x, z in [(PX, ZN), *plan, (PX, ZF)]], '#000', f'class="noshadow" opacity=".6" filter="url(#{rid}blur2)"')
    BLK, SIDE = '#0E0A0A', '#080506'
    def leg(x, z):
        t, b = W(x, YB, z), W(x, PY + .05, z); u = cam.scale(x, PY, z); f_ = W(x, PY + .02, z)
        return (f'<path d="M{t[0] - u*.055:.1f} {t[1]:.1f} L{t[0] + u*.055:.1f} {t[1]:.1f} L{b[0] + u*.026:.1f} {b[1]:.1f} L{b[0] - u*.026:.1f} {b[1]:.1f}Z" fill="{SIDE}"/><path d="M{t[0] - u*.048:.1f} {t[1]:.1f} L{b[0] - u*.022:.1f} {b[1]:.1f}" stroke="{RIMC}" stroke-width="1" opacity=".45"/>'
                f'<circle cx="{f_[0]:.1f}" cy="{f_[1]:.1f}" r="{u*.024:.1f}" fill="#8A6A30"/>')
    s += leg(PX + .14, ZF - .12) + leg(a + .98, ZF - .34)
    # pedal lyre
    lx, lz = PX + .4, (ZN + ZF) / 2
    for dz in (-.07, .07):
        p_, q_ = W(lx, YB, lz + dz), W(lx, PY + .1, lz + dz * 1.3)
        s += f'<line x1="{p_[0]:.1f}" y1="{p_[1]:.1f}" x2="{q_[0]:.1f}" y2="{q_[1]:.1f}" stroke="#1A1210" stroke-width="2.4"/>'
    s += box(cam, lx - .05, lx + .05, PY + .05, PY + .12, lz - .14, lz + .14, '#1A1210', '#120C0B', '#241A18')
    for dz in (-.08, 0, .08):
        p_, q_ = W(lx - .05, PY + .075, lz + dz), W(lx - .17, PY + .05, lz + dz)
        s += f'<line x1="{p_[0]:.1f}" y1="{p_[1]:.1f}" x2="{q_[0]:.1f}" y2="{q_[1]:.1f}" stroke="#C9A15A" stroke-width="2" stroke-linecap="round"/>'
    s += leg(PX + .14, ZN + .12)
    # raised lid, hinged on the straight far side: we look at its polished underside
    th = math.radians(47); l0 = a + .34
    up = lambda x, z, k=0: W(x, YT + .02 + (ZF - z) * math.sin(th) + k, ZF - (ZF - z) * math.cos(th))
    lidpts = [(l0, ZF), (l0, ZN)] + [p for p in near if p[0] > l0]
    free = [up(x, z) for x, z in lidpts[1:]]
    s += poly([up(x, z, .025) for x, z in lidpts], '#2A1E1C')                                      # its upper edge, a finger thick
    s += poly([up(x, z) for x, z in lidpts], '#140E0E') + poly([up(x, z) for x, z in lidpts], f'url(#{rid}lid)')
    s += f'<polyline points="{P([up(l0, ZF)] + free)}" fill="none" stroke="{RIMC}" stroke-width="1.2" stroke-linejoin="round" opacity=".6"/>'
    # keybed, keys, fallboard
    s += box(cam, PX, a, YB, YK + .07, ZF - .06, ZF, BLK, SIDE, '#1A1312')                         # far cheek
    s += poly(side_quad(cam, PX, ZN, ZF, YB, YK - .015), '#171010')
    kx0, kx1, kz0, kz1 = PX + .015, a - .03, ZN + .06, ZF - .06
    s += poly([W(PX, YK - .015, ZN), W(a, YK - .015, ZN), W(a, YK - .015, ZF), W(PX, YK - .015, ZF)], '#0A0606')
    s += poly([W(kx0, YK, kz0), W(kx1, YK, kz0), W(kx1, YK, kz1), W(kx0, YK, kz1)], '#E8DCC4')
    s += poly(side_quad(cam, kx0, kz0, kz1, YK - .018, YK), '#B8AC94')
    n = 28; dz = (kz1 - kz0) / n
    for i in range(1, n):
        p_, q_ = W(kx0, YK, kz0 + dz*i), W(kx1, YK, kz0 + dz*i)
        s += f'<line x1="{p_[0]:.1f}" y1="{p_[1]:.1f}" x2="{q_[0]:.1f}" y2="{q_[1]:.1f}" stroke="#6A5E50" stroke-width=".35"/>'
    for i in range(n - 1, 0, -1):
        if (n - i) % 7 in (3, 0): continue                                                         # no black key between E-F and B-C
        zc = kz0 + dz * i; w_ = dz * .3; kb = kx0 + (kx1 - kx0) * .4
        s += box(cam, kb, kx1, YK, YK + .012, zc - w_, zc + w_, '#0A0606', '#1A1412', '#120C0C')
    s += poly(side_quad(cam, a - .02, ZN + .05, ZF - .05, YK, YT), '#1C1413')
    p_, q_ = W(a - .021, YK + .16, ZN + .3), W(a - .021, YK + .16, ZF - .3)
    s += f'<line x1="{p_[0]:.1f}" y1="{p_[1]:.1f}" x2="{q_[0]:.1f}" y2="{q_[1]:.1f}" stroke="#C9A15A" stroke-width=".9" opacity=".6"/>'
    # case: curved side, closed front flap, open harp behind it
    seen = near[:max(range(len(near)), key=lambda i: W(near[i][0], YT, near[i][1])[0]) + 1]
    s += poly([W(x, YT, z) for x, z in seen] + [W(x, YB, z) for x, z in seen[::-1]], f'url(#{rid}case)')
    s += f'<polyline points="{P([W(x, YB, z) for x, z in seen])}" fill="none" stroke="{RIMC}" stroke-width=".7" opacity=".25"/>'
    s += poly([W(x, YT, z) for x, z in plan], '#1A1211')
    cxm, czm = a + .62, ZN + .66
    inner = [(cxm + (x - cxm) * .93, czm + (z - czm) * .9) for x, z in lidpts]
    s += f'<clipPath id="{rid}harp"><polygon points="{P([W(x, YT, z) for x, z in inner])}"/></clipPath><g clip-path="url(#{rid}harp)">' + poly([W(x, YT, z) for x, z in inner], '#3A2410')
    s += poly([W(x, YT - .1, z) for x, z in inner], '#8A6428')
    for i in range(16):
        z_ = ZN + .06 + i * .072
        p_, q_ = W(l0, YT - .06, z_), W(a + 1.3, YT - .06, z_ + .12 - i * .004)
        s += f'<line x1="{p_[0]:.1f}" y1="{p_[1]:.1f}" x2="{q_[0]:.1f}" y2="{q_[1]:.1f}" stroke="#F0D8A0" stroke-width=".4" opacity=".6"/>'
    s += '</g>'
    s += poly([W(a, YT + .015, ZN), W(l0, YT + .015, ZN), W(l0, YT + .015, ZF), W(a, YT + .015, ZF)], '#1E1514') + poly(wall_quad(cam, a, l0, ZN, YT, YT + .015), '#0E0A0A')
    s += f'<polyline points="{P([W(a, YT + .015, ZF), W(a, YT + .015, ZN), W(l0, YT + .015, ZN)] + [W(x, YT, z) for x, z in seen if x > l0])}" fill="none" stroke="{RIMC}" stroke-width="1.1" stroke-linejoin="round" opacity=".55"/>'
    s += box(cam, PX, a, YB, YK + .07, ZN, ZN + .06, BLK, SIDE, '#241A18')                         # near cheek
    p_, q_ = W(PX, YK + .07, ZN), W(a, YK + .07, ZN)
    s += f'<line x1="{p_[0]:.1f}" y1="{p_[1]:.1f}" x2="{q_[0]:.1f}" y2="{q_[1]:.1f}" stroke="{RIMC}" stroke-width=".9" opacity=".55"/>'
    # prop stick from the rim to the lid
    p_, q_ = W(a + .52, YT, ZN + .1), up(a + .6, ZN + .22)
    s += f'<line x1="{p_[0]:.1f}" y1="{p_[1]:.1f}" x2="{q_[0]:.1f}" y2="{q_[1]:.1f}" stroke="#2E2220" stroke-width="2"/>'
    # music desk with sheets, facing the pianist
    d0, d1 = a + .12, a + .2
    s += poly([W(d0, YT + .015, ZN + .34), W(d0, YT + .015, ZF - .26), W(d1, YT + .25, ZF - .26), W(d1, YT + .25, ZN + .34)], '#1A1211')
    for z0_ in (ZN + .4, ZN + .61):
        s += poly([W(d0 - .012, YT + .035, z0_), W(d0 - .012, YT + .035, z0_ + .19), W(d1 - .012, YT + .23, z0_ + .19), W(d1 - .012, YT + .23, z0_)], '#D8CFB8')
        for k in range(1, 5):
            f_ = k / 5; xx = d0 - .013 + (d1 - d0) * f_; yy = YT + .035 + .195 * f_
            p_, q_ = W(xx, yy, z0_ + .02), W(xx, yy, z0_ + .17)
            s += f'<line x1="{p_[0]:.1f}" y1="{p_[1]:.1f}" x2="{q_[0]:.1f}" y2="{q_[1]:.1f}" stroke="#4A3E34" stroke-width=".5"/>'
    return s

def candelabra(cam, rid):
    x, y, z = PX + .47, YT + .015, ZN + .17
    bx, by = cam.pt(x, y, z); u = cam.scale(x, y, z)
    s = f'<ellipse cx="{bx + 2:.1f}" cy="{by + .6:.1f}" rx="{u*.075:.1f}" ry="{u*.024:.1f}" fill="#000" opacity=".5"/>'
    s += f'<circle cx="{bx:.1f}" cy="{by - u*.33:.1f}" r="{u*.52:.1f}" fill="url(#{rid}candle)"/>'
    s += f'<ellipse cx="{bx:.1f}" cy="{by:.1f}" rx="{u*.055:.1f}" ry="{u*.019:.1f}" fill="#8A6A30"/><path d="M{bx - u*.03:.1f} {by - 1:.1f} Q{bx:.1f} {by - u*.05:.1f} {bx:.1f} {by - u*.07:.1f} Q{bx:.1f} {by - u*.05:.1f} {bx + u*.03:.1f} {by - 1:.1f}Z" fill="#C9A15A"/>'
    ay = by - u * .24
    s += (f'<path d="M{bx:.1f} {by - 1:.1f} L{bx:.1f} {ay:.1f} M{bx - u*.12:.1f} {ay:.1f} Q{bx - u*.11:.1f} {ay + u*.085:.1f} {bx:.1f} {ay + u*.085:.1f} Q{bx + u*.11:.1f} {ay + u*.085:.1f} {bx + u*.12:.1f} {ay:.1f}" stroke="#C9A15A" stroke-width="1.8" fill="none" stroke-linecap="round"/>'
          f'<circle cx="{bx:.1f}" cy="{ay + u*.085:.1f}" r="1.7" fill="#E0BC74"/>')
    for dx, h in ((-.12, .085), (0, .1), (.12, .085)):
        cx = bx + u * dx; h_ = u * h
        s += f'<path d="M{cx - 2.9:.1f} {ay - 1:.1f} L{cx + 2.9:.1f} {ay - 1:.1f} L{cx + 1.7:.1f} {ay + 1.4:.1f} L{cx - 1.7:.1f} {ay + 1.4:.1f}Z" fill="#E0BC74"/>'     # drip cup, the candle stands in it
        s += f'<rect x="{cx - 1.5:.1f}" y="{ay - 1 - h_:.1f}" width="3" height="{h_:.1f}" fill="#F4EAD5"/>'
        s += f'<circle cx="{cx:.1f}" cy="{ay - h_ - 4:.1f}" r="7" fill="url(#{rid}glow)"/><path d="M{cx:.1f} {ay - h_ - 8:.1f} Q{cx + 2.4:.1f} {ay - h_ - 3.2:.1f} {cx:.1f} {ay - h_ - 1.2:.1f} Q{cx - 2.4:.1f} {ay - h_ - 3.2:.1f} {cx:.1f} {ay - h_ - 8:.1f}Z" fill="#FFD48A"/><ellipse cx="{cx:.1f}" cy="{ay - h_ - 3:.1f}" rx=".9" ry="1.6" fill="#FFF8E0"/>'
    return s

PIANIST = (PX - .3, 3.74)

def pianist(cam, rid, mv=False):
    """(legs and bench, body with both hands on the keys): he sits sideways to us, facing the keyboard on the right."""
    F = f'url(#{rid}musink)'
    x, z = PIANIST
    fx, fy = cam.pt(x, PY, z); u = cam.scale(x, PY, z) * 1.8 / 200
    ax = 40                                                                     # art x of his spine
    A = lambda X, Y, Z: ((cam.pt(X, Y, Z)[0] - fx) / u + ax, (cam.pt(X, Y, Z)[1] - fy) / u + 198)
    g = lambda body: f'<g transform="translate({fx - ax*u:.2f} {fy - 198*u:.2f}) scale({u:.4f})">{body}</g>'
    bench = ''
    for lx, lz in ((x - .2, z + .27), (x + .2, z + .27), (x - .2, z - .27), (x + .2, z - .27)):
        bench += p3.pole(cam, lx, lz, .018, PY, PY + .42, '#160C08')
    bench += box(cam, x - .23, x + .23, PY + .42, PY + .49, z - .31, z + .31, '#4A1C18', '#34120F', '#5A241E')
    p_, q_ = cam.pt(x - .23, PY + .42, z - .31), cam.pt(x + .23, PY + .42, z - .31)
    bench += f'<line x1="{p_[0]:.1f}" y1="{p_[1]:.1f}" x2="{q_[0]:.1f}" y2="{q_[1]:.1f}" stroke="#8A6A30" stroke-width="1"/>'
    def side_shoe(sx, sy):
        return (f'<path d="M{sx - 5} {sy - 6} L{sx + 4} {sy - 6} Q{sx + 6} {sy - 2.6} {sx + 13} {sy - 1.6} Q{sx + 16.4} {sy + .4} {sx + 15} {sy + 2.4} L{sx - 5.4} {sy + 2.4}Z" fill="#1C1210" stroke="#050203" stroke-width=".8"/>'
                f'<path d="M{sx + 6} {sy - 1.8} Q{sx + 11} {sy - 1.4} {sx + 14} {sy + .4}" stroke="#8A6A50" stroke-opacity=".8" stroke-width=".9" fill="none"/>')
    legs = side_shoe(70, 187) + arm([(42, 140), (70, 141), (69, 183)], [14, 12, 9], '#181011')
    legs += side_shoe(62, 194) + arm([(38, 146), (66, 147), (62, 190)], [16, 13, 9.6], '#1E1414')
    lh, rh = A(PX + .1, YK + .03, z + .24), A(PX + .1, YK + .03, z - .24)        # far (left) and near (right) hand on the keys
    D = 32                                                                       # sitting lowers his shoulders by this much
    lw, rw = (lh[0] - 11, lh[1] - 1), (rh[0] - 11, rh[1] - 1)
    body = playing([(47, 53 + D), (58, 110), lw], [11.5, 9.6, 7.6], '#1C1212', cuff((58, 110), lw, 7.6) + flat_hand(*lw, 6, .95), mv, 'keyl')
    body += f'<path d="M24 {52 + D} Q27 {43 + D} 40 {41.4 + D} Q53 {42 + D} 55 {51 + D} L56 112 Q57 130 54 147 Q38 153 21 148 Q19.6 130 21.6 112Z" fill="{F}"/>'
    body += f'<path d="M46 {42.4 + D} L54 {60 + D} L54.8 {46 + D}Z" fill="#D8CFC0" opacity=".7"/><path d="M21 146.6 Q38 151.8 54 145.6" stroke="#3A2A26" stroke-width="1" fill="none"/>'
    body += f'<path d="M24.4 {52 + D} L21.8 112 Q20 130 21.4 146" stroke="{RIMC}" stroke-width="1.5" fill="none" opacity=".6"/><g transform="translate(-6.5 {D})">{nod(F, '', mv, 'n-pno')}</g>'
    body += playing([(37, 53.5 + D), (44, 114), rw], [13, 10.8, 8.4], LT, cuff((44, 114), rw, 8.2) + flat_hand(*rw, 4, 1.02), mv, 'keyr', lit=-1, rim_op=.5)
    return bench + g(legs), g(body)

# ------------------------------------------------------------------ the whole band
def defs(rid):
    return (f'<defs><linearGradient id="{rid}bassglow" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#C87838" stop-opacity=".55"/><stop offset=".4" stop-color="#8A4A1E" stop-opacity=".15"/><stop offset="1" stop-color="#1A0804" stop-opacity=".6"/></linearGradient>'
            f'<linearGradient id="{rid}brass" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#F0C868"/><stop offset=".5" stop-color="#C08E38"/><stop offset="1" stop-color="#8A6020"/></linearGradient>'
            f'<linearGradient id="{rid}case" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#1E1514"/><stop offset=".3" stop-color="#120C0C"/><stop offset=".55" stop-color="#2A1E1C"/><stop offset="1" stop-color="#080505"/></linearGradient>'
            f'<linearGradient id="{rid}lid" x1="0" y1="1" x2=".6" y2="0"><stop offset="0" stop-color="#7A5224" stop-opacity=".6"/><stop offset=".45" stop-color="#3A2418" stop-opacity=".45"/><stop offset="1" stop-color="#140E0E" stop-opacity="0"/></linearGradient></defs>')

def band(cam, rid):
    """(shadows on the curtain, the band itself)."""
    figs = [(art_box(531, 86, 68, 136, drummer(rid)), (565, 222)), ]
    legs, body = pianist(cam, rid)
    pno = piano(cam, rid)
    figs.append((legs + pno + body, cam.pt(PX + .5, PY, 3.7)))
    figs.append((art_box(245, 75, 78, 156, bassist(rid)), (284, 231)))
    figs.append((art_box(349, 86, 76, 152, saxophonist(rid)), (387, 238)))
    sh = ''
    for art, foot in figs:
        art_ = re.sub(r'<polygon [^>]*class="noshadow"[^>]*/>|<clipPath.*?</clipPath>', '', art, flags=re.S)
        sh += on_curtain(art_, foot)
    sh = f'<g opacity=".5" filter="url(#{rid}softsh)">{sh}</g>'
    pads = ''.join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="#000" opacity=".55" filter="url(#{rid}blur2)"/>' for x, y, rx, ry in ((284, 231, 24, 6), (387, 237, 26, 6), (566, 222, 48, 7), (cam.pt(*[PIANIST[0], PY, PIANIST[1]])[0], cam.pt(PIANIST[0], PY, PIANIST[1])[1], 26, 8)))
    return sh, defs(rid) + pads + ''.join(a.replace(' class="noshadow"', '') for a, _ in figs) + candelabra(cam, rid)

# ------------------------------------------------------------------ bar: bottle shelves and cash register
def bar_shelves(cam, rid, xw=4.0, z0=.54, z1=2.78):
    """Two shelves standing out from the mirrored bar wall (right-hand wall), bottles on them far to near."""
    rng = random.Random(23)
    DEP, TH = .13, .032
    s = ''
    for sy in (1.45, 1.85):
        s += poly(side_quad(cam, xw - .004, z0, z1, sy - .15, sy - TH), '#000', f'opacity=".45" filter="url(#{rid}blur2)"')
        s += poly([cam.pt(xw, sy, z0), cam.pt(xw - DEP, sy, z0), cam.pt(xw - DEP, sy, z1), cam.pt(xw, sy, z1)], '#4A2E1A')
        items, z = [], z0 + .1
        while z < z1 - .08:
            bx, by = cam.pt(xw - .065, sy, z); u = cam.scale(xw - .065, sy, z)
            h, w = u * (.22 + rng.random() * .09), u * .036
            col = rng.choice(['#6A4416', '#2E4A2A', '#7A4A1A', '#4A3420', '#6A5A2A', '#7A3A1A']); e = w * .32
            items.append(f'<ellipse cx="{bx - w*.5:.1f}" cy="{by + .4:.1f}" rx="{w*1.7:.1f}" ry="{w*.55:.1f}" fill="#000" opacity=".5"/>'
                         f'<path d="M{bx-w:.1f} {by:.1f} L{bx-w:.1f} {by-h*.55:.1f} C{bx-w:.1f} {by-h*.68:.1f} {bx-w*.38:.1f} {by-h*.66:.1f} {bx-w*.36:.1f} {by-h*.78:.1f} L{bx-w*.36:.1f} {by-h:.1f} L{bx+w*.36:.1f} {by-h:.1f} L{bx+w*.36:.1f} {by-h*.78:.1f} C{bx+w*.38:.1f} {by-h*.66:.1f} {bx+w:.1f} {by-h*.68:.1f} {bx+w:.1f} {by-h*.55:.1f} L{bx+w:.1f} {by:.1f} Q{bx:.1f} {by+e:.1f} {bx-w:.1f} {by:.1f}Z" fill="{col}"/>'
                         f'<path d="M{bx-w:.1f} {by-h*.4:.1f} Q{bx:.1f} {by-h*.4+e:.1f} {bx+w:.1f} {by-h*.4:.1f} L{bx+w:.1f} {by-h*.16:.1f} Q{bx:.1f} {by-h*.16+e:.1f} {bx-w:.1f} {by-h*.16:.1f}Z" fill="#D8CCB4" opacity=".42"/>'
                         f'<rect x="{bx-w*.44:.1f}" y="{by-h*1.02:.1f}" width="{w*.88:.1f}" height="{h*.09:.1f}" fill="#1A0E0A"/>'
                         f'<path d="M{bx-w*.62:.1f} {by-h*.07:.1f} L{bx-w*.62:.1f} {by-h*.52:.1f}" stroke="#fff" stroke-opacity=".28" stroke-width="{max(.7, w*.2):.1f}"/>')
            z += .135 + rng.random() * .05
        s += ''.join(reversed(items))
        s += poly(side_quad(cam, xw - DEP, z0, z1, sy - TH, sy), '#7A5428') + poly(wall_quad(cam, xw - DEP, xw, z0, sy - TH, sy), '#3A2412')
        a_, b_ = cam.pt(xw - DEP, sy, z0), cam.pt(xw - DEP, sy, z1)
        s += f'<line x1="{a_[0]:.1f}" y1="{a_[1]:.1f}" x2="{b_[0]:.1f}" y2="{b_[1]:.1f}" stroke="#E0BC74" stroke-opacity=".7" stroke-width="1.1"/>'
        for zb in (.9, 1.5, 2.1, 2.7):                                         # brass brackets
            t0, t1, t2 = cam.pt(xw - .005, sy - TH, zb), cam.pt(xw - DEP + .02, sy - TH, zb), cam.pt(xw - .005, sy - .17, zb)
            s += f'<path d="M{t2[0]:.1f} {t2[1]:.1f} L{t0[0]:.1f} {t0[1]:.1f} L{t1[0]:.1f} {t1[1]:.1f} Q{t0[0] - 1:.1f} {t0[1] + 2:.1f} {t2[0]:.1f} {t2[1]:.1f}Z" fill="#6A4E22" stroke="#6A4E22" stroke-width="1.4" stroke-linejoin="round"/>'
    return s

def cash_register(cam, rid, y0=1.11):
    """Brass cash register at the far end of the counter, front towards us."""
    x0, x1, z0, z1 = 3.12, 3.47, 2.62, 2.9
    W = cam.pt
    s = poly([W(x0 - .03, y0 + .001, z0 - .02), W(x1 + .02, y0 + .001, z0 - .02), W(x1 + .02, y0 + .001, z1), W(x0 - .06, y0 + .001, z1)], '#000', f'opacity=".55" filter="url(#{rid}blur2)"')
    s += box(cam, x0, x1, y0, y0 + .1, z0, z1, '#6A5024', '#3E2E14', '#8A6A34')                    # drawer
    s += f'<polygon points="{P(wall_quad(cam, x0 + .025, x1 - .025, z0 - .001, y0 + .02, y0 + .08))}" fill="none" stroke="#C9A15A" stroke-width=".8" opacity=".8"/>'
    kx, ky = W((x0 + x1) / 2, y0 + .05, z0 - .01)
    s += f'<rect x="{kx - 3:.1f}" y="{ky - 1:.1f}" width="6" height="2" rx="1" fill="#E0BC74"/>'
    i0, i1, zs = x0 + .015, x1 - .015, z0 + .13
    yb_, ys = y0 + .1, y0 + .25                                                                   # sloping keyboard
    s += poly([W(i0, yb_, z0 + .02), W(i0, yb_, z1), W(i0, y0 + .33, z1), W(i0, y0 + .33, zs), W(i0, ys, zs)], '#3E2E14')
    s += poly([W(i0, yb_, z0 + .02), W(i1, yb_, z0 + .02), W(i1, ys, zs), W(i0, ys, zs)], '#5A4420')
    for r in range(3):
        f_ = .2 + r * .3
        for k in range(6):
            cx, cy = W(i0 + .04 + (i1 - i0 - .08) * k / 5, yb_ + (ys - yb_) * f_ + .008, z0 + .02 + (zs - z0 - .02) * f_)
            s += f'<circle cx="{cx:.1f}" cy="{cy + .5:.1f}" r="1.6" fill="#241808"/><circle cx="{cx:.1f}" cy="{cy:.1f}" r="1.35" fill="{"#B84A3A" if (r, k) == (0, 5) else "#F4EAD5"}"/>'
    s += poly([W(i0, y0 + .33, zs), W(i1, y0 + .33, zs), W(i1, y0 + .33, z1), W(i0, y0 + .33, z1)], '#A8864A') + poly(wall_quad(cam, i0, i1, zs, ys, y0 + .33), '#7A5E2C')
    a_, b_ = W(i0, y0 + .33, zs), W(i1, y0 + .33, zs)
    s += f'<line x1="{a_[0]:.1f}" y1="{a_[1]:.1f}" x2="{b_[0]:.1f}" y2="{b_[1]:.1f}" stroke="#FFE2B0" stroke-opacity=".6" stroke-width=".8"/>'
    # sign on two posts, wide enough for its lettering
    sx0, sx1, sz, sy0, sy1 = x0 + .02, x1 - .02, zs + .06, y0 + .355, y0 + .445
    s += p3.pole(cam, sx0 + .06, sz, .008, y0 + .33, sy0, '#6A5024') + p3.pole(cam, sx1 - .06, sz, .008, y0 + .33, sy0, '#6A5024')
    s += box(cam, sx0, sx1, sy0, sy1, sz, sz + .05, '#D8C08A', '#5A4420', '#B8985A') + f'<polygon points="{P(wall_quad(cam, sx0 + .01, sx1 - .01, sz - .001, sy0 + .01, sy1 - .01))}" fill="none" stroke="#7A5E2C" stroke-width=".5"/>'
    tx, ty = W((sx0 + sx1) / 2, sy0 + .025, sz); w_ = W(sx1, sy0, sz)[0] - W(sx0, sy0, sz)[0]
    s += f'<text x="{tx:.1f}" y="{ty:.1f}" text-anchor="middle" font-family="DM Sans,sans-serif" font-weight="800" font-size="5" textLength="{w_*.78:.1f}" lengthAdjust="spacingAndGlyphs" fill="#3A2210">NO SALE</text>'
    # crank on the right
    c0, c1, c2 = W(i1, y0 + .2, z0 + .16), W(i1 + .035, y0 + .2, z0 + .16), W(i1 + .035, y0 + .12, z0 + .14)
    s += f'<polyline points="{P([c0, c1, c2])}" fill="none" stroke="#C9A15A" stroke-width="1.6" stroke-linejoin="round"/><circle cx="{c2[0]:.1f}" cy="{c2[1]:.1f}" r="1.8" fill="#2A1408"/>'
    return s
