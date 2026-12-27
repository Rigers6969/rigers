// Inside You Lab #5 - an ice cream in 3D, a blood vessel in the roof of the mouth, the brain, a frozen forehead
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

vec2 coneMap(vec3 p){                         // a waffle cone, one big scoop with a bite, a drip and sprinkles
  p.xy = rot2(.16) * p.xy; float k = clamp((p.y + 1.10) / 1.05, 0., 1.), R_ = .37 * k + .02, a = atan(p.z, p.x); float w = min(abs(fract(a * 2.55 + p.y * 3.2) - .5), abs(fract(a * 2.55 - p.y * 3.2) - .5));
  float cone = max((length(p.xz) - R_) * .92, max(p.y + .05, -p.y - 1.10)) - .012 * smoothstep(.10, .22, w); vec2 r = vec2(cone * .8, 2.);
  vec3 q = p - vec3(0., .24, 0.); float sc = length(q) - .46 - .045 * n3(p * 6.) - .02 * n3(p * 17.); float rim = length(vec2(length(p.xz) - .36, p.y + .03)) - .085 - .03 * n3(p * 9.); sc = smin(sc, rim, .08); for (int i = 0; i < 5; i++){ float f = float(i) * 1.26 + .4; sc = smin(sc, cap3(p, vec3(cos(f) * .41, 0., sin(f) * .41), vec3(cos(f) * .37, -.14 - .16 * h11(f), sin(f) * .37), .045), .05); }
  float bt = length(p - vec3(.36, .60, -.26)) - .27 - .03 * n3(p * 12.); sc = max(sc, -bt); r = u2(r, vec2(sc * .75, 1.)); 
  vec2 g = vec2(a * 3.2, q.y * 9.); vec2 id = floor(g); vec2 fr = fract(g) - .5; fr = rot2(h21(id) * 6.) * fr; float sp = max(length(fr * vec2(1., 3.2)) - .30, abs(length(q) - .50) - .035); if (h21(id + 3.) > .55 && q.y > -.1 && bt > .02) r = u2(r, vec2(max(sp * .09, length(q) - .535), 3. + .9 * h21(id + 9.))); return r; }
vec2 map(vec3 p){ return S == 3 ? brainMap(p) : coneMap(p); }
vec3 nrm(vec3 p, float e){ vec2 k = vec2(1., -1.); return normalize(k.xyy * map(p + k.xyy * e).x + k.yyx * map(p + k.yyx * e).x + k.yxy * map(p + k.yxy * e).x + k.xxx * map(p + k.xxx * e).x); }

vec3 matCol(float m, vec3 p, inout float gloss){ float n = n3(p * 9.), f = n3(p * 26.);
  if (m < 1.5){ gloss = .5; return mix(vec3(.98, .42, .62), vec3(1., .72, .82), n); }
  if (m < 2.5){ gloss = .25; return mix(vec3(.62, .33, .10), vec3(.90, .60, .26), f); }
  if (m < 3.95){ gloss = .8; return m < 3.3 ? vec3(.10, .65, 1.) : m < 3.6 ? vec3(1., .85, .10) : vec3(.35, .95, .45); }
  gloss = .8; return mix(vec3(.78, .36, .36), vec3(.96, .63, .58), .5 * n + .5 * f); }
vec3 march(vec3 ro, vec3 rd, vec3 bg, float tmax, int steps, out float hitT){
  float d = 0.; vec2 h = vec2(0.); hitT = -1.;
  { float b = dot(ro, rd), c = dot(ro, ro) - 1.95; float q = b * b - c; if (q < 0.) return bg; d = max(0., -b - sqrt(q)); tmax = -b + sqrt(q); }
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
  o += (S == 3 ? vec3(1., .45, .2) : vec3(1., .32, .25)) * fr * .55;
  return o;
}

vec3 inBg(vec2 uv, vec3 a, vec3 b){
  vec3 c = mix(a, b, smoothstep(.65, .0, length(uv * vec2(1.15, .8))));
  c *= .75 + .5 * fbm3(uv * 5. + G * .12);
  for (int i = 0; i < 16; i++){ float f = float(i); vec2 q = vec2(h11(f * 3.7) - .5, fract(h11(f * 9.1) + G * .04 * (1. + h11(f))) - .5) * vec2(.7, 1.15);
    float r = .008 + .022 * h11(f * 5.5); c += b * 1.3 * smoothstep(r, r * .55, length(uv - q)) * .35; }
  return c;
}


