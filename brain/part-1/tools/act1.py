from kit import *
SUN = '#ffe2a0'
def sky_dawn(c, cx, cy, s, sx, sy, t, blur=0, glowr=900, k=1.):
    lay(c, bgi('cloud-sky_sky_dawn.jpg', k, blur), cx, clampy(cy, s), s); vgrad(c, [(0, '#1a3a7a', .25), (.5, '#ffd9a0', .10), (.8, '#ffcf8a', .22)], a=1)
    glow(c, sx, sy, glowr, '#ff9a3c', .42); glow(c, sx, sy, glowr * .34, '#ffd890', .55); c.drawCircle(sx, sy, glowr * .062, P('#fff6d8', .95, blur=7))
# ---------- 1. above the clouds ----------
def s01(c, t, n):
    u = t / 5.; cy = lerp(545, 720, eo(u, 2)); sky_dawn(c, 1280 + 60 * u, cy, lerp(1.10, 1.0, u) * 1.02, 960, 1000 - (cy - 545) * .95, t)
    vgrad(c, [(0, '#0e1c44', .55), (.55, '#0e1c44', .22), (1, '#0e1c44', 0)]); rays(c, t, 960, 1000 - (cy - 545) * .95, 11, 1500, '#ffe6b0', .16, 3, (3.3, 6.1))
    for i, (x, y, s, z) in enumerate(((230, 330, 150, .5), (1690, 260, 105, .35), (1560, 760, 200, .9), (560, 820, 70, .3))):
        yy = y - (cy - 545) * z * 1.5 + 160 * z + 9 * math.sin(t * .8 + i * 2); xx = x - 70 * u * z; rock(c, xx, yy, s, 8 * math.sin(t * .25 + i) + i * 20, 11 + i, kt='#ffe9bb', km='#6d8fbd', kd='#22345f', ink='#0f1830', rimk='#fff6dc', lw=2.2, sq=1.25)
    fogs(c, fog(3, 6, 4), -t * 40, 520 - (cy - 545) * 1.7, 1.15, '#fff0d6', .75); fogs(c, fog(8, 5, 3), -t * 90 + 500, 640 - (cy - 545) * 2.0, 1.5, '#dfe9f6', .6)
    a = sm(.9, 1.9, t) * (1 - sm(3.5, 4.3, t))
    if a > 0:
        f = font('Cinzel.ttf', 74, 500); p = tpath('Nimquo', f, 26 + 5 * u); c.save(); c.translate(W / 2, 400); c.drawPath(p, P('#0c1a40', .75 * a, blur=16)); c.drawPath(p, P('#fffaf0', a)); q = tpath('presents', font('Cinzel.ttf', 36, 500), 14 + 3 * u); c.translate(0, 72); c.drawPath(q, P('#20345f', .5 * a, blur=10)); c.drawPath(q, P('#fffaf0', a * .95)); c.restore()
    white(c, 1 - sm(0, 1.6, t), '#000000'); return dict(bloom=.32, vig=.7)
# ---------- 2. two friends on the high cliff ----------
def s02(c, t, n):
    u = t / 6.; s = lerp(.92, 1.10, u); X, Y = lerp(1180, 1120, u), lerp(600, 520, u); t2 = two(t)
    lay(c, bgi('high-cliff_sky_dawn.jpg'), 1280 + (X - 1280) * .35, 640 + (Y - 640) * .35, lerp(.92, .97, u)); sx, sy = lerp(560, 520, u), lerp(610, 640, u); vgrad(c, [(0, '#16306a', .30), (.45, '#ffd9a0', .10), (.75, '#ffc680', .32), (1, '#ffc680', .1)]); glow(c, sx, sy, 1050, '#ff9a3c', .45); glow(c, sx, sy, 380, '#ffd890', .55); c.drawCircle(sx, sy, 56, P('#fff6d8', .95, blur=7)); rays(c, t, sx, sy, 13, 1500, '#ffe0a0', .17, 5, (3.4, 6.2))
    for i in range(7): b = (t * 34 + i * 47) % 900; x = 640 + b * 1.1 + 22 * i; y = 250 + 40 * math.sin(i * 2.1) - b * .12; w = 7 + 4 * h1(i); f = math.sin(two(t) * 11 + i * 1.7) * .8; c.drawPath(curve([(x - w * 1.6, y - w * f), (x - w * .5, y - w * .25 * f - 1), (x, y + 1.5), (x + w * .5, y - w * .25 * f - 1), (x + w * 1.6, y - w * f)]), P('#22345f', .8, w=2.2))
    fogs(c, fog(5, 6, 4), -t * 26, 640, 1.1, '#ffeccc', .5)
    lay(c, bgi('high-cliff_gnd_dawn.png'), X, Y, s); k = s; px = lambda x, y: (W / 2 + (x - X) * s, H / 2 + (y - Y) * s)
    # two small figures, dark against the light
    for nm, x, y, hh, D, fl in (('g_back.png', 1118, 311, 118, m_gback(t2 * 1.1, 1.5), 1), ('f_turn.png', 1232, 312, 120, m_fturn(t2 * 1.1, 1.5), 1)):
        S = spr(nm, 420); q = px(x, y); z = hh * s / S.H
        im = shot(lambda d: S.draw(d, M(q[0], q[1], z, 0, S.W * .5, S.H * .965, sx=z * fl, sy=z), D)); lit(c, im, tint='#5a5f86' if nm[0] == 'g' else '#8a86b8', rims=[('#ffe9b8', 2.4, .6, 0, 1.)])
    fogs(c, fog(9, 5, 3), -t * 60 + 300, 760, 1.35, '#fff1d8', .8); embers(c, t, 40, 4, k=('#fff2c8', '#ffe0a0'), up=-14, drift=60, size=(1.2, 3), a=.7); return dict(bloom=.3, vig=.75)
