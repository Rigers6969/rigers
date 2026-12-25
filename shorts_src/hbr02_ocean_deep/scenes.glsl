// How Big Really #2 - going down. uv.y up, frame height 1
vec3 water(vec2 uv, float dep){          // colour of the sea at a depth in metres
  float k = exp(-dep / 60.), k2 = exp(-dep / 230.); vec3 c = mix(vec3(.002, .006, .018), vec3(.01, .16, .34), k2); c = mix(c, vec3(.05, .48, .68), k); c *= 1. + (.9 * k + .35 * k2) * uv.y;
  float ang = atan(uv.x - .1, .95 - uv.y); float ray = fbm3(vec2(ang * 9., G * .22)) * .6 + .4 * vnoise(vec2(ang * 26., G * .35 + 4.)); c += vec3(.35, .75, .85) * pow(ray, 3.) * smoothstep(-.6, .55, uv.y) * k * 1.3; return c; }
vec3 snow(vec2 uv, float vel, float amt){ vec3 o = vec3(0.); for (int L = 0; L < 3; L++){ float s = 7. + 6. * float(L); vec2 p = uv * s + vec2(sin(G * .4 + float(L)) * .3, -vel * (1.6 - .4 * float(L))); vec2 id = floor(p), f = fract(p) - .5; vec3 h = h32(id + float(L) * 17.); float d = length((f - (h.xy - .5) * .7) * vec2(1., 1.)); o += vec3(.7, .9, 1.) * smoothstep(.055, .0, d) * step(.45, h.z) * (.5 / (1. + float(L))); } return o * amt; }
float ridge(vec2 p){ float a = .5, s = 0.; for (int i = 0; i < 5; i++){ s += a * (1. - abs(2. * vnoise(p) - 1.)); p = M2 * p; a *= .5; } return s; }
// a mountain, base at y = 0, top at y = 1; returns colour and coverage
vec4 everest(vec2 q){
  float r = ridge(vec2(q.x * 2.6 + 3.7, 1.3)) , top = 1. - abs(q.x) * 1.30 - .16 * abs(q.x) * (1. - r) - (.13 * (ridge(vec2(q.x * 7., 2.)) - .5)) * smoothstep(.0, .22, abs(q.x)) + .22 * exp(-pow((q.x - .42) / .13, 2.)) + .16 * exp(-pow((q.x + .46) / .11, 2.));
  float cov = smoothstep(.006, -.006, q.y - top) * step(0., q.y); float side = q.x - .05 * sin(q.y * 14.) - .10 * (ridge(q * vec2(3., 4.)) - .5);
  float n = ridge(q * vec2(7., 5.) + vec2(q.y * 2., 0.)), l = clamp(.5 - side * 3.2, 0., 1.) * .65 + .35 * n; vec3 rock = mix(vec3(.085, .095, .15), vec3(.50, .44, .42), l); float sn = smoothstep(.42, .62, q.y + .28 * (n - .5) + .10 * (l - .5));
  return vec4(mix(rock, mix(vec3(.36, .47, .70), vec3(1.05, 1.03, 1.), l), sn), cov); }
vec3 seabed(vec3 c, vec2 uv, float y0, vec3 tint){ float h = y0 + .035 * (fbm3(vec2(uv.x * 4., 1.)) - .5) + .012 * vnoise(vec2(uv.x * 22., 3.)); float d = h - uv.y; if (d < 0.) return c; float z = 1. / (d + .05); vec3 s = tint * (.55 + .7 * fbm3(vec2(uv.x * z * 1.6, z * 2.2))) * (.6 + .5 * vnoise(vec2(uv.x * z * 9., z * 12.))); return mix(s, c, .45 * exp(-d * 18.)); }

