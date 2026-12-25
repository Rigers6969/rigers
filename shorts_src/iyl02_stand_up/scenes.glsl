// Inside You Lab #2 - ray-marched organs, a room seen through your eyes, and the blood dropping to the legs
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

// the room through your eyes: a ray inside a box
vec3 room(vec2 uv, float up, float sway){
  vec3 ro = vec3(sin(G * 1.7) * .05 * sway, mix(-.75, .28, up), -1.7), rd = normalize(vec3(rot2(.10 * sway * sin(G * 2.3)) * (uv + vec2(0., .10 - .16 * (1. - up))), .72)), b = vec3(1.9, 1.35, 2.6);
  vec3 q = (sign(rd) * b - ro) / rd; float d = min(q.x, min(q.y, q.z)); vec3 p = ro + rd * d, c; vec3 warm = vec3(1., .80, .55);
  if (d == q.y && rd.y < 0.){ float pl = floor(p.x / .28); c = mix(vec3(.22, .11, .055), vec3(.42, .23, .12), fbm3(vec2(p.x * 9., p.z * 1.4 + pl * 3.))) * (.85 + .3 * h11(pl)) * smoothstep(.0, .02, abs(fract(p.x / .28) - .5) * -1. + .5);
    float rug = sdBox(p.xz - vec2(0., .9), vec2(1.05, .85)); vec3 rc = mix(vec3(.62, .16, .14), vec3(.90, .72, .48), step(.5, fract(max(abs(p.x), abs(p.z - .9)) * 3.2))); c = mix(c, rc * (.8 + .4 * h21(floor(p.xz * 70.))), smoothstep(.01, -.01, rug)); c += vec3(1., .85, .6) * .25 * smoothstep(.9, .1, length((p.xz - vec2(.75, .9)) * vec2(1., .6))); }
  else if (d == q.y) c = vec3(.62, .58, .55);
  else { c = d == q.z ? vec3(.24, .42, .47) : vec3(.20, .36, .41); vec2 w = d == q.z ? p.xy : p.zy; c *= .9 + .2 * fbm3(w * 3.); c = mix(c, vec3(.80, .76, .70), step(w.y, -1.16));
    if (d == q.z){ float win = sdBox(w - vec2(.72, .28), vec2(.52, .62)); vec3 sky = mix(vec3(.98, .90, .72), vec3(.42, .70, 1.), smoothstep(-.35, .8, w.y)) * 1.5; sky = mix(sky, vec3(.20, .42, .16), smoothstep(.02, -.02, w.y + .12 - .10 * fbm3(vec2(w.x * 7., 2.)))); c = mix(c, vec3(.93), smoothstep(.07, .06, win)); c = mix(c, sky, smoothstep(.005, -.005, win)); c = mix(c, vec3(.93), step(win, 0.) * step(min(abs(w.x - .72), abs(w.y - .28)), .022));
      float dr = sdBox(w - vec2(-.95, -.33), vec2(.40, .95)); c = mix(c, vec3(.50, .30, .17) * (.8 + .4 * fbm3(w * vec2(16., 1.5))), smoothstep(.005, -.005, dr)); c = mix(c, vec3(.28, .15, .08), smoothstep(.012, .0, abs(sdBox(w - vec2(-.95, -.02), vec2(.26, .42))))); c = mix(c, vec3(1., .85, .45), smoothstep(.04, .03, length(w - vec2(-.64, -.38)))); }
    else { float pic = sdBox(w - vec2(.7, .35), vec2(.5, .36)); c = mix(c, vec3(.12, .07, .05), smoothstep(.05, .045, pic)); c = mix(c, .5 + .5 * cos(vec3(0., 1.4, 2.6) + 5. * fbm3(w * 2.6) + 1.), smoothstep(.005, -.005, pic)); } }
  c *= warm * (.55 + .75 * exp(-length(p - vec3(.72, .3, 2.6)) * .45)); return c * (.75 + .25 * smoothstep(0., .5, min(b.x - abs(p.x), min(b.y - abs(p.y), b.z - abs(p.z)))) + .1);
}
vec3 faint(vec3 c, vec2 uv, float k){   // k = 0 clear, 1 = nearly black, with the little stars
  float r = length(uv * vec2(1.25, .8)); float g = dot(c, vec3(.3, .6, .1)); c = mix(c, vec3(g) * .7, k * .8); c *= mix(1., smoothstep(mix(.95, .20, k), mix(.35, -.12, k), r), smoothstep(0., .15, k)); 
  for (int i = 0; i < 46; i++){ float f = float(i), ph = G * (.7 + .7 * h11(f)) + h11(f * 3.3) * 9., id = floor(ph), a = fract(ph); vec2 p = (vec2(h11(f * 1.7 + id * 5.1), h11(f * 9.1 + id * 2.3)) - .5) * vec2(.62, 1.02); p += .035 * vec2(sin(G * 3. + f), cos(G * 2.6 + f * 2.)); float d = length(uv - p), b = sin(a * PI) * k; c += mix(vec3(.75, .9, 1.), vec3(1., .95, .7), h11(f * 4.)) * (smoothstep(.0050, .0015, d) + .30 * exp(-d / .008)) * b; }
  return c;
}
vec3 bodyDrop(vec2 uv){
  float u = ease((t - .25) / (D * .62)); vec2 feet = vec2(0., -.385); float H_ = .60; vec3 c = inBg(uv, vec3(.012, .02, .07), vec3(.05, .10, .30));
  vec2 q = (uv - feet) / H_; float d = humanFront(q) * H_, in_ = fill(d + .004);
  float lv = mix(1.02, .47, u) + .012 * sin(q.x * 26. + G * 7.) + .008 * sin(q.x * 47. - G * 9.);   // the fast part of the blood sinks
  c = holoBody(c, uv, feet, H_, vec3(.35, .75, 1.), 0.);
  float bl = in_ * smoothstep(.012, -.012, q.y - lv); vec3 red = mix(vec3(.55, .02, .03), vec3(1., .16, .10), .5 + .5 * fbm3(q * 14. + vec2(0., G * 1.6))) * (1. + .55 * exp(-abs(q.y - lv) * 26.));
  c = mix(c, red * mix(.55, 1.25, u * smoothstep(.55, .1, q.y)), bl * mix(.55, .92, smoothstep(.6, .15, q.y) * u + .3));
  for (int i = 0; i < 26; i++){ float f = float(i), a = fract(G * (.8 + .5 * h11(f)) + h11(f * 5.)); vec2 p = vec2((h11(f * 2.) - .5) * .16, mix(.86, .30, a)); float e = length((q - p) * vec2(1., .45)); c += vec3(1., .22, .15) * smoothstep(.013, .003, e) * in_ * sin(a * PI) * smoothstep(0., .1, t) * (1. - .6 * u); }
  for (int s = -1; s < 2; s += 2) for (int i = 0; i < 3; i++){ float a = fract(G * .9 + float(i) / 3.); vec2 p = uv - vec2(.195 * float(s), mix(.12, -.26, a)); float ar = max(abs(p.x) * .8 + p.y * -1. - .001, abs(p.y + .010 - abs(p.x) * .9) - .007); c += vec3(1., .30, .2) * smoothstep(.004, -.002, abs(p.y - abs(p.x) * .8) - .006) * step(abs(p.x), .032) * sin(a * PI) * .9; }
  return c;
}
vec3 sceneColor(vec2 uv, inout float expo){
  float u = clamp(t / D, 0., 1.), bps = S < 3 ? 1.25 : S == 3 ? 1.6 : 2.3, ph = fract(G * bps);
  BT = exp(-ph * 7.) + .55 * exp(-fract(ph - .27 + 1.) * 9.) * step(.27, ph);
  if (S == 1) return faint(room(uv, ease((t - .15) / .75), .4 + smoothstep(P[0] - .5, P[0] + .3, t)), uv, smoothstep(P[0] - .35, P[0] + .45, t));
  if (S == 6) return bodyDrop(uv);
  if (S == 7) return faint(room(uv, 1., 1. - ease(t / 1.2)), uv, 1. - smoothstep(-.2, P[0] + .35, t));
  vec3 col; float h;
  if (S == 5){
    vec3 ro = vec3(.12 * sin(G * 1.1), .10 * cos(G * .9), 0.), rd = normalize(vec3(rot2(.25 * sin(G * .7)) * uv, .52));
    col = march(ro, rd, vec3(.16, .008, .012), 9., 110, h);
    col = mix(col, vec3(.20, .012, .014), h < 0. ? 1. : 1. - exp(-h * .22));
    float wa = atan(uv.y, uv.x), rr = length(uv), on = smoothstep(P[0] - .1, P[0] + .15, t);          // pressure sensors in the artery wall
    for (int i = 0; i < 7; i++){ float f = float(i), an = f * .9 + .4, z = fract(f * .37 + G * .12), r0 = mix(.10, .52, z); vec2 c0 = r0 * vec2(cos(an), sin(an)); float e = length(uv - c0), bl = .5 + .5 * sin(G * 15. - f * 1.3); col += vec3(1., .85, .25) * (smoothstep(.013 * (.4 + z), .004, e) + exp(-e / (.05 * (.35 + z))) * .55) * on * (.4 + .6 * bl) * smoothstep(0., .25, z); }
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
    float k = smoothstep(P[0] - .3, P[0] + .4, t); float g = dot(col, vec3(.35, .5, .15)); col = mix(col, vec3(.55, .68, 1.) * g * .62, k * smoothstep(-.42, .30, uv.y) * .92);
  }
  if (S == 3){                                   // adrenaline drops leaving the glands
    float k = smoothstep(P[0] - .05, P[0] + .15, t);
    for (int i = 0; i < 44; i++){ float f = float(i), s = h11(f * 2.3) < .5 ? -1. : 1., a = fract(t * (.55 + .35 * h11(f)) + h11(f * 7.7));
      vec2 g = vec2(s * (.115 + .03 * h11(f * 3.)), .092), m = vec2(s * .028, .05 - .1 * h11(f * 5.)), e = vec2(s * .025 * h11(f * 6.), .34 * (h11(f * 8.) < .5 ? -1. : 1.) - .06);
      vec2 b = mix(mix(g, m, a), mix(m, e, a), a); float r = length(uv - b); col += vec3(1., .72, .15) * (smoothstep(.0062, .003, r) + exp(-r / .010) * .45) * k * smoothstep(0., .1, a); }
  }
  return col;
}
