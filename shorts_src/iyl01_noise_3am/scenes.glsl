// Inside You Lab #1 - ray-marched organs
float BT;                                     // heartbeat pulse 0..1
float n3(vec3 p){ vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
  float a = dot(i, vec3(1., 57., 113.));
  vec4 k = vec4(h11(a), h11(a + 1.), h11(a + 57.), h11(a + 58.)), l = vec4(h11(a + 113.), h11(a + 114.), h11(a + 170.), h11(a + 171.));
  vec4 m = mix(k, l, f.z); vec2 q = mix(m.xy, m.zw, f.y); return mix(q.x, q.y, f.x); }
float ell(vec3 p, vec3 r){ float a = length(p / r), b = length(p / (r * r)); return a * (a - 1.) / max(b, 1e-4); }
float cap3(vec3 p, vec3 a, vec3 b, float r){ vec3 q = p - a, e = b - a; return length(q - e * clamp(dot(q, e) / dot(e, e), 0., 1.)) - r; }
vec2 u2(vec2 a, vec2 b){ return a.x < b.x ? a : b; }

// materials: 1 muscle, 2 artery, 3 vein, 4 brain, 5 kidney, 6 gland, 7 blood cell, 8 vessel wall
vec2 heartMap(vec3 p){
  p /= 1. + .075 * BT;
  p.xy = rot2(-.42) * p.xy;
  float s = mix(1., 1.75, smoothstep(.15, -.62, p.y));
  float v = ell(vec3(p.x * s, p.y + .12, p.z * s), vec3(.38, .50, .35)) / 1.75;
  v = smin(v, length(p - vec3(-.24, .26, .05)) - .20, .08);
  v = smin(v, length(p - vec3(.24, .28, -.05)) - .18, .08);
  v += .012 * sin(p.y * 17. + p.x * 11.) * sin(p.z * 13. + p.x * 7.);
  vec2 r = vec2(v, 1.);
  vec3 q = p - vec3(.0, .56, -.02);
  float ar = q.y > 0. ? length(vec2(length(q.xy) - .17, q.z)) - .078 : cap3(p, vec3(-.17, .56, -.02), vec3(-.05, .2, .02), .078);
  ar = min(ar, cap3(p, vec3(.17, .56, -.02), vec3(.19, .3, -.2), .07));
  for (int i = 0; i < 3; i++){ float x = -.08 + .08 * float(i); ar = smin(ar, cap3(p, vec3(x, .70, -.02), vec3(x * 1.5, .96, -.02), .03), .03); }
  r = u2(r, vec2(ar, 2.));
  r = u2(r, vec2(min(cap3(p, vec3(.02, .15, .24), vec3(.13, .52, .13), .082), cap3(p, vec3(.13, .52, .13), vec3(.44, .60, .0), .062)), 3.));
  r = u2(r, vec2(cap3(p, vec3(-.33, .25, -.02), vec3(-.33, .95, -.05), .07), 3.));
  return r;
}
vec2 brainMap(vec3 p){
  float d = ell(p - vec3(0., .05, 0.), vec3(.43, .37, .53));
  vec3 w = p * 1.; float f = sin(w.x * 21. + 2.4 * sin(w.y * 14.) + 2. * sin(w.z * 15.)) * .5 + sin(w.z * 23. + 2.4 * sin(w.x * 15. + 1.) + 2.1 * sin(w.y * 17.)) * .5;
  d -= .030 * (1. - 1.9 * exp(-abs(f) * 5.));
  d = -smin(-d, abs(p.x) - .012 + .05 * smoothstep(.1, -.2, p.y), .03);
  float c = ell(p - vec3(0., -.25, -.30), vec3(.25, .14, .19)) - .008 * sin(p.y * 90.);
  c = smin(c, cap3(p, vec3(0., -.18, -.1), vec3(0., -.72, -.2), .075), .05);
  return vec2(min(d, c), 4.);
}
vec2 kidneyMap(vec3 p){
  float sx = sign(p.x); vec3 q = vec3(abs(p.x) - .37, p.y + .04, p.z);
  float k = ell(q, vec3(.225, .36, .19)); k = -smin(-k, length(q - vec3(-.27, 0., 0.)) - .15, .07);
  vec2 r = vec2(k, 5.);
  vec3 g = q - vec3(-.05, .40, 0.); g.xy = rot2(.35) * g.xy;
  float gl = ell(g, vec3(.17, .10, .10) * (1. + .10 * BT)) - .008 * sin(g.x * 45.) * sin(g.z * 40.);
  r = u2(r, vec2(gl, 6.));
  r = u2(r, vec2(min(cap3(p, vec3(.075, -1.3, -.05), vec3(.075, 1.3, -.05), .062), cap3(vec3(abs(p.x), p.yz), vec3(.05, .05, -.05), vec3(.27, -.02, 0.), .035)), 2.));
  r = u2(r, vec2(min(cap3(p, vec3(-.085, -1.3, 0.), vec3(-.085, 1.3, 0.), .07), cap3(vec3(abs(p.x), p.yz), vec3(.06, -.10, .02), vec3(.27, -.07, .02), .038)), 3.));
  return r;
}
float cellD(vec3 q){ float r = length(q.xz); float th = .032 + .042 * smoothstep(.02, .17, r); return length(vec2(max(r - .17, 0.), q.y)) - th * smoothstep(.30, .15, r) - .004; }
vec2 bloodMap(vec3 p){
  float ang = atan(p.y, p.x);
  float wall = 1.02 + .05 * sin(ang * 5. + p.z * 1.4) + .035 * sin(p.z * 3.1) - .05 * BT - length(p.xy);
  vec2 r = vec2(wall * .8, 8.);
  float zz = p.z - G * 3.4, L = .62, id = floor(zz / L);
  for (int j = 0; j < 2; j++){
    float h = id * 7.31 + float(j) * 3.7, a = TAU * h11(h) + float(j) * 3.14, rr = .30 + .42 * h11(h + 1.7);
    vec3 q = vec3(p.xy - rr * vec2(cos(a), sin(a)), mod(zz, L) - L * .5);
    float t1 = G * (1. + h11(h + 5.)) + h * 3.; q.yz = rot2(t1) * q.yz; q.xy = rot2(t1 * .7 + h) * q.xy;
    r = u2(r, vec2(cellD(q) * .7, 7.));
  }
  r.x = min(r.x, L * .5 - abs(mod(zz, L) - L * .5) + .09);   // never step past a neighbour's cell
  return r;
}
vec2 map(vec3 p){ return S == 2 ? brainMap(p) : S == 3 ? kidneyMap(p) : S == 4 ? heartMap(p) : bloodMap(p); }
vec3 nrm(vec3 p, float e){ vec2 k = vec2(1., -1.); return normalize(k.xyy * map(p + k.xyy * e).x + k.yyx * map(p + k.yyx * e).x + k.yxy * map(p + k.yxy * e).x + k.xxx * map(p + k.xxx * e).x); }

