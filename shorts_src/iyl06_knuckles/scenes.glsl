// Inside You Lab #6 - a finger joint in 3D (two bones, cartilage, a capsule of fluid), the bubble, and a hand
float BT;                                     // heartbeat pulse 0..1
float n3(vec3 p){ vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
  float a = dot(i, vec3(1., 57., 113.));
  vec4 k = vec4(h11(a), h11(a + 1.), h11(a + 57.), h11(a + 58.)), l = vec4(h11(a + 113.), h11(a + 114.), h11(a + 170.), h11(a + 171.));
  vec4 m = mix(k, l, f.z); vec2 q = mix(m.xy, m.zw, f.y); return mix(q.x, q.y, f.x); }
float ell(vec3 p, vec3 r){ float a = length(p / r), b = length(p / (r * r)); return a * (a - 1.) / max(b, 1e-4); }
float cap3(vec3 p, vec3 a, vec3 b, float r){ vec3 q = p - a, e = b - a; return length(q - e * clamp(dot(q, e) / dot(e, e), 0., 1.)) - r; }
vec2 u2(vec2 a, vec2 b){ return a.x < b.x ? a : b; }

float GAP, BUB;
float boneD(vec3 p, float dir){                  // a finger bone: shaft and a wide, two-lobed end at the joint
  p.y *= dir; float sh = length(p.xz * vec2(1., 1.08)) - mix(.155, .235, smoothstep(.9, .05, p.y)) - .035 * smoothstep(1.0, 1.7, p.y); float b = max(sh, p.y - 1.9); float hd = dir > 0. ? smin(ell(p - vec3(-.125, .10, 0.), vec3(.185, .20, .245)), ell(p - vec3(.125, .10, 0.), vec3(.185, .20, .245)), .07) : ell(p - vec3(0., .10, 0.), vec3(.31, .17, .26)); return smin(max(b, -p.y + .05), hd, .10) + .006 * n3(p * 14.); }
vec2 map(vec3 p){
  float g = .5 * GAP; vec2 r = vec2(boneD(p - vec3(0., .13 + g, 0.), 1.), 1.); r = u2(r, vec2(boneD(p + vec3(0., .13 + g, 0.), -1.), 1.));
  float c1 = max(r.x - .028, abs(p.y) - .20 - g); r = u2(r, vec2(c1 + .004, 2.)); vec3 q = p; q.y /= 1. + 0.; for (int i = 0; i < 5; i++){ float f = float(i) * 1.256 + .3; vec3 a = vec3(cos(f) * .30, .42 + g, sin(f) * .25), b = vec3(cos(f + .1) * .30, -.42 - g, sin(f + .1) * .25); if (sin(f) < -.35) continue; r = u2(r, vec2(cap3(p, a, b, .040), 3.)); }
  if (BUB > .01){ float bb = 1e3; for (int i = 0; i < 6; i++){ float f = float(i); vec3 c = vec3((h11(f * 3.1) - .5) * .42, (h11(f * 5.7) - .5) * .10, -.16 - .10 * h11(f)); bb = min(bb, length(p - c) - (.045 + .055 * h11(f * 7.)) * BUB); } r = u2(r, vec2(bb, 4.)); } return r; }
vec3 nrm(vec3 p, float e){ vec2 k = vec2(1., -1.); return normalize(k.xyy * map(p + k.xyy * e).x + k.yyx * map(p + k.yyx * e).x + k.yxy * map(p + k.yxy * e).x + k.xxx * map(p + k.xxx * e).x); }

