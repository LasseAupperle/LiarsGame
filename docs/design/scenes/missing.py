"""The screens that were missing (docs/design/REVIEW.md, C): phone versions, turn timer, events, confirmations, reading aids, other screen sizes.
Usage: python3 missing.py [names or first letters …]  ->  out/ms-<name>.dc.html; prints the size of every board"""
import sys, os, re, json, base64
import game_screen as gs, phone_game as pg, phone as ph, phone_rooms as pr
import scene as sc
from scene import Cam, CAMP

SRC = os.path.join(ph.BASE, 'source')
QR = open(os.path.join(SRC, 'qr.svg')).read()
THUMB = 'data:image/jpeg;base64,' + base64.b64encode(open(os.path.join(SRC, 'thumb-jazz.jpg'), 'rb').read()).decode()
gs.LOOKS['Lasse'] = gs.LOOKS['You']

ic = lambda d, f='none', w=1.9: f'<svg viewBox="0 0 24 24" fill="{f}" stroke="{"currentColor" if f == "none" else "none"}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
I = dict(back=ic('<path d="M14.5 5l-7 7 7 7"/>'), close=ic('<path d="M6 6l12 12M18 6L6 18"/>'), next=ic('<path d="M9.5 5l7 7-7 7"/>'), chat=ic('<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/>'),
    dots=ic('<path d="M5 12h.01M12 12h.01M19 12h.01"/>', w=3), gear=ic('<path d="M4 7h9M18 7h2M4 17h3M12 17h8"/><circle cx="15.5" cy="7" r="2.5"/><circle cx="9.5" cy="17" r="2.5"/>'),
    share=ic('<path d="M4 12v7a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-7M12 3v12M7 8l5-5 5 5"/>'), copy=ic('<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V5a2 2 0 0 1 2-2h10"/>'),
    stats=ic('<path d="M4 20V11h5v9M9 20V5h6v15M15 20v-6h5v6M3 20h18"/>'), book=ic('<path d="M4 5a2 2 0 0 1 2-2h12v16H6a2 2 0 0 0-2 2zM4 21V5"/>'), leave=ic('<path d="M15 4h3a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2h-3M10 16l-4-4 4-4M6 12h10"/>'),
    host=ic('<circle cx="8" cy="8" r="4.2"/><path d="M11 11l9 9M16.5 16.5l2.6-2.6"/>'), out=ic('<circle cx="12" cy="12" r="8.5"/><path d="M6 6l12 12"/>'), stop=ic('<rect x="6" y="6" width="12" height="12" rx="1.5"/>'),
    bot=ic('<rect x="4.5" y="8" width="15" height="11" rx="3"/><path d="M12 8V4.5M9.2 13h.01M14.8 13h.01M9.5 16h5"/>'), warn=ic('<circle cx="12" cy="12" r="9"/><path d="M12 7.5v5.5M12 16.4h.01"/>'), lock=ic('<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>'),
    door=ic('<path d="M6 21V4a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v17M3 21h18M14.5 12h.01"/>'), chairs=ic('<path d="M7 3v9h10V3M7 12l-1.5 9M17 12l1.5 9M6.4 16h11.2"/>'), play=ic('<rect x="4" y="5" width="9" height="13" rx="1.5" transform="rotate(-8 8 12)"/><path d="M13 6l5.5 1.2a1.5 1.5 0 0 1 1.1 1.8l-2.2 9.4a1.5 1.5 0 0 1-1.8 1.1L12 18.600"/>'),
    hat=ic('<path d="M2.500 16.500c3 1.800 16 1.800 19 0M6 15.800L7.800 7c2-1.300 3-.2 4.200.2 1.200-.4 2.200-1.500 4.200-.2l1.800 8.800M6.700 12.800c3 1 7.600 1 10.600 0"/>'), clock=ic('<circle cx="12" cy="13" r="8"/><path d="M12 8.500V13l3 2M9.500 2.500h5"/>'), reload=ic('<path d="M20 12a8 8 0 1 1-2.500-5.800M20 3v4.500h-4.500"/>'), tick=ic('<path d="M5 12.500l5 5L19.500 7"/>', w=2.4))
MED = dict(liar=ic('<path d="M2 9c0-1.5 1.5-2.5 4-2.5 2.2 0 3.6 1 6 1s3.8-1 6-1c2.5 0 4 1 4 2.5 0 4-2.4 7-5 7-2 0-3-1.6-5-1.6S9 16 7 16c-2.6 0-5-3-5-7zm4.500 1.200c-1 0-1.800.5-1.800 1s.8 1.100 1.800 1.100 1.800-.6 1.800-1.100-.8-1-1.800-1zm11 0c-1 0-1.800.5-1.800 1s.8 1.100 1.800 1.100 1.800-.6 1.800-1.100-.8-1-1.800-1z"/>', 'currentColor'),
    eagle=ic('<path d="M2 12s3.600-6.500 10-6.500S22 12 22 12s-3.600 6.500-10 6.500S2 12 2 12z"/><circle cx="12" cy="12" r="3.200" fill="currentColor"/>', w=2.2), trig=ic('<path d="M13.500 2L4 14h6.500L9 22l10-13h-6.800z"/>', 'currentColor'),
    choir=ic('<ellipse cx="12" cy="6" rx="7" ry="2.600"/><circle cx="12" cy="15" r="5" fill="currentColor" stroke="none"/>', w=2.2), pot=ic('<ellipse cx="12" cy="7" rx="7" ry="2.600" fill="currentColor"/><path d="M5 7v4c0 1.400 3.100 2.600 7 2.600s7-1.200 7-2.600V7M5 11v4c0 1.400 3.100 2.600 7 2.600s7-1.200 7-2.600v-4"/>'),
    red=ic('<circle cx="7" cy="14" r="4.200"/><circle cx="17" cy="14" r="4.200"/><path d="M10 9.500h4"/>', w=2.2), poker=ic('<circle cx="12" cy="12" r="9"/><path d="M8.500 10h.01M15.500 10h.01M8 15.500h8"/>', w=2.2), come=ic('<path d="M3 18l6-6 4 4 8-9M15 7h6v6"/>', w=2.4))
AWARDS = [('liar', 'Liar of the Night', 'Most bluffs nobody called', 3), ('eagle', 'Eagle Eye', 'Best at calling Liar', 2), ('trig', 'Trigger Happy', 'Most Liar calls', 6), ('choir', 'Choirboy', 'Most honest plays', 1),
          ('pot', 'Pot Snatcher', 'Biggest pot won', 2), ('red', 'Red-Handed', 'Most bluffs caught', 4), ('poker', 'Poker Face', 'Bluffed, never caught', 1), ('come', 'Comeback Kid', 'Biggest climb', 1)]
CARDS3 = '<svg class="c3" viewBox="0 0 120 76" aria-hidden="true">' + ''.join(f'<rect x="38" y="8" width="44" height="60" rx="6" stroke="#C9A15A" stroke-width="3" transform="translate({x} {y}) rotate({r} 60 38)"/>' for x, y, r in ((-30, 3, -10), (30, 3, 10), (0, 0, 0))) + '</svg>'
ORN = '<div class="orn"><i></i><b></b><i></i></div>'