vec3 matCol(float m, vec3 p, inout float gloss){
  float n = n3(p * 9.), f = n3(p * 26.);
  if (m < 1.5){ vec3 c = mix(vec3(.42, .035, .035), vec3(.80, .13, .09), n);
    float v = abs(n3(p * vec3(5., 4., 5.) + 3.) - .5); c = mix(c, vec3(.90, .42, .25), smoothstep(.66, .9, n) * .35);
    return mix(vec3(.30, .01, .06), c, smoothstep(-.01, .03, v)); }
  if (m < 2.5) return mix(vec3(.75, .05, .05), vec3(.95, .16, .11), n);
  if (m < 3.5) return mix(vec3(.10, .15, .48), vec3(.20, .30, .75), n);
  if (m < 4.5){ gloss = .8; return mix(vec3(.78, .36, .36), vec3(.96, .63, .58), .5 * n + .5 * f); }
  if (m < 5.5) return mix(vec3(.38, .07, .06), vec3(.62, .16, .11), n);
  if (m < 6.5) return mix(vec3(.95, .58, .10), vec3(1., .80, .30), f);
  if (m < 7.5){ gloss = .8; return vec3(.86, .05, .045); }
  gloss = .5; return mix(vec3(.45, .05, .06), vec3(.78, .17, .15), n);
}

