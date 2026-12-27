// How Big Really #4 - Earth and Moon to scale, one above the other. EY, MY: where they sit; 60.34 Earth radii apart
const float EY = -.415, MY = .195;
const vec3 LT = vec3(-.62, .35, .70);
float er(){ return (MY - EY) / 60.34; }
vec3 back(vec2 uv){ return space(uv * .8 + vec2(.0, G * .004), .55) * 1.3; }
vec3 pair(vec3 c, vec2 uv, float e, float ey, float my){   // e = Earth radius
  float a = length(uv - vec2(0., ey)); c += vec3(.15, .42, 1.) * exp(-max(a - e, 0.) / (e * .9 + .003)) * .55; c = mix(c, earthT(uv, vec2(0., ey), e, G * .10, normalize(LT), 1., .3, .2) * 1.5, earthMask(uv, vec2(0., ey), e));
  float m = e * .2727; c += vec3(.6, .65, .8) * exp(-max(length(uv - vec2(0., my)) - m, 0.) / (m * .8 + .004)) * .20; return mix(c, moon(uv, vec2(0., my), m, .3, normalize(LT)) * 1.5, moonMask(uv, vec2(0., my), m)); }
vec3 rings(vec3 c, vec2 uv, float on){ for (int i = 0; i < 2; i++){ vec2 p = uv - vec2(0., i == 0 ? EY : MY); float r = .030 + .004 * sin(G * 4.); c += (i == 0 ? vec3(.3, .8, 1.4) : vec3(1.3, 1.1, .4)) * smoothstep(.0022, .0006, abs(length(p) - r)) * on * .9; } return c; }
vec3 gas(vec2 d, int k){     // a planet disc in unit coordinates
  float rr = dot(d, d); vec3 n = vec3(d, sqrt(max(1. - rr, 0.))); float y = n.y, x = atan(n.x, n.z) + G * .25; vec3 c; float tb = fbm3(vec2(x * 3., y * 9.) + float(k) * 7. + fbm3(vec2(x * 5., y * 16.)));
  if (k == 0) c = mix(vec3(.30, .28, .27), vec3(.62, .58, .54), fbm3(vec2(x, y) * 9.)); else if (k == 1) c = mix(vec3(.80, .52, .22), vec3(1., .86, .56), tb); else if (k == 2) c = mix(vec3(.45, .14, .06), vec3(.95, .42, .20), fbm3(vec2(x, y) * 4.) * 1.2); 
  else if (k == 3){ float b = sin(y * 21. + (tb - .5) * 2.8) * .5 + .5; c = mix(vec3(.60, .28, .12), vec3(.98, .84, .64), b); vec2 s = vec2(n.x - .30, (y + .34) * 1.8); c = mix(c, vec3(.78, .20, .08), smoothstep(.24, .17, length(s))); }
  else if (k == 4) c = mix(vec3(.72, .55, .30), vec3(1., .88, .62), sin(y * 17. + tb * .8) * .5 + .5); else if (k == 5) c = mix(vec3(.38, .74, .80), vec3(.66, .93, .95), .5 + .5 * y); else c = mix(vec3(.08, .20, .72), vec3(.25, .48, 1.), tb);
  float df = max(dot(n, normalize(LT)), 0.); return c * (.10 + 1.35 * df); }
vec3 line_(vec2 uv){
  float dist = MY - EY + .02, f = dist / 405.5;   // units per 1000 km, Moon near its farthest
  vec3 c = back(uv); float ey = EY - .01, my = MY + .01; c = pair(c, uv, 6.371 * f, ey, my); float y = ey + 6.371 * f + .006;
  float D_[7] = float[7](4.88, 12.10, 6.78, 139.82, 116.46, 50.72, 49.24); int O[7] = int[7](0, 1, 2, 3, 4, 5, 6);
  for (int i = 0; i < 7; i++){ float r = D_[i] * f * .5, a = easeOut((t - .10 - .14 * float(i)) / .38); vec2 p = vec2((i % 2 == 0 ? -1. : 1.) * .75 * (1. - a), y + r); y += 2. * r + .0008; vec2 d = (uv - p) / r;
    if (i == 4){ vec2 q = rot2(.12) * d; float e = length(q * vec2(1., 4.2)); float rg = smoothstep(1.24, 1.28, e) * smoothstep(2.27, 2.22, e) * (.55 + .45 * sin(e * 34.)) * step(.05, abs(e - 1.98)); float fr = step(q.y, 0.) + step(1., length(d)); c = mix(c, vec3(.95, .80, .55) * .9, rg * .85 * min(fr, 1.)); if (rg * step(q.y, 0.) > .3) continue; }
    c = mix(c, gas(d, i), smoothstep(1. + px / r, 1. - px / r, length(d))); }
  return c; }
