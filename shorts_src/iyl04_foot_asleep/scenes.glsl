// Inside You Lab #4 - a foot, the squeezed nerve, and a brain that loses the signal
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

float SQ;                                     // how hard the nerve is pressed, 0..1
vec2 footMap(vec3 p){                         // side view: toes to the right, ankle up on the left
  float f = ell(p - vec3(-.42, -.30, 0.), vec3(.27, .22, .215)); f = smin(f, cap3(p, vec3(-.36, -.22, 0.), vec3(.34, -.36, .02), .165), .14); f = smin(f, ell(p - vec3(.40, -.40, .0), vec3(.27, .115, .27)), .12); f = smin(f, cap3(p, vec3(-.40, -.16, 0.), vec3(-.36, 1.5, 0.), .168 + .06 * smoothstep(.2, 1.3, p.y)), .16); f = smin(f, length((p - vec3(-.33, .06, -.15)) * vec3(1., .9, 1.)) - .075, .07); f = max(f, -(p.y + .505) * 1.);
  vec2 r = vec2(f, 1.); float to = 1e3, na = 1e3; for (int i = 0; i < 5; i++){ float k = float(i); vec3 b0 = vec3(.60 - .035 * k * k * .35, -.40 - .006 * k, -.215 + .102 * k); float rr = i == 0 ? .078 : .056 - .004 * k; vec3 b1 = b0 + vec3(i == 0 ? .155 : .125 - .012 * k, -.018, 0.); to = min(to, cap3(p, b0, b1, rr)); na = min(na, ell(p - b1 - vec3(rr * .42, rr * .62, 0.), vec3(rr * .52, rr * .38, rr * .62))); }
  r.x = smin(r.x, to, .035); return u2(r, vec2(na, 2.)); }
vec2 nerveMap(vec3 p){                        // a cable of fibres in a sheath, cut open at the right; pads press from above and below
  float w = exp(-pow((p.x + .15) / .30, 2.)) * SQ; vec3 q = p; q.y /= 1. - .62 * w; q.z /= 1. + .28 * w; float s = 1. - .62 * w; float r0 = length(q.yz); float sh = max(r0 - .30 - .006 * sin(p.x * 40.), p.x - .42); sh = max(sh, -(max(r0 - .265, .28 - p.x))); vec2 r = vec2(sh * s * .8, 3.);
  float fb = 1e3; for (int i = 0; i < 7; i++){ float a = float(i) * TAU / 6. + p.x * .5; vec2 c = i == 6 ? vec2(0.) : .172 * vec2(cos(a), sin(a)); fb = min(fb, length(q.yz - c) - .078); } r = u2(r, vec2(max(fb, max(p.x - .95, .2 - p.x)) * s * .8, 4.));
  float pad = .31 * (1. - .62 * SQ) + .012 + .55 * (1. - SQ); float y = abs(p.y) - pad; vec2 e = vec2(length(vec2(max(abs(p.x + .15) - .20, 0.), max(abs(p.z) - .42, 0.))), y - .30); float pd = length(max(vec2(e.x - .06, abs(e.y) - .22), 0.)) - .08; return u2(r, vec2(pd * .8, p.y > 0. ? 5. : 6.)); }
vec2 map(vec3 p){ return S == 3 ? brainMap(p) : (S == 2 || S == 4) ? nerveMap(p) : footMap(p); }
vec3 nrm(vec3 p, float e){ vec2 k = vec2(1., -1.); return normalize(k.xyy * map(p + k.xyy * e).x + k.yyx * map(p + k.yyx * e).x + k.yxy * map(p + k.yxy * e).x + k.xxx * map(p + k.xxx * e).x); }

vec3 matCol(float m, vec3 p, inout float gloss){ float n = n3(p * 9.), f = n3(p * 26.);
  if (S == 3){ gloss = .8; return mix(vec3(.78, .36, .36), vec3(.96, .63, .58), .5 * n + .5 * f); }
  if (m < 1.5){ gloss = .35; vec3 c = mix(vec3(.80, .47, .34), vec3(.93, .65, .50), n3(p * 5.)); c = mix(c, vec3(.92, .42, .36), smoothstep(.55, .9, p.x) * .5 + smoothstep(-.35, -.62, p.x) * .35 * smoothstep(.0, -.3, p.y)); return c * (.95 + .08 * f); }
  if (m < 2.5){ gloss = 1.2; return vec3(1., .80, .74); }
  if (m < 3.5){ gloss = .9; return mix(vec3(.78, .66, .42), vec3(.98, .88, .62), n); }
  if (m < 4.5){ gloss = 1.; float a = floor(fract(atan(p.z, p.y) / TAU) * 6.); return mix(vec3(1., .74, .20), vec3(1., .88, .42), n); }
  if (m < 5.5) return mix(vec3(.80, .78, .70), vec3(.97, .95, .88), n);
  gloss = .4; return mix(vec3(.20, .30, .58), vec3(.32, .45, .78), n); }