vec3 snow(vec2 uv, float k){ vec3 c = vec3(0.); for (int i = 0; i < 34; i++){ float f = float(i), a = fract(G * (.10 + .14 * h11(f)) + h11(f * 3.)); vec2 p = vec2((h11(f * 7.) - .5) * .62 + .025 * sin(a * 8. + f), mix(.55, -.55, a)); float r = .0025 + .0045 * h11(f * 2.3); c += vec3(.75, .92, 1.1) * smoothstep(r, r * .3, length(uv - p)) * sin(a * PI) * k; } return c; }
vec3 coneShot(vec2 uv, float u){
  float k = S == 1 ? smoothstep(P[0] - .2, P[0] + .3, t) : 1.; vec3 bg = inBg(uv, vec3(.02, .05, .12), mix(vec3(.45, .20, .35), vec3(.15, .45, .75), k)); float ry = -.35 + .5 * sin(G * .9), h; float z = S == 1 ? mix(-3.4, -2.55, ease(t / D)) : mix(-2.6, -3.1, ease(t / D)); vec3 ro = vec3(0., .02, z), rd = normalize(vec3(uv + vec2(0., .05), 1.));
  ro.xz = rot2(ry) * ro.xz; rd.xz = rot2(ry) * rd.xz; vec3 c = march(ro, rd, bg, 6., 110, h); if (h > 0.) c = c * 1.15 + vec3(.05, .16, .28) * k * smoothstep(-.1, .3, uv.y);
  float fog = fbm3(uv * 5. + vec2(G * .15, G * .35)) * smoothstep(.25, -.35, uv.y); c += vec3(.45, .65, .85) * fog * .45 * k; return c + snow(uv, .4 + .6 * k); }
// a vessel in the roof of the mouth: clamps down in the cold (P[0]), then swings wide open (P[1])
vec3 vesselShot(vec2 uv, float u){
  float sq = ease((t - P[0] + .15) / .35), op = ease((t - P[1] + .10) / .28); float w = mix(mix(.120, .030, sq), .205, op); w *= 1. + op * .06 * sin(G * 13.); float cx = .018 * sin(uv.y * 6. + G * .8); float x = uv.x - cx; w += .010 * sin(uv.y * 14. + 1.) * (1. - .6 * sq);
  float cold = sq * (1. - op); vec3 tis = mix(vec3(.55, .14, .16), vec3(.10, .28, .55), cold * .85); tis = mix(tis, vec3(.85, .16, .08), op * .6); vec2 cl = uv * vec2(17., 13.); cl.x += .5 * mod(floor(cl.y), 2.); vec2 ci = floor(cl), cf = fract(cl) - .5; float ce = smoothstep(.50, .36, length(cf * vec2(1., 1.1))); vec3 c = tis * (.35 + .55 * ce + .25 * h21(ci)) * (.7 + .5 * fbm3(uv * 7.)); c += vec3(.02, .0, .10) * smoothstep(.13, .08, length(cf)) ;
  float d = abs(x) - w; float wall = .030; vec3 wc = mix(vec3(.80, .25, .28), vec3(1., .62, .58), smoothstep(wall, 0., abs(d - wall * .5) * 2.)); wc = mix(wc, vec3(.45, .70, 1.), cold * .6); wc *= .75 + .35 * sin(uv.y * 90.) * .5 + .15; c = mix(c, wc, fill(d - wall)); 
  float nx = clamp(x / w, -1., 1.); vec3 bl = mix(vec3(.60, .02, .03), vec3(.22, .0, .02), nx * nx); c = mix(c, bl, fill(d)); float sp = mix(mix(.9, .25, sq), 2.4, op);
  float ph = G * .5 + (t > P[1] ? (t - P[1]) * 1.1 : 0.); for (int i = 0; i < 46; i++){ float f = float(i); float y = fract(h11(f * 3.1) + ph * (.7 + .5 * h11(f * 5.)) ) * 1.25 - .62; float lx = (h11(f * 7.7) - .5) * 1.5 * max(w - .012, .004) + cx * 1.; vec2 q = vec2(uv.x - lx, uv.y - y); q = rot2(h11(f) * 6. + G * .8) * q; float r = .0225, e = length(q * vec2(1., 1.25)) - r; vec3 rc = mix(vec3(1., .16, .13), vec3(.62, .03, .04), smoothstep(.014, .0, length(q))); rc += .35 * smoothstep(.009, .0, length(q - vec2(-.009, .010))); c = mix(c, rc, fill(e) * step(abs(x), w)); }
  c += vec3(.55, .85, 1.2) * cold * smoothstep(.62, .80, vnoise(uv * 34.) * .6 + .5 * vnoise(uv * 70.)) * .55 * step(0., d); return c + snow(uv, cold) + vec3(.9, .16, .06) * op * exp(-max(d, 0.) / .08) * .28; }
