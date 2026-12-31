# small 2D animation engine for the film: skia for drawing, numpy for bending the drawings
import skia, numpy as np, cv2, math, subprocess, os, sys, functools
W, H, FPS = 1920, 1080, 30
A = '/home/claude/p2/art/'
cl = lambda v, a=0., b=1.: max(a, min(b, v))
lerp = lambda a, b, t: a + (b - a) * t
def sm(a, b, v): t = cl((v - a) / (b - a)) if b != a else float(v >= a); return t * t * (3 - 2 * t)
eo = lambda t, p=3: 1 - (1 - cl(t)) ** p          # quick start, soft end
ei = lambda t, p=3: cl(t) ** p
def back(t, s=1.7): t = cl(t) - 1; return t * t * ((s + 1) * t + s) + 1
def key(t, K, e=lambda x: x * x * (3 - 2 * x)):     # K: [(time, value or tuple)]
    if t <= K[0][0]: return K[0][1]
    for (a, u), (b, v) in zip(K, K[1:]):
        if t <= b:
            q = e((t - a) / (b - a)); return u + (v - u) * q if np.isscalar(u) else tuple(x + (y - x) * q for x, y in zip(u, v))
    return K[-1][1]
def h1(*k): x = math.sin(sum(v * p for v, p in zip(k, (127.1, 311.7, 74.7, 269.5, 183.3, 419.2)))) * 43758.5453; return x - math.floor(x)
def rng(*k): return np.random.default_rng([abs(int(v * 1000)) for v in k])
def n1(t, s=0): i = math.floor(t); u = t - i; u = u * u * (3 - 2 * u); return lerp(h1(i, s), h1(i + 1, s), u) * 2 - 1    # smooth noise -1..1
def shake(t, amp, s=0, f=14): return amp * n1(t * f, s), amp * n1(t * f, s + 9), amp * .0009 * n1(t * f, s + 5) * 57
two = lambda t, n=2: math.floor(t * FPS / n + 1e-6) * n / FPS     # hold a drawing for n frames
def col(h, a=1.0):
    if isinstance(h, str): h = h.lstrip('#'); h = h if len(h) == 6 else ''.join(x * 2 for x in h); r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    else: r, g, b = (int(cl(v, 0, 255)) for v in h[:3])
    return skia.Color(r, g, b, int(round(cl(a) * 255)))
def hexv(h):
    h = h.lstrip('#'); h = h if len(h) == 6 else ''.join(x * 2 for x in h); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)
def mixc(a, b, t): a = hexv(a) if isinstance(a, str) else np.array(a, float); b = hexv(b) if isinstance(b, str) else np.array(b, float); return tuple(a + (b - a) * t)
LIN = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
BM = skia.BlendMode
def P(c='#fff', a=1., w=0, blur=0, mode=None, cap=True):
    p = skia.Paint(AntiAlias=True, Color=c if isinstance(c, int) else col(c, a))
    if w: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeJoin(skia.Paint.kRound_Join); p.setStrokeCap(skia.Paint.kRound_Cap if cap else skia.Paint.kButt_Cap)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur, True))
    if mode is not None: p.setBlendMode(mode)
    return p
def toimg(a):   # BGRA straight alpha -> skia image
    a = a.astype(np.float32); a[..., :3] *= a[..., 3:] / 255; return skia.Image.fromarray(np.ascontiguousarray(np.clip(a, 0, 255).round().astype(np.uint8)), skia.ColorType.kBGRA_8888_ColorType, skia.AlphaType.kPremul_AlphaType)
@functools.lru_cache(200)
def raw(name):
    im = cv2.imread(A + name, cv2.IMREAD_UNCHANGED); assert im is not None, name
    return im if im.shape[2] == 4 else np.dstack([im, np.full(im.shape[:2], 255, np.uint8)])
@functools.lru_cache(200)
def img(name, h=None):   # picture, made smaller once with a good filter if a height is given
    a = raw(name)
    if h and h < a.shape[0] * .8:
        f = a.astype(np.float32); f[..., :3] *= f[..., 3:] / 255; k = h / a.shape[0]; f = cv2.resize(f, (max(1, round(a.shape[1] * k)), h), interpolation=cv2.INTER_AREA)
        return skia.Image.fromarray(np.ascontiguousarray(np.clip(f, 0, 255).round().astype(np.uint8)), skia.ColorType.kBGRA_8888_ColorType, skia.AlphaType.kPremul_AlphaType)
    return toimg(a)
