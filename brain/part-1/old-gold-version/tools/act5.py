from act4 import *
# ---------- 36. he falls ----------
def s36(c, t, n):
    u = t / 2.9; t2 = two(t); v = 620; c.save(); c.translate(960, 540); c.rotate(-5 + 7 * u); c.scale(1.06, 1.06); c.translate(-960, -540); lay(c, bgi('cloud-sky_sky_red.jpg'), 1300, 560 + 60 * u, 1.12); vgrad(c, [(0, '#0c0208', .55), (.5, '#2a0614', .25), (1, '#0c0208', .75)]); fogs(c, fog(3, 6, 4), 60 * t, 300 - 160 * t, 1.3, '#c05a74', .6)
    for j in range(12): z = .3 + .9 * h1(j, 101); y = (h1(j, 102) * 1700 - v * z * t * .8) % 1700 - 260; x = 1920 * h1(j, 103); rock(c, x, y, 10 + 50 * z * h1(j, 104), 60 * t * (h1(j, 105) - .5) * 4 + j * 30, j + 300, lw=2)
    G = gx(1300); k = .50 * lerp(1., .86, u)
    def D(s, Q): Q = wave(Q, (560, 1250), (1380, 1330), 90, t2, 1.2, 5, 260); Q = wave(Q, (520, 330), (430, 60), 34, t2, .8, 7, 240); Q = rot(s, Q, [(780, 540), (1440, 540), (1440, 1160), (860, 1100)], (800, 640), -30 + 5 * math.sin(t2 * 3), 50); return rot(s, Q, [(560, 1080), (1000, 1080), (1000, 1640), (560, 1640)], (620, 1080), 8 + 4 * math.sin(t2 * 2.4), 50)
    x, y = 960 + 30 * math.sin(t * .9), 590 + 26 * math.sin(t * 1.3); q = shot(lambda d: (d.concat(c.getTotalMatrix()), G.draw(d, M(x, y, k, -58 + 8 * u, 660, 950), D, 78 + 10 * math.sin(t2 * 2.7), -14))); c.save(); c.resetMatrix(); edge(c, q, INKG, 2); lit(c, q, tint='#c89a92', shade=(300, 1000, '#1c061a', .55), rims=[('#ffd9dc', 3, 9, 3, .95)]); c.restore()
    for j in range(5): z = 1 + .5 * h1(j, 106); y0 = (h1(j, 107) * 2600 - v * 2.4 * t) % 2600 - 700; fogs(c, fog(8 + j % 2 * 4, 5, 3), 700 * h1(j, 108) + 30 * t, y0 - 300, 1.3 * z, ('#e0a0b0', '#7a3048')[j % 2], .5, sy=.7)
    R = rng(n // 2, 50)
    for j in range(24): xx = 1920 * R.random(); yy = 1200 * R.random() - 100; l = 80 + 300 * R.random(); c.drawPath(ribbon([(xx, yy), (xx, yy + l / 2), (xx, yy + l)], lambda w: 4 * math.sin(math.pi * w) + .4), P('#ffe3ea', .30))
    embers(c, t, 40, 245, up=760, drift=10, a=.8); c.restore(); white(c, 1 - sm(0, .7, t), '#eafcff'); return dict(bloom=.4, vig=1.)
# ---------- 37. his hand reaches for the friend who gets smaller and smaller ----------
def s37(c, t, n):
    u = t / 3.1; t2 = two(t); lay(c, bgi('cloud-sky_sky_red.jpg', .5, 3), 1300, 600, 1.35 - .15 * u); vgrad(c, [(0, '#1a0410', .5), (.5, '#3a0818', .15), (1, '#0c0208', .85)]); far = lerp(1., .30, eo(u, 1.4)); fx, fy = 1040, 300; glow(c, fx, fy - 20, 620 * far + 120, CY, .42)
    # the edge of the cliff, seen from below, D21 on top of it
    c.save(); c.translate(fx, fy); c.scale(far, far); c.drawPath(path([(-90, 128), (-20, 116), (120, 122), (420, 96), (1700, 70), (2600, 700), (900, 900), (300, 560), (90, 330), (-30, 220)]), P('#1c0814')); c.drawPath(path([(-90, 128), (-20, 116), (120, 122), (420, 96), (1700, 70), (1700, 88), (420, 114), (120, 140), (-14, 136)]), P('#ffb9c8', .9)); S = spr('d_front.png', 700, 20); q = S; S.draw(c, M(20, 122, .125, 0, 560, 2080), m_dfront(t2, 1.6), cf=skia.ColorFilters.Blend(col('#1a1030', .35), BM.kSrcATop)); xstar(c, 20 - 30, 122 - 197, .16, n, 1, 1); c.restore()
    for j in range(3): fogs(c, fog((5, 3, 9)[j], 6, 4), -60 * t * (j + 1) + 400 * j, 60 + 180 * j - 190 * t * (1 + j * .5) + 240, 1.3 + .3 * j, ('#c86a80', '#e4a3b2', '#8a3a52')[j], .55)
    S = spr('g_hand2.png', None, 32); k = lerp(1.02, 1.12, u); hx, hy = 770 + 14 * math.sin(t * 1.7), 905 + 10 * math.sin(t * 2.3) + 26 * u; g = sm(.2, 1.4, t)
    def D(s, Q): b = 3 * math.sin(t2 * 2.6); Q = rot(s, Q, [(330, 420), (560, 380), (560, 860), (330, 860)], (520, 440), 8 * g + b, 40); return rot(s, Q, [(760, 430), (1060, 380), (1060, 860), (720, 860)], (860, 380), -9 * g - b, 40)
    q = shot(lambda d: S.draw(d, M(hx, hy, k, 196, 640, 330, sx=-k, sy=k), D)); edge(c, q, INKG, 3); lit(c, q, tint='#c4948c', shade=(500, 1150, '#1c061a', .6), rims=[('#8fefff', 10, 12, 5, .95)]); 
    for j in range(2): fogs(c, fog((8, 12)[j], 5, 3), 100 * t + 600 * j, 1150 - 420 * t * (1 + j * .4) + 300 * j, 1.8, ('#e8b4c0', '#5a1c30')[j], .55)
    embers(c, t, 30, 255, up=560, a=.8); white(c, sm(2.2, 3.05, t), '#000000'); return dict(bloom=.5, vig=1.)
# ---------- 38. in the dark he opens his eyes ----------
def s38(c, t, n):
    t2 = two(t); a = sm(.5, 1.5, t); s = lerp(1.0, 1.10, t / 3.4); br = 9 * math.sin(t * 2.1); lay(c, bgi('broken-rock_red.jpg', .5, 5), 1250, 520, 1.5); vgrad(c, [(0, '#0c0208', .8), (1, '#0c0208', .8)]); fogs(c, fog(5, 6, 4), -30 * t, 460, 1.3, '#4a1626', .7); m = M(960, 560 - br * .4, s * 1.16, .3 * math.sin(t), 1240, 800); im = tim('t/b_1334.png'); op = sm(1.55, 1.9, t)
    def ey(d):   # lids that follow the slanted eyes
        if op >= 1: return
        d.save(); d.concat(m)
        for o, i, up_, lo, kk in (((950, 812), (1196, 942), (1100, 836), (1040, 922), '#ab6c13'), ((1586, 806), (1332, 942), (1430, 836), (1490, 916), '#b17317')): md = (lerp(lo[0], up_[0], op), lerp(lo[1], up_[1], op)); L = curve([o, md, i]); p = curve([o, (up_[0], up_[1] - 26), i]); q2 = curve([i, md, o]); p.addPath(q2, skia.Path.AddPathMode.kExtend_AddPathMode); p.close(); d.drawPath(p, P(kk)); d.drawPath(L, P(INKG, 1, w=7))
        d.restore()
    q = shot(lambda d: (dimg(d, im, m), ey(d)))
    lit(c, q, tint='#e8cfc4', shade=(420, 1100, '#12040c', .75), rims=[('#ffd9b0', -7, 5, 3, .8)]); glow(c, 1700, 100, 1000, '#ff6a4a', .22); ash(c, t + 40, 11, 30); embers(c, t, 40, 265, a=.95); white(c, 1 - a, '#000000'); white(c, sm(3.05, 3.4, t) * .0, '#000000'); return dict(bloom=.45, vig=1.)
# ---------- 39. he goes ----------
def s39(c, t, n):
    u = t / 8.; e = u * u * (3 - 2 * u); t2 = two(t); s = lerp(1.34, 1.02, e); Y = lerp(610, 560, e); X = lerp(1330, 1280, e); lay(c, bgi('storm-hill_sky_red.jpg'), 1280 + (X - 1280) * .4, clampy(600 + (Y - 600) * .4, 1.02, 1216), lerp(1.12, 1.02, e)); vgrad(c, [(0, '#12020a', .45), (.55, '#3a0a1c', .1), (1, '#12020a', .3)])
    # far away: the storm and the X light over the mountain
    k = lerp(1.25, 1., e); lx, ly = W / 2 + (1075 - X) * s * .9, H / 2 + (505 - Y) * s * .9; p = .75 + .25 * n1(t * 5); glow(c, lx, ly, 640 * k, CY, .55 * p); rays(c, t * .8, lx, ly, 14, 1100, '#8fefff', .16, 51); fogs(c, fog(5, 6, 4), -t * 46, 160, 1.3, '#3a1024', .85); fogs(c, fog(9, 5, 4), t * 38, 60, 1.5, '#1c0612', .9)
    fl = max(0, n1(t * 6, 14)) ** 3
    if fl > .10: R = rng(n // 2, 52); bolt(c, (lx + 500 * (h1(int(t * 6)) - .5), -20), (lx + 60 * (h1(int(t * 6), 1) - .5), ly), R, 7, .16, br=3)
    c.drawRect(skia.Rect.MakeLTRB(lx - 2, -40, lx + 2, ly), P('#bff6ff', .5 * p, blur=4, mode=BM.kPlus)); xstar(c, lx, ly, .30 * k, n, 1, 1); fogs(c, fog(3, 6, 4), -t * 30, 330, 1.2, '#c0607a', .5); gnd(c, 'storm-hill_gnd_red.png', X, Y + 40 * (1 - e), s, .8)
    # Gold: first he stands, then he walks into the picture
    w = max(0, t2 - 3.66); wk = sm(3.66, 4.2, t2); step = w * 1.35; ft = step % 1; lift = math.sin(ft * math.pi) ** .8 * min(1, .55 + wk); odd = int(step) % 2; kk = lerp(.40, .20, e) * (1 - .10 * sm(3.7, 8, t)); gx = lerp(900, 948, e); gy = lerp(1010, 880, e) - 34 * sm(3.7, 8., t); S = spr('g_back.png', 1000, 30)
    side = (1 if odd else -1) * lift * wk; bob = 26 * lift * wk * kk; ar = math.sin(step * math.pi + .4) * wk
    LL, RL = [(330, 1120), (520, 1060), (560, 1140), (500, 1400), (490, 1800), (290, 1800)], [(575, 1090), (700, 1090), (800, 1270), (880, 1400), (980, 1800), (770, 1800), (690, 1400)]
    def leg(sp, Q, poly, l, dx): h = np.clip((sp.P[:, 1] - 1090) / 620, 0, 1); h = (h * h * (3 - 2 * h))[:, None] * sp.weight(poly, 60)[:, None]; return Q + h * np.array([[dx * l, -150 * l]])
    def D(sp, Q):
        Q = m_gback(t2, 1.2)(sp, Q); Q = rot(sp, Q, RL, (610, 1090), 9 * wk, 60); Q = rot(sp, Q, LL, (450, 1090), -2.5 * wk, 60)   # legs closer together for the walk
        Q = leg(sp, Q, LL, lift * wk * (1 - odd), 26); Q = leg(sp, Q, RL, lift * wk * odd, -30)
        Q = rot(sp, Q, [(20, 900), (300, 560), (400, 690), (150, 1130), (0, 1130)], (370, 620), 7 * ar, 50); Q = rot(sp, Q, [(640, 590), (720, 560), (960, 960), (950, 1150), (800, 1120), (770, 880), (650, 730)], (670, 620), 7 * ar, 50)
        Q = Q + np.array([[1., 0.]]) * (-14 * side * np.clip((1700 - sp.P[:, 1]) / 600, 0, 1))[:, None]   # the weight goes over the leg that stands
        return rot(sp, Q, [(420, -40), (900, -40), (900, 540), (420, 540)], (620, 560), 5 * (1 - sm(1.6, 2.6, t)), 60)
    shadow(c, gx + 20 * kk, gy - 8 * kk, 330 * kk, .14, .75); q = shot(lambda d: S.draw(d, M(gx, gy - bob, kk, 1.2 * side, 690, 1745), D)); edge(c, q, INKG, 1); lit(c, q, tint='#cf9486', shade=(300, 1050, '#1a0618', .7), rims=[('#a8f2ff', -4, 3, 2, 1.)])
    fogs(c, fog(8, 5, 3), -t * 90, 700, 1.5, '#6a2a40', .8); fogs(c, fog(12, 5, 3), -t * 170, 840, 1.7, '#2a0c1a', .95); ash(c, t + 50, 12, 46); embers(c, t, 60, 275, drift=120, a=1.); white(c, 1 - sm(0, .9, t), '#000000'); white(c, sm(7.0, 7.95, t), '#000000'); return dict(bloom=.45, vig=1.)
# ---------- 40. the end card ----------
def s40(c, t, n):
    c.clear(col('#050204')); a = sm(.3, 1.2, t) * (1 - sm(4.6, 5.4, t)); embers(c, t, 40, 285, a=.7 * a); c.save(); c.translate(960, 480); z = 1 + .012 * t; c.scale(z, z); xstar(c, 0, -34, 1.05, n, 1, .10 * a, thin=.5); f = font('Cinzel.ttf', 96, 700); p = tpath('The Promise', f, 10); c.drawPath(p, skia.Paint(AntiAlias=True, Alphaf=a, Shader=skia.GradientShader.MakeLinear([(0, -80), (0, 16)], [col('#fff6e2'), col('#e9a640')]))); q = tpath('To be continued', font('Cinzel.ttf', 40, 450), 8); c.translate(0, 96); c.drawPath(q, P('#f3dfe2', a * sm(1.0, 1.8, t))); c.restore()
    b = a * sm(1.6, 2.4, t); ff = font('m.ttf', 26)
    for i, s in enumerate(("Music: 'Hiraeth' and 'Nightfall' by Scott Buckley, released under CC-BY 4.0, www.scottbuckley.com.au",)): w = ff.measureText(s); c.drawString(s, 960 - w / 2, 940 + 36 * i, ff, P('#a8929a', b))
    return dict(bloom=.4, vig=.5)