vec3 diver(vec3 c, vec2 uv, vec2 at){
  vec2 p = rot2(-.55) * (uv - at); p.y += .004 * sin(G * 2.2); float k = .034 * sin(G * 4.2);
  float bd = min(sdCapsule(p, vec2(-.052, 0.), vec2(.045, .004), .026), length(p - vec2(.092, .010)) - .0235), tk = sdCapsule(p, vec2(-.045, .036), vec2(.040, .040), .0155);
  float lg = min(sdCapsule(p, vec2(-.055, -.008), vec2(-.150, -.010 + k), .0125), sdCapsule(p, vec2(-.055, .004), vec2(-.150, .008 - k), .0125)); float fn = min(sdCapsule(p, vec2(-.150, -.010 + k), vec2(-.215, -.022 + k * 1.9), .0085), sdCapsule(p, vec2(-.150, .008 - k), vec2(-.215, .012 - k * 1.9), .0085)); float am = sdCapsule(p, vec2(.030, -.015), vec2(.100, -.052), .0095);
  vec2 lp = p - vec2(.108, -.056); vec2 dir = normalize(vec2(1., -.30)); float al = dot(lp, dir), ac = abs(dot(lp, vec2(-dir.y, dir.x))); c += vec3(.80, .95, 1.) * smoothstep(.02 + al * .34, .0, ac) * smoothstep(0., .02, al) * exp(-al * 3.4) * .65;
  float b = min(min(bd, lg), am); float sh = .55 + .45 * smoothstep(-.03, .03, p.y); c = mix(c, vec3(.075, .10, .14) * sh * 1.7, fill(b)); c = mix(c, vec3(1., .72, .08) * sh, fill(fn)); c = mix(c, vec3(.92, .42, .08) * (.5 + .8 * smoothstep(.02, .055, p.y)), fill(tk));
  c = mix(c, vec3(.45, .90, 1.), fill(sdBox(p - vec2(.108, .008), vec2(.0095, .0115)) - .003)); c += vec3(.25, .60, .8) * exp(-abs(min(b, min(fn, tk))) / .0025) * .35;
  for (int i = 0; i < 9; i++){ float f = float(i), a = fract(G * .55 + f / 9.); vec2 bp = at + vec2(.075 + .020 * sin(a * 9. + f), .05 + a * .40); float r = .004 + .009 * a, d = length(uv - bp); c += vec3(.6, .9, 1.) * (stroke(d - r, .0011) * .9 + smoothstep(r, 0., d) * .12) * (1. - a); }
  c += vec3(1., 1., .9) * exp(-length(lp) / .010); return c; }

vec3 titanic(vec3 c, vec2 uv, float k){
  float Y = -.215; vec2 p = uv - vec2(.02, Y); p = rot2(.055) * p; float hull = max(max(-(p.y + .02), p.y - .115 - .045 * smoothstep(-.10, -.28, p.x) ), max(-(p.x + .30 + (p.y - .10) * -.28), p.x - .235 - .05 * vnoise(vec2(p.y * 40., 1.))));   // bow to the left, broken end to the right
  float dk = min(sdBox(p - vec2(.045, .138), vec2(.135, .023)), sdBox(p - vec2(.035, .172), vec2(.095, .013))); float fu = min(sdBox(rot2(.10) * (p - vec2(-.012, .222)), vec2(.0165, .044)), sdBox(rot2(.10) * (p - vec2(.072, .212)), vec2(.0165, .034))); float ma = sdSeg(p, vec2(-.165, .12), vec2(-.115, .33)) - .0032;
  float l = exp(-length((uv - vec2(-.10 + .16 * sin(G * .5), -.10)) * vec2(1., 1.2)) * 4.2) * 2.3 * k; float ru = fbm3(p * vec2(26., 60.)), dr = vnoise(vec2(p.x * 170., p.y * 14.)); vec3 rust = mix(vec3(.10, .065, .06), vec3(.52, .24, .11), ru) * (.6 + .7 * dr); rust *= .85 + .25 * step(.5, fract(p.y * 32.));
  vec2 w = vec2(fract(p.x * 46.) - .5, (p.y - .083) * 46.); vec2 w2 = vec2(fract(p.x * 46.) - .5, (p.y - .056) * 46.); rust = mix(rust, vec3(.008), smoothstep(.24, .18, min(length(w), length(w2))) * step(-.27, p.x) * step(p.x, .22));
  vec3 up = mix(vec3(.20, .17, .15), vec3(.55, .46, .36), ru) * (.6 + .5 * dr); up = mix(up, vec3(.01), smoothstep(.30, .22, abs(fract(p.x * 58.) - .5)) * smoothstep(.40, .3, abs(fract((p.y - .118) * 36.) - .5)) * .8);
  float amb = .16 * k; c = mix(c, rust * .7 * (amb + l), fill(fu)); c = mix(c, rust * (amb + l * .7), fill(ma)); c = mix(c, up * (amb + l), fill(dk)); c = mix(c, rust * (amb + l), fill(hull));
  float rl = abs(p.y - .127 - .045 * smoothstep(-.10, -.28, p.x)) - .0012; c += vec3(.5, .4, .3) * fill(max(rl, max(-p.x - .29, p.x + .10))) * (amb + l) * .6;
  c = seabed(c, uv, Y - .005, vec3(.24, .20, .15) * (amb + l * .8)); vec2 s = vec2(-.10 + .16 * sin(G * .5), .44); vec2 v = uv - s; float cone = smoothstep(.02 + .36 * -v.y, .0, abs(v.x)) * smoothstep(.0, -.05, v.y) * exp(v.y * 1.4); c += vec3(.55, .80, .95) * cone * .13 * k;
  return c; }