# ---------- 3. the two friends from behind ----------
def pair(c, t, z, gx, fx, by, lean=0):
    t2 = two(t); hd = 5 * sm(.75, 1.1, t2) - 3 * sm(1.5, 2.0, t2); gh = -7 * sm(1.7, 2.2, t2)
    def DF(s, Q): return rot(s, m_fturn(t2)(s, Q), [(200, -40), (900, -40), (900, 520), (560, 600), (200, 600)], (560, 560), hd, 60)
    def DG(s, Q): return rot(s, m_gback(t2)(s, Q), [(380, -40), (900, -40), (900, 540), (380, 540)], (620, 560), gh, 60)
    S = spr('g_back.png', 1100); F_ = spr('f_turn.png', 1100); k = 830 / 1808 * z; q = 850 / 2052 * z
    a = shot(lambda d: S.draw(d, M(gx, by, k, 0, 690, 1745), DG)); b = shot(lambda d: F_.draw(d, M(fx, by + 6, q, lean, 600, 1990), DF)); return a, b
def s03(c, t, n):
    u = t / 6.; z = lerp(1.0, 1.16, u); sx, sy = 960, 560; sky_dawn(c, 1330 + 30 * u, 520, lerp(1.0, 1.05, u), sx, sy, t, 3, 1000); rays(c, t, sx, sy, 14, 1600, '#ffe0a0', .15, 8)
    fogs(c, fog(5, 6, 4), -t * 30, 620, 1.1, '#fff0d4', .6); cy = 540; c.save(); c.translate(W / 2, cy); c.scale(z, z); c.translate(-W / 2, -cy)
    g = bgi('mountain-slope_gnd_dawn.png'); dimg(c, g, M(960, 862, 1.12, -7.5, 1280, 445)); c.restore(); by = cy + (930 - cy) * z
    a, b = pair(c, t, z, W / 2 + (640 - W / 2) * z, W / 2 + (1270 - W / 2) * z, by)
    for x in (640, 1270): c.save(); c.translate(W / 2 + (x - W / 2) * z, by - 6); c.scale(1, .16); c.drawCircle(0, 0, 150 * z, P('#0d1734', .55, blur=26)); c.restore()
    edge(c, a, INKG, 1); lit(c, a, tint='#c9b0a8', shade=(430, 1000, '#3a2a5a', .55), rims=[('#fff0c4', -9, 3, 1.5, .95)]); edge(c, b, INKD, 1); lit(c, b, tint='#c8b8d8', shade=(430, 1000, '#1a1a4a', .5), rims=[('#ffe9c0', 9, 3, 1.5, .95)])
    fogs(c, fog(12, 5, 3), -t * 80, 820, 1.4, '#fff3dc', .7); embers(c, t, 46, 6, k=('#fff2c8', '#ffe0a0'), up=-10, drift=70, size=(1.4, 3.6), a=.8); return dict(bloom=.3, vig=.8)
