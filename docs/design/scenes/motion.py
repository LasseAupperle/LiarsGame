"""Moving rooms. Every moving thing sits on its own small layer. One page holds all the levels; a class on .room picks one.
The parts that move are marked with lay() in the scene code, so the still and the moving pictures come from the same drawing.
Usage: python3 motion.py [urls.json]  ->  out/mo-<room>.dc.html (a room on a phone, with buttons for the level)
and, with the picture addresses of picker.py, out/mo-setting.dc.html (the setting, working, with all rooms)."""
import json, os, re, sys
import phone as ph, phone_rooms as pr, phone_game as pg, game_screen as gs
from phone_rooms import *  # noqa
from candle import candle, flame

CSS = '''
.room{--k:1;--beat:1.15s;--slow:1.7}.lv-lively{--k:2;--beat:.66s;--slow:1.1}
.lv-off *,.lv-light .band,.lv-light .band *:not(.lampglow),.lv-light .roll,.lv-light .passer{animation:none!important}
.room:not(.lv-lively) .swing:not(.drift){animation:none;will-change:auto}.lv-off *,.lv-light .band{will-change:auto!important}.room:not(.lv-lively) .trail{display:none}
.ly{position:absolute;display:block;overflow:visible;pointer-events:none}
.full{overflow:hidden}.mv{will-change:transform}.gl{position:absolute;border-radius:50%;pointer-events:none;will-change:opacity}
.flame{animation:flame 1.9s ease-in-out infinite}.flame.f1{animation-duration:2.3s;animation-delay:-.7s}.flame.f2{animation-duration:1.6s;animation-delay:-1.1s}
@keyframes flame{0%,100%{transform:scale(1,1) skewX(0)}18%{transform:scale(.93,1.1) skewX(-5deg)}33%{transform:scale(1.05,.92) skewX(3deg)}52%{transform:scale(.96,1.14) skewX(6deg)}70%{transform:scale(1.04,.95) skewX(-3deg)}86%{transform:scale(.97,1.07) skewX(-6deg)}}
.cglow{animation:cglow calc(2.7s*var(--slow)) ease-in-out infinite}
@keyframes cglow{0%,100%{opacity:.8}21%{opacity:1}38%{opacity:.7}57%{opacity:.96}76%{opacity:.76}90%{opacity:.92}}
.spots{animation:spots 9s ease-in-out infinite}@keyframes spots{0%,100%{opacity:.55}50%{opacity:1}}
.beam{animation:beam 13s ease-in-out infinite;transform-origin:var(--o)}.beam.b1{animation-duration:17s;animation-delay:-5s}
@keyframes beam{0%,100%{transform:rotate(-7deg)}50%{transform:rotate(7deg)}}
.pool{animation:cglow calc(2.3s*var(--slow)) ease-in-out infinite}.pool.p1{animation-duration:calc(2.9s*var(--slow));animation-delay:-1.2s}
.lampglow{animation:lampglow 6s ease-in-out infinite}.lampglow.l1{animation-duration:7.7s;animation-delay:-2.9s}.lampglow.feltglow{animation-duration:9.4s;animation-delay:-1.7s}@keyframes lampglow{0%,100%{opacity:.5}50%{opacity:1}}
.pluck,.hitl,.hitr,.hitl-arm,.hitr-arm,.keyl,.keyr,.nod,.lean,.sway{animation-timing-function:ease-in-out;animation-iteration-count:infinite}
/* everything loops over whole beats and starts together, so the band plays in time */
.pluck{animation-name:pluck;animation-duration:var(--beat)}
@keyframes pluck{0%{transform:rotate(calc(var(--k)*1.1deg));animation-timing-function:ease-out}22%{transform:rotate(calc(var(--k)*-1.1deg))}70%{transform:rotate(0deg)}100%{transform:rotate(calc(var(--k)*1.1deg))}}
.hitl{--s:-1deg;animation-name:hitl;animation-duration:calc(var(--beat)*2)}.hitr{--s:1deg;animation-name:hitr;animation-duration:calc(var(--beat)*2)}
.hitl-arm{--s:-1deg;animation-name:hitla;animation-duration:calc(var(--beat)*2)}.hitr-arm{--s:1deg;animation-name:hitra;animation-duration:calc(var(--beat)*2)}
@keyframes hitl{0%,100%{transform:rotate(calc(var(--s)*(5 + var(--k)*4)))}30%{transform:rotate(calc(var(--s)*(5 + var(--k)*3)))}42%{transform:rotate(calc(var(--s)*(6 + var(--k)*10)));animation-timing-function:ease-in}50%{transform:rotate(0deg);animation-timing-function:ease-out}58%{transform:rotate(calc(var(--s)*(5 + var(--k)*5)))}}
@keyframes hitla{0%,32%,60%,100%{transform:rotate(calc(var(--s)*var(--k)*1.2))}42%{transform:rotate(calc(var(--s)*var(--k)*3.4));animation-timing-function:ease-in}50%{transform:rotate(0deg)}}
@keyframes hitr{0%,100%{transform:rotate(0deg);animation-timing-function:ease-out}9%{transform:rotate(calc(var(--s)*(5 + var(--k)*4)))}28%{transform:rotate(calc(var(--s)*(5 + var(--k)*3)))}41%{transform:rotate(calc(var(--s)*(5 + var(--k)*8)));animation-timing-function:ease-in}50%{transform:rotate(0deg);animation-timing-function:ease-out}58%{transform:rotate(calc(var(--s)*(5 + var(--k)*4)))}74%{transform:rotate(calc(var(--s)*(5 + var(--k)*6)));animation-timing-function:ease-in}83.3%{transform:rotate(0deg);animation-timing-function:ease-out}91%{transform:rotate(calc(var(--s)*(5 + var(--k)*5)));animation-timing-function:ease-in}}
@keyframes hitra{0%,50%,83.3%,100%{transform:rotate(0deg)}40%{transform:rotate(calc(var(--s)*var(--k)*2.4));animation-timing-function:ease-in}72%{transform:rotate(calc(var(--s)*var(--k)*1.4));animation-timing-function:ease-in}}
.keyl{animation-name:keyl;animation-duration:calc(var(--beat)*4)}
@keyframes keyl{0%,16%,37.5%,56%,100%{transform:rotate(0deg)}30%{transform:rotate(calc(var(--k)*-2.2deg))}80%{transform:rotate(calc(var(--k)*-1.4deg))}94%{transform:rotate(calc(var(--k)*-2.4deg))}}
.keyr{animation-name:keyr;animation-duration:calc(var(--beat)*4)}
@keyframes keyr{0%,12.5%,25%,41.7%,50%,75%,87.5%,100%{transform:rotate(0deg)}6%{transform:rotate(calc(var(--k)*-1.5deg))}19%{transform:rotate(calc(var(--k)*-1.9deg))}36%{transform:rotate(calc(var(--k)*-1.6deg))}46%{transform:rotate(calc(var(--k)*-1.2deg))}66%{transform:rotate(calc(var(--k)*-2.4deg))}81%{transform:rotate(calc(var(--k)*-1.5deg))}94%{transform:rotate(calc(var(--k)*-1.8deg))}}
.n-bass{animation-name:nodb;animation-duration:calc(var(--beat)*4);animation-delay:calc(var(--beat)*-1.3)}@keyframes nodb{0%,100%{transform:rotate(calc(var(--k)*-.6deg))}50%{transform:rotate(calc(var(--k)*1.2deg))}}
.n-pno{animation-name:nodp;animation-duration:calc(var(--beat)*8);animation-delay:calc(var(--beat)*-3)}@keyframes nodp{0%,100%{transform:rotate(calc(var(--k)*-1deg))}35%{transform:rotate(calc(var(--k)*2deg))}60%{transform:rotate(calc(var(--k)*.6deg))}}
.n-drum{animation-name:nodd;animation-duration:calc(var(--beat)*2)}@keyframes nodd{0%,40%,70%,100%{transform:translateY(0)}52%{transform:translateY(calc(var(--k)*.8px))}}
.lean{animation-name:lean;animation-duration:calc(var(--beat)*8);animation-delay:calc(var(--beat)*-2)}@keyframes lean{0%,100%{transform:rotate(calc(var(--k)*-.6deg))}50%{transform:rotate(calc(var(--k)*.9deg))}}
.sway{animation-name:sway;animation-duration:calc(var(--beat)*8)}@keyframes sway{0%,100%{transform:rotate(calc(var(--k)*-.4deg))}45%{transform:rotate(calc(var(--k)*.45deg))}}
/* people in the other rooms: heads tilt a little, arms turn at the elbow, folded arms rise with the breath */
.polish,.breath,.sip,.tray{animation-timing-function:ease-in-out;animation-iteration-count:infinite}
.polish{animation-name:polish;animation-duration:calc(var(--beat)*1.6)}.lv-lively .polish{animation-duration:calc(var(--beat)*2.6)}
@keyframes polish{0%,100%{transform:rotate(calc(var(--k)*-1.6deg))}50%{transform:rotate(calc(var(--k)*3.2deg))}}
.h-bar{animation-name:hbar;animation-duration:calc(var(--beat)*9)}
@keyframes hbar{0%,12%,100%{transform:rotate(calc(var(--k)*-.7deg)) translateY(calc(var(--k)*.45px))}24%,58%{transform:rotate(calc(var(--k)*1.4deg)) translateY(0)}74%{transform:rotate(calc(var(--k)*-.7deg)) translateY(calc(var(--k)*.45px))}}
.breath{animation-name:breath;animation-duration:5.4s}@keyframes breath{0%,100%{transform:translateY(0)}45%{transform:translateY(calc(var(--k)*-.7px))}}
.h-door{animation-name:hdoor;animation-duration:calc(var(--beat)*11)}
@keyframes hdoor{0%,30%,100%{transform:rotate(0deg)}40%,62%{transform:rotate(calc(var(--k)*-1.7deg))}76%,88%{transform:rotate(calc(var(--k)*1.1deg))}}
/* speakeasy: an old bulb above the door, someone passing behind the peephole */
.bulb{will-change:opacity!important;animation:bulb 9s linear infinite}
@keyframes bulb{0%,7%,12.5%,17%,58%,63%,100%{opacity:1}9%{opacity:.62}10.5%{opacity:.9}14%{opacity:.7}30%{opacity:.9}44%{opacity:1}60%{opacity:.74}80%{opacity:.88}}
.bulb.glass{animation-name:glass}@keyframes glass{0%,7%,12.5%,17%,58%,63%,100%{opacity:1}9%{opacity:.72}10.5%{opacity:.93}14%{opacity:.78}30%{opacity:.95}44%{opacity:1}60%{opacity:.8}80%{opacity:.93}}
.passer{animation:passer 13s linear infinite}@keyframes passer{0%,34%{transform:translateX(0)}52%,100%{transform:translateX(var(--w))}}
/* night train: the landscape rolls past, the nearer the faster; the car rocks */
.roll{animation:roll var(--t) linear infinite}@keyframes roll{to{transform:translateX(-50%)}}
.far{--t:54s}.near{--t:17s}.streak{--t:3.4s}.poles{--t:5.6s}.lv-lively .far{--t:30s}.lv-lively .near{--t:9s}.lv-lively .streak{--t:1.7s}.lv-lively .poles{--t:3s}
.drapes{animation:drapes 3.7s ease-in-out infinite}@keyframes drapes{0%,100%{transform:skewX(calc(var(--k)*-.35deg))}37%{transform:skewX(calc(var(--k)*.4deg))}58%{transform:skewX(calc(var(--k)*.05deg))}76%{transform:skewX(calc(var(--k)*.3deg))}}
.balance{animation:balance 4.4s ease-in-out infinite}@keyframes balance{0%,100%{transform:rotate(calc(var(--k)*-.35deg))}50%{transform:rotate(calc(var(--k)*.35deg))}}
.tray{animation-name:tray;animation-duration:4.4s}@keyframes tray{0%,100%{transform:rotate(calc(var(--k)*.8deg))}50%{transform:rotate(calc(var(--k)*-.6deg))}}
.h-wait{animation-name:hwait;animation-duration:8.8s}@keyframes hwait{0%,100%{transform:rotate(calc(var(--k)*.5deg))}30%,48%{transform:rotate(calc(var(--k)*-1.6deg))}70%{transform:rotate(calc(var(--k)*.4deg))}}
.h-suit{animation-name:hsuit;animation-duration:9.6s}@keyframes hsuit{0%,22%,100%{transform:rotate(0deg)}36%,60%{transform:rotate(calc(var(--k)*1.9deg)) translateY(calc(var(--k)*.4px))}78%{transform:rotate(calc(var(--k)*-.8deg))}}
.sip.s-suit{animation-duration:calc(var(--beat)*11);animation-delay:calc(var(--beat)*-4)}
/* herringbone lounge: the fire, the record on the gramophone and the woman beside it, in time with the music */
.tongue{--d:1.3s;animation:lick calc(var(--d)*var(--slow)) ease-in-out infinite}.tongue.t1{--d:1.7s;animation-delay:-.6s}.tongue.t2{--d:1.1s;animation-delay:-.3s}.tongue.t3{--d:1.9s;animation-delay:-1.2s}.tongue.t4{--d:1.5s;animation-delay:-.9s}
@keyframes lick{0%,100%{transform:scale(1,1) skewX(0)}22%{transform:scale(.94,1.08) skewX(-4deg)}41%{transform:scale(1.05,.88) skewX(3deg)}60%{transform:scale(.92,1.11) skewX(5deg)}80%{transform:scale(1.03,.93) skewX(-3deg)}}
.fglow{will-change:opacity!important;animation:cglow calc(2.1s*var(--slow)) ease-in-out infinite}
.room:not(.lv-lively) .spark{animation:none}.spark{animation:spark 2.6s ease-out infinite}.spark.k1{animation-duration:3.4s;animation-delay:-1.4s}.spark.k2{animation-duration:2.2s;animation-delay:-.7s}.spark.k3{animation-duration:3.9s;animation-delay:-2.5s}
.spark.k0{--x:7px}.spark.k1{--x:-9px}.spark.k2{--x:3px}.spark.k3{--x:-4px}
@keyframes spark{0%,25%{transform:translate(0,0);opacity:0}32%{opacity:1}60%{transform:translate(calc(var(--rise,1)*var(--x)*-.4),calc(var(--rise,1)*-26px));opacity:.8}100%{transform:translate(calc(var(--rise,1)*var(--x)),calc(var(--rise,1)*-60px));opacity:0}}
.spin{animation:spin 2.4s linear infinite}@keyframes spin{to{transform:rotate(-360deg)}}/* the record is drawn with its y axis upwards: this is clockwise */
.dance{animation:dance calc(var(--beat)*4) ease-in-out infinite}@keyframes dance{0%,100%{transform:rotate(calc(var(--k)*-.6deg))}50%{transform:rotate(calc(var(--k)*.6deg))}}
.h-flap{animation-name:hflap;animation-duration:calc(var(--beat)*4)}@keyframes hflap{0%,100%{transform:rotate(calc(var(--k)*-1.5deg))}25%,75%{transform:rotate(0deg) translateY(calc(var(--k)*.5px))}50%{transform:rotate(calc(var(--k)*1.5deg))}}
.sip{animation-name:sip;animation-duration:calc(var(--beat)*8)}@keyframes sip{0%,100%{transform:rotate(calc(var(--k)*-1.2deg))}50%{transform:rotate(calc(var(--k)*1.4deg))}}
.wallglow{will-change:opacity!important;animation:wallglow 5.6s ease-in-out infinite}.wallglow.g3{animation-duration:4.7s;animation-delay:-3.1s}.wallglow.w1{animation-duration:6.7s;animation-delay:-2.3s}.wallglow.w2{animation-duration:7.9s;animation-delay:-5.2s}.wallglow.g2{animation-duration:7.3s;animation-delay:-4.4s}.wallglow.g1{animation-duration:4.1s;animation-delay:-1.3s}
@keyframes wallglow{0%,100%{opacity:1}28%{opacity:.76}42%{opacity:.94}63%{opacity:.7}81%{opacity:.97}}
.shades{position:absolute;inset:0;opacity:.58}
.swing{animation:swing 7s ease-in-out infinite;transform-origin:var(--o)}.swing.l1{animation-duration:7.8s;animation-delay:-3s}@keyframes swing{0%,100%{transform:rotate(calc(var(--k)*-.275deg))}50%{transform:rotate(calc(var(--k)*.275deg))}}
/* in the train both lamps rock with the car */
.swing.drift{animation-duration:4.4s;animation-delay:0s}.swing.drift.l1{animation-delay:-.25s}
.wisp{animation:wisp 5.2s ease-in-out infinite;transform-origin:50% 100%}.wisp.w1{animation-duration:6.8s;animation-delay:-2.1s}
@keyframes wisp{0%,100%{transform:scaleX(1) skewX(-3deg)}50%{transform:scaleX(.5) skewX(5deg)}}
.puff{animation:puff 4.8s linear infinite}.puff.q1{animation-delay:-1.6s}.puff.q2{animation-delay:-3.2s}
@keyframes puff{0%{transform:translate(0,0) scale(.35);opacity:0}15%{opacity:1}55%{transform:translate(3px,-46px) scale(.8);opacity:.8}100%{transform:translate(-2px,-92px) scale(1.3);opacity:0}}
.trail{-webkit-mask-image:linear-gradient(transparent,#000 45%);mask-image:linear-gradient(transparent,#000 45%)}
/* standing still, the lights rest half way, as in the still pictures */
.lv-off .gl{opacity:.55}.lv-off .lampglow{opacity:0}.lv-off .beam{opacity:.5}
.still,.rmo{display:none}
@media (prefers-reduced-motion:reduce){.room *{animation:none!important}.gl{opacity:.55}.room .lampglow{opacity:0}.beam{opacity:.5}.trail,.dyn{display:none}.rmo{display:block}.still{display:block;position:absolute;left:40px;top:1046px;font:12px 'DM Sans',sans-serif;color:#EFE3CC}}
'''

