// Moving light effects and line wobble, drawn on the graphics chip (WebGL2).
import { makeCanvas, hash, clamp, smooth } from './util.js';

const VERT = `#version 300 es
in vec2 p; out vec2 uv; void main(){ uv=p*.5+.5; gl_Position=vec4(p,0.,1.); }`;

const FX_FRAG = `#version 300 es
precision highp float; in vec2 uv; out vec4 o;
uniform sampler2D tex; uniform vec2 res; uniform float t, glow, leaks, hue, dust, grain, split, vig, shake, push, blurIn, prog, keepA;
float h(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ return .55*n(p)+.3*n(p*2.1+3.)+.15*n(p*4.3+9.); }
vec3 hsv(float x,float s,float v){ return v*mix(vec3(1.),clamp(abs(fract(x+vec3(1.,2./3.,1./3.))*6.-3.)-1.,0.,1.),s); }
vec4 soft(vec2 u,float lod){ vec2 q=exp2(lod)*.75/res; vec4 c=textureLod(tex,u,lod)*.2;
  for(int i=0;i<8;i++){ float a=float(i)*.7854; c+=textureLod(tex,u+vec2(cos(a),sin(a))*q*(i%2==0?1.:1.7),lod)*.1; } return c; }
vec3 scr(vec3 a,vec3 b){ return 1.-(1.-a)*(1.-clamp(b,0.,1.)); }
void main(){
  float asp=res.x/res.y; vec2 u=uv-.5;
  float sh=shake*.016; u*=1.-2.4*sh-push*.16*prog;
  u+=sh*vec2(n(vec2(t*2.3,1.))-.5+.4*(n(vec2(t*6.1,4.))-.5),n(vec2(t*2.1,8.))-.5+.4*(n(vec2(t*5.7,2.))-.5))*2.;
  u+=.5;
  float b=blurIn*(1.-smoothstep(0.,.55,t)); vec4 c;
  if(b>.01) c=soft(u,b*5.6); else c=texture(tex,u);
  if(split>.001){ vec2 d=(u-.5)*split*.02+vec2(split*.0022,0.); 
    if(b>.01){ c.r=soft(u+d,b*5.6).r; c.b=soft(u-d,b*5.6).b; } else { c.r=texture(tex,u+d).r; c.b=texture(tex,u-d).b; } }
  float a=c.a; vec3 col=c.rgb;
  if(glow>.001){ float base=log2(min(res.x,res.y)/90.); vec3 g=vec3(0.);
    for(int i=0;i<3;i++){ vec3 s=soft(u,base+float(i)*.9).rgb; g+=s*smoothstep(.32,.95,max(s.r,max(s.g,s.b))*.6+dot(s,vec3(.3,.55,.15))*.55); }
    col=scr(col,g*.27*glow); }
  if(leaks>.001){ vec2 q=(uv-.5)*vec2(asp,1.); float k=0.; vec3 L=vec3(0.); float H=hue/360.;
    float ca=.80,sa=.60; vec2 r=vec2(ca*q.x+sa*q.y,-sa*q.x+ca*q.y);
    float from=smoothstep(-.55,.85,r.x); 
    float beam=pow(fbm(vec2(r.y*5.5+t*.12,t*.18)),2.2)*1.7+pow(n(vec2(r.y*17.-t*.22,t*.3)),5.)*.8;
    L+=hsv(H,.72,1.)*beam*from*(.65+.35*sin(t*.9)); 
    float bl=exp(-6.5*length(q-vec2(asp*.46+.05*sin(t*.5),.42+.05*cos(t*.7)))); L+=hsv(H-.05,.62,1.)*bl*(.85+.25*sin(t*1.3));
    float w=exp(-5.*length(q-vec2(-asp*.5,-.30+.05*sin(t*.4)))); L+=hsv(H+.16,.8,1.)*w*.55;
    float px=(uv.x-.055-.012*sin(t*.8)-(uv.y-.2)*.10)/.032; float pr=exp(-px*px*.8)*exp(-pow((uv.y-.22-.03*sin(t*.6))/.15,2.));
    L+=hsv(.72-px*.23,.75,1.)*pr*(.7+.3*n(vec2(t*3.,0.)));
    float p2=((uv.x-.90)+(uv.y-.74)*.28)/.05; L+=hsv(.62-p2*.2,.7,1.)*exp(-p2*p2)*exp(-pow((uv.y-.74)/.2,2.))*.22*(.6+.4*sin(t*1.1));
    col=scr(col,L*.62*leaks); }
  if(dust>.001){ float s=0.; for(int i=0;i<3;i++){ float f=float(i); vec2 g=uv*vec2(asp,1.)*(7.+f*5.)+vec2(t*(.10+.05*f),-t*(.22+.09*f))+f*13.; vec2 id=floor(g),fr=fract(g)-.5; float r=h(id+f); if(r>.62){ vec2 of=(vec2(h(id+3.1),h(id+7.7))-.5)*.7; float d=length(fr-of); s+=smoothstep(.045+.05*h(id+1.7),0.,d)*(.45+.55*sin(t*(1.+3.*r)+r*40.)); } } col=scr(col,vec3(.85,.95,1.)*max(s,0.)*.75*dust); }
  if(vig>.001){ float d=length((uv-.5)*vec2(mix(1.,asp,.5),1.)); col*=1.-vig*.85*smoothstep(.34,.86,d); }
  if(grain>.001){ float s=min(res.x,res.y)/720.; vec2 g=floor(uv*res/max(1.,s)); float f=floor(t*14.); float r=h(g+f*17.13)+h(g*1.7+f*3.7+5.)-1.; col+=r*.17*grain*(.45+.55*(1.-abs(2.*dot(col,vec3(.33))-1.))); }
  if(keepA<.5) a=1.; o=vec4(clamp(col,0.,1.),a);
}`;