# ---------- 3b. his friend looks at him ----------
def s03b(c, t, n):
    u = t / 3.5; t2 = two(t); sky_dawn(c, 1180 + 30 * u, 520, 1.45, 1640, 520, t, 9, 1200, .5); rays(c, t, 1640, 520, 12, 1700, '#ffe0a0', .15, 13); fogs(c, fog(5, 6, 4), -t * 26, 560, 1.4, '#fff0d4', .45); s = lerp(1.50, 1.58, u); look_ = sm(1.75, 2.1, t); nod = 5 * sm(.3, .6, t) - 5 * sm(1.0, 1.4, t); m = M(850, 545 + nod, s, .5 * math.sin(t * .9) - 1.2 * look_, 610, 470); S = spr('f_cside_nm.png', None, 34); op = talking('f1b', t - .35)
    def D(sp, Q): Q = wave(Q, (900, 260), (1080, 40), 12, t2, .9, 2.4, 200); return wave(Q, (430, 230), (60, 60), 12, t2, .9, 2.0, 260)
    def f(d):
        S.draw(d, m, D); d.save(); d.concat(m); E = curve([(822, 352), (846, 338), (884, 372), (908, 430), (906, 486), (888, 502), (856, 474), (830, 414)], True); b = sm(0, 1, max(0, 1 - abs(t - 1.72) / .11, 1 - abs(t - 3.1) / .1)); d.drawPath(E, P('#f4eefa')); d.save(); d.clipPath(E, skia.ClipOp.kIntersect, True); ix, iy = lerp(882, 868, look_), lerp(424, 430, look_); d.drawOval(skia.Rect.MakeXYWH(ix - 23, iy - 40, 46, 80), P('#4a7f96')); d.drawOval(skia.Rect.MakeXYWH(ix - 10, iy - 26, 20, 52), P('#0b0519')); d.drawOval(skia.Rect.MakeXYWH(ix + 4, iy - 24, 13, 17), P('#ffffff')); d.drawPath(curve([(815, 340), (850, 330), (892, 366), (916, 426), (900, 372), (850, 322)], True), P('#2a1a52', .8))
        if b > 0: d.drawRect(skia.Rect.MakeLTRB(800, 320, 930, lerp(320, 512, b)), P('#4f3b86'))
        d.restore(); d.drawPath(E, P(INKD, 1, w=6)); d.drawPath(curve([(812, 300), (850, 288), (892, 306)]), P(INKD, 1, w=6)); mouth(d, 'small', M(842, 716, .40 if op else .36, -4, 118, 60), int(op)); d.restore()
    q = shot(f); edge(c, q, INKD, 2); lit(c, q, tint='#f4e4ee', shade=(500, 1150, '#241a5a', .4), rims=[('#ffedc8', -15, 1, 4, .95)]); glow(c, 1750, 420, 900, '#ffc873', .16); embers(c, t, 32, 24, k=('#fff2c8', '#ffe0a0'), up=-10, drift=50, size=(2, 6), a=.8); return dict(bloom=.28, vig=.75)
# ---------- 4. "Always. That's a promise." ----------
TALK = {}
def talking(name, t):   # open or closed mouth, from the loudness of the voice
    if name not in TALK:
        import json; TALK[name] = json.load(open('/home/claude/p2/vo/env.json')).get(name, [])
    i = int(two(t) * 15 + .01); E = TALK[name]; return i >= 0 and i < len(E) and E[i] > 0
def blink(q, eyes, a):  # a: 0 open .. 1 closed; eyes: outlines in the big picture, colour of the skin
    if a <= 0: return
    for E, kk in eyes:
        x0, y0, x1, y1, bend = E; p = skia.Path(); p.addPath(curve([(x0, (y0 + y1) / 2 + 12), ((x0 + x1) / 2, y0 - 6), (x1, (y0 + y1) / 2 + 4)])); yb = lerp(y0 - 2, y1 - 4, a); p.lineTo(x1, (y0 + y1) / 2 + 4); p.quadTo((x0 + x1) / 2, yb + bend, x0, (y0 + y1) / 2 + 12); p.close(); q.drawPath(p, P(kk)); q.drawPath(curve([(x0 - 4, (y0 + y1) / 2 + 12), ((x0 * 2 + x1) / 3, lerp((y0 + y1) / 2, yb + bend * .55, .8)), ((x0 + x1 * 2) / 3, lerp((y0 + y1) / 2, yb + bend * .5, .8)), (x1 + 4, (y0 + y1) / 2 + 4)]), P(INKG, 1, w=7))