CSS = '''
.scr{position:absolute;inset:0;background:#140B0D;display:flex;flex-direction:column;color:#EFE3CC}.scr svg,.dlg svg,.sht svg,.pop2 svg,.toast svg,.wn svg{width:22px;height:22px;flex:none}
.scr h1,.scr h2,.dlg h2,.sht h2,.wn h1,.wn h2,.pop2 h2{margin:0;font:italic 700 22px/1.2 'Playfair Display',serif;color:#EBCB8B}.scr p,.dlg p,.sht p,.wn p{margin:0;font-size:15px;line-height:1.5}
.hd2{height:56px;flex:none;display:flex;align-items:center;justify-content:space-between;padding:0 6px;border-bottom:1px solid rgba(201,161,90,.25)}.hd2>span:last-child,.hd2>span:first-child{width:44px}.hd2 h1{font-size:21px}
.i{width:44px;height:44px;border:0;background:none;color:#EFE3CC;padding:0;display:flex;align-items:center;justify-content:center;flex:none;border-radius:8px}.i.on{background:rgba(201,161,90,.2);color:#EBCB8B}
.bod{flex:1;min-height:0;padding:18px 20px 20px;display:flex;flex-direction:column}.fill{flex:1}
.fr2{position:absolute;inset:14px;border:1px solid rgba(201,161,90,.55);padding:26px 22px 24px;display:flex;flex-direction:column;align-items:center;text-align:center;box-sizing:border-box}
.kk{font-size:12px;font-weight:700;letter-spacing:.16em;text-transform:uppercase;color:#C3B093}.mu{color:#C3B093}.sm2{font-size:13px;line-height:1.45}
.scr .big,.dlg .big,.sht .big,.wn .big,.dlg .lin,.sht .lin,.wn .lin,.scr .lin,.scr .red2,.dlg .red2,.sht .red2,.wn .red2,.txt{height:52px;width:100%;box-sizing:border-box;border-radius:6px;font:700 14px 'DM Sans',sans-serif;letter-spacing:.1em;text-transform:uppercase;display:flex;align-items:center;justify-content:center;gap:10px;flex:none;padding:0 10px;white-space:nowrap}
.big{background:#C9A15A;color:#1E1406;border:0}.lin{background:none;color:#EFE3CC;border:1.5px solid rgba(201,161,90,.65)}.red2{background:none;color:#FF9A8A;border:2px solid #E0604F}.txt{background:none;border:0;color:#EFE3CC}.two{display:grid;grid-template-columns:1fr 1fr;gap:10px;width:100%}.big svg,.lin svg{width:18px;height:18px}
.orn{display:flex;align-items:center;gap:10px;margin:12px 0 14px}.orn i{width:60px;height:1px;background:#C9A15A;opacity:.7}.orn b{width:7px;height:7px;background:#C9A15A;transform:rotate(45deg)}
.c3{width:120px!important;height:76px!important}.scr .bigt,.wn .bigt{font-size:31px;line-height:1.15}
.codep{border:1px solid rgba(201,161,90,.55);outline:1px solid rgba(201,161,90,.22);outline-offset:4px;background:#1F1215;padding:13px 14px 14px;display:flex;flex-direction:column;align-items:center;gap:7px;margin:4px}.cod{font:700 34px/1 'Playfair Display',serif;letter-spacing:.2em;margin-right:-.2em;color:#EBCB8B}.codep .two{margin-top:5px}.codep .lin{height:44px;font-size:13px}
.pr{display:flex;align-items:center;gap:11px;height:56px;border-bottom:1px solid rgba(201,161,90,.18);font-size:16px;font-weight:600;flex:none}.pr .yo{color:#EBCB8B}.pr .g{flex:1;min-width:0}.pr small{font-weight:400;font-size:13px;color:#C3B093}.tag2{font-size:11px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;padding:3px 7px;border-radius:4px;border:1px solid #C9A15A;color:#EBCB8B}.tag2.lv{letter-spacing:0;text-transform:none;font-size:12px;border-color:rgba(201,161,90,.5)}
.tl{display:flex;align-items:center;gap:13px;width:100%;box-sizing:border-box;min-height:62px;padding:8px 10px;border:1.5px solid rgba(201,161,90,.45);border-radius:8px;background:rgba(201,161,90,.07);color:#EFE3CC;text-align:left;flex:none;font:600 15px 'DM Sans',sans-serif}.tl img{width:70px;height:46px;border-radius:5px;object-fit:cover}.tl .g{flex:1;min-width:0}.tl small{display:block;font-weight:400;font-size:13px;line-height:1.35;color:#C3B093;margin-top:2px}.tl>svg:first-child{color:#C9A15A;margin:0 24px}.tl>svg:last-child{color:#C9A15A;width:18px}
.sht{position:absolute;left:0;right:0;bottom:0;z-index:6;background:#1F1215;border-top:1px solid #C9A15A;border-radius:18px 18px 0 0;padding:8px 20px 24px;box-shadow:0 -16px 40px rgba(0,0,0,.6);display:flex;flex-direction:column;color:#EFE3CC}.sht:before{content:"";width:38px;height:4px;border-radius:2px;background:#6A5A48;align-self:center;margin-bottom:8px;flex:none}.shh{display:flex;align-items:center;justify-content:space-between;margin-bottom:8px}.shh h2{font-size:24px}.shh .i{margin-right:-10px}
.dm{position:absolute;inset:0;background:rgba(8,4,5,.66);z-index:5}
.sg{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(0,1fr);gap:4px;padding:4px;border:1px solid rgba(201,161,90,.4);border-radius:8px;background:#140B0D}.sg button{height:44px;border:0;border-radius:5px;background:none;color:#DCCDB2;font:600 14px 'DM Sans',sans-serif;padding:0}.sg .on{background:#C9A15A;color:#1E1406}
.fld{display:flex;flex-direction:column;gap:7px;margin-bottom:15px}.fld .kk{font-size:11.500px}.stp{display:flex;align-items:center;justify-content:space-between;font-size:15px}.stp span{display:flex;align-items:center;gap:8px}.stp>span button{width:44px;height:44px;border-radius:6px;border:1px solid rgba(201,161,90,.5);background:none;color:#EFE3CC;font-size:22px;padding:0 0 3px}.stp b{font:700 22px 'Playfair Display',serif;width:36px;text-align:center}
.it{display:flex;align-items:center;gap:15px;height:50px;width:100%;border:0;background:none;color:#EFE3CC;font:600 16px 'DM Sans',sans-serif;padding:0 4px;text-align:left;flex:none}.it svg{color:#C9A15A}.it.r{color:#FF9A8A}.it.r svg{color:#FF9A8A}.hr{height:1px;background:rgba(201,161,90,.25);margin:7px 0 12px;flex:none}
.dlg{position:absolute;left:24px;right:24px;top:50%;transform:translateY(-50%);z-index:7;background:#1F1215;border:1px solid #C9A15A;outline:1px solid rgba(201,161,90,.3);outline-offset:6px;padding:24px 22px 22px;box-shadow:0 24px 60px rgba(0,0,0,.7);display:flex;flex-direction:column;gap:12px;color:#EFE3CC;box-sizing:border-box}.dlg h2{font-size:25px}.dlg .two{margin-top:8px}.dk .dlg[style*="600px"] br{display:none}.avw{display:flex;align-items:center;gap:14px}
.inp2{height:52px;box-sizing:border-box;border-radius:6px;border:1px solid rgba(201,161,90,.5);background:#1C1013;display:flex;align-items:center;padding:0 14px;font-size:17px;width:100%;color:#EFE3CC}.inp2.code{justify-content:center;font:700 26px 'DM Sans',sans-serif;letter-spacing:.3em;padding-left:.3em;color:#EBCB8B;height:62px}.inp2.er{border:2px solid #E0604F}.err{display:flex;gap:8px;font-size:14px;line-height:1.4;color:#FF9A8A}.scr .err svg,.wn .err svg{width:18px;height:18px;margin-top:1px}
.set{display:flex;align-items:center;gap:14px;padding:11px 0;border-bottom:1px solid rgba(201,161,90,.18)}.set.col{flex-direction:column;align-items:stretch;gap:9px}.set .g{flex:1}.set b{font-size:15.500px;font-weight:600;display:block}.set small{display:block;font-size:13px;line-height:1.4;color:#C3B093;margin-top:2px}
.sw{width:50px;height:30px;border-radius:15px;background:#4A3A30;position:relative;flex:none;border:0}.sw:before{content:"";position:absolute;left:0;top:-7px;width:50px;height:44px}.sw:after{content:"";position:absolute;left:4px;top:4px;width:22px;height:22px;border-radius:50%;background:#CDBDA2}.sw.on{background:#C9A15A}.sw.on:after{left:24px;background:#1E1406}
.sl{display:flex;align-items:center;gap:14px;font-size:14px}.sl u{flex:1;height:5px;border-radius:3px;background:#4A3A30;position:relative;text-decoration:none}.sl u i{position:absolute;left:0;top:0;bottom:0;border-radius:3px;background:#C9A15A}.sl u i:after{content:"";position:absolute;right:-12px;top:-9px;width:24px;height:24px;border-radius:50%;background:#EBCB8B;box-shadow:0 1px 5px rgba(0,0,0,.6)}.sl span{width:40px;text-align:right}
.rk{display:flex;align-items:center;gap:10px;height:46px;border-bottom:1px solid rgba(201,161,90,.18);font-weight:600;font-size:16px;width:100%;text-align:left}.rk em{font:italic 700 16px 'Playfair Display',serif;color:#C9A15A;width:24px}.rk .av{--f:34px}.rk .g{flex:1}.rk b{font:700 21px 'Playfair Display',serif;color:#EFE3CC}.rk.u .g,.rk.u b{color:#EBCB8B}.rk small{font-weight:400;font-size:13px;color:#C3B093}
.md{width:44px;height:44px;border-radius:50%;background:radial-gradient(circle at 40% 32%,#F1D595,#C9A15A 60%,#A47C3A);color:#1E1406;display:flex;align-items:center;justify-content:center;flex:none;box-shadow:0 0 0 2px #140B0D,0 0 0 3px rgba(201,161,90,.6)}.scr .md svg,.sht .md svg,.wn .md svg{width:24px;height:24px}.md.no2{background:#2A1C1A;color:#8F7C62;box-shadow:0 0 0 1px rgba(201,161,90,.35)}
.aw{display:grid;grid-template-columns:1fr 1fr;gap:9px;width:100%}.aw>div{display:flex;align-items:center;gap:10px;border:1px solid rgba(201,161,90,.32);border-radius:8px;padding:8px 9px;text-align:left}.aw .md{width:36px;height:36px}.scr .aw .md svg,.wn .aw .md svg{width:20px;height:20px}.aw b{display:block;font:italic 700 14.500px/1.2 'Playfair Display',serif;color:#EBCB8B}.aw small{display:block;font-size:12.500px;line-height:1.3;color:#D9CBB0;margin-top:2px}.aw small i{font-style:normal;font-weight:700;color:#EFE3CC;display:flex;align-items:center;gap:6px;font-size:13px;margin:1px 0}.aw small i.yo{color:#EBCB8B}.aw s{text-decoration:none;font:700 11px/15px 'DM Sans',sans-serif;border:1px solid #6A5236;color:#D9CBB0;border-radius:3px;padding:0 4px;background:#140B0D}.aw .av{--f:21px}.aw .av.av>b{display:none}.win_{display:flex;flex-direction:column;align-items:center}.wnm{display:flex;align-items:center;justify-content:center;gap:12px}.scr .wnm .crown,.wn .wnm .crown{width:.8em;height:.6em;margin:.1em 0 0}.win_ .av.av>b{font-size:12px}
.pill{display:flex;gap:6px;flex-wrap:wrap}.pill span{font-size:13px;font-weight:600;border:1px solid rgba(201,161,90,.5);border-radius:14px;padding:4px 10px;color:#EBCB8B}
.fgs{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));align-items:start;border:1px solid rgba(201,161,90,.3);border-radius:8px;background:#1A0E11;padding:12px 6px 10px}.fgs div{display:flex;flex-direction:column;align-items:center;gap:4px;font-size:13px;font-weight:600;text-align:center;min-width:0}.fgs .av{--f:52px}.fgs u{width:52px;height:52px}.fgs u{box-sizing:border-box;border:1.5px dashed #C9A15A;border-radius:26px 26px 6px 6px;display:flex;align-items:center;justify-content:center;text-decoration:none;color:#EBCB8B;font-size:14px}
.st3{display:grid;grid-template-columns:1.300fr 1fr 1fr 1fr;align-items:center;gap:0 4px;border-bottom:1px solid rgba(201,161,90,.18);height:58px;font-size:16px;font-weight:600;text-align:center;margin:0 -20px;padding:0 20px}.st3 span:first-child{text-align:left;display:flex;align-items:center;gap:8px}.st3 .av{--f:34px}.st3 .yo{display:block;color:#EBCB8B}.st3.h2_{height:40px;font-size:12px;font-weight:600;color:#C3B093;line-height:1.2}
.nums{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}.nums div{border:1px solid rgba(201,161,90,.35);border-radius:8px;text-align:center;padding:10px 0 9px;font-size:12px;color:#C3B093}.nums b{display:block;font:700 27px/1.1 'Playfair Display',serif;color:#EBCB8B}
.toast{position:absolute;z-index:6;background:#F4EAD5;color:#1D1410;border-radius:10px;padding:12px 6px 13px 14px;display:flex;gap:12px;align-items:flex-start;box-shadow:0 12px 34px rgba(0,0,0,.65);font-size:14px;line-height:1.4;box-sizing:border-box}.toast b{display:block;font:italic 700 18px/1.25 'Playfair Display',serif;margin-bottom:2px}.toast .i{color:#4A3A2C;margin:-6px 0 -8px}.toast>svg{color:#7A5A20;margin-top:2px}.toast .g{flex:1}.toast u{position:absolute;top:-8px;width:0;height:0;border:8px solid transparent;border-top:0;border-bottom-color:#F4EAD5}
.wn{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);background:#1F1215;border:1px solid rgba(201,161,90,.6);outline:1px solid rgba(201,161,90,.25);outline-offset:6px;box-sizing:border-box;padding:30px 34px;box-shadow:0 24px 60px rgba(0,0,0,.5);display:flex;flex-direction:column;color:#EFE3CC}.ctr{align-items:center;text-align:center}.flat{position:absolute;left:0;right:0;top:60px;bottom:0;background:#140B0D}
.pop2{position:absolute;right:12px;top:58px;width:320px;background:#1F1215;border:1px solid #C9A15A;border-radius:8px;padding:10px 14px;box-sizing:border-box;box-shadow:0 18px 40px rgba(0,0,0,.6);z-index:7}
.hot .yt,.hot.ah{color:#FF9A8A}.clk.hot2{color:#FFB0A6;font-size:17px}.low{position:absolute;left:0;top:-1px;height:4px;background:#E0604F}
.dk{overflow:hidden}.fr2 p,.wn.ctr p,.bigt,.dlg h2,.dlg p,.toast .g{text-wrap:balance}
'''