const WARP_FRAG = `#version 300 es
precision highp float; in vec2 uv; out vec4 o; uniform sampler2D tex; uniform vec2 res; uniform float amt, seed;
float h(vec2 p){ p=fract(p*vec2(123.34,456.21)+seed*.173); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y)-.5; }
void main(){ vec2 q=uv*res/min(res.x,res.y); vec2 d=vec2(n(q*7.+seed*3.),n(q*7.+31.+seed*5.))+.45*vec2(n(q*19.+seed*7.),n(q*19.+57.+seed*2.)); o=texture(tex,uv+d*amt*.022*min(res.x,res.y)/res); }`;

class GL {
  constructor(frag) {
    this.canvas = document.createElement('canvas');
    const gl = this.gl = this.canvas.getContext('webgl2', { premultipliedAlpha: true, alpha: true, preserveDrawingBuffer: true, antialias: false });
    if (!gl) return;
    const sh = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s)); return s; };
    const pr = this.pr = gl.createProgram();
    gl.attachShader(pr, sh(gl.VERTEX_SHADER, VERT)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, frag));
    gl.linkProgram(pr); gl.useProgram(pr);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    const loc = gl.getAttribLocation(pr, 'p'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
    gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
    this.u = {}; this.ok = true;
    this.canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); this.ok = false; });
  }
  set(k, ...v) { const gl = this.gl, l = this.u[k] ??= gl.getUniformLocation(this.pr, k); if (l) gl['uniform' + v.length + 'f'](l, ...v); }
  run(src, w, h, vals, mip) {
    const gl = this.gl, c = this.canvas;
    if (c.width !== w || c.height !== h) { c.width = w; c.height = h; }
    gl.viewport(0, 0, w, h);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, src);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, mip ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR);
    if (mip) gl.generateMipmap(gl.TEXTURE_2D);
    this.set('res', w, h);
    for (const k in vals) this.set(k, vals[k]);
    gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    return c;
  }
}

let fxGL, warpGL, swirlLayer;
export const fxActive = fx => !!fx && ['glow', 'leaks', 'swirls', 'dust', 'grain', 'split', 'vignette', 'shake', 'push', 'blurIn'].some(k => fx[k] > 0);

// src: finished frame. t: seconds since the start. prog: 0 to 1 through the clip.
export function applyFx(src, fx, t, prog = 0, keepAlpha = false) {
  if (!fxActive(fx)) return src;
  let input = src;
  if (fx.swirls > 0) {
    if (!swirlLayer || swirlLayer.width !== src.width || swirlLayer.height !== src.height) swirlLayer = makeCanvas(src.width, src.height);
    const g = swirlLayer.ctx; g.globalCompositeOperation = 'copy'; g.drawImage(src, 0, 0); g.globalCompositeOperation = 'source-over';
    drawSwirls(g, src.width, src.height, t, fx.swirls, fx.leakHue);
    input = swirlLayer;
  }
  try {
    fxGL ||= new GL(FX_FRAG);
    if (!fxGL.gl) return input;
    if (!fxGL.ok) { fxGL = null; return input; }
    return fxGL.run(input, src.width, src.height, {
      t, glow: fx.glow, leaks: fx.leaks, hue: fx.leakHue, dust: fx.dust, grain: fx.grain, split: fx.split, vig: fx.vignette,
      shake: fx.shake, push: fx.push, blurIn: fx.blurIn, prog: clamp(prog, 0, 1), keepA: keepAlpha ? 1 : 0,
    }, true);
  } catch (e) { console.warn('Effects are off:', e); fxGL = { gl: null }; return input; }
}