def surf(w=W, h=H): return skia.Surface(w, h)
def M(x=0, y=0, s=1, r=0, ox=0, oy=0, sx=None, sy=None, kx=0): # place: origin (ox, oy) of the picture lands on x, y
    m = skia.Matrix(); m.setTranslate(x, y); m.preRotate(r); m.preScale(sx if sx is not None else s, sy if sy is not None else s)
    if kx: k = skia.Matrix(); k.setSkew(kx, 0); m.preConcat(k)
    m.preTranslate(-ox, -oy); return m
def dimg(c, im, m=None, a=1., mode=None, cf=None, filt=None):
    p = skia.Paint(AntiAlias=True, Alphaf=cl(a))
    if mode is not None: p.setBlendMode(mode)
    if cf: p.setColorFilter(cf)
    if filt: p.setImageFilter(filt)
    c.save()
    if m is not None: c.concat(m)
    c.drawImage(im, 0, 0, LIN, p); c.restore()

# ---------- bending drawings ----------
class Sprite:
    def __init__(s, name, h=None, n=26):
        s.name = name; a = raw(name); s.H, s.W = a.shape[:2]; s.im = img(name, h); s.k = s.im.height() / s.H; s.nx = max(4, round(n * s.W / max(s.H, s.W))); s.ny = max(4, round(n * s.H / max(s.H, s.W)))
        gx, gy = np.meshgrid(np.linspace(0, s.W, s.nx + 1), np.linspace(0, s.H, s.ny + 1)); s.P = np.stack([gx.ravel(), gy.ravel()], 1); s.T = [skia.Point(float(x * s.k), float(y * s.k)) for x, y in s.P]
        s.I = []; q = s.nx + 1
        for j in range(s.ny):
            for i in range(s.nx): a = j * q + i; s.I += [a, a + 1, a + q, a + 1, a + q + 1, a + q]
        s.sh = s.im.makeShader(skia.TileMode.kDecal, skia.TileMode.kDecal, LIN); s.wt = {}
    def weight(s, poly, soft):   # how strongly every grid point follows a bone: 1 inside the outline, soft at the border
        k = (tuple(map(tuple, poly)), soft)
        if k not in s.wt:
            z = .125; m = np.zeros((int(s.H * z) + 2, int(s.W * z) + 2), np.float32); cv2.fillPoly(m, [np.round(np.array(poly, float) * z).astype(np.int32)], 1.)
            if soft: m = cv2.GaussianBlur(m, (0, 0), soft * z)
            s.wt[k] = m[np.clip((s.P[:, 1] * z).astype(int), 0, m.shape[0] - 1), np.clip((s.P[:, 0] * z).astype(int), 0, m.shape[1] - 1)]
        return s.wt[k]
    def draw(s, c, m=None, D=None, a=1., cf=None, mode=None):
        Q = s.P if D is None else D(s, s.P.copy()); v = skia.Vertices(skia.Vertices.VertexMode.kTriangles_VertexMode, [skia.Point(float(x), float(y)) for x, y in Q], s.T, None, s.I)
        p = skia.Paint(AntiAlias=True, Shader=s.sh, Alphaf=cl(a))
        if cf: p.setColorFilter(cf)
        if mode is not None: p.setBlendMode(mode)
        c.save()
        if m is not None: c.concat(m)
        c.drawVertices(v, p, BM.kSrcOver); c.restore()
def rot(s, Q, poly, piv, deg, soft=40, base=None):   # turn a part around a joint
    w = s.weight(poly, soft)[:, None]; r = math.radians(deg); d = Q - np.array(piv, float); R = np.stack([d[:, 0] * math.cos(r) - d[:, 1] * math.sin(r), d[:, 0] * math.sin(r) + d[:, 1] * math.cos(r)], 1); return Q + (R - d) * w
