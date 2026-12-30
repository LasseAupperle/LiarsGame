"""Background picker options A-D (desktop 1280x800 + phone 390x844), clickable boards for the design canvas.
Usage: python3 picker.py urls.json   (urls.json: {"room-jazz": "...", "game-jazz": "...", ...})"""
import json, os, sys
U = json.load(open(sys.argv[1]))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')

ROOMS = [('jazz', 'Jazz club', 'Live band, footlights and a long bar.', True),
         ('speakeasy', 'Speakeasy back room', 'Brick walls, whiskey barrels and a hidden door.', False),
         ('train', 'Night train', 'The last carriage, rolling through the night.', False),
         ('herringbone', 'Herringbone lounge', 'A crackling fire and a gramophone.', False)]
# which part of the room a narrow crop shows (object-position)
TALL = {'jazz': '34%', 'speakeasy': '95%', 'train': '50%', 'herringbone': '95%'}
BAND = {'jazz': '50% 13%', 'speakeasy': '50% 13%', 'train': '50% 13%', 'herringbone': '50% 13%'}

CSS = '''body{margin:0}
a{color:#D8B46E}a:hover{color:#EBCB8B}
.board{box-sizing:border-box;width:1810px;height:960px;background:#0C0607;padding:40px;display:flex;gap:60px;align-items:flex-start;font-family:'DM Sans',system-ui,sans-serif;color:#EFE3CC}
.fr{display:flex;flex-direction:column;gap:10px;flex:none}
.cap{height:26px;font-family:'Playfair Display',Georgia,serif;font-style:italic;font-weight:700;font-size:20px;color:#EBCB8B;white-space:nowrap}
.dk{width:1280px;height:800px;box-sizing:border-box;background:#140B0D;position:relative;overflow:hidden}
.ph{width:390px;height:844px;box-sizing:border-box;background:#140B0D;position:relative;overflow:hidden}
.h{font-family:'Playfair Display',Georgia,serif}
.muted{color:#BBA98E}
button{font-family:'DM Sans',sans-serif;color:#EFE3CC;cursor:pointer;box-sizing:border-box}
button:focus-visible{outline:3px solid #FFF2CF;outline-offset:3px}
.btn{height:54px;border-radius:6px;border:0;font-weight:700;font-size:14px;letter-spacing:.12em;text-transform:uppercase;display:flex;align-items:center;justify-content:center;padding:0 26px;white-space:nowrap}
.bp{background:#C9A15A;color:#1E1406}
.ib{width:48px;height:48px;border-radius:8px;border:0;background:transparent;display:flex;align-items:center;justify-content:center;padding:0;flex:none}
.ib svg{width:22px;height:22px}
.ib.solid{background:rgba(20,11,13,.78);border:1px solid rgba(201,161,90,.45)}
.def{font-size:11px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:#EBCB8B;border:1px solid rgba(201,161,90,.6);border-radius:3px;padding:2px 7px;background:#1F1215;white-space:nowrap}
.pic{display:block;object-fit:cover;position:absolute;inset:0;width:100%;height:100%}
.big{transition:opacity .35s}
@media (prefers-reduced-motion:reduce){.big,.door,.slide{transition:none!important}}
.th{position:relative;display:block;padding:0;border:1.5px solid rgba(201,161,90,.35);border-radius:8px;background:#1F1215;overflow:hidden;text-align:left}
.th.on{border-color:#EBCB8B;box-shadow:0 0 0 2px #EBCB8B}
.tick{position:absolute;right:8px;top:8px;width:26px;height:26px;border-radius:50%;background:#EBCB8B;color:#1E1406;display:flex;align-items:center;justify-content:center}
.tick svg{width:16px;height:16px}
.scrim{position:absolute;inset:0;background:rgba(10,5,6,.68)}
.win{background:#1F1215;border:1px solid #C9A15A;outline:1px solid rgba(201,161,90,.3);outline-offset:6px;box-shadow:0 24px 60px rgba(0,0,0,.6);box-sizing:border-box}
.sheet{position:absolute;left:0;right:0;bottom:0;background:#1F1215;border-top:1px solid #C9A15A;border-radius:18px 18px 0 0;padding:10px 18px 22px;display:flex;flex-direction:column;gap:14px;box-shadow:0 -18px 40px rgba(0,0,0,.6);box-sizing:border-box}
.grab{width:40px;height:4px;border-radius:2px;background:rgba(239,227,204,.3);align-self:center}
.lobbyrow{display:flex;align-items:center;gap:12px;min-height:60px;padding:0 8px;border-bottom:1px solid rgba(201,161,90,.18)}
.door{position:relative;padding:0;border:0;overflow:hidden;background:#140B0D;text-align:left;min-width:0;transition:flex-grow .35s}
.slide{transition:left .35s}
.row4{display:flex;align-items:center;gap:14px;width:100%;padding:8px;border:1.5px solid transparent;border-radius:8px;background:transparent;text-align:left}
.row4.on{border-color:#EBCB8B;background:rgba(235,203,139,.10)}'''