// Curling water-like lines that draw themselves on, then fade.
function drawSwirls(g, w, h, t, amt, hue) {
  const S = Math.min(w, h), life = 2.6, slots = 7;
  g.save(); g.lineCap = 'round'; g.globalCompositeOperation = 'screen';
  for (let i = 0; i < slots; i++) {
    const T = t / life + i / slots, k = Math.floor(T), u = T - k, r = j => hash(k, i, j + 40);
    const grow = smooth(0, .55, u), fade = 1 - smooth(.5, 1, u), len = 1.6 + r(1) * 1.6, turn = r(2) > .5 ? 1 : -1;
    const x0 = w * (.05 + .9 * r(3)), y0 = h * (.1 + .85 * r(4)), a0 = -1.57 + (r(5) - .5) * 2.4, size = S * (.16 + .2 * r(6)), width = S * (.004 + .012 * r(7));
    const N = 46, n = Math.max(2, Math.round(N * grow));
    g.fillStyle = `hsla(${hue + 10},90%,86%,${(.5 * fade * amt).toFixed(3)})`;
    const L = [], Q = [];
    let x = x0 + (r(8) - .5) * S * .05 * u, y = y0 - S * .05 * u, a = a0;
    for (let s = 0; s < n; s++) {
      const q = s / N, nx = x + Math.cos(a) * size * len / N, ny = y + Math.sin(a) * size * len / N;
      const e = Math.sin(Math.PI * Math.min(1, s / Math.max(1, n - 1))), b = Math.max(.3, width * (.25 + .75 * e) * (1.2 - q * .7) * .6), sx = -Math.sin(a) * b, sy = Math.cos(a) * b;
      L.push([x + sx, y + sy]); Q.push([x - sx, y - sy]);
      x = nx; y = ny; a += turn * (.02 + q * q * .42);
    }
    g.beginPath(); for (const [i2, pt] of [...L, ...Q.reverse()].entries()) i2 ? g.lineTo(...pt) : g.moveTo(...pt); g.closePath(); g.fill();
  }
  g.restore();
}

// Redraws a drawing slightly bent. Three versions in turn look like hand-redrawn lines.
const warped = new Map();
const WARP_MAX = (navigator.deviceMemory || 4) <= 4 ? 12 : 40;
export function wobble(cel, canvas, amt, variant) {
  const key = `${cel.id}:${cel.ver}:${amt}:${variant}`;
  let c = warped.get(key);
  if (c) { warped.delete(key); warped.set(key, c); return c; }
  try { warpGL ||= new GL(WARP_FRAG); } catch (e) { console.warn(e); warpGL = { gl: null }; }
  if (!warpGL.gl || !warpGL.ok) return canvas;
  if (warped.size >= WARP_MAX) { const k = warped.keys().next().value; c = warped.get(k); warped.delete(k); }
  if (!c || c.width !== canvas.width || c.height !== canvas.height) c = makeCanvas(canvas.width, canvas.height);
  const g = c.ctx; g.globalCompositeOperation = 'copy';
  g.drawImage(warpGL.run(canvas, canvas.width, canvas.height, { amt, seed: variant * 1.37 + 1 }, false), 0, 0);
  warped.set(key, c);
  return c;
}
export const clearWobble = () => warped.clear();

export const FX_PRESETS = [
  { name: 'None', fx: {} },
  { name: 'Underwater', fx: { glow: .45, leaks: .7, leakHue: 195, swirls: .6, dust: .4, grain: .3, vignette: .25, shake: .25 } },
  { name: 'Sunset', fx: { glow: .5, leaks: .8, leakHue: 22, dust: .3, grain: .3, vignette: .35, push: .4 } },
  { name: 'Dream', fx: { glow: .85, leaks: .5, leakHue: 300, dust: .7, grain: .2, split: .25, blurIn: .8 } },
  { name: 'Old film', fx: { glow: .15, grain: .85, vignette: .7, shake: .45, split: .15 } },
];
export const FX_SLIDERS = [
  ['glow', 'Glow'], ['leaks', 'Light leaks'], ['leakHue', 'Leak colour', 360], ['swirls', 'Water swirls'], ['dust', 'Floating dust'], ['grain', 'Film grain'],
  ['split', 'Colour split'], ['vignette', 'Dark edges'], ['shake', 'Camera shake'], ['push', 'Slow zoom in'], ['blurIn', 'Blur at start'],
];