def move(s, Q, poly, dx, dy, soft=40): return Q + np.array([[dx, dy]]) * s.weight(poly, soft)[:, None]
def wave(Q, root, tip, amp, t, k=1.0, sp=2.2, width=None, pw=1.4, ph=0):  # hair, tails, fins: a wave that runs from the root to the tip
    root, tip = np.array(root, float), np.array(tip, float); ax = tip - root; L = np.hypot(*ax); ax = ax / L; nx = np.array([-ax[1], ax[0]]); d = Q - root; u = np.clip(d @ ax / L, 0, 1.4); v = np.abs(d @ nx); wd = width or L * .6
    w = np.clip(u, 0, 1.2) ** pw * np.clip(1.5 - v / wd, 0, 1); return Q + nx * (amp * w * (np.sin(t * sp - u * k * 6.283 * .5 + ph) + .35 * np.sin(t * sp * 1.83 - u * k * 5 + 1.3 + ph)))[:, None]
def breathe(Q, y0, y1, amt, cx=None):  # chest swells: lifts everything above y1, a little wider between
    w = np.clip((y1 - Q[:, 1]) / (y1 - y0), 0, 1); w = w * w * (3 - 2 * w); Q = Q.copy(); Q[:, 1] -= amt * w
    if cx is not None: b = np.exp(-((Q[:, 1] - (y0 + y1) / 2) / ((y1 - y0) * .6)) ** 2); Q[:, 0] += (Q[:, 0] - cx) * b * amt * .0012
    return Q

# ---------- light on a character ----------
def shot(fn, w=W, h=H):
    s = surf(w, h); fn(s.getCanvas()); return s.makeImageSnapshot()
def lit(c, im, tint=None, amt=1., rim=None, rims=(), shade=None, a=1., add=None):
    # im: the character alone on a full-size picture. tint: colour multiplied. rims: (colour, dx, dy, blur, alpha). shade: (y0, y1, colour, alpha) darker to the bottom
    s = surf(); q = s.getCanvas(); q.drawImage(im, 0, 0)
    if tint is not None: q.drawRect(skia.Rect.MakeWH(W, H), P(tint, amt, mode=BM.kModulate) if amt >= 1 else P(mixc('#ffffff', tint, amt), 1, mode=BM.kModulate))
    if shade: y0, y1, k, al = shade; p = skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, y0), (0, y1)], [col(k, 0), col(k, al)]), BlendMode=BM.kSrcATop); q.drawRect(skia.Rect.MakeWH(W, H), p)
    if rims or rim:   # the character is continued over the border of the picture, so that the light has no hard end there
        pd = 48; big = surf(W + 2 * pd, H + 2 * pd); z = big.getCanvas(); sd = im.makeShader(skia.TileMode.kClamp, skia.TileMode.kClamp, skia.SamplingOptions(), skia.Matrix.Translate(pd, pd)); z.drawPaint(skia.Paint(Shader=sd)); bi = big.makeImageSnapshot()
    for k, dx, dy, bl, al in list(rims) + ([rim] if rim else []):
        r = surf(W + 2 * pd, H + 2 * pd); z = r.getCanvas(); z.drawImage(bi, 0, 0, skia.SamplingOptions(), skia.Paint(ColorFilter=skia.ColorFilters.Blend(col(k), BM.kSrcIn))); z.drawImage(bi, dx, dy, skia.SamplingOptions(), skia.Paint(BlendMode=BM.kDstOut, ImageFilter=skia.ImageFilters.Blur(bl, bl) if bl else None))
        q.drawImage(r.makeImageSnapshot(), -pd, -pd, skia.SamplingOptions(), skia.Paint(BlendMode=BM.kSrcATop, Alphaf=al))
    if add: add(q)
    c.drawImage(s.makeImageSnapshot(), 0, 0, skia.SamplingOptions(), skia.Paint(Alphaf=cl(a)))
def sil(c, im, k, a=1., blur=0): c.drawImage(im, 0, 0, skia.SamplingOptions(), skia.Paint(ColorFilter=skia.ColorFilters.Blend(col(k), BM.kSrcIn), Alphaf=cl(a), ImageFilter=skia.ImageFilters.Blur(blur, blur) if blur else None))

