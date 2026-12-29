"""Final room picker (option B): opened from the lobby and from the in-game ⋯ menu. Four clickable boards.
Usage: python3 picker_final.py urls.json   (same urls.json as picker.py)"""
import json
import picker as K
from picker import I, ROOMS, U, OUT, BACK, CLOSE, DOTS, NEXT, card, loop, bigs, thumb, TICK

i18 = lambda d: f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
GEAR = i18('<circle cx="12" cy="12" r="3"></circle><path d="M12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M18.4 5.6l-2.1 2.1M7.7 16.3l-2.1 2.1"></path>')
INVITE = i18('<path d="M4 12v7a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-7"></path><path d="M12 3v12"></path><path d="M7 8l5-5 5 5"></path>')
STATS = i18('<path d="M4 20V11h5v9M9 20V5h6v15M15 20v-6h5v6M3 20h18"></path>')
BOOK = i18('<path d="M4 5a2 2 0 0 1 2-2h12v16H6a2 2 0 0 0-2 2z"></path><path d="M4 21V5"></path>')
LEAVE = i18('<path d="M15 4h3a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2h-3"></path><path d="M10 16l-4-4 4-4"></path><path d="M6 12h10"></path>')
COPY = i18('<rect x="9" y="9" width="11" height="11" rx="2"></rect><path d="M5 15V5a2 2 0 0 1 2-2h10"></path>')
CHAT = i18('<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"></path>')
XSM = CLOSE

CSS = K.CSS + '''
.hdr{height:64px;flex:none;display:flex;align-items:center;justify-content:space-between;padding:0 16px 0 28px;border-bottom:1px solid rgba(201,161,90,.25);box-sizing:border-box}
.panel{box-sizing:border-box;background:#1F1215;border:1px solid rgba(201,161,90,.55);outline:1px solid rgba(201,161,90,.22);outline-offset:6px;padding:26px;box-shadow:0 24px 60px rgba(0,0,0,.5)}
.row{display:flex;align-items:center;gap:12px;min-height:58px;padding:0 4px 0 8px;border-bottom:1px solid rgba(201,161,90,.18)}
.dot{width:14px;height:14px;border-radius:50%;flex:none}
.tag{font-size:11px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;padding:3px 7px;border-radius:3px;border:1px solid #C9A15A;color:#EBCB8B}
.chip{font-size:12px;font-weight:700;padding:3px 8px;border-radius:12px;border:1px solid rgba(201,161,90,.45);color:#EBCB8B}
.sec{font-size:11px;font-weight:700;letter-spacing:.18em;color:#BBA98E;text-transform:uppercase;margin-bottom:8px}
.seg{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4px;padding:4px;border:1px solid rgba(201,161,90,.35);border-radius:8px;background:#140B0D}
.seg button{height:38px;border-radius:5px;border:0;background:transparent;color:#D9CBB0;font:600 14px 'DM Sans',sans-serif}
.seg button.on{background:#C9A15A;color:#1E1406}
.help{font-size:12px;line-height:1.45;color:#BBA98E;margin-top:6px}
.chat{background:#1A0E11;border-left:1px solid rgba(201,161,90,.2);display:flex;flex-direction:column;min-height:0}
.msg{max-width:230px;padding:8px 12px;border-radius:10px;background:rgba(239,227,204,.07);font-size:14px;align-self:flex-start}
.who{display:block;font-size:12px;font-weight:700;margin-bottom:2px}
.inp{flex:1;min-width:0;height:44px;border-radius:6px;border:1px solid rgba(201,161,90,.35);background:#140B0D;color:#EFE3CC;padding:0 12px;font:15px 'DM Sans',sans-serif;box-sizing:border-box}
.inp::placeholder{color:#A8977E}
.bs{background:transparent;color:#EFE3CC;border:1.5px solid rgba(201,161,90,.6)}
.btn svg{width:18px;height:18px;margin-right:8px}
.tile{display:flex;align-items:center;gap:14px;width:100%;padding:9px 14px 9px 9px;border:1.5px solid rgba(201,161,90,.45);border-radius:8px;background:rgba(201,161,90,.07);text-align:left}
.tile:hover{border-color:#EBCB8B}
.tile .pc{position:relative;flex:none;display:block;border-radius:5px;overflow:hidden}
.pop{position:absolute;right:12px;top:58px;width:320px;background:#1F1215;border:1px solid #C9A15A;border-radius:8px;padding:12px 14px;box-sizing:border-box;display:flex;flex-direction:column;gap:4px;box-shadow:0 18px 40px rgba(0,0,0,.6)}
.item{display:flex;align-items:center;gap:14px;min-height:48px;padding:0 6px;font-size:15px;font-weight:600;background:transparent;border:0;border-radius:6px;width:100%;text-align:left}
.item:hover{background:rgba(201,161,90,.12)}
.item svg{width:20px;height:20px;flex:none;color:#C9A15A}'''