vec3 trench(vec2 uv, float down, float show, float glow){  // to scale: trench 10,935 m, mountain 8,849 m
  float B = -.395, U = .062 / 1000. * 1., top = B + 10935. * U; float ls = uv.y; vec3 c = mix(vec3(.004, .014, .05), vec3(.03, .30, .50), pow(clamp((uv.y - B) / (top - B), 0., 1.), 2.6));
  c += vec3(.25, .6, .7) * pow(fbm3(vec2(atan(uv.x, .7 - uv.y) * 9., G * .2)), 3.) * smoothstep(top - .28, top, uv.y); c += snow(uv, G * .12, .35);
  vec2 q = (uv - vec2(0., B + (1. - down) * 1.02)) / (8849. * U); vec4 m = everest(q * vec2(.82, 1.)); float tint = smoothstep(top, B, uv.y); vec3 mc = m.rgb * mix(vec3(.62, .92, 1.05), vec3(.20, .42, .72), tint) + vec3(.02, .07, .12) * tint; if (uv.y > top) mc = m.rgb;
  float sky = step(top + .004 * sin(uv.x * 40. + G * 3.) + .003 * sin(uv.x * 90. - G * 4.), uv.y); vec3 sk = (S == 5 ? .38 : 1.) * mix(vec3(1., .72, .48), vec3(.22, .46, .85), smoothstep(top, top + .24, uv.y)); sk = mix(sk, vec3(1.), .55 * smoothstep(.52, .75, fbm3(uv * vec2(3., 8.) + G * .03))); c = mix(c, sk, sky); c = mix(c, mc, m.a);
  float w = .30 + .16 * smoothstep(B, top, uv.y) + .045 * (ridge(vec2(uv.y * 5., 4. + sign(uv.x) * 2.)) - .5); float rk = w - abs(uv.x) - .06; vec3 rc = mix(vec3(.05, .06, .11), vec3(.24, .20, .22), ridge(uv * 9.)) * mix(1.1, .35, tint); if (uv.y < top - .012) c = mix(c, rc, smoothstep(.004, -.004, rk)); c = mix(c, rc * .8, smoothstep(.004, -.004, uv.y - B - .012 * fbm3(vec2(uv.x * 12., 2.)))) ;
  c += vec3(.8, .97, 1.) * smoothstep(.0045, .0, abs(uv.y - top - .004 * sin(uv.x * 40. + G * 3.))) * .8;
  float pk = B + 8849. * U; vec2 a = uv - vec2(.0, 0.); float ln = max(fill(sdBox(uv - vec2(0., .5 * (pk + top) + .002), vec2(.0022, .5 * (top - pk) - .010))), max(fill(sdBox(uv - vec2(0., pk + .010), vec2(.022, .0022))), fill(sdBox(uv - vec2(0., top - .008), vec2(.022, .0022))))); c = mix(c, vec3(.78, 1., .24) * 1.3, ln * show); return c; }

