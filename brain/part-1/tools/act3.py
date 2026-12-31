from act2 import *
GOLD, CY = '#ffcf4a', '#2ee6ff'
# ---------- 19. "He always stood in your shadow." ----------
def s19(c, t, n):
    u = t / 2.5; t2 = two(t); i = PING(int(t2 * 15 + .01), 18); s = lerp(.98, 1.05, u); redsky(c, t, 1280, 520, 1.2, 'cloud-sky', .5, par=1); glow(c, 960, 420, 1300, '#ff2f5a', .30); rays(c, t, 960, 380, 12, 1700, '#ff8fa0', .10, 4); fogs(c, fog(5, 6, 4), -t * 30, 520, 1.3, '#4a1020', .85)
    m = M(960, 580 + 6 * math.sin(t * 1.6), s, 0, 1300, 660); q = shot(lambda d: headshot(d, 't/d1_%02d.png', i, m, (3 if talking('d3a', t - .5) else 0), (700, 215, 830, 300))); lit(c, q, tint='#d8cdf0', shade=(300, 1100, '#0a0418', .6), rims=[('#ffb0c0', 9, 7, 4, .6)]); fogs(c, fog(8, 5, 3), -t * 70, 860, 1.5, '#1e0814', .95); embers(c, t, 40, 75, k=('#8fefff', '#ff6a7a', '#ffb27a'), up=80, a=.9); return dict(bloom=.5, vig=1.)
# ---------- 20. "Now, you will stand in mine." ----------
def s20(c, t, n):
    E = (talking('d3b', 0), TALK['d3b'])[1]; j = int(two(t - .3) * 15 + 100.01) - 100; o = E[j] if 0 <= j < len(E) else 0; p = E[j - 1] if 0 < j < len(E) else 0; k = 3 if o and p else (6 if o or p else 21); s = lerp(1.0, 1.13, t / 1.75); dimg(c, tim('t/li_%02d.jpg' % k), M(960, 540, s, 0, 1290, 640)); vgrad(c, [(0, '#05020c', .55), (.45, '#05020c', 0), (1, '#05020c', .5)]); hgrad(c, [(0, '#0a0410', .95), (.2, '#0a0410', 0), (.8, '#0a0410', 0), (1, '#0a0410', .95)]); glow(c, 960, -260, 1100, CY, .30 + .1 * n1(two(t) * 9)); embers(c, t, 20, 85, k=('#8fefff', CY), up=60, a=.7); return dict(bloom=.4, vig=1.)
# ---------- 21. the shadow falls over Gold ----------
def s21(c, t, n):
    u = t / 2.0; t2 = two(t); s = lerp(1.02, 1.10, u); redsky(c, t, 1240, 560, s, 'open-plain', .35); gnd(c, 'open-plain_gnd_red.png', 1240, 575, s); fogs(c, fog(5, 6, 4), -t * 30, 380, 1.2, '#c06478', .5); g = eo(t / 1.25, 2.4)
    S = spr('d_front.png', 700, 20); c.save(); c.translate(-250, 1180); sh = skia.Matrix(); sh.setAll(1.35, -1.18 * g, 0, .12, -1.02 * g, 0, 0, -.00025, 1); q = surf(1100, 1900); S.draw(q.getCanvas(), M(560, 1890, .86, 0, 560, 2090), m_dfront(t2, 1.4)); im = q.makeImageSnapshot(); 
    # the shadow of D21 lies on the ground: his outline, laid flat and pulled long towards Gold
    c.restore(); c.save(); mt = skia.Matrix(); mt.setPolyToPoly([skia.Point(0, 1900), skia.Point(1100, 1900), skia.Point(1100, 0), skia.Point(0, 0)], [skia.Point(-420, 1190), skia.Point(330, 1290), skia.Point(lerp(200, 1560, g), lerp(1200, 640, g)), skia.Point(lerp(-300, 1030, g), lerp(1150, 610, g))]); c.concat(mt); c.drawImage(im, 0, 0, LIN, skia.Paint(ColorFilter=skia.ColorFilters.Blend(col('#0b0312'), BM.kSrcIn), Alphaf=.86, ImageFilter=skia.ImageFilters.Blur(5, 5))); c.restore()
    G = spr('g_crouch.png', 900, 28); k = .285 * s; x, y = 1300, 812; cov = sm(.55, 1.15, t); bk = 6 * sm(.9, 1.3, t); shadow(c, x + 6, y + 2, 120, .16, .7)
    def D(sp, Q): Q = wave(Q, (160, 1010), (40, 1290), 10, t2, .8, 2., 200); Q = rot(sp, Q, [(360, -40), (860, -40), (900, 560), (880, 900), (640, 930), (520, 640), (330, 700)], (560, 760), -9 + 5 * cov, 70); return breathe(Q, 560, 1000, 9 * math.sin(t2 * 4.2))
    q = shot(lambda d: G.draw(d, M(x + bk * .4, y, k, 0, 440, 1500), D)); edge(c, q, INKG, 1); lit(c, q, tint=mixc('#e6b8b0', '#4a2f5e', cov), shade=(500, 830, '#1a0618', .55), rims=[('#ffe3e0', 4, 4, 1, .9 * (1 - cov)), (CY, -3, 0, 1, .8 * cov)]); vgrad(c, [(0, '#0a0210', .35 * cov), (1, '#0a0210', .5 * cov)]); ash(c, t + 21, 8, 30); embers(c, t, 30, 95, a=.8); return dict(bloom=.4, vig=1.)
