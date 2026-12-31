"""Phone rooms: the same worlds as the desktop looks, with their own camera, table and prop positions.
Art is drawn at 1.5x (585 x 1050) and shown at 390 x 700, between the top bar and the buttons.
Usage: python3 phone.py  ->  out/ph-opt-{a,b,c}.dc.html (layout options, drawn in the Herringbone lounge)"""
import os, sys, math, random, json
BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE, 'lib')); sys.path.insert(0, BASE)
import cam as cam_mod, props3d as p3, scene as sc
from scene import *  # noqa
import herringbone as hb

PW, PH, K = 585, 1050, 1.5
def setup(*mods):
    for f in (p3.rrect, p3.rrect_pts, p3.rrect_front_band): f.__defaults__ = (36,)    # large on screen: rounder corners
    """Every module holds its own copy of the picture size; set them all."""
    for m in (cam_mod, p3, sc) + mods:
        m.W, m.H = PW, PH
    globals().update(W=PW, H=PH)

class Moved:
    """The same camera, but whatever is drawn through it stands dx / dz further on (to re-place a prop)."""
    def __init__(self, cam, dx=0, dz=0, dy=0):
        self.c, self.dx, self.dy, self.dz = cam, dx, dy, dz
        self.C = (cam.C[0] - dx, cam.C[1] - dy, cam.C[2] - dz); self.va, self.p = cam.va, cam.p
    def pt(self, x, y, z): return self.c.pt(x + self.dx, y + self.dy, z + self.dz)
    def scale(self, x, y, z): return self.c.scale(x + self.dx, y + self.dy, z + self.dz)
    def depth(self, x, y, z): return self.c.depth(x + self.dx, y + self.dy, z + self.dz)

def wrap(rid, body, defs_):
    return (f'<svg viewBox="0 0 {PW} {PH}" width="390" height="700" style="position:absolute;left:0;top:0;display:block" aria-hidden="true">'
            f'<defs>{defs_}</defs>{unlay(body)}</svg>')

# ---------------------------------------------------------------- herringbone lounge, tall
def herringbone_room(cam, rid, L):
    """Wall and floor with the props of the desktop lounge, at the places given in L."""
    rng = random.Random(7)
    b = f'<rect width="{PW}" height="{PH}" fill="#0A0806"/>' + hb.wall(cam, rid)
    mx, my, mk = L['mirror']                                                   # smaller than on desktop, so it fits whole
    px, py = cam.pt(mx, my, hb.WALLZ - .02); qx, qy = cam.pt(0, 2.12, hb.WALLZ - .02)
    b += f'<g transform="translate({px:.1f} {py:.1f}) scale({mk}) translate({-qx:.1f} {-qy:.1f})">{hb.sunburst_mirror(cam, rid)}</g>'
    for x, y in L['sconces']: b += hb.fan_sconce(cam, rid, x, y)
    b += floor_rect(cam, -7, -4, 7, hb.WALLZ, '#3A2414') + herringbone(cam, rng, '#4A2F1B', '#2A190E', (-7, 7, -3.2, hb.WALLZ), vary=.13)
    b += f'<rect y="{cam.pt(0, 0, hb.WALLZ)[1]:.0f}" width="{PW}" height="{PH}" filter="url(#{rid}woodgrain)" opacity=".35"/>'
    b += hb.rug(cam, rid)
    k = L.get('firek', 1); fx, fy = cam.pt(3.15 + L['fire'][0], 0, hb.WALLZ)            # a little taller where heads hide the fire
    b += scaled(hb.fireplace(Moved(cam, *L['fire']), rid), (fx, fy), (fx, fy), k)
    b += hb.gramophone(Moved(cam, *L['gram']), rid)
    if 'lamp' in L: b += hb.floor_lamp(Moved(cam, *L['lamp']), rid)
    return b

