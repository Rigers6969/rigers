// How Big Really #1 - real spheres on real surfaces. Unit = 1 cm on the table, 1 dm on the field
float hs(vec3 ro, vec3 rd, vec3 c, float r){ vec3 o = ro - c; float b = dot(o, rd), h = b * b - dot(o, o) + r * r; return h < 0. ? -1. : -b - sqrt(h); }
float shadowS(vec3 p, vec3 l, vec3 c, float r){ vec3 o = p - c; float b = dot(o, l), d = sqrt(max(dot(o, o) - b * b, 0.)); return b > 0. ? 1. : smoothstep(r * .72, r * 1.35, d); }
float occ(vec3 p, vec3 c, float r){ vec3 o = c - p; float d = length(o); return 1. - .85 * clamp(o.y / d, 0., 1.) * min(1., r * r / (d * d)); }
vec2 suv(vec3 n, float spin, float tilt){ n.xy = rot2(tilt) * n.xy; return vec2(atan(n.x, -n.z) / TAU + .5 + spin, .5 + asin(clamp(n.y, -1., 1.)) / PI); }
vec3 envS(vec3 r){ return mix(vec3(.16, .10, .10), vec3(.75, .85, 1.), smoothstep(-.2, .9, r.y)) + vec3(1., .95, .85) * 2.2 * smoothstep(.90, .97, dot(r, normalize(vec3(-.5, .8, -.45)))); }

vec3 planet(int k, vec3 p, vec3 n, vec3 rd, vec3 l){
  vec3 c; float gl = .0;
  if (k == 0){ vec2 q = suv(n, G * .11, .3); vec3 e = textureGrad(earthTex, q, vec2(.002, 0.), vec2(0., .002)).rgb; c = e * e * 1.7 + vec3(.0, .012, .05);
    float cl = textureGrad(cloudTex, q + vec2(G * .006, 0.), vec2(.002, 0.), vec2(0., .002)).r; c = mix(c, vec3(1.), cl * .75); gl = 1.; }
  else if (k == 1){ vec3 e = textureGrad(moonTex, suv(n, .1 + G * .03, .1), vec2(.002, 0.), vec2(0., .002)).rgb; c = e * e * 1.4; gl = .12; }
  else { vec2 q = suv(n, G * .05, .06); float y = n.y; vec2 w = vec2(q.x * 26., y * 9.); float tb = fbm3(w + vec2(0., 2. * fbm3(w * vec2(.7, 2.))));
    float b = sin(y * 21. + (tb - .5) * 2.6) * .5 + .5; c = mix(vec3(.62, .30, .13), vec3(.96, .80, .58), b); c = mix(c, vec3(.80, .46, .24), smoothstep(.55, .8, vnoise(vec2(y * 30., 3.))) * .5); c = mix(c, vec3(.55, .45, .42), smoothstep(.72, .98, abs(y)) * .6);
    vec2 s = vec2((fract(q.x + .02) - .5) * 5.2, (y + .36) * 3.4); float d = length(s * vec2(1., 1.7)); c = mix(c, mix(vec3(.72, .17, .07), vec3(.95, .62, .42), .5 + .5 * sin(d * 26.)), smoothstep(.46, .36, d)); c *= c * .55 + .6; gl = .18; }
  float df = max(dot(n, l), 0.), fr = pow(1. - max(dot(n, -rd), 0.), 4.);
  vec3 o = c * (.20 + .12 * n.y + 1.15 * df); vec3 r = reflect(rd, n); o += envS(r) * (gl * (.045 + .5 * fr)) ; o += vec3(.35, .6, 1.) * fr * .35 * (k == 0 ? 1. : .15);
  return o;
}
vec3 wood(vec2 p){ float pl = floor(p.x / 9.); p.y += pl * 13.7; float g = fbm3(vec2(p.x * 1.6 + 1.5 * fbm3(p * vec2(.25, .05)), p.y * .10)); float f = vnoise(vec2(p.x * 26., p.y * .9));
  vec3 c = mix(vec3(.20, .085, .035), vec3(.50, .25, .11), g) * (.80 + .3 * f) * (.88 + .24 * h11(pl)); return c * mix(.35, 1., smoothstep(.0, .012, abs(fract(p.x / 9.) - .5) * -1. + .5)); }