# ---------- effects ----------
def path(Q, close=True):
    p = skia.Path(); p.moveTo(*map(float, Q[0])); [p.lineTo(*map(float, q)) for q in Q[1:]]
    if close: p.close()
    return p
def curve(Q, close=False):
    p = skia.Path(); n = len(Q); g = (lambda i: Q[i % n]) if close else (lambda i: Q[max(0, min(n - 1, i))]); p.moveTo(*map(float, Q[0]))
    for i in range(n if close else n - 1):
        a, b, d, e = (np.array(g(j), float) for j in (i - 1, i, i + 1, i + 2)); p.cubicTo(*map(float, [*(b + (d - a) / 6), *(d - (e - b) / 6), *d]))
    if close: p.close()
    return p
def ribbon(Q, wf):  # line with changing width: Q points, wf(u) width
    Q = np.array(Q, float); d = np.gradient(Q, axis=0); L = np.hypot(*d.T)[:, None] + 1e-6; N = np.stack([-d[:, 1], d[:, 0]], 1) / L; w = np.array([wf(i / (len(Q) - 1)) for i in range(len(Q))])[:, None] / 2; return path(np.vstack([Q + N * w, (Q - N * w)[::-1]]))
def bolt(c, a, b, R, w=10, jag=.16, k='#2ee6ff', core='#f4feff', br=3, glow=1., depth=5):
    a, b = np.array(a, float), np.array(b, float)
    def mk(a, b, j, dp):
        Q = [a, b]
        for i in range(dp):
            N = []
            for p, q in zip(Q, Q[1:]): d = q - p; m = (p + q) / 2 + np.array([-d[1], d[0]]) * (R.random() - .5) * 2 * j; N += [p, m]
            Q = N + [Q[-1]]
        return np.array(Q)
    S = [(mk(a, b, jag, depth), w)]; Q0 = S[0][0]
    for i in range(br): j = int(R.integers(len(Q0) // 5, len(Q0) * 4 // 5)); d = b - a; an = (R.random() - .5) * 1.9; L = np.hypot(*d) * (.15 + R.random() * .28); th = math.atan2(d[1], d[0]) + an; S.append((mk(Q0[j], Q0[j] + L * np.array([math.cos(th), math.sin(th)]), jag * 1.2, depth - 1), w * .5))
    for bl, kk, f, al in ((w * 2.6, k, 2.4, .55 * glow), (w * .8, k, 1.7, .8), (0, k, 1.35, 1), (0, core, .72, 1)):
        for Q, ww in S: c.drawPath(ribbon(Q, lambda u: ww * f * (1 - u * .75) * (.75 + .5 * h1(u * 91, ww))), P(kk, al, blur=bl, mode=BM.kPlus if bl else None))
def blades(c, R, cx, cy, r0, r1, n, w=(.004, .03), k='#fff', a=1., sq=1.0, jr=.35, mode=None, th=(0, 6.2832)):  # speed lines that point to a middle
    p = skia.Path()
    for i in range(n):
        an = th[0] + (th[1] - th[0]) * R.random(); d = w[0] + (w[1] - w[0]) * R.random() ** 2; q = r0 * (1 + jr * R.random()); u = lambda an, r: (cx + math.cos(an) * r, cy + math.sin(an) * r * sq); p.moveTo(*u(an, q)); p.lineTo(*u(an - d, r1)); p.lineTo(*u(an + d, r1)); p.close()
    c.drawPath(p, P(k, a, mode=mode))
def streaks(c, R, n, k, a=1., w=(3, 26), L=(300, 1500), ang=0, mode=None, box=(-300, -200, W + 300, H + 200)):  # long flying lines
    c.save(); c.translate(W / 2, H / 2); c.rotate(ang); c.translate(-W / 2, -H / 2); p = skia.Path()
    for i in range(n):
        x = lerp(box[0], box[2], R.random()); y = lerp(box[1], box[3], R.random()); l = lerp(*L, R.random() ** 1.5); h = lerp(*w, R.random() ** 2.2); s = .1 + .5 * R.random(); p.moveTo(x - l * s, y); p.quadTo(x, y - h / 2, x + l * (1 - s), y); p.quadTo(x, y + h / 2, x - l * s, y); p.close()
    c.drawPath(p, P(k, a, mode=mode)); c.restore()
def burst(R, cx, cy, r0, r1, n, sq=1., jag=.5):  # star shape with wild points
    Q = []
    for i in range(n * 2): an = i / (n * 2) * 6.2832 + (R.random() - .5) * 3 / n; r = (r1 * (1 - jag * R.random()) if i % 2 else r0 * (.8 + .4 * R.random())); Q.append((cx + math.cos(an) * r, cy + math.sin(an) * r * sq))
    return path(Q)
def puff(c, R, x, y, r, t, kl='#f7e3ea', ks='#b98795', ink='#2a0d16', lw=2.6, n=7, up=.5, life=1.):  # drawn cloud of smoke, two colours and a thin line, eaten away at the end
    g = eo(t / (.55 * life), 2); p = skia.Path(); C = []
    for i in range(n): an = i / n * 6.2832 + R.random() * .7; d = r * (.45 + .3 * R.random()) * (.5 + .6 * g); q = r * (.42 + .30 * R.random()) * (.55 + .55 * g); C.append((x + math.cos(an) * d, y + math.sin(an) * d * .72 - up * r * g, q))
    C.append((x, y - up * r * g, r * .72 * (.5 + .55 * g)))
    for u, v, q in C: z = skia.Path(); z.addCircle(u, v, q); p = skia.Op(p, z, skia.PathOp.kUnion_PathOp)
    f = cl((t / life - .38) / .62)
    if f > 0:
        yc = y - up * r * g
        for i in range(n + 2): an = (i + .6 * R.random()) / (n + 2) * 6.2832; rr = r * (.55 + 1.25 * f) * (.7 + .5 * R.random()); d = r * 1.75; z = skia.Path(); z.addCircle(x + math.cos(an) * (d - rr * .2), yc + math.sin(an) * (d * .82 - rr * .2), rr); p = skia.Op(p, z, skia.PathOp.kDifference_PathOp)
    if p.isEmpty(): return
    c.drawPath(p, P(ks)); c.save(); c.clipPath(p, skia.ClipOp.kIntersect, True)
    for u, v, q in C: c.drawCircle(u - q * .22, v - q * .30, q * .88, P(kl))
    c.restore(); c.drawPath(p, P(ink, .9, w=lw))
def rock(c, x, y, s, r, seed, kt='#c99aa6', km='#8a5b6a', kd='#4a2a38', ink='#1c0a12', rimk='#ffe3ea', lw=2.5, sq=1.):  # broken piece of ground with flat faces
    R = rng(seed, 5); n = 7; an = np.sort((np.arange(n) + R.random(n) * .75) / n * 6.2832); ra = .72 + R.random(n) * .4; Q = [(math.cos(a) * q, math.sin(a) * q * (.68 + .25 * h1(seed)) * sq) for a, q in zip(an, ra)]
    c.save(); c.translate(x, y); c.rotate(r); c.scale(s, s); mid = ((R.random() - .5) * .35, (R.random() - .5) * .3); th = math.radians(r)
    for i in range(n):
        a, b = Q[i], Q[(i + 1) % n]; m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); wy = m[0] * math.sin(th) + m[1] * math.cos(th); wx = m[0] * math.cos(th) - m[1] * math.sin(th); l = cl(.5 - .62 * wy - .28 * wx); k = mixc(kd, km, l * 2) if l < .5 else mixc(km, kt, l * 2 - 1); c.drawPath(path([mid, a, b]), P(k)); c.drawPath(path([mid, a, b]), P(k, 1, w=1.2 / s))
        if l > .72: c.drawPath(path([a, b], False), P(rimk, .95, w=5 / s))
    c.drawPath(path(Q), P(ink, 1, w=lw / s)); c.restore()
def embers(c, t, n, seed, k=('#ffb27a', '#ff6a4a'), up=70, drift=40, size=(1.5, 5), a=1., box=(0, 0, W, H), glow=True, z=1.):
    for i in range(n):
        a1, a2, a3, a4 = (h1(i, seed, q) for q in range(4)); w = box[2] - box[0]; h = box[3] - box[1]; x = box[0] + (a1 * w + drift * t * (.4 + a3) + 26 * n1(t * .7 + a4 * 9, i)) % w; y = box[1] + (a2 * h - up * t * (.4 + a4)) % h; s = lerp(*size, a3 ** 2) * z; f = a * (.45 + .55 * abs(n1(t * 3 + a1 * 7, i + 50))); kk = k[i % len(k)]
        if glow: c.drawCircle(x, y, s * 3, P(kk, .28 * f, blur=s * 1.8, mode=BM.kPlus))
        c.save(); c.translate(x, y); c.rotate(-60 + 50 * n1(t + a1 * 5, i)); c.drawOval(skia.Rect.MakeXYWH(-s * 1.3, -s * .6, s * 2.6, s * 1.2), P(mixc(kk, '#ffffff', .35), f)); c.restore()
def ring(c, R, cx, cy, r, th, sq=.3, k='#fff', a=1., n=90, jag=.5, mode=None):
    o = [(cx + math.cos(i / n * 6.2832) * r * (1 + .02 * R.random()), cy + math.sin(i / n * 6.2832) * r * sq * (1 + .02 * R.random())) for i in range(n)]; q = [(cx + math.cos(i / n * 6.2832) * (r - th * (1 - jag * R.random())), cy + math.sin(i / n * 6.2832) * (r - th * (1 - jag * R.random())) * sq) for i in range(n)]; p = path(o); p.addPath(path(q)); p.setFillType(skia.PathFillType.kEvenOdd); c.drawPath(p, P(k, a, mode=mode))
def glow(c, x, y, r, k, a=1., mode=BM.kPlus, sq=1.):
    c.save(); c.translate(x, y); c.scale(1, sq); c.drawCircle(0, 0, r, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial((0, 0), r, [col(k, a), col(k, a * .38), col(k, a * .1), col(k, 0)], [0, .3, .62, 1]), BlendMode=mode)); c.restore()
