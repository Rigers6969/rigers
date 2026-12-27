// Inside You Lab #7 - skin with hairs in 3D, one hair cut open, the body, a puffed-up cat
float BT;                                     // heartbeat pulse 0..1
float n3(vec3 p){ vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
  float a = dot(i, vec3(1., 57., 113.));
  vec4 k = vec4(h11(a), h11(a + 1.), h11(a + 57.), h11(a + 58.)), l = vec4(h11(a + 113.), h11(a + 114.), h11(a + 170.), h11(a + 171.));
  vec4 m = mix(k, l, f.z); vec2 q = mix(m.xy, m.zw, f.y); return mix(q.x, q.y, f.x); }
float ell(vec3 p, vec3 r){ float a = length(p / r), b = length(p / (r * r)); return a * (a - 1.) / max(b, 1e-4); }
float cap3(vec3 p, vec3 a, vec3 b, float r){ vec3 q = p - a, e = b - a; return length(q - e * clamp(dot(q, e) / dot(e, e), 0., 1.)) - r; }
vec2 u2(vec2 a, vec2 b){ return a.x < b.x ? a : b; }

float UP;                                         // 0 = calm, 1 = goosebumps
vec2 cellO(vec2 i){ return (vec2(h21(i + 3.1), h21(i + 7.7)) - .5) * .20; }
vec2 map(vec3 p){
  float s = .50; vec2 i = floor(p.xz / s), f = (fract(p.xz / s) - .5) * s; vec2 o = cellO(i); vec2 q = f - o; float id = h21(i); float e = length(q); float h = UP * .115 * exp(-e * e / .0085) + .020 * n3(p * 5.) + .006 * n3(p * vec3(24., 1., 24.)) - .012 * smoothstep(.030, .012, e) * (1. - UP * .3); float sk = (p.y - h) * .62;
  float lean = mix(1.15, .10, UP) + .12 * sin(G * 1.7 + id * 6.); vec2 dir = normalize(vec2(1., .25 + .3 * (id - .5))); float y0 = UP * .11; float L = .42 + .16 * id; float hr = 1e3; vec3 a = vec3(o.x, y0 - .02, o.y); vec3 c = vec3(f.x, p.y, f.y); vec3 m = a + vec3(dir.x * sin(lean * .55), cos(lean * .55), dir.y * sin(lean * .55)) * L * .5; vec3 b = m + vec3(dir.x * sin(lean * 1.15), cos(lean * 1.15), dir.y * sin(lean * 1.15)) * L * .5; hr = min(cap3(c, a, m, .0125), cap3(c, m, b, .0085)); return u2(vec2(sk, 1.), vec2(hr * .55, 2.)); }
vec3 nrm(vec3 p, float e){ vec2 k = vec2(1., -1.); return normalize(k.xyy * map(p + k.xyy * e).x + k.yyx * map(p + k.yyx * e).x + k.yxy * map(p + k.yxy * e).x + k.xxx * map(p + k.xxx * e).x); }

vec3 matCol(float m, vec3 p, inout float gloss){ float n = n3(p * 7.), f = n3(p * 40.); if (m < 1.5){ gloss = .45; return mix(mix(vec3(.72, .40, .28), vec3(.93, .62, .47), .55 * n + .45 * f), vec3(.95, .55, .48), .4 * smoothstep(.02, .10, p.y)); } gloss = .9; return vec3(.10, .055, .03); }
vec3 march(vec3 ro, vec3 rd, vec3 bg, float tmax, int steps, out float hitT){
  float d = 0.; vec2 h = vec2(0.); hitT = -1.;
  
  for (int i = 0; i < steps; i++){ h = map(ro + rd * d); if (h.x < .0014 * (1. + d) || d > tmax) break; d += h.x * .85; }
  if (d > tmax) return bg;
  hitT = d; vec3 p = ro + rd * d, n = nrm(p, .0025);
  float gl = 1.; vec3 q = p; 
  vec3 c = matCol(h.y, q, gl);
  vec3 l = normalize(vec3(-.55, .75, -.75));
  float df = max(dot(n, l), 0.), fr = pow(1. - max(dot(n, -rd), 0.), 3.);
  float ao = clamp(map(p + n * .07).x / .07, 0., 1.);
  vec3 hv = normalize(l - rd);
  vec3 o = c * (.16 + 1.05 * df) * mix(.35, 1., ao);
  o += c * vec3(1., .35, .25) * .22 * pow(clamp(1. + dot(n, l), 0., 1.), 2.) * ao;                 // soft light under the skin
  o += vec3(1., .93, .88) * (pow(max(dot(n, hv), 0.), 70.) * .85 + pow(max(dot(n, hv), 0.), 14.) * .13) * gl * ao;
  o += (S == 9 ? vec3(1., .45, .2) : vec3(1., .32, .25)) * fr * .55;
  return o;
}