vec3 headShot(vec2 uv, float u){
  float H_ = 2.55 + .15 * u; vec2 feet = vec2(0., -.012 - H_ * .925); vec3 c = inBg(uv, vec3(.02, .04, .11), vec3(.08, .24, .46)); vec2 q = (uv - feet) / H_; float d = humanFront(q) * H_, in_ = smoothstep(.002, -.002, d); float k = smoothstep(P[0] - .2, P[0] + .25, t); vec2 hp = q - vec2(0., .925); float bev = smoothstep(.0, -.055, d); vec3 th = mix(vec3(.10, .34, .66), vec3(.24, .60, .92), smoothstep(-.10, .06, hp.y)); c = mix(c, th * (.55 + .55 * bev) + vec3(.4, .8, 1.) * (1. - bev) * .25, in_);
  float pain = exp(-dot((hp - vec2(0., .036)) * vec2(1., 1.7), (hp - vec2(0., .036)) * vec2(1., 1.7)) / .0009) * k * (.75 + .25 * sin(G * 14.)); c = mix(c, vec3(1.5, .28, .08), clamp(pain, 0., 1.) * in_); float zig = 1e3; for (int i = -2; i < 3; i++){ float a = float(i) * .42; vec2 z = rot2(-a) * (uv - vec2(0., .098)); float yy = z.y - .092 - .012 * sin(G * 9.); zig = min(zig, max(abs(z.x - .012 * (abs(fract(yy * 22.) - .5) * 4. - 1.)) - .0055, abs(yy - .035) - .035)); } c = mix(c, vec3(1.5, 1.1, .15), fill(zig) * k);
  for (int e = -1; e < 2; e += 2){ vec2 g = hp - vec2(.021 * float(e), .002); float sh = abs(g.y - .30 * abs(g.x) * 0. - .0045 * cos(g.x * 160.)) - .0014; c = mix(c, vec3(.02, .05, .12), smoothstep(.0008, -.0008, max(sh, abs(g.x) - .0105)) * in_); float br = max(abs(g.y - .0165 + .38 * float(e) * g.x) - .0016, abs(g.x) - .011); c = mix(c, vec3(.02, .05, .12), smoothstep(.0008, -.0008, br) * in_); }
  vec2 mo = hp - vec2(.0, -.036); float ml = max(abs(mo.y - .0035 * sin(mo.x * 330. + G * 20.)) - .0045, abs(mo.x) - .017); c = mix(c, vec3(.95), smoothstep(.0008, -.0008, ml) * in_); c = mix(c, vec3(.05, .10, .2), smoothstep(.0006, -.0002, abs(ml) - .0010) * in_); c = mix(c, c * vec3(.45, .8, 1.3) + vec3(.02, .12, .22), smoothstep(.02, -.01, length(mo * vec2(.8, 1.)) - .02) * in_ * .6); return c + snow(uv, .7); }
vec3 sceneColor(vec2 uv, inout float expo){
  float u = clamp(t / D, 0., 1.); BT = 0.; if (S == 1 || S == 5) return coneShot(uv, u); if (S == 2) return vesselShot(uv, u); if (S == 4) return headShot(uv, u);
  float ry = .75 + .75 * u, h, k = smoothstep(P[0] - .1, P[0] + .25, t); vec3 ro = vec3(0., .30, -2.35 + .3 * u), rd = normalize(vec3(uv + vec2(0., .035), 1.)); rd.yz = rot2(.13) * rd.yz; ro.xz = rot2(ry) * ro.xz; rd.xz = rot2(ry) * rd.xz; vec3 c = inBg(uv, vec3(.02, .02, .07), mix(vec3(.10, .22, .45), vec3(.50, .08, .08), k)); c = march(ro, rd, c, 6., 80, h);
  if (h > 0.) c = mix(c * vec3(.75, .95, 1.25), c * vec3(1.35, .75, .55) + vec3(.16, .02, .0) * (.6 + .4 * sin(G * 15.)), k); float nv = abs(uv.x - .02 * sin(uv.y * 22.)) ; float s = fract(-uv.y * 2.2 + G * 1.8 + .5); c += vec3(1.3, .85, .2) * smoothstep(.012, .002, nv) * smoothstep(-.12, -.17, uv.y) * (.25 + 1.6 * pow(s, 8.)) * k; return c; }
