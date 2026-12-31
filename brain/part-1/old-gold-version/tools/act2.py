from act1 import *
def redsky(c, t, X, Y, s, name='open-plain', dark=.35, sd=0, par=.4, fogk='#a33a55'):
    lay(c, bgi(name + '_sky_red.jpg'), 1280 + (X - 1280) * par, 575 + (Y - 575) * par, 1 + (s - 1) * par if s > 1 else s); vgrad(c, [(0, '#12020a', dark), (.6, '#3a0a1c', dark * .4), (1, '#12020a', dark)])
def gnd(c, n, X, Y, s, a=.62): lay(c, bgi(n), X, Y, s); im = bgi(n); c.saveLayer(None, None); lay(c, im, X, Y, s); c.drawRect(skia.Rect.MakeLTRB(-400, -400, W + 400, H + 400), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 380), (0, H)], [col('#2a0a1c', .10), col('#1a0614', a)]), BlendMode=BM.kSrcIn)); c.restore()
def ash(c, t, sd=0, n=46, a=.8):   # soft grey flakes that fall slowly
    for i in range(n):
        z = .3 + h1(i, sd) ; x = (h1(i, sd, 1) * 2200 + t * 40 * z + 40 * n1(t * .8 + i, i)) % 2200 - 140; y = (h1(i, sd, 2) * 1300 + t * 95 * z) % 1300 - 100; s = 2 + 5 * z * h1(i, sd, 3); c.save(); c.translate(x, y); c.rotate(90 * n1(t * .7, i)); c.drawPath(path([(-s, -s * .4), (s * .7, -s * .7), (s, s * .5), (-s * .5, s * .7)]), P(('#e9c9d2', '#b98a97', '#6e4552')[i % 3], a * (.4 + .6 * h1(i, 4)))); c.restore()
def shadow(c, x, y, w, h=.16, a=.6, k='#14040c'): c.save(); c.translate(x, y); c.scale(1, h); c.drawCircle(0, 0, w, P(k, a, blur=w * .16)); c.restore()
# ---------- 12. after the star: Gold crouches in the ash ----------
def s12(c, t, n):
    u = t / 3.2; t2 = two(t); s = lerp(1.0, 1.16, eo(u, 1.6)); dx, dy, _ = shake(t, 5 * math.exp(-t * 2), 3, 12); c.save(); c.translate(dx, dy); redsky(c, t, 1200, 560, s, 'mountain-slope', .5); gnd(c, 'mountain-slope_gnd_red.png', 1180, 640, s * 1.02); fogs(c, fog(5, 6, 4), -t * 26, 520, 1.2, '#c06478', .55)
    c.save(); c.translate(960, 640); c.scale(s, s); c.translate(-960, -640); bx, by = 980, 850
    up = sm(1.5, 2.4, t2); trem = .9 * math.sin(t2 * 31) * (1 - up)   # he shakes, then lifts his head
    S = spr('g_crouch.png', 1100, 30)
    def D(sp, Q): Q = wave(Q, (160, 1010), (40, 1290), 10, t2, .8, 2., 200); Q = wave(Q, (620, 1290), (840, 1450), 14, t2, .8, 2.1, 160); Q = rot(sp, Q, [(360, -40), (860, -40), (900, 560), (880, 900), (640, 930), (520, 640), (330, 700)], (560, 760), -13 * up + trem * .5, 70); return breathe(Q, 560, 1000, 9 * math.sin(t2 * 4.2))
    shadow(c, bx + 10, by + 6, 230, .17, .7); q = shot(lambda d: (d.concat(c.getTotalMatrix()), S.draw(d, M(bx + trem, by, .345, 0, 440, 1500), D))); c.save(); c.resetMatrix(); edge(c, q, INKG, 2); lit(c, q, tint='#d79a9a', shade=(420, 980, '#2a0a20', .75), rims=[('#ffe3e0', 8, 7, 2, .95)]); c.restore()
    c.restore(); fogs(c, fog(8, 5, 3), -t * 70 + 200, 740, 1.4, '#8a4256', .8); fogs(c, fog(12, 5, 3), -t * 130, 860, 1.6, '#4a1c2e', .9); ash(c, t, 1); embers(c, t, 40, 5, a=.9); c.restore(); white(c, 1 - sm(0, .8, t), '#000000'); return dict(bloom=.4, vig=1.)
