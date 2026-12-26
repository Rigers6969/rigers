// Inside You Lab #3 - a chili in 3D, the tongue up close, heat sensors, the brain, a sweating body and a glass of milk
float BT;                                     // heartbeat pulse 0..1
float n3(vec3 p){ vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
  float a = dot(i, vec3(1., 57., 113.));
  vec4 k = vec4(h11(a), h11(a + 1.), h11(a + 57.), h11(a + 58.)), l = vec4(h11(a + 113.), h11(a + 114.), h11(a + 170.), h11(a + 171.));
  vec4 m = mix(k, l, f.z); vec2 q = mix(m.xy, m.zw, f.y); return mix(q.x, q.y, f.x); }
float ell(vec3 p, vec3 r){ float a = length(p / r), b = length(p / (r * r)); return a * (a - 1.) / max(b, 1e-4); }
float cap3(vec3 p, vec3 a, vec3 b, float r){ vec3 q = p - a, e = b - a; return length(q - e * clamp(dot(q, e) / dot(e, e), 0., 1.)) - r; }
vec2 u2(vec2 a, vec2 b){ return a.x < b.x ? a : b; }

vec2 brainMap(vec3 p){
  float d = ell(p - vec3(0., .05, 0.), vec3(.43, .37, .53));
  vec3 w = p * 1.; float f = sin(w.x * 21. + 2.4 * sin(w.y * 14.) + 2. * sin(w.z * 15.)) * .5 + sin(w.z * 23. + 2.4 * sin(w.x * 15. + 1.) + 2.1 * sin(w.y * 17.)) * .5;
  d -= .030 * (1. - 1.9 * exp(-abs(f) * 5.));
  d = -smin(-d, abs(p.x) - .012 + .05 * smoothstep(.1, -.2, p.y), .03);
  float c = ell(p - vec3(0., -.25, -.30), vec3(.25, .14, .19)) - .008 * sin(p.y * 90.);
  c = smin(c, cap3(p, vec3(0., -.18, -.1), vec3(0., -.72, -.2), .075), .05);
  return vec2(min(d, c), 4.);
}

float bmp(vec2 q, float s, float r, float h, out float id){ vec2 i = floor(q / s), f = (fract(q / s) - .5) * s; id = h21(i); f -= (vec2(h21(i + 3.1), h21(i + 7.7)) - .5) * s * .35; return h * id * smoothstep(r, r * .35, length(f)); }
vec2 chiliMap(vec3 p){                          // a curved, tapering pepper, bitten at the tip, with a green stem
  p.xy = rot2(-.50) * p.xy; p.y += .22 * p.x * p.x; float x = p.x, k = clamp((x + .78) / 1.50, 0., 1.); float a = atan(p.z, p.y); float R = .235 * pow(1. - k, .50) * smoothstep(-.12, .10, k) + .02; R *= 1. + .045 * sin(a * 3. + 1.) + .02 * sin(x * 13. + a * 2.);
  float body = max(length(p.yz) - R, max(-x - .80, x - .70)) * .72; body = max(body, -(length(p - vec3(.70, .04, -.10)) - .235)); vec2 r = vec2(body, 1.);
  float cap = max(length(p.yz) - .205 - .02 * cos(a * 5.) - .10 * smoothstep(-.78, -.92, x) * -1. , abs(x + .80) - .045) * .7; float st = cap3(p, vec3(-.82, .0, 0.), vec3(-1.22, .16, .04), .042) ; r = u2(r, vec2(smin(cap, st, .07), 2.));
  for (int i = 0; i < 4; i++){ float f = float(i); r = u2(r, vec2(ell(p - vec3(.50 - .03 * f, -.06 + .045 * f, -.045 + .03 * sin(f * 3.)), vec3(.034, .028, .016)), 3.)); } return r; }
vec2 tongueMap(vec3 p){ float id, i2; float g = .07 * n3(p * 2.2) - .20 * exp(-p.x * p.x * 9.) ; float h = bmp(p.xz, .105, .050, .060, id); float h2 = bmp(p.xz + 4.7, .56, .17, .12, i2) * step(.35, i2); return vec2((p.y - g - max(h, h2)) * .55, h2 > h && h2 > .01 ? 5. : 4.5); }
vec2 map(vec3 p){ return S == 4 ? brainMap(p) : S == 2 ? tongueMap(p) : chiliMap(p); }
vec3 nrm(vec3 p, float e){ vec2 k = vec2(1., -1.); return normalize(k.xyy * map(p + k.xyy * e).x + k.yyx * map(p + k.yyx * e).x + k.yxy * map(p + k.yxy * e).x + k.xxx * map(p + k.xxx * e).x); }

