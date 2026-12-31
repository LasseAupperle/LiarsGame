"""The four rooms with the current game screen (moment 1): the pages "Final looks" and "Phone rooms" of the canvas.
Usage: python3 rooms_now.py  ->  out/final-<room>.dc.html (desktop) and out/ph-<room>.dc.html (phone);
out/pic-<room>.dc.html is the desktop room before the first card, only for the small pictures of picker_shots.js"""
import os
import game_screen as gs, phone_game as pg, phone as ph, phone_rooms as pr
from scene import Cam, CAMP

NAMES = {'jazz': 'Jazz club', 'speakeasy': 'Speakeasy back room', 'train': 'Night train', 'herringbone': 'Herringbone lounge'}

if __name__ == '__main__':
    if os.fork() == 0:                                                           # camera and table differ, so desktop and phone each get a process
        cam = Cam(**CAMP); m = gs.first(); start = gs.first(order=[(n, 0, 5, 0) for n, *_ in m.order], last=None)
        for k, name in NAMES.items():
            for pre, mo in (('final', m), ('pic', start)):
                top, svg = gs.scene_svg(cam, mo, k); gs.save('x', top, name, gs.TOP() + gs.side(m, gs.chat(m)) + gs.room(cam, svg, m))
                os.replace(os.path.join(ph.BASE, 'out', 'gs-x.dc.html'), os.path.join(ph.BASE, 'out', f'{pre}-{k}.dc.html'))
        os._exit(0)
    ph.setup(ph.hb, pr.sp, pr.tr, pr.jb); cam = pr.camera(); m = gs.first()
    for k, name in NAMES.items():
        pg.LOOK_ = k; open(os.path.join(ph.BASE, 'out', f'ph-{k}.dc.html'), 'w').write(pg.page(name, pg.phone(cam, m, pg.MINE)))
    assert os.waitstatus_to_exitcode(os.wait()[1]) == 0; print('ok')