# ---------- 13. he calls his friend ----------
def s13(c, t, n):
    u = t / 3.3; t2 = two(t); s = lerp(1.0, 1.12, u); redsky(c, t, 1200, 600, 1.0 + .03 * u, 'storm-hill', .3); gnd(c, 'storm-hill_gnd_red.png', 1240, 660, s * .98); fogs(c, fog(5, 6, 4), -t * 30, 380, 1.3, '#d07a8c', .75); fogs(c, fog(3, 6, 4), t * 24, 520, 1.3, '#a24a60', .8)
    S = spr('g_back.png', 1200, 30); k = .50 * s; x, y = 850 - 10 * u, 1130 + 24 * u; hd = 3 * math.sin(t2 * 1.5)
    def D(sp, Q): Q = m_gback(t2)(sp, Q); return rot(sp, Q, [(380, -40), (900, -40), (900, 560), (380, 560)], (620, 560), hd, 60)
    shadow(c, x + 30, y - 40, 330, .13, .6); q = shot(lambda d: S.draw(d, M(x, y, k, 0, 690, 1745), D)); edge(c, q, INKG, 2); lit(c, q, tint='#c8888c', shade=(300, 1080, '#26081c', .8), rims=[('#ffd9dc', -10, 5, 2, .95)])
    fogs(c, fog(8, 5, 3), -t * 80 + 100, 720, 1.5, '#7a3448', .85); ash(c, t + 5, 2); embers(c, t, 40, 15, a=.8); return dict(bloom=.4, vig=1.)
# ---------- 14. the light wakes up in the smoke ----------
_LN = {}
def lines_only(nm, h):   # only the glowing lines of D21
    if (nm, h) not in _LN:
        q = raw(nm).copy(); hs = cv2.cvtColor(q[..., :3], cv2.COLOR_BGR2HSV); m = np.clip((hs[..., 2].astype(np.float32) - 150) / 70, 0, 1) * np.clip((hs[..., 1].astype(np.float32) - 90) / 60, 0, 1) * ((hs[..., 0] > 78) & (hs[..., 0] < 104)); m = cv2.GaussianBlur(m, (0, 0), 1.2); q[..., 3] = (np.minimum(m, q[..., 3] / 255.) * 255).astype(np.uint8); cv2.imwrite(A + 'ln_' + nm, q); _LN[nm, h] = Sprite('ln_' + nm, h, 26)
    return _LN[nm, h]