# ---------- 22. "I'm not going to fight you." ----------
def s22(c, t, n):
    u = t / 2.6; t2 = two(t); s = lerp(.98, 1.08, eo(u, 2)); X = -30 * u; redsky(c, t, 1100, 540, 1.25, 'mountain-slope', .55, par=1); glow(c, 1500, 260, 900, '#ff3a60', .22); fogs(c, fog(5, 6, 4), -t * 34, 520, 1.3, '#6a2238', .85); op = talking('g6', t - .55); m = M(900 + X, 575 + 3 * math.sin(t * 2), s, .5 * math.sin(t * 1.1), 1340, 660)
    def f(d): dimg(d, tim('t/e_1558.png'), m); d.save(); d.concat(m); d.drawOval(skia.Rect.MakeXYWH(1312, 612, 72, 54), P('#efbd46', 1, blur=2)); mouth(d, 'small', M(1348, 634, .19 if op else .18, 2, 118, 60), int(op)); d.restore()
    q = shot(f); lit(c, q, tint='#e2bdbb', shade=(420, 1100, '#2a0820', .72), rims=[('#7fe9ff', 9, 3, 3, .65), ('#ffe6e0', -7, 3, 2, .7)]); fogs(c, fog(8, 5, 3), -t * 90, 860, 1.5, '#2a0c1a', .9); ash(c, t + 24, 9, 30); embers(c, t, 34, 105, a=.9); return dict(bloom=.45, vig=1.)
# ---------- 23. "Then you will fall." ----------
def squash(y0, y1, x0, x1, k):   # closes the mouth of a drawing: presses the lower part up
    def D(sp, Q): w = np.clip(np.minimum((Q[:, 0] - x0) / 60, (x1 - Q[:, 0]) / 60), 0, 1); m = (y0 + y1) / 2; d = Q[:, 1] - m; v = np.clip(1 - np.abs(d) / ((y1 - y0) * 1.0), 0, 1); Q[:, 1] -= d * (1 - k) * w * v ** .5; return Q
    return D