vec3 matCol(float m, vec3 p, inout float gloss){ float n = n3(p * 9.), f = n3(p * 26.);
  if (m < 1.5){ gloss = 1.5; return mix(vec3(.62, .01, .01), vec3(.95, .07, .03), n); }
  if (m < 2.5){ gloss = .6; return mix(vec3(.13, .30, .05), vec3(.34, .55, .12), n); }
  if (m < 3.5) return vec3(.98, .88, .62);
  if (m < 4.2){ gloss = .8; return mix(vec3(.78, .36, .36), vec3(.96, .63, .58), .5 * n + .5 * f); }
  gloss = 1.1; return mix(vec3(.74, .22, .26), vec3(.96, .52, .52), .5 * n + .5 * f) * (m > 4.8 ? vec3(1.05, .62, .60) : vec3(1.)); }
vec3 march(vec3 ro, vec3 rd, vec3 bg, float tmax, int steps, out float hitT){
  float d = 0.; vec2 h = vec2(0.); hitT = -1.;
  if (S != 2){ float b = dot(ro, rd), c = dot(ro, ro) - 1.75; float q = b * b - c; if (q < 0.) return bg; d = max(0., -b - sqrt(q)); tmax = -b + sqrt(q); }
  for (int i = 0; i < steps; i++){ h = map(ro + rd * d); if (h.x < .0014 * (1. + d) || d > tmax) break; d += h.x * .85; }
  if (d > tmax) return bg;
  hitT = d; vec3 p = ro + rd * d, n = nrm(p, .0025);
  float gl = 1.; vec3 q = p; 
  vec3 c = matCol(h.y, q, gl);
  vec3 l = normalize(vec3(-.55, .75, S == 2 ? .45 : -.75));
  float df = max(dot(n, l), 0.), fr = pow(1. - max(dot(n, -rd), 0.), 3.);
  float ao = clamp(map(p + n * .07).x / .07, 0., 1.);
  vec3 hv = normalize(l - rd);
  vec3 o = c * (.16 + 1.05 * df) * mix(.35, 1., ao);
  o += c * vec3(1., .35, .25) * .22 * pow(clamp(1. + dot(n, l), 0., 1.), 2.) * ao;                 // soft light under the skin
  o += vec3(1., .93, .88) * (pow(max(dot(n, hv), 0.), 70.) * .85 + pow(max(dot(n, hv), 0.), 14.) * .13) * gl * ao;
  o += (S == 4 ? vec3(1., .45, .2) : vec3(1., .32, .25)) * fr * .55;
  return o;
}

vec3 inBg(vec2 uv, vec3 a, vec3 b){
  vec3 c = mix(a, b, smoothstep(.65, .0, length(uv * vec2(1.15, .8))));
  c *= .75 + .5 * fbm3(uv * 5. + G * .12);
  for (int i = 0; i < 16; i++){ float f = float(i); vec2 q = vec2(h11(f * 3.7) - .5, fract(h11(f * 9.1) + G * .04 * (1. + h11(f))) - .5) * vec2(.7, 1.15);
    float r = .008 + .022 * h11(f * 5.5); c += b * 1.3 * smoothstep(r, r * .55, length(uv - q)) * .35; }
  return c;
}


float fire(vec2 p, float w, float h){       // flame body 0..1, base at p.y = 0
  float y = p.y / h; if (y > 1. || y < -.4) return 0.; vec2 q = vec2(p.x * 7., p.y * 5. - G * 2.6); float n = fbm3(q + fbm3(q * 1.7) * .8); float sh = w * (1. - y) * (1. + .25 * sin(y * 7. - G * 5.)); return smoothstep(.0, .75, max(1. - abs(p.x + (n - .5) * .16 * y) / max(sh, .001), 0.) * (1. - y) * (.55 + n * 1.1)) * smoothstep(-.4, .10, y); }
vec3 fcol(float f){ return vec3(1.5, .34, .05) * smoothstep(.02, .45, f) + vec3(.75, .62, .08) * smoothstep(.30, .75, f) + vec3(.35, .45, .35) * smoothstep(.70, 1., f); }
vec3 embers(vec2 uv, float k){ vec3 c = vec3(0.); for (int i = 0; i < 30; i++){ float f = float(i), a = fract(G * (.25 + .3 * h11(f)) + h11(f * 3.)); vec2 p = vec2((h11(f * 7.) - .5) * .6 + .03 * sin(a * 9. + f), mix(-.55, .5, a)); c += vec3(1.4, .5, .12) * smoothstep(.0042, .001, length(uv - p)) * sin(a * PI) * k; } return c; }