def snap(box):
    """Layers start and end on whole css pixels, or the browser shifts them a little against what is behind them."""
    u = 3 if K == 1.5 else 1
    return [u * math.floor(v / u) for v in box[:2]] + [u * math.ceil(v / u) for v in box[2:]]

def layer(svg, box=None, cls='', style=''):
    x0, y0, x1, y1 = snap(box) if box else (0, 0, PW, PH)
    cls += '' if box else ' full'
    return (f'<svg class="ly {cls}" viewBox="{x0} {y0} {x1 - x0} {y1 - y0}" width="{(x1 - x0) / K:.2f}" height="{(y1 - y0) / K:.2f}" '
            f'style="left:{x0 / K:.2f}px;top:{y0 / K:.2f}px;{style}" aria-hidden="true">{svg}</svg>')

def glow(x, y, r, colour, cls):
    return f'<div class="gl {cls}" style="left:{(x - r) / K:.1f}px;top:{(y - r) / K:.1f}px;width:{2 * r / K:.1f}px;height:{2 * r / K:.1f}px;background:radial-gradient(closest-side,{colour},transparent)"></div>'

def wisps(tip, height=150, wide=52):
    """Two thin trails of smoke that stay on the tip and curl more the higher they get."""
    tx, ty = tip
    out = ''
    for i, (turns, amp, o, sw) in enumerate(((1.35, .8, .5, 3.2), (1.8, .6, .34, 2.4))):
        pts = [(26 * amp * (t / 40) ** 1.25 * math.sin(2 * math.pi * turns * (t / 40) ** .85 + i * .9 * t / 40), -height * t / 40) for t in range(41)]
        d = 'M' + ' L'.join(f'{a + wide:.1f} {b + height:.1f}' for a, b in pts)
        out += (f'<svg class="ly wisp w{i}" viewBox="0 0 {wide * 2} {height}" width="{wide * 2 / K:.1f}" height="{height / K:.1f}" style="left:0;top:0" aria-hidden="true">'
                f'<path d="{d}" fill="none" stroke="#D8CCC0" stroke-opacity="{o * .35:.2f}" stroke-width="{sw * 2.6}" stroke-linecap="round" vector-effect="non-scaling-stroke"/><path d="{d}" fill="none" stroke="#E8DED2" stroke-opacity="{o}" stroke-width="{sw * .5}" stroke-linecap="round" vector-effect="non-scaling-stroke"/></svg>')
    out += ''.join(f'<div class="gl puff q{i}" style="left:{wide / K - 6:.1f}px;top:{height / K - 12:.1f}px;width:12px;height:20px;background:radial-gradient(closest-side,rgba(232,222,210,.34),transparent)"></div>' for i in range(3))      # these make it rise
    return f'<div class="ly trail" style="left:{(tx - wide) / K:.1f}px;top:{(ty - height) / K:.1f}px;width:{wide * 2 / K:.1f}px;height:{height / K:.1f}px">{out}</div>'

