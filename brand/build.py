"""Generates the toon mascot cast as SVG: Dot, Brick, Zip and Loop.

Construction (the "sticker" style, Figma: Toon Design System → Characters: Sticker v2): a flat body in a bold
candy color, a 5px ink outline on register, a hard ink drop shadow offset 4px right and 5px down (the same drop
as the site's cards and buttons), and white eyes with ink pupils. Each character has one signature detail.
Every file is produced from the parameters below, so a change here updates all of them, including the shapes
the canvas demos draw (examples/cast-shapes.js).   Usage: python3 brand/build.py   → writes into brand/
"""
import json, math, pathlib

OUT = pathlib.Path(__file__).parent
INK = '#1A1A1A'
WHITE = '#FFFFFF'
TONGUE = '#FF9ACB'            # the only pink: the tongue in "focused"
BRAND = {'dot': '#3B78FF', 'brick': '#FF5C3A', 'zip': '#FFB020', 'loop': '#24B27E'}
LINE = 5                      # outline, limbs, feet, speed lines
SHADOW = (4, 5)               # the hard drop shadow
MOODS = ['neutral', 'happy', 'surprised', 'focused']

def r1(v): return f'{v:.1f}'.rstrip('0').rstrip('.')

# ── shapes ─────────────────────────────────────────────────────────────────
def circle_d(cx, cy, r):
    return f'M{r1(cx - r)} {r1(cy)} a{r1(r)} {r1(r)} 0 1 0 {r1(2 * r)} 0 a{r1(r)} {r1(r)} 0 1 0 {r1(-2 * r)} 0 Z'

def rrect_d(x, y, w, h, r):
    return (f'M{x + r} {y} H{x + w - r} Q{x + w} {y} {x + w} {y + r} V{y + h - r} Q{x + w} {y + h} {x + w - r} {y + h} '
            f'H{x + r} Q{x} {y + h} {x} {y + h - r} V{y + r} Q{x} {y} {x + r} {y} Z')

EGG = 'M68 110 C68 86 92 74 116 74 C142 74 156 92 156 110 C156 130 140 146 114 146 C90 146 68 134 68 110 Z'

# ── the cast (200 × 200 design space, ground at y = 180) ───────────────────
# face: cx, ey (eye line), gap (between eye centers), r (eye radius), brow (lift above the eye line),
#       mouth_y, mouth_w, lw (feature line width), look (default glance, -1…1)
# box:  the drawing's bounds for the canvas demos (top and bottom include feet, base and curl-free body)
CHARS = {
    'dot': dict(name='Dot', role='the lead', body=circle_d(100, 123, 48), feet=[84, 116], curl=(98, 78),
                face=dict(cx=100, ey=115, gap=32, r=12, brow=19, mouth_y=143, mouth_w=10, lw=3.4),
                box=dict(cx=100, top=75, bottom=183)),
    'brick': dict(name='Brick', role='the heavy', body=rrect_d(50, 68, 100, 102, 18), base=True,
                  face=dict(cx=100, ey=110, gap=42, r=11, brow=18, mouth_y=140, mouth_w=11, lw=3.4),
                  box=dict(cx=100, top=68, bottom=180.5)),
    'zip': dict(name='Zip', role='the light', body=EGG, lean=9, pivot=(112, 110), speed=True, hover=True,
                face=dict(cx=110, ey=105, gap=26, r=11, brow=17, mouth_y=127, mouth_w=9, lw=3.4, look=1),
                box=dict(cx=112, top=72, bottom=148)),
    'loop': dict(name='Loop', role='the show-off', body=rrect_d(74, 40, 52, 132, 26), feet=[88, 114], arms=True,
                 shoulders=[(74, 112), (126, 104)],
                 face=dict(cx=100, ey=80, gap=24, r=9.5, brow=15, mouth_y=102, mouth_w=9, lw=3.2),
                 box=dict(cx=100, top=40, bottom=183)),
}
SPEED_LINES = [(28, 96, 52), (20, 110, 48), (28, 124, 52)]   # Zip: x0, y, x1
MITT_R = 11
# Loop's arm poses, degrees from hanging down: a = shoulder, b = elbow bend. cast.js uses the same table.
MOOD_ARMS = {
    'neutral':   {'r': {'a': 150, 'b': 15},  'l': {'a': 40, 'b': -15}},
    'happy':     {'r': {'a': 160, 'b': 10},  'l': {'a': 40, 'b': -15}},
    'surprised': {'r': {'a': 155, 'b': 15},  'l': {'a': 155, 'b': 15}},
    'focused':   {'r': {'a': 45, 'b': -100}, 'l': {'a': 40, 'b': -15}},
}
ARM = (24, 22)                 # upper and lower arm lengths

