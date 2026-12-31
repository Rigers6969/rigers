// Inside You Lab #19 - a see-through leg, a nerve, the inside of a muscle fibre, a row of people
vec3 inBg(vec2 uv, vec3 a, vec3 b){
  vec3 c = mix(a, b, smoothstep(.65, .0, length(uv * vec2(1.15, .8))));
  c *= .75 + .5 * fbm3(uv * 5. + G * .12);
  for (int i = 0; i < 16; i++){ float f = float(i); vec2 q = vec2(h11(f * 3.7) - .5, fract(h11(f * 9.1) + G * .04 * (1. + h11(f))) - .5) * vec2(.7, 1.15);
    float r = .008 + .022 * h11(f * 5.5); c += b * 1.3 * smoothstep(r, r * .55, length(uv - q)) * .35; }
  return c;
}




vec3 flesh(vec3 a, vec3 b, float d, vec2 p){ float r = smoothstep(0., -.030, d); vec3 k = mix(a, b, r * .7 + .3 * fbm(p * 22.)); return k * (.55 + .55 * r) + vec3(1., .8, .75) * smoothstep(.012, .0, abs(d + .014)) * smoothstep(-.2, .3, p.y - p.x) * .22; }
vec3 rings(vec2 p, float s, vec3 k){ return s < 0. ? vec3(0.) : k * (smoothstep(.007, .0, abs(length(p) - s * .55)) + .6 * smoothstep(.006, .0, abs(length(p) - s * .55 + .05)) * step(.05, s * .55)) * exp(-s * 2.2); }


vec3 bone(vec3 c, float d, vec2 p){ vec3 k = mix(vec3(.60, .58, .50), vec3(.98, .95, .86), smoothstep(0., -.016, d)) * (.85 + .25 * fbm3(p * 40.)); return mix(c, k, fill(d)); }
// lower leg from the side, toes to the right; ten = how hard the calf is, fl = toes pulled up, fire = nerve pulses
vec3 leg(vec3 c, vec2 p, float ten, float fl, float fire){
  vec2 an = vec2(.0, -.205); vec2 f = rot2(-.55 * fl + .30 * ten * (1. - fl)) * (p - an) + an; float bul = .072 + .012 * ten;
  float sk = smin(sdCapsule(p, vec2(.010, .55), vec2(.004, .24), .086), sdCapsule(p, vec2(.004, .26), vec2(.0, -.19), .052), .06); sk = smin(sk, length((p - vec2(-.040, .085)) / vec2(.80, 1.9)) - bul - .018, .04); float ft = smin(sdCapsule(f, vec2(-.030, -.232), vec2(.10, -.262), .036), sdCapsule(f, vec2(.08, -.268), vec2(.185, -.276), .022), .03); sk = smin(sk, ft, .035);
  c += vec3(.2, .6, 1.) * exp(-max(sk, 0.) / .022) * .35; c = mix(c, mix(vec3(.12, .32, .56), vec3(.03, .12, .28), smoothstep(0., -.05, sk)) + vec3(.10, .05, .04), fill(sk));
  float ti = smin(sdCapsule(p, vec2(.030, .205), vec2(.018, -.17), .0165), sdBox(p - vec2(.022, .222), vec2(.036, .010)) - .014, .03); float fe = smin(sdCapsule(p, vec2(.022, .60), vec2(.018, .30), .020), length((p - vec2(.018, .282)) / vec2(1.25, 1.)) - .026, .03); float kn = length((p - vec2(.074, .270)) / vec2(.7, 1.)) - .022; c = bone(c, ti, p); c = bone(c, fe, p); c = bone(c, kn, p);
  float hb = smin(length(f - vec2(-.030, -.236)) - .026, sdCapsule(f, vec2(-.01, -.225), vec2(.075, -.248), .017), .02); for (int i = 0; i < 3; i++){ float x = float(i); hb = min(hb, sdCapsule(f, vec2(.088 + .034 * x, -.258 - .006 * x), vec2(.112 + .034 * x, -.264 - .006 * x), .0095)); } c = bone(c, hb, f);
  vec2 m = p - vec2(-.052 - .004 * ten, .092 + .018 * ten); float mu = length(m / vec2(.74 + .10 * ten, 1.95 - .28 * ten)) - .070; mu = smin(mu, sdCapsule(p, vec2(-.040, .0), vec2(-.036, -.20), .0085), .03); float w = sin(m.x * (420. - 60. * ten) * (1. + 6. * m.y * m.y) + 1.5 * sin(m.y * 30.)); vec3 k = mix(mix(vec3(.62, .16, .16), vec3(1., .46, .40), .5 + .5 * w), vec3(.96, .92, .84), smoothstep(-.02, -.10, p.y)); k = mix(k, k * vec3(1.55, .60, .40) + vec3(.35, .02, .0), ten * .75); k *= .65 + .5 * smoothstep(0., -.035, mu); c += vec3(1.4, .25, .08) * exp(-max(mu, 0.) / .035) * ten * (.7 + .3 * sin(G * 24.)); c = mix(c, k, fill(mu));
  float nx = p.x + .012 + .018 * sin(p.y * 9.) - .010; float nd = max(abs(nx) - .0052, p.y - .62); nd = max(nd, -.02 - p.y); c = mix(c, vec3(1., .84, .30), fill(nd)); for (int i = 0; i < 4; i++){ vec2 a = vec2(-.012, .20 - .055 * float(i)), b = vec2(-.070, .165 - .055 * float(i)); c = mix(c, vec3(1., .84, .30), fill(sdSeg(p, a, b) - .0028)); }
  if (fire > 0.) for (int i = 0; i < 5; i++){ float y = .55 - .60 * fract(G * 2.2 + float(i) * .2); c += vec3(1.8, 1.4, .5) * exp(-length(vec2(nx, p.y - y)) / .010) * fire * 1.4; } return c; }
