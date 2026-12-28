// Inside You Lab #10 - the inner ear in 3D, one loop cut open, a spinning room, a skater
float n3(vec3 p){ vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
  float a = dot(i, vec3(1., 57., 113.));
  vec4 k = vec4(h11(a), h11(a + 1.), h11(a + 57.), h11(a + 58.)), l = vec4(h11(a + 113.), h11(a + 114.), h11(a + 170.), h11(a + 171.));
  vec4 m = mix(k, l, f.z); vec2 q = mix(m.xy, m.zw, f.y); return mix(q.x, q.y, f.x); }
float ell(vec3 p, vec3 r){ float a = length(p / r), b = length(p / (r * r)); return a * (a - 1.) / max(b, 1e-4); }
float cap3(vec3 p, vec3 a, vec3 b, float r){ vec3 q = p - a, e = b - a; return length(q - e * clamp(dot(q, e) / dot(e, e), 0., 1.)) - r; }
vec2 u2(vec2 a, vec2 b){ return a.x < b.x ? a : b; }


float FL;                                         // how far the fluid has turned
float torus(vec3 p, float R, float r){ vec2 q = vec2(length(p.xz) - R, p.y); return length(q) - r; }
vec2 map(vec3 p){
  vec3 a = p - vec3(-.10, .38, .0); vec2 r = vec2(torus(a.xzy * vec3(1., 1., 1.) + vec3(.30, 0., 0.), .40, .070), 1.); vec3 b = p - vec3(.16, .36, -.16); b.xz = rot2(1.1) * b.xz; r = u2(r, vec2(torus(b.xzy + vec3(.10, 0., 0.), .40, .070), 1.)); vec3 c = p - vec3(.05, .06, -.33); c.yz = rot2(.25) * c.yz; r = u2(r, vec2(torus(c, .36, .070), 1.)); float v = smin(ell(p - vec3(.02, -.06, 0.), vec3(.24, .21, .20)), ell(p - vec3(.20, -.22, 0.), vec3(.17, .16, .16)), .08); r = u2(r, vec2(v, 2.)); vec3 k = p - vec3(.47, -.42, .0); k.xz = rot2(.5) * k.xz; float an = atan(k.y, k.x), rr = length(k.xy); float best = 1e3; for (int i = 0; i < 3; i++){ float th = an + TAU * float(i); float R = .40 - .052 * (th + PI); if (R < .02) continue; best = min(best, length(vec2(rr - R, k.z + .030 * (th + PI))) - mix(.045, .100, R / .40)); } r = u2(r, vec2(best * .8, 3.)); return r; }
vec3 nrm(vec3 p, float e){ vec2 k = vec2(1., -1.); return normalize(k.xyy * map(p + k.xyy * e).x + k.yyx * map(p + k.yyx * e).x + k.yxy * map(p + k.yxy * e).x + k.xxx * map(p + k.xxx * e).x); }


vec3 matCol(float m, vec3 p, inout float gloss){ float n = n3(p * 9.); gloss = 1.6; if (m < 1.5){ vec3 a = p - vec3(0., .25, -.1); float s = n3(vec3(p.xy * 9. + vec2(FL * 5., 0.), p.z * 9. - FL * 4.)); return mix(vec3(.05, .35, .70), vec3(.45, 1., 1.1), smoothstep(.35, .75, s)); } gloss = 1.; if (m < 2.5) return mix(vec3(.55, .30, .72), vec3(.85, .60, .98), n); return mix(vec3(.90, .50, .30), vec3(1., .75, .50), n); }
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




vec3 flesh(vec3 a, vec3 b, float d, vec2 p){ float r = smoothstep(0., -.030, d); vec3 k = mix(a, b, r * .7 + .3 * fbm(p * 22.)); return k * (.55 + .55 * r) + vec3(1., .8, .75) * smoothstep(.012, .0, abs(d + .014)) * smoothstep(-.2, .3, p.y - p.x) * .22; }
vec3 rings(vec2 p, float s, vec3 k){ return s < 0. ? vec3(0.) : k * (smoothstep(.007, .0, abs(length(p) - s * .55)) + .6 * smoothstep(.006, .0, abs(length(p) - s * .55 + .05)) * step(.05, s * .55)) * exp(-s * 2.2); }