def beams(cam, rid):
    """Two stage lights hanging above the picture; they sweep over the curtain behind the band."""
    out = ''
    for i, (x, w, c, o) in enumerate(((150, 120, '#FFCF8A', .28), (430, 130, '#E88AA0', .24))):
        end = cam.pt(0, .5, 4.2)[1]
        svg = (f'<defs><linearGradient id="{rid}beam{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c}" stop-opacity="{o}"/><stop offset=".6" stop-color="{c}" stop-opacity="{o*.6:.2f}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></linearGradient>'
               f'<filter id="{rid}bb{i}" x="-40%" y="-10%" width="180%" height="120%"><feGaussianBlur stdDeviation="12"/></filter></defs>'
               f'<path d="M{x - 14} -60 L{x + 14} -60 L{x + w} {end:.0f} L{x - w} {end:.0f}Z" fill="url(#{rid}beam{i})" filter="url(#{rid}bb{i})"/>')
        out += layer(svg, (x - w - 60, -60, x + w + 60, end + 40), f'mv beam b{i}', f'--o:{(w + 60) / K:.0f}px -80px')
    return out

def flames(svg):
    """Let the candle flames and the glow around them live; the candles themselves stay put."""
    n = iter(range(99))
    def one(m):
        x, y = float(m[2]), float(m[3]) + 6.8                                  # foot of the flame
        return f'<g transform="translate({x:.1f} {y:.1f})"><g class="flame f{next(n) % 3}"><g transform="translate({-x:.1f} {-y:.1f})">{m[0]}</g></g></g>'
    svg, k = re.subn(r'(<path d="M([\d.]+) ([\d.]+) Q[^"]*" fill="#FFD48A"/>)<ellipse [^>]*/>', one, svg)
    assert k, 'no flames found'
    return re.sub(r'(<circle [^>]*fill="url\(#\w+candle\)")', r'\1 class="cglow"', svg)

