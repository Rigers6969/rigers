// Day 8 - What Happens If You Hold Your Breath Too Long?   (hologram body, lungs, CO2)

const vec3 HOLO = vec3(.25, .85, 1.);
const vec3 O2C = vec3(.3, .6, 1.);
const vec3 CO2C = vec3(1., .45, .15);
const vec3 HRED = vec3(1., .2, .15);
const vec3 HGRN = vec3(.3, 1., .55);

// lungs in body units (feet 0, head 1): two lobes with a flat inner edge, a concave base and the heart notch
float lungSDF(vec2 p){
  vec2 a = vec2(abs(p.x), p.y);
  vec2 q = a - vec2(.064, .70);
  float rx = .052 * (1. - .42 * smoothstep(-.01, .095, q.y));       // narrower towards the top (apex)
  float d = (length(q / vec2(rx, .097)) - 1.) * min(rx, .097);
  d = max(d, .611 + .018 * (1. - pow(a.x / .12, 2.)) - p.y);       // sits on the domed diaphragm
  d = max(d, .013 - a.x);                                          // gap in the middle
  d = max(d, -(length(p - vec2(.026, .638)) - .034));               // notch for the heart (viewer's right)
  return d;
}
float bronchi(vec2 p){
  vec2 a = vec2(abs(p.x), p.y);
  float d = sdCapsule(a, vec2(0., .875), vec2(0., .768), .0085);
  d = min(d, sdCapsule(a, vec2(0., .768), vec2(.044, .736), .0065));
  d = min(d, sdCapsule(a, vec2(.044, .736), vec2(.072, .772), .0045));
  d = min(d, sdCapsule(a, vec2(.044, .736), vec2(.086, .702), .0045));
  d = min(d, sdCapsule(a, vec2(.044, .736), vec2(.062, .652), .0045));
  d = min(d, sdCapsule(a, vec2(.072, .772), vec2(.068, .798), .0028));
  d = min(d, sdCapsule(a, vec2(.072, .772), vec2(.093, .786), .0028));
  d = min(d, sdCapsule(a, vec2(.086, .702), vec2(.106, .716), .0028));
  d = min(d, sdCapsule(a, vec2(.086, .702), vec2(.1, .672), .0028));
  d = min(d, sdCapsule(a, vec2(.062, .652), vec2(.088, .636), .0028));
  d = min(d, sdCapsule(a, vec2(.062, .652), vec2(.046, .628), .0028));
  return d;
}
vec3 lungs(vec3 col, vec2 uv, vec2 feet, float hg, vec3 c, float amt, float infl){
  if (amt <= 0.) return col;
  vec2 p = (uv - feet) / hg;
  p = vec2(0., .70) + (p - vec2(0., .70)) / vec2(infl, mix(1., infl, .6));
  float d = lungSDF(p) * hg;
  float inside = fill(d);
  float rim = exp(-abs(d) / max(hg * .0028, px));
  float tex = fbm3(p * 70. + vec2(0., G * .3));
  float alv = smoothstep(.55, .75, vnoise(p * 260.));
  col = mix(col, col * .45, inside * .55 * amt);
  col += c * inside * (.2 + .35 * tex + .18 * alv) * amt;
  col += c * inside * .25 * smoothstep(.0, -.03 * hg, d) * amt;     // brighter core
  col += c * rim * 1.15 * amt;
  col += c * exp(-max(d, 0.) / (hg * .02)) * .14 * amt;
  float br = bronchi(p) * hg;
  col += mix(c, vec3(1.), .55) * (fill(br) * .85 + exp(-max(br, 0.) / (hg * .005)) * .25) * amt;
  return col;
}

vec3 diaphragm(vec3 col, vec2 uv, vec2 feet, float hg, float jerk, vec3 c){
  vec2 q = (uv - feet) / hg;
  float y = .607 + .018 * (1. - pow(q.x / .12, 2.)) - .012 * jerk;
  float d = abs(q.y - y) * hg;
  float on = smoothstep(.125, .11, abs(q.x));
  col += c * exp(-d / max(hg * .003, px)) * on * (.6 + .9 * jerk);
  return col;
}

// gas particles in the bloodstream around the chest
vec3 gas(vec3 col, vec2 uv, vec2 feet, float hg, vec3 c, float n, float tt){
  for (int i = 0; i < 40; i++){
    float fi = float(i);
    if (fi > n) break;
    vec2 bp = vec2((h11(fi * 1.3) - .5) * .22, .6 + .2 * h11(fi * 2.9));
    bp += .01 * vec2(sin(tt * 2. + fi), cos(tt * 1.7 + fi * 1.3));
    vec2 p = feet + bp * hg;
    float d = length(uv - p);
    col += c * (smoothstep(.0065, .004, d) * 1.1 + exp(-d / .01) * .3);
  }
  return col;
}