I = lambda d: f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
BACK, CLOSE = I('<path d="M15 5 L8 12 L15 19"></path>'), I('<path d="M6 6 L18 18 M18 6 L6 18"></path>')
PREV, NEXT = BACK, I('<path d="M9 5 L16 12 L9 19"></path>')
DOTS = I('<path d="M5 12 h.01 M12 12 h.01 M19 12 h.01" stroke-width="3"></path>')
TICK = '<sc-if value="{{ r.sel }}" hint-placeholder-val="{{ false }}"><span class="tick">' + I('<path d="M5 12.5 L10 17.5 L19 7" stroke-width="3"></path>') + '</span></sc-if>'
DEF = '<sc-if value="{{ r.def }}" hint-placeholder-val="{{ false }}"><span class="def">Default</span></sc-if>'
DEF1 = '<sc-if value="{{ cur.def }}" hint-placeholder-val="{{ true }}"><span class="def">Default</span></sc-if>'
ONLY = 'Only changes your own screen. Remembered on this device.'

def loop(body, n=4): return f'<sc-for list="{{{{ rooms }}}}" as="r" hint-placeholder-count="{n}">{body}</sc-for>'
def bigs(pos='50% 0%', kind='room'):
    return loop(f'<img class="pic big" src="{{{{ r.{kind} }}}}" alt="" style="object-position: {pos}; opacity: {{{{ r.op }}}}">')
def thumb(style, pos='50% 22%'):
    return loop(f'<button class="th {{{{ r.on }}}}" onClick="{{{{ r.pick }}}}" aria-pressed="{{{{ r.pressed }}}}" aria-label="{{{{ r.name }}}}" style="{style}"><img class="pic" src="{{{{ r.room }}}}" alt="" style="object-position: {pos}">{TICK}</button>')

def lobby(phone=False):
    head = ('<div style="height: 56px; display: flex; align-items: center; justify-content: center; border-bottom: 1px solid rgba(201,161,90,.25)"><span class="h" style="font-size: 20px; font-weight: 700; font-style: italic">The Lobby</span></div>' if phone else
            '<div style="height: 64px; display: flex; align-items: center; padding: 0 28px; border-bottom: 1px solid rgba(201,161,90,.25)"><span class="h" style="font-style: italic; font-weight: 700; font-size: 24px; color: #EBCB8B">Liars Game</span></div>')
    rows = ''.join(f'<div class="lobbyrow"><span style="width: 14px; height: 14px; border-radius: 50%; background: {c}"></span><span style="font-weight: 600">{n}</span></div>' for n, c in (('Lasse', '#D4A93E'), ('Sanne', '#C8414B'), ('Ada', '#3E9C8A'), ('Max', '#4A6FD0')))
    return head + (f'<div style="padding: 18px 20px">{rows}</div>' if phone else f'<div style="width: 820px; margin: 60px auto; padding: 30px; box-sizing: border-box; background: #1F1215; border: 1px solid rgba(201,161,90,.55)">{rows}</div>')