vec3 rulerC(vec3 c, vec2 p){ // along x from 0 to 31, lying behind the balls
  vec2 q = p - vec2(15.5, 1.9); float d = sdBox(q, vec2(15.9, 1.15)); vec3 y = vec3(.95, .68, .10); float cm = fract(p.x + .5) - .5, mm = fract(p.x * 10. + .5) - .5; float yy = q.y + 1.15;
  y = mix(y, vec3(.05), smoothstep(.045, .02, abs(cm)) * step(yy, 1.05) * step(-.05, p.x) * step(p.x, 30.05)); y = mix(y, vec3(.05), smoothstep(.22, .1, abs(mm)) * step(yy, .5) * .8 * step(-.05, p.x) * step(p.x, 30.05));
  c *= mix(.45, 1., smoothstep(.0, .5, d)); return mix(c, y, smoothstep(.02, -.02, d)); }
mat3 look(vec3 ro, vec3 ta){ vec3 f = normalize(ta - ro), r = normalize(cross(vec3(0., 1., 0.), f)); return mat3(r, cross(f, r), f); }

vec3 table(vec2 uv, vec3 ro, vec3 ta, vec3 b, float br, int bk, bool rul){
  vec3 rd = look(ro, ta) * normalize(vec3(uv, 1.05)), l = normalize(vec3(-.5, .8, -.45)), e = vec3(0., .5, 0.);
  float t1 = hs(ro, rd, e, .5), t2 = br > 0. ? hs(ro, rd, b, br) : -1.; bool h1 = t1 > 0. && (t2 < 0. || t1 < t2);
  if (h1){ vec3 p = ro + rd * t1, n = (p - e) / .5; float s = br > 0. ? shadowS(p, l, b, br) : 1.; return planet(0, p, n, rd, l) * mix(.45, 1., s); }
  if (t2 > 0.){ vec3 p = ro + rd * t2, n = (p - b) / br; return planet(bk, p, n, rd, l) * mix(.6, 1., occ(p, vec3(0., -br, 0.) + b, br)); }
  vec3 bg = mix(vec3(.10, .035, .20), vec3(.30, .10, .52), smoothstep(-.15, .5, rd.y)); vec2 bq = rd.xy * 7.; for (int i = 0; i < 9; i++){ float f = float(i); vec2 c = vec2(h11(f * 3.1) - .5, h11(f * 7.7) * .8 - .02) * 6.; bg += mix(vec3(1., .6, .25), vec3(.5, .4, 1.), h11(f)) * .16 * smoothstep(.75, .6, length(bq - c) / (.4 + h11(f * 2.) * .6)); }
  if (rd.y > -.002) return bg;
  float tp = -ro.y / rd.y; vec3 p = ro + rd * tp; vec3 c = wood(p.xz);
  if (rul) c = rulerC(c, p.xz);
  float s = shadowS(p, l, e, .5) * (br > 0. ? shadowS(p, l, b, br) : 1.), o = occ(p, e, .5) * (br > 0. ? occ(p, b, br) : 1.);
  c *= (.22 * o + 1.0 * s * o); vec3 r = reflect(rd, vec3(0., 1., 0.)); float rh = hs(p, r, e, .5); c += (rh > 0. ? vec3(.10, .22, .45) : envS(r) * .5) * .10 * pow(1. + rd.y, 3.);
  return mix(c, bg, smoothstep(30., 95., tp));
}