def tile(w, h):
    return f'''<button class="tile" onClick="{{{{ openRoom }}}}" aria-label="Your room: {{{{ cur.name }}}}. Change"><span class="pc" style="width: {w}px; height: {h}px"><img class="pic" src="{{{{ cur.room }}}}" alt="" style="object-position: 50% 12%"></span><span style="flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 2px"><span class="muted" style="font-size: 12px">Your room</span><span style="font-size: 15px; font-weight: 700">{{{{ cur.name }}}}</span></span><span style="font-size: 13px; font-weight: 700; color: #EBCB8B">Change</span></button>'''

dots = lambda n: f'<button class="ib" style="width: 44px; height: 44px" aria-label="Options for {n}">{DOTS}</button>'
prow = lambda n, c, note, end: f'<div class="row"><span class="dot" style="background: {c}"></span><span style="flex: 1; font-weight: 600">{n}{f" <span class=muted style=font-weight:400>{note}</span>".replace("class=muted", chr(99)+"lass=\"muted\"").replace("style=font-weight:400", "style=\"font-weight: 400\"") if note else ""}</span>{end}</div>'
PEOPLE = (prow('Lasse', '#D4A93E', '(you)', '<span class="tag">Host</span>') + prow('Sanne', '#C8414B', '', dots('Sanne')) +
          prow('Ada', '#2E9C93', 'bot', f'<span class="chip">Normal</span><button class="ib" style="width: 44px; height: 44px" aria-label="Remove Ada">{XSM}</button>') + prow('Max', '#4A78E0', '', dots('Max')))
seg = lambda name, a, on, extra='': f'<div><div class="sec">{name}</div><div class="seg">' + ''.join(f'<button{" class=" + chr(34) + "on" + chr(34) if k == on else ""}>{t}</button>' for k, t in enumerate(a)) + f'</div>{extra}</div>'
stepper = '<div style="display: flex; align-items: center; justify-content: space-between; margin-top: 8px"><span class="muted" style="font-size: 13px">Minutes</span><span style="display: flex; align-items: center; gap: 8px"><button class="ib" style="width: 32px; height: 32px; border: 1px solid rgba(201,161,90,.5)" aria-label="Fewer minutes">−</button><b class="h" style="font-size: 20px">15</b><button class="ib" style="width: 32px; height: 32px; border: 1px solid rgba(201,161,90,.5)" aria-label="More minutes">+</button></span></div>'
hlp = lambda t: f'<div class="help">{t}</div>'
def motion(label=13, h=40):
    """How much the background moves: the same four levels as in Settings, Display."""
    return (f'<div style="display: flex; flex-direction: column; gap: 6px"><span style="font-size: {label}px; font-weight: 600">Background motion</span><div class="seg" style="grid-template-columns: repeat(4, minmax(0, 1fr))" role="group" aria-label="Background motion">'
            f'<sc-for list="{{{{ levels }}}}" as="l" hint-placeholder-count="4"><button class="{{{{ l.on }}}}" aria-pressed="{{{{ l.pressed }}}}" onClick="{{{{ l.pick }}}}" style="height: {h}px; cursor: pointer">{{{{ l.name }}}}</button></sc-for></div></div>')
ALSO = 'Only you see it. Everyone picks their own.'

