# things that several shots share
from eng import *
@functools.lru_cache(60)
def bgi(n, k=1., blur=0):   # background picture, optionally smaller and out of focus
    a = cv2.imread(A + 'bg/' + n, cv2.IMREAD_UNCHANGED)
    if a.shape[2] == 3: a = np.dstack([a, np.full(a.shape[:2], 255, np.uint8)])
    f = a.astype(np.float32); f[..., :3] *= f[..., 3:] / 255
    if k != 1: f = cv2.resize(f, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    if blur: f = cv2.GaussianBlur(f, (0, 0), blur)
    return skia.Image.fromarray(np.ascontiguousarray(np.clip(f, 0, 255).round().astype(np.uint8)), skia.ColorType.kBGRA_8888_ColorType, skia.AlphaType.kPremul_AlphaType)
def lay(c, im, cx, cy, s, r=0, w=2560, a=1., cf=None, mode=None, px=W / 2, py=H / 2):   # point (cx, cy) of a 2560 wide picture stands at the middle of the screen
    k = w / im.width(); dimg(c, im, M(px, py, s * k, r, cx / k, cy / k), a, mode, cf)
def rect(c, k, a=1., mode=None, y0=0, y1=H): c.drawRect(skia.Rect.MakeLTRB(-400, y0, W + 400, y1), P(k, a, mode=mode))
def vgrad(c, S, mode=None, y0=0, y1=H, a=1.): c.drawRect(skia.Rect.MakeLTRB(-400, min(y0, 0) - 300, W + 400, max(y1, H) + 300), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, y0), (0, y1)], [col(k, al * a) for _, k, al in S], [p for p, _, _ in S]), BlendMode=mode or BM.kSrcOver))
def hgrad(c, S, mode=None, x0=0, x1=W, a=1.): c.drawRect(skia.Rect.MakeLTRB(-400, -300, W + 400, H + 300), skia.Paint(Shader=skia.GradientShader.MakeLinear([(x0, 0), (x1, 0)], [col(k, al * a) for _, k, al in S], [p for p, _, _ in S]), BlendMode=mode or BM.kSrcOver))
def white(c, a, k='#ffffff'):
    if a > 0: c.drawRect(skia.Rect.MakeLTRB(-400, -300, W + 400, H + 300), P(k, a))
FT = {}
def font(n, size, wght=None):
    k = (n, size, wght)
    if k not in FT:
        tf = skia.Typeface.MakeFromFile('/home/claude/p2/font/' + n)
        if wght: tf = tf.makeClone(skia.FontArguments().setVariationDesignPosition(skia.FontArguments.VariationPosition(skia.FontArguments.VariationPosition.Coordinates([skia.FontArguments.VariationPosition.Coordinate(int.from_bytes(b'wght', 'big'), wght)]))))
        f = skia.Font(tf, size); f.setEdging(skia.Font.Edging.kAntiAlias); f.setSubpixel(True); FT[k] = f
    return FT[k]
def tpath(s, f, track=0.):   # letters as one shape, middle at 0,0 of the base line
    p = skia.Path(); x = 0; 
    for ch in s:
        g = f.textToGlyphs(ch)[0]; w = f.getWidths([g])[0]; q = f.getPath(g)
        if q is not None: p.addPath(q, x, 0)
        x += w + track
    p.offset(-(x - track) / 2, 0); return p
INKG, INKD = '#160a08', '#0b0519'
def edge(c, im, k, r=2, a=1.): c.drawImage(im, 0, 0, skia.SamplingOptions(), skia.Paint(ImageFilter=skia.ImageFilters.Dilate(r, r), ColorFilter=skia.ColorFilters.Blend(col(k), BM.kSrcIn), Alphaf=a))
_S = {}
def spr(n, h=None, g=26):
    if (n, h, g) not in _S: _S[n, h, g] = Sprite(n, h, g)
    return _S[n, h, g]
# ---- how each drawing moves (points in the big drawings) ----
def m_gback(t, amp=1.):   # gold, from behind: hair flame, tail, breath
    def D(s, Q): Q = wave(Q, (960, 900), (1490, 1690), 46 * amp, t, 1.1, 1.9, 420); Q = wave(Q, (560, 330), (640, 40), 9 * amp, t, .6, 2.3, 200); Q = breathe(Q, 560, 1100, 7 * math.sin(t * 1.9)); return rot(s, Q, [(40, 900), (330, 560), (430, 700), (150, 1130), (20, 1130)], (400, 620), 1.6 * math.sin(t * 1.3), 40)
    return D
