"""Final room picker (option B): opened from the lobby and from the in-game ⋯ menu. Four clickable boards.
Usage: python3 picker_final.py urls.json   (same urls.json as picker.py)"""
import json, re
import picker as K
import windows as W, missing as M                                                 # the lobby and the menus in the current style
from picker import I, ROOMS, U, OUT, BACK, CLOSE, DOTS, NEXT, card, loop, bigs, thumb, TICK

PICK = K.CSS + '''
.seg{display:grid;gap:4px;padding:4px;border:1px solid rgba(201,161,90,.35);border-radius:8px;background:#140B0D}
.seg button{border-radius:5px;border:0;background:transparent;color:#D9CBB0;font:600 14px 'DM Sans',sans-serif}
.seg button.on{background:#C9A15A;color:#1E1406}
.pop{position:absolute;right:12px;top:58px;width:320px;background:#1F1215;border:1px solid #C9A15A;border-radius:8px;padding:12px 14px;box-sizing:border-box;display:flex;flex-direction:column;gap:4px;box-shadow:0 18px 40px rgba(0,0,0,.6);z-index:8}
.scrim{z-index:7}.win,.sheet{z-index:8}'''
BASE = ('board', 'fr', 'cap', 'dk', 'ph', 'on', 'pic', 'big')                    # names that stay; the picker's other classes get a k in front, because the lobby uses the same names
def mine(h): return re.sub(r'class="([^"{]*)', lambda m: 'class="' + re.sub(r'[A-Za-z][\w-]*', lambda c: c[0] if c[0] in BASE else 'k' + c[0], m[1]), h)
def within(css, box):
    """The style sheet of a whole page, made to work only inside one box."""
    def sel(m):
        if m[1].strip().startswith('@') or re.fullmatch(r'(\s*(from|to|[\d.]+%)\s*,?)+', m[1]): return m[0]
        return ','.join(x if x.strip() in ('.dk', '.ph') else f'{box} {x.strip()}' for x in m[1].split(',')) + '{'
    css = re.sub(r'(?m)^\s*(body|\.bd0|\.board|\.fr|\.cap)\{[^}]*\}', '', css); return re.sub(r'(?<![^{};\s])([^{};]+)\{', sel, css)
def sheetof(page): return page[page.index('<style>') + 7:page.index('</style>')]
CSS = None                                                                       # filled in below, when the two lobbies are drawn

def motion(label=13, h=40):
    """How much the background moves: the same four levels as in Settings, Display."""
    return (f'<div style="display: flex; flex-direction: column; gap: 6px"><span style="font-size: {label}px; font-weight: 600">Background motion</span><div class="seg" style="grid-template-columns: repeat(4, minmax(0, 1fr))" role="group" aria-label="Background motion">'
            f'<sc-for list="{{{{ levels }}}}" as="l" hint-placeholder-count="4"><button class="{{{{ l.on }}}}" aria-pressed="{{{{ l.pressed }}}}" onClick="{{{{ l.pick }}}}" style="height: {h}px; cursor: pointer">{{{{ l.name }}}}</button></sc-for></div></div>')
ALSO = 'Only you see it. Everyone picks their own.'

W.lobbyd.__globals__['ROOMTILE'] = M.ROOMTILE = f'<button class="tl" onClick="{{{{ openRoom }}}}" aria-label="Your room: {{{{ cur.name }}}}. Change"><img src="{{{{ cur.room }}}}" alt="" style="object-fit: cover; object-position: 50% 12%"><span class="g">Your room<small>{{{{ cur.name }}}}</small></span>{M.I["next"]}</button>'
CSS = within(sheetof(W.desk_page('', '')[0]), '.dk') + within(sheetof(W.phone_page('', '')[0]), '.ph') + re.sub(r'\.(?=[A-Za-z])(?!(?:%s)\b)' % '|'.join(BASE), '.k', re.sub(r'(?m)^([.@a-z][^{}]*)\{', lambda m: m[0], PICK))