vec3 march(vec3 ro, vec3 rd, vec3 bg, float tmax, int steps, out float hitT){
  float d = 0.; vec2 h = vec2(0.); hitT = -1.;
  if (true){ float b = dot(ro, rd), c = dot(ro, ro) - (S == 3 ? 1.75 : 4.); float q = b * b - c; if (q < 0.) return bg; d = max(0., -b - sqrt(q)); tmax = -b + sqrt(q); }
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
  o += (S == 3 ? vec3(.35, .55, 1.) : vec3(1., .32, .25)) * fr * .55;
  return o;
}

vec3 inBg(vec2 uv, vec3 a, vec3 b){
  vec3 c = mix(a, b, smoothstep(.65, .0, length(uv * vec2(1.15, .8))));
  c *= .75 + .5 * fbm3(uv * 5. + G * .12);
  for (int i = 0; i < 16; i++){ float f = float(i); vec2 q = vec2(h11(f * 3.7) - .5, fract(h11(f * 9.1) + G * .04 * (1. + h11(f))) - .5) * vec2(.7, 1.15);
    float r = .008 + .022 * h11(f * 5.5); c += b * 1.3 * smoothstep(r, r * .55, length(uv - q)) * .35; }
  return c;
}


vec3 fuzz(vec2 uv, float k, float big){       // TV-static prickles: random dots that pop on and off
  vec3 c = vec3(0.); for (int L = 0; L < 2; L++){ float s = L == 0 ? .0135 : .021; vec2 g = uv / s + float(L) * 7.3, i = floor(g); float id = floor(G * (12. + 5. * float(L)) + h21(i) * 5.); float on = step(1. - .42 * k, h21(i + id * 3.7)); vec2 q = fract(g) - .5 - (h32(i + id).xy - .5) * .5; float d = length(q); c += mix(vec3(.55, .85, 1.3), vec3(1.4, 1.2, .5), h21(i + 9.)) * on * smoothstep(.26 * big, .08, d); } return c; }
vec3 foot(vec2 uv, float u, float mode){      // mode 0 asleep, 1 needles
  vec3 c = inBg(uv, vec3(.02, .02, .07), mode < .5 ? vec3(.10, .14, .36) : vec3(.42, .20, .05)); vec3 ro = vec3(.10, -.02 + .1 * u, -3.25 + .20 * u), rd = normalize(vec3(uv + vec2(0., .0), 1.)); float ry = -.42 + .22 * sin(G * .7), h; vec2 jit = mode * .012 * vec2(sin(G * 53.), cos(G * 47.)); ro.xy += jit; ro.xz = rot2(ry) * ro.xz; rd.xz = rot2(ry) * rd.xz; c = march(ro, rd, c, 6., 90, h);
  if (h > 0.){ vec3 p = ro + rd * h; float z = smoothstep(.55, -.10, p.y); if (mode < .5){ float k = smoothstep(.0, .5, t); float g = dot(c, vec3(.35, .5, .15)); c = mix(c, vec3(.55, .66, .95) * g * 1.1, z * .75 * k); c += fuzz(uv, k * z, 1.) * z * .8; }
    else { c = mix(c, c * vec3(1.35, .75, .55), z * .6); c += fuzz(uv, 1., 1.25) * z * vec3(1.2, .9, .45); } }
  if (mode > .5) for (int i = 0; i < 24; i++){ float f = float(i), ph = G * (2.2 + h11(f)) + h11(f * 3.) * 7., id = floor(ph), a = fract(ph); vec2 e = vec2(mix(-.17, .22, h11(f * 1.9 + id)), -.105 + .05 * h11(f * 5. + id)); float an = mix(.15, 3.0, h11(f * 7. + id * 1.3)); if (i % 3 == 0) { an = -an * .9; e.y = -.165; } vec2 dr = vec2(cos(an), sin(an)); float s = mix(.10, .022, easeOut(a * 2.5)); vec2 p0 = e + dr * s, p1 = p0 + dr * .060; float l = clamp(dot(uv - p0, dr) / .060, 0., 1.); float dd = length(uv - mix(p0, p1, l)) - mix(.0005, .0024, l); c = mix(c, mix(vec3(.65, .72, .85), vec3(1.2), l), smoothstep(.0012, -.0004, dd) * smoothstep(0., .15, a) * smoothstep(1., .8, a)); }
  return c; }