vec3 sunSurf(vec3 n, float k){ vec3 q = n * k; float a = fbm3(q.xy * 3. + vec2(G * .10, q.z * 3.)), b = fbm3(q.yx * 7. + a * 2.5 - G * .16); return mix(vec3(1., .28, .03), vec3(1., .85, .35), smoothstep(.25, .8, a * .55 + b * .55)) * (1. + .7 * b); }
vec3 field(vec2 uv){
  float u = ease(t / D), far = ease((t - P[0] + .25) / .9); vec3 ro = mix(vec3(-9., 9., -48. + 5. * u), vec3(-13., 24., -112.), far), ta = mix(vec3(-1.5, 8.2, 0.), vec3(-5., 10., 0.), far);
  vec3 rd = look(ro, ta) * normalize(vec3(uv, 1.05)); vec3 sc = vec3(4.5, 5.45, 0.); float d = hs(ro, rd, sc, 5.45);
  vec3 sky = mix(vec3(.20, .10, .34), vec3(.02, .015, .10), smoothstep(-.02, .45, rd.y)); vec2 sq = rd.xy / max(rd.z, .1) * 40.; vec2 si = floor(sq); sky += vec3(1.) * step(.955, h21(si)) * smoothstep(.12, .0, length(fract(sq) - .5)) * step(.05, rd.y);
  vec3 c = sky;
  if (rd.y < -.0005){ float tp = -ro.y / rd.y; vec3 p = ro + rd * tp; float st = step(.5, fract(p.x / 91.4 + .15)); vec3 g = mix(vec3(.045, .20, .05), vec3(.075, .29, .07), step(.5, fract(p.x / 60.))) * (.7 + .6 * vnoise(p.xz * 2.2));
    g = mix(g, vec3(.85), smoothstep(.9, .6, abs(mod(p.z + 40., 91.4) - 45.7))); g = mix(g, vec3(.8), smoothstep(.6, .4, abs(mod(p.x, 9.14) - 4.57)) * step(abs(mod(p.z + 40., 91.4) - 45.7), 3.2));
    float ds = length(p - vec3(sc.x, 0., 0.)); g *= .28 + vec3(1.9, 1.0, .35) * 60. / (30. + ds * ds * .55); g *= .55 + .45 * smoothstep(1., 5., ds); c = mix(g, vec3(.09, .06, .16), smoothstep(120., 700., tp)); }
  // the person: a flat figure standing next to the ball (1.75 m)
  float tz = -ro.z / rd.z; vec3 pp = ro + rd * tz; vec2 q = (pp.xy - vec2(-8.2, 0.)) / 17.5; float w = tz * 1.0 / R.y / 17.5; float pd = humanFront(q);
  if (d > 0.){ vec3 n = (ro + rd * d - sc) / 5.45; float m = max(dot(n, -rd), 0.); c = sunSurf(n, 2.) * (.45 + .85 * m); } else { vec3 o = ro - sc; float b = dot(o, rd), md = sqrt(max(dot(o, o) - b * b, 0.)) - 5.45; c += vec3(1., .48, .12) * (exp(-md * .75) * .9 + exp(-md * .16) * .28); }
  float lit = smoothstep(-.18, .16, q.x); vec3 pc = mix(vec3(.05, .05, .10), vec3(1., .55, .20), lit * .38 + .06); pc += vec3(1., .75, .4) * smoothstep(-.012, .0, pd) * lit * .8; c = mix(c, pc, smoothstep(w, -w, pd));
  return c;
}
float tower(vec2 p){ float y = p.y; if (y < 0. || y > 1.) return 1.; float w = .085 * (1. - y) * (1. - .35 * floor(y * 9.) / 9.) + .004; return abs(p.x) - w * step(y, .93) - .003; }
vec3 starCity(vec2 uv){
  float k = ease((t - P[0] + 1.1) / 1.3), u = ease(t / D); vec3 c = mix(vec3(.16, .03, .06), vec3(.015, .01, .05), smoothstep(-.25, .4, uv.y));
  float hor = -.215, H = .235; vec2 sc = vec2(.02, hor + H * .936 * 1.0 - (1. - k) * .62), p = uv - sc; float r = H * .936, d = length(p) - r;      // 1.55 km star, 828 m tower: same scale
  c += vec3(1.) * step(.9975, h21(floor(uv * 260.))) * .6 * step(hor, uv.y);
  if (d < 0.){ vec2 q = p / r; vec3 n = vec3(q, sqrt(max(1. - dot(q, q), 0.))); vec3 s = sunSurf(n, 2.6); s = mix(s * vec3(1., .42, .25), s * vec3(1., .62, .35), n.z); c = s * (.35 + .8 * n.z); }
  else c += vec3(1., .22, .06) * (exp(-d * 26.) * .8 + exp(-d * 5.) * .42);
  // skyline, true to the same scale: most towers 100-300 m, one 828 m
  float M_ = 2. * r / 1550.; float lt = 0.; 
  for (int L = 0; L < 2; L++){ float cw = .017 + .006 * float(L), id = floor(uv.x / cw + float(L) * .37), hh = (70. + 230. * pow(h11(id * 1.7 + float(L) * 31.), 2.)) * M_ * (L == 0 ? 1. : .7), x = (fract(uv.x / cw + float(L) * .37) - .5) * cw;
    float bd = max(abs(x) - cw * .40, uv.y - hor - hh); vec3 bc = L == 0 ? vec3(.075, .022, .04) : vec3(.035, .012, .025); vec2 wq = vec2(x, uv.y) * 420.; float win = step(.55, h21(floor(wq) + id * 7.)) * step(.35, fract(wq.x)) * step(.4, fract(wq.y)); bc += vec3(1., .70, .32) * win * .55; if (uv.y > hor - .05) c = mix(c, bc, fill(bd)); }
  vec2 tq = (uv - vec2(-.165, hor)) / (828. * M_); float td = tower(tq) * 828. * M_; vec3 tc = mix(vec3(.08, .06, .11), vec3(.55, .20, .16), smoothstep(-.02, .08, tq.x)) + vec3(1., .8, .45) * step(.5, fract(tq.y * 46.)) * step(.35, h21(floor(vec2(tq.x * 90., tq.y * 46.)))) * .45;
  c = mix(c, tc, fill(td)); c += vec3(1., .2, .2) * exp(-length(uv - vec2(-.165, hor + 828. * M_)) / .004) * (.5 + .5 * sin(G * 6.));
  if (uv.y < hor){ float y = hor - uv.y; vec2 rp = uv - vec2(sc.x + .012 * sin(y * 210. - G * 3.) * smoothstep(0., .1, y), 2. * hor - sc.y); float rf = smoothstep(.03, -.03, length(rp) - r); c = mix(vec3(.02, .008, .02), vec3(.75, .15, .05), rf * (.55 + .45 * sin(y * 330. + 5. * vnoise(uv * vec2(18., 60.) + G))) * .8) * exp(-y * 2.6) + vec3(.03, .008, .015); }
  float a2 = smoothstep(P[1] - .1, P[1] + .3, t); vec2 ln = uv - vec2(-.232, hor); float hgt = 828. * M_; c = mix(c, vec3(.78, 1., .24) * 1.2, a2 * max(fill(sdBox(ln - vec2(0., hgt * .5), vec2(.0018, hgt * .5))), max(fill(sdBox(ln, vec2(.012, .0018))), fill(sdBox(ln - vec2(0., hgt), vec2(.012, .0018))))));
  return c;
}
vec3 sceneColor(vec2 uv, inout float expo){
  float u = clamp(t / D, 0., 1.);
  if (S == 1){ float e = easeOut(t / 1.1); vec3 ro = mix(vec3(.3, 1.0, -1.35), vec3(-.9, 1.55, -3.3), e); ro.xz = rot2(-.25 * u) * ro.xz; return table(uv, ro, vec3(0., .42, 0.), vec3(0.), 0., 0, false) * 1.15; }
  if (S == 2){ float x = mix(0., 30.1, ease((t - .15) / (D * .72))); return table(uv, vec3(x - .5, 2.1, -4.0), vec3(x + .55 * sin(u * 3.1), -.25, .35), vec3(30.2, .136, 0.), .136, 1, true) * 1.15; }
  if (S == 3){ float e = easeOut(t / 1.2); return table(uv, mix(vec3(1.2, 1.4, -4.5), vec3(3.8, 8., -25.), e), mix(vec3(.6, .5, 0.), vec3(5.0, 4.4, 1.), e), vec3(6.9, 5.5, 1.6), 5.5, 2, false) * 1.15; }
  if (S == 4) return field(uv);
  if (S == 5) return starCity(uv * mix(1.06, .97, ease(u)));
  float e = ease(u); return table(uv, mix(vec3(-1.5, 2.6, -6.5), vec3(-.55, .95, -1.95), e), vec3(0., .47, 0.), vec3(0.), 0., 0, false) * 1.15;
}