LOBBY_D = W.lobbyd() + mine(f'''<sc-if value="{{{{ isRoom }}}}" hint-placeholder-val="{{{{ false }}}}"><div class="scrim" aria-hidden="true"></div>
<div class="win" role="dialog" aria-label="Your room" style="position: absolute; left: 190px; top: 30px; width: 900px; height: 740px; padding: 24px 28px; display: flex; flex-direction: column; justify-content: space-between">
<div style="display: flex; align-items: baseline; justify-content: space-between"><h2 class="h" style="margin: 0; font-size: 30px; font-style: italic; color: #EBCB8B">Your room</h2><span class="muted" style="font-size: 13px">{ALSO}</span></div>
<div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px">{card(176, 16, True)}</div>
<div style="display: flex; align-items: flex-end; justify-content: space-between; gap: 24px"><div style="width: 400px">{motion(14)}</div><span class="muted" style="flex: 1; font-size: 13px; line-height: 1.45">Remembered on this device. You can also change both during the game.</span><button class="btn bp" style="min-width: 130px" onClick="{{{{ close }}}}">Done</button></div></div></sc-if>''')

LOBBY_P = W.scr(M.lobby()) + mine(f'''<sc-if value="{{{{ isRoom }}}}" hint-placeholder-val="{{{{ false }}}}"><div class="scrim" aria-hidden="true"></div>
<div class="sheet" role="dialog" aria-label="Your room"><div class="grab"></div>
<div style="display: flex; flex-direction: column; gap: 4px"><h2 class="h" style="margin: 0; font-size: 26px; font-style: italic; color: #EBCB8B">Your room</h2><span class="muted" style="font-size: 13px">{ALSO}</span></div>
<div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px">{card(118, 13, False)}</div>
{motion(14, 44)}
<button class="btn bp" onClick="{{{{ close }}}}">Done</button></div></sc-if>''')

def menu(tap='Tap'):
    """The same menu as in the new windows; everybody is online here, so no "Let a bot play"."""
    h = M.table_menu(tap); a = h.index(M.I['bot']); return h[:h.rindex('<button', 0, a)] + h[h.index('</button>', a) + 9:]
HEAD = lambda fs: f'<div style="display: flex; align-items: center; gap: 4px"><button class="ib" style="width: 44px; height: 44px" aria-label="Back to the menu" onClick="{{{{ openMenu }}}}">{BACK}</button><h2 class="h" style="margin: 0; flex: 1; font-size: {fs}px; font-style: italic; color: #EBCB8B">Your room</h2><button class="ib" style="width: 44px; height: 44px" aria-label="Close" onClick="{{{{ close }}}}">{CLOSE}</button></div>'

GAME_D = mine(f'''{bigs('50% 0%', 'game')}
<div style="position: absolute; right: 0; top: 0; width: 340px; height: 60px; box-sizing: border-box; padding-right: 14px; background: #140B0D; border-bottom: 1px solid rgba(201,161,90,.25); display: flex; align-items: center; justify-content: flex-end"><button class="ib" aria-label="Menu" aria-expanded="{{{{ expanded }}}}" onClick="{{{{ toggle }}}}" style="background: {{{{ dotBg }}}}">{DOTS}</button></div>
''') + f'''<sc-if value="{{{{ isMenu }}}}" hint-placeholder-val="{{{{ false }}}}"><div class="pop2" role="menu" aria-label="Menu" style="width:350px;padding:14px 16px 8px">{menu("Click")}</div></sc-if>''' + mine(f'''
<sc-if value="{{{{ isRoom }}}}" hint-placeholder-val="{{{{ false }}}}"><div class="pop" role="dialog" aria-label="Your room" style="width: 392px; padding: 8px 14px 14px; gap: 8px">{HEAD(22)}
<div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px">{card(112, 13, False)}</div>{motion(13)}<span class="muted" style="font-size: 12px; padding-top: 4px">{ALSO} The game goes on.</span></div></sc-if>''')