# ---- A: step inside, full screen
A_D = f'''<div style="position: absolute; left: 0; top: 0; width: 1040px; height: 800px">{bigs()}
<div style="position: absolute; inset: 0; background: linear-gradient(180deg, rgba(12,6,7,.75) 0, rgba(12,6,7,0) 110px, rgba(12,6,7,0) 540px, rgba(12,6,7,.94) 720px)"></div>
<div style="position: absolute; left: 20px; top: 16px; display: flex; align-items: center; gap: 12px"><button class="ib solid" aria-label="Back to the lobby">{BACK}</button><h1 class="h" style="margin: 0; font-size: 26px; font-style: italic; color: #EBCB8B">Choose your room</h1></div>
<button class="ib solid" aria-label="Previous room" onClick="{{{{ prev }}}}" style="position: absolute; left: 20px; top: 376px">{PREV}</button>
<button class="ib solid" aria-label="Next room" onClick="{{{{ next }}}}" style="position: absolute; right: 20px; top: 376px">{NEXT}</button>
<div style="position: absolute; left: 36px; right: 36px; bottom: 32px; display: flex; align-items: flex-end; justify-content: space-between; gap: 24px">
<div style="display: flex; flex-direction: column; gap: 6px"><div style="display: flex; align-items: center; gap: 14px"><span class="h" style="font-size: 46px; line-height: 1.1; font-style: italic; font-weight: 700">{{{{ cur.name }}}}</span>{DEF1}</div><span style="font-size: 17px">{{{{ cur.desc }}}}</span><span class="muted" style="font-size: 13px">{ONLY}</span></div>
<button class="btn bp">Use this room</button></div></div>
<div style="position: absolute; right: 0; top: 0; width: 240px; height: 800px; box-sizing: border-box; padding: 20px 20px 20px; background: #1A0E11; border-left: 1px solid rgba(201,161,90,.3); display: grid; grid-template-rows: repeat(4, minmax(0, 1fr)); gap: 14px">
{loop(f'<div style="display: flex; flex-direction: column; gap: 6px; min-height: 0"><button class="th {{{{ r.on }}}}" onClick="{{{{ r.pick }}}}" aria-pressed="{{{{ r.pressed }}}}" aria-label="{{{{ r.name }}}}" style="flex: 1; min-height: 0; width: 100%"><img class="pic" src="{{{{ r.room }}}}" alt="" style="object-position: 50% 10%">{TICK}</button><span style="font-size: 14px; font-weight: 600">{{{{ r.name }}}}</span></div>')}
</div>'''
A_P = f'''<div style="position: absolute; left: 0; top: 0; width: 390px; height: 560px">{bigs()}
<div style="position: absolute; inset: 0; background: linear-gradient(180deg, rgba(12,6,7,.8) 0, rgba(12,6,7,0) 110px, rgba(20,11,13,0) 380px, #140B0D 548px)"></div></div>
<div style="position: absolute; left: 12px; top: 12px; display: flex; align-items: center; gap: 10px"><button class="ib solid" aria-label="Back to the lobby">{BACK}</button><h1 class="h" style="margin: 0; font-size: 22px; font-style: italic; color: #EBCB8B">Choose your room</h1></div>
<div style="position: absolute; left: 20px; right: 20px; bottom: 22px; display: flex; flex-direction: column; gap: 16px">
<div style="display: flex; flex-direction: column; gap: 6px"><div style="display: flex; align-items: center; gap: 10px; min-height: 40px"><span class="h" style="font-size: 30px; line-height: 1.15; font-style: italic; font-weight: 700">{{{{ cur.name }}}}</span>{DEF1}</div><span style="font-size: 15px">{{{{ cur.desc }}}}</span></div>
<div style="display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px">{thumb('height: 96px', '50% 0%')}</div>
<button class="btn bp">Use this room</button>
<span class="muted" style="font-size: 12px; text-align: center">{ONLY}</span></div>'''

