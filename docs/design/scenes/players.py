"""One look for every player: the overview of the rules, and three ways to show who says what in the chat.
Usage: python3 players.py  ->  out/pl-rules.dc.html and out/pl-chat-{a,b,c}[-desktop].dc.html"""
import missing as mi, windows
from missing import *  # noqa

S.clear(); DESK.clear()
NAMEC = gs.NAMEC
TALK = [('Max', 'brb, phone'), ('Ada', 'Told you so'), ('You', 'all Queens, promise'), ('Sanne', 'no way you have 2 👀')]
def say(mode, talk):
    o = ''
    for w, t in talk:
        name = f'<b style="color:{NAMEC[w]}">{gs.who(w, size=22) if mode == "b" else ""}{w}</b>'
        m = f'<div class="m{" mine" if w == "You" else ""}">{name}{t}</div>'
        o += f'<div class="mr">{gs.who(w, size=36)}{m}</div>' if mode == 'a' and w != 'You' else m
    return o
CH = '.mr{align-self:flex-start;display:flex;align-items:flex-end;gap:8px;max-width:100%}.mr .m{align-self:auto;border-bottom-left-radius:3px}.m b .av{margin-right:6px}.m b:has(.av){display:flex;align-items:center;margin-bottom:3px}.m.mine .av{display:none}'
CAPS = dict(a='A · Figure beside the message', b='B · Small figure in front of the name', c='C · Name only, as it was')
def phone_(k): return lambda: pgame(gs.first(sel=()), pg.MINE, pg.chat_sheet().replace(gs.msgs(TALK), say(k, TALK)).replace('height:440px', 'height:474px' if k == 'b' else 'height:440px'), on='chat')
def desk_(k): return lambda: dgame(gs.first(bubble=None), chat=gs.CHAT.replace(gs.msgs(), say(k, TALK)))
for k, c in CAPS.items(): P(f'chat-{k}', c, phone_(k), extra=CH); D(f'chat-{k}-desktop', c, desk_(k), extra=CH)

def rules():
    m = gs.first(turn='Max'); m.offline = 'Sanne'
    def plate(n, mm): return re.sub(r' style="left[^"]*"', '', gs.plate(mm, n, 0, 0), count=1)
    m2 = gs.first(turn='You'); f = lambda n, t, d, **k: f'<div class="ru">{gs.who(n, size=92, **k)}<b class="{"y" if n == "You" else ""}">{t}</b><small>{d}</small></div>'
    big = f('Max', 'Max', 'Hat and colour of your choice. Everyone sees the same figure.') + f('You', 'Lasse <i>(you)</i>', 'Your own name is always gold. At the table it says "You".') + f('Ada', 'Ada', 'A bot plays: the label "bot".', bot=True) + f('Sanne', 'Sanne', 'Connection lost: the label "offline".', off=True)
    rows = re.search(r'</div>(<div class="sr.*)<div class="tiles">', gs.side(m))[1]
    pl = ''.join(f'<div>{plate(n, mm)}<small>{t}</small></div>' for n, mm, t in (('Max', m2, 'crown: most points'), ('Ada', m2, 'robot: a bot plays'), ('Sanne', m, 'no signal: offline'), ('You', m2, 'glow: this player\'s turn')))
    award = f'<div class="aw" style="grid-template-columns:1fr">' + f'<div><span class="md">{MED["liar"]}</span><span><b>Liar of the Night</b><small>{by("Sanne")}most bluffs nobody called</small></span></div></div>'
    return (f'<div class="wn rl"><h1>One look for every player</h1><div class="rb">{big}</div><div class="rg"><div><span class="kk">Turn order</span><div class="bx">{rows}</div></div>'
            f'<div><span class="kk">Name plate on the table</span><div class="pls">{pl}</div></div>'
            f'<div><span class="kk">Lobby and results</span>{prow("Lasse", "(you)", "<span class=tag2>Host</span>")}{prow("Ada", "", "<span class=\"tag2 lv\">Normal</span>")}{ranks([("I", "Max", 18), ("II", "Lasse", 14)])}<div style="height:10px"></div>{award}</div></div></div>')
D('rules', 'One look for every player', rules, extra='''.rl{width:1200px;left:50%;padding:30px 36px 32px}.rl h1{font-size:32px;margin-bottom:18px}.rb{display:grid;grid-template-columns:repeat(4,1fr);gap:18px;border:1px solid rgba(201,161,90,.3);border-radius:10px;padding:20px 18px 18px;background:#1A0E11}
.ru{display:flex;flex-direction:column;align-items:center;text-align:center}.ru>b{font-size:18px;margin-top:12px}.ru>b.y{color:#EBCB8B}.ru i{font-style:normal;font-weight:400;font-size:14px;color:#C3B093}.ru>small{font-size:14px;line-height:1.4;color:#D9CBB0;margin-top:3px;max-width:215px;text-wrap:balance}.ru .av.av>b{font-size:15px;line-height:20px;padding:0 8px;bottom:-7px}
.rg{display:grid;grid-template-columns:320px 300px 1fr;gap:38px;margin-top:24px}.rg .kk{display:block;margin-bottom:10px}.bx{border:1px solid rgba(201,161,90,.25);border-radius:8px;overflow:hidden}.bx .sr:last-child{border-bottom:0}.pls{display:flex;flex-direction:column;gap:17px;padding-top:6px}.pls>div{display:flex;align-items:center;gap:14px}.pls .pl{position:static;transform:none;flex:none}.pls small{font-size:14px;color:#D9CBB0}''')
if __name__ == '__main__': mi.main('pl')