# ------------------------------------------------------------------ pages
def phone_page(cap, body, w=390, h=844, extra=''):
    s = pg.page(cap, body).replace('</style>', CSS + extra + '</style>', 1)
    if (w, h) != (390, 844): s = s.replace('</style>', f'.bd0{{width:{w + 80}px;height:{h + 116}px}}</style>', 1).replace('"width":470,"height":960', f'"width":{w + 80},"height":{h + 116}')
    return s, w + 80, h + 116
def desk_page(cap, body, extra='', w=1280, h=800):
    s = gs.page(gs.HEAD_FILE[:gs.HEAD_FILE.index('<body>')], cap, body, h + 116).replace('</style>', CSS + '</style>', 1); k = s.rindex('</style>'); s = s[:k] + extra + s[k:]
    if (w, h) != (1280, 800): s = s.replace('"width":1360', f'"width":{w + 80}'); k = s.rindex('</style>'); s = s[:k] + f'.board{{width:{w + 80}px!important;height:{h + 116}px!important}}.fr,.cap{{width:{w}px!important}}.dk{{width:{w}px!important;height:{h}px!important}}' + s[k:]
    return s, w + 80, h + 116

def fig(n, size=None, bot=None, off=False): return gs.who(n, n == 'Ada' if bot is None else bot, off, size)              # the bot in these examples is Ada
WINNER = lambda n: f'<span class="win_">{fig(n, 104)}</span>'
def wname(n, size): return f'<h1 class="wnm" style="font-size:{size}px;line-height:1.15">{ph.CROWN}{n}</h1>'      # the crown stands beside the name, as in the game
btn = lambda c, t, i='': f'<button class="{c}">{I[i] if i else ""}{t}</button>'
hd = lambda t, left='back', right='', ll='Back': f'<div class="hd2"><button class="i" aria-label="{ll}">{I[left]}</button><h1>{t}</h1>{right or "<span></span>"}</div>'
ib = lambda i, l, c='': f'<button class="i {c}" aria-label="{l}">{I[i]}</button>'
seg = lambda o, on: '<div class="sg">' + ''.join(f'<button{" class=on" if k == on else ""} aria-pressed="{"true" if k == on else "false"}">{t}</button>' for k, t in enumerate(o)) + '</div>'
fld = lambda l, x: f'<div class="fld"><span class="kk">{l}</span>{x}</div>'
def scr(x): return f'<div class="ph"><div class="scr">{x}</div></div>'
def framed(x): return f'<div class="ph"><div class="scr"><div class="fr2">{x}</div></div></div>'
def sheet(t, x, st='', close=True, fig_=''): return f'<div class="sht" role="dialog" aria-label="{t}" style="{st}"><div class="shh">{f"<div class=avw>{fig_}<h2>{t}</h2></div>" if fig_ else f"<h2>{t}</h2>"}{ib("close", "Close") if close else ""}</div>{x}</div>'
def dialog(t, x, st='', fig_=''): return f'<div class="dlg" role="alertdialog" aria-label="{t}" style="{st}">{f"<div class=avw>{fig_}<h2>{t}</h2></div>" if fig_ else f"<h2>{t}</h2>"}{x}</div>'
def two(a, b): return f'<div class="two">{a}{b}</div>'
DM = '<div class="dm"></div>'

# ------------------------------------------------------------------ lobby
ROOMTILE = f'<button class="tl"><img src="{THUMB}" alt=""><span class="g">Your room<small>Jazz club</small></span>{I["next"]}</button>'
SETTILE = lambda guest=False: f'<{"div" if guest else "button"} class="tl">{I["gear"]}<span class="g">Table settings<small>First to 20 · 30 s turns<br>Normal bots · Private</small></span>{"" if guest else I["next"]}</{"div" if guest else "button"}>'
def prow(n, note='', end='', off=False): return f'<div class="pr">{fig(n, off=off)}<span class="g{" yo" if note == "(you)" else ""}">{n}{f" <small>{note}</small>" if note else ""}</span>{end}</div>'
FREE = '<div class="pr"><span class="open"></span><span class="g" style="font-weight:400;color:#D9CBB0">Free seat</span><button class="sm3 l">Add a bot</button></div>'
def lobby(host=True, full=True):
    more = lambda n: ib('dots', f'Options for {n}') if host else ''
    look = ib('hat', 'Change your look')
    rows = (prow('Lasse', '(you)' if host else '', '<span class="tag2">Host</span>' + (look if host else '')) + prow('Sanne', '' if host else '(you)', more('Sanne') or look)
            + prow('Ada', '', '<span class="tag2 lv">Normal</span>' + (ib('close', 'Remove Ada') if host else '')) + (prow('Max', '', more('Max')) if full else FREE))
    end = btn('big', 'Deal the cards') if host else f'<div class="tell" style="height:52px;flex:none"><span>{pg.dots("Waiting for Lasse to deal")}</span></div>'
    return (hd('The Lobby', right=ib('chat', 'Chat'), ll='Leave the lobby') + f'<div class="bod" style="padding:12px 16px 18px"><div class="codep"><span class="kk">Table code</span><span class="cod">K7Q2X</span>{two(btn("lin", "Copy", "copy"), btn("lin", "Invite", "share"))}</div>'
            f'<div style="display:flex;justify-content:space-between;align-items:baseline;padding:14px 2px 2px"><h2>At the table</h2><span class="mu" style="font-size:14px">{4 if full else 3} of 4</span></div>{rows}<div class="fill"></div><div style="display:flex;flex-direction:column;gap:9px;margin-bottom:12px">{SETTILE(not host)}{ROOMTILE}</div>{end}</div>')
SETTINGS = fld('Game', seg(('Standard', 'Short', 'Timed'), 0) + '<span class="mu sm2">The first to 20 points wins.</span>')
TIMED = fld('Game', seg(('Standard', 'Short', 'Timed'), 2)) + '<div class="stp" style="margin:-5px 0 15px"><span>Minutes</span><span><button aria-label="Less">−</button><b>15</b><button aria-label="More">+</button></span></div>'
REST = (fld('Turn timer', seg(('Off', '30 s', '60 s'), 1) + '<span class="mu sm2">When time runs out, one card is played for that player.</span>') + fld('Bots', seg(('Easy', 'Normal', 'Sharp'), 1))
            + fld('Who can join', seg(('Open', 'Private', 'Locked'), 1) + '<span class="mu sm2">Private: only with the table code or the link. Open tables are in the public list. Locked: nobody new.</span>'))
SETTINGS += REST; TIMED += REST

# ------------------------------------------------------------------ the game behind
def pgame(m, bar, over='', on='', cls=''):
    return pg.phone(CP, m, bar, over=over, on=on)