def s04(c, t, n):
    u = t / 3.5; sky_dawn(c, 1560 + 20 * u, 480, 1.35, 1560, 330, t, 9, 1150, .5); rays(c, t, 1560, 330, 12, 1700, '#ffe0a0', .14, 12); fogs(c, fog(5, 6, 4), -t * 24, 560, 1.4, '#fff0d4', .45)
    im = img('t/gsoft_o.png' if talking('g2', t - .6) else 't/gsoft_c.png'); s = lerp(.885, .925, u); nod = 7 * sm(.55, .8, t) - 7 * sm(1.0, 1.4, t); bl = max(0, 1 - abs(t - .28) / .1, 1 - abs(t - 2.95) / .12)
    def ov(d): d.save(); d.concat(M(905, 560 + nod, s, .7 * math.sin(t * .8), 1290, 660)); blink(d, [((976, 452, 1310, 636, 10), '#cf9524'), ((1482, 498, 1712, 640, 8), '#d99f2b')], sm(0, 1, bl)); d.restore()
    q = shot(lambda d: (dimg(d, im, M(905, 560 + nod, s, .7 * math.sin(t * .8), 1290, 660)), ov(d))); lit(c, q, tint='#fff1e2', rims=[('#fff4d2', -13, 2, 3, .9)], shade=(500, 1150, '#7a3a20', .35)); glow(c, 1700, 250, 900, '#ffc873', .16); embers(c, t, 30, 23, k=('#fff2c8', '#ffe0a0'), up=-10, drift=50, size=(2, 6), a=.8); return dict(bloom=.28, vig=.75)
# ---------- 5. the promise: two tails hook into each other ----------
def tailpts(K): return np.array([(p.x(), p.y()) for p in (lambda m: [m.getPosTan(m.getLength() * i / 60)[0] for i in range(61)])(skia.PathMeasure(curve(K), False))])
def tailbody(c, Q, w0, w1, sk, sh, li, ink, a=0, b=60, lw=6):
    Q = Q[a:b + 1]; wf = lambda u: lerp(w0, w1, (a + u * (b - a)) / 60); d = np.gradient(Q, axis=0); L = np.hypot(*d.T)[:, None] + 1e-6; N = np.stack([-d[:, 1], d[:, 0]], 1) / L; w = np.array([wf(i / (len(Q) - 1)) for i in range(len(Q))])[:, None] / 2; band = lambda p, q: path(np.vstack([Q + N * w * p, (Q + N * w * q)[::-1]]))
    c.drawPath(band(1, -1), P(sk)); c.drawPath(band(.15, 1), P(sh)); c.drawPath(band(-.55, -1), P(li)); 
    for k in (1, -1): c.drawPath(path(Q + N * w * k, False), P(ink, 1, w=lw, cap=False))
def leaf(c, p, an, s, sk, sh, li, ink):
    c.save(); c.translate(*p); c.rotate(math.degrees(an)); c.scale(s, s); L = curve([(-14, -20), (60, -78), (170, -96), (300, -46), (392, 14)]); L.addPath(curve([(392, 14), (290, 62), (160, 78), (60, 50), (-14, 20)]), skia.Path.AddPathMode.kExtend_AddPathMode); L.close(); c.drawPath(L, P(sk)); c.save(); c.clipPath(L, skia.ClipOp.kIntersect, True); c.drawPath(path([(-20, 6), (392, 14), (300, 140), (-20, 120)]), P(sh)); c.drawPath(curve([(-14, -20), (60, -78), (170, -96), (300, -46), (392, 14), (300, -20), (170, -66), (60, -50)], True), P(li)); c.restore(); c.drawPath(L, P(ink, 1, w=6 / s)); c.drawPath(curve([(-10, 2), (120, -10), (280, 4)]), P(ink, 1, w=4 / s)); c.restore()
def arrow(c, p, an, s, sk, sh, li, ink):
    c.save(); c.translate(*p); c.rotate(math.degrees(an)); c.scale(s, s); L = path([(-10, -22), (-24, -40), (-72, -104), (40, -78), (150, -34), (236, 0), (150, 34), (40, 78), (-72, 104), (-24, 40), (-10, 22)]); c.drawPath(L, P(sk)); c.save(); c.clipPath(L, skia.ClipOp.kIntersect, True); c.drawPath(path([(-80, 6), (236, 0), (150, 140), (-80, 140)]), P(sh)); c.drawPath(path([(-72, -104), (40, -78), (150, -34), (236, 0), (140, -14), (34, -50), (-40, -70)]), P(li)); c.restore(); c.drawPath(L, P(ink, 1, w=6 / s)); c.restore()