def m_fturn(t, amp=1.):   # friend / D21 turned: hair and both tails in the wind
    def D(s, Q): Q = wave(Q, (640, 1240), (1150, 1100), 40 * amp, t, 1.2, 2.1, 520); Q = wave(Q, (470, 470), (560, 60), 26 * amp, t, 1.0, 2.6, 330, 1.2); return breathe(Q, 650, 1150, 7 * math.sin(t * 1.9 + 1.2))
    return D
def m_gside(t, amp=1.):
    def D(s, Q): Q = wave(Q, (640, 900), (1240, 1660), 46 * amp, t, 1.1, 2.4, 420); return wave(Q, (330, 330), (430, 60), 10 * amp, t, .6, 2.6, 200)
    return D
def m_dfront(t, amp=1.):
    def D(s, Q): Q = wave(Q, (640, 1290), (1190, 1250), 44 * amp, t, 1.2, 2.0, 520); Q = wave(Q, (330, 420), (420, 60), 22 * amp, t, 1.0, 2.5, 330, 1.2); return breathe(Q, 650, 1050, 6 * math.sin(t * 1.7))
    return D
def m_dside(t, amp=1.):
    def D(s, Q): Q = wave(Q, (610, 1130), (250, 1950), 44 * amp, t, 1.2, 2.4, 520); return wave(Q, (720, 480), (560, 60), 26 * amp, t, 1.0, 2.8, 360, 1.2)
    return D
# ---- the mouths of the brother's film, drawn as shapes (same forms, colours for the gold skin) ----
def pc(Q): return curve(Q, True)
def poly2(Q): return path(Q)
def rnd(p, r):   # soften the corners a little
    q = skia.Path(); r_ = skia.CornerPathEffect.Make(r); pp = skia.Paint(); st = skia.StrokeRec(skia.StrokeRec.kFill_InitStyle) if hasattr(skia, 'StrokeRec') else None
    try: return pp_fill(p, r_)
    except Exception: return p