LOBBY_D = f'''<div style="position: absolute; inset: 0; display: flex; flex-direction: column">
<div class="hdr"><span class="h" style="font-size: 24px; font-weight: 700; font-style: italic; color: #EBCB8B">Liars Game</span><button class="btn" style="height: 44px; font-size: 12px; background: transparent; color: #D9CBB0">Leave lobby</button></div>
<div style="flex: 1; display: grid; grid-template-columns: minmax(0, 1fr) 300px; min-height: 0">
<div style="display: flex; align-items: center; justify-content: center"><div class="panel" style="width: 900px; display: grid; grid-template-columns: minmax(0, 1fr) 360px; gap: 30px">
<div style="display: flex; flex-direction: column"><div style="display: flex; align-items: baseline; justify-content: space-between; margin-bottom: 4px"><h1 class="h" style="margin: 0; font-size: 28px; font-style: italic; color: #EBCB8B">The Lobby</h1><span class="muted" style="font-size: 13px">Password <b class="h" style="color: #EBCB8B; letter-spacing: .16em; font-size: 17px">K7Q2X</b></span></div>
{PEOPLE}<div style="flex: 1; min-height: 18px"></div>{tile(104, 68)}<button class="btn bp" style="width: 100%; margin-top: 14px">Deal the cards</button></div>
<div style="border-left: 1px solid rgba(201,161,90,.25); padding-left: 28px; display: flex; flex-direction: column; gap: 16px"><div style="display: flex; align-items: baseline; justify-content: space-between"><span class="h" style="font-size: 21px; font-style: italic; font-weight: 600; color: #EBCB8B">Table settings</span><span class="muted" style="font-size: 12px">host only</span></div>
{seg('Game', ('Standard', 'Short', 'Timed'), 2, stepper)}{seg('Turn timer', ('Off', '30 s', '60 s'), 1, hlp('When time runs out, one card is played for that player (like for offline players).'))}{seg('Bots', ('Easy', 'Normal', 'Sharp'), 1)}{seg('Table', ('Open', 'Private', 'Locked'), 1, hlp('Private: not listed in Browse, join with the password. Locked: nobody new can join.'))}</div></div></div>
<div class="chat"><div class="h" style="height: 52px; display: flex; align-items: center; padding: 0 18px; font-weight: 700; font-style: italic; font-size: 17px; border-bottom: 1px solid rgba(201,161,90,.2); color: #EBCB8B">Table talk</div><div style="flex: 1; padding: 16px; display: flex; flex-direction: column; gap: 10px; justify-content: flex-end"><div class="msg"><span class="who" style="color: #E8737B">Sanne</span>ready when you are</div></div><div style="padding: 12px; display: flex; gap: 8px; border-top: 1px solid rgba(201,161,90,.2)"><input class="inp" placeholder="Message…" aria-label="Chat message"><button class="btn bp" style="height: 44px; padding: 0 16px; font-size: 12px">Send</button></div></div></div></div>
<sc-if value="{{{{ isRoom }}}}" hint-placeholder-val="{{{{ false }}}}"><div class="scrim" aria-hidden="true"></div>
<div class="win" role="dialog" aria-label="Your room" style="position: absolute; left: 190px; top: 30px; width: 900px; height: 740px; padding: 24px 28px; display: flex; flex-direction: column; justify-content: space-between">
<div style="display: flex; align-items: baseline; justify-content: space-between"><h2 class="h" style="margin: 0; font-size: 30px; font-style: italic; color: #EBCB8B">Your room</h2><span class="muted" style="font-size: 13px">{ALSO}</span></div>
<div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px">{card(176, 16, True)}</div>
<div style="display: flex; align-items: flex-end; justify-content: space-between; gap: 24px"><div style="width: 400px">{motion(14)}</div><span class="muted" style="flex: 1; font-size: 13px; line-height: 1.45">Remembered on this device. You can also change both during the game.</span><button class="btn bp" style="min-width: 130px" onClick="{{{{ close }}}}">Done</button></div></div></sc-if>'''

LOBBY_P = f'''<div style="position: absolute; inset: 0; display: flex; flex-direction: column">
<div style="height: 56px; flex: none; display: flex; align-items: center; justify-content: space-between; padding: 0 6px; border-bottom: 1px solid rgba(201,161,90,.25)"><button class="ib" aria-label="Leave lobby">{BACK}</button><h1 class="h" style="margin: 0; font-size: 20px; font-style: italic">The Lobby</h1><button class="ib" aria-label="Chat">{CHAT}</button></div>
<div style="flex: 1; display: flex; flex-direction: column; padding: 22px 20px 20px"><div class="panel" style="padding: 16px; outline-offset: 4px; display: flex; flex-direction: column; align-items: center; gap: 12px"><span class="muted" style="font-size: 12px; font-weight: 700; letter-spacing: .2em">THE PASSWORD IS</span><span class="h" style="font-size: 42px; font-weight: 700; letter-spacing: .2em; color: #EBCB8B; line-height: 1">K7Q2X</span><div style="display: flex; gap: 10px"><button class="btn bs" style="height: 44px; font-size: 12px; padding: 0 18px">{COPY}Copy</button><button class="btn bs" style="height: 44px; font-size: 12px; padding: 0 18px">{INVITE}Invite</button></div></div>
<div style="display: flex; align-items: baseline; justify-content: space-between; padding: 20px 4px 2px"><h2 class="h" style="margin: 0; font-size: 20px; font-style: italic">At the table</h2><span class="muted" style="font-size: 14px">4 of 4</span></div>
{PEOPLE}<div style="flex: 1"></div>{tile(96, 62)}<button class="btn bp" style="width: 100%; flex: none; margin-top: 12px">Deal the cards</button></div></div>
<sc-if value="{{{{ isRoom }}}}" hint-placeholder-val="{{{{ false }}}}"><div class="scrim" aria-hidden="true"></div>
<div class="sheet" role="dialog" aria-label="Your room"><div class="grab"></div>
<div style="display: flex; flex-direction: column; gap: 4px"><h2 class="h" style="margin: 0; font-size: 26px; font-style: italic; color: #EBCB8B">Your room</h2><span class="muted" style="font-size: 13px">{ALSO}</span></div>
<div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px">{card(118, 13, False)}</div>
{motion(14, 44)}
<button class="btn bp" onClick="{{{{ close }}}}">Done</button></div></sc-if>'''