vec3 fibre(vec2 uv, float sq){  // the inside of a muscle fibre: thick red rods slide between thin gold ones and lock
  vec3 c = inBg(uv, vec3(.05, .01, .03), vec3(.38, .08, .10)); float W = mix(.300, .205, sq); for (int r = -5; r < 6; r++){ float y0 = float(r) * .052 + .0; float x = uv.x; float cell = floor(x / W + .5), q = x - cell * W; vec2 p = vec2(q, uv.y - y0); float od = mod(float(r) + 20., 2.);
    float th = sdCapsule(p, vec2(-.068, 0.), vec2(.068, 0.), .0105); vec2 e = vec2(W * .5 - abs(q), p.y - .026); float tn = sdCapsule(e, vec2(0.), vec2(.092, 0.), .0052); float z = max(abs(W * .5 - abs(q)) - .0052, abs(p.y) - .030); c = mix(c, vec3(.95, .70, .25) * (.7 + .4 * smoothstep(0., -.005, tn)), fill(tn)); c = mix(c, mix(vec3(.62, .10, .14), vec3(1., .42, .36), smoothstep(0., -.010, th)), fill(th)); c = mix(c, vec3(.55, .85, 1.), fill(z)); for (int i = 0; i < 4; i++){ float hx = .022 + .014 * float(i); vec2 h = vec2(abs(q) - hx, p.y - .010); c = mix(c, vec3(1., .75, .55), fill(sdCapsule(h, vec2(0.), vec2(.005 - .008 * sq, .010), .0028))); } }
  c += vec3(1., .2, .05) * sq * (.10 + .06 * sin(G * 26.)); return c * (1. - .5 * smoothstep(.22, .55, abs(uv.y))); }
vec3 sceneColor(vec2 uv, inout float expo){
  expo *= .60; float u = sat(t / D), k = t - P[0]; vec3 bg = inBg(uv, vec3(.01, .02, .08), vec3(.05, .14, .36));
  if (S == 1){ float q = smoothstep(-.05, .15, k); vec2 p = (uv + .004 * q * vec2(sin(G * 47.), cos(G * 39.)) - vec2(.0, .060)) / mix(.86, .95, u); vec3 c = leg(bg, p, q, 0., 0.); return c + vec3(1., .2, .1) * exp(-max(k, 0.) * 5.) * step(0., k) * .2; }
  if (S == 2){ vec2 p = (uv - vec2(.05, -.10)) / 1.55; return leg(bg, p, .35 + .35 * smoothstep(0., .5, k), 0., 1.); }
  if (S == 3) return fibre(uv * rot2(.05), ease((t - .15) / max(P[0], .4)) * (1. + .03 * sin(G * 30.)));
  if (S == 4){ float f = ease(k / .7); vec2 p = (uv - vec2(-.02, .070)) / .90; vec3 c = leg(bg, p, 1. - f, f, 0.); vec2 a = p - vec2(.215, -.17 + .05 * f); float ar = min(sdCapsule(a, vec2(0., -.05), vec2(-.012, .055), .008), min(sdCapsule(a, vec2(-.012, .06), vec2(-.045, .025), .008), sdCapsule(a, vec2(-.012, .06), vec2(.020, .022), .008))); c = mix(c, vec3(.4, 1.3, .5), fill(ar) * smoothstep(-.3, 0., k)); return c + vec3(.2, 1., .4) * exp(-length(p - vec2(-.05, .09)) / .10) * .35 * f; }
  vec3 c = bg; for (int i = 0; i < 10; i++){ float f = float(i); vec2 o = vec2((mod(f, 5.) - 2.) * .108, f < 5. ? .015 : -.150 + -.0); float on = step(mod(f * 3., 10.), 5.5) * smoothstep(0., .2, t - .1 * mod(f * 3., 10.)); vec2 q = (uv - o) / .150; q.y += .0; float d = humanFront(q) * .150; vec3 k_ = mix(vec3(.16, .34, .62), vec3(1.2, .30, .12), on); c += k_ * exp(-max(d, 0.) / .010) * .35; c = mix(c, k_ * (.75 + .4 * q.y), fill(d)); c += vec3(1.6, 1., .3) * exp(-length((q - vec2(.062, .17)) / vec2(1., 2.)) / .05) * on * (.7 + .5 * sin(G * 20. + f)); } return c; }