def dgame(m, over='', top='', chat=None):
    head, svg = gs.scene_svg(CD, m); return gs.TOP('', m.clock) + gs.side(m, chat or gs.chat(m)) + gs.room(CD, svg, m) + over
M = lambda k: next(v[1] for n, v in gs.MOMENTS.items() if n.split('-')[0] == k)
lit = lambda h: h.replace('aria-label="Menu">', 'aria-label="Menu" style="background:rgba(201,161,90,.2);border-radius:8px">', 1)      # the ⋯ button, when something points to it
def toast(st, i, head, body, tail=''): return f'<div class="toast" role="status" style="{st}">{tail}{I.get(i, i)}<span class="g"><b>{head}</b>{body}</span>{ib("close", "Close")}</div>'
Moment = gs.Moment

def low(): return gs.first(bubble=None, left='<div class="ah hot">Your turn ' + RED(5) + '</div><button class="b no_">Call Liar</button><div class="as">Right <b>+4</b> · Wrong <b>−1</b></div>', right=gs.play('2 cards chosen', 'Play 2 as Queens', 'Or a random card is played'))
def RED(sec): return gs.clock_ring(sec).replace('#EBCB8B', '#FF7A66').replace('class="clk"', 'class="clk hot2"')
def ranout(): return Moment([('Max', 11, 4, 1), ('Sanne', 8, 3, 2), ('You', 9, 4, 1), ('Ada', 6, 5, 0)], 'Ada', 'You', hand=[gs.HAND[0], *gs.HAND[2:]], left=gs.says('Ada\'s turn', 'Ada can call you, or play', True), right=gs.wait('Time ran out', 'Your K♠ was played as 1 Queen'))
def newhost(): return Moment([('Sanne', 8, 3, 2), ('You', 9, 5, 0), ('Ada', 6, 5, 0)], 'You', 'Sanne', sel=(), talk=[('Max', 'have to go, bye 👋'), ('You', 'see you, Max'), gs.TALK[-1]], left=gs.yours(27), right=gs.CHOOSE)
def botmax():
    m = Moment([('Max', 11, 3, 2), ('Sanne', 8, 3, 2), ('You', 9, 3, 2), ('Ada', 6, 4, 1)], 'Sanne', 'Max', hand=gs.HAND[1:4], talk=gs.PLAYED, left=gs.says('Sanne\'s turn', 'Sanne can call Max, or play', True), right=gs.wait('Up next', 'You, then Ada, then Max')); m.bots = ('Ada', 'Max'); return m

# ------------------------------------------------------------------ result, stats, record
FINAL = [('I', 'Max', 20), ('II', 'Lasse', 16), ('III', 'Sanne', 14), ('IV', 'Ada', 12)]
ranks = lambda a=FINAL: ''.join(f'<div class="rk{" u" if n == "Lasse" else ""}"><em>{r}</em>{fig(n)}<span class="g">{n}{" <small>(you)</small>" if n == "Lasse" else ""}</span><b>{p}</b></div>' for r, n, p in a)
NIGHT = [('liar', 'Liar of the Night', 'Sanne', 'most bluffs nobody called'), ('eagle', 'Eagle Eye', 'Max', '2 of 2 calls right'), ('trig', 'Trigger Happy', 'Lasse', '3 Liar calls'), ('choir', 'Choirboy', 'Ada', 'most honest plays')]
STATS = [('Max', 65, 1, '2 of 2'), ('Lasse', 62, 2, '2 of 3'), ('Sanne', 67, 0, '0 of 1'), ('Ada', 63, 1, '0 of 1')]     # possible under the rules: 16 rounds, 7 calls, 4 right, 4 caught
def by(n): return f'<i{" class=yo" if n == "Lasse" else ""}>{fig(n)}{n}{"<s>bot</s>" if n == "Ada" else ""}</i>'                       # the figure is too small here for a label on it
def stname(n): return fig(n) + (f'<span class="yo">{n} <small class="mu" style="font-weight:400">(you)</small></span>' if n == 'Lasse' else n)
def stat(*c, cls=''): return f'<div class="st3 {cls}">' + ''.join(f'<span>{x}</span>' for x in c) + '</div>'
def record(empty=False, w=2):
    n = ((0, 'games'), (0, 'wins'), ('–', 'calls right'), (0, 'bluff run')) if empty else ((23, 'games'), (8, 'wins'), ('61%', 'calls right'), (5, 'bluff run'))
    aw = ''.join(f'<div><span class="md{" no2" if empty else ""}">{MED[k]}</span><span><b{" style=color:#D9CBB0" if empty else ""}>{t}</b><small>{d if empty else "won once" if c == 1 else f"won {c} times"}</small></span></div>' for k, t, d, c in AWARDS)
    return '<div class="nums">' + ''.join(f'<div><b>{a}</b>{b}</div>' for a, b in n) + f'</div><span class="kk" style="margin:18px 0 9px">{"Awards you can win" if empty else "Your awards"}</span><div class="aw" style="grid-template-columns:repeat({w},minmax(0,1fr))">{aw}</div>'
def recwin(sub): return wh("Your record", mb=10) + rechead(sub)
def rechead(sub, x=''): return f'<div style="display:flex;align-items:center;gap:14px;margin-bottom:14px">{fig("Lasse", 58)}<div style="flex:1;text-align:left"><h2>Lasse</h2><span class="mu sm2">{sub}</span></div>{x}</div>'
KEEP = '<p class="mu sm2" style="margin-top:14px">Kept only in this browser. It does not follow you to another device.</p>'

def message(icon, title, body, *b, big=False):
    """A full-screen message: phone (framed) and desktop (window) share it."""
    return f'<span class="ico2">{icon}</span><h1 class="bigt">{title}</h1>{ORN}{body}', ''.join(b)
CSS += '''.ico2{color:#C9A15A;display:block;margin-bottom:16px}.scr .ico2 svg,.wn .ico2 svg{width:58px;height:58px}.scr .ico2 .c3,.wn .ico2 .c3{width:106px;height:67px}.c3 rect{fill:#140B0D}.wn .c3 rect{fill:#1F1215}.fr2 .txt{margin-bottom:-8px}
'''
thin = lambda s: s.replace('stroke-width="1.9"', 'stroke-width="1.2"')
def pmsg(t): a, b = t; return framed(f'<div style="flex:1"></div>{a}<div style="flex:1.15"></div><div style="width:100%;display:flex;flex-direction:column;gap:10px">{b}</div>')
def wh(t, extra='', mb=14): return f'<div style="display:flex;align-items:center;gap:8px;box-sizing:border-box;width:calc(100% + 10px);align-self:flex-start;margin:-8px -10px {mb}px 0"><h1 style="font-size:30px;flex:1;text-align:left">{t}</h1>{extra}{ib("close", "Close")}</div>'
AGAIN = lambda: f'<button class="sm3 l" style="display:flex;align-items:center;gap:9px">{I["reload"].replace("<svg ", "<svg style=width:18px;height:18px ")}Look again</button>'
def dwin(x, w=520, cls=''): return gs.TOP().replace(ph.ib('more', 'Menu'), '').replace('TABLE <b class="h" style="color:#EBCB8B;letter-spacing:.16em;font-size:16px">K7Q2X</b>', '') + f'<div class="flat"><div class="wn {cls}" style="width:{w}px">{x}</div></div>'
def dmsg(t): a, b = t; return dwin(a + f'<div style="width:100%;display:flex;flex-direction:column;gap:10px;margin-top:26px">{b}</div>', 480, 'ctr')

REMOVED = message(thin(I['door']), 'You were removed', '<p>Sanne, the host, removed you from table <b>K7Q2X</b>. You can come back in 10 minutes.</p>', btn('big', 'Browse open tables'), btn('lin', 'Start your own table'), btn('txt', 'Back to the menu'))
ENDED = message(CARDS3, 'The host ended the game', f'<p style="margin-bottom:16px">Sanne stopped the game in round IV, so there is no winner.</p>' + ranks([('I', 'Max', 11), ('II', 'Lasse', 9), ('III', 'Sanne', 8), ('IV', 'Ada', 6)]), btn('big', 'Back to the lobby'), btn('txt', 'Leave the table'))
LINKS = {'link-running': ('play', 'The game has started', '<p>Lasse\'s table is in round III. Take a seat now, and you get cards in the next round, starting with 0 points.</p>', btn('big', 'Take a seat'), btn('txt', 'Not now')),
         'link-full': ('chairs', 'The table is full', '<p>All 4 seats at Lasse\'s table are taken. Ask Lasse if a seat will come free, or play at another table.</p>', btn('big', 'Try again'), btn('lin', 'Browse open tables'), btn('txt', 'Back to the menu')),
         'link-locked': ('lock', 'The table is locked', '<p>Nobody new can join Lasse\'s table right now. Ask Lasse to unlock it, then try again.</p>', btn('big', 'Try again'), btn('lin', 'Browse open tables'), btn('txt', 'Back to the menu')),
         'link-closed': ('door', 'This table has closed', '<p>The game has ended, or everyone has left. A link only works while its table exists.</p>', btn('big', 'Start a table'), btn('lin', 'Browse open tables'), btn('txt', 'Back to the menu'))}
NOCODE = lambda: ('<div class="fld"><span class="kk">Table code</span><div class="inp2 code er">K7Q2Z</div><span class="err">' + I['warn'] + '<span>There is no table with this code. Check the five characters, or ask for the invite link.</span></span></div>'
    '<div class="fld"><span class="kk">Your name</span><div class="inp2">Lasse</div></div>')