vec3 chiliShot(vec2 uv, float u){
  float k = smoothstep(P[0] - .25, P[0] + .30, t); vec3 c = inBg(uv, vec3(.05, .008, .012), mix(vec3(.24, .05, .05), vec3(.60, .15, .03), k));
  c += fcol(fire(uv - vec2(.0, -.30), .36, .30 + .56 * k)) * k * .80; float h; float ry = -.35 + .5 * sin(G * .9); vec3 ro = vec3(0., .02, -3.1 + .25 * u), rd = normalize(vec3(uv + vec2(0., .02), 1.)); rd.xy = rot2(.05 * sin(G * 2.)) * rd.xy; ro.xz = rot2(ry) * ro.xz; rd.xz = rot2(ry) * rd.xz; c = march(ro, rd, c, 6., 90, h); if (h > 0.) c = c * mix(1., 1.25, k) + vec3(.35, .10, .0) * k * smoothstep(.1, -.25, uv.y);
  c += fcol(fire(uv - vec2(.02, -.42), .40, .30 * k + .02)) * k * .9; return c + embers(uv, k); }
vec3 tongueShot(vec2 uv, float u){
  vec3 ro = vec3(.10 * sin(G * .4), .60 - .08 * u, -1.3 + G * .10), rd = normalize(vec3(uv.x, uv.y - .42, .80)); float h; float hot = smoothstep(P[0] - .1, D, t); vec3 bg = mix(vec3(.30, .05, .07), vec3(.05, .005, .01), smoothstep(.0, .5, uv.y));
  vec3 c = march(ro, rd, bg, 7., 110, h); if (h > 0.) c = mix(c, bg, 1. - exp(-max(h - .7, 0.) * .55)); c = mix(c, c * vec3(1.35, .60, .45) + vec3(.16, .02, .0), hot);
  for (int i = 0; i < 46; i++){ float f = float(i), z = .45 + 2.0 * h11(f * 3.3), fall = clamp((t - .1 - .9 * h11(f)) * 1.6, 0., 1.); vec2 g = vec2((h11(f * 7.1) - .5) * 1.6, 0.); vec3 w = vec3(ro.x + g.x * z * .62, mix(1.1, .10, fall * fall), ro.z + z); vec3 q = w - ro; vec2 s = vec2(q.x, q.y) / q.z * .80 + vec2(0., .42); float r = length(uv - s) * q.z; float b = .6 + .4 * sin(G * 9. + f * 2.); c += (vec3(1.5, .75, .10) * smoothstep(.022, .010, r) + vec3(1.2, .28, .04) * exp(-r / .045) * .55 * b) * step(.05, fall); }
  return c; }