vec3 loop_(vec2 uv, float wall, float flu, float bend, float spd){ // one loop from the inside: the wall turns by wall, the fluid by flu, the little flap bends
  vec3 c = inBg(uv, vec3(.02, .04, .10), vec3(.07, .22, .42)); vec2 p = (uv - vec2(0., .01)) / .235; vec2 w = rot2(wall) * p; float r = length(p), a = atan(w.y, w.x); float d = abs(r - .74) - .235; float am = length((w - vec2(0., -.74)) / vec2(1.25, 1.)) - .30; float sh = smin(d, am, .06); c += vec3(.2, .7, 1.) * exp(-max(sh, 0.) / .10) * .35; float n = fbm(vec2(a * 5., r * 9.)); c = mix(c, mix(vec3(.62, .36, .66), vec3(.98, .74, .90), n) * (.8 + .3 * sin(a * 44.) * .3), smoothstep(.012, -.012, sh - .035)); vec3 f = mix(vec3(.02, .22, .48), vec3(.05, .48, .78), smoothstep(-.0, -.22, sh)); vec2 q = rot2(flu) * p; float fa = atan(q.y, q.x); float st = vnoise(vec2(fa * 5. + 40., r * 26.)); f += vec3(.4, .95, 1.2) * smoothstep(.62, .9, st) * (.25 + .75 * sat(spd)); for (int i = 0; i < 34; i++){ float g = float(i); float an = g * TAU / 34. + .2 * h11(g), rr = .58 + .32 * h11(g * 3.); vec2 dl = vec2(cos(an), sin(an)); vec2 o = dl * rr; float l = sdSeg(q, o, o + vec2(-dl.y, dl.x) * .10 * spd); f += vec3(.9, 1., .55) * smoothstep(.022, .008, l) * .9; } c = mix(c, f, smoothstep(.012, -.012, sh)); vec2 b = w - vec2(0., -1.01); float cu = b.x - bend * .30 * pow(sat(b.y / .46), 1.6); float fl = max(abs(cu) - mix(.10, .055, sat(b.y / .46)), max(-b.y, b.y - .46)); c = mix(c, mix(vec3(1., .55, .22), vec3(1., .85, .50), sat(b.y * 2.2)) * (.85 + .2 * sin(cu * 160.)), smoothstep(.014, -.014, fl)); c += vec3(1.2, .6, .2) * exp(-max(fl, 0.) / .05) * abs(bend) * .5; float mk = length(w - vec2(0., 1.13)) - .055; return mix(c, vec3(1., .85, .1), smoothstep(.012, -.012, mk)); }