# ---- B: window with four cards, same family as "Your look"
def card(h, fs, desc):
    d = '<span class="muted" style="font-size: 13px; font-weight: 400">{{ r.desc }}</span>' if desc else ''
    return loop(f'<button class="th {{{{ r.on }}}}" onClick="{{{{ r.pick }}}}" aria-pressed="{{{{ r.pressed }}}}"><span style="position: relative; display: block; height: {h}px"><img class="pic" src="{{{{ r.room }}}}" alt="" style="object-position: 50% 12%">{TICK}</span><span style="display: flex; flex-direction: column; gap: 3px; padding: {"10px 14px 12px" if desc else "8px 10px 10px"}"><span style="display: flex; align-items: center; justify-content: space-between; gap: 6px; font-size: {fs}px; font-weight: 700">{{{{ r.name }}}}{DEF if desc else ""}</span>{d}</span></button>')
B_D = f'''{lobby()}<div class="scrim" aria-hidden="true"></div>
<div class="win" role="dialog" aria-label="Your room" style="position: absolute; left: 190px; top: 30px; width: 900px; height: 740px; padding: 24px 28px; display: flex; flex-direction: column; justify-content: space-between">
<div style="display: flex; align-items: baseline; justify-content: space-between"><h1 class="h" style="margin: 0; font-size: 30px; font-style: italic; color: #EBCB8B">Your room</h1><span class="muted" style="font-size: 13px">Only you see it</span></div>
<div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px">{card(196, 16, True)}</div>
<div style="display: flex; align-items: center; justify-content: space-between"><span class="muted" style="font-size: 13px">Remembered on this device</span><button class="btn bp" style="min-width: 130px">Done</button></div></div>'''
B_P = f'''{lobby(True)}<div class="scrim" aria-hidden="true"></div>
<div class="sheet" role="dialog" aria-label="Your room"><div class="grab"></div>
<div style="display: flex; align-items: baseline; justify-content: space-between"><h1 class="h" style="margin: 0; font-size: 26px; font-style: italic; color: #EBCB8B">Your room</h1><span class="muted" style="font-size: 12px">Only you see it</span></div>
<div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px">{card(142, 13, False)}</div>
<button class="btn bp">Done</button></div>'''