EMPTY = f'<span class="ico2">{thin(I["chairs"])}</span><h2 style="font-size:26px">No open tables right now</h2>{ORN}<p>Start a table and add bots, or invite friends with a link. This list looks for new tables by itself.</p>'
UNDER = 'top:413px;transform:none'; ABOVE = 'left:490px;right:auto;width:600px;top:168px'      # where a question covers no player: phone, computer
CONF_END = '<p>The game stops now, without a winner. Everyone goes back to the lobby.</p>' + two(btn('big', 'Keep playing'), btn('red2', 'End game'))
CONF_RESET = '<p>This erases 23 games and 20 awards from this device, for good.</p>' + two(btn('big', 'Keep it'), btn('red2', 'Erase'))

# ------------------------------------------------------------------ settings
sw = lambda t, d, on: f'<div class="set"><span class="g"><b>{t}</b><small>{d}</small></span><button class="sw{" on" if on else ""}" role="switch" aria-checked="{"true" if on else "false"}" aria-label="{t}"></button></div>'
sld = lambda t, d, v: f'<div class="set col"><span><b>{t}</b><small>{d}</small></span><div class="sl"><u><i style="width:{v}%"></i></u><span>{v}%</span></div></div>'
sgs = lambda t, d, o, on: f'<div class="set col"><span><b>{t}</b><small>{d}</small></span>{seg(o, on)}</div>'
def setpage(k, x): return scr(hd('Settings') + f'<div class="bod" style="padding:14px 20px 20px"><div style="margin-bottom:8px">{seg(("Display", "Sound", "Accessibility"), k)}</div>{x}<div class="fill"></div><p class="mu sm2" style="text-align:center">Remembered on this device.</p></div>')
TABLESET_ = ('Table', 'Compact: a list with larger cards. Nothing moves behind it.', ('Whole table', 'Compact')); TABLESET = sgs(*TABLESET_, 0)      # phones only
DISPLAY = f'<div class="set col"><span><b>Your room</b><small>Only you see it. Everyone picks their own.</small></span>{ROOMTILE.replace("Your room<small>Jazz club</small>", "Jazz club<small>Tap to change</small>")}</div>' + sgs('Background motion', 'How much moves behind the table.', ('Off', 'Lights', 'Calm', 'Lively'), 2) + TABLESET
SOUND = sw('All sound', 'Starts after your first tap.', True) + sld('Music', 'The jazz band.', 40) + sld('Effects', 'Cards, chips, Liar calls and your turn.', 80) + sw('Softer music on your turn', 'The music fades down while you think.', True)
ACCESS = (sgs('Text size', 'Names, scores, cards and buttons.', ('Standard', 'Large', 'Larger'), 0) + sgs('Reduce motion', 'Quick fades instead of moving things. Also stops the background.', ('As on phone', 'Off', 'On'), 0)
          + sw('High contrast', 'Brighter text, clear borders, a plain room.', False) + sw('Large card letters', 'One big letter on each of your cards.', False) + sw('Ask before calling Liar', 'So you never call by accident.', False))

CSS += '.pop2 .it{height:44px}.pop2 .stp>div{width:210px!important}.tip{display:block;border-top:1px solid rgba(201,161,90,.18);margin-top:6px;padding-top:9px;text-wrap:balance}.pop2 .tip{margin:3px 0 2px;padding-top:7px}.pop2 .stp+.sm2{display:block;margin-bottom:3px!important}.pop2 .sg button{height:40px}.pop2{max-height:calc(100% - 70px);overflow-y:auto}\n'
CSS += '.sht.mn{padding-bottom:0;max-height:calc(100% - 64px);box-sizing:border-box}.mn .shh{flex:none;margin:-2px 0 6px}.scl{overflow-y:auto;min-height:0;margin:0 -20px;padding:0 20px 20px;scrollbar-width:none;display:flex;flex-direction:column}.scl>*{flex:none}.mn .stp{flex-wrap:wrap;gap:5px 12px!important}.mn .stp>div{flex:1 1 165px;min-width:0}.ma,.mb{display:contents}.ma>*,.mb>*{flex:none}.sht .it{white-space:normal;line-height:1.2}\n'
def table_menu(tap='Tap'):
    opt = lambda t, o, on: f'<div class="stp" style="margin-bottom:7px;gap:12px"><b style="all:unset;font-weight:600;font-size:15.5px;white-space:nowrap;min-width:98px">{t}</b><div style="width:236px">{seg(o, on)}</div></div>'
    it = lambda i, t, c='': f'<button class="it {c}">{I[i]}{t}</button>'
    return ('<div class="ma">' + ROOMTILE + '<div style="height:6px"></div>' + it('gear', 'Settings') + it('share', 'Invite') + it('stats', 'Game stats') + it('book', 'How to play') + it('leave', 'Leave the table', 'r') + '</div><div class="hr"></div><div class="mb">'
            '<span class="kk" style="margin-bottom:9px">Only for you, the host</span>' + opt('Turn timer', ('Off', '30 s', '60 s'), 1) + opt('Who can join', ('Open', 'Private', 'Locked'), 1) + '<span class="mu sm2" style="margin:0 0 5px">Private: only with the table code or the link.</span>'
            + it('bot', 'Let a bot play for Max') + it('stop', 'End the game for everyone', 'r') + f'<span class="mu sm2 tip">{tap} a player at the table to make them the host, or to remove them.</span></div>')

def menusheet(tap='Tap', x=''):
    """The menu on a phone: the top line with the cross stays, the rest scrolls when the phone is too small."""
    return f'<div class="sht mn" role="menu" aria-label="Menu"><div class="shh"><h2>Menu</h2>{ib("close", "Close")}</div><div class="scl">{x or table_menu(tap)}</div></div>'

INVITE = (f'<p class="mu" style="text-align:center;margin-bottom:12px">Scan with a phone camera, or send the link</p><div style="align-self:center;border-radius:8px;overflow:hidden;box-shadow:0 0 0 1px #C9A15A" class="qr">{QR}</div>'
          f'<div class="inp2" style="margin:16px 0 10px;font-size:15px;justify-content:space-between;padding-right:4px">liars.netlify.app/j/K7Q2X{ib("copy", "Copy the link")}</div>{btn("big", "Share the link", "share")}<p style="text-align:center;margin-top:14px" class="mu">or tell them the table code</p><span class="cod" style="align-self:center;font-size:30px;margin-top:6px">K7Q2X</span>')
CSS += '''.sm3{height:44px;border-radius:6px;font:700 13px 'DM Sans',sans-serif;letter-spacing:.08em;text-transform:uppercase;padding:0 18px;border:0;background:#C9A15A;color:#1E1406;flex:none}.sm3.l{background:none;color:#EFE3CC;border:1.5px solid rgba(201,161,90,.65)}.open{width:38px;height:38px;border:1.5px dashed rgba(201,161,90,.7);border-radius:19px 19px 5px 5px;box-sizing:border-box;flex:none}
'''
CSS += '.qr svg{width:220px!important;height:220px!important;border-radius:0!important}\n'
def joinpage():
    f = lambda n, l: f'<div>{fig(n)}{l}</div>'
    return (f'<div class="bod" style="padding:26px 20px 18px"><span class="kk">You\'re invited</span><h1 class="bigt" style="margin:4px 0 12px">Lasse\'s table</h1><div class="pill"><span>First to 20</span><span>30 s turns</span><span>1 seat free</span></div>'
            f'<div class="fgs" style="margin:16px 0 20px">{f("Lasse", "Lasse")}{f("Sanne", "Sanne")}{f("Ada", "Ada")}<div><u></u>You?</div></div>'
            f'<div class="fld"><span class="kk">Your name</span><div class="inp2">Max</div></div><div class="fld"><span class="kk">Your look</span><button class="tl">{fig("Max", 46)}<span class="g">Blue bowler<small>From your last game</small></span><span style="color:#EBCB8B;font-size:14px;padding-right:6px">Change</span></button></div>'
            f'<div class="fill"></div>{btn("big", "Take a seat")}{btn("txt", "Not now")}</div>')

S, DESK = {}, set()                                                                            # name -> (caption, maker of (html, w, h))
def P(name, cap, fn, **k): S[name] = lambda: phone_page(cap, fn(), **k)
def D(name, cap, fn, **k): DESK.add(name); S[name] = lambda: desk_page(cap, fn(), **k)