def s05(c, t, n):
    u = t / 3.; t2 = two(t); sky_dawn(c, 1300 + 24 * u, 560, 1.5, 960, 470, t, 10, 1000, .5); rays(c, t, 960, 470, 14, 1500, '#ffe0a0', .16, 14); fogs(c, fog(5, 6, 4), -t * 30, 600, 1.3, '#fff0d4', .5)
    p = back(cl((t2 - .1) / 1.45), 1.0); pull = 10 * math.sin(max(0, t2 - 1.3) * 9) * math.exp(-max(0, t2 - 1.3) * 3); w = lambda i, s: 14 * math.sin(t2 * 2.2 + i * .9 + s) * (1 - .6 * cl(p))
    A0 = [(150, 1240), (330, 960), (470, 760), (560, 560), (610, 380), (700, 230)]; A1 = [(150, 1240), (430, 1010), (690, 800), (900, 640), (1040, 480), (960, 350), (800, 400), (790, 560)]; A0 = [tuple(np.array(A0[min(5, int(i * 5 / 7))]) * (1 - (i * 5 / 7) % 1) + np.array(A0[min(5, int(i * 5 / 7) + 1)]) * ((i * 5 / 7) % 1)) for i in range(8)]
    G = [(lerp(a[0], b[0], p) + w(i, 0) - pull * (i / 7), lerp(a[1], b[1], p) + w(i, 1) * .5) for i, (a, b) in enumerate(zip(A0, A1))]
    V = [(W - lerp(a[0], b[0], p) + w(i, 3) + pull * (i / 7) + 10, lerp(a[1], b[1], p) + 26 * p * (i > 3) + w(i, 4) * .5) for i, (a, b) in enumerate(zip(A0, A1))]
    c.save(); z = lerp(1.0, 1.07, u); c.translate(960, 520); c.scale(z, z); c.translate(-960, -520); QG, QV = tailpts(G), tailpts(V); an = lambda Q: math.atan2(Q[-1][1] - Q[-4][1], Q[-1][0] - Q[-4][0]); g = ('#e9b43a', '#c07a1c', '#fff3d0', INKG); v = ('#5f45a8', '#3a2674', '#cfc8ff', INKD)
    def both(d):
        leaf(d, QG[-1], an(QG) + .5, .80, *g); tailbody(d, QG, 74, 50, *g); arrow(d, QV[-1], an(QV) - .35, .95, *v); tailbody(d, QV, 74, 50, *v); tailbody(d, QG, 74, 50, *g, a=20, b=37)
    im = shot(both); lit(c, im, tint='#f6e6e2', shade=(500, 1200, '#2a2250', .55)); 
    f = max(0, t - 1.22)
    if 0 < f < .9: x, y = 962, 452; k = 1 - f / .9; glow(c, x, y, 420 * eo(f / .4), '#ffd98a', .8 * k); ring(c, rng(n // 2), x, y, 90 + 420 * eo(f / .8), 20 * k, .8, '#fff6dc', .75 * k, jag=.6); [c.drawPath(burst(rng(i), x + math.cos(i * 1.7) * (80 + 330 * eo(f / .8)), y + math.sin(i * 1.7) * (60 + 240 * eo(f / .8)), 3, 26 * k, 4, 1, .1), P('#fff8e0', k)) for i in range(9)]
    c.restore(); embers(c, t, 34, 19, k=('#fff2c8', '#ffe0a0'), up=-10, drift=50, size=(2, 6), a=.8); return dict(bloom=.32, vig=.8)
# ---------- 6. the star ----------
def s06(c, t, n):
    u = t / 2.1; k = sm(.3, 2., t); sky_dawn(c, 1280, 470, lerp(1.0, 1.08, u), 500, 780, t, 0, 900 * (1 - .4 * k)); vgrad(c, [(0, '#06142e', .85 * k), (.6, '#0a2450', .55 * k), (1, '#0a2450', .25 * k)]); fogs(c, fog(5, 6, 4), -t * 20 * (1 - k), 700, 1.2, '#dfe9f6', .5)
    x, y = 1130, 330; g = back(cl((t - .35) / .5), 2.5) * .10 + .16 * ei((t - .8) / 1.3, 3); glow(c, x, y, 300 + 1500 * k, '#1fb6ff', .20 + .55 * k); rays(c, t * 2, x, y, 16, 1500, '#7fe6ff', .12 + .2 * k, 21)
    if t > .35: xstar(c, x, y, max(.02, g * 2.2), n, 1, 1, thin=.62)
    c.drawRect(skia.Rect.MakeXYWH(-10, y - 2 - 3 * k, W + 20, 4 + 6 * k), P('#9ff2ff', .5 * k, blur=6, mode=BM.kPlus)); return dict(bloom=.8, vig=.9)
# ---------- 7. the star in his eye ----------
def s07(c, t, n):
    u = t / 1.7; s = lerp(1.62, 1.80, eo(u, 2)); X, Y = 600, 345; dx, dy, _ = shake(t, 5 * u, 3); pin = sm(.35, .7, t)
    def D(sp, Q): d = Q - np.array([740., 385.]); w = np.exp(-(d[:, 0] / 90) ** 2 - (d[:, 1] / 190) ** 2)[:, None]; return Q - d * w * np.array([[.42 * pin, .10 * pin]])
    S = spr('raw/g_eye.png', None, 40); sm_ = M(W / 2 + dx, H / 2 + dy, s, -1.5, X, Y); S.draw(c, sm_, D); rect(c, '#b9b6e8', 1, BM.kModulate); k = cl(.15 + u * .9)
    c.save(); c.concat(sm_); E = curve([(114, 150), (330, 146), (560, 190), (800, 300), (960, 440), (1088, 560), (900, 574), (640, 552), (420, 480), (260, 360)], True); c.clipPath(E, skia.ClipOp.kIntersect, True); c.drawRect(skia.Rect.MakeWH(1300, 800), P('#03101f', .35)); x, y = lerp(420, 470, u), lerp(250, 330, u); glow(c, x, y, 420, '#19b4ff', .7 * k); xstar(c, x, y, lerp(.16, .42, ei(u, 2)), n, 1, 1, thin=.7); c.drawPath(curve([(180, 220), (420, 300), (760, 470), (980, 548)]), P('#8fefff', .28 * k, w=26, blur=14, mode=BM.kPlus)); c.restore()
    vgrad(c, [(0, '#2a7ae0', .16 * k), (.5, '#0a3a8a', .05 * k), (1, '#0c0a34', .55)], a=1); glow(c, 260, -60, 1000, '#6ab4ff', .34 * k); return dict(bloom=.6, vig=1.)

# ---------- 8. "Look out!" ----------
def face(d, n, m, mk=None, mm=None, op=1):   # a sheet face with one of the brother's mouths; mm: place of the mouth on the face
    d.save(); d.concat(m); d.drawImage(img(n), 0, 0, LIN, None)
    if mk: mouth(d, mk, mm, op)
    d.restore()
K_ = 996 / 620
def s08(c, t, n):
    u = t / 1.0; k = ei(u, 2); dx, dy, r = shake(t, 4 + 14 * k, 5, 18); c.save(); c.translate(dx, dy); lay(c, bgi('cloud-sky_sky_dawn.jpg', .5, 8), 1000 + 260 * u, 600, 1.4); vgrad(c, [(0, '#06244e', .8), (1, '#06244e', .55)]); R = rng(n // 2, 8); blades(c, R, 1500, -200, 700, 2600, 34, k='#bff3ff', a=.25 + .4 * k, th=(1.7, 3.3)); glow(c, 1650, -60, 1500, '#27c4ff', .55 + .4 * k)
    c.restore(); m = M(850 + dx, 560 + dy, lerp(1.24, 1.38, u), -2 + 2 * u, 450, 474); q = shot(lambda d: face(d, 'g_scared_nm.png', m, 'scared', M(395 * K_, 328 * K_, lerp(.34, .46, eo(u * 3)), -10, 200, 155))); edge(c, q, INKG, 2); lit(c, q, tint='#bcbfe6', rims=[('#9fefff', -15, 9, 5, 1.)], shade=(300, 1200, '#101a52', .5)); white(c, ei((t - .72) / .28, 2) * .9, '#dffaff'); return dict(bloom=.6, vig=.8)
# ---------- 9. he pushes him away, the star falls: black and white drawings ----------
def bw(c, fn, inv): c.clear(col('#ffffff' if inv else '#000000')); fn('#000000' if inv else '#ffffff', '#ffffff' if inv else '#000000')
def fig(c, nm, m, k, D=None, h=900): S = gx(h) if nm == 'g_front.png' else spr(nm, h); q = shot(lambda d: S.draw(d, m, D)); sil(c, q, k)
def ragged(c, R, k, n=60, x0=0, x1=W, up=True, L=(60, 420)):   # ink teeth from the edge of the picture
    for i in range(n): x = lerp(x0, x1, R.random()); l = lerp(*L, R.random() ** 2); w = 6 + 40 * R.random() ** 2; y = -10 if up else H + 10; s = 1 if up else -1; c.drawPath(path([(x - w, y), (x + w, y), (x + (R.random() - .5) * 90, y + s * l)]), P(k))
def s09(c, t, n):
    i = n // 3; R = rng(i, 9)
    if i in (0, 1):   # he throws himself at him
        def f(ink, pap): blades(c, R, 1130, 470, 330, 2200, 150, (.002, .022), ink, sq=.8); fig(c, 'f_side.png', M(700 + 60 * i, 560, .52, 24, 640, 1000), ink); fig(c, 'g_front.png', M(1290 + 90 * i, 520, .44, 26 + 8 * i, 700, 900), ink); 
        bw(c, f, True)
    elif i == 2:
        def f(ink, pap): blades(c, R, 960, 520, 260, 2200, 120, (.002, .03), ink); fig(c, 'f_side.png', M(800, 560, .60, 30, 640, 1000), ink); fig(c, 'g_front.png', M(1560, 470, .46, 62, 700, 900), ink)
        bw(c, f, False)
    elif i in (3, 4):   # the star comes down on him
        def f(ink, pap):
            w = 150 + 120 * (i - 3); c.drawPath(path([(960 - w * .35, -20)] + [(960 + w * (.5 + .4 * R.random()) * (j / 9 + .35), j * 120 - 20) for j in range(1, 10)] + [(960 - w * (.5 + .4 * R.random()) * (j / 9 + .35), j * 120 - 20) for j in range(9, 0, -1)]), P(ink)); blades(c, R, 960, 640, 300, 2200, 90, (.002, .02), ink); fig(c, 'f_front.png', M(960, 640, .34, 0, 560, 1200), pap); ragged(c, R, ink, 50, up=False)
        bw(c, f, False)
    elif i == 5:
        def f(ink, pap): c.drawPath(burst(R, 960, 560, 330, 1500, 40, .75, .55), P(ink)); fig(c, 'f_front.png', M(960, 640, .40, 0, 560, 1200), pap); xstar(c, 975, 410, .5, n, 1, 1, k=ink) if 0 else None
        bw(c, f, True)
    elif i == 6:
        def f(ink, pap): blades(c, R, 960, 540, 120, 2200, 200, (.002, .02), ink); c.drawPath(burst(R, 960, 540, 60, 420, 16, 1, .4), P(ink))
        bw(c, f, True)
    else: c.clear(col('#ffffff'))
    return dict(bloom=0, vig=0)
# ---------- 10. the sky turns red ----------
def s10(c, t, n):
    u = t / 3.; dx, dy, r = shake(t, 26 * math.exp(-t * 1.1) + 4, 11, 16); c.save(); c.translate(dx, dy); s = lerp(1.0, 1.06, eo(u, 2)); X, Y = 1240, 575; ox, oy = W / 2 + (1000 - X) * s, H / 2 + (462 - Y) * s
    lay(c, bgi('open-plain_sky_dawn.jpg'), X, Y, s); lay(c, bgi('open-plain_gnd_dawn.png'), X, Y, s)
    rr = 2300 * eo(cl((t - .12) / 1.9), 2.2); R = rng(n // 2, 12)
    if rr > 4:   # the red world behind the edge of the wave
        Q = [(ox + math.cos(i / 90 * 6.2832) * rr * (1 + .05 * R.random()), oy + math.sin(i / 90 * 6.2832) * rr * (1 + .05 * R.random())) for i in range(90)]; c.save(); c.clipPath(path(Q), skia.ClipOp.kIntersect, True); lay(c, bgi('open-plain_sky_red.jpg'), X, Y, s); lay(c, bgi('open-plain_gnd_red.png'), X, Y, s); c.restore(); a = 1 - sm(1.1, 2.0, t); c.drawPath(path(Q), P('#ff5a7a', .8 * a, w=70, blur=30, mode=BM.kPlus)); c.drawPath(path(Q), P('#fff0f4', .95 * a, w=16)); c.drawPath(path(Q), P('#fff0f4', .5 * a, w=60, blur=16))
    b = math.exp(-t * 1.0); w = 90 * (1 + .25 * n1(t * 20)) * b + 3   # pillar of light
    for ww, k, al, bl in ((w * 5, '#18b4ff', .5 * b, 60), (w * 2, '#59e2ff', .8 * b, 20), (w, '#f4feff', b ** .5, 3)): c.drawRect(skia.Rect.MakeLTRB(ox - ww / 2, -80, ox + ww / 2, oy + 10), P(k, al, blur=bl, mode=BM.kPlus))
    glow(c, ox, oy, 700 * b + 160, '#bff4ff', .95 * b); 
    for j in range(3): q = (t - .05 - j * .22); q > 0 and ring(c, R, ox, oy + 14, 1700 * eo(q / 2.2, 2), 90 * math.exp(-q * 1.2) + 6, .10, '#ffe4ec', .85 * math.exp(-q * 1.1))
    for j in range(26): q = t - .15 - h1(j, 3) * .5; a = h1(j) * 3.1416 + 3.1416; v = 500 + 900 * h1(j, 1); q > 0 and rock(c, ox + math.cos(a) * v * q, oy + math.sin(a) * v * q * .9 + 520 * q * q, 8 + 26 * h1(j, 2), 260 * q * (h1(j, 4) - .5) * 2, j + 40, lw=1.6)
    fogs(c, fog(8, 5, 3), -t * 60, 640 - 160 * sm(.5, 2., t), 1.5, '#e9bcc8', .95 * sm(.5, 1.3, t))
    for j in range(11): q = t - .5 - .07 * abs(j - 5); x = 190 * j + 60 * (h1(j, 5) - .5); q > 0 and puff(c, rng(j, 77), x, 1040 + 50 * h1(j, 6), 150 + 130 * h1(j, 7), two(q, 2) * .72, '#f3d3dc', '#a66f82', life=1.0, up=.9, lw=2)
    fogs(c, fog(12, 5, 3), -t * 140 + 400, 760, 1.6, '#dca6b6', .9 * sm(.8, 1.6, t))
    embers(c, t, 70, 31, a=sm(.8, 1.6, t)); c.restore(); white(c, 1 - sm(0, .5, t)); return dict(bloom=.55, vig=.85)
# ---------- 11. the title ----------
def s11(c, t, n):
    u = t / 4.; dx, dy, r = shake(t, 20 * math.exp(-t * 5), 13, 16); c.save(); c.translate(dx, dy); lay(c, bgi('cloud-sky_sky_red.jpg'), 1300 + 50 * u, clampy(640 - 30 * u, 1.05), 1.05 + .05 * u); fl = max(0, n1(t * 9, 4)) ** 4 * (t > .8) * .8; vgrad(c, [(0, '#1a0410', .75), (.5, '#3a0418', .35), (1, '#0e0208', .85)]); glow(c, 960, 500, 1200, '#ff2f5a', .20 + .25 * fl); fogs(c, fog(5, 6, 4), -t * 46, 560, 1.2, '#5a1026', .8, sy=1.0); fogs(c, fog(8, 5, 3), -t * 90, 700, 1.4, '#2a0612', .9)
    R = rng(n // 2, 14)
    if fl > .12: bolt(c, (300 + 1300 * h1(int(t * 9)), -20), (500 + 900 * h1(int(t * 9), 2), 560), R, 7, .2, k='#ff8fa8', core='#fff0f4', glow=.7)
    g = eo(t / .35, 3); a = sm(0, .18, t) * (1 - sm(3.55, 4., t)); z = lerp(1.22, 1., g) + .035 * u; c.save(); c.translate(960, 560); c.scale(z, z); f = font('Cinzel.ttf', 176, 800); p = tpath('The Promise', f, 14); xg = math.exp(-t * 1.3); xstar(c, 0, -62, 2.0, n, 1, .30 * a * (.35 + xg), thin=.5) if a > .02 else None; c.drawPath(p, P('#000000', .7 * a, blur=26)); c.drawPath(p, P('#ff2f5a', .55 * a, w=10, blur=14)); 
    c.save(); c.clipPath(p, skia.ClipOp.kIntersect, True); c.drawRect(skia.Rect.MakeLTRB(-900, -190, 900, 60), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, -150), (0, 30)], [col('#fffaf0', a), col('#ffe6b8', a), col('#e9a640', a)], [0, .5, 1]))); x = lerp(-1100, 1300, cl((t - .5) / 1.6)); c.drawPath(path([(x, -200), (x + 90, -200), (x - 30, 80), (x - 120, 80)]), P('#ffffff', .8 * a, blur=16)); 
    for j in range(26): x0 = -780 + 1560 * h1(j, 8); y0 = -150 + 160 * h1(j, 9); c.drawPath(path([(x0, y0), (x0 + 24 * (h1(j, 1) - .5), y0 + 20), (x0 + 44 * (h1(j, 2) - .5), y0 + 44)], False), P('#7a2a18', .6 * a, w=2.2))
    c.restore(); c.drawPath(p, P('#2a0a08', a, w=2.2)); a2 = sm(.75, 1.3, t) * (1 - sm(3.55, 4., t)); q = tpath('Part 1', font('Cinzel.ttf', 44, 500), 12); c.translate(0, 108); c.drawPath(q, P('#000000', .6 * a2, blur=10)); c.drawPath(q, P('#fff1dc', a2)); c.restore()
    embers(c, t, 90, 33, up=120, drift=70, size=(1.5, 6)); c.restore(); white(c, (1 - sm(0, .3, t)) * .9, '#fff0f4'); white(c, sm(3.6, 4., t), '#000000'); return dict(bloom=.5, vig=1.)
DUR = [('s01', 5.), ('s02', 6.), ('s03', 6.), ('s04', 3.5), ('s05', 3.), ('s06', 2.1), ('s07', 1.7), ('s08', 1.), ('s09', 26 / 30), ('s10', 3.), ('s11', 4.)]