def s23(c, t, n):
    u = t / 1.7; t2 = two(t); s = lerp(.96, 1.10, ei(u, 1.5)); dx, dy, r = shake(t, 3 + 6 * u, 9, 14); R = rng(n // 2, 23); redsky(c, t, 1280, 500, 1.3, 'cloud-sky', .75, par=1); glow(c, 960, 1100, 1300, CY, .16 + .2 * u); fogs(c, fog(5, 6, 4), -t * 40, 500, 1.3, '#3a0c1e', .9); m = M(960 + dx, 520 + dy, s, r, 1360, 560); S = spr('t/g_1646.png', None, 44); q = shot(lambda d: S.draw(d, m, squash(480, 640, 1160, 1520, 1. if talking('d4', t - .35) else .52))); lit(c, q, tint='#e0d4f4', shade=(400, 1150, '#0a0418', .55), rims=[('#ffb0c0', 9, 3, 4, .5)]); 
    for ex in (1064, 1600): glow(c, *(lambda p: (p.x(), p.y()))(m.mapXY(ex, 275)), 330, CY, .35 + .35 * u)
    embers(c, t, 50, 115, k=('#8fefff', CY), up=170, a=.9); return dict(bloom=.7, vig=1.)
# ---------- 24. the lightning fist ----------
def panel(c, n, x, y, s, r=0, ox=620, oy=360): dimg(c, img('raw/' + n), M(x, y, s, r, ox, oy))
def s24(c, t, n):
    u = t / 1.2; R = rng(n // 2, 24); dx, dy, r = shake(t, 9 + 8 * u, 10, 20); s = lerp(1.62, 2.30, eo(u, 2)); X, Y = max(992 / s, lerp(610, 400, eo(u, 2))), max(578 / s, lerp(362, 220, eo(u, 2))); m = M(960 + dx, 540 + dy, s, r, X, Y); dimg(c, img('raw/d_lfist.png'), m); p = lambda x, y: (lambda q: (q.x(), q.y()))(m.mapXY(x, y)); fx, fy = p(275, 190); glow(c, fx, fy, 900, CY, .30 + .25 * n1(t * 22) + .3 * math.exp(-t * 5))
    for j in range(4): a = R.random() * 6.28; L = 300 + 900 * R.random(); bolt(c, (fx + 170 * math.cos(a), fy + 170 * math.sin(a)), (fx + L * math.cos(a), fy + L * math.sin(a)), R, 6 + 8 * R.random(), .2, br=2)
    blades(c, R, fx, fy, 500, 2300, 40, k='#c8f6ff', a=.16, mode=BM.kPlus); embers(c, t, 60, 125, k=('#8fefff', CY, '#ff8a5a'), up=260, drift=160, size=(2, 7), a=1.); white(c, 1 - sm(0, .1, t), '#dffaff'); white(c, ei((t - 1.0) / .2, 2), '#dffaff'); return dict(bloom=.75, vig=.9)
# ---------- 25. he dives and breaks the ground ----------
def cracks(c, R, x, y, g, n=11, L=900, w=16, sq=.30, k=CY, a=1.):
    for i in range(n):
        an = i / n * 6.2832 + .3 * h1(i, 3); Q = [(x, y)]; l = 0; q = an; LL = L * (.6 + .6 * h1(i, 5)) * g
        while l < LL: d = 40 + 50 * h1(i, len(Q), 1); q = an + (h1(i, len(Q), 2) - .5) * 1.5; Q.append((Q[-1][0] + math.cos(q) * d, Q[-1][1] + math.sin(q) * d * sq)); l += d
        if len(Q) < 3: continue
        for ww, kk, al, bl in ((w * 2.4, k, .7 * a, 16), (w * 1.1, '#10020c', .9, 0), (w * .6, k, a, 0), (w * .25, '#f4feff', a, 0)): c.drawPath(ribbon(Q, lambda u: ww * (1 - u) ** .7 + .6), P(kk, al, blur=bl, mode=BM.kPlus if bl else None))
def s25(c, t, n):
    T0 = .75; f = n - round(T0 * 30)
    if 0 <= f < 6:
        R = rng(f // 2, 25); inv = f // 2 != 1
        def g(ink, pap): blades(c, R, 760, 640, 400, 2300, 170, (.002, .02), ink, sq=.8); fig(c, 'd_side.png', M(760, 600, .42, 26, 560, 1100), ink); c.drawPath(burst(R, 700, 930, 40, 460, 16, .35, .4), P(ink))
        bw(c, g, inv); return dict(bloom=0, vig=0)
    a = max(0, t - T0 - .2); u = t / 2.2; dx, dy, _ = shake(t, 34 * math.exp(-a * 2.4) if t > T0 else 2, 12, 18); s = 1.04 + .05 * u; c.save(); c.translate(dx, dy); redsky(c, t, 1240, 560, s, 'open-plain', .4); gnd(c, 'open-plain_gnd_red.png', 1240, 575, s); R = rng(n // 2, 26); x, y = 700, 835; t2 = two(t); S = spr('d_side.png', 900, 26); G = gx(900)
    if t < T0:
        q = ei(t / T0, 1.6); px, py = lerp(1240, x, q), lerp(-420, y - 210, q); im = shot(lambda d: S.draw(d, M(px, py, .33, 34, 560, 1100), m_dside(t2, 2))); 
        for j in range(5): sil(c, shot(lambda d: S.draw(d, M(px + 46 * j, py - 78 * j, .33, 34, 560, 1100))), CY, .16 * (1 - j / 6), 6)
        lit(c, im, tint='#e6dcf6', rims=[(CY, -6, 6, 3, .9)]); bolt(c, (px, py), (px + 300, py - 700), R, 9, .1)
    else:
        cracks(c, R, x, y, eo(a / .9, 2), 13, 1100, 20 * math.exp(-a * .3), a=.8 + .2 * n1(t * 20)); glow(c, x, y, 900 * math.exp(-a * 1.6) + 240, '#8fefff', .85 * math.exp(-a * 1.0)); ring(c, R, x, y, 1900 * eo(a / 1.2, 2), 130 * math.exp(-a * 1.7) + 4, .22, '#e6fbff', .9 * math.exp(-a * 1.4))
        for j in range(4): aa = 3.3 + 2.7 * R.random(); bolt(c, (x, y - 30), (x + math.cos(aa) * 900, y + math.sin(aa) * 760), R, 10 * math.exp(-a * .8), .18)
        im = shot(lambda d: S.draw(d, M(x, y + 20, .30, 10, 560, 1990), m_dside(t2, 1.6))); edge(c, im, INKD, 1); lit(c, im, tint='#e6dcf6', shade=(500, 860, '#0a0418', .4), rims=[(CY, 0, 6, 2, .9)]); hx, hy = x + 95, y - 470; xstar(c, x + 82, y - 430, .17, n, 1, 1)
        for j in range(30): b = 3.3 + 2.7 * h1(j, 25); v = 700 + 1100 * h1(j, 26); rock(c, x + math.cos(b) * v * a, y + math.sin(b) * v * a + 900 * a * a, 12 + 44 * h1(j, 27) ** 2, 400 * a * (h1(j, 28) - .5), j + 80, lw=2)
        for j in sorted(range(11), key=lambda j: math.sin(j / 11 * 6.28 + .3)): b = j / 11 * 6.28 + .3; rr = (150 + 330 * eo(a / .7, 2)) * (.7 + .5 * h1(j, 6)); puff(c, rng(j, 91), x + math.cos(b) * rr * 1.25, y + 16 + math.sin(b) * rr * .24, 50 + 95 * h1(j, 2), two(a + .05 * h1(j, 3)) * 1.05, '#f0cfd8', '#9c6478', life=.8 + .3 * h1(j, 7), up=.55)
    fl = sm(T0 + .1, T0 + .5, t); gx_, gy = 1430 + 90 * fl, 850 - 60 * math.sin(math.pi * cl((t - T0 - .1) / .5)); sha = 100; shadow(c, gx_, 856, 120, .15, .6); im = shot(lambda d: G.draw(d, M(gx_, gy, .30, 14 * math.sin(math.pi * cl((t - T0 - .1) / .6)), 500, 1860, sx=-.30, sy=.30), lambda sp, Q: wave(Q, (560, 1250), (1380, 1330), 40, t2, 1.1, 5, 260))); edge(c, im, INKG, 1); lit(c, im, tint='#e6b8b0', shade=(500, 860, '#1a0618', .5), rims=[(CY, 5, 0, 2, .9 * (t > T0))]); embers(c, t, 60, 135, k=('#8fefff', CY, '#ff8a5a'), up=200, a=1.); c.restore(); white(c, math.exp(-a * 9) * (t > T0 + .19), '#dffaff'); return dict(bloom=.65, vig=1.)
# ---------- 26. the ground flies up, he runs ----------
def runner(c, x, y, k, ph, t2, tint, rims, lean=0, blur=0):
    B, Nr, Fr = spr('gs_body.png', 1000, 26), spr('gs_near.png', 1000, 30), spr('gs_far.png', 1000, 30); sn = math.sin; kn = lambda p: max(0, sn(p)); m = M(x, y - abs(sn(ph)) * 26 * k * 2, k, lean, 450, 1060)
    def leg(sp_hip, knee, th, sh, thigh, shank):
        def D(s, Q): Q = rot(s, Q, shank, knee, sh, 16); return rot(s, Q, [(-60, 900), (1400, 900), (1400, 1900), (-60, 1900)], sp_hip, th, 0)
        return D
    near = leg((478, 1050), (480, 1430), 26 + 46 * sn(ph), 38 - 78 * kn(ph + 2.0), None, [(380, 1430), (900, 1330), (900, 1800), (380, 1800)]); far = leg((440, 1060), (215, 1330), -22 - 46 * sn(ph), -8 - 78 * kn(ph + 2.0 + math.pi), None, [(-60, 1330), (330, 1330), (330, 1800), (-60, 1800)])
    def body(s, Q): Q = wave(Q, (560, 1010), (1240, 1640), 70, t2, 1.2, 7, 420); Q = rot(s, Q, [(-60, 900), (330, 860), (430, 960), (300, 1130), (-60, 1240)], (350, 930), 34 * sn(ph + math.pi), 26); return wave(Q, (330, 330), (430, 60), 20, t2, .6, 6, 200)
    im = shot(lambda d: (Fr.draw(d, m, far), B.draw(d, m, body), Nr.draw(d, m, near))); edge(c, im, INKG, 1.4); lit(c, im, tint=tint, rims=rims, shade=(300, 900, '#1a0618', .45)); return im
def slab(c, x, y, w, t, seed, tilt=0):   # broken plate of ground, light on top
    R = rng(seed, 8); c.save(); c.translate(x, y); c.rotate(tilt); top = [(-w, 0), (-w * .55, -w * .05), (-w * .1, -w * .02), (w * .4, -w * .06), (w, 0)]; bot = [(w * .82, w * .16), (w * .5, w * (.32 + .2 * R.random())), (w * .18, w * (.42 + .3 * R.random())), (-w * .12, w * (.34 + .2 * R.random())), (-w * .5, w * (.30 + .1 * R.random())), (-w * .85, w * .13)]; Q = top + bot; p = path(Q); c.drawPath(p, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, 0), (0, w * .6)], [col('#8d5a6b'), col('#2a1020')]))); mid = (w * .05, w * .14); [c.drawPath(path([a, b, mid]), P('#1a0814', .16 + .22 * h1(i, seed))) for i, (a, b) in enumerate(zip(bot, bot[1:]))]
    c.drawPath(path(top + [(w * .8, w * .05), (w * .3, w * .035), (-w * .2, w * .06), (-w * .8, w * .05)]), P('#f3cdd6')); c.drawPath(p, P('#14060e', 1, w=3)); [c.drawPath(curve([(R.random() * w * 1.4 - w * .7, w * .08), (R.random() * w - w * .5, w * .2), (R.random() * w * .8 - w * .4, w * .3)]), P(CY, .55, w=2.5)) for _ in range(2)]; c.restore()