def rays(c, t, x, y, n, L, k, a, seed=0, th=(0, 6.28), w=.05, blur=14):
    for i in range(n): an = lerp(*th, (i + .5 * h1(i, seed)) / n) + .05 * n1(t * .35, i + seed); d = w * (.4 + h1(i, seed, 2)); f = a * (.45 + .55 * n1(t * .6, i + 30 + seed) ** 2); p = path([(x, y), (x + math.cos(an - d) * L, y + math.sin(an - d) * L), (x + math.cos(an + d) * L, y + math.sin(an + d) * L)]); c.drawPath(p, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial((x, y), L, [col(k, f), col(k, 0)]), BlendMode=BM.kPlus, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur)))
def xstar(c, x, y, s, n, grow=1., a=1., k='#2ee6ff', rot_=0, thin=1.):  # the cyan X light, trembling every 2 frames
    sd = n // 2; tips = [(-.60, -.70), (.68, -.74), (-.52, .60), (.56, .54)]; T = [(a1 * (1 + .10 * (h1(i, sd, 1) - .5)), b1 * (1 + .10 * (h1(i, sd, 2) - .5))) for i, (a1, b1) in enumerate(tips)]; w = 430 * s * grow
    def bl(g, th, jag):
        p = skia.Path()
        for i, (a1, b1) in enumerate(T):
            L = math.hypot(a1, b1); ux, uy = a1 / L, b1 / L; L *= g; S1 = []; S2 = []
            for j in range(12): u = j / 11; hw = th * thin * ((1 - u) ** 1.55 * .92 + .08 * (1 - u)); e = lambda q: jag * (h1(i * 7 + q, j, sd) - .45) * (1 if .08 < u < .95 else 0) * (1 - u * .5); S1.append((w * (ux * L * u - uy * (hw + e(1))), w * (uy * L * u + ux * (hw + e(1))))); S2.append((w * (ux * L * u + uy * (hw + e(2))), w * (uy * L * u - ux * (hw + e(2)))))
            p = skia.Op(p, path(S1 + S2[::-1]), skia.PathOp.kUnion_PathOp)
        return p
    c.save(); c.translate(x, y); c.rotate(rot_); c.drawPath(bl(1, .15, 0), P('#00aaff', .6 * a, blur=max(1, 34 * s * grow), mode=BM.kPlus)); c.drawPath(bl(1.02, .135, 0), P('#14d7ff', .8 * a, blur=max(1, 11 * s * grow), mode=BM.kPlus)); c.drawPath(bl(1, .118, .016), P(k, a)); c.drawPath(bl(.86, .084, .012), P('#f4feff', a)); c.restore()