vec3 drive(vec2 uv, float u){
  float hor = -.045; vec3 c = back(uv) + vec3(.10, .07, .22) * exp(-abs(uv.y - hor) * 7.); vec2 mc = vec2(0., .105); float mr = .098 + .010 * u; c += vec3(.55, .60, .80) * exp(-max(length(uv - mc) - mr, 0.) / .05) * .40; c = mix(c, moon(uv, mc, mr, .3, normalize(vec3(-.4, .3, .9))) * 1.25, moonMask(uv, mc, mr));
  float hl = hor + .018 * fbm3(vec2(uv.x * 9., 2.)) ; if (uv.y < hl) c = vec3(.014, .012, .035);
  if (uv.y < hor){ float z = .055 / (hor - uv.y), x = uv.x * z / .055 * .30, fw = z / 420.; float zz = z * 6. + G * 26.; c = mix(vec3(.030, .028, .060), vec3(.060, .055, .10), vnoise(vec2(x * 8., zz * .7))); float rd = smoothstep(.62 + fw, .62 - fw, abs(x)); c = mix(c, vec3(.045, .045, .062) * (.8 + .4 * vnoise(vec2(x * 60., zz * 6.))), rd); c = mix(c, vec3(.95), rd * smoothstep(.022 + fw, .014, abs(abs(x) - .56)) * .85); c = mix(c, vec3(1., .80, .15), rd * smoothstep(.022 + fw, .014, abs(x)) * step(fract(zz * .16), .5)); c += vec3(1., .92, .70) * exp(-pow((x - .28) / .22, 2.)) * smoothstep(.10, .20, z) * exp(-z * 1.1) * .22; c *= mix(1., .4, smoothstep(.2, 2.5, z)); }
  vec2 p = (uv - vec2(.092 + .003 * sin(G * 1.7), -.315 + .0016 * sin(G * 23.))) / .185; float sh = length((p - vec2(0., -.30)) * vec2(1., 5.)); c *= mix(.15, 1., smoothstep(.35, .62, sh)); float bd = sdBox(p - vec2(0., -.10), vec2(.43, .10)) - .06; float cab = max(sdBox(p - vec2(0., .10), vec2(.40 - .32 * (p.y - .0), .16)) - .03, -.5); float ty = min(sdBox(p - vec2(-.36, -.25), vec2(.055, .06)), sdBox(p - vec2(.36, -.25), vec2(.055, .06))) - .02; float w = px / .185;
  c = mix(c, vec3(.012), smoothstep(w, -w, ty)); vec3 pc = mix(vec3(.45, .02, .03), vec3(1., .12, .08), smoothstep(-.25, .25, p.y)); c = mix(c, pc, smoothstep(w, -w, min(bd, cab))); c = mix(c, mix(vec3(.02, .03, .07), vec3(.25, .30, .45), smoothstep(.02, .22, p.y + .15 * p.x)), smoothstep(w, -w, sdBox(p - vec2(0., .115), vec2(.31 - .32 * (p.y - .0), .095)) - .02));
  for (int e = -1; e < 2; e += 2){ vec2 q = p - vec2(.375 * float(e), -.065); float l = sdBox(q, vec2(.075, .030)) - .015; c = mix(c, vec3(2.2, .25, .12), smoothstep(w, -w, l)); c += vec3(1., .08, .04) * exp(-max(l, 0.) / .10) * .55; } c = mix(c, vec3(.85, .85, .80), smoothstep(w, -w, sdBox(p - vec2(0., -.10), vec2(.11, .032)))); return c; }
vec3 sceneColor(vec2 uv, inout float expo){
  float u = clamp(t / D, 0., 1.), e = er();
  if (S == 1){ float k = ease((t - P[0] + .05) / .85); float R_ = exp(mix(log(.128), log(e), k)); float ey = mix(-.215, EY, k), my = mix(.115, MY, k); vec3 c = pair(back(uv * mix(1., 1.3, k)), uv, R_ * (1. + .03 * sin(G) * (1. - k)), ey, my); return rings(c, uv, smoothstep(.8, 1., k)); }
  if (S == 2){ vec3 c = pair(back(uv), uv, e, EY, MY); float n = floor(clamp((t - .05) / (D * .62), 0., 1.) * 29.); for (int i = 1; i <= 29; i++){ if (float(i) > n) break; vec2 p = vec2(0., EY + 2. * e * 1.0057 * float(i)); if (abs(uv.y - p.y) < e * 1.3) { float b = 1. + 1.2 * exp(-abs(n - float(i)) * .8); c += vec3(.15, .42, 1.) * exp(-max(length(uv - p) - e, 0.) / .004) * .30; c = mix(c, earthT(uv, p, e * .97, G * .10 + float(i), normalize(LT), 1., .3, .2) * 1.7 * b, earthMask(uv, p, e * .97)); } } return rings(c, uv, 1. - ease(t * 2.)); }
  if (S == 3) return line_(uv); if (S == 4) return drive(uv, u);
  vec3 c = rings(pair(back(uv), uv, e, EY, MY), uv, 1.); float q = (t - P[0]) / 1.28; float a = step(0., q); float y = mix(EY, MY, clamp(q, 0., 1.)); vec2 p = uv - vec2(0., y); c += vec3(.5, .85, 1.3) * a * (exp(-length(p) / .012) * 1.6 * step(q, 1.05) + smoothstep(.0030, .0008, abs(uv.x)) * step(EY, uv.y) * step(uv.y, y) * .55 * (.35 + exp(-(y - uv.y) * 6.)) + exp(-abs(uv.x) / .012) * step(EY, uv.y) * step(uv.y, y) * .22);
  float h = q - 1.; if (h > 0.) c += vec3(.7, .9, 1.3) * smoothstep(.006, .0, abs(length(uv - vec2(0., MY)) - .04 - h * .35)) * exp(-h * 2.5) + vec3(.7, .9, 1.2) * exp(-length(uv - vec2(0., MY)) / .03) * exp(-h * 1.4); return c;
}