# ---- C: four doors
C_D = f'''<div style="position: absolute; inset: 0; display: flex; gap: 3px; background: #C9A15A">
{loop(f"""<button class="door" onClick="{{{{ r.pick }}}}" aria-pressed="{{{{ r.pressed }}}}" style="flex: {{{{ r.grow }}}} 1 0px"><span style="position: absolute; top: 0; bottom: 0; left: 0; right: 0"><img class="pic" src="{{{{ r.room }}}}" alt="" style="object-position: {{{{ r.tall }}}} 0%; filter: brightness({{{{ r.bri }}}})"></span>
<span style="position: absolute; inset: 0; background: linear-gradient(180deg, rgba(12,6,7,.7) 0, rgba(12,6,7,0) 120px, rgba(12,6,7,0) 500px, rgba(12,6,7,.95) 690px)"></span>
<span style="position: absolute; left: 22px; right: 16px; bottom: {{{{ r.bot }}}}; display: flex; flex-direction: column; align-items: flex-start; gap: 8px"><span class="h" style="font-size: {{{{ r.fs }}}}; line-height: 1.12; font-style: italic; font-weight: 700">{{{{ r.name }}}}</span><sc-if value="{{{{ r.sel }}}}" hint-placeholder-val="{{{{ false }}}}"><span style="font-size: 16px">{{{{ r.desc }}}}</span></sc-if></span></button>""")}
</div>
<div style="position: absolute; left: 20px; top: 16px; display: flex; align-items: center; gap: 12px"><button class="ib solid" aria-label="Back to the lobby">{BACK}</button><h1 class="h ib solid" style="margin: 0; width: auto; padding: 0 16px; background: #140B0D; font-size: 26px; font-style: italic; color: #EBCB8B">Which door tonight?</h1></div>
<div class="slide" style="position: absolute; left: {{{{ btnLeft }}}}; bottom: 30px; width: 560px; display: flex; align-items: center; gap: 18px"><button class="btn bp">Use this room</button><span class="muted" style="font-size: 13px; line-height: 1.4">Only changes your own screen.<br>Remembered on this device.</span></div>'''
C_P = f'''<div style="position: absolute; left: 0; right: 0; top: 72px; bottom: 104px; display: flex; flex-direction: column; gap: 3px; background: #C9A15A">
{loop(f"""<button class="door" onClick="{{{{ r.pick }}}}" aria-pressed="{{{{ r.pressed }}}}" style="flex: {{{{ r.growp }}}} 1 0px; width: 100%"><img class="pic" src="{{{{ r.room }}}}" alt="" style="object-position: {{{{ r.band }}}}; filter: brightness({{{{ r.bri }}}})"><span style="position: absolute; inset: 0; background: linear-gradient(180deg, rgba(12,6,7,0) 25%, rgba(12,6,7,.92) 100%)"></span>
<span style="position: absolute; left: 18px; right: 18px; bottom: 12px; display: flex; flex-direction: column; gap: 3px"><span class="h" style="font-size: 22px; font-style: italic; font-weight: 700">{{{{ r.name }}}}</span><sc-if value="{{{{ r.sel }}}}" hint-placeholder-val="{{{{ false }}}}"><span style="font-size: 14px">{{{{ r.desc }}}}</span></sc-if></span>{TICK}</button>""")}
</div>
<div style="position: absolute; left: 12px; top: 12px; display: flex; align-items: center; gap: 10px"><button class="ib" aria-label="Back to the lobby">{BACK}</button><h1 class="h" style="margin: 0; font-size: 22px; font-style: italic; color: #EBCB8B">Which door tonight?</h1></div>
<div style="position: absolute; left: 20px; right: 20px; bottom: 16px; display: flex; flex-direction: column; gap: 8px"><button class="btn bp">Use this room</button><span class="muted" style="font-size: 12px; text-align: center">{ONLY}</span></div>'''

# ---- D: switch while you play
def rows(w, h):
    return loop(f'<button class="row4 {{{{ r.on }}}}" onClick="{{{{ r.pick }}}}" aria-pressed="{{{{ r.pressed }}}}"><span style="position: relative; flex: none; display: block; width: {w}px; height: {h}px; border-radius: 5px; overflow: hidden"><img class="pic" src="{{{{ r.room }}}}" alt="" style="object-position: 50% 12%"></span><span style="flex: 1; min-width: 0; display: flex; flex-direction: column; align-items: flex-start; gap: 5px; font-size: 15px; font-weight: 600">{{{{ r.name }}}}{DEF}</span></button>')