RESP = '.fr2{padding:16px 15px 24px}.fr2 .rk{height:43px}.fr2 .win_ .av{--f:98px!important}'
P('a1-lobby-host', 'Lobby, host', lambda: scr(lobby()))
P('a2-settings', 'Table settings, host: a timed game chosen', lambda: scr(lobby() + DM + sheet('Table settings', TIMED + btn('big', 'Done'))))
P('a3-player', 'Options for a player, host', lambda: scr(lobby() + DM + sheet('Max', f'<button class="it">{I["host"]}Make Max the host</button><button class="it r">{I["out"]}Remove from the table</button>', fig_=fig('Max'))))
P('a4-remove', 'Remove a player', lambda: scr(lobby() + DM + dialog('Remove Max?', '<p>Max leaves the table, and can come back in 10 minutes at the earliest.</p>' + two(btn('big', 'Cancel'), btn('red2', 'Remove')), fig_=fig('Max'))))
P('a5-lobby-guest', 'Lobby, guest', lambda: scr(lobby(False)))
P('a6-menu', 'Menu in the game, host', lambda: pgame(M('9'), pg.BARS['9'], DM + menusheet(), on='more'))
P('a7-offline', 'A player is offline, host', lambda: pgame(M('9'), pg.BARS['9'], pg.DIM + dialog('Max is offline', '<p>The seat is held for another 1:42. Only you, the host, see this question.</p>' + two(btn('lin', 'Wait'), btn('big', 'Bot plays')), 'top:62%', fig('Max', off=True))))
P('b1-invite', 'Invite', lambda: scr(lobby(full=False) + DM + sheet('Invite to the table', INVITE)))
P('b2-invited', 'Opening the invite link', lambda: scr(joinpage()))
for n, k in enumerate(LINKS): P(f'b{n + 3}-{k}', LINKS[k][1], lambda k=k: pmsg(message(thin(I[LINKS[k][0]]), *LINKS[k][1:])))
P('c1-display', 'Settings: display', lambda: setpage(0, DISPLAY))
P('c2-sound', 'Settings: sound', lambda: setpage(1, SOUND))
P('c3-access', 'Settings: accessibility', lambda: setpage(2, ACCESS))
P('c4-ask', 'Asking before a Liar call', lambda: pgame(gs.first(sel=(), bubble=None), pg.BARS['2'], pg.DIM + dialog('Call Liar on Sanne?', '<p>Sanne claims <b>2 Queens</b>.<br>Right: <b>+4</b> for you. Wrong: <b>−1</b>.</p>' + two(btn('lin', 'Not yet'), btn('red2', 'Call Liar')), 'top:62%', fig('Sanne'))))
P('d1-result', 'Result with awards', lambda: framed(WINNER('Max') + '<span class="kk" style="margin:10px 0 0">Tonight\'s winner</span>' + wname('Max', 40) + '<p style="margin:4px 0 8px"><b>20 points</b> · you came second</p>' + ranks()
    + '<h2 style="margin:18px 0 10px">Awards of the night</h2><div class="aw">' + ''.join(f'<div><span class="md">{MED[k]}</span><span><b>{t}</b><small>{by(w)}{d}</small></span></div>' for k, t, w, d in NIGHT) + f'</div><div class="fill"></div>{btn("big", "Rematch")}<div class="two" style="margin:6px 0 -14px">{btn("txt", "Game stats")}{btn("txt", "Leave")}</div>'), extra=RESP)
P('d2-stats', 'Game stats', lambda: scr(hd('Game stats', 'close', ll='Close') + '<div class="bod"><p class="mu" style="margin-bottom:8px">First to 20 · 16 rounds · 7 Liar calls</p>' + stat('', 'Cards played', 'Caught bluffing', 'Calls right', cls='h2_')
    + ''.join(stat(stname(n), a, b, c) for n, a, b, c in STATS) + '<div style="border:1px solid rgba(201,161,90,.4);border-radius:8px;padding:14px 16px;margin-top:22px"><span class="kk">Biggest pot</span><p style="margin-top:4px">You won <b>5 extra points</b> with one call.</p></div>'
    f'<div style="border:1px solid rgba(201,161,90,.4);border-radius:8px;padding:14px 16px;margin-top:12px"><span class="kk" style="display:flex;align-items:center;gap:8px"><span style="flex:1">Your bluffs</span><span style="display:flex;align-items:center;gap:6px;letter-spacing:0;text-transform:none;font-weight:500">{I["lock"].replace("<svg ", "<svg style=width:15px;height:15px ")}only you see this</span></span><p style="margin-top:4px">You bluffed <b>8 times</b>, and <b>6</b> got away.</p></div>'
    '<div class="fill"></div><p class="mu sm2" style="text-align:center">Nobody sees how often someone else bluffed.</p></div>'))
P('d3-record', 'Your record', lambda: scr(hd('Your record') + f'<div class="bod">{rechead("On this device since 14 November")}{record()}<div class="fill"></div>{KEEP}{btn("txt", "Erase my record").replace("txt", "txt r_")}</div>'), extra='.r_{color:#FF9A8A;margin-bottom:-12px}')

LOWBAR = lambda: pg.bar_turn(24, play='Play 2 as Queens', on=True).replace(gs.clock_ring(24), RED(5)).replace('<span class="gap"></span>', '<span class="gap"></span><span class="ch_" style="font-size:13px;text-align:right;line-height:1.25">or one random card<br>is played for you</span>' + gs.EYE).replace('class="row"', 'class="row hot"')
P('e1-low', 'Five seconds left', lambda: pgame(low(), '<i class="low" style="width:17%"></i>' + LOWBAR()))
P('e2-ranout', 'Time ran out', lambda: pgame(ranout(), pg.bar_says('Time ran out', 'Your K♠ was played as 1 Queen', f'<span class="mu">{pg.dots("Ada can call you, or play")}</span>', eye=True)))
D('e3-low-desktop', 'Five seconds left', lambda: dgame(low()))
D('e4-ranout-desktop', 'Time ran out', lambda: dgame(ranout()))

P('f1-removed', 'Removed by the host', lambda: pmsg(REMOVED))
P('f2-ended', 'The host ended the game', lambda: pmsg(ENDED))
P('f3-newhost', 'You are now the host', lambda: pgame(newhost(), pg.bar_turn(27, right=gs.EYE), toast('left:60px;right:10px;top:62px', 'host', 'You are the host now', 'Max left the table. The host tools are in the ⋯ menu.', '<u style="right:4px"></u>'), on='more'))
P('f4-bot', 'A bot takes over', lambda: pgame(botmax(), pg.bar_says('Sanne\'s turn', pg.dots('Sanne can call Max, or play'), eye=True), toast('left:16px;right:16px;top:66px', fig('Max', bot=True), 'A bot plays for Max now', 'Max can take the seat back later.')))
P('f5-nocode', 'Unknown table code', lambda: scr(hd('Join a table') + f'<div class="bod">{NOCODE()}<div class="fill"></div>{btn("big", "Take a seat")}{btn("txt", "Browse open tables")}</div>'))
P('f6-notables', 'No open tables', lambda: scr(hd('Open tables', right=ib('reload', 'Look again')) + f'<div class="bod" style="align-items:center;text-align:center"><div class="fill"></div>{EMPTY}<div style="flex:1.2"></div>{btn("big", "Start a table")}<div style="height:10px;flex:none"></div>{btn("lin", "Join with a code")}</div>'))
P('f7-norecord', 'Your record, still empty', lambda: scr(hd('Your record') + f'<div class="bod">{rechead("Your first game is still to come")}{record(True)}<div class="fill"></div>{KEEP}<div style="height:12px;flex:none"></div>{btn("big", "Play a game")}</div>'))
D('g1-removed-desktop', 'Removed by the host', lambda: dmsg(REMOVED))
D('g2-ended-desktop', 'The host ended the game', lambda: dmsg(ENDED))
D('g3-newhost-desktop', 'You are now the host', lambda: lit(dgame(newhost(), toast('right:12px;top:66px;width:350px', 'host', 'You are the host now', 'Max left the table. The host tools are in the ⋯ menu.', '<u style="right:16px"></u>'))))
D('g4-bot-desktop', 'A bot takes over', lambda: dgame(botmax(), toast('left:610px;top:76px;width:360px', fig('Max', bot=True), 'A bot plays for Max now', 'Max can take the seat back later.')))
D('g5-nocode-desktop', 'Unknown table code', lambda: dwin(f'{wh("Join a table")}{NOCODE()}<div style="height:8px"></div>{two(btn("lin", "Browse open tables"), btn("big", "Take a seat"))}', 500))
D('g6-notables-desktop', 'No open tables', lambda: dwin(f'{wh("Open tables", AGAIN(), 26)}{EMPTY}<div style="height:26px"></div>{two(btn("lin", "Join with a code"), btn("big", "Start a table"))}', 560, 'ctr'))
D('g7-norecord-desktop', 'Your record, still empty', lambda: dwin(f'{recwin("Your first game is still to come")}{record(True, 4)}{KEEP}<div style="height:16px"></div><div style="width:240px">{btn("big", "Play a game")}</div>', 900))

P('h1-end', 'End the game for everyone?', lambda: pgame(gs.first(sel=(), bubble=None), pg.BARS['2'], pg.DIM + dialog('End the game for everyone?', CONF_END, UNDER)))
P('h2-reset', 'Erase my record?', lambda: scr(S['d3-record']()[0].split('<div class="scr">')[1].split('</div></div></div>\n</x-dc>')[0] + DM + dialog('Erase your record?', CONF_RESET)), extra='.r_{color:#FF9A8A;margin-bottom:-12px}')
D('h3-end-desktop', 'End the game for everyone?', lambda: dgame(gs.first(sel=(), bubble=None, left=gs.yours(28), right=gs.CHOOSE), DM + dialog('End the game for everyone?', CONF_END, ABOVE)))
D('h4-reset-desktop', 'Erase my record?', lambda: dwin(f'{recwin("On this device since 14 November")}{record(w=4)}{KEEP}<button class="txt" style="width:auto;align-self:flex-start;padding:0;color:#FF9A8A;margin-bottom:-14px">Erase my record</button>', 900) + DM + dialog('Erase your record?', CONF_RESET, 'left:420px;right:auto;width:440px'))

# ------------------------------------------------------------------ reading aids: high contrast, larger text, long names
def plain_room(cam, rid, m):
    """High contrast: no room, a plain table, only players and cards."""
    gs.seat_players(m); y = sc.TY
    b = f'<rect width="{sc.W}" height="{sc.H}" fill="#000"/>'
    for k in sorted(sc.SEATED, key=lambda k: -cam.depth(*sc.SEATS_BEHIND[k])): b += ph.side_player(cam, rid, k) if sc.W == ph.PW and k != 'far' else sc.seated_player(cam, rid, k)
    b += sc.pedestal(cam, rid) + sc.p3.table_base(cam, sc.TAB['a'], sc.TAB['b'], sc.TAB['r'], y) + sc.p3.poker_table(cam, rid, sc.TAB['a'], sc.TAB['b'], sc.TAB['r'], y, felt=('#4A1620', '#3C111A', '#300D14'))
    b = b.replace('#0B0605', '#000')
    return b + gs.zones(cam, rid, m).replace('stroke-opacity=".9" stroke-width="1.6"', 'stroke-width="3"').replace('opacity=".55"', 'opacity=".75"') + sc.fig_flat(*sc.LOOK['you'], *sc.you_box(cam)), sc.defs_all(rid)