def arm_points(shoulder, side, pose):
    sx, sy = shoulder; d = math.radians; L1, L2 = ARM; k = 1 if side == 'r' else -1
    ex, ey = sx + k * math.sin(d(pose['a'])) * L1, sy + math.cos(d(pose['a'])) * L1
    hx, hy = ex + k * math.sin(d(pose['a'] + pose['b'])) * L2, ey + math.cos(d(pose['a'] + pose['b'])) * L2
    return (sx, sy), (ex, ey), (hx, hy)

# ── faces ──────────────────────────────────────────────────────────────────
def face(fc, mood, feat=INK):
    """Brows, mouth and closed eyes take `feat` (ink, or white on a dark body). Eyes are white with ink pupils."""
    cx, ey, gap, r, lw = fc['cx'], fc['ey'], fc['gap'], fc['r'], fc['lw']
    brow, my, mw, look = fc['brow'], fc['mouth_y'], fc['mouth_w'], fc.get('look', 0)
    g = []
    stroke = lambda d, w=lw: g.append(f'<path d="{d}" fill="none" stroke="{feat}" stroke-width="{r1(w)}" stroke-linecap="round"/>')
    def arc(x, lift, bend):
        y0 = ey - brow - lift
        stroke(f'M{r1(x - r)} {r1(y0 + bend)} Q{r1(x)} {r1(y0 - bend * 2)} {r1(x + r)} {r1(y0 + bend)}')
    def eye(x, rr, px, py, pr):
        g.append(f'<circle cx="{r1(x)}" cy="{r1(ey)}" r="{r1(rr)}" fill="{WHITE}" stroke="{INK}" stroke-width="{r1(lw)}"/>')
        g.append(f'<circle cx="{r1(x + px)}" cy="{r1(ey + py)}" r="{r1(pr)}" fill="{INK}"/>')
    L, R = cx - gap / 2, cx + gap / 2
    if mood == 'happy':
        for x in (L, R): stroke(f'M{r1(x - r)} {r1(ey + 2)} Q{r1(x)} {r1(ey - r * 1.15)} {r1(x + r)} {r1(ey + 2)}', lw + .6)
        arc(L, 0, 2.5); arc(R, 0, 2.5); w = mw * 1.3
        g.append(f'<path d="M{r1(cx - w)} {r1(my - 3)} Q{r1(cx)} {r1(my + w * 1.35)} {r1(cx + w)} {r1(my - 3)} Z" fill="{feat}" stroke="{feat}" stroke-width="2" stroke-linejoin="round"/>')
    elif mood == 'surprised':
        for x in (L, R): eye(x, r * 1.15, 0, 0, r * .62)          # pupils stay big: never tiny
        arc(L, 5, 2.5); arc(R, 5, 2.5)
        g.append(f'<ellipse cx="{r1(cx)}" cy="{r1(my + 3)}" rx="{r1(mw * .45)}" ry="{r1(mw * .62)}" fill="{feat}"/>')
    elif mood == 'focused':
        for x in (L, R): eye(x, r, r * .38, r * .05, r * .56)     # glancing at the task
        for x in (L, R): stroke(f'M{r1(x - r)} {r1(ey - brow + 5)} L{r1(x + r)} {r1(ey - brow + 5)}')
        mx = cx + 2
        g.append(f'<ellipse cx="{r1(mx + mw * .7)}" cy="{r1(my + 3.5)}" rx="{r1(mw * .32)}" ry="{r1(mw * .4)}" fill="{TONGUE}" stroke="{INK}" stroke-width="2"/>')
        stroke(f'M{r1(mx - mw * .8)} {r1(my)} L{r1(mx + mw * .9)} {r1(my)}')
    else:
        for x in (L, R): eye(x, r, look * r * .3, r * .1, r * .56)
        arc(L, 0, 1.2); arc(R, 0, 1.2)
        stroke(f'M{r1(cx - mw)} {r1(my)} Q{r1(cx)} {r1(my + mw * .8)} {r1(cx + mw)} {r1(my)}')
    return g