def s14(c, t, n):
    u = t / 4.; t2 = two(t); s = lerp(1.0, 1.10, u); dx, dy, _ = shake(t, 10 * sm(2.5, 2.9, t) * math.exp(-max(0, t - 2.9) * 1.6), 4, 15); c.save(); c.translate(dx, dy); redsky(c, t, 1280, 600, 1.02 + .02 * u, 'storm-hill', .55); gnd(c, 'storm-hill_gnd_red.png', 1280, 700, s * 1.0); fogs(c, fog(5, 6, 4), -t * 30, 330, 1.4, '#c0687c', .95); fogs(c, fog(3, 6, 4), t * 24, 430, 1.4, '#8a3c52', .95)
    S = spr('d_front.png', 1200, 30); Ln = lines_only('d_front.png', 1200); x, y, k = 960, 960, .395 * s; m = M(x, y, k, 0, 560, 2080); D = m_dfront(t2, 1.1); q = shot(lambda d: S.draw(d, m, D))
    X = sm(2.55, 2.75, t); sil(c, q, '#12040f', .96, 3 * (1 - u)); hz = 1 - sm(1.4, 2.8, t); vgrad(c, [(0, '#5a2038', 0), (.35, '#7a3048', .50 * hz), (.75, '#4a1a2e', .62 * hz), (1, '#2a0c1a', .5 * hz)]); [fogs(c, fog(21 + j, 5, 4, thr=.34), -t * (50 + 40 * j) * (-1) ** j + 500 * j - 700 * (1 - hz) * (-1) ** j, 230 + 170 * j, 1.35, ('#a85a72', '#7a3650', '#5a2238')[j], .95 * hz) for j in range(3)]; lv = lerp(1010, 60, sm(.6, 2.7, t)); fl = .82 + .18 * n1(t2 * 9)
    if X > 0: lit(c, q, tint='#8a80a8', a=X, shade=(300, 960, '#0a0418', .7), rims=[('#ffb6c4', 5, 4, 2, .7)])
    ln = shot(lambda d: (Ln.draw(d, m, D), d.drawRect(skia.Rect.MakeLTRB(-10, -10, W + 10, H + 10), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, lv - 60), (0, lv + 30)], [col('#fff', 0), col('#fff', 1)]), BlendMode=BM.kDstIn))))
    for bl, a in ((26, .8), (9, .7), (0, 1)): c.drawImage(ln, 0, 0, skia.SamplingOptions(), skia.Paint(Alphaf=a * fl, BlendMode=BM.kPlus if bl else BM.kSrcOver, ImageFilter=skia.ImageFilters.Blur(bl, bl) if bl else None))
    if 60 < lv < 1000: glow(c, x, lv, 300, '#2ee6ff', .5 * fl)
    if t > 2.55: hx, hy = x + (300 - 560) * k, y + (505 - 2080) * k; g = back(cl((t - 2.55) / .22), 3) ; xstar(c, hx + 40 * k, hy, .36 * s * g, n, 1, 1); glow(c, hx, hy, 900 * math.exp(-(t - 2.55) * 2.5) + 260, '#39d8ff', .65); ring(c, rng(n // 2), x, y - 6, 1500 * eo((t - 2.55) / 1.1, 2), 60 * math.exp(-(t - 2.55) * 2) + 4, .13, '#bff6ff', .8 * math.exp(-(t - 2.55) * 1.8), mode=BM.kPlus)
    f = 1 - .75 * sm(2.55, 3.1, t); fogs(c, fog(8, 5, 3), -t * 80 + (900 * sm(2.55, 4., t)), 600, 1.5, '#5a2036', .95 * f); fogs(c, fog(12, 5, 3), -t * 130 - 700 * sm(2.55, 4., t), 820, 1.6, '#30101e', .95); ash(c, t + 9, 3, 30); embers(c, t, 40, 25, k=('#8fefff', '#2ee6ff'), up=60 + 60 * X, a=.9 * sm(.8, 1.6, t)); c.restore(); return dict(bloom=.6, vig=1.)
# ---------- 15. "He can't hear you." ----------
PING = lambda i, n: (lambda j: j if j < n else 2 * n - 2 - j)(i % (2 * n - 2))
_TI = {}
def tim(n):
    if n not in _TI: _TI[n] = img(n)
    return _TI[n]
def mouthpatch(name, box):   # the mouth of another drawing of the same head, soft border
    k = ('mp', name, box)
    if k not in _TI:
        a = raw(name); Z = 1.7; x0, y0, x1, y1 = [int((v + o) * Z) for v, o in zip(box, (6, 4, 6, 4))]; p = a[y0:y1, x0:x1].copy(); h, w = p.shape[:2]; f = np.zeros((h, w), np.float32); f[10:-10, 10:-10] = 1; f = cv2.GaussianBlur(f, (0, 0), 5); p[..., 3] = (p[..., 3] * f).astype(np.uint8); _TI[k] = (toimg(p), x0, y0)
    return _TI[k]
def headshot(c, seq, i, m, mouth_=None, box=None):
    dimg(c, tim(seq % i), m)
    if mouth_ is not None: p, x, y = mouthpatch(seq % mouth_, box); dimg(c, p, skia.Matrix.Concat(m, M(x, y)))
D2C, D2O = 0, 8   # set after looking at the drawings: closed / open
def s15(c, t, n):
    u = t / 2.6; t2 = two(t); i = PING(int(t2 * 15 + .01), 31); c.save(); s = lerp(.92, 1.0, u); redsky(c, t, 1280, 520, 1.25, 'cloud-sky', .55, par=1); glow(c, 960, 700, 1100, '#ff2f5a', .25); fogs(c, fog(5, 6, 4), -t * 30, 500, 1.3, '#5a1426', .8)
    m = M(960, 560 + 8 * math.sin(t * 1.4), s, 0, 1300, 660); q = shot(lambda d: headshot(d, 't/d2_%02d.png', i, m, D2O if talking('d1', t - .6) else D2C, (640, 365, 890, 470))); lit(c, q, tint='#d8cdf0', shade=(200, 1100, '#0a0418', .55), rims=[('#ffb0c0', 10, 5, 4, .5)]); fogs(c, fog(8, 5, 3), -t * 70, 800, 1.5, '#2a0a1a', .9); embers(c, t, 30, 35, k=('#8fefff', '#2ee6ff', '#ff6a7a'), a=.8); c.restore(); return dict(bloom=.6, vig=1.)
# ---------- 16. "What did you do to him?" ----------
def s16(c, t, n):
    u = t / 2.5; s = lerp(.90, .97, eo(u, 2)); dx, dy, r = shake(t, 3.5, 6, 9); redsky(c, t, 1200, 500, 1.3, 'mountain-slope', .5, par=1); fogs(c, fog(5, 6, 4), -t * 30, 480, 1.3, '#7a2a40', .8); X = 7 * sm(.4, .6, t) * (1 - sm(1.3, 1.7, t))
    im = tim('t/gf_o.png' if talking('g5', t - .45) else 't/gf_c.png'); q = shot(lambda d: dimg(d, im, M(1000 + dx, 560 + dy + X, s, r * .6, 1290, 660))); fl = .75 + .25 * n1(two(t) * 8); lit(c, q, tint='#e6c2bc', shade=(300, 1150, '#2a0820', .72), rims=[('#7fe9ff', 14, 4, 5, .85 * fl), ('#ffe6e0', -10, 2, 3, .8)]); glow(c, -120, 500, 900, '#2ee6ff', .22 * fl); ash(c, t + 3, 5, 26); embers(c, t, 30, 45, a=.9); return dict(bloom=.45, vig=1.)
# ---------- 17. he walks out of the smoke: "I gave him what you never could." ----------
def s17(c, t, n):
    u = t / 2.6; t2 = two(t); i = min(33, int(t2 * 15 + .01)); s = lerp(1.0, 1.16, u); step = t * 1.75; bob = abs(math.sin(step * math.pi)) * 9; dx, dy, r = shake(t, 3 + 9 * math.exp(-((step + .5) % 1) * 7), 7, 16); c.save(); c.translate(dx, dy); redsky(c, t, 1280, 620, 1.05 + .03 * u, 'storm-hill', .35); gnd(c, 'storm-hill_gnd_red.png', 1280, 640, s); fogs(c, fog(5, 6, 4), -t * 30, 400, 1.3, '#b05a70', .6)
    k = lerp(.70, .86, ei(u, 1.4)); m = M(960, 1130 - bob, k, .8 * math.sin(step * math.pi), 1290, 1250); shadow(c, 960, 1060, 360 * k, .14, .7); q = shot(lambda d: dimg(d, tim('t/j1_%02d.png' % i), m)); lit(c, q, tint='#e6dcf6', shade=(500, 1120, '#0a0418', .6), rims=[('#ffc0cc', 6, 5, 2, .7)]); glow(c, 960, 1130 - bob - 1000 * k, 520, '#2ee6ff', .22)
    fogs(c, fog(8, 5, 3), -t * 80 + 300, 760, 1.5, '#5a2036', .85); fogs(c, fog(12, 5, 3), -t * 160, 880, 1.6, '#2a0c1a', .9); ash(c, t + 12, 6, 26); embers(c, t, 40, 55, k=('#8fefff', '#2ee6ff', '#ff7a6a'), up=90, a=.9); c.restore(); return dict(bloom=.55, vig=1.)
# ---------- 18. "Power." ----------
def s18(c, t, n):
    u = t / 1.6; t2 = two(t); i = PING(int(t2 * 15 + .01), 14); s = lerp(.98, 1.10, eo(u, 2)); dx, dy, r = shake(t, 9 * math.exp(-t * 3) + 2, 8, 18); R = rng(n // 2, 18); redsky(c, t, 1280, 540, 1.3, 'red-sky' if 0 else 'cloud-sky', .7, par=1); blades(c, R, 960, 480, 620, 2200, 60, k='#2ee6ff', a=.20 * (1 - u * .5), mode=BM.kPlus)
    m = M(960 + dx, 545 + dy, s, r, 1290, 640); q = shot(lambda d: dimg(d, tim('t/dh_%02d.png' % i), m)); lit(c, q, tint='#eee6fb', shade=(500, 1120, '#0a0418', .5)); hx, hy = 960 + dx, 545 + dy + (398 * 1.7 - 640) * s; f = math.exp(-t * 2.2); glow(c, hx, hy, 900, '#2ee6ff', .25 + .5 * f); xstar(c, hx + 4, hy, 1.12 * 1.7 * s * (1 + .25 * f), n, 1, 1)
    if t < 1.1: a = R.random() * 3.6 + 2.9; bolt(c, (hx + 200 * math.cos(a), hy + 200 * math.sin(a)), (hx + 1300 * math.cos(a), hy + 900 * math.sin(a)), R, 9, .16)
    embers(c, t, 40, 65, k=('#8fefff', '#2ee6ff'), up=160, a=.9); white(c, 1 - sm(0, .12, t), '#c8f6ff'); return dict(bloom=.7, vig=1.)
DUR = [('s12', 2.8), ('s13', 3.2), ('s14', 4.), ('s15', 2.4), ('s16', 2.2), ('s17', 2.8), ('s18', 1.4)]