vec3 room(vec2 uv){ vec3 c = mix(vec3(.90, .72, .52), vec3(.72, .48, .36), smoothstep(-.2, .5, uv.y)); c *= .94 + .08 * step(.5, fract(uv.x * 11.)); vec2 w = uv - vec2(-.12, .14); float d = sdBox(w, vec2(.095, .105)); c = mix(c, vec3(1.), fill(d - .012)); vec3 s = mix(vec3(.75, .92, 1.), vec3(.25, .58, .95), smoothstep(-.1, .1, w.y)); s = mix(s, vec3(.25, .58, .28), fill(w.y + .055 - .02 * sin(w.x * 30.))); c = mix(c, s, fill(d)); c = mix(c, vec3(1.), fill(min(abs(w.x), abs(w.y)) - .0035) * fill(d)); w = uv - vec2(.15, .13); d = sdBox(w, vec2(.062, .080)); c = mix(c, vec3(.25, .14, .08), fill(d - .009)); c = mix(c, mix(vec3(.95, .42, .30), vec3(.20, .30, .62), smoothstep(-.03, .03, w.y + .02 * sin(w.x * 60.))), fill(d)); if (uv.y < -.17) c = mix(vec3(.45, .27, .15), vec3(.34, .19, .10), step(.5, fract(uv.x * 9.))); w = uv - vec2(-.02, -.12); d = min(sdBox(w - vec2(0., -.015), vec2(.18, .045)) - .018, sdBox(w - vec2(0., .055), vec2(.165, .05)) - .025); d = min(d, sdBox(vec2(abs(w.x) - .19, w.y - .005), vec2(.016, .05)) - .016); c = mix(c, vec3(.12, .45, .52) * (.8 + .4 * smoothstep(-.1, .1, w.y)), fill(d)); c = mix(c, vec3(1., .75, .2), fill(sdBox(rot2(.3) * (w - vec2(-.10, .055)), vec2(.032)) - .010)); w = uv - vec2(.245, -.02); c += vec3(1., .75, .3) * exp(-length(w - vec2(0., .07)) / .06) * .5; c = mix(c, vec3(.15), fill(sdBox(w - vec2(0., -.06), vec2(.004, .13)))); return mix(c, vec3(1., .88, .55), fill(max(abs(w.x) - .045 + (w.y - .07) * .45, abs(w.y - .07) - .032))); }
vec3 roomShot(vec2 uv, float k){ float s = smoothstep(0., .9, k + .3); float r = length(uv); vec3 c = vec3(0.); float an = .20 * sin(G * 2.) * (1. - s) + s * (k + .3) * 2.6; for (int i = 0; i < 9; i++){ float f = float(i) / 8.; vec2 q = rot2(an + f * .30 * s + r * 1.3 * s * sin(G * 1.5)) * (uv - vec2(0., .02)); q *= 1. + .05 * sin(G * 3. + f * 2.) * s; q.x = abs(mod(q.x + .30, 1.20) - .60) - .30; c += room(q); } c /= 9.; c *= 1. - .6 * s * smoothstep(.25, .6, r); return mix(c, c * vec3(.75, 1., .80), s * .5); }
vec3 skater(vec2 uv){ float y0 = -.175; vec3 c = mix(vec3(.03, .05, .16), vec3(.01, .02, .07), smoothstep(-.1, .4, uv.y)); for (int i = 0; i < 3; i++){ float f = float(i) - 1.; vec2 o = vec2(f * .22, .52); vec2 d = normalize(vec2(-f * .22, y0) - o); vec2 q = uv - o; float l = dot(q, d), h = abs(dot(q, vec2(-d.y, d.x))); c += (i == 1 ? vec3(.8, .9, 1.) : i == 0 ? vec3(.3, .6, 1.) : vec3(1., .4, .8)) * smoothstep(.02 + l * .12, 0., h) * step(0., l) * .22; } vec2 g = floor(uv * 70.); c += vec3(.5, .5, .7) * step(.90, h21(g)) * smoothstep(.02, -.02, abs(uv.y - .02) - .10) * .25; if (uv.y < y0 + .015){ float y = y0 + .015 - uv.y; c = mix(vec3(.62, .82, .96), vec3(.18, .34, .58), smoothstep(0., .32, y)) * (.85 + .25 * fbm(uv * vec2(9., 60.))); c += vec3(.7, .9, 1.) * exp(-length((uv - vec2(0., y0)) * vec2(1., 3.5)) / .07) * .5; float sc = abs(length((uv - vec2(0., y0 - .005)) * vec2(1., 3.6)) - .09); c = mix(c, vec3(1.), smoothstep(.004, .0, sc) * .5); } float H = .42; vec3 m = vec3(0.); float al = 0.; for (int i = 0; i < 5; i++){ float a = G * 13. - float(i) * .22, cs = cos(a); vec2 p = (uv - vec2(.004 * sin(a), y0)) / H; float d = length((p - vec2(0., .90)) / vec2(.85, 1.)) - .062; float bun = length(p - vec2(-.055 * cs, .935)) - .026; d = min(d, bun); float tor = sdCapsule(p, vec2(0., .56), vec2(0., .76), .050 + .018 * abs(cs)); d = smin(d, tor, .03); float sk = max(abs(p.x) - .06 - (.60 - p.y) * 1.35, max(p.y - .60, .485 + .02 * sin(p.x * 60. + a * 3.) - p.y)); float lg = min(sdCapsule(p, vec2(0., .50), vec2(0., .05), .034), min(sdCapsule(p, vec2(0., .50), vec2(.13 * cs, .30), .034), sdCapsule(p, vec2(.13 * cs, .30), vec2(.02 * cs, .24), .028))); float ar = min(min(sdCapsule(p, vec2(.05 * cs, .75), vec2(.095 * cs, .96), .019), sdCapsule(p, vec2(.095 * cs, .96), vec2(.0, 1.14), .016)), min(sdCapsule(p, vec2(-.05 * cs, .75), vec2(-.095 * cs, .96), .019), sdCapsule(p, vec2(-.095 * cs, .96), vec2(.0, 1.14), .016))); vec3 k = vec3(.95, .72, .58); k = mix(k, vec3(.28, .14, .08), sat(smoothstep(.0, .02, min(p.y - .915 - .3 * p.x * cs, .03 - d)) * step(p.y, .97) + step(bun, 0.))); k = mix(k, vec3(.92, .08, .22) * (.7 + .5 * smoothstep(-.06, .06, -p.x)), step(min(tor, sk), .0) * step(p.y, .80)); k = mix(k, vec3(.95), step(p.y, .10)); float dd = min(min(d, sk), min(lg, ar)); float f = smoothstep(.004, -.004, dd); m += k * f; al += f; } c = mix(c, m / max(al, .001), al / 5.); c = mix(c, vec3(.85), fill(sdBox(uv - vec2(0., y0 + .002), vec2(.022, .0022)))); for (int i = 0; i < 40; i++){ float f = float(i), q = fract(G * 1.6 + h11(f)); float an = h11(f * 3.) * TAU; vec2 o = vec2(0., y0) + vec2(cos(an) * .20, .05 * sin(q * PI) + .03 * sin(an)) * q; c += vec3(.8, .95, 1.) * smoothstep(.0032, .001, length(uv - o)) * (1. - q); } return c; }
vec3 sceneColor(vec2 uv, inout float expo){
  float u = sat(t / D); FL = G * .35;
  if (S == 1){ vec3 bg = inBg(uv, vec3(.02, .03, .10), vec3(.10, .18, .42)); float ry = -.5 + .9 * sin(G * .5), h; vec3 ro = vec3(.08, .04, mix(-3.1, -2.75, ease(u))), rd = normalize(vec3(uv + vec2(0., -.02), 1.)); ro.xz = rot2(ry) * ro.xz; rd.xz = rot2(ry) * rd.xz; vec3 c = march(ro, rd, bg, 6., 110, h); if (h < 0.) c = bg; else { vec3 p = ro + rd * h; float m = map(p).y; if (m < 1.5) c += vec3(.15, .7, 1.) * .30 * smoothstep(-.2, .1, t - P[0]); } return c; }
  if (S == 2){ float a = 5.5 * ease(sat(t / D)) * t * .9; return loop_(uv, a, a - .55 * exp(-t * 1.2) * sat(t * 3.), -.35 * exp(-t * 1.5) * sat(t * 4.), .4 + .6 * u); }
  if (S == 3){ float k = max(t - P[0], 0.); float w = t < P[0] ? t * 5.5 : P[0] * 5.5; return loop_(uv, w, t * 5.5 - .9 * k * k * .5, 1.0 * easeOut(k / .35) , 1.) + vec3(1., .3, .1) * exp(-k * 5.) * step(P[0], t) * .15; }
  if (S == 4) return roomShot(uv, t - P[0]); return skater(uv); }
