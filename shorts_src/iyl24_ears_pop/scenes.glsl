// Inside You Lab #24 - a plane, the ear cut open, the tube to the throat
vec3 inBg(vec2 uv, vec3 a, vec3 b){
  vec3 c = mix(a, b, smoothstep(.65, .0, length(uv * vec2(1.15, .8))));
  c *= .75 + .5 * fbm3(uv * 5. + G * .12);
  for (int i = 0; i < 16; i++){ float f = float(i); vec2 q = vec2(h11(f * 3.7) - .5, fract(h11(f * 9.1) + G * .04 * (1. + h11(f))) - .5) * vec2(.7, 1.15);
    float r = .008 + .022 * h11(f * 5.5); c += b * 1.3 * smoothstep(r, r * .55, length(uv - q)) * .35; }
  return c;
}




vec3 flesh(vec3 a, vec3 b, float d, vec2 p){ float r = smoothstep(0., -.030, d); vec3 k = mix(a, b, r * .7 + .3 * fbm(p * 22.)); return k * (.55 + .55 * r) + vec3(1., .8, .75) * smoothstep(.012, .0, abs(d + .014)) * smoothstep(-.2, .3, p.y - p.x) * .22; }
vec3 rings(vec2 p, float s, vec3 k){ return s < 0. ? vec3(0.) : k * (smoothstep(.007, .0, abs(length(p) - s * .55)) + .6 * smoothstep(.006, .0, abs(length(p) - s * .55 + .05)) * step(.05, s * .55)) * exp(-s * 2.2); }

vec3 plane_(vec3 c, vec2 uv, vec2 o, float s){ vec2 p = (uv - o) / s; float w = px / s; float bd = sdCapsule(p, vec2(-.34, 0.), vec2(.32, .0), .062 * (1. - .3 * abs(p.x))), tl = max(sdSeg(p, vec2(-.33, .02), vec2(-.42, .17)) - .032, -.1), wg = sdSeg(p, vec2(.04, -.02), vec2(-.12, -.14)) - .028; c = mix(c, vec3(.95, .18, .14), smoothstep(w, -w, tl)); c = mix(c, mix(vec3(.60, .66, .80), vec3(1.05), smoothstep(-.05, .04, p.y)), smoothstep(w, -w, bd)); c = mix(c, vec3(.06, .16, .35), smoothstep(w, -w, max(abs(p.y - .015) - .010, abs(p.x) - .27)) * step(.35, fract(p.x * 18.))); c = mix(c, vec3(.55, .62, .75), smoothstep(w, -w, wg)); return c + vec3(1.) * smoothstep(.022, .0, abs(p.y)) * smoothstep(-.42, -.5, p.x) * smoothstep(-5., -.5, p.x) * .5; }