// one nerve ending with heat sensors: the hot stuff slots in and the gate opens
vec3 sensorShot(vec2 uv, float u){
  float on = smoothstep(P[0] - .12, P[0] + .12, t); vec3 c = inBg(uv, vec3(.03, .012, .06), vec3(.16, .05, .22)); float my = -.03 + .010 * sin(uv.x * 9. + G * 1.3);
  float gy = uv.y - my; float half_ = .040; float gap = 1e3; for (int s = -1; s < 2; s++) gap = min(gap, abs(uv.x - .19 * float(s)));
  vec3 cyt = mix(vec3(.10, .03, .20), vec3(.55, .16, .06), on) * (.8 + .5 * fbm3(uv * 8. + G * .3)); c = mix(c, cyt, smoothstep(.0, -.012, gy + half_ * .5));
  float cx = (fract(uv.x / .0165) - .5) * .0165; float hd = min(length(vec2(cx, gy - half_)), length(vec2(cx, gy + half_))) - .0076; float tl = abs(abs(cx) - .003) - .0011; float inM = step(abs(gy), half_); c = mix(c, mix(vec3(.45, .25, .55), vec3(.85, .55, .75), smoothstep(-half_, half_, gy)) * .8, inM * .55); c = mix(c, vec3(.96, .74, .55), inM * smoothstep(.0012, .0, tl)); c = mix(c, mix(vec3(.55, .30, .62), vec3(1., .72, .88), smoothstep(.007, -.006, hd)), smoothstep(.0012, -.0012, hd));
  for (int s = -1; s < 2; s++){ float x0 = .19 * float(s); vec2 p = uv - vec2(x0, my); float op = mix(.007, .026, on); float d = 1e3; for (int e = -1; e < 2; e += 2){ vec2 q = p - vec2(float(e) * (.030 + op), 0.); q.x += float(e) * .010 * sin(q.y * 26.); d = min(d, sdBox(q, vec2(.012, .062)) - .016); } float notch = length(p - vec2(0., .092)) - .034; d = max(d, -notch); float lum = smoothstep(.0, -.022, d); vec3 pc = mix(vec3(.13, .42, .58), vec3(.45, .90, 1.), lum) ; pc = mix(pc, mix(vec3(.75, .13, .02), vec3(1.3, .62, .15), lum), on); c = mix(c, pc, smoothstep(.0015, -.0015, d)); c += vec3(1.2, .35, .05) * on * exp(-max(d, 0.) / .035) * .45;
    float fall = easeOut((t - .05 - .10 * float(s + 1)) / max(P[0] - .15, .3)); vec2 m = uv - vec2(x0 + .10 * (1. - fall) * float(s), my + mix(.60, .092, fall)); float r = length(m); float a = atan(m.y, m.x) + G * (1. - fall) * 3.; float md = r - .027 - .004 * cos(a * 6.); c += vec3(1.2, .35, .05) * exp(-max(md, 0.) / .020) * .5; c = mix(c, mix(vec3(.85, .16, .02), vec3(1.4, .80, .18), smoothstep(.0, -.022, md)) + smoothstep(.010, .003, length(m - vec2(-.009, .010))) * .6, smoothstep(.0015, -.0015, md));
    for (int i = 0; i < 9; i++){ float f = float(i) + 20. * float(s + 1), ph = fract(G * 1.5 + h11(f)); vec2 q = p - vec2((h11(f * 3.) - .5) * mix(.02, .10, ph), mix(.05, -.36, ph)); float e = length(q); c += (vec3(1., .95, .5) * smoothstep(.0068, .003, e) + vec3(1., .5, .1) * exp(-e / .010) * .35) * on * sin(ph * PI); } }
  float ax = smoothstep(.055, .0, abs(uv.x + .05 * sin(uv.y * 9.))) * smoothstep(-.20, -.30, uv.y); float pul = pow(.5 + .5 * sin(uv.y * 42. + G * 16.), 5.); c += vec3(1., .55, .12) * ax * (.12 + pul * 1.0) * on; return c; }
vec3 sweatShot(vec2 uv, float u){
  float H_ = 1.34; vec2 feet = vec2(0., .205 - H_); vec3 c = inBg(uv, vec3(.05, .01, .02), vec3(.32, .07, .04)); vec2 q = (uv - feet) / H_; float d = humanFront(q) * H_, in_ = smoothstep(.002, -.002, d); float k = smoothstep(-.1, .9, t);
  float hz = exp(-max(d, 0.) / .035) * k; c += vec3(1., .28, .06) * hz * (.35 + .4 * fbm3(vec2(uv.x * 9., uv.y * 7. - G * 1.4)));
  float hot = k * (smoothstep(.62, .96, q.y) + .45 * smoothstep(.30, .75, q.y)); hot *= .75 + .4 * fbm3(q * 11. + vec2(0., -G * .5)); vec3 th = mix(vec3(.10, .10, .42), vec3(.72, .08, .28), smoothstep(.0, .45, hot)); th = mix(th, vec3(1.15, .45, .06), smoothstep(.35, .85, hot)); th = mix(th, vec3(1.4, 1.15, .45), smoothstep(.85, 1.25, hot)); float bev = smoothstep(.0, -.045, d); c = mix(c, th * (.55 + .55 * bev) + vec3(1., .5, .2) * (1. - bev) * .18, in_);
  vec2 hp = q - vec2(0., .925); for (int e = -1; e < 2; e += 2){ vec2 g = hp - vec2(.021 * float(e), .006); c = mix(c, vec3(1.), smoothstep(.0105, .0090, length(g * vec2(1., .9))) * .95); c = mix(c, vec3(.03), smoothstep(.0050, .0038, length(g))); c = mix(c, vec3(.25, .02, .02), smoothstep(.0025, .001, abs(g.y - .017 + .25 * float(e) * g.x)) * step(abs(g.x), .012)); }
  float mo = length((hp - vec2(0., -.036)) * vec2(.75, 1.)) - .011 - .002 * sin(G * 9.); c = mix(c, vec3(.18, .0, .02), smoothstep(.0012, -.0012, mo)); c = mix(c, vec3(.95, .25, .28), smoothstep(.0085, .0065, length((hp - vec2(0., -.043)) * vec2(.8, 1.))) * step(mo, 0.));
  for (int i = 0; i < 26; i++){ float f = float(i), a = fract(t * (.35 + .3 * h11(f)) + h11(f * 3.7)); float x = (h11(f * 5.) - .5) * (i < 12 ? .085 : .20); vec2 p = vec2(x, i < 12 ? mix(.975, .87, a) : mix(.80, .45, a)); vec2 g = (q - p) * H_; float dd = length(vec2(g.x, g.y - max(g.y, 0.) * .55)) - .0050 * (.7 + .6 * h11(f)); float vis = smoothstep(0., .15, a) * smoothstep(1., .85, a) * k * smoothstep(.004, -.004, humanFront(p) * H_); c = mix(c, mix(vec3(.35, .70, .95), vec3(.95, 1., 1.), smoothstep(.0, -.004, dd)), smoothstep(.0012, -.0008, dd) * vis * .95); }
  return c; }