NO_LAMPS = object()                                                            # the lamps are drawn on a layer of their own
def players_table(cam, rid, pendants, chairs=False, props=(), foot=True, lampfn=None):
    b = lamp_pool(cam, rid, r=2.0)
    order = sorted(SEATED, key=lambda k: -cam.depth(*SEATS_BEHIND[k]))
    for k in order:
        X, Y, Z = SEATS_BEHIND[k]
        b += blob(cam, rid, X, Z, .42, .65)
        for l in pendants: b += cast(cam, rid, X, Z + .1, 1.15, .62, l, .22, maxlen=1.6)
    for k in order:
        b += side_player(cam, rid, k) if chairs and k != 'far' else seated_player(cam, rid, k)
    b += (pedestal(cam, rid) if foot else '') + p3.table_base(cam, TAB['a'], TAB['b'], TAB['r'], TY)
    b += p3.poker_table(cam, rid, TAB['a'], TAB['b'], TAB['r'], TY, felt=('#80293A', '#561A26', '#36101A'))
    y = TY + .036
    for kind, x, z in props:
        if z > 1 and 'far' not in SEATED: continue                            # nobody there: no drink either
        if kind == 'chips': b += chip_stack(cam, x, y, z, 4, '#9E2A2B') + chip_stack(cam, x + .06, y, z - .012, 3, '#E8DCC4')
        else:
            b += p3.place_glass(cam, kind, x, y, z)
    tx, ty = cam.pt(0, TY, 0); s = cam.scale(0, TY, 0)
    b += f'<ellipse cx="{tx:.0f}" cy="{ty:.0f}" rx="{s*1.5:.0f}" ry="{s*.8:.0f}" fill="url(#{rid}tablelamp)" opacity=".7"/>' + lamp_light(cam, rid, pendants)
    if lampfn is not NO_LAMPS:
        for l in pendants: b += lamp(cam, rid, *l, fn=lampfn)
    return b