# ── one character ──────────────────────────────────────────────────────────
def character(key, mood='neutral', fill=None, ink=INK, feat=INK, mitt=None, standalone=True):
    c = CHARS[key]; fill = fill or BRAND[key]; mitt = mitt or WHITE
    back, g = [], []
    line = lambda d, w=LINE: f'<path d="{d}" fill="none" stroke="{ink}" stroke-width="{w}" stroke-linecap="round"/>'
    if c.get('speed'):
        back += [line(f'M{x0} {y} H{x1}') for x0, y, x1 in SPEED_LINES]
    if c.get('hover'):
        back.append(f'<ellipse cx="110" cy="174" rx="26" ry="5" fill="{ink}" opacity=".18"/>')
    if c.get('feet'):
        back += [f'<ellipse cx="{x}" cy="177" rx="11" ry="6" fill="{ink}"/>' for x in c['feet']]
    if c.get('base'):        # Brick sits on a thick base wider than its body: weight
        back.append(f'<path d="M40 176 H164" stroke="{ink}" stroke-width="9" stroke-linecap="round"/>')
    if c.get('curl'):        # Dot's springy curl: curiosity
        x, y, s = *c['curl'], 1.4
        back.append(line(f'M{x} {y} C{r1(x - 2 * s)} {r1(y - 14 * s)} {r1(x + 10 * s)} {r1(y - 22 * s)} {r1(x + 16 * s)} {r1(y - 14 * s)} '
                         f'C{r1(x + 20 * s)} {r1(y - 8 * s)} {r1(x + 12 * s)} {r1(y - 2 * s)} {r1(x + 8 * s)} {r1(y - 8 * s)}', LINE + 1))
    if c.get('arms'):        # Loop's rubber-hose arms and big round mitts
        for side, shoulder in zip(('l', 'r'), c['shoulders']):
            (sx, sy), (ex, ey), (hx, hy) = arm_points(shoulder, side, MOOD_ARMS[mood][side])
            back.append(line(f'M{r1(sx)} {r1(sy)} Q{r1(ex)} {r1(ey)} {r1(hx)} {r1(hy)}'))
            back.append(f'<circle cx="{r1(hx)}" cy="{r1(hy)}" r="{MITT_R}" fill="{mitt}" stroke="{ink}" stroke-width="{LINE}"/>')
    g.append(f'<path d="{c["body"]}" transform="translate({SHADOW[0]} {SHADOW[1]})" fill="{ink}"/>')
    g.append(f'<path d="{c["body"]}" fill="{fill}" stroke="{ink}" stroke-width="{LINE}" stroke-linejoin="round"/>')
    g += face(c['face'], mood, feat)
    body = '\n  '.join(g)
    if c.get('lean'):        # Zip leans into the direction of travel
        body = f'<g transform="rotate({c["lean"]} {c["pivot"][0]} {c["pivot"][1]})">\n  {body}\n  </g>'
    svg = '\n  '.join(back + [body])
    if not standalone: return svg
    title = f'{c["name"]}, {c["role"]} — {mood}'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" width="200" height="200" role="img" aria-label="{title}">\n'
            f'  <title>{title}</title>\n  {svg}\n</svg>\n')

# ── logo mark: Dot redrawn per size (thicker line and shadow as it shrinks) ─
def logo(size):
    lw, sh = {48: 10, 32: 13, 16: 18}[size], {48: 8, 32: 10, 16: 12}[size]
    R, cx, cy = 74 - lw / 2 - sh / 2, 96, 104
    g = []
    if size == 48:           # the curl survives at 48px only
        g.append(f'<path d="M{cx - 4} {r1(cy - R + 4)} C{cx - 8} {r1(cy - R - 26)} {cx + 18} {r1(cy - R - 44)} {cx + 30} {r1(cy - R - 26)} '
                 f'C{cx + 38} {r1(cy - R - 12)} {cx + 22} {r1(cy - R)} {cx + 14} {r1(cy - R - 12)}" fill="none" stroke="{INK}" stroke-width="12" stroke-linecap="round"/>')
    g.append(f'<circle cx="{cx + sh}" cy="{cy + sh}" r="{r1(R)}" fill="{INK}"/>')
    g.append(f'<circle cx="{cx}" cy="{cy}" r="{r1(R)}" fill="{BRAND["dot"]}" stroke="{INK}" stroke-width="{lw}"/>')
    if size == 16:           # two solid eyes, no mouth
        g += [f'<ellipse cx="{x}" cy="{cy - 4}" rx="14" ry="18" fill="{INK}"/>' for x in (cx - 24, cx + 24)]
    else:
        er, ex, ew = (18, 26, 7) if size == 48 else (21, 28, 9)
        for x in (cx - ex, cx + ex):
            g.append(f'<circle cx="{x}" cy="{cy - 8}" r="{er}" fill="{WHITE}" stroke="{INK}" stroke-width="{ew}"/>')
            g.append(f'<circle cx="{x + 3}" cy="{cy - 6}" r="{r1(er * .6)}" fill="{INK}"/>')
        g.append(f'<path d="M{cx - 20} {cy + 28} Q{cx} {cy + 46} {cx + 20} {cy + 28}" fill="none" stroke="{INK}" stroke-width="{8 if size == 48 else 11}" stroke-linecap="round"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" width="{size}" height="{size}" role="img" aria-label="toon">\n'
            f'  <title>toon</title>\n  ' + '\n  '.join(g) + '\n</svg>\n')