def hc_phone(m, bar):
    def rs(cam, rid, m, mode):
        sc.LIFT.update(left=17, far=12, right=17); gs.ZONE.update(pg.ZONES['b']); gs.CARD[:] = [.23, .33, .3, .26]; b, d = plain_room(cam, rid, m); return ph.wrap(rid, b, d)
    old, pg.room_svg = pg.room_svg, rs; o = pgame(m, bar); pg.room_svg = old; return o
def hc_desk(m):
    b, d = plain_room(CD, 'hc', m); svg = f'<svg class="scene" width="980" height="740" viewBox="0 0 980 740" aria-hidden="true"><defs>{d}</defs>{sc.unlay(b)}</svg>'
    return gs.TOP('', m.clock) + gs.side(m, gs.chat(m)) + gs.room(CD, svg, m)
HC = """.av.av>b{border-color:#fff;color:#fff}.bt{color:#fff}.ph,.dk,.topbar,.bar_,.side_,.stage_,.sr,.top{background:#000!important;color:#fff!important}.plate{background:#000;border:2px solid #FFD97A;color:#fff}.plate .sc,.code b,.q,.yt,.ti,.ah,.pts_,.tiles b{color:#FFE08F!important}.plate.me{border-color:#fff;box-shadow:0 0 0 3px #FFD97A}.plate i{height:3px;background:#FFD97A}.cnt,.cd{background:#fff;color:#000}.cd.red{color:#B00D16}.cd .s{font-weight:700}.no{border:2px solid #FFD97A;color:#FFE08F;background:#000;width:20px;height:20px}
.k,.rd,.muted,.code,.sn small,.tiles small,.as,.sh{color:#fff!important}.pot{background:#000;border:2px solid #FFD97A;color:#FFE08F}.clm{background:#000;color:#fff;border:2px solid #fff;border-radius:5px;padding:2px 8px;text-shadow:none}.clm b{color:#FFE08F}.topbar,.top{border-bottom:2px solid #FFD97A!important}.bar_{border-top:2px solid #FFD97A;box-shadow:none}.side_{border-right:2px solid #FFD97A}.sr{border-bottom:1px solid #fff}.sr.on{background:#2B2208!important;box-shadow:inset 6px 0 0 #FFD97A}.bar{background:#555}.bar i{background:#FFD97A}
.yes{background:#FFD97A;color:#000}.no_{background:#000;color:#fff;border:3px solid #FF7A66}.b.no_ small{color:#fff}.m{background:#000;border:2px solid #fff;color:#fff}.mine{background:#FFD97A;color:#000;border-color:#FFD97A}.wr input,.eye,.tiles div{border:2px solid #fff!important;background:#000}.wr input::placeholder{color:#fff}.eye{color:#fff}.ph .eye{border:0!important}.go{background:#FFD97A}.ct,.wr{border-top:2px solid #FFD97A}.stage_:after{background:linear-gradient(transparent,#000 62%)}.ph .tc{margin-top:16px}.sel{outline:4px solid #FFD97A}.sn em{background:#FFD97A;color:#000}.lit{display:none}
"""
BIGP = """.bt{width:20px;height:20px}.plate{font-size:17px;height:36px;gap:6px;padding:0 8px 1px 5px}.plate .sc{font-size:22px}.cnt{font-size:16px;line-height:21px;padding:1px 7px}.no{width:22px;height:22px;font-size:14px}.crown{width:18px;height:14px}.pl[style*="324px"]{top:322px!important}.pl[style*="286px"]{top:284px!important}.pl[style*="532px"]{top:506px!important;left:236px!important}
.clm.p2{font-size:18px;top:386px!important}.clm.p2.right{right:62px!important}.clm.p2 b{font-size:19px}.k{font-size:14px;letter-spacing:.06em}.q{font-size:31px}.pot{font-size:17px}.tc{margin-top:18px}.cd.sm{width:52px;height:72px}.cd.sm .r{font-size:19px}.cd.sm .s{font-size:27px}.code{font-size:14px;letter-spacing:.06em;gap:6px}.code b{font-size:21px;letter-spacing:.1em}.rd{font-size:16px}
.bar_{height:146px;padding-top:8px}.hand{bottom:134px}.hand .cd{width:76px;height:108px;margin:0 -7px}.hand .cd .r{font-size:27px}.hand .cd .s{font-size:40px;padding-top:12px}.hand .jk .r{font-size:15px}.yt{font-size:25px}.clk{font-size:19px}.clk svg{width:22px;height:22px}.ch_{font-size:18px}.b{height:68px;font-size:17px;letter-spacing:.01em}.b small{font-size:15px}.row{height:40px}.eye svg{width:27px;height:27px}
"""
BIGD = """.bt{width:20px;height:20px}.plate{font-size:18px;height:38px;gap:7px;padding:0 9px 1px 6px}.plate .sc{font-size:23px}.plate .crown{width:17px;height:13px;margin:0 -2px}.cnt{font-size:16px;line-height:21px}.no{width:23px;height:23px;font-size:14px}.clm{font-size:18px;margin-top:6px}.k{font-size:14px;letter-spacing:.08em}.q{font-size:35px}.pot{font-size:17px}.tc{margin:-3px 0 0 -26px}.sh{font-size:16px;padding-top:12px}.ti{font-size:25px}.sr{height:68px;gap:9px;padding:0 14px 0 10px}.sn{font-size:19px;gap:6px}.sn small{font-size:15px}.sn em{font-size:13px;letter-spacing:.04em;padding:2px 5px}.pts_{font-size:29px;width:34px}.av.av>b{font-size:12px}.bar{margin-top:5px}
.tiles{padding:10px 14px}.tiles small{font-size:15px}.tiles b{font-size:24px}.tiles div{padding:5px 9px}.m{font-size:18px;max-width:225px}.m b{font-size:15px}.wr input{font-size:18px}.go{font-size:16px}.cth{padding-top:8px}.act{top:580px;width:240px}.act.l{left:36px}.act.r{right:36px}.ah{font-size:30px}.clk{font-size:19px}.clk svg{width:22px;height:22px}.ah2{font-size:19px}.b{height:62px;font-size:18px;letter-spacing:.03em}.as{font-size:17px;white-space:nowrap}.hand .cd{width:92px;height:132px;margin:0 -9px}.hand .cd .r{font-size:32px}.hand .cd .s{font-size:46px;padding-top:14px}.hand .jk .r{font-size:18px}.pl[style*="top:5"]{margin-left:12px}
"""
LONG = {'Max': 'Maximilian Groenveld', 'Sanne': 'Bartholomeus Janssen', 'Ada': 'Alexandrina Winterly'}                  # 20 letters, the most a name can have
for a_, b_ in LONG.items(): gs.LOOKS[b_] = gs.LOOKS[a_]; gs.NAMEC[b_] = gs.NAMEC[a_]; assert len(b_) == 20
gs.BOTS.add(LONG['Ada'])
def longm(turn='You', **k):
    X, B, L = LONG['Max'], LONG['Sanne'], LONG['Ada']
    m = Moment([(X, 11, 4, 1), (B, 8, 3, 2), ('You', 9, 5, 0), (L, 6, 5, 0)], 'You', B, sel=(0, 4), talk=[(LONG.get(w, w), t) for w, t in gs.TALK], **k) if turn == 'You' else Moment([(X, 11, 4, 1), (B, 8, 3, 2), (L, 6, 5, 0), ('You', 9, 5, 0)], L, B)
    m.bots = (L,); return m
NAMES = '.plate{height:37px;gap:4px;padding-left:5px;padding-right:5px}.plate .n{max-width:92px;width:min-content;white-space:normal;overflow:hidden;text-overflow:ellipsis;font-size:12px;line-height:1.1}.pl[style*="286px"]{top:280px!important}.pl[style*="324px"]{margin:0 -3px}.sn{flex-wrap:wrap;gap:0 7px;line-height:1.3}.sr .bar{margin-top:4px}.sr{height:62px}.side_ .sn{font-size:14.500px;letter-spacing:-.01em}.side_ .sr{gap:9px;padding:0 14px 0 12px}'

YOURS = lambda: gs.first(bubble=None)
P('i1-contrast', 'High contrast', lambda: hc_phone(YOURS(), pg.MINE.replace('#5A4630', '#777').replace('#EBCB8B', '#FFD97A')), extra=HC)
P('i2-large', 'Text size: Larger', lambda: pgame(YOURS(), pg.MINE), extra=BIGP)
P('i3-names', 'Names of 20 letters', lambda: pgame(longm('L'), pg.bar_says("Alexandrina Winterly's turn", pg.dots('They can call Bartholomeus Janssen, or play'), eye=True)), extra=NAMES)
P('i4-names-list', 'Names of 20 letters, turn order', lambda: pgame(longm('L'), '', pg.standings(longm('L')), on='stats'), extra=NAMES)
D('i5-contrast-desktop', 'High contrast', lambda: hc_desk(YOURS()), extra=HC)
D('i6-large-desktop', 'Text size: Larger', lambda: dgame(YOURS()), extra=BIGD)
D('i7-names-desktop', 'Names of 20 letters', lambda: dgame(longm(left=gs.yours(), right=gs.play('2 cards chosen', 'Play 2 as Queens', 'Choose 1 to 3 cards'))).replace(' claims</span> <b>', '</span><br>claims <b>'), extra=NAMES + '.clm{margin-top:9px;text-align:center}.pl[style*="left:332px"]{margin-left:-14px}.pl[style*="left:648px"]{margin-left:16px}')