D_D = f'''{bigs('50% 0%', 'game')}
<div style="position: absolute; right: 0; top: 0; width: 340px; height: 60px; box-sizing: border-box; padding-right: 14px; background: #140B0D; border-bottom: 1px solid rgba(201,161,90,.25); display: flex; align-items: center; justify-content: flex-end"><button class="ib" aria-label="Menu" style="background: rgba(201,161,90,.18)">{DOTS}</button></div>
<div class="win" role="dialog" aria-label="Your room" style="position: absolute; right: 24px; top: 78px; width: 320px; padding: 14px 14px 16px; display: flex; flex-direction: column; gap: 6px">
<div style="display: flex; align-items: center; justify-content: space-between; padding-left: 8px"><h1 class="h" style="margin: 0; font-size: 22px; font-style: italic; color: #EBCB8B">Your room</h1><button class="ib" aria-label="Close">{CLOSE}</button></div>
{rows(112, 78)}
<span class="muted" style="font-size: 12px; line-height: 1.45; padding: 6px 8px 0">{ONLY}</span></div>'''
D_P = f'''<div style="position: absolute; left: 0; right: 0; top: 56px; height: 540px">{bigs()}</div>
<div style="position: absolute; left: 0; right: 0; top: 0; height: 56px; box-sizing: border-box; padding: 0 8px 0 16px; background: #140B0D; border-bottom: 1px solid rgba(201,161,90,.25); display: flex; align-items: center; justify-content: space-between"><span class="muted" style="font-size: 12px; letter-spacing: .14em">TABLE <b class="h" style="color: #EBCB8B; letter-spacing: .16em; font-size: 17px">K7Q2X</b></span><button class="ib" aria-label="Menu" style="background: rgba(201,161,90,.18)">{DOTS}</button></div>
<div class="sheet" role="dialog" aria-label="Your room" ><div class="grab"></div>
<div style="display: flex; align-items: center; justify-content: space-between"><h1 class="h" style="margin: 0; font-size: 24px; font-style: italic; color: #EBCB8B">Your room</h1><button class="ib" aria-label="Close">{CLOSE}</button></div>
<div style="display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px">{loop(f'<div style="display: flex; flex-direction: column; gap: 6px"><button class="th {{{{ r.on }}}}" onClick="{{{{ r.pick }}}}" aria-pressed="{{{{ r.pressed }}}}" aria-label="{{{{ r.name }}}}" style="height: 110px; width: 100%"><img class="pic" src="{{{{ r.room }}}}" alt="" style="object-position: 50% 0%">{TICK}</button><span style="font-size: 12px; font-weight: 600; text-align: center; line-height: 1.25">{{{{ r.short }}}}</span></div>')}</div>
<span class="muted" style="font-size: 12px; text-align: center">{ONLY}</span></div>'''

def page(key, title, d, p, cap_d, cap_p):
    data = [dict(id=i, name=n, desc=t, def_=df, room=U['room-' + i], game=U['game-' + i], tall=TALL[i], band=BAND[i], short={'speakeasy': 'Speakeasy', 'herringbone': 'Herringbone'}.get(i, n)) for i, n, t, df in ROOMS]
    js = json.dumps(data, ensure_ascii=False).replace('"def_"', '"def"')
    html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&amp;family=Playfair+Display:ital,wght@0,600;0,700;1,600;1,700&amp;display=swap" rel="stylesheet">
<style>
{CSS}
</style>
</helmet>
<div class="board">
<div class="fr"><div class="cap">{cap_d}</div><div class="dk">{d}</div></div>
<div class="fr"><div class="cap">{cap_p}</div><div class="ph">{p}</div></div>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1810,"height":960}}}}'>
class Component extends DCLogic {{
  constructor(props) {{ super(props); this.state = {{ i: 0 }}; }}
  renderVals() {{
    const R = {js};
    const i = (this.state && this.state.i) || 0, go = (n) => this.setState({{ i: (n + 4) % 4 }});
    return {{
      cur: R[i], btnLeft: (i * 230 + 22) + 'px', prev: () => go(i - 1), next: () => go(i + 1),
      rooms: R.map((r, k) => ({{ ...r, sel: k === i, on: k === i ? 'on' : '', pressed: k === i ? 'true' : 'false', op: k === i ? 1 : 0, pick: () => go(k),
        grow: k === i ? 2.6 : 1, growp: k === i ? 2 : 1, bri: k === i ? 1.15 : 0.62, tall: k === i ? '45%' : r.tall, bot: k === i ? '106px' : '34px', fs: k === i ? '42px' : '25px' }}))
    }};
  }}
}}
</script>
</body>
</html>
'''
    open(f'{OUT}/{key}.dc.html', 'w').write(html)

page('pick-a', 'Room picker A', A_D, A_P, 'A · Step inside: the whole screen becomes the room', 'A · phone')
page('pick-b', 'Room picker B', B_D, B_P, 'B · Four cards: a window like “Your look”', 'B · phone')
page('pick-c', 'Room picker C', C_D, C_P, 'C · Four doors: the one you pick opens wider', 'C · phone')
page('pick-d', 'Room picker D', D_D, D_P, 'D · Switch while you play: a small menu, the room changes behind it', 'D · phone')