vec3 inBg(vec2 uv, vec3 a, vec3 b){
  vec3 c = mix(a, b, smoothstep(.65, .0, length(uv * vec2(1.15, .8))));
  c *= .75 + .5 * fbm3(uv * 5. + G * .12);
  for (int i = 0; i < 16; i++){ float f = float(i); vec2 q = vec2(h11(f * 3.7) - .5, fract(h11(f * 9.1) + G * .04 * (1. + h11(f))) - .5) * vec2(.7, 1.15);
    float r = .008 + .022 * h11(f * 5.5); c += b * 1.3 * smoothstep(r, r * .55, length(uv - q)) * .35; }
  return c;
}


vec3 skinShot(vec2 uv, float u, float a, float b){ vec3 ro = vec3(.25 * sin(G * .3), .95, -1.7 + G * .10), rd = normalize(vec3(uv.x, uv.y - .36, .82)); float h; vec3 bg = mix(vec3(.10, .25, .42), vec3(.02, .06, .16), smoothstep(-.1, .5, uv.y)); vec3 c = march(ro, rd, bg, 7., 130, h); if (h > 0.) c = mix(c, bg, 1. - exp(-max(h - 1.2, 0.) * .45)); c = mix(c, c * vec3(.78, .94, 1.16), UP * .5); for (int i = 0; i < 20; i++){ float f = float(i), q = fract(G * (.12 + .15 * h11(f)) + h11(f * 3.)); vec2 p = vec2(mix(-.4, .4, q), (h11(f * 7.) - .4) * .8 + .03 * sin(q * 9. + f)); c += vec3(.7, .9, 1.1) * smoothstep(.004, .001, length((uv - p) * vec2(.25, 1.))) * sin(q * PI) * UP * .5; } return c; }
// one hair, cut open: the tiny muscle shortens (P[0]) and pulls the hair upright
vec3 cutShot(vec2 uv, float u){
  float k = easeOut((t - P[0] + .05) / .40); k *= 1. + .05 * sin(G * 22.) * k; vec2 rt = vec2(-.035, -.205); float an = mix(.62, .05, k); vec2 dr = vec2(sin(an), cos(an)); vec2 ex = rt + dr * ((.125 - rt.y) / dr.y); float top = .125 + .060 * k * exp(-pow((uv.x - ex.x) / .055, 2.)) + .004 * sin(uv.x * 40.); vec3 sky_ = mix(vec3(.10, .24, .42), vec3(.03, .07, .18), smoothstep(.1, .5, uv.y)); float dp = top - uv.y; vec3 c = sky_;
  if (dp > 0.){ vec3 ep = mix(vec3(.90, .58, .46), vec3(.78, .38, .32), smoothstep(0., .05, dp)); float wv = .062 + .012 * sin(uv.x * 46.); vec3 de = mix(vec3(.93, .62, .58), vec3(.80, .42, .42), fbm3(vec2(uv.x * 9., uv.y * 30. + 4. * fbm3(uv * 7.)))); c = mix(ep, de, smoothstep(-.003, .003, dp - wv)); float fa = smoothstep(.0, .05, dp - .40); vec2 g = uv * 17.; float bl = smoothstep(.50, .30, length(fract(g + .5 * mod(floor(g.yx), 2.)) - .5)); c = mix(c, mix(vec3(.85, .60, .20), vec3(1., .88, .50), bl), fa); c *= .85 + .2 * vnoise(uv * 90.); for (int e = 0; e < 2; e++){ float vx = uv.y + .315 + .02 * sin(uv.x * 15. + float(e) * 2.) + .035 * float(e); c = mix(c, e == 0 ? vec3(.80, .06, .08) : vec3(.15, .25, .70), smoothstep(.0115, .0095, abs(vx))); } }
  vec2 q = uv - rt; float al = dot(q, dr), ac = dot(q, vec2(dr.y, -dr.x)); float fo = max(abs(ac) - .026 - .006 * exp(-max(al, 0.) * 22.), max(al - length(ex - rt) + .005, -al)); fo = max(smin(fo, length(q) - .042, .02), uv.y - top); c = mix(c, vec3(.62, .26, .24), fill(fo)); c = mix(c, vec3(.95, .70, .62), fill(fo + .010)); float hs = max(abs(ac) - .0095 * smoothstep(.62, .2, al), max(-al, al - .60)); c = mix(c, mix(vec3(.10, .05, .03), vec3(.40, .22, .12), smoothstep(.008, .0, abs(ac + .003))), fill(hs)); c = mix(c, vec3(.35, .12, .12), fill(length(q) - .022));
  vec2 A = rt + dr * .10 + vec2(dr.y, -dr.x) * .026, B = vec2(.205, .062); vec2 ba = B - A; float s = clamp(dot(uv - A, ba) / dot(ba, ba), 0., 1.); float th = (.014 + mix(.010, .026, k) * sin(s * PI)); float md = length(uv - A - ba * s) - th; float st = .5 + .5 * sin(dot(uv - A, normalize(vec2(-ba.y, ba.x))) * 700.); c += vec3(1., .3, .1) * exp(-max(md, 0.) / .02) * k * .5; c = mix(c, mix(vec3(.62, .07, .08), vec3(1., .32, .26), st * .6 + .4 * k), fill(md)); float ar = 1e3; for (int i = 0; i < 3; i++){ vec2 z = uv - mix(A, B, .30 + .20 * float(i) + .08 * fract(G * 1.5)); z = vec2(dot(z, normalize(ba)), dot(z, normalize(vec2(-ba.y, ba.x)))); ar = min(ar, abs(abs(z.y) - z.x * .9) - .0022 + 10. * step(.018, abs(z.y)) + 10. * step(z.x, 0.)); } c = mix(c, vec3(1., .9, .4), fill(ar) * k); return c; }