vec3 bottom(vec2 uv, float k){
  vec3 c = water(uv, 9000.); c += snow(uv, G * .05, .30); float l = 1.7 * exp(-length((uv - vec2(0., -.20)) * vec2(1.6, 1.)) * 3.8); c = seabed(c, uv, -.17, vec3(.42, .37, .27) * (.05 + l));
  vec2 p = uv - vec2(.0, .015 + .008 * sin(G * 1.1)); float bod = sdBox(p, vec2(.082, .036)) - .030, sph = length(p - vec2(.0, -.050)) - .043; vec2 v = p - vec2(0., -.085); float cone = smoothstep(.03 - v.y * .80, .0, abs(v.x)) * smoothstep(.0, -.03, v.y) * exp(v.y * 3.); c += vec3(.75, .92, 1.) * cone * .30 * k;
  float sh = .45 + .7 * smoothstep(-.06, .06, p.y); vec3 bc = mix(vec3(.93, .95, .97), vec3(1., .72, .06), step(.022, p.y)) * sh * .75; bc = mix(bc, vec3(.06), smoothstep(.0025, .0, abs(p.y - .022))); c = mix(c, bc, fill(bod)); c = mix(c, vec3(.35, .40, .45) * sh, fill(sph)); c = mix(c, vec3(1., .85, .45) * 1.3, fill(length(p - vec2(0., -.052)) - .019)); c = mix(c, vec3(.15, .10, .08), fill(length((p - vec2(0., -.060)) * vec2(1., .9)) - .009));
  for (int s = -1; s < 2; s += 2){ vec2 lp = p - vec2(.092 * float(s), -.055); c = mix(c, vec3(.2), fill(length(lp) - .013)); c += vec3(.85, .97, 1.) * (exp(-length(lp) / .013) * 1.4 + exp(-length(lp) / .06) * .22) * k; }
  for (int i = 0; i < 4; i++){ float f = float(i); vec2 q = uv - vec2(-.17 + .11 * f + .02 * sin(G * .8 + f * 2.), -.235 - .05 * h11(f + 2.) + .004 * sin(G * 5. + f)); if (h11(f * 4.) > .5) q.x = -q.x; float b = sdCapsule(q, vec2(-.016, 0.), vec2(.016, .002), .0050 + .003 * smoothstep(-.016, .016, q.x)); c = mix(c, vec3(.95, .78, .74) * (.25 + l * .8), fill(b)); }
  return c; }

vec3 sceneColor(vec2 uv, inout float expo){
  float u = clamp(t / D, 0., 1.), g = ease(u / .62);
  if (S == 1){ float dn = clamp((t - .15) / (P[0] - .10), 0., 1.); return trench(uv * mix(1.0, .97, u), dn * dn * (1.6 - .6 * dn), 0., 0.); }
  if (S == 5){ float sw = smoothstep(P[0] - 1.05, P[0] - .85, t); vec3 a = water(uv, 4000. + 7000. * u) + snow(uv, -G * 0. + ease(t / (P[0] - 1.)) * 34., 1.1); float y0 = mix(-1.1, -.20, smoothstep(P[0] - 2.4, P[0] - 1.5, t)); a = seabed(a, uv, y0, vec3(.36, .31, .24) * 1.5 * exp(-length((uv - vec2(0., -.3)) * vec2(1.2, 1.)) * 3.)); a += vec3(.5, .75, .95) * exp(-length(uv - vec2(0., .1)) * 5.) * .10; return mix(a, trench(uv * mix(1.05, .97, u) + vec2(0., .085), 1., smoothstep(P[0] - .1, P[0] + .3, t), 0.), sw); }
  if (S == 6) return bottom(uv * mix(1.10, .95, u), 1.);
  float dep = P[1] + (P[2] - P[1]) * g; vec3 c = water(uv, dep); float vel = g * (S == 4 ? 26. : S == 3 ? 5. : 9.); c += snow(uv, vel, .55);
  if (S == 2){ float ys = mix(.12, 1.6, g); float sf = ys + .010 * sin(uv.x * 30. + G * 3.) + .008 * sin(uv.x * 57. - G * 4.); vec3 sky = mix(vec3(1., .85, .62), vec3(.30, .62, 1.), smoothstep(ys, ys + .3, uv.y)); c = mix(c, sky, smoothstep(-.002, .002, uv.y - sf)); c += vec3(.8, 1., 1.) * smoothstep(.010, 0., abs(uv.y - sf)) * .7;
    for (int i = 0; i < 24; i++){ float f = float(i); vec2 p = uv - vec2(mod(h11(f) * 1.6 + G * .07, 1.0) - .5, -.10 + .22 * h11(f * 3.) - .9 + 1.7 * g * .85 + .01 * sin(G * 4. + f)); float b = max(length(p * vec2(.42, 1.)) - .0072, -1.); float tl = max(abs(p.y) - (-.013 - p.x) * .8, max(p.x + .013, -p.x - .026)); c = mix(c, mix(vec3(.05, .22, .32), vec3(.75, .88, .9), smoothstep(-.004, .006, p.y)) * (.25 + .75 * exp(-dep / 120.)), fill(min(b, tl))); } }
  if (S == 3) c = diver(c, uv, vec2(-.02, mix(.10, -.005, easeOut(u * 1.4)) ));
  if (S == 4){ float k = smoothstep(.42, .72, u), off = (1. - ease((u - .30) / .36)) * .75; c = mix(c, titanic(c, uv + vec2(0., off - .055), max(k, .25)), smoothstep(.28, .36, u)); }
  return c;
}