# ── themed samples: demo token slots from examples/demo-tokens.css ──────────
THEMES = {
    'riso-light':  dict(surface='#FFFDF8', ink='#1E1B2E', dot='#D92E86', loop='#0072B5', zip='#8F7600', brick='#1E1B2E', label='Riso Press · light'),
    'crayon-dark': dict(surface='#231E33', ink='#F4EFFF', dot='#B39BFF', loop='#FFB396', zip='#8FE0BE', brick='#D9D0F0', label='Crayon Cloud · dark'),
}
def lum(hex_color):
    n = int(hex_color[1:], 16); ch = [((n >> s) & 255) / 255 for s in (16, 8, 0)]
    f = lambda v: v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4
    return .2126 * f(ch[0]) + .7152 * f(ch[1]) + .0722 * f(ch[2])

def on_body(fill):           # features: ink whenever ink reaches 3:1 on the body; white only on bodies too dark for that
    return INK if (lum(fill) + .05) / (lum(INK) + .05) >= 3 else WHITE

def lineup(theme=None):
    t = THEMES.get(theme)
    bg = t['surface'] if t else '#FFF7EC'; ink = t['ink'] if t else INK
    mitt = ink if lum(ink) > .5 else WHITE      # on dark surfaces the mitts take the light ink, like the outline
    parts = [f'<rect width="880" height="250" rx="16" fill="{bg}"/>']
    for i, key in enumerate(['dot', 'brick', 'zip', 'loop']):
        fill = t[key] if t else BRAND[key]
        parts.append(f'<g transform="translate({20 + i * 215},20)">{character(key, fill=fill, ink=ink, feat=on_body(fill), mitt=mitt, standalone=False)}</g>')
    parts.append(f'<path d="M20 202 H860" stroke="{ink}" stroke-width="3" stroke-linecap="round"/>')
    title = f'toon cast line-up{" — " + t["label"] if t else ""}'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 250" width="880" height="250" role="img" aria-label="{title}">\n'
            f'  <title>{title}</title>\n  ' + '\n  '.join(parts) + '\n</svg>\n')

def export_canvas_shapes(path):
    """Shapes, faces and details for the canvas demos (examples/cast.js draws with these)."""
    data = {}
    for key, c in CHARS.items():
        b = c['box']
        d = dict(cx=b['cx'], cy=(b['top'] + b['bottom']) / 2, h=b['bottom'] - b['top'], body=c['body'], face=c['face'],
                 brand=BRAND[key], name=c['name'])
        for k in ('feet', 'curl', 'base', 'lean', 'pivot', 'shoulders'):
            if c.get(k) is not None: d[k] = c[k]
        if c.get('speed'): d['speed'] = SPEED_LINES
        if key == 'zip':     # the tip of the egg, after the lean: where follow-through speed lines attach
            a = math.radians(c['lean']); px, py = c['pivot']; dx, dy = 68 - px, 110 - py
            d['tail'] = [round(px + dx * math.cos(a) - dy * math.sin(a), 1), round(py + dx * math.sin(a) + dy * math.cos(a), 1)]
        data[key] = d
    data['_'] = dict(line=LINE, shadow=SHADOW, mitt=MITT_R, arm=ARM, arms=MOOD_ARMS, tongue=TONGUE)
    path.write_text('/* Generated by brand/build.py: cast shapes for the canvas demos. Do not edit by hand. */\n'
                    'window.CastShapes = ' + json.dumps(data, separators=(',', ':')) + ';\n')

if __name__ == '__main__':
    for d in ('cast', 'logo', 'themed'): (OUT / d).mkdir(exist_ok=True)
    n = 0
    for key in CHARS:
        for mood in MOODS:
            (OUT / 'cast' / f'{key}-{mood}.svg').write_text(character(key, mood)); n += 1
    for s in (48, 32, 16): (OUT / 'logo' / f'toon-mark-{s}.svg').write_text(logo(s)); n += 1
    (OUT / 'cast-lineup.svg').write_text(lineup()); n += 1
    for th in THEMES: (OUT / 'themed' / f'cast-{th}.svg').write_text(lineup(th)); n += 1
    export_canvas_shapes(OUT.parent / 'examples' / 'cast-shapes.js')
    print(f'wrote {n} SVG files to {OUT} and examples/cast-shapes.js')
