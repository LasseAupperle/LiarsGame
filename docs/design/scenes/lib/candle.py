"""A lit candle for the poker table: the stub on its saucer, and the flame as a part of its own."""
from cam import *  # noqa
from scene import TY

def candle(cam, x, z):
    """A stub of candle on a brass saucer, standing on the table edge. Returns (svg, top of the wick)."""
    u = cam.scale(x, TY, z); X, Y = cam.pt(x, TY + .036, z)
    w, h = u * .021, u * .105
    s = f'<ellipse cx="{X + (u if x > 0 else -u)*.02:.1f}" cy="{Y + 1:.1f}" rx="{u*.066:.1f}" ry="{u*.03:.1f}" fill="#000" opacity=".45"/>'
    s += f'<ellipse cx="{X:.1f}" cy="{Y:.1f}" rx="{u*.055:.1f}" ry="{u*.025:.1f}" fill="#7A5722"/><ellipse cx="{X:.1f}" cy="{Y - 1.3:.1f}" rx="{u*.05:.1f}" ry="{u*.021:.1f}" fill="#C9A15A"/><ellipse cx="{X:.1f}" cy="{Y - 1.3:.1f}" rx="{u*.034:.1f}" ry="{u*.013:.1f}" fill="#8A6428"/>'
    s += f'<path d="M{X - w:.1f} {Y - 1.5:.1f} Q{X:.1f} {Y + 1.2:.1f} {X + w:.1f} {Y - 1.5:.1f} L{X + w:.1f} {Y - h:.1f} L{X - w:.1f} {Y - h:.1f}Z" fill="#D9C7A0"/><path d="M{X + w*.3:.1f} {Y - .6:.1f} L{X + w:.1f} {Y - 1.5:.1f} L{X + w:.1f} {Y - h:.1f} L{X + w*.3:.1f} {Y - h:.1f}Z" fill="#A88E66"/>'
    s += f'<ellipse cx="{X:.1f}" cy="{Y - h:.1f}" rx="{w:.1f}" ry="{w*.42:.1f}" fill="#FFE9B8"/><path d="M{X:.1f} {Y - h:.1f} l0 -3" stroke="#2A1A10" stroke-width="1.2"/>'
    return s, (X, Y - h - 2)

def flame(x, y, u, n):
    a, b = u * .026, u * .095
    q = lambda k: f'M0 {-b*k:.1f} C{a*k:.1f} {-b*k*.55:.1f} {a*k*1.1:.1f} {-b*k*.12:.1f} 0 0 C{-a*k*1.1:.1f} {-b*k*.12:.1f} {-a*k:.1f} {-b*k*.55:.1f} 0 {-b*k:.1f}Z'
    return f'<g transform="translate({x:.1f} {y:.1f})"><g class="flame f{n}"><path d="{q(1)}" fill="#FFB648"/><path d="{q(.66)}" fill="#FFF3CC"/></g></g>'