def lamp_light(cam, rid, pendants):
    """The two lamps light the table: a round pool on the felt under each, with a soft edge, and a glint on the wooden ring."""
    top = p3.rrect(cam, TAB['a'], TAB['b'], TAB['r'], TY + .035)
    s = (f'<defs><radialGradient id="{rid}lpool"><stop offset="0" stop-color="#FF9C78" stop-opacity=".27"/><stop offset=".45" stop-color="#F08464" stop-opacity=".2"/><stop offset=".78" stop-color="#E07058" stop-opacity=".07"/><stop offset="1" stop-color="#E07058" stop-opacity="0"/></radialGradient>'
         f'<clipPath id="{rid}lclip"><polygon points="{P(top)}"/></clipPath></defs><g clip-path="url(#{rid}lclip)">')
    for x, _, z in pendants:
        cx, cy = cam.pt(x, TY, z); k = cam.scale(x, TY, z); e = p3.tilt(cam, x, TY, z)
        s += f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{k*.7:.1f}" ry="{k*.7*min(1, e*1.35):.1f}" fill="url(#{rid}lpool)"/>'
        sg = 1 if x > 0 else -1; xr = TAB['a'] - .215
        a, m, c = cam.pt(sg*xr, TY + .012, z - .42), cam.pt(sg*xr, TY + .012, z), cam.pt(sg*xr, TY + .012, z + .42)
        for w, o in ((7, .1), (3.5, .16), (1.4, .3)): s += f'<path d="M{a[0]:.1f} {a[1]:.1f} Q{m[0]:.1f} {m[1]:.1f} {c[0]:.1f} {c[1]:.1f}" stroke="#FFD9A0" stroke-opacity="{o}" stroke-width="{w}" stroke-linecap="round" fill="none"/>'
    return s + '</g>'

def lamp(cam, rid, x, y, z, fn=None):
    """The desktop pendant, hung above the heads and without its light cone (it would lie as haze over the faces)."""
    s = (fn or p3.pendant)(cam, rid, x, y, z)
    return s[:s.rindex('<path ')]

def side_player(cam, rid, k):
    """A player at the side of the table: the body runs on down to the lap, the chair arm stands in front of it."""
    color, hatname = LOOK[k]
    X, Y, Z = SEATS_BEHIND[k]
    x, y, s = place_at(cam, k)
    bot = cam.pt(X, .5, Z - .3)[1]
    sg = -1 if X < 0 else 1
    ground = poly([cam.pt(X + sg * a, .003, b) for a, b in ((.1, Z - .3), (.5, Z - .3), (.5, Z + .3), (.1, Z + .3))], '#000', f'opacity=".6" filter="url(#{rid}blur)"')
    ext = (bot - y) / s * 120
    fig = fig_lit(rid, color, hatname, x, y, s, ext=ext, key=k) + hands(rid, k, x, y, s, ext)
    if k in OFFLINE: fig = f'<g opacity=".5" stroke-dasharray="5 5">{fig}</g>'
    return ground + chair_back(x + s / 2, y, s, rid, cam.pt(X, .3, Z)[1], s * .9) + fig + club_chair_arm(cam, rid, k)

def hull(pts):
    """Outline around all points (the silhouette of a straight roll between its two ends)."""
    pts = sorted(set(pts)); out = []
    for seq in (pts, pts[::-1]):
        h = []
        for p in seq:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0: h.pop()
            h.append(p)
        out += h[:-1]
    return out

def club_chair_arm(cam, rid, k):
    """Front of a club chair on the outer side of a side seat: rolled arm with piping, seat front running in under the table, wooden foot."""
    X, _, Z = SEATS_BEHIND[k]
    sg = -1 if X < 0 else 1
    z0, z1 = Z - .3, Z + .12
    xm, R, w, n = X + sg * .37, .092, .068, 18                                 # middle of the arm, its roll, half width of the panel below
    yr = .56
    a0 = -math.asin(math.sqrt(1 - (w / R) ** 2))                               # the roll runs round until it meets the panel
    roll = lambda z: [cam.pt(xm + R * math.cos(a0 + (math.pi - 2 * a0) * i / n), yr + R * math.sin(a0 + (math.pi - 2 * a0) * i / n), z) for i in range(n + 1)]
    near, far = roll(z0), roll(z1)
    foot, base = .075, .12
    pb = [cam.pt(xm - w, base, z0), cam.pt(xm + w, base, z0)]
    gid = f'{rid}arm{"l" if X < 0 else "r"}'
    y0, y1 = cam.pt(xm, .6, z0)[1], cam.pt(xm, base, z0)[1]
    grads = ''.join(f'<linearGradient id="{gid}{q}" gradientUnits="userSpaceOnUse" x1="0" y1="{y0:.0f}" x2="0" y2="{y1:.0f}"><stop offset="0" stop-color="{c}"/><stop offset="1" stop-color="{e}"/></linearGradient>' for q, c, e in (('s', '#6A2C1C', '#1E0C08'), ('f', '#54221A', '#22100B')))
    q = lambda xa, xb, ya, yb, z: [cam.pt(xa, ya, z), cam.pt(xb, ya, z), cam.pt(xb, yb, z), cam.pt(xa, yb, z)]
    xi = X - sg * .3                                                           # the seat front runs on to the other arm, under the table
    fl = [cam.pt(xm + sg * .16, .003, z0 - .16), cam.pt(xi, .003, z0 - .16), cam.pt(xi, .003, z1), cam.pt(xm + sg * .16, .003, z1)]
    s = f'<defs>{grads}</defs>' + poly(fl, '#060303', f'opacity=".7" filter="url(#{rid}blur)"')
    s += poly(q(xm - sg * w, xi, .46, base, z0 + .03), f'url(#{gid}s)') + poly(q(xm - sg * w, xi, .53, .43, z0 + .015), '#5E271A')                                  # apron and seat cushion
    a, b = cam.pt(xm - sg * w, .43, z0 + .015), cam.pt(xi, .43, z0 + .015)
    s += f'<path d="M{a[0]:.1f} {a[1]:.1f} L{b[0]:.1f} {b[1]:.1f}" stroke="#0E0504" stroke-width="1.6"/>' + poly(q(xm - sg * w, xi, base, base - .03, z0 + .02), '#2A170C')
    s += poly(hull(near + far), f'url(#{gid}s)')                     # rolled top running back to the chair
    h0, h1 = cam.pt(xm - .02, yr + R * .97, z0), cam.pt(xm - .02, yr + R * .97, z1)
    s += f'<path d="M{h0[0]:.1f} {h0[1]:.1f} L{h1[0]:.1f} {h1[1]:.1f}" stroke="#C8705A" stroke-opacity=".22" stroke-width="7" stroke-linecap="round" filter="url(#{rid}blur2)"/>'
    ft = [cam.pt(xm - .05, base, z0), cam.pt(xm + .05, base, z0), cam.pt(xm + .034, .015, z0), cam.pt(xm - .034, .015, z0)]
    c0, c1 = cam.pt(xm - .036, .035, z0), cam.pt(xm + .036, .035, z0)
    s += poly(ft, '#3E2413') + poly([c0, c1, ft[2], ft[3]], '#A8823E')          # turned foot with a brass cap
    s += poly(q(xm - w - .008, xm + w + .008, base + .02, base - .015, z0), '#4A2C17')           # plinth
    panel = near + [pb[0], pb[1]]
    s += poly(panel, f'url(#{gid}f)') + f'<polygon points="{P(panel)}" fill="none" stroke="#C9A15A" stroke-opacity=".6" stroke-width="1.3" stroke-linejoin="round"/>'
    c, r = cam.pt(xm, yr, z0), cam.scale(xm, yr, z0) * R
    s += f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="{r*.6:.1f}" fill="none" stroke="#1A0906" stroke-opacity=".7" stroke-width="1.2"/><circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="2.6" fill="#C9A15A" opacity=".85"/>'      # where the leather is gathered
    return s

# ---------------------------------------------------------------- the phone screen around it (approved phone design)
ICON = {'close': '<path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
        'stats': '<path d="M4 20V11h5v9M9.5 20V5h5v15M15 20v-6h5v6M3 20h18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>',
        'chat': '<path d="M12 4a8 8 0 1 1-3.6 15.1L4 20l1.1-4A8 8 0 0 1 12 4Z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>',
        'more': '<g fill="currentColor"><circle cx="5" cy="12" r="1.8"/><circle cx="12" cy="12" r="1.8"/><circle cx="19" cy="12" r="1.8"/></g>'}
def ib(n, l): return f'<button class="ib" aria-label="{l}"><svg viewBox="0 0 24 24" aria-hidden="true">{ICON[n]}</svg></button>'
CROWN = '<svg class="crown" viewBox="0 0 24 18" aria-hidden="true"><path d="M2 16 L1 4 L7 9 L12 1 L17 9 L23 4 L22 16Z" fill="#EBCB8B"/></svg>'

def plate(x, y, name, score, pct, cards, you=False, lead=False, turn=False):
    """Name, points (with the ring's progress as a line) and cards left, in one plate."""
    c = f'<span class="cnt2" aria-label="{cards} cards left">{cards}</span>' if cards else ''
    t = '<span class="tturn">TURN</span>' if turn else ''
    return (f'<div class="pl" style="left:{x:.0f}px;top:{y:.0f}px"><span class="plate{" me" if you else ""}">{CROWN if lead else ""}<span class="n">{name}</span><span class="sc">{score}</span>{c}'
            f'<i style="width:{pct}%"></i></span>{t}</div>')

TABLECARD = ('<div class="tc"><div class="card red sm"><span class="r">Q</span><span class="s">♥</span></div><div class="tct"><span class="k">TABLE CARD</span>'
             '<span class="q">Queens</span><span class="pot">Pot 3</span></div></div>')
def pile(sq): return (f'<div class="pile" style="transform:scaleY({sq})"><div class="card back" style="left:4px;transform:rotate(-8deg)"></div><div class="card back" style="left:38px;transform:rotate(7deg)"></div></div>')
CLAIM = '<span class="claim"><b>Sanne</b> claims <b>2 Queens</b></span>'
HAND = ('<div class="hand"><div class="card red sel" style="transform:translateY(-22px) rotate(-12deg)"><span class="r">Q</span><span class="s">♥</span></div><div class="card" style="transform:translateY(-6px) rotate(-6deg)"><span class="r">K</span><span class="s">♠</span></div>'
        '<div class="card red" style="transform:translateY(-2px)"><span class="r">A</span><span class="s">♦</span></div><div class="card jk" style="transform:translateY(-6px) rotate(6deg)"><span class="r">JKR</span><span class="s">★</span></div>'
        '<div class="card sel" style="transform:translateY(-24px) rotate(12deg)"><span class="r">Q</span><span class="s">♣</span></div></div>')

CSS = '''body{margin:0}.bd0{box-sizing:border-box;background:#0C0607;padding:40px;font-family:'DM Sans',system-ui,sans-serif;color:#EFE3CC;width:470px;height:960px}
.cap{height:26px;margin-bottom:10px;font-family:'Playfair Display',Georgia,serif;font-style:italic;font-weight:700;font-size:20px;color:#EBCB8B;white-space:nowrap}
.ph{width:390px;height:844px;background:#140B0D;position:relative;overflow:hidden}
.topbar{position:absolute;left:0;right:0;top:0;height:56px;box-sizing:border-box;display:flex;align-items:center;justify-content:space-between;padding:0 4px 0 16px;border-bottom:1px solid rgba(201,161,90,.25);background:#140B0D;z-index:3}
.code{display:flex;align-items:baseline;gap:8px;font-size:11px;color:#BBA98E;letter-spacing:.14em;text-transform:uppercase}.code b{font-family:'Playfair Display',serif;letter-spacing:.16em;color:#EBCB8B;font-size:17px}
.ib{width:44px;height:44px;flex:none;border:0;background:transparent;color:#EFE3CC;display:flex;align-items:center;justify-content:center;padding:0}.ib svg{width:22px;height:22px}
.room{position:absolute;left:0;top:56px;width:390px;height:700px;overflow:hidden}
.actions{position:absolute;left:0;right:0;bottom:0;display:flex;gap:10px;padding:12px 14px 22px;border-top:1px solid rgba(201,161,90,.25);background:#1A0E11;height:88px;box-sizing:border-box;z-index:3}
.btn{flex:1;height:54px;border-radius:6px;border:0;font-family:'DM Sans',sans-serif;font-weight:700;font-size:14px;letter-spacing:.12em;text-transform:uppercase;box-sizing:border-box}.bp{flex:1.26;background:#C9A15A;color:#1E1406}.bd{background:transparent;color:#FF9A8A;border:2px solid #E0604F}
.card{width:64px;height:92px;border-radius:8px;background:#F4EAD5;color:#1D1410;box-shadow:0 6px 16px rgba(0,0,0,.6);position:relative;flex:none;font-family:'Playfair Display',serif;box-sizing:border-box}
.card .r{position:absolute;top:5px;left:8px;font-weight:700;font-size:20px;line-height:1}.card .s{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:32px}
.sm{width:48px;height:68px}.sm .r{font-size:17px}.sm .s{font-size:25px}
.red{color:#9E2A2B}.jk{background:#F7E7C2}.jk .r{font-size:12px;font-family:'DM Sans',sans-serif;letter-spacing:.06em}
.back{background:repeating-linear-gradient(45deg,rgba(201,161,90,.45) 0 1px,transparent 1px 8px),repeating-linear-gradient(-45deg,rgba(201,161,90,.45) 0 1px,transparent 1px 8px),#5A1A25;border:3px solid #F4EAD5}
.sel{outline:3px solid #C9A15A;outline-offset:2px}
.hand{position:absolute;left:0;right:0;bottom:88px;height:148px;display:flex;justify-content:center;align-items:flex-end;padding-bottom:14px;box-sizing:border-box;z-index:2}.hand .card{margin:0 -8px}
.tc{display:flex;align-items:center;gap:10px}.tct{display:flex;flex-direction:column;gap:4px;align-items:flex-start}.k{font-size:10px;font-weight:700;letter-spacing:.18em;color:#E6CFAE}
.q{font-family:'Playfair Display',serif;font-size:24px;font-weight:700;line-height:1;font-style:italic}.pot{display:inline-flex;align-items:center;height:24px;padding:0 10px;border-radius:4px;background:rgba(20,11,13,.55);border:1px solid #C9A15A;font-weight:700;font-size:13px;color:#EBCB8B}
.pile{position:relative;width:96px;height:78px}.pile .card{position:absolute;top:0;width:54px;height:78px}
.claim{font-size:14px;color:#F1E4CD;white-space:nowrap;text-shadow:0 1px 4px rgba(0,0,0,.7)}
.on{position:absolute;transform:translate(-50%,-50%);display:flex;align-items:center;justify-content:center}
.pl{position:absolute;transform:translate(-50%,-50%);display:flex;flex-direction:column;align-items:center;gap:4px;z-index:1}
.plate{position:relative;display:flex;align-items:center;gap:6px;height:28px;box-sizing:border-box;background:rgba(20,11,13,.92);padding:0 7px 1px 9px;border-radius:4px;border:1px solid rgba(201,161,90,.45);white-space:nowrap}
.plate i{position:absolute;left:0;bottom:0;height:2px;background:#C9A15A;border-radius:0 0 0 3px}.me{border-color:#EBCB8B}.me .n{color:#EBCB8B}
.plate .n{font-size:13px;font-weight:600;max-width:60px;overflow:hidden;text-overflow:ellipsis}.plate .sc{font-family:'Playfair Display',serif;font-weight:700;font-size:17px;color:#EBCB8B;line-height:1}
.cnt2{background:#F4EAD5;color:#1D1410;font-size:11px;font-weight:700;border-radius:3px;padding:1px 5px;line-height:15px}
.crown{width:16px;height:12px;flex:none}
.tturn{font-size:10px;font-weight:800;letter-spacing:.14em;color:#1E1406;background:#C9A15A;border-radius:3px;padding:1px 6px}
.seat{position:absolute;display:flex;flex-direction:column;align-items:center;gap:4px;width:100px}.ring{width:60px;height:60px;border-radius:50%;padding:4px;box-sizing:border-box;position:relative}
.av{width:100%;height:100%;border-radius:50%;display:flex;align-items:center;justify-content:center;font-weight:700;font-family:'Playfair Display',serif;font-size:20px;border:2px solid #140B0D;box-sizing:border-box}.av svg{width:22px;height:22px}
.cnt{position:absolute;bottom:-2px;right:-6px;background:#F4EAD5;color:#1D1410;font-size:11px;font-weight:700;border-radius:4px;padding:1px 5px;border:2px solid #140B0D}
.felt{position:absolute;left:40px;top:52px;width:310px;height:370px;border-radius:155px;box-sizing:border-box;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;background:radial-gradient(ellipse at 50% 40%,#80293A 0%,#561A26 62%,#36101A 100%);border:12px solid #2B1A10;box-shadow:inset 0 0 0 2px rgba(201,161,90,.6),0 0 0 1px rgba(201,161,90,.35),0 18px 40px rgba(0,0,0,.75)}'''

def screen(cap, room, over):
    top = f'<div class="topbar"><div class="code">Table <b>K7Q2X</b></div><div style="display:flex;align-items:center"><span style="font-family:\'Playfair Display\',serif;font-size:13px;font-style:italic;color:#BBA98E;margin-right:2px">Round IV</span>{ib("stats", "Standings")}{ib("chat", "Chat")}{ib("more", "Menu")}</div></div>'
    body = f'<div class="bd0"><div class="cap">{cap}</div><div class="ph">{top}<div class="room">{room}{over}</div>{HAND}<div class="actions"><button class="btn bd">Call liar</button><button class="btn bp">Play 2 as Queens</button></div></div></div>'
    return ('<!doctype html>\n<html>\n<head>\n<meta charset="utf-8">\n<script src="./support.js"></script>\n</head>\n<body>\n<x-dc>\n<helmet>\n'
            f'<title>{cap}</title>\n<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&amp;family=Playfair+Display:ital,wght@0,700;1,700&amp;display=swap">\n<style>\n{CSS}\n</style>\n</helmet>\n{body}\n</x-dc>\n'
            '<script type="text/x-dc" data-dc-script data-props=\'{"$preview":{"width":470,"height":960}}\'>\nclass Component extends DCLogic {\n  renderVals() {\n    return {};\n  }\n}\n</script>\n</body>\n</html>\n')

def at(cam, x, y, z):
    px, py = cam.pt(x, y, z); return px / K, py / K

# ---------------------------------------------------------------- option A: long table, players in a row
def opt_a():
    TAB.update(a=2.3, b=1.12, r=.5)
    SEATS_BEHIND.update(left=(-.98, TY - .02, 1.5), far=(0, TY - .02, 1.5), right=(.98, TY - .02, 1.5))
    cam = Cam(pitch_deg=33, dist=8.6, f=2080, cx=PW / 2, cy=560, vshift=True)
    rid = 'pa'; pend = [(-.49, 2.02, .1), (.49, 2.02, .1)]
    L = dict(mirror=(-.02, 1.57, .47), sconces=[(-.86, 1.72), (.86, 1.72)], fire=(-2.29, 0), gram=(2.2, 0))
    rz = 1.12 - .085
    b = herringbone_room(cam, rid, L) + players_table(cam, rid, pend, props=[('coupe', -.5, rz), ('martini', .46, rz), ('high', .92, -rz), ('chips', -.95, -rz)], foot=False)
    b += f'<rect width="{PW}" height="{PH}" fill="url(#{rid}grade)"/>' + you_and_chair(cam, rid) + f'<rect width="{PW}" height="{PH}" fill="url(#{rid}vig)"/>'
    o = ''
    for k, a in (('left', ('Sanne', 8, 40, 3)), ('far', ('Ada', 6, 30, 5)), ('right', ('Max', 11, 55, 4))):
        o += plate(*at(cam, SEATS_BEHIND[k][0], TY + .04, rz), *a, lead=k == 'right')
    x, y = at(cam, 0, TY, 0); sq = math.sin(cam.va) * 1.4
    o += f'<div class="on" style="left:{x - 90:.0f}px;top:{y - 6:.0f}px">{TABLECARD}</div><div class="on" style="left:{x + 92:.0f}px;top:{y - 6:.0f}px;flex-direction:column;gap:0">{pile(sq)}{CLAIM}</div>'
    return screen('A · Long table, players in a row', wrap(rid, b, defs_all(rid) + hb.extra_defs(rid)), o + plate(*at(cam, .5, TY + .04, -rz), 'You', 9, 45, 0, you=True))

# ---------------------------------------------------------------- option B: whole table in view
def opt_b():
    TAB.update(a=1.08, b=1.28, r=.85)
    SEATS_BEHIND.update(left=(-.92, TY - .02, 1.3), far=(0, TY - .02, 1.78), right=(.92, TY - .02, 1.3))
    cam = Cam(pitch_deg=39, dist=9.6, f=2200, cx=PW / 2, cy=592, vshift=True)
    rid = 'pb'; pend = [(0, 2.66, .1)]
    L = dict(mirror=(-.42, 1.5, .42), sconces=[], fire=(-1.95, 0), gram=(2.05, 0))
    ry = 1.28 - .085
    b = herringbone_room(cam, rid, L) + players_table(cam, rid, pend, chairs=True, props=[('coupe', -.4, ry - .03), ('chips', .4, ry - .03), ('high', .99, -.36), ('chips', -1.02, -.36)])
    b += f'<rect width="{PW}" height="{PH}" fill="url(#{rid}grade)"/>' + you_and_chair(cam, rid) + f'<rect width="{PW}" height="{PH}" fill="url(#{rid}vig)"/>'
    o = plate(*at(cam, 0, TY + .04, ry), 'Ada', 6, 30, 5)
    o += plate(*at(cam, -.93, TY + .04, .72), 'Sanne', 8, 40, 3) + plate(*at(cam, .9, TY + .04, .72), 'Max', 11, 55, 4, lead=True)
    x, y = at(cam, 0, TY, -.16)
    o += f'<div class="on" style="left:{x:.0f}px;top:{y:.0f}px;flex-direction:column;gap:8px">{TABLECARD}{pile(.8)}{CLAIM}</div>'
    return screen('B · Whole table in view', wrap(rid, b, defs_all(rid) + hb.extra_defs(rid)), o + plate(*at(cam, .5, TY + .04, -ry + .2), 'You', 9, 45, 0, you=True))

# ---------------------------------------------------------------- option C: straight from above
class Turned(Moved):
    """Swaps x and z (lays the rug lengthways) and scales the floor plan."""
    def __init__(self, cam, kx, kz): super().__init__(cam); self.kx, self.kz = kx, kz
    def pt(self, x, y, z): return self.c.pt((z - .15) * self.kx, y, x * self.kz)

def chair_top(cx, cy, turn):
    """Tufted club chair from above, its back away from the table."""
    b = '<path d="M-44 34 L-44 -8 Q-44 -46 0 -46 Q44 -46 44 -8 L44 34 Q44 40 38 40 L30 40 L30 -4 Q30 -28 0 -28 Q-30 -28 -30 -4 L-30 40 L-38 40 Q-44 40 -44 34Z"'
    s = f'<g transform="translate({cx} {cy}) rotate({turn})"><ellipse cx="0" cy="4" rx="54" ry="54" fill="#000" opacity=".5" filter="url(#pcblur)"/>'
    s += '<rect x="-31" y="-30" width="62" height="70" rx="12" fill="#5A2216"/><rect x="-26" y="-20" width="52" height="54" rx="9" fill="#6E2E1E"/>'
    s += b + ' fill="url(#pcleather)" stroke="#2A0E08" stroke-width="1.5"/>'
    s += '<path d="M-41 32 L-41 -8 Q-41 -43 0 -43 Q41 -43 41 -8 L41 32" fill="none" stroke="#C9A15A" stroke-opacity=".65" stroke-width="1.4"/>'
    return s + '</g>'

def opt_c():
    rid = 'pc'
    cam = Cam(pitch_deg=90, dist=8, f=8 * 255, cx=PW / 2, cy=237 * K, target=(0, 0, 0))
    rng = random.Random(7)
    b = f'<rect width="{PW}" height="{PH}" fill="#3A2414"/>' + herringbone(cam, rng, '#5E3E24', '#241409', (-2, 2, -3.5, 2))
    b += f'<rect width="{PW}" height="{PH}" filter="url(#{rid}woodgrain)" opacity=".35"/>' + hb.rug(Turned(cam, .82, .6), rid)
    b += f'<radialGradient id="pcpool" cx="50%" cy="34%" r="62%"><stop offset="0" stop-color="#FFD9A0" stop-opacity=".22"/><stop offset=".5" stop-color="#000" stop-opacity=".1"/><stop offset="1" stop-color="#000" stop-opacity=".72"/></radialGradient>'
    b += f'<g transform="scale({K})"><filter id="pcblur" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="7"/></filter>'
    # hearth, top right: the slab with firelight on the floor
    b += '<circle cx="346" cy="30" r="130" fill="url(#pcfirelight)"/><rect x="296" y="-10" width="110" height="72" fill="#5A5446" stroke="#2C2922"/><rect x="306" y="-10" width="100" height="58" fill="#1A0C08"/><ellipse cx="352" cy="20" rx="44" ry="30" fill="url(#pcfireglow)"/>'
    for a, x, y in ((-12, 350, 12), (9, 354, 24), (-4, 348, 36)):
        b += f'<g transform="rotate({a} {x} {y})"><rect x="{x-34}" y="{y-5}" width="68" height="10" rx="5" fill="#2A120A"/><path d="M{x-26} {y} L{x+22} {y}" stroke="#FF9A40" stroke-width="2.4" stroke-dasharray="9 5 4 6" stroke-linecap="round"/></g>'
    b += '<path d="M300 54 H396" stroke="#C9A15A" stroke-width="3" stroke-linecap="round"/>'
    # gramophone, top left: cabinet top, record, horn
    b += '<rect x="2" y="6" width="86" height="82" rx="3" fill="#000" opacity=".5" filter="url(#pcblur)"/><rect x="-4" y="-4" width="84" height="82" rx="3" fill="#4A2C16" stroke="#C9A15A" stroke-opacity=".5"/>'
    b += '<circle cx="38" cy="40" r="29" fill="#120C0C"/>' + ''.join(f'<circle cx="38" cy="40" r="{r}" fill="none" stroke="#fff" stroke-opacity=".12"/>' for r in (25, 21, 17, 13)) + '<circle cx="38" cy="40" r="9" fill="#9E2A2B"/><circle cx="38" cy="40" r="1.6" fill="#EBCB8B"/><path d="M70 10 L66 34 L50 46" fill="none" stroke="#C9A15A" stroke-width="2.6" stroke-linecap="round"/>'
    # drinks tray, lower left
    b += '<circle cx="38" cy="510" r="44" fill="#000" opacity=".5" filter="url(#pcblur)"/><circle cx="34" cy="504" r="40" fill="#8A6A30"/><circle cx="34" cy="504" r="36" fill="#3A2212" stroke="#EBCB8B" stroke-opacity=".6"/>'
    for x, y, r, c in ((22, 490, 11, '#1E3A2A'), (48, 492, 9, '#7A3A16'), (24, 520, 8, '#C88A3A'), (48, 520, 8, '#C88A3A')):
        b += f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="#F4EAD5" stroke-opacity=".5"/><circle cx="{x}" cy="{y}" r="{r*.45}" fill="#000" opacity=".35"/>'
    b += chair_top(195, 34, 0) + chair_top(30, 226, -90) + chair_top(360, 226, 90) + chair_top(195, 440, 180) + '</g>'
    b += f'<rect width="{PW}" height="{PH}" fill="url(#pcpool)"/>'
    BOT = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><rect x="5" y="8" width="14" height="11" rx="2.5"/><path d="M12 8V4.5M9.5 13v1.5M14.5 13v1.5"/></svg>'
    def seat(l, t, n, sc_, pct, cnt, bg, fg, inner, lead=''):
        c = f'<span class="cnt">{cnt}</span>' if cnt else ''
        return (f'<div class="seat" style="left:{l}px;top:{t}px">{lead}<div class="ring" style="background:conic-gradient(#C9A15A 0 {pct}%,#3A2A1C {pct}% 100%);box-shadow:0 4px 12px rgba(0,0,0,.6)"><div class="av" style="background:{bg};color:{fg}">{inner}</div>{c}</div>'
                f'<span class="plate" style="padding-right:9px"><span class="n">{n}</span><span class="sc">{sc_}</span></span></div>')
    crown = CROWN.replace('class="crown"', 'width="24" height="18" style="position:absolute;top:-16px;left:38px"')
    o = f'<div class="felt">{TABLECARD}{pile(1)}{CLAIM}</div>' + seat(145, 0, 'Ada', 6, 30, 5, '#2A181C', '#D9CBB0', BOT) + seat(-6, 186, 'Sanne', 8, 40, 3, '#2D4F5C', '#EFE3CC', 'S') + seat(296, 186, 'Max', 11, 55, 4, '#4B3A6B', '#EFE3CC', 'M', crown) + seat(145, 388, 'You', 9, 45, 0, '#C9A15A', '#1E1406', 'L')
    return screen('C · From above, with avatars', wrap(rid, b, defs_all(rid) + hb.extra_defs(rid)), o)

if __name__ == '__main__':
    setup(hb)
    os.makedirs(os.path.join(BASE, 'out'), exist_ok=True)
    for n, f in (('a', opt_a), ('b', opt_b), ('c', opt_c)):
        open(os.path.join(BASE, 'out', f'ph-opt-{n}.dc.html'), 'w').write(f())
    print('ok')