def menu():
    it = lambda ic, t, st='': f'<button class="item" role="menuitem"{st}>{ic}{t}</button>'
    return (f'<button class="tile" role="menuitem" style="margin-bottom: 6px" onClick="{{{{ openRoom }}}}"><span class="pc" style="width: 76px; height: 52px"><img class="pic" src="{{{{ cur.room }}}}" alt="" style="object-position: 50% 12%"></span><span style="flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 2px"><span class="muted" style="font-size: 12px">Your room</span><span style="font-size: 15px; font-weight: 700">{{{{ cur.name }}}}</span></span><span style="display: flex; width: 18px; height: 18px; color: #C9A15A" class="chev">{NEXT}</span></button>'
            + it(GEAR, 'Settings') + it(INVITE, 'Invite') + it(STATS, 'Game stats') + it(BOOK, 'How to play') + it(LEAVE, 'Leave the table', ' style="color: #FF9A8A"'))
HEAD = lambda fs: f'<div style="display: flex; align-items: center; gap: 4px"><button class="ib" style="width: 44px; height: 44px" aria-label="Back to the menu" onClick="{{{{ openMenu }}}}">{BACK}</button><h2 class="h" style="margin: 0; flex: 1; font-size: {fs}px; font-style: italic; color: #EBCB8B">Your room</h2><button class="ib" style="width: 44px; height: 44px" aria-label="Close" onClick="{{{{ close }}}}">{CLOSE}</button></div>'

GAME_D = f'''{bigs('50% 0%', 'game')}
<div style="position: absolute; right: 0; top: 0; width: 340px; height: 60px; box-sizing: border-box; padding-right: 14px; background: #140B0D; border-bottom: 1px solid rgba(201,161,90,.25); display: flex; align-items: center; justify-content: flex-end"><button class="ib" aria-label="Menu" aria-expanded="{{{{ expanded }}}}" onClick="{{{{ toggle }}}}" style="background: {{{{ dotBg }}}}">{DOTS}</button></div>
<sc-if value="{{{{ isMenu }}}}" hint-placeholder-val="{{{{ false }}}}"><div class="pop" role="menu" aria-label="Table menu">{menu()}</div></sc-if>
<sc-if value="{{{{ isRoom }}}}" hint-placeholder-val="{{{{ false }}}}"><div class="pop" role="dialog" aria-label="Your room" style="width: 392px; padding: 8px 14px 14px; gap: 8px">{HEAD(22)}
<div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px">{card(112, 13, False)}</div>{motion(13)}<span class="muted" style="font-size: 12px; padding-top: 4px">{ALSO} The game goes on.</span></div></sc-if>'''

GAME_P = f'''<div style="position: absolute; left: 0; right: 0; top: 56px; bottom: 0">{bigs('50% 0%', 'phone')}</div>
<div style="position: absolute; left: 0; right: 0; top: 0; height: 56px; box-sizing: border-box; padding: 0 8px 0 16px; background: #140B0D; border-bottom: 1px solid rgba(201,161,90,.25); display: flex; align-items: center; justify-content: space-between"><span class="muted" style="font-size: 12px; letter-spacing: .14em">TABLE <b class="h" style="color: #EBCB8B; letter-spacing: .16em; font-size: 17px">K7Q2X</b></span><button class="ib" aria-label="Menu" aria-expanded="{{{{ expanded }}}}" onClick="{{{{ toggle }}}}" style="background: {{{{ dotBg }}}}">{DOTS}</button></div>
<sc-if value="{{{{ isMenu }}}}" hint-placeholder-val="{{{{ false }}}}"><div class="sheet" role="menu" aria-label="Table menu" style="gap: 4px"><div class="grab" style="margin-bottom: 10px"></div>{menu()}</div></sc-if>
<sc-if value="{{{{ isRoom }}}}" hint-placeholder-val="{{{{ false }}}}"><div class="sheet" role="dialog" aria-label="Your room" style="gap: 12px"><div class="grab"></div>{HEAD(24)}
<div style="display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px">{loop(f'<div style="display: flex; flex-direction: column; gap: 6px"><button class="th {{{{ r.on }}}}" onClick="{{{{ r.pick }}}}" aria-pressed="{{{{ r.pressed }}}}" aria-label="{{{{ r.name }}}}" style="height: 110px; width: 100%"><img class="pic" src="{{{{ r.room }}}}" alt="" style="object-position: 50% 0%">{TICK}</button><span style="font-size: 12px; font-weight: 600; text-align: center; line-height: 1.25">{{{{ r.short }}}}</span></div>')}</div>
{motion(14, 44)}
<span class="muted" style="font-size: 12px; text-align: center">{ALSO}</span></div></sc-if>'''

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