vec3 glassShot(vec2 uv, float u){
  vec3 c = inBg(uv, vec3(.02, .05, .10), vec3(.10, .26, .42)); c = mix(c, vec3(.12, .07, .05) * (1. + .5 * fbm3(uv * vec2(4., 40.))), smoothstep(-.235, -.240, uv.y)); float fill_ = easeOut((t - .1) / (D * .55)); vec2 p = uv - vec2(0., -.02);
  float w = mix(.098, .125, clamp((p.y + .22) / .42, 0., 1.)); float gl = max(abs(p.x) - w, max(-.225 - p.y, p.y - .205)); float inn = max(abs(p.x) - w + .010, max(-.205 - p.y, p.y - .23)); c += vec3(.5, .7, .9) * .10 * step(gl, 0.);
  float lv = mix(-.205, .150, fill_) + .006 * sin(p.x * 34. + G * 9.) * (1. - fill_ * .8); float mk = max(inn, p.y - lv); vec3 mc = mix(vec3(.70, .74, .84), vec3(1.02, 1.0, .97), smoothstep(.125, .0, abs(p.x + .03))); mc *= .86 + .2 * smoothstep(-.2, .15, p.y); c = mix(c, mc, smoothstep(.0015, -.0015, mk)); c = mix(c, vec3(1.08), smoothstep(.0015, -.0015, max(abs(p.x) - w + .010, abs(p.y - lv) - .006)));
  float st = max(abs(p.x - .01 + .004 * sin(p.y * 40. - G * 14.)) - .015 - .004 * p.y, max(lv - p.y, 0.)); c = mix(c, mix(vec3(.75, .79, .88), vec3(1.05), smoothstep(.013, .0, abs(p.x - .006))), smoothstep(.0015, -.0015, st) * step(fill_, .985));
  c = mix(c, vec3(.75, .90, 1.), smoothstep(.0035, .0015, abs(gl + .003)) * .75); c += vec3(.9) * smoothstep(.007, .0, abs(p.x + w * .72)) * smoothstep(-.19, -.1, p.y) * smoothstep(.19, .1, p.y) * .45; return c; }
vec3 sceneColor(vec2 uv, inout float expo){
  float u = clamp(t / D, 0., 1.); BT = 0.;
  if (S == 1 || S == 7) return chiliShot(uv, u); if (S == 2) return tongueShot(uv, u); if (S == 3) return sensorShot(uv, u); if (S == 5) return sweatShot(uv, u); if (S == 6) return glassShot(uv, u);
  float ry = .75 + .55 * u, h; vec3 ro = vec3(0., .30, -2.35 + .35 * u), rd = normalize(vec3(uv + vec2(0., .035), 1.)); rd.yz = rot2(.13) * rd.yz; ro.xz = rot2(ry) * ro.xz; rd.xz = rot2(ry) * rd.xz; float k = smoothstep(P[0] - .3, P[0] + .2, t);
  vec3 col = inBg(uv, vec3(.03, .015, .05), mix(vec3(.12, .10, .30), vec3(.55, .13, .03), k)); col += fcol(fire(uv - vec2(0., -.26), .36, .62 * k + .02)) * k * .75; vec3 bg = col; col = march(ro, rd, bg, 6., 80, h); if (h > 0.) col = mix(col, col * vec3(1.45, .72, .45) + vec3(.22, .05, .0) * (.6 + .4 * sin(G * 11.)), k); col += fcol(fire(uv - vec2(0., -.34), .34, .26 * k + .01)) * k * .7;
  return col + embers(uv, k); }