vec3 nerve(vec2 uv, float u, bool wake){
  SQ = wake ? 1. - ease((t - P[0]) / .35) : ease((t - P[0] + .25) / .4); vec3 bg = inBg(uv, vec3(.05, .015, .03), vec3(.30, .07, .11)); vec3 ro = vec3(.06, .22, -2.85 + .2 * u), rd = normalize(vec3(uv + vec2(0., -.005 + .06), 1.)); rd.yz = rot2(.085) * rd.yz; float ry = .42 + .10 * sin(G * .6), h; ro.xz = rot2(ry) * ro.xz; rd.xz = rot2(ry) * rd.xz; vec3 c = march(ro, rd, bg, 7., 100, h);
  if (h > 0.){ vec3 p = ro + rd * h; float m = map(p).y; if (m > 2.5 && m < 4.5){ float lk = wake ? 1. - SQ : 0.; float id = floor(fract((atan(p.z, p.y) - p.x * .5) / TAU + 1. / 12.) * 6.);
      if (!wake || SQ > .5){ float x = fract(p.x * .9 - G * 1.5); float ps = smoothstep(.80, .97, x) * smoothstep(1., .975, x); float bl = mix(1., smoothstep(-.10, -.32, p.x), SQ); c += vec3(.35, .85, 1.5) * ps * bl * 1.4; if (!wake) c *= mix(1., mix(.55, 1., smoothstep(.15, -.35, p.x)), SQ); }
      if (wake){ float cell = floor(p.x * 7. + id * 2.3); float fl = step(.55, h11(cell * 3.1 + id * 17. + floor(G * 11.) * 5.7)); c += mix(vec3(1.5, .55, .10), vec3(1.5, 1.2, .35), h11(cell + id)) * fl * (1. - SQ) * 1.1; } } }
  if (wake) for (int i = 0; i < 26; i++){ float f = float(i), ph = G * (2.4 + h11(f)) + f * .37, id = floor(ph), a = fract(ph); vec2 p = vec2((h11(f * 3. + id) - .5) * .46, .0 + (h11(f * 5. + id) - .5) * .12); p += vec2(h11(f + id) - .5, h11(f * 2. + id) - .5) * .30 * a; c += vec3(1.5, .85, .25) * (smoothstep(.0046, .0015, length(uv - p)) + .3 * exp(-length(uv - p) / .008)) * (1. - a) * (1. - SQ); }
  return c; }
vec3 sceneColor(vec2 uv, inout float expo){
  float u = clamp(t / D, 0., 1.); BT = 0.; SQ = 0.;
  if (S == 1) return foot(uv, u, 0.); if (S == 2) return nerve(uv, u, false); if (S == 4) return nerve(uv, u, true); if (S == 5) return foot(uv, u, 1.); 
  float ry = .75 + .45 * u, h; vec3 ro = vec3(0., .30, -2.35 + .3 * u), rd = normalize(vec3(uv + vec2(0., .035), 1.)); rd.yz = rot2(.13) * rd.yz; ro.xz = rot2(ry) * ro.xz; rd.xz = rot2(ry) * rd.xz; float k = smoothstep(P[0] - .3, P[0] + .15, t); vec3 col = inBg(uv, vec3(.012, .02, .07), vec3(.07, .12, .34)); col = march(ro, rd, col, 6., 80, h);
  if (h > 0.){ float g = dot(col, vec3(.35, .5, .15)); col = mix(col, vec3(.50, .62, .95) * g * .60, k); col += fuzz(uv, k * .35, .8) * k * .30; }
  float x = -abs(uv.y + .30) ; float cx = fract(G * 1.2); float on = 1. - k; vec2 q = uv - vec2(mix(-.06, .0, cx), mix(-.52, -.20, cx)); col += vec3(.4, .9, 1.5) * (exp(-length(q) / .012)) * on * 1.2; return col;
}