def jazz(rid='mj'):
    """everything in the room"""
    cam = camera()
    parts, d = pr.jazz_parts(cam, rid)
    out, body = [], ''
    foot = {'bassist': cam.pt(-1.36, .22, 3.6)}
    for n, svg, box in parts:
        if n.startswith('shadow-'):                                            # no blur (redone every frame) and only the movements you can see on the curtain
            svg = re.sub(r' filter="url\(#\w+softsh\)"', '', svg)
            svg = re.sub(r' class="(?:nod [\w-]+|pluck|hit[lr](?:-arm)?|keyl|keyr)"', '', svg)
        if n == 'shadow-drummer': out.append('<div class="shades band">')
        if n == 'stage': out.append('</div>')
        if n == 'haze': out += [layer(svg, None, 'mv spots'), beams(cam, rid)]
        elif n == 'candles':
            c = re.search(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="([\d.]+)"', svg)
            x, y, r = map(float, c.groups()); out.append(layer(flames(svg), (x - r, y - r, x + r, y + r)))
        else:
            who = n.replace('shadow-', '')
            if who in foot:
                (x0, y0), (fx, fy) = snap(box)[:2], foot[who]
                out.append(layer(svg, box, 'mv sway band', f'transform-origin:{(fx - x0) / K:.1f}px {(fy - y0) / K:.1f}px'))
            else: out.append(layer(svg, box, 'band' if box else ''))
        body += svg
    front, lights, tip = pr.jazz_table(cam, rid)
    return assemble(cam, rid, out, body, defs_all(rid) + d, front, tip, lights)

def assemble(cam, rid, out, body, d, front, tip=None, lights=(), lampfn=None, below=.92, drift=''):
    """Table, players, lamps and you over a moving room: the same in all rooms. Returns everything in the room.
    below: where the glow sits under the shade (0 = the shade itself is lit from inside); drift: classes for the hanging lamps that already move in Calm."""
    front += gs.zones(cam, rid, gs.first())                                    # the cards on the felt, as on the game screen
    out.append(layer(front)); body += front
    tx, ty = cam.pt(0, TY, 0); u = cam.scale(0, TY, 0)
    out.append(f'<div class="gl lampglow feltglow" style="left:{(tx - u*.95) / K:.1f}px;top:{(ty - u*.5) / K:.1f}px;width:{u*1.9 / K:.1f}px;height:{u / K:.1f}px;background:radial-gradient(closest-side,rgba(255,206,140,.13),transparent)"></div>')
    for i, (x, y) in enumerate(lights):
        v = cam.scale(1.03, TY, .1); inward = 1 if i == 0 else -1
        out.append(f'<div class="gl pool p{i}" style="left:{(x + inward*v*.12 - v*.42) / K:.1f}px;top:{(y - v*.12) / K:.1f}px;width:{v*.84 / K:.1f}px;height:{v*.5 / K:.1f}px;background:radial-gradient(closest-side,rgba(255,170,80,.34),transparent)"></div>')
        out.append(glow(x, y - v * .05, v * .26, 'rgba(255,190,100,.5)', f'pool p{i}'))
        out.append(layer(flame(x, y, v, i + 1), (x - 20, y - 40, x + 20, y + 6)))
    if tip: out.append(wisps(tip))
    for i, l in enumerate(LAMPS):
        x, y = cam.pt(*l); s = lamp(cam, rid, *l, fn=lampfn); body += s; r = cam.scale(*l) * .3
        g = glow(x, y + r * below, r, 'rgba(255,214,140,.42)', f'lampglow l{i}')
        box = (x - 150, 0, x + 150, y + 150)
        out.append(f'<div class="ly mv swing {drift} l{i}" style="left:{(x - 150) / K:.1f}px;top:0;width:{300 / K:.0f}px;height:{(y + 150) / K:.1f}px;--o:{150 / K:.0f}px -160px">'
                   f'<div style="position:absolute;left:{(150 - x) / K:.1f}px;top:0">{g}{layer(s, box)}</div></div>')
    top = f'<rect width="{PW}" height="{PH}" fill="url(#{rid}grade)"/>' + you_and_chair(cam, rid) + f'<rect width="{PW}" height="{PH}" fill="url(#{rid}vig)"/>'
    out.append(layer(top)); body += top
    miss = set(re.findall(r'url\(#([^)]+)\)', body)) - set(re.findall(r'id="([^"]+)"', body + d))
    assert not miss, f'{rid}: no definition for {sorted(miss)}'
    seen = set()                                                               # each definition once
    d = re.sub(r'<(linearGradient|radialGradient|filter|clipPath|pattern|mask) id="([^"]+)".*?</\1>', lambda m: '' if m[2] in seen else (seen.add(m[2]) or m[0]), d, flags=re.S)
    room = f'<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>{d}</defs></svg>' + ''.join(out)
    return room

def moving(svg):
    """The parts marked with lay() on layers of their own, everything between them on still ones."""
    out = []
    for cls, q, box, o in pieces(svg):
        if cls is None: out.append(layer(q)); continue
        if cls == 'html': out.append(q); continue                              # page code around the layers that follow
        x0, y0, x1, y1 = snap(box or (0, 0, PW, PH))
        if cls == 'candles': out.append(layer(flames(q), box)); continue
        if cls == 'smoke': out.append(wisps(o)); continue
        if cls == 'felt':
            out.append(f'<div class="gl lampglow feltglow" style="left:{x0 / K:.0f}px;top:{y0 / K:.0f}px;width:{(x1 - x0) / K:.0f}px;height:{(y1 - y0) / K:.0f}px;background:radial-gradient(closest-side,rgba(255,206,140,.13),transparent)"></div>'); continue
        if cls.startswith('lamp '):                                            # lamp and light swing together
            r = 58; g = f'<div class="gl lampglow {cls[5:7]}" style="left:{(o[0] - r - x0) / K:.1f}px;top:{(o[1] - r*.1 - y0) / K:.1f}px;width:{2*r / K:.0f}px;height:{2*r / K:.0f}px;background:radial-gradient(closest-side,rgba(255,214,140,.34),transparent)"></div>'
            out.append(f'<div class="ly mv swing {cls[5:]}" style="left:{x0 / K:.1f}px;top:{y0 / K:.1f}px;width:{(x1 - x0) / K:.1f}px;height:{(y1 - y0) / K:.1f}px;--o:{(o[0] - x0) / K:.1f}px -120px">{g}'
                       + layer(q, box).replace(f'left:{x0 / K:.2f}px;top:{y0 / K:.2f}px', 'left:0;top:0', 1) + '</div>'); continue
        out.append(layer(q, box, 'mv ' + cls, f'transform-origin:{(o[0] - x0) / K:.1f}px {(o[1] - y0) / K:.1f}px' if o else ''))
    return out

def speakeasy(rid='ms'):
    cam = camera(); room, d, fn, front = pr.speakeasy(cam, rid)
    return assemble(cam, rid, moving(room), unlay(room), d, front, pr.with_ashtray(cam, rid)[1], lampfn=fn)

def train(rid='mt'):
    cam = camera(); room, d, fn = pr.train(cam, rid)
    room = re.sub(r'<!--win--><g [^>]*>|</g><!--/win-->', '', room)            # the wall around the windows covers the rest of the landscape
    return assemble(cam, rid, moving(room), unlay(room), d, players_table(cam, rid, LAMPS, chairs=True, props=PROPS, lampfn=ph.NO_LAMPS), lampfn=fn, below=-.12, drift='drift band')

def herringbone(rid='mh'):
    cam = camera(); room, d, fn = pr.herringbone(cam, rid)
    return assemble(cam, rid, moving(room), unlay(room), d, players_table(cam, rid, LAMPS, chairs=True, props=PROPS, lampfn=ph.NO_LAMPS), lampfn=fn)

SHORT = {'jazz': 'Jazz club', 'speakeasy': 'Speakeasy', 'train': 'Night train', 'herringbone': 'Herringbone'}
MOVING = {'jazz': ('Jazz club', jazz), 'speakeasy': ('Speakeasy back room', speakeasy), 'train': ('Night train', train), 'herringbone': ('Herringbone lounge', herringbone)}

STILL = '<div class="still">Your device asks for less motion, so this stands still.</div>'

HELP = {'off': ('Off', 'Nothing moves.'), 'light': ('Lights', 'Only the lights move.'), 'calm': ('Calm', 'Lights, and small, slow movements.'), 'lively': ('Lively', 'Bigger and faster movements.')}
SEG = ('<div class="sg" role="group" aria-label="Background motion"><sc-for list="{{ levels }}" as="l" hint-placeholder-count="4"><button class="{{ l.on }}" aria-pressed="{{ l.pressed }}" onClick="{{ l.pick }}">{{ l.name }}</button></sc-for></div>')
JS = """  constructor(props) { super(props); this.state = { lv: 'calm', rm: 'jazz' }; }
  renderVals() {
    const { lv, rm } = this.state || { lv: 'calm', rm: 'jazz' };
    const L = %s, R = %s;
    const row = (list, now, key) => Object.keys(list).map((id) => ({ id, name: list[id][0], img: list[id][1], on: id === now ? 'cur' : '', pressed: id === now ? 'true' : 'false', pick: () => this.setState({ [key]: id }) }));
    return { lv, rm, help: L[lv][1], levels: row(L, lv, 'lv'), rooms: row(R, rm, 'rm') };
  }
"""

def live(html, css, js):
    """Give a screen the moving css and the buttons that pick a level."""
    old = '  renderVals() {\n    return {};\n  }\n'
    assert html.count(old) == 1
    html = html.replace('</style>', CSS + css + '</style>', 1).replace('<div class="ph">', STILL + '<div class="ph">', 1)
    return html.replace(old, js)

def game(cap, *rooms):
    """The phone game screen (moment 1) in a moving room."""
    m = gs.first(); pg.seats(m)
    return pg.page(cap, pg.phone(camera(), m, pg.MINE, svg=''.join(r() if callable(r) else r for r in rooms)))

def board(key):
    """One room on a phone, with the four levels under it."""
    name, fn = MOVING[key]
    html = game(name, fn).replace('<div class="room">', '<div class="room lv-{{ lv }}">', 1)
    end = '</div></div>\n</x-dc>'; assert html.count(end) == 1
    html = html.replace(end, '</div><div class="under">' + SEG + '<div class="hp">{{ help }}</div></div></div>\n</x-dc>').replace('"height":960', '"height":1070')
    return live(html, SET_CSS, JS % (json.dumps(HELP), '{}'))

# ---------------------------------------------------------------- the setting
SET_CSS = '''
.pair{display:flex;gap:70px;align-items:flex-start;background:#0C0607;padding-right:40px;width:1330px;box-sizing:border-box}
.pair .bd0{flex:none}
.sheet{position:absolute;left:0;right:0;bottom:0;z-index:6;background:#1F1215;border-top:1px solid #C9A15A;border-radius:18px 18px 0 0;padding:10px 18px 22px;display:flex;flex-direction:column;gap:12px;box-shadow:0 -18px 40px rgba(0,0,0,.6);box-sizing:border-box}
.grab{width:40px;height:4px;border-radius:2px;background:rgba(239,227,204,.3);align-self:center}
.hh{margin:0;font-family:'Playfair Display',serif;font-style:italic;font-weight:700;color:#EBCB8B}
.sg{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:4px;padding:4px;border:1px solid rgba(201,161,90,.35);border-radius:8px;background:#140B0D}
.sg button{height:44px;border-radius:5px;border:0;background:transparent;color:#D9CBB0;font:600 14px 'DM Sans',sans-serif;cursor:pointer;padding:0}
.sg button.cur{background:#C9A15A;color:#1E1406}
.sg button:focus-visible{outline:2px solid #EBCB8B;outline-offset:2px}
.bd0:has(.under){height:1070px}.under{margin-top:14px;display:flex;flex-direction:column;gap:8px;width:390px}
.lb{font-size:15px;font-weight:600;color:#EFE3CC}.hp{font-size:13px;line-height:1.45;color:#BBA98E}
.ths{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}.ths button{padding:0;border:0;background:none;cursor:pointer;font-family:inherit}.ths button:focus-visible{outline:2px solid #EBCB8B;outline-offset:3px}.ths span{display:block;font-size:12px;font-weight:600;text-align:center;margin-top:6px;color:#EFE3CC}
.ths img{display:block;width:100%;height:86px;box-sizing:border-box;object-fit:cover;object-position:50% 0;border-radius:8px;border:1.5px solid rgba(201,161,90,.35)}
.ths .cur img{border-color:#EBCB8B;box-shadow:0 0 0 2px #EBCB8B}
.win{margin-top:18px;flex:1;min-width:0;height:470px;background:#1F1215;border:1px solid #C9A15A;outline:1px solid rgba(201,161,90,.3);outline-offset:6px;display:grid;grid-template-columns:190px minmax(0,1fr);font-family:'DM Sans',sans-serif;box-sizing:border-box}
.tabs{border-right:1px solid rgba(201,161,90,.3);padding:24px 12px;display:flex;flex-direction:column;gap:4px}
.tabs span{padding:12px 14px;font-size:15px;font-weight:600;color:#D9CBB0;border-radius:5px;border-left:3px solid transparent}
.tabs .cur{background:rgba(201,161,90,.18);color:#EBCB8B;border-left-color:#C9A15A}
.st{padding:14px 0 18px;border-bottom:1px solid rgba(201,161,90,.18);display:flex;flex-direction:column;gap:10px}
'''

def setting(urls):
    U = json.load(open(urls))
    html = game('In the “Your room” window', *[lambda k=k, fn=fn: f'<div class="rm rm-{k}">{fn()}</div>' for k, (_, fn) in MOVING.items()])
    seg = SEG
    ths = '<sc-for list="{{ rooms }}" as="r" hint-placeholder-count="4"><button class="{{ r.on }}" aria-pressed="{{ r.pressed }}" onClick="{{ r.pick }}"><img src="{{ r.img }}" alt=""><span>{{ r.name }}</span></button></sc-for>'
    sheet = (f'<div class="sheet"><h2 class="hh" style="font-size:24px;margin-top:14px">Your room</h2><div class="ths">{ths}</div>'
             f'<div class="lb" style="margin-top:4px">Background motion</div>{seg}<div class="hp dyn">{{{{ help }}}}</div><div class="hp rmo">Stands still because Reduce motion is on.</div></div>')
    win = (f'<div class="win"><div class="tabs"><h2 class="hh" style="font-size:26px;padding:0 14px 12px">Settings</h2><span class="cur">Display</span><span>Sound</span><span>Accessibility</span><span>Controls</span></div>'
           f'<div style="padding:26px 28px"><h3 class="hh" style="font-size:22px;color:#EFE3CC">Display</h3>'
           f'<div class="st"><div class="lb">Background motion</div>{seg}<div class="hp dyn">{{{{ help }}}}</div><div class="hp rmo">Stands still because Reduce motion is on.</div><div class="hp">Only on your screen, in every room. If “Reduce motion” is on (under Accessibility), the background always stands still.</div></div>'
           f'<div class="st" style="border:0"><div class="lb">Table</div><div class="sg" style="grid-template-columns:1fr 1fr"><button class="cur">Whole table</button><button>Compact</button></div></div>'
           '</div></div>')
    a = '</div></div>\n</x-dc>'
    assert html.count(a) == 1
    html = html.replace(a, sheet + '</div></div><div style="flex:1;min-width:0;padding-top:40px"><div class="cap" style="position:static">In the settings window</div>' + win + '</div></div>\n</x-dc>')
    html = html.replace('<div class="bd0">', '<div class="pair"><div class="bd0">', 1).replace('<div class="room">', '<div class="room lv-{{ lv }} r-{{ rm }}">', 1).replace('"width":470', '"width":1330')
    css = '.rm{display:none}' + ','.join(f'.r-{k} .rm-{k}' for k in MOVING) + '{display:contents}'
    return live(html, SET_CSS + css, JS % (json.dumps(HELP), json.dumps({k: [SHORT[k], U['room-' + k]] for k in MOVING})))

if __name__ == '__main__':
    setup(hb, sp, tr, jb)
    save = lambda n, h: open(os.path.join(BASE, 'out', n + '.dc.html'), 'w').write(h)
    for k in MOVING:
        save('mo-' + k, board(k))
    if len(sys.argv) > 1:
        save('mo-setting', setting(sys.argv[1]))
    print('ok')
