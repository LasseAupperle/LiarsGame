"""Moving rooms on the desktop: the drawings of final_page.py, with the levels and the css of motion.py.
Usage: python3 desktop_motion.py  ->  out/md-<room>.dc.html"""
import json, os, re, sys
import final_page as fp
import motion as mo
from scene import *  # noqa

mo.PW, mo.PH, mo.K = W, H, 1                                                    # drawn at the size it is shown

CSS = '''
.room{position:absolute;inset:0;overflow:hidden}.board{height:1010px}
/* the figures are smaller than on the phone and the windows show more: less travel, a longer way for the landscape */
.desk .far{--t:135s}.desk .near{--t:42s}.desk .streak{--t:8.5s}.desk .poles{--t:14s}
.desk.lv-lively .far{--t:75s}.desk.lv-lively .near{--t:23s}.desk.lv-lively .streak{--t:4.4s}.desk.lv-lively .poles{--t:7.6s}
.desk .trail{transform:scale(.42);transform-origin:50% 100%}
.desk .shades{opacity:.5}.desk.lv-off .beam{opacity:0}
.butler{--k:.5}.lv-lively .butler{--k:1.1}
.desk .spark{--rise:.45}
.neon{will-change:opacity!important;animation:neon 11s linear infinite}
@keyframes neon{0%,18%,21.5%,55%,57%,59%,100%{opacity:1}19%{opacity:.62}20%{opacity:.95}20.6%{opacity:.7}56%{opacity:.8}58%{opacity:.86}80%{opacity:.94}}
.curl{animation:curl 9s ease-in-out infinite}@keyframes curl{0%,100%{transform:skewX(calc(var(--k)*-1.6deg))}38%{transform:skewX(calc(var(--k)*1.2deg)) scaleY(1.04)}70%{transform:skewX(calc(var(--k)*-.3deg)) scaleY(.98)}}
/* no music in the train and the speakeasy */
.r-train .h-flap{animation-duration:8.3s}.r-speakeasy .h-flap{animation-duration:7.6s}
.foots{will-change:opacity!important;animation:foots 5.2s ease-in-out infinite}@keyframes foots{0%,100%{opacity:1}35%{opacity:.78}60%{opacity:.95}78%{opacity:.82}}
.dust{animation:dust 21s ease-in-out infinite}@keyframes dust{0%,100%{transform:translate(0,0)}30%{transform:translate(calc(var(--k)*5px),calc(var(--k)*-6px))}65%{transform:translate(calc(var(--k)*-4px),calc(var(--k)*-9px))}}
.under{position:absolute;left:40px;top:892px;margin:0;display:grid;grid-template-columns:auto 400px 1fr;gap:18px;align-items:center;width:1280px}
.still{position:static!important}
@media (prefers-reduced-motion:reduce){.desk .beam{opacity:0}}
'''

def stage_beams(rid):
    """Two stage lights that sweep over the curtain behind the band."""
    out = ''
    for i, (x, w, c, o) in enumerate(((330, 74, '#FFCF8A', .2), (590, 80, '#E88AA0', .17))):
        svg = (f'<defs><linearGradient id="{rid}beam{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c}" stop-opacity="{o}"/><stop offset=".6" stop-color="{c}" stop-opacity="{o*.6:.2f}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></linearGradient>'
               f'<filter id="{rid}bb{i}" x="-40%" y="-10%" width="180%" height="120%"><feGaussianBlur stdDeviation="9"/></filter></defs>'
               f'<path d="M{x - 9} -40 L{x + 9} -40 L{x + w} 218 L{x - w} 218Z" fill="url(#{rid}beam{i})" filter="url(#{rid}bb{i})"/>')
        out += mo.layer(svg, (x - w - 40, -40, x + w + 40, 246), f'mv beam b{i}', f'--o:{w + 40}px -60px')
    return out

ROOMS = {'jazz': ('Jazz club', None, 'r9'), 'speakeasy': ('Speakeasy back room', 'speakeasy', 'fs'), 'train': ('Night train', 'train', 'ft'), 'herringbone': ('Herringbone lounge', 'herringbone', 'fh')}

def board(key):
    name, mod, rid = ROOMS[key]
    html = fp.build(mod, name, rid) if mod else fp.jazz(os.path.join(fp.BASE, 'source', 'fd-jazz-r9.dc.html'), live=True)
    a = html.index('<svg class="scene"'); a1 = html.index('>', a) + 1; b = html.index('url(#' + rid + 'vig)"/></svg>', a) + len('url(#' + rid + 'vig)"/>')
    body = html[a1:b]
    ds = []
    body = re.sub(r'<defs>(.*?)</defs>', lambda m: ds.append(m[1]) or '', body, flags=re.S)          # all definitions in one place, for every layer
    if key == 'train':
        body = re.sub(r'<!--win--><g [^>]*>|</g><!--/win-->', '', body)       # the wall around the windows covers the rest of the landscape
        body = re.sub(r'<!--lay lamp (l\d)\|', r'<!--lay lamp \1 drift band|', body)
    for cls, q, *_ in pieces(body):
        n = len(re.findall(r'<(?:g|svg|text|linearGradient|clipPath|filter)\b[^>]*(?<!/)>', q)) - len(re.findall(r'</(?:g|svg|text|linearGradient|clipPath|filter)>', q))
        assert cls == 'html' or n == 0, f'{key}: a mark cuts through a group near {q[:80]!r} ({n})'
    layers = mo.moving(body)
    if key == 'jazz':
        i = next(i for i, l in enumerate(layers) if ' spots' in l); layers.insert(i + 1, stage_beams(rid))
    room = f'<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>{"".join(ds)}</defs></svg>' + ''.join(layers)
    ids = re.findall(r'\bid="([^"]+)"', room); miss = set(re.findall(r'url\(#([^)]+)\)', room)) - set(ids)
    assert not miss, (key, miss)
    assert len(ids) == len(set(ids)), (key, 'double', {i for i in ids if ids.count(i) > 1})
    html = html[:a] + '<div class="room desk r-' + key + ' lv-{{ lv }}">' + room + '</div>' + html[b + len('</svg>'):]
    old = '\n</div>\n</x-dc>'; assert html.count(old) == 1
    html = html.replace(old, '<div class="under"><span class="lb">Background motion</span>' + mo.SEG + '<div><div class="hp dyn">{{ help }}</div>' + mo.STILL + '</div></div>' + old)
    old = '  renderVals() {\n    return {};\n  }\n'; assert html.count(old) == 1
    return html.replace('</style>', mo.CSS + mo.SET_CSS + CSS + '</style>', 1).replace(old, mo.JS % (json.dumps(mo.HELP), '{}')).replace('"height":916', '"height":1010').replace('<div class="board">', '<div class="board" style="position:relative">', 1)

if __name__ == '__main__':
    for k in sys.argv[1:] or ROOMS:
        h = board(k); open(os.path.join(fp.BASE, 'out', f'md-{k}.dc.html'), 'w').write(h); print(k, len(h))