vec3 matCol(float m, vec3 p, inout float gloss){ float n = n3(p * 9.), f = n3(p * 30.); if (m < 1.5){ gloss = .35; return mix(vec3(.72, .62, .46), vec3(.98, .92, .80), .55 * n + .45 * f); } if (m < 2.5){ gloss = 1.2; return mix(vec3(.45, .70, .85), vec3(.75, .93, 1.), n); } if (m < 3.5){ gloss = .6; return mix(vec3(.78, .30, .28), vec3(.95, .55, .48), n3(p * vec3(40., 3., 40.))); } gloss = 2.2; return vec3(.55, .92, 1.1); }
vec3 march(vec3 ro, vec3 rd, vec3 bg, float tmax, int steps, out float hitT){
  float d = 0.; vec2 h = vec2(0.); hitT = -1.;
  { float b = dot(ro, rd), c = dot(ro, ro) - 2.6; float q = b * b - c; if (q < 0.) return bg; d = max(0., -b - sqrt(q)); tmax = -b + sqrt(q); }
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


vec3 joint(vec2 uv, float u, float on, float zoom){
  vec3 bg = inBg(uv, vec3(.02, .04, .09), mix(vec3(.09, .22, .38), vec3(.42, .10, .10), on * .7)); float ry = -.45 + .55 * sin(G * .7), h; vec3 ro = vec3(0., .02, zoom), rd = normalize(vec3(uv + vec2(0., -.03), 1.)); ro.xz = rot2(ry) * ro.xz; rd.xz = rot2(ry) * rd.xz; rd.xy = rot2(.10) * rd.xy; vec3 c = march(ro, rd, bg, 6., 110, h); if (h < 0.) c = bg;
  float cap = exp(-pow(length((uv - vec2(0., .03)) * vec2(1., 1.25)) / .125, 4.)); c = mix(c, c * vec3(.80, 1., 1.12) + vec3(.03, .13, .20), cap * .55); float rim = smoothstep(.010, .0, abs(length((uv - vec2(0., .03)) * vec2(1., 1.25)) - .135 - .004 * sin(atan(uv.y, uv.x) * 5. + G * 2.))); return c + vec3(.35, .80, 1.) * rim * .40; }
// close-up between the two cartilage walls: the fluid is stretched (P[0]) and gas pops out of it
vec3 fluidShot(vec2 uv, float u){
  float pull = smoothstep(0., max(P[0], .3), t), pop = clamp((t - P[0]) / .30, 0., 1.); float hw = mix(.085, .215, pull * .55 + .45 * easeOut(pop)); float y = uv.y - .03; float wv = .010 * sin(uv.x * 13. + 1.) + .035 * uv.x * uv.x * 8.; float d = abs(y) - hw - wv; vec3 fl = mix(vec3(.05, .30, .48), vec3(.02, .12, .26), smoothstep(0., .28, abs(y))) * (.75 + .5 * fbm3(vec2(uv.x * 5., uv.y * 5. - G * .15))); fl += vec3(.3, .9, 1.2) * pow(vnoise(vec2(uv.x * 40., uv.y * 5. + G * .3)), 4.) * pull * (1. - pop) * .8; vec3 c = fl;
  for (int i = 0; i < 26; i++){ float f = float(i); float gr = easeOut(clamp((t - P[0] - .16 * h11(f * 9.)) / .35, 0., 1.)); vec2 o = vec2((h11(f * 3.1) - .5) * .56, .03 + (h11(f * 5.3) - .5) * .20 + .006 * sin(G * 3. + f)); float r = (f < 1. ? .098 : .010 + .034 * pow(h11(f * 7.7), 2.)) * gr; if (f < 1.) o = vec2(0., .03); if (r < .001) continue; vec2 p = (uv - o) / r; float e = length(p); if (e < 1.05){ vec3 b = c * 1.15 + vec3(.08, .28, .36) * pow(e, 5.) * 2.2; b += vec3(1.) * smoothstep(.22, .06, length(p - vec2(-.38, .42))) * .95; b += vec3(.6, .9, 1.) * smoothstep(.35, .0, abs(length(p - vec2(.05, -.05)) - .80)) * smoothstep(.2, -.5, p.y + p.x * .3) * .35; c = mix(c, b, smoothstep(1. + px / r, 1. - px / r, e)); } }
  float sh = t - P[0]; if (sh > 0.) c += vec3(.6, 1., 1.3) * (smoothstep(.014, .0, abs(length(uv - vec2(0., .03)) - sh * 1.1)) + exp(-length(uv - vec2(0., .03)) / .12)) * exp(-sh * 5.);
  vec3 ca = mix(vec3(.55, .74, .84), vec3(.86, .95, 1.), smoothstep(.09, .0, d)) * (.85 + .25 * vnoise(uv * 60.)); ca = mix(ca, mix(vec3(.62, .50, .36), vec3(.95, .87, .72), fbm3(uv * 22.)), smoothstep(.055, .075, d)); vec2 ce = uv * vec2(34., 34.); float cl = length(fract(ce + .5 * mod(floor(ce.yx), 2.)) - .5); ca *= mix(.80, 1., smoothstep(.10, .20, cl)); return mix(c, ca * mix(.55, 1., smoothstep(0., .012, d)), smoothstep(-.0015, .0015, d)); }
vec3 fistShot(vec2 uv, float u){                    // a glowing hand, joints flash one after the other
  vec3 c = inBg(uv, vec3(.02, .04, .10), vec3(.08, .22, .42)); vec2 p = (uv - vec2(0., -.05)) / .40; float d = sdBox(p - vec2(0., -.20), vec2(.20, .20)) - .09; float J = 0.; float sh = 0.; float bn = 1e3; for (int i = 0; i < 4; i++){ float f = float(i); float x = -.225 + .150 * f; float L = i == 0 ? .42 : i == 1 ? .56 : i == 2 ? .60 : .52; float an = (f - 1.5) * .09; vec2 a = vec2(x, .08), b = a + vec2(sin(an), cos(an)) * L; float r = .066; d = smin(d, sdCapsule(p, a, b, r), .025); vec2 k = mix(a, b, .06), k2 = mix(a, b, .46), k3 = mix(a, b, .76); bn = min(bn, min(sdSeg(p, k + (k2 - k) * .13, k2 - (k2 - k) * .13) - .020, min(sdSeg(p, k2 + (k3 - k2) * .18, k3 - (k3 - k2) * .18) - .017, sdSeg(p, k3 + (b - k3) * .2, b) - .014))); bn = min(bn, sdSeg(p, a - vec2(0., .04), vec2(x * .62, -.40)) - .019); float on = exp(-abs(t - .15 - f * .24) * 5.) + .25; J += (exp(-length(p - k) / .035) + .5 * exp(-length(p - k2) / .028)) * on; sh += smoothstep(.02, .0, abs(length(p - k) - max(t - .15 - f * .24, 0.) * .7)) * exp(-max(t - .15 - f * .24, 0.) * 5.) * step(.15 + f * .24, t); }
  d = smin(d, sdCapsule(p, vec2(.24, -.24), vec2(.47, .10), .070), .06); bn = min(bn, min(sdSeg(p, vec2(.20, -.30), vec2(.33, -.10)) - .021, sdSeg(p, vec2(.355, -.065), vec2(.455, .085)) - .017)); d = smin(d, sdBox(p - vec2(0., -.70), vec2(.15, .30)) - .05, .10); float D_ = d * .40; vec3 sk = mix(vec3(.08, .30, .55), vec3(.30, .72, 1.), smoothstep(-.0, -.030, D_) * -.6 + 1.) * .62; c += vec3(.2, .6, 1.) * exp(-max(D_, 0.) / .02) * .35; c = mix(c, sk, fill(D_) * .85); c = mix(c, vec3(.95, .93, .85), fill(max(bn * .40, D_)) * .92); return c + vec3(1.5, .75, .15) * J * 1.2 + vec3(1., .8, .4) * sh; }
vec3 clockShot(vec2 uv, float u){                    // the gas slowly goes back into the fluid while the clock runs
  GAP = .12 * (1. - u); BUB = 1. - ease(u); vec3 c = joint(uv, u, 0., -3.0) * .75; vec2 p = (uv - vec2(0., -.255)) / .072; float d = length(p), w = px / .072; c = mix(c, vec3(.96), smoothstep(1. + w, 1. - w, d)); float a = atan(p.x, p.y); c = mix(c, vec3(.20, .75, .95), smoothstep(.92 + w, .92 - w, d) * step(mod(a + TAU, TAU), u * TAU * .333)); c = mix(c, vec3(.08), smoothstep(.06, .04, abs(d - .97))); c = mix(c, vec3(.08), step(.80, d) * step(d, .92) * step(abs(fract(a / TAU * 12. + .5) - .5), .06)); float an = u * TAU * .333; c = mix(c, vec3(.85, .1, .1), smoothstep(w, -w, sdSeg(p, vec2(0.), vec2(sin(an), cos(an)) * .74) - .045)); return c; }
vec3 sceneColor(vec2 uv, inout float expo){
  float u = clamp(t / D, 0., 1.); BT = 0.; GAP = 0.; BUB = 0.;
  if (S == 1){ float k = t - P[0]; GAP = .15 * smoothstep(-.10, .02, k); BUB = easeOut(k / .22); vec3 c = joint(uv, u, smoothstep(0., .1, k) * exp(-max(k, 0.) * 1.6), mix(-3.25, -2.65, ease(u))); if (k > 0.) c += vec3(1., .85, .5) * (smoothstep(.012, .0, abs(length(uv - vec2(0., .03)) - k * 1.0)) * .9 + exp(-length(uv - vec2(0., .03)) / .10) * .9) * exp(-k * 5.); return c; }
  if (S == 2) return fluidShot(uv, u); if (S == 3) return fistShot(uv, u); if (S == 4) return clockShot(uv, u);
  GAP = .02 + .02 * sin(G * 3.); return joint(uv, u, 0., mix(-2.6, -3.25, ease(u))); }