vec3 bodyShot(vec2 uv, float u){ float H_ = 1.34; vec2 ft = vec2(0., .205 - H_); vec3 c = inBg(uv, vec3(.02, .03, .10), vec3(.10, .20, .44)); vec2 q = (uv - ft) / H_; float d = humanFront(q) * H_, w_ = fract(max(t - P[0], 0.) * .8); float bev = smoothstep(.0, -.045, d); c = mix(c, mix(vec3(.10, .30, .62), vec3(.30, .62, .95), smoothstep(.5, 1., q.y)) * (.55 + .55 * bev), fill(d)); float wv = smoothstep(.97, .97 - .75 * clamp((t - .1) / .9, 0., 1.), q.y) ; float sp = 0.; float on = smoothstep(-.02, .10, (t - .1) * .62 - (.96 - q.y)); vec2 g = q * vec2(70., 70.); g.x += .5 * mod(floor(g.y), 2.); sp = smoothstep(.34, .16, length(fract(g) - .5 - vec2(-.05, .05))); c += vec3(.55, .85, 1.) * sp * on * fill(d + .006) * .55; float fr = exp(-abs((t - .1) * .62 - (.96 - q.y)) * 26.) * step(0., t - .1); c += vec3(1.2, .9, .3) * fr * fill(d) * 1.2; for (int i = 0; i < 90; i++){ float f = float(i); float y = .52 + .44 * h11(f * 3.7), si = h11(f * 9.1) > .5 ? 1. : -1.; float lo = 0., hi = .30; for (int j = 0; j < 7; j++){ float m = (lo + hi) * .5; if (humanFront(vec2(m * si, y)) < 0.) lo = m; else hi = m; } vec2 a = vec2(lo * si, y); float o = smoothstep(.0, .08, (t - .1) * .62 - (.96 - y)); vec2 b = a + vec2(si * .018, .010) * o; c = mix(c, vec3(.75, .93, 1.), smoothstep(.0016, .0004, sdSeg(q, a, b)) * o); }
  vec2 hp = q - vec2(0., .925); for (int e = -1; e < 2; e += 2){ vec2 z = hp - vec2(.021 * float(e), .006); c = mix(c, vec3(1.), smoothstep(.0105, .0090, length(z)) * .95); c = mix(c, vec3(.03), smoothstep(.0050, .0038, length(z - vec2(.002 * sin(G * 9.), 0.)))); } float mo = length((hp - vec2(0., -.036)) * vec2(.75, 1.)) - .009; return mix(c, vec3(.03, .06, .14), smoothstep(.0012, -.0012, mo)); }