vec3 march(vec3 ro, vec3 rd, vec3 bg, float tmax, int steps, out float hitT){
  float d = 0.; vec2 h = vec2(0.); hitT = -1.;
  if (S != 5){ float b = dot(ro, rd), c = dot(ro, ro) - 1.75; float q = b * b - c; if (q < 0.) return bg; d = max(0., -b - sqrt(q)); tmax = -b + sqrt(q); }
  for (int i = 0; i < steps; i++){ h = map(ro + rd * d); if (h.x < .0014 * (1. + d) || d > tmax) break; d += h.x * .85; }
  if (d > tmax) return bg;
  hitT = d; vec3 p = ro + rd * d, n = nrm(p, .0025);
  float gl = 1.; vec3 q = p; if (S == 5) q.z -= h.y > 7.5 ? 0. : G * 3.4;
  vec3 c = matCol(h.y, q, gl);
  vec3 l = S == 5 ? normalize(ro + vec3(.2, .3, .3) - p) : normalize(vec3(-.55, .75, -.75));
  float df = max(dot(n, l), 0.), fr = pow(1. - max(dot(n, -rd), 0.), 3.);
  float ao = clamp(map(p + n * .07).x / .07, 0., 1.);
  vec3 hv = normalize(l - rd);
  vec3 o = c * (.16 + 1.05 * df) * mix(.35, 1., ao);
  o += c * vec3(1., .35, .25) * .22 * pow(clamp(1. + dot(n, l), 0., 1.), 2.) * ao;                 // soft light under the skin
  o += vec3(1., .93, .88) * (pow(max(dot(n, hv), 0.), 70.) * .85 + pow(max(dot(n, hv), 0.), 14.) * .13) * gl * ao;
  o += (S == 2 ? vec3(.35, .55, 1.) : vec3(1., .32, .25)) * fr * .55;
  return o;
}

vec3 inBg(vec2 uv, vec3 a, vec3 b){
  vec3 c = mix(a, b, smoothstep(.65, .0, length(uv * vec2(1.15, .8))));
  c *= .75 + .5 * fbm3(uv * 5. + G * .12);
  for (int i = 0; i < 16; i++){ float f = float(i); vec2 q = vec2(h11(f * 3.7) - .5, fract(h11(f * 9.1) + G * .04 * (1. + h11(f))) - .5) * vec2(.7, 1.15);
    float r = .008 + .022 * h11(f * 5.5); c += b * 1.3 * smoothstep(r, r * .55, length(uv - q)) * .35; }
  return c;
}