def s26(c, t, n):
    u = t / 2.6; t2 = two(t, 1); R = rng(n // 2, 27); dx, dy, r = shake(t, 9, 13, 16); c.save(); c.translate(dx, dy); c.rotate(-3 + r); sp = 900; lay(c, bgi('cloud-sky_sky_red.jpg'), 1500 - 160 * t, 700, 1.25); vgrad(c, [(0, '#12020a', .5), (.7, '#1a0410', .45), (1, '#0c0208', .95)]); fogs(c, fog(5, 6, 4), t * 260, 520, 1.3, '#7a2a40', .8)
    for j in range(7): x = (h1(j, 41) * 2800 + t * sp * .35) % 2800 - 400; slab(c, x, 260 + 420 * h1(j, 42) - 30 * t, 60 + 70 * h1(j, 43), t, j + 5, 14 * math.sin(t + j))
    ph = t * 15.5; gx = 1010 - 60 * math.sin(t * 1.2); jump = math.sin(math.pi * cl((t - 1.35) / .85)); gy = 668 - 200 * jump
    # plates he runs over: they come from the left and fall away behind him
    for j in range(-1, 9):
        x = 180 - j * 560 + t * sp + 60 * h1(j, 44); pas = cl((x - gx - 60) / 700); y = 905 + 34 * h1(j, 45) + 620 * pas ** 2 - 14 * math.sin(t * 2 + j)
        if -700 < x < 2500: slab(c, x, y, 330 + 40 * h1(j, 46), t, j + 30, 4 * (h1(j, 47) - .5) + 26 * pas)
    for j in range(6):   # the lightning strikes behind him
        q = t - .15 - j * .42
        if 0 <= q < .22: x = gx + 330 + 60 * h1(j, 48); bolt(c, (x + 260, -60), (x, 930), R, 20 * (1 - q * 2.5), .12, br=5, glow=1.3); glow(c, x, 930, 560, '#9ff3ff', .9 * (1 - q * 4)); white(c, .22 * (1 - q * 4.5), '#c8f6ff')
        if 0 <= q < .9: [rock(c, gx + 330 + q * sp * .8 + math.cos(3.6 + 2.2 * h1(j, i)) * 800 * q, 920 + math.sin(3.6 + 2.2 * h1(j, i)) * 1000 * q + 1300 * q * q, 10 + 34 * h1(j, i, 2) ** 2, 500 * q, i + j * 9, lw=2) for i in range(9)]
    runner(c, gx, gy, .36, ph if jump < .05 else 1.2 + .5 * jump, t2, '#ecc4b8', [('#8fefff', -7, -1, 3, .9), ('#ffe6e0', 5, 5, 2, .7)], -10 - 8 * jump)
    streaks(c, R, 26, '#ffe3ea', .30, (2, 9), (300, 1100), 0); streaks(c, R, 10, '#8fefff', .35, (2, 8), (300, 900), 0); fogs(c, fog(8, 5, 3), t * 1500, 820, 1.5, '#5a2036', .85); embers(c, t, 50, 145, k=('#8fefff', CY, '#ff8a5a'), up=60, drift=900, size=(2, 6), a=1.); c.restore(); return dict(bloom=.6, vig=1.)