float catD(vec2 p, float puff){ float b = length((p - vec2(-.02, .02 + .10 * exp(-p.x * p.x * 14.) * 0.)) / vec2(.30, .17)) - 1.; b *= .17; b = smin(b, length(p - vec2(.27, .20)) - .115, .05); for (int i = 0; i < 4; i++){ float x = i == 0 ? -.24 : i == 1 ? -.15 : i == 2 ? .11 : .20; b = smin(b, sdCapsule(p, vec2(x, -.02), vec2(x, -.29), .034), .04); } for (int e = 0; e < 2; e++){ vec2 q = p - vec2(e == 0 ? .205 : .335, .29); b = smin(b, max(abs(q.x) * 1.5 + q.y - .075, -q.y - .03) * .7, .01); } float tl = 1e3; vec2 a = vec2(-.28, .08); for (int i = 1; i <= 6; i++){ float s = float(i) / 6.; vec2 c = vec2(-.28 - .10 * sin(s * 2.4), .08 + .40 * s); tl = min(tl, sdSeg(p, a, c)); a = c; } b = smin(b, tl - .030 - .045 * puff, .04); return b; }
vec3 catShot(vec2 uv, float u){ float k = easeOut((t - P[0]) / .30); vec3 c = inBg(uv, vec3(.05, .02, .10), mix(vec3(.18, .14, .40), vec3(.55, .22, .10), k)); c = mix(c, vec3(.07, .05, .12) * (1. + .4 * fbm3(uv * vec2(5., 40.))), smoothstep(-.175, -.180, uv.y)); vec2 p = (uv - vec2(.0, -.02)) / .56; p.y -= .02 * k; float an = atan(p.y - .05, p.x), pf = k * .050; float fz = fbm3(vec2(an * 16., length(p) * 9.)) ; float spk = abs(fract(an * 15. + 1.2 * vnoise(p * 9.)) - .5) * 2.; float d = catD(p, k) - pf * (.35 + .9 * spk * fz * 1.6); float D_ = d * .56; c += vec3(1., .55, .15) * exp(-max(D_, 0.) / .03) * k * .35; vec3 f = mix(vec3(.12, .09, .13), vec3(.36, .28, .34), smoothstep(.0, -.05, D_) * .4 + .6 * fz); f *= .8 + .5 * smoothstep(-.1, .3, p.y); c = mix(c, f, fill(D_ * .6)); for (int e = -1; e < 2; e += 2){ vec2 q = p - vec2(.27 + .048 * float(e), .215); float ey = length(q * vec2(1., mix(1.7, 1., k))) - .030; c = mix(c, vec3(.75, 1., .25) * 1.2, smoothstep(.004, -.004, ey)); c = mix(c, vec3(.02), smoothstep(.004, -.004, length(q * vec2(mix(2.6, 1.25, k), 1.)) - .021)); } vec2 m = p - vec2(.27, .150); c = mix(c, vec3(.95, .45, .50), smoothstep(.003, -.003, max(abs(m.x) + m.y * .9 - .013, -m.y - .004))); return c; }
vec3 sceneColor(vec2 uv, inout float expo){
  float u = clamp(t / D, 0., 1.); BT = 0.; UP = 0.; if (S == 1) UP = easeOut((t - P[0] - .30) / .5); if (S == 5) UP = 1. - ease((t - P[0]) / .7);
  if (S == 2) return cutShot(uv, u); if (S == 3) return bodyShot(uv, u); if (S == 4) return catShot(uv, u); return skinShot(uv, u, 0., 0.); }