TOP_P = re.sub(r'<button class="ib"([^>]*aria-label="Menu"[^>]*)>', lambda m: f'<button class="ib"{m[1]} aria-expanded="{{{{ expanded }}}}" onClick="{{{{ toggle }}}}" style="border-radius: 8px; background: {{{{ dotBg }}}}">', M.pg.top(M.gs.first()))
GAME_P = mine(f'''<div style="position: absolute; left: 0; right: 0; top: 56px; bottom: 0">{bigs('50% 0%', 'phone')}</div>
''') + TOP_P + f'''<sc-if value="{{{{ isMenu }}}}" hint-placeholder-val="{{{{ false }}}}"><div class="dm" aria-hidden="true" onClick="{{{{ close }}}}"></div>{M.menusheet(x=menu()).replace('aria-label="Close"', 'aria-label="Close" onClick="{{ close }}"')}</sc-if>''' + mine(f'''<sc-if value="{{{{ isRoom }}}}" hint-placeholder-val="{{{{ false }}}}"><div class="sheet" role="dialog" aria-label="Your room" style="gap: 12px"><div class="grab"></div>{HEAD(24)}
<div style="display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px">{loop(f'<div style="display: flex; flex-direction: column; gap: 6px"><button class="th {{{{ r.on }}}}" onClick="{{{{ r.pick }}}}" aria-pressed="{{{{ r.pressed }}}}" aria-label="{{{{ r.name }}}}" style="height: 110px; width: 100%"><img class="pic" src="{{{{ r.room }}}}" alt="" style="object-position: 50% 0%">{TICK}</button><span style="font-size: 12px; font-weight: 600; text-align: center; line-height: 1.25">{{{{ r.short }}}}</span></div>')}</div>
{motion(14, 44)}
<span class="muted" style="font-size: 12px; text-align: center">{ALSO}</span></div></sc-if>''')

def page(key, title, d, p, cap_d, cap_p, view, room=0):
    data = [dict(id=i, name=n, desc=t, room=U['room-' + i], game=U['game-' + i], phone=U['phone-' + i], short={'speakeasy': 'Speakeasy', 'herringbone': 'Herringbone'}.get(i, n)) | {'def': df} for i, n, t, df in ROOMS]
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
  constructor(props) {{ super(props); this.state = {{ i: {room}, mv: 2, view: '{view}' }}; }}
  renderVals() {{
    const R = {json.dumps(data, ensure_ascii=False)};
    const s = this.state || {{ i: {room}, mv: 2, view: '{view}' }}, i = s.i, v = (view) => () => this.setState({{ view }});
    return {{
      cur: R[i], isRoom: s.view === 'room', isMenu: s.view === 'menu', expanded: s.view === 'none' ? 'false' : 'true',
      dotBg: s.view === 'none' ? 'transparent' : 'rgba(201,161,90,.18)',
      openRoom: v('room'), openMenu: v('menu'), close: v('none'), toggle: v(s.view === 'none' ? 'menu' : 'none'),
      levels: ['Off', 'Lights', 'Calm', 'Lively'].map((name, k) => ({{ name, on: k === s.mv ? 'on' : '', pressed: k === s.mv ? 'true' : 'false', pick: () => this.setState({{ mv: k }}) }})),
      rooms: R.map((r, k) => ({{ ...r, sel: k === i, on: k === i ? 'on' : '', pressed: k === i ? 'true' : 'false', op: k === i ? 1 : 0, pick: () => this.setState({{ i: k }}) }}))
    }};
  }}
}}
</script>
</body>
</html>
'''
    open(f'{OUT}/{key}.dc.html', 'w').write(html)

if __name__ == '__main__':
    page('room-1-lobby', 'Room picker: lobby', LOBBY_D, LOBBY_P, '1 · Lobby: “Your room” sits above Deal the cards', '1 · phone', 'none')
    page('room-2-window', 'Room picker: window', LOBBY_D, LOBBY_P, '2 · Change opens the window with the four rooms', '2 · phone', 'room')
    page('room-3-menu', 'Room picker: game menu', GAME_D, GAME_P, '3 · During the game: “Your room” is the first line of the ⋯ menu', '3 · phone', 'menu')
    page('room-4-switch', 'Room picker: switch in game', GAME_D, GAME_P, '4 · Pick another room: it changes behind the menu straight away', '4 · phone', 'room', 2)