vec3 water(vec3 col, vec2 uv, float tt){
  col = mix(col, col * vec3(.3, .6, 1.) + vec3(.0, .04, .1), .75);
  float c = pow(.5 + .5 * sin(uv.x * 40. + sin(uv.y * 30. + tt) * 2. + tt), 8.) * pow(.5 + .5 * sin(uv.y * 35. - tt * .8 + uv.x * 10.), 6.);
  col += vec3(.3, .6, 1.) * c * .2;
  for (int i = 0; i < 16; i++){
    float fi = float(i);
    vec2 bp = vec2(h11(fi * 4.1) - .5, -.5 + fract(h11(fi * 7.3) + tt * (.08 + .06 * h11(fi)))) * vec2(.5, 1.);
    bp.x += .01 * sin(tt * 3. + fi);
    col += vec3(.6, .85, 1.) * stroke(length(uv - bp) - .006 - .004 * h11(fi * 3.), .0015) * .8;
  }
  return col;
}

vec3 sceneColor(vec2 uv, inout float expo){
  float u = clamp(t / D, 0., 1.);
  vec3 col = labBg(uv, G);
  vec2 feet = vec2(0., -.33);
  float hg = .54;
  float H2 = 1.25;
  vec2 f2 = vec2(0., .06 - .69 * H2);     // chest close-up (chest centre at uv y .06)

  if (S == 1 || S == 9){                    // taking a deep breath and holding it
    float z = S == 1 ? 1. - .06 * u : .94 + .06 * u;
    vec2 v = uv * z;
    col = labBg(v, G);
    col = holoBody(col, v, feet, hg, HOLO, 1.);
    col = lungs(col, v, feet, hg, O2C, 1., 1. + .06 * sin(G * 1.5) * float(S == 9));
  } else if (S == 2){                       // plenty of oxygen
    col = holoBody(col, uv, f2, H2, HOLO, 0.);
    col = lungs(col, uv, f2, H2, O2C, 1., 1.);
    col = gas(col, uv, f2, H2, O2C, 26., G);
  } else if (S == 3){                       // CO2 builds up - that's the urge
    float k = ease(u);
    col = holoBody(col, uv, f2, H2, mix(HOLO, vec3(1., .6, .3), k * .5), 0.);
    col = lungs(col, uv, f2, H2, mix(O2C, CO2C, k), 1., 1.);
    col = gas(col, uv, f2, H2, O2C, 26. * (1. - k), G);
    col = gas(col, uv + vec2(.013, .021), f2, H2, CO2C, 4. + 34. * k, G * 1.3);
  } else if (S == 4){                       // the diaphragm spasms
    float sp = pow(max(0., sin(t * 7.)), 12.);
    vec2 jf = f2 + vec2(0., -.006 * sp);
    col = holoBody(col, uv, jf, H2, mix(HOLO, HRED, .35 + .3 * sp), 0.);
    col = lungs(col, uv, jf, H2, CO2C, 1., 1. - .05 * sp);
    col = diaphragm(col, uv, jf, H2, sp, HRED);
    col = gas(col, uv + vec2(.013, .021), jf, H2, CO2C, 38., G * 1.6);
    col += HRED * .1 * sp;
  } else if (S == 5){                       // you black out
    float k = ease((t - .15) / max(D - .25, .1));
    col = holoBody(col, uv, f2, H2, mix(HOLO, HRED, .6), 0.);
    col = lungs(col, uv, f2, H2, CO2C, 1., 1.);
    float r = length(uv * vec2(1.5, 1.));
    float edge = mix(1.1, -.05, k);
    col *= smoothstep(edge, edge - .3, r) * (1. - .4 * k);
  } else if (S == 6){                       // the body breathes on its own
    float k = ease(t / .9);
    col = holoBody(col, uv, f2, H2, mix(HOLO * .3, HGRN, k), 0.);
    float infl = 1. + .1 * sin(clamp(t, 0., 9.) * 3.) * k;
    col = lungs(col, uv, f2, H2, mix(CO2C, O2C, k), 1., infl);
    col = gas(col, uv, f2, H2, O2C, 30. * k, G);
    col *= .25 + .75 * k;
  } else if (S == 7){                       // in water: deadly
    float k = ease(u * 2.);
    col = holoBody(col, uv, feet + vec2(0., .02 * sin(G)), hg, mix(HOLO, HRED, .5 * k), 0.);
    col = lungs(col, uv, feet + vec2(0., .02 * sin(G)), hg, HRED, k, 1.);
    col = water(col, uv, G);
    float alarm = .5 + .5 * step(.5, fract(G * 2.));
    col += HRED * .08 * alarm * smoothstep(.15, .55, length(uv * vec2(1.5, .9))) * k;
  } else if (S == 8){                       // freedivers: over 11 minutes
    vec2 c = vec2(0., -.02);
    vec2 q = rot2(-1.5708) * (uv - c);           // gliding horizontally
    col = mix(vec3(0., .02, .06), vec3(.0, .08, .18), smoothstep(-.5, .5, uv.y));
    col = holoBody(col, q + c, c + vec2(0., -.25), .5, HOLO, 0.);
    col = lungs(col, q + c, c + vec2(0., -.25), .5, O2C, 1., 1.);
    col = water(col, uv, G);
    expo = 1.15;
  }
  if (S >= 2 && S <= 6) col *= mix(1., .32, smoothstep(.15, .27, uv.y));
  return col;
}
