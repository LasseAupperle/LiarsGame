"""Turn a design-canvas board (.dc.html with <helmet><style> and a .board) into a plain HTML
page that a headless browser can render for self-review.

Usage: python3 dc_to_html.py board.dc.html out.html
Only works for boards without template logic in the markup (static boards); boards that rely
on sc-for / sc-if data need the canvas runtime and should be checked on the canvas instead.
"""
import sys

src, dst = sys.argv[1], sys.argv[2]
s = open(src).read()
css = s[s.index('<style>') + 7:s.index('</style>')]
board = s[s.index('<div class="board">'):s.index('</x-dc>')]
open(dst, 'w').write('<!doctype html><html><head><meta charset="utf-8"><style>' + css +
                     '</style></head><body style="margin:0;background:#000">' + board + '</body></html>')
print(dst)