// ear cut from the front: outer ear left, drum in the middle, tube down to the throat. bulge > 0 pushes the drum out (left), open = tube open, air = direction of the air in the tube
vec3 earCut(vec2 uv, float bulge, float open_, float air_){
  vec3 c = flesh(vec3(.52, .16, .18), vec3(.90, .50, .44), -.02 - .05 * fbm3(uv * 5.), uv) ; float bo = smoothstep(.05, -.02, length((uv - vec2(.09, .06)) / vec2(1.3, 1.)) - .20); c = mix(c, vec3(.86, .80, .68) * (.55 + .6 * smoothstep(.25, .6, vnoise(uv * 46.))), bo * .85);
  float ear = length((uv - vec2(-.300, .015)) / vec2(.62, 1.)) - .175; if (uv.x < -.17) c = mix(inBg(uv, vec3(.03, .07, .14), vec3(.10, .24, .36)), mix(vec3(.72, .40, .30), vec3(.98, .72, .58), smoothstep(0., -.06, ear)), max(fill(ear), smoothstep(-.205, -.17, uv.x + .03 * sin(uv.y * 9.))));
  float can = abs(uv.y - .015 - .012 * sin(uv.x * 16.)) - .034; can = max(can, uv.x + .012); vec3 in_ = vec3(.20, .05, .06); c = mix(c, vec3(.96, .62, .52), smoothstep(.014, .0, can)); c = mix(c, in_ * (1. + .8 * smoothstep(-.03, -.3, uv.x)), fill(can));
  float mid = length((uv - vec2(.055, .030)) / vec2(1.05, 1.)) - .066; vec2 a = vec2(.085, -.010), b = vec2(.175, -.200), e = vec2(.175, -.5); float tw = mix(.0045, .017, open_); float tu = min(sdSeg(uv, a, b) - tw, sdSeg(uv, b, e) - .036); float cav = smin(mid, tu, .012); c = mix(c, vec3(1., .66, .58), smoothstep(.014, .0, cav)); c = mix(c, vec3(.24, .06, .09), fill(cav)); c += vec3(.30, .65, 1.) * fill(mid) * (.35 + .5 * abs(bulge)) * .35;
  float q = (uv.y - .015) / .036; float dx = -.012 - .030 * bulge * max(0., 1. - q * q); float dr = max(abs(uv.x - dx) - .0042, abs(q) - 1.12); c += vec3(1., .5, .3) * exp(-max(dr, 0.) / .012) * abs(bulge) * .7; c = mix(c, vec3(1., .86, .74), fill(dr)); vec2 m = vec2(dx, .030); float os = min(sdSeg(uv, m, vec2(.028, .060)), min(sdSeg(uv, vec2(.028, .060), vec2(.060, .045)), sdSeg(uv, vec2(.060, .045), vec2(.100, .038)))) - .0062; c = mix(c, vec3(.98, .95, .84), fill(os));
  vec2 s = uv - vec2(.165, .055); float r = length(s), an = atan(s.y, s.x); float sp = abs(fract(r / .022 - an / TAU) - .5) * .022; c = mix(c, mix(vec3(.55, .30, .55), vec3(.95, .72, .92), smoothstep(.0, .008, sp)), fill(r - .050)); for (int i = 0; i < 2; i++){ vec2 h = uv - vec2(.125 + .035 * float(i), .118); float lp = abs(length(h / vec2(1., 1.2)) - .028) - .006; c = mix(c, vec3(.88, .62, .86), fill(lp)); }
  for (int i = 0; i < 26; i++){ float f = float(i); vec2 o = vec2(.055, .030) + .050 * vec2(sin(G * (1. + h11(f)) + f * 2.), cos(G * (1.2 + h11(f * 3.)) + f * 3.7)); c += vec3(.5, 1., 1.6) * smoothstep(.0050, .0015, length(uv - o)) * (i < 8 + int(18. * max(bulge, 0.)) ? 1. : 0.); }
  for (int i = 0; i < 18; i++){ float f = float(i), h = fract(G * 1.1 * air_ + h11(f * 5.)); vec2 o = h < .6 ? mix(a, b, h / .6) : mix(b, e, (h - .6) / .4); o += vec2(.008, .003) * sin(f * 7.); c += vec3(.5, 1.2, 1.8) * smoothstep(.0065, .002, length(uv - o)) * open_; } return c; }
vec3 skyP(vec2 uv, float up){ vec3 c = mix(vec3(.55, .80, 1.), vec3(.06, .22, .62), smoothstep(-.5, .5, uv.y)); vec2 q = rot2(-.25 * up) * uv + vec2(G * .22, -G * .06 * up); float n = fbm(q * vec2(3.2, 7.)); return mix(c, vec3(1.), smoothstep(.52, .74, n) * .85); }
vec3 sceneColor(vec2 uv, inout float expo){
  expo *= .68; float u = sat(t / D), k = t - P[0];
  if (S == 1){ vec3 c = skyP(uv, 1.); vec2 q = rot2(-.28) * (uv - vec2(.02 + .05 * u, .005 + .02 * sin(G * 2.))); c = plane_(c, q, vec2(0.), .52); float r = max(k, 0.); vec2 w = uv - vec2(.11, .05); return c + vec3(1.4, 1.1, .4) * smoothstep(.008, .0, abs(length(w) - r * .5)) * exp(-r * 4.) * step(0., k); }
  if (S == 2) return earCut((uv - vec2(.0, -.01)) * mix(.95, .85, u), smoothstep(-.3, .5, k) * (1. + .10 * sin(G * 9.)), 0., 0.);
  if (S == 3){ vec2 q = uv * mix(.95, 1.02, u) + vec2(.02, -.05); vec3 c = earCut(q, .9, 0., 0.); float d = sdSeg(q, vec2(.085, -.010), vec2(.175, -.200)); return c + vec3(1.5, 1.1, .3) * smoothstep(.006, .0, abs(d - .034 - .005 * sin(G * 6.))) * smoothstep(-.3, .1, k); }
  if (S == 4){ float o = ease((k + .1) / .15); vec3 c = earCut(uv * .95 + vec2(.02, -.05), .9 * (1. - o), o, 1.); vec2 w = uv * .95 + vec2(.02, -.05); return c + vec3(1.2, 1.1, .8) * smoothstep(.010, .0, abs(length(w - vec2(.02, .02)) - max(k, 0.) * .6)) * exp(-max(k, 0.) * 4.) * step(0., k); }
  if (t < D * .42){ vec3 c = skyP(uv, -1.); return plane_(c, rot2(.28) * (uv - vec2(.0, .02)), vec2(0.), .52); } return earCut((uv - vec2(.0, -.01)) * .9, -smoothstep(D * .42, D * .55, t) * (1. + .1 * sin(G * 9.)) * (1. - smoothstep(-.3, .2, k)), smoothstep(-.3, .1, k), -1.); }