vec3 eye(vec2 uv, float open){
  vec2 p = uv - vec2(.0, -.005) + .003 * vec2(sin(G * 9.), cos(G * 7.));
  vec2 ip = p; float r = length(ip), a = atan(ip.y, ip.x);
  float R = .175, pr = mix(.040, .128, open) + .003 * sin(G * 8.);
  vec3 sk = mix(vec3(.17, .085, .07), vec3(.42, .24, .19), fbm3(uv * vec2(9., 16.)) * smoothstep(.55, .05, abs(uv.y)));
  sk *= .86 + .28 * fbm3(rot2(.6) * uv * vec2(34., 46.));
  vec3 wh = mix(vec3(.93, .87, .84), vec3(.60, .38, .36), smoothstep(.12, .36, length(p * vec2(1., 1.35))));
  float ve = abs(fbm3(p * vec2(17., 24.) + 4.) - .47); wh = mix(wh, vec3(.80, .13, .12), smoothstep(.02, .0, ve) * smoothstep(.17, .30, r) * .7);
  float t1 = (r - pr) / (R - pr), fb = fbm3(vec2(a * 9., r * 9.)) , f2 = vnoise(vec2(a * 34., r * 7.));
  vec3 ir = mix(vec3(.05, .28, .40), vec3(.35, .78, .80), pow(.5 * fb + .55 * f2, 1.3) * 1.25);
  ir = mix(ir, vec3(.95, .62, .20), smoothstep(.42, .0, t1) * (.45 + .5 * f2));
  ir *= smoothstep(1.02, .78, t1) * .85 + .15;
  vec3 c = mix(wh, ir, smoothstep(R + .004, R - .006, r));
  c = mix(c, vec3(.004), smoothstep(pr + .004, pr - .004, r));
  // a doorway with somebody in it, mirrored in the pupil
  vec2 dq = p - vec2(.0, .004); float dr = sdBox(dq, vec2(.030, .055)); float who = min(length(dq - vec2(.0, .012)) - .010, sdBox(dq - vec2(0., -.027), vec2(.011, .026)) - .004);
  c = mix(c, vec3(.95, .66, .30) * .8, fill(dr) * smoothstep(-.012, .004, who) * open * step(r, pr));
  c += vec3(1.) * (smoothstep(.030, .020, length((p - vec2(-.062, .075)) * vec2(1., .8))) * .95 + smoothstep(.012, .006, length(p - vec2(.066, -.070))) * .5);
  float up = .150 + .045 * open - 1.35 * p.x * p.x, lo = -.135 - .03 * open + 1.2 * p.x * p.x;
  c *= mix(.35, 1., smoothstep(.0, .07, up - p.y)) * mix(.7, 1., smoothstep(.0, .04, p.y - lo));
  float in_ = min(up - p.y, p.y - lo);
  vec3 o = mix(sk, c, smoothstep(-.002, .003, in_));
  o = mix(o, vec3(.55, .27, .24), smoothstep(.013, .0, abs(in_ + .007)) * .8);
  for (int i = 0; i < 26; i++){ float x = -.27 + .0216 * float(i), y = .150 + .045 * open - 1.35 * x * x; vec2 b = vec2(x, y + .006), e = b + vec2(x * .30 + .01 * sin(float(i) * 5.), .062 + .012 * h11(float(i)));
    vec2 q = p - b, v = e - b; float h = clamp(dot(q, v) / dot(v, v), 0., 1.); o = mix(o, vec3(.015), smoothstep(.0045 * (1. - h) + .0012, .0, length(q - v * h))); }
  return o * mix(1.15, .55, smoothstep(.10, .55, length(uv)));
}

vec3 cat(vec2 uv, float k){
  vec3 c = mix(vec3(.012, .018, .045), vec3(.05, .08, .17), smoothstep(.5, -.3, uv.y));
  float win = sdBox(uv - vec2(.12, .12), vec2(.12, .16)); c = mix(c, vec3(.13, .22, .44) + .25 * exp(-length(uv - vec2(.16, .17)) / .05), fill(win));
  c = mix(c, vec3(.02, .03, .07), fill(min(abs(win) - .006, max(win, min(abs(uv.x - .12), abs(uv.y - .12)) - .004))));
  c = mix(c, vec3(.06, .045, .06), step(uv.y, -.235));
  vec2 p = uv - vec2(-.015, -.045 + .006 * sin(G * 2.)); float ax = abs(p.x);
  float hd = length(p * vec2(.92, 1.05)) - .100;
  vec2 q = vec2(ax - .062, p.y - .085); q = rot2(.30) * q; float ear = max(abs(q.x) * 1.7 + q.y - .062, -q.y - .05) * .55;
  float bd = length((p - vec2(0., -.215)) / vec2(.118, .155)) - 1.; bd *= .115;
  float tl = abs(length(p - vec2(.13, -.20)) - .085 - .01 * sin(G * 3.)) - .016; tl = max(tl, -(p.x - .10));
  float d = smin(min(hd, ear), bd, .03); d = min(d, tl);
  c = mix(c, vec3(.012, .011, .017), fill(d)); c += vec3(.25, .40, .85) * exp(-abs(d) / .006) * .5 * smoothstep(-.03, .12, p.x + .3 * p.y);
  float op = clamp(k * 1.2, 0., 1.);
  vec2 e = vec2(ax - .042, p.y - .008); float ed = length(e / vec2(1., max(.06, .85 * op))) - .0245;
  float gl = .25 + .75 * k; c = mix(c, mix(vec3(.60, .95, .20), vec3(1., .85, .15), length(e) * 35.) * 1.25, fill(ed));
  c = mix(c, vec3(.01), fill(length(e / vec2(.42, 1.)) - .0185) * step(.3, op)); c += vec3(.7, 1., .25) * exp(-max(ed, 0.) / .022) * .30 * gl;
  c += vec3(1.) * smoothstep(.005, .003, length(e - vec2(-.006, .009))) * op;
  c = mix(c, vec3(.65, .30, .32), fill(max(ax * 1.1 - (p.y + .050), p.y + .034) * .7));
  for (int i = -1; i < 2; i++){ vec2 a = vec2(.022, -.045), b = vec2(.125, -.045 + .02 * float(i)); vec2 v = vec2(ax, p.y) - a, w = b - a; float h = clamp(dot(v, w) / dot(w, w), 0., 1.); c += vec3(.5, .55, .7) * smoothstep(.0016, .0, length(v - w * h)) * .5; }
  return c;
}

