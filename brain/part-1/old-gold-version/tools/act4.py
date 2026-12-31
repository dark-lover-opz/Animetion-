from act3 import *
# ---------- 27. he jumps through the explosion ----------
def s27(c, t, n):
    u = t / 1.4; t2 = two(t, 1); R = rng(n // 2, 28); dx, dy, r = shake(t, 12, 14, 18); c.save(); c.translate(dx, dy); lay(c, bgi('cloud-sky_sky_red.jpg'), 1280, 640, 1.3 + .1 * u); vgrad(c, [(0, '#12020a', .6), (1, '#1a0410', .6)]); x, y = 900, 640; e = eo(t / .8, 2); glow(c, x, y, 500 + 900 * e, CY, .85 * (1 - u * .6)); c.drawPath(burst(R, x, y, 200 + 330 * e, 620 + 900 * e, 26, .85, .5), P('#dffaff', .92 * (1 - u))); blades(c, R, x, y, 380, 2300, 110, (.003, .022), '#ffffff', .75, mode=None); blades(c, R, x, y, 420, 2300, 60, (.004, .03), CY, .5)
    for j in range(22): b = h1(j, 51) * 6.28; v = (.15 + .85 * h1(j, 52)) * 1500; q = t + .12; rock(c, x + math.cos(b) * v * q, y + math.sin(b) * v * q * .8, (20 + 90 * h1(j, 53) ** 2) * (.5 + q), 300 * q * (h1(j, 54) - .5), j + 160, lw=2.5)
    G = gx(1500); k = lerp(.22, .92, ei(u, 1.7)); gx_, gy = lerp(900, 1010, u), lerp(700, 640, u) - 130 * math.sin(math.pi * u)
    def D(s, Q): Q = wave(Q, (560, 1250), (1380, 1330), 60, t2, 1.1, 8, 260); return rot(s, Q, [(780, 540), (1440, 540), (1440, 1160), (860, 1100)], (800, 640), -26, 50)
    im = shot(lambda d: (d.translate(dx, dy), G.draw(d, M(gx_, gy, k, -14 + 10 * u, 640, 1000), D, 72 + 6 * math.sin(t2 * 9), -10))); c.translate(-dx, -dy)
    edge(c, im, INKG, 3); lit(c, im, tint='#cda5b4', shade=(300, 1150, '#1a0618', .4), rims=[('#bff6ff', 12, 0, 3, 1.), ('#bff6ff', -12, 0, 3, 1.)]); c.translate(dx, dy); streaks(c, R, 16, '#ffffff', .5, (3, 14), (300, 900), -60); embers(c, t, 60, 155, k=('#8fefff', CY, '#ffb27a'), up=300, size=(2, 8), a=1.); c.restore(); white(c, 1 - sm(0, .15, t), '#dffaff'); return dict(bloom=.55, vig=.9)
# ---------- 28. D21 attacks ----------
def s28(c, t, n):
    u = t / 1.8; R = rng(n // 2, 29); dx, dy, r = shake(t, 12 + 8 * u, 15, 20); e = ei(u, 2.2); s = lerp(1.60, 2.55, e); X, Y = max(972 / s, lerp(620, 830, e)), max(552 / s, lerp(470, 610, e)); X = min(X, 1240 - 972 / s); Y = min(Y, 988 - 552 / s); im = img('raw/d_attack.png'); m = M(960 + dx, 540 + dy, s, r * .7, X, Y); dimg(c, im, m)
    fx, fy = (lambda q: (q.x(), q.y()))(m.mapXY(930, 680))
    for j in range(1, 5): dimg(c, im, M(fx, fy, s * (1 + .035 * j), r * .7, 930, 680), .26 * (1 - j / 6))
    xx, xy = (lambda q: (q.x(), q.y()))(m.mapXY(575, 575)); glow(c, xx, xy, 520 * s / 1.6, CY, .45 + .2 * n1(t * 20)); xstar(c, xx, xy, .34 * s, n, 1, .95, rot_=4)
    blades(c, R, fx, fy, 560, 2300, 60, k='#bff4ff', a=.28 + .3 * u, mode=BM.kPlus); streaks(c, R, 14, '#dffaff', .5, (3, 18), (400, 1300), 28, BM.kPlus)
    for j in range(2): a = R.random() * 6.28; bolt(c, (fx + 260 * math.cos(a), fy + 220 * math.sin(a)), (fx + 1200 * math.cos(a), fy + 900 * math.sin(a)), R, 10, .17)
    embers(c, t, 50, 165, k=('#8fefff', CY, '#ff8a5a'), up=300, drift=300, size=(2, 8), a=1.); white(c, .55 * (1 - sm(0, .1, t)), '#dffaff'); return dict(bloom=.6, vig=1.)
# ---------- 29. his eye: the power wakes up ----------
def s29(c, t, n):
    T = .75; R = rng(n // 2, 30); s = 1.62 + .05 * t; dx, dy, r = shake(t, 2 + 14 * math.exp(-max(0, t - T) * 4) * (t > T), 16, 18)
    if t < T:
        S = spr('raw/g_eye.png', None, 40); nar = 10 * sm(.1, .5, t); m = M(960 + dx, 540 + dy, s, 0, 600, 350); S.draw(c, m, lambda sp, Q: Q + np.stack([0 * Q[:, 0], np.where(Q[:, 1] < 350, 1, -1) * nar * np.exp(-((Q[:, 1] - 350) / 260) ** 2)], 1)); rect(c, '#e8c8c4', 1, BM.kModulate); vgrad(c, [(0, '#2a0618', .5), (.5, '#2a0618', .1), (1, '#2a0618', .6)]); k = .5 + .5 * n1(two(t) * 10); glow(c, 1900, 200, 1200, CY, .28 + .16 * k); f = sm(.55, T, t); glow(c, 1130, 560, 700 * f, GOLD, .8 * f)
    else:
        q = t - T; S = spr('raw/g_peye.png', None, 44); m = M(960 + dx, 540 + dy, s + .06 * math.exp(-q * 4), 0, 606, 350); t2 = two(t)
        def D(sp, Q): d = Q - np.array([580., 320.]); w = np.clip(1 - np.abs(d[:, 1]) / 330, 0, 1) * (np.abs(d[:, 0]) > 70) * np.clip(1 - np.abs(d[:, 0]) / 600, 0, 1); Q[:, 1] += 5 * w * np.sin(t2 * 17 + d[:, 0] * .03); return Q
        S.draw(c, m, D); vgrad(c, [(0, '#3a1004', .35), (.5, '#3a1004', 0), (1, '#3a1004', .45)]); px, py = (lambda z: (z.x(), z.y()))(m.mapXY(580, 320)); p = .75 + .25 * n1(t * 13); glow(c, px, py, 760, '#ffd24a', .42 * p); rays(c, t * 3, px, py, 18, 1500, '#ffe9a0', .22, 31, w=.04)
        for j in range(3): a = R.random() * 6.28; bolt(c, (px + 150 * math.cos(a), py + 170 * math.sin(a)), (px + 900 * math.cos(a), py + 620 * math.sin(a)), R, 7, .2, k='#ffc83a', core='#fffbe0', br=2)
        embers(c, t, 60, 175, k=('#ffe07a', '#fff6cc', '#ffb43a'), up=260, size=(2, 8), a=1.); white(c, math.exp(-q * 7), '#fff6d8')
    return dict(bloom=.5, vig=1.)
# ---------- 30. an open hand, not a fist ----------
def s30(c, t, n):
    u = t / 1.5; t2 = two(t); R = rng(n // 2, 32); dx, dy, r = shake(t, 4 + 5 * u, 17, 16); c.save(); c.translate(dx, dy); lay(c, bgi('cloud-sky_sky_red.jpg', .5, 5), 1400, 620, 1.4); vgrad(c, [(0, '#1a0408', .7), (1, '#1a0408', .7)]); e = eo(t / .7, 2.4); hx, hy = 960, lerp(1300, 545, e); g = sm(.35, .9, t); glow(c, hx, hy - 90, 1300 * g, '#ffb52e', .75 * g); glow(c, hx, hy - 90, 520 * g, '#fff0b0', .8 * g); rays(c, t * 2.5, hx, hy - 90, 20, 1700, '#ffe08a', .26 * g, 33, w=.05); blades(c, R, hx, hy - 90, 420, 2200, 50, k='#fff2c0', a=.35 * g, mode=BM.kPlus)
    S = spr('g_hand2.png', None, 32); k = 1.72
    def D(s, Q): sp = .5 + .5 * math.sin(t2 * 5); Q = rot(s, Q, [(330, 420), (560, 380), (560, 860), (330, 860)], (520, 440), 7 * g + 2 * sp, 40); return rot(s, Q, [(760, 430), (1060, 380), (1060, 860), (720, 860)], (860, 380), -6 * g - 2 * sp, 40)
    im = shot(lambda d: (d.translate(dx, dy), S.draw(d, M(hx, hy, k, 180 - 6 + 4 * u, 640, 330, sx=-k, sy=k), D))); c.translate(-dx, -dy); edge(c, im, INKG, 3); lit(c, im, tint='#f6d2a8', rims=[('#fffbe0', -12, 10, 4, 1.), ('#fffbe0', 12, 10, 4, 1.)], shade=(500, 1200, '#5a2408', .55)); c.translate(dx, dy)
    for j in range(5): a0 = j * 1.256 + t2 * 4; Q = [(hx + math.cos(a0 + q * .22) * (390 + 50 * math.sin(q)) * g, hy - 60 + math.sin(a0 + q * .22) * 210 * g - q * 9) for q in range(9)]; c.drawPath(ribbon(Q, lambda v: 26 * math.sin(math.pi * v) + 1), P('#fff3c4', .85 * g)); c.drawPath(ribbon(Q, lambda v: 60 * math.sin(math.pi * v) + 1), P('#ffc13a', .4 * g, blur=12, mode=BM.kPlus))
    embers(c, t, 70, 185, k=('#ffe07a', '#fff6cc', '#ffb43a'), up=320, size=(2, 9), a=1.); c.restore(); return dict(bloom=.5, vig=1.)
# ---------- 31. gold against cyan ----------
def s31(c, t, n):
    f = n; cx, cy = 960, 540; G, S = gx(1200), spr('d_turn.png', 1200, 30); t2 = two(t, 1); push = 26 * math.sin(t * 2.2) - 30 * sm(1.2, 2.6, t); cx += push
    def mg(z=1): return M(cx - 40, cy, .46 * z, 0, 1330, 925)
    def md(z=1): return M(cx + 46, cy + 10, .43 * z, 0, 60, 1130)
    def Dg(s, Q): Q = wave(Q, (560, 1250), (1380, 1330), 70, t2, 1.1, 9, 260); return Q + np.random.default_rng(f // 2).normal(0, 1.0, 2)
    def Dd(s, Q): Q = wave(Q, (640, 1240), (1150, 1100), 80, t2, 1.2, 9, 520); return wave(Q, (470, 470), (560, 60), 50, t2, 1.0, 9, 330, 1.2)
    if f < 8:
        R = rng(f // 2, 34); inv = f // 2 % 2 == 0
        def g(ink, pap): blades(c, R, cx, cy, 240, 2300, 190, (.002, .02), ink); [sil(c, shot(lambda d, q=q: q[0].draw(d, q[1](1), q[2])), ink) for q in ((G, mg, Dg), (S, md, Dd))]; c.drawPath(burst(R, cx, cy, 60, 330, 14, 1, .5), P(pap)); c.drawPath(burst(R, cx, cy, 20, 150, 10, 1, .5), P(ink))
        bw(c, g, inv); return dict(bloom=0, vig=0)
    a = t - 8 / 30; R = rng(n // 2, 35); dx, dy, r = shake(t, 11 + 10 * math.exp(-a * 2) + 10 * sm(1.9, 2.8, t), 18, 20); c.save(); z = lerp(1.02, 1.14, a / 2.6); c.translate(960 + dx, 540 + dy); c.rotate(r * .6); c.scale(z, z); c.translate(-960, -540); lay(c, bgi('storm-hill_sky_red.jpg'), 1280, 600, 1.05); gnd(c, 'storm-hill_gnd_red.png', 1280, 610, 1.02); vgrad(c, [(0, '#0a0208', .55), (1, '#0a0208', .5)])
    # each side has its own light
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-400, -300, cx, H + 300)); glow(c, cx, cy, 1300, '#ffab24', .75); streaks(c, R, 46, '#ffd872', .55, (3, 26), (300, 1300), 0, BM.kPlus); c.restore(); c.save(); c.clipRect(skia.Rect.MakeLTRB(cx, -300, W + 400, H + 300)); glow(c, cx, cy, 1300, '#1fb8ff', .75); streaks(c, R, 46, '#6be6ff', .55, (3, 26), (300, 1300), 0, BM.kPlus); c.restore()
    for j in range(18): b = 3.3 + 2.7 * h1(j, 61); q = (a * .75 + h1(j, 62)) % 1.; v = 620 + 700 * h1(j, 63); rock(c, cx + math.cos(b) * v * q, 930 + math.sin(b) * v * q * 1.2, (10 + 40 * h1(j, 64) ** 2), 400 * q, j + 200, lw=2, kt='#ffd9a0' if math.cos(b) < 0 else '#a8ecff')
    for sx in (-1, 1): 
        for j in range(4): q = (a * 1.6 + j * .25) % 1.; puff(c, rng(j, 95 + sx, int(a * 1.6 + j * .25)), cx + sx * (330 + 520 * q), 965, 90 + 60 * h1(j, 5), q, '#ffe2b4' if sx < 0 else '#c8f0ff', '#a8703a' if sx < 0 else '#4a7aa8', life=1., up=.5)
    ig = shot(lambda d: (d.concat(c.getTotalMatrix()), G.draw(d, mg(), Dg))); iD = shot(lambda d: (d.concat(c.getTotalMatrix()), S.draw(d, md(), Dd))); c.save(); c.resetMatrix(); sil(c, iD, CY, .55, 16); edge(c, iD, INKD, 2); lit(c, iD, tint='#d8d0f0', rims=[('#e6fbff', -13, 0, 3, 1.)]); sil(c, ig, GOLD, .55, 16); edge(c, ig, INKG, 2); lit(c, ig, tint='#f0cfa0', rims=[('#fffbe0', 13, 0, 3, 1.)]); c.restore()
    xh, yh = (lambda p: (p.x(), p.y()))(md().mapXY(150, 470)); xstar(c, xh, yh, .19, n, 1, 1)
    w = 60 + 20 * n1(t * 25); Qs = [(cx + (R.random() - .5) * 70, y) for y in range(-60, 1200, 60)]; c.drawPath(ribbon(Qs, lambda v: w * (.4 + .8 * R.random())), P('#ffffff', .9, blur=6)); c.drawPath(burst(R, cx, cy, 90, 300 + 60 * n1(t * 20), 16, 1, .45), P('#ffffff', .95)); glow(c, cx, cy, 620, '#ffffff', .85)
    for j in range(5): b = R.random() * 6.28; left = math.cos(b) < 0; bolt(c, (cx, cy), (cx + math.cos(b) * 1000, cy + math.sin(b) * 640), R, 13, .17, k='#ffc83a' if left else CY, core='#fffbe0' if left else '#f4feff')
    q = (a * 1.5) % 1.; ring(c, R, cx, cy, 260 + 1500 * q, 60 * (1 - q), .8, '#ffffff', .5 * (1 - q)); embers(c, t, 70, 195, k=('#ffe07a', '#8fefff', '#fff6cc'), up=240, size=(2, 8), a=1.); c.restore(); white(c, math.exp(-a * 8)); return dict(bloom=.5, vig=1.)
# ---------- 32. "I made you a promise!" ----------
def s32(c, t, n):
    u = t / 1.9; R = rng(n // 2, 36); op = 1. if talking('g7', t - .15) else (.45 if .1 < t < 1.42 else .2); dx, dy, r = shake(t, 9, 19, 20); s = lerp(1.50, 1.66, eo(u, 2)); lay(c, bgi('cloud-sky_sky_red.jpg', .5, 8), 1300, 640, 1.4); vgrad(c, [(0, '#2a0a04', .7), (1, '#2a0a04', .7)]); glow(c, -100, 700, 1500, '#ffb02a', .7); streaks(c, R, 60, '#ffdc7a', .5, (4, 34), (500, 1700), -16, BM.kPlus); glow(c, 2020, 420, 1100, CY, .75)
    m = M(660 + dx, 575 + dy, s, r, 450, 440); q = shot(lambda d: face(d, 'g_shout_nm.png', m, 'shout', M(417 * K_, 336 * K_, .42, 8, 360, 365, sx=-.42, sy=.42), op)); sil(c, q, GOLD, .6, 22); edge(c, q, INKG, 3); lit(c, q, tint='#f8dcae', shade=(500, 1200, '#7a2a08', .5), rims=[('#dffbff', -20, 0, 5, 1.), ('#fff6cc', 9, 7, 3, .9)])
    for ex, ey, rx, ry, rr in ((632, 241, 60, 72, -14), (818, 339, 22, 44, 4)):   # his power is awake: white eyes with a thin gold slit
        c.save(); c.concat(m); c.translate(ex, ey); c.rotate(rr); o = skia.Rect.MakeLTRB(-rx, -ry, rx, ry); c.drawOval(o, P('#fffaf0')); c.drawOval(skia.Rect.MakeLTRB(-rx, -ry, rx, ry), P('#d99a2a', .9, w=5)); c.drawOval(skia.Rect.MakeLTRB(-rx * .34 + rx * .15, -ry * .62, rx * .34 + rx * .15, ry * .62), P('#ffc93a')); c.drawOval(skia.Rect.MakeLTRB(-rx * .12 + rx * .15, -ry * .40, rx * .12 + rx * .15, ry * .40), P('#3a1c08'))
        for q_ in range(3): c.drawPath(curve([(-rx * .95, ry * (q_ * .45 - .5)), (-rx * .6, ry * (q_ * .4 - .38 + .1 * n1(t * 14, q_))), (-rx * .3, ry * (q_ * .3 - .30))]), P('#ffb52e', .9, w=4))
        c.restore(); p = (lambda z: (z.x(), z.y()))(m.mapXY(ex, ey)); glow(c, p[0], p[1], 260 if rx > 30 else 150, '#ffe07a', .40)
    for j in range(2): b = R.random() * 2 - 1; bolt(c, (1940, 300 + 500 * R.random()), (1150 + 200 * R.random(), 540 + 400 * b), R, 10, .16)
    embers(c, t, 60, 205, k=('#ffe07a', '#fff6cc', '#8fefff'), up=200, drift=-300, size=(2, 8), a=1.); return dict(bloom=.45, vig=1.)
# ---------- 33. the X breaks ----------
def s33(c, t, n):
    T = .75; u = t / 1.5; t2 = two(t); i = PING(int(t2 * 15 + .01), 14); s = lerp(1.02, 1.10, u); dx, dy, r = shake(t, 7 * (1 - sm(T, T + .3, t)) + 1, 20, 18); R = rng(n // 2, 37); redsky(c, t, 1280, 540, 1.3, 'cloud-sky', .75, par=1); glow(c, -100, 500, 1500, '#ffb02a', .65); m = M(960 + dx, 545 + dy, s, r, 1290, 640); hx, hy = 960 + dx, 545 + dy + (398 * 1.7 - 640) * s; fr = sm(T, T + .12, t)
    q = shot(lambda d: (dimg(d, tim('t/dh_%02d.png' % i), m) if fr < 1 else None, dimg(d, tim('t/fr_00.png'), M(960 + dx, 560 + dy, s, r, 1300, 660), fr) if fr > 0 else None)); lit(c, q, tint=mixc('#e6dcf6', '#fff0ea', fr), shade=(500, 1120, '#0a0418', .5), rims=[('#ffdf9a', 14, 3, 5, .95)])
    if t < T + .05:
        xstar(c, hx + 4, hy, 1.12 * 1.7 * s * (1 + .05 * n1(t * 30)), n, 1, 1 - .25 * max(0, n1(t * 24)))
        g = sm(.12, T, t)
        for j in range(9): b = j * .7 + .3; L = (120 + 330 * h1(j, 71)) * g; Q = [(hx, hy)]; [Q.append((Q[-1][0] + math.cos(b + (h1(j, k_, 7) - .5) * 1.4) * L / 6, Q[-1][1] + math.sin(b + (h1(j, k_, 7) - .5) * 1.4) * L / 6)) for k_ in range(6)]; c.drawPath(ribbon(Q, lambda v: 13 * (1 - v) + 1.5), P('#1a0a3a'))
        glow(c, hx, hy, 700, '#ffd24a', .5 * g)
    a = t - T
    if a > 0:
        for j in range(46): b = h1(j, 72) * 6.28; v = 300 + 1500 * h1(j, 73); x = hx + math.cos(b) * (60 + v * a); y = hy + math.sin(b) * (60 + v * a) + 500 * a * a; k = 8 + 44 * h1(j, 74) ** 2; c.save(); c.translate(x, y); c.rotate(500 * a * (h1(j, 75) - .5) + j * 40); p = path([(-k, -k * .3), (k * .2, -k), (k, k * .2), (-k * .1, k * .7)]); c.drawPath(p, P(CY, .7, blur=8, mode=BM.kPlus)); c.drawPath(p, P('#dffaff')); c.restore()
        white(c, math.exp(-a * 9) * .95, '#f4feff')
    embers(c, t, 40, 215, k=('#ffe07a', '#8fefff'), up=120, a=.9); return dict(bloom=.6, vig=1.)
# ---------- 34. "Run." ----------
def s34(c, t, n):
    u = t / 2.6; t2 = two(t); s = lerp(1.05, 1.20, eo(u, 1.6)); X = sm(1.45, 1.75, t); dx, dy, r = shake(t, .8 + 14 * X, 21, 14); redsky(c, t * .3, 1280, 540, 1.3, 'cloud-sky', .6, par=1); glow(c, 300, 400, 1300, '#ffb86a', .35); m = M(960 + dx, 575 + dy + 4 * math.sin(t * 2), s, r, 1300, 640); 
    def eyes(d):
        d.save(); d.concat(m); b = max(0, 1 - abs(t - .42) / .11); blink(d, [((905, 372, 1212, 482, 6), '#38206f'), ((1428, 398, 1722, 506, 6), '#38206f')], sm(0, 1, b)); yy = 480 + 210 * ei((t - .9) / 1.1, 1.6); tr = sm(.55, .9, t)   # a tear
        if tr > 0: p = curve([(985, yy - 26), (1000, yy + 4), (985, yy + 24), (970, yy + 4)], True); d.drawPath(p, P('#dffaff', .95 * tr)); d.drawPath(p, P(INKD, .8 * tr, w=3)); d.drawPath(path([(985, 484), (985, yy - 20)], False), P('#bfeeff', .45 * tr, w=6))
        d.restore()
    q = shot(lambda d: (dimg(d, tim('t/fr_08.png' if talking('f2', t - .7) else 't/fr_00.png'), m), eyes(d))); lit(c, q, tint='#fff2ee', shade=(420, 1100, '#120626', .5), rims=[('#ffdf9a', 13, 3, 5, .9)]); embers(c, t * .35, 40, 225, k=('#ffe07a', '#8fefff', '#ffffff'), up=60, a=.9)
    if X > 0: hx, hy = (lambda z: (z.x(), z.y()))(m.mapXY(1300, 440)); glow(c, hx, hy, 1400 * X, CY, .8 * X); xstar(c, hx, hy, 1.9 * s * ei(X, 2) + .02, n, 1, X); R = rng(n // 2, 38); [bolt(c, (hx, hy), (hx + math.cos(b) * 1200, hy + math.sin(b) * 800), R, 12, .17) for b in (R.random(3) * 6.28)]
    white(c, ei((t - 1.75) / .45, 2), '#eafcff'); return dict(bloom=.5, vig=1.)
# ---------- 35. the cliff breaks ----------
def s35(c, t, n):
    if n < 10:
        i = n // 2; R = rng(i, 39)
        def g(ink, pap): blades(c, R, 640, 470, 200, 2400, 180, (.002, .024), ink); fig(c, 'g_front.png', M(1180 + 60 * i, 470 - 10 * i, .42, 40 + 14 * i, 640, 950), ink if i != 1 else ink); c.drawPath(burst(R, 600, 480, 80, 420, 14, 1, .5), P(ink))
        bw(c, g, i % 2 == 0); return dict(bloom=0, vig=0)
    a = t - 10 / 30; R = rng(n // 2, 40); dx, dy, r = shake(t, 30 * math.exp(-a * 1.1), 22, 16); s = lerp(.92, .97, a / 2); c.save(); c.translate(dx, dy); X, Y = 1200, 600; lay(c, bgi('high-cliff_sky_red.jpg'), 1250, 630, .93); vgrad(c, [(0, '#12020a', .35), (1, '#12020a', .35)]); p = lambda x, y: (W / 2 + (x - X) * s, H / 2 + (y - Y) * s); ex, ey = p(1180, 320); g = eo(a / .9, 2.4); f = math.exp(-a * 1.5)
    glow(c, ex, ey, 1200 * (.4 + g), CY, .6 * f); rays(c, t, ex, ey, 22, 1800, '#bff4ff', .30 * f, 41, w=.05); gnd(c, 'high-cliff_gnd_red.png', X, Y, s, .5); c.drawCircle(ex, ey, 420 * g, P('#eafcff', .95 * f ** .7, blur=14)); c.drawCircle(ex, ey, 460 * g, P(CY, .9 * f, w=26, blur=8, mode=BM.kPlus)); ring(c, R, ex, ey, 1700 * eo(a / 1.4, 2), 90 * f + 4, .34, '#ffffff', .9 * f)
    for j in range(46): b = 2.9 + 3.5 * h1(j, 81); v = 300 + 900 * h1(j, 82); rock(c, ex + math.cos(b) * v * a * 1.1, ey + math.sin(b) * v * a + 620 * a * a, 8 + 46 * h1(j, 83) ** 2.4, 300 * a * (h1(j, 84) - .5), j + 260, lw=1.8)
    for j in sorted(range(13), key=lambda j: math.sin(j / 13 * 6.28)): b = j / 13 * 6.28; rr = (90 + 330 * eo(a / .8, 2)) * (.6 + .6 * h1(j, 6)); puff(c, rng(j, 97), ex + 40 + math.cos(b) * rr * 1.2, ey + 30 + math.sin(b) * rr * .35, 34 + 74 * h1(j, 9), two(a + .06 * h1(j, 10)) * .95, '#dcb8c8', '#7a4a66', life=.8 + .4 * h1(j, 11), up=.7)
    q = cl(a / 1.7); gx_, gy = ex + 60 - 560 * eo(q, 1.6), ey - 40 - 90 * math.sin(math.pi * min(1, q * 1.5)) + 560 * q * q; im = shot(lambda d: gx(420).draw(d, M(gx_, gy, .075, -200 * q, 640, 950), None, 80)); sil(c, im, '#2a0a10', 1); lit(c, im, tint='#f0c090', rims=[('#dffbff', -2, 1, 0, 1.)]); embers(c, t, 60, 235, k=('#8fefff', CY, '#ffb27a'), up=160, a=1.); c.restore(); white(c, math.exp(-a * 7.) * .95, '#eafcff'); return dict(bloom=.35, vig=1.)