def pp_fill(p, e): pt = skia.Paint(PathEffect=e); o = skia.Path(); pt.getFillPath(p, o); return o
def mouth(c, kind, m, op=1.):   # kind: shout, scared, teeth, small. op: 1 open .. 0 nearly closed. m: place
    c.save(); c.concat(m); K = '#170a0c'; LW = 9
    if kind == 'shout':   # frame 2391
        if op < 1: c.translate(370, 200); c.scale(1, lerp(.42, 1, op)); c.translate(-370, -200)
        o = path([(130, 270), (152, 228), (200, 180), (255, 187), (320, 196), (435, 189), (500, 240), (586, 332), (583, 352), (536, 420), (498, 474), (455, 526), (350, 546), (252, 530), (205, 462), (190, 400), (150, 320)]); o = rnd(o, 46); c.drawPath(o, P('#0b0406')); c.save(); c.clipPath(o, skia.ClipOp.kIntersect, True)
        c.drawPath(curve([(262, 425), (290, 360), (355, 290), (430, 268), (500, 240), (640, 330), (560, 480), (470, 470), (390, 488), (300, 468)], True), P('#a04a68')); c.drawPath(curve([(262, 425), (290, 360), (355, 290), (430, 268), (500, 240)]), P(K, 1, w=LW)); c.drawPath(path([(150, 226), (200, 170), (440, 180), (505, 240), (400, 281), (320, 286), (228, 270)]), P('#efe2e8')); c.drawPath(curve([(150, 226), (228, 270), (320, 286), (400, 281), (505, 240)]), P(K, 1, w=LW))
        c.drawPath(curve([(200, 462), (212, 420), (240, 388), (262, 400), (262, 430), (290, 468), (390, 489), (470, 458), (500, 460), (460, 560), (240, 560)], True), P('#efe2e8')); c.drawPath(curve([(200, 462), (212, 420), (240, 388), (262, 400), (262, 430), (290, 468), (390, 489), (470, 458), (500, 462)]), P(K, 1, w=LW)); c.restore(); c.drawPath(o, P(K, 1, w=LW + 1))
    elif kind == 'scared':   # frame 328
        if op < 1: c.translate(200, 170); c.scale(1, lerp(.6, 1, op)); c.translate(-200, -170)
        o = path([(0, 226), (42, 168), (100, 100), (160, 76), (220, 67), (280, 71), (330, 100), (398, 163), (350, 190), (240, 201), (150, 216), (52, 241)]); o = rnd(o, 34); c.drawPath(o, P('#0b0406')); c.save(); c.clipPath(o, skia.ClipOp.kIntersect, True); c.drawPath(path([(30, 186), (100, 98), (160, 72), (280, 66), (330, 100), (296, 140), (276, 140), (270, 120), (286, 105), (230, 100), (170, 108), (110, 140)]), P('#f2e6ec')); c.drawPath(curve([(-6, 226), (60, 180), (130, 155), (190, 152), (226, 166), (248, 200), (150, 220), (50, 246)], True), P('#b98a9c')); c.drawPath(curve([(-6, 224), (60, 180), (130, 155), (190, 152), (226, 166), (248, 200)]), P(K, 1, w=8)); c.restore(); c.drawPath(o, P(K, 1, w=LW)); c.drawPath(curve([(140, 268), (190, 276), (245, 250)]), P(K, 1, w=7))
    elif kind == 'teeth':   # frame 897
        o = path([(130, 235), (150, 190), (205, 85), (245, 62), (462, 14), (598, 142), (592, 170), (560, 208), (505, 222), (410, 216), (310, 230), (190, 282), (165, 278)]); o = rnd(o, 40); c.drawPath(o, P('#f6eef2')); [c.drawPath(curve(q), P(K, .9, w=6)) for q in ([(140, 205), (165, 206), (190, 175), (255, 142)], [(326, 122), (352, 116)], [(404, 114), (440, 130), (488, 122), (520, 134), (590, 144)])]; c.drawPath(o, P(K, 1, w=LW)); c.drawPath(curve([(322, 306), (400, 288)]), P(K, .9, w=7)); c.drawPath(curve([(322, 332), (350, 346), (390, 330), (418, 292)]), P(K, .9, w=7))
    elif kind == 'small':   # frame 1581 / 1583
        o = path([(0, 100), (40, 40), (90, 12), (170, 0), (235, 62), (150, 104), (60, 118)]) if op else path([(0, 100), (40, 45), (90, 18), (170, 6), (235, 70), (150, 100), (40, 112)]); o = rnd(o, 34); c.drawPath(o, P('#0b0406' if op else '#8d7ea6'))
        if op: c.save(); c.clipPath(o, skia.ClipOp.kIntersect, True); c.drawPath(path([(20, 70), (40, 30), (90, 0), (180, -8), (215, 40), (110, 66), (40, 78)]), P('#8d7ea6')); c.restore()
        c.drawPath(o, P(K, 1, w=8)); c.drawPath(curve([(110, 160), (150, 160), (180, 146)]), P(K, 1, w=7))
    c.restore()
def clampy(cy, s, h=1416): return max(542 / s, min(h - 542 / s, cy))
class GX:   # the front drawing of Gold with a free left arm
    def __init__(s, h, n=30): s.b, s.a = spr('gx_body.png', h, n), spr('gx_arm.png', h, n); s.W, s.H = s.b.W, s.b.H
    def draw(s, c, m=None, D=None, arm=55, fore=0, front=False, cf=None):
        def Da(sp, Q):
            Q = rot(sp, Q, [(-200, 770), (150, 770), (330, 900), (420, 1010), (420, 1300), (-200, 1300)], (110, 880), fore, 40); Q = rot(sp, Q, [(-400, 300), (900, 300), (900, 1500), (-400, 1500)], (345, 722), arm, 0); return D(sp, Q) if D else Q
        if not front: s.a.draw(c, m, Da, cf=cf)
        s.b.draw(c, m, D, cf=cf)
        if front: s.a.draw(c, m, Da, cf=cf)
_GX = {}
def gx(h, n=30):
    if h not in _GX: _GX[h] = GX(h, n)
    return _GX[h]