# ---------- textures ----------
@functools.lru_cache(20)
def fog(seed, sx=5, sy=3, w=2400, h=1100, pw=1.6, thr=.42):  # soft cloud texture (white, with alpha), repeats left to right
    R = np.random.default_rng(seed); f = np.zeros((h, w), np.float32); am = 1.; tot = 0
    for o in range(6): gx, gy = sx * 2 ** o, sy * 2 ** o; g = R.random((gy + 3, gx)).astype(np.float32); g = np.hstack([g[:, -2:], g, g[:, :2]]); cw = w // gx; big = cv2.resize(g, (cw * (gx + 4), int(h * (gy + 3) / gy)), interpolation=cv2.INTER_CUBIC); f += am * cv2.resize(big[:h, cw * 2:cw * 2 + cw * gx], (w, h), interpolation=cv2.INTER_LINEAR); tot += am; am *= .52
    f = f / tot; f = np.clip((f - thr) / (.72 - thr), 0, 1) ** pw; yy = np.linspace(0, 1, h)[:, None]; f = f * np.clip(yy / .38, 0, 1) ** 1.5 * np.clip((1 - yy) / .12, 0, 1); a = np.full((h, w, 4), 255, np.uint8); a[..., 3] = (f * 255).astype(np.uint8); return toimg(a)