vec3 sceneColor(vec2 uv, inout float expo){
  float u = clamp(t / D, 0., 1.), bps = S < 3 ? 1.25 : S == 3 ? 1.6 : 2.3, ph = fract(G * bps);
  BT = exp(-ph * 7.) + .55 * exp(-fract(ph - .27 + 1.) * 9.) * step(.27, ph);
  if (S == 1) return eye(uv * (1. - .10 * ease(u)), clamp(smoothstep(P[0] - .10, P[0] + .22, t) + .10 * sin(t * 5.) * step(t, P[0]), 0., 1.));
  if (S == 6) return cat(uv * (1.12 - .16 * ease(u)), smoothstep(P[0] - .35, P[0], t) * .8 + .2);
  vec3 col; float h;
  if (S == 5){
    vec3 ro = vec3(.12 * sin(G * 1.1), .10 * cos(G * .9), 0.), rd = normalize(vec3(rot2(.25 * sin(G * .7)) * uv, .52));
    col = march(ro, rd, vec3(.16, .008, .012), 9., 110, h);
    col = mix(col, vec3(.20, .012, .014), h < 0. ? 1. : 1. - exp(-h * .22));
    return col * 1.25;
  }
  float ry = S == 2 ? .75 + .55 * u : S == 3 ? .22 * sin(G * .8) : -.25 + .55 * u;
  float dist = S == 2 ? 2.35 - .35 * u : S == 3 ? 2.75 - .45 * u : 3.15 - .35 * u;
  vec3 ro = vec3(0., S == 2 ? .30 : .05, -dist), rd = normalize(vec3(uv + vec2(0., S == 4 ? .05 : S == 2 ? .035 : .055), 1.));
  if (S == 2){ rd.yz = rot2(.13) * rd.yz; }
  ro.xz = rot2(ry) * ro.xz; rd.xz = rot2(ry) * rd.xz;
  col = inBg(uv, S == 2 ? vec3(.012, .02, .07) : vec3(.05, .006, .012), S == 2 ? vec3(.07, .12, .34) : vec3(.33, .05, .05));
  col = march(ro, rd, col, 6., 80, h);
  if (S == 2){                                   // the alarm deep inside the brain
    float k = smoothstep(P[0] - .06, P[0] + .05, t), f = k * (.65 + .35 * sin(t * 26.));
    vec2 q = uv - vec2(.005, -.035); col = mix(col, col * vec3(1.05, .45, .45), k * .55);
    col += vec3(1., .16, .08) * (exp(-length(q) / .045) * 1.5 + exp(-length(q) / .16) * .5) * f;
    float w = fract(t * 1.7); col += vec3(1., .25, .15) * smoothstep(.007, .0, abs(length(q) - .33 * w)) * (1. - w) * k;
  }
  if (S == 3){                                   // adrenaline drops leaving the glands
    float k = smoothstep(P[0] - .05, P[0] + .15, t);
    for (int i = 0; i < 44; i++){ float f = float(i), s = h11(f * 2.3) < .5 ? -1. : 1., a = fract(t * (.55 + .35 * h11(f)) + h11(f * 7.7));
      vec2 g = vec2(s * (.115 + .03 * h11(f * 3.)), .092), m = vec2(s * .028, .05 - .1 * h11(f * 5.)), e = vec2(s * .025 * h11(f * 6.), .34 * (h11(f * 8.) < .5 ? -1. : 1.) - .06);
      vec2 b = mix(mix(g, m, a), mix(m, e, a), a); float r = length(uv - b); col += vec3(1., .72, .15) * (smoothstep(.0062, .003, r) + exp(-r / .010) * .45) * k * smoothstep(0., .1, a); }
  }
  return col;
}