# ------------------------------------------------------------------ other screens: small phones, phone on its side, tablets, large
SHORT = '.ph{height:694px;zoom:%s;clip-path:inset(0)}.room{top:-79px;clip-path:inset(100px 0 0)}.eye{height:54px;width:54px;margin:-9px -11px -9px -4px}.ib{width:46px;height:46px}'                              # the band moves out of the picture, the table stays whole
P('j1-375', 'Small phone, 375 × 667', lambda: pgame(YOURS(), pg.MINE), w=375, h=667, extra=SHORT % .9617)
P('j2-320', 'Smallest phone, 320 × 568', lambda: pgame(YOURS(), pg.MINE), w=320, h=568, extra=SHORT % .8206 + """
.plate{font-size:15px;height:32px;gap:5px}.plate .sc{font-size:19px}.cnt{font-size:14px}.no{width:20px;height:20px;font-size:13px}.clm.p2{font-size:16px}.clm.p2 b{font-size:17px}.k{font-size:13px;letter-spacing:.06em}.q{font-size:27px}.pot{font-size:15px}.pl[style*="324px"]{top:326px!important}.pl[style*="532px"]{top:522px!important}.tc{margin-top:8px}.code{font-size:13px}.code b{font-size:20px}.rd{font-size:15px;margin-right:0}.ib{width:54px;height:54px}.ib svg{width:25px;height:25px}.code{letter-spacing:.08em}
.yt{font-size:23px}.clk,.ch_{font-size:17px}.b{height:62px;font-size:16px;letter-spacing:.02em}.b small{font-size:14px}.bar_{height:132px}.hand{bottom:118px}""")
def split(m, wide=0):
    """The room with everything that lies in it, and the hand with the buttons, so each screen size can place them itself."""
    head, svg = gs.scene_svg(CD, m); r = gs.room(CD, svg, m); r = r[r.index('<svg'):]; k = r.index('<div class="hand">'); return r[:k], r[k:-len('</div>')]
def fit(o, w, h, k, x, y): return f'<div style="position:absolute;width:{w}px;height:{h}px;overflow:hidden" class="fit"><div style="position:absolute;left:{x}px;top:{y}px;width:980px;height:740px;transform-origin:0 0;transform:scale({k})">{o}</div></div>'
ICS = lambda *n: '<div style="display:flex">' + ''.join(ph.ib(i, l) for i, l in n) + '</div>'
ALLI = (('stats', 'Standings'), ('chat', 'Chat'), ('more', 'Menu'))
def sideways(m=None, bar=None):
    m = m or YOURS(); a, _ = split(m)
    return (fit(a, 548, 390, .8, -118, -164) + f'<div class="pn"><div class="pnt"><span class="code"><b>K7Q2X</b></span>{ICS(*ALLI)}</div>{pg.hand(m)}<div class="pnb">{bar or pg.MINE}</div></div>')
SIDE = """.pl{transform:translate(-50%,-50%) scale(1.13)}.pl.you_{transform:translate(0,-50%) scale(1.13);transform-origin:0 50%}.clm{transform:translate(-50%,-50%) scale(1.13)}.tc{transform:translate(-50%,-50%) scale(1.08);margin-top:-7px}.pn{position:absolute;right:0;top:0;bottom:0;width:296px;background:#1A0E11;border-left:1px solid rgba(201,161,90,.35);overflow:hidden}.pnt{display:flex;align-items:center;justify-content:space-between;height:48px;padding:0 4px 0 16px;border-bottom:1px solid rgba(201,161,90,.25)}.code b{font:700 17px 'Playfair Display',serif;letter-spacing:.14em;color:#EBCB8B}.ib{width:44px;height:44px}
.pn .hand{left:0;right:0;top:80px;bottom:auto}.pn .hand .cd{width:62px;height:90px;margin:0 -8px}.pn .hand .cd .r{font-size:20px;top:6px;left:8px}.pn .hand .cd .s{font-size:32px}.pn .hand .jk .r{font-size:12px}.pnb{position:absolute;left:14px;right:14px;bottom:12px}.row{display:flex;align-items:center;gap:8px;height:40px;white-space:nowrap}.yt{font:italic 700 20px 'Playfair Display',serif;color:#EBCB8B}.gap{flex:1}.ch_{font-size:14px;font-weight:600}.pnb .row{border:0}.pnb .eye{flex:none;width:44px;height:44px;margin:0 -10px 0 -12px;border:0;background:none}.pnb .eye svg{width:22px;height:22px}.bts{display:flex;flex-direction:column-reverse;gap:8px}.bts .b{height:54px}.b small{display:block;font:500 12px 'DM Sans',sans-serif;letter-spacing:0;text-transform:none;margin-top:3px}.b.no_ small{color:#E9C9BE}"""
D('j3-sideways', 'Phone on its side, 844 × 390', sideways, w=844, h=390, extra=SIDE)
EYE44 = '.eye{width:44px;height:44px;margin-top:-14px;margin-bottom:4px}.eye svg{width:22px;height:22px}'
def portrait():
    m = YOURS(); a, b = split(m); s = gs.side(m); rows = re.search(r'</div>(<div class="sr.*)<div class="tiles">', s)[1]
    return (gs.TOP().replace(ph.ib('more', 'Menu'), f'<span class="rp">Round <b>IV</b></span><span class="rp">Pot <b>3</b></span>{ph.ib("chat", "Chat")}{ph.ib("more", "Menu")}') + f'<div class="gr">{rows}</div>'
            f'<div style="position:absolute;top:176px;left:0;width:820px;height:888px;overflow:hidden" class="stage_ st2">{fit(a, 820, 888, 1.2, -178, 0)}{b}</div>'
            f'<div class="ctb">{gs.msg(*m.talk[-1])}<div class="wr" style="border:0;flex:1;padding:0">{gs.box()[16:-6]}</div></div>')
PORT = """.gr{position:absolute;left:0;right:0;top:60px;display:grid;grid-template-columns:1fr 1fr;background:#1A0E11;z-index:2}.gr .sr:nth-child(odd){border-right:1px solid rgba(201,161,90,.2)}.rp{display:flex;align-items:baseline;gap:7px;font-size:13px;color:#C3B093;margin-right:20px;align-self:center}.rp b{font:italic 700 19px 'Playfair Display',serif;color:#EFE3CC}.st2{left:0!important}.act.l{left:18px}.act.r{right:18px}.act{top:auto;bottom:22px;width:188px}.eye{width:44px;height:44px;margin-top:-14px;margin-bottom:4px}.eye svg{width:22px;height:22px}.st2 .hand{bottom:26px}.stage_:after{z-index:0}
.ctb{position:absolute;left:0;right:0;bottom:0;height:116px;box-sizing:border-box;background:#1A0E11;border-top:1px solid rgba(201,161,90,.35);display:flex;align-items:center;gap:20px;padding:0 24px}.ctb .mr{align-self:center;flex:none}.ctb .m{max-width:none}"""
D('j4-tablet', 'Tablet upright, 820 × 1180', portrait, w=820, h=1180, extra=PORT)
def tablet2():
    m = YOURS(); a, b = split(m); return gs.TOP() + gs.side(m, gs.chat(m)) + f'<div class="stage_" style="left:300px;width:880px;height:760px">{fit(a, 880, 760, 1.027, -63, 0)}{b}</div>'
D('j5-tablet-side', 'Tablet on its side, 1180 × 820', tablet2, w=1180, h=820, extra='.act.l{left:22px}.act.r{right:22px}.act{top:619px}' + EYE44)
def wide():
    m = YOURS(); a, b = split(m); a = a.replace('<svg class="scene"', '<svg class="scene" style="overflow:visible"', 1)
    a = re.sub(r'<rect width="980"', '<rect x="-190" width="1360"', a)
    i = a.index('fill="url(#r9fold'); i = a.rindex('<polygon', 0, i); e = a.index('/>', a.rindex('fill="#3E0C1C"')) + 2; cur = a[i:e]          # the curtain runs on to both sides
    a = a[:i] + ''.join(f'<g transform="translate({d})">{cur}</g>' for d in (-951.8, 951.8)) + a[i:]
    return '<div class="zm">' + gs.TOP() + gs.side(m, gs.chat(m)) + f'<div class="stage_" style="left:300px;width:1122px;height:740px">{fit(a, 1122, 740, 1, 71, 0)}{b}</div></div>'
D('j6-large', 'Large screen, 1920 × 1080', wide, w=1920, h=1080, extra='.zm{position:absolute;left:0;top:0;width:1422px;height:800px;zoom:1.35}.act.l{left:137px}.act.r{right:137px}')

def main(pre):
    """Draw the screens in S (all, or those named on the command line) into out/<pre>-<name>.dc.html."""
    global CD, CP
    want = [k for k in S if len(sys.argv) == 1 or any(k.startswith(a) for a in sys.argv[1:])]
    child = os.fork(); desk = child == 0                                         # camera and table differ: the desktop screens get a process of their own
    if desk: CD = Cam(**CAMP)
    else: ph.setup(ph.hb, pr.sp, pr.tr, pr.jb); CP = pr.camera()
    for k in want:
        if (k in DESK) != desk: continue
        h, w, hh = S[k](); miss = set(re.findall(r'url\(#([^)]+)\)', h)) - set(re.findall(r'\bid="([^"]+)"', h)); assert not miss, (k, miss)
        open(os.path.join(ph.BASE, 'out', f'{pre}-{k}.dc.html'), 'w').write(h); print(f'{pre}-{k} {w} {hh}', flush=True)
    if desk: os._exit(0)
    sys.exit(os.waitstatus_to_exitcode(os.wait()[1]))

if __name__ == '__main__': main('ms')