def fogs(c, im, x, y, s, k, a, mode=None, sy=None):
    w = im.width() * s; x = x % w - w; cf = skia.ColorFilters.Blend(col(k), BM.kSrcIn)
    while x < W: dimg(c, im, M(x, y, sx=s, sy=sy or s), a, mode, cf); x += w

# ---------- finishing ----------
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
_vg = np.clip(1.08 - .62 * (((_xx - W / 2) / (W * .62)) ** 2 + ((_yy - H / 2) / (H * .72)) ** 2) ** 1.25 * .62, 0, 1)
def finish(a, bloom=.55, vig=1., thr=175, gain=None, tint=None):  # a: BGRA uint8. glow around bright things, darker corners
    f = a[..., :3].astype(np.float32)
    if bloom:
        s = cv2.resize(f, (W // 4, H // 4), interpolation=cv2.INTER_AREA); m = np.clip((s.max(2, keepdims=True) - thr) / (255 - thr), 0, 1) * s; g = cv2.GaussianBlur(m, (0, 0), 7) * .6 + cv2.GaussianBlur(m, (0, 0), 24) * .5; g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR) * bloom; f = 255 - (255 - f) * (1 - np.clip(g, 0, 255) / 255)
    if vig: f *= (1 - vig * (1 - _vg))[..., None]
    if gain is not None: f *= np.array(gain, np.float32)[::-1]
    return np.clip(f, 0, 255).astype(np.uint8)
def render(name, dur, fn, only=None, **fin):  # fn(c, t, n) draws one frame; writes out/name.mp4 or pictures at the times in only
    N = round(dur * FPS); s = surf(); p = None
    if only is None: p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '9', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', f'/home/claude/p2/out/{name}.tmp.mp4'], stdin=subprocess.PIPE)
    out = []
    for n in (range(N) if only is None else [min(N - 1, round(t * FPS)) for t in only]):
        c = s.getCanvas(); c.clear(skia.ColorBLACK); c.save(); f = fn(c, n / FPS, n) or {}; c.restore(); a = s.toarray(colorType=skia.ColorType.kBGRA_8888_ColorType); a = finish(a, **{**fin, **f})
        if p: p.stdin.write(a.tobytes())
        else: out.append(a)
    if p: p.stdin.close(); p.wait(); os.replace(f'/home/claude/p2/out/{name}.tmp.mp4', f'/home/claude/p2/out/{name}.mp4')
    return out
