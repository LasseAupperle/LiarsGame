"""Write the four clean 'Final looks' boards (no design notes) into out/final-*.dc.html.
The jazz club comes from its published board (round 9); the others are regenerated."""
import os, sys, re, importlib
BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE, 'lib')); sys.path.insert(0, BASE)
from scene import *  # noqa

def jazz(src):
    s = open(src).read()
    f0 = s.index('<div class="fr"><div class="cap">R9 · fixes')
    end = s.index('\n</div>\n</x-dc>')
    fr = s[f0:end]
    assert fr.endswith('</div>')
    fr = fr[:-len('</div>')]                           # drop the row wrapper's closing tag
    fr = fr.replace('<div class="cap">R9 · fixes</div>', '<div class="cap">Jazz club</div>', 1)
    fr = fr.replace('Jazz club · round 9', 'Jazz club', 1)
    fr = re.sub(r'<div class="camnote">.*?</div>', '', fr, count=1, flags=re.S)
    html, _ = board_html([fr], 'Jazz club')
    return html

def build(mod, name, rid):
    m = importlib.import_module(mod)
    cam = Cam(**CAMP)
    html, _ = board_html([frame_html(name, m.scene(cam, rid), cam, '', name)], name)
    return html

if __name__ == '__main__':
    out = os.path.join(BASE, 'out'); os.makedirs(out, exist_ok=True)
    open(os.path.join(out, 'final-jazz.dc.html'), 'w').write(jazz(sys.argv[1]))
    for mod, name, rid, fn in (('speakeasy', 'Speakeasy back room', 'fs', 'final-speakeasy'),
                               ('train', 'Night train dining car', 'ft', 'final-train'),
                               ('herringbone', 'Herringbone lounge', 'fh', 'final-herringbone')):
        open(os.path.join(out, fn + '.dc.html'), 'w').write(build(mod, name, rid))
    print('ok')
