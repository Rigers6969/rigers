// Day 4 - What Happens If You Stay Awake for 24 Hours?   (hologram body scan in the lab)

const vec3 HOLO = vec3(.25, .85, 1.);
const vec3 HRED = vec3(1., .22, .18);
const vec3 HGRN = vec3(.3, 1., .55);
const vec3 HPUR = vec3(.75, .35, 1.);
const vec3 HORG = vec3(1., .55, .15);

// burger icon for the cravings (unit ~ .1)
float burger(vec2 p){
  float top = max(length(p / vec2(1., .72)) - .5, -p.y + .02);
  float bot = sdBox(p - vec2(0., -.26), vec2(.48, .06)) - .04;
  return min(top, bot);
}
vec3 drawBurger(vec3 col, vec2 uv, vec2 c, float s, float amt){
  vec2 p = (uv - c) / s;
  if (dot(p, p) > 1.2) return col;
  float bun = burger(p) * s;
  float patty = (sdBox(p - vec2(0., -.11), vec2(.5, .05)) - .03) * s;
  float lettuce = (abs(p.y + .03 + .02 * sin(p.x * 40.)) - .03) * s;
  lettuce = max(lettuce, abs(p.x) - .52);
  vec3 c0 = col;
  c0 = mix(c0, vec3(.95, .6, .2), fill(bun) * amt);
  c0 = mix(c0, vec3(.35, .5, .1) * 1.4, fill(lettuce) * amt);
  c0 = mix(c0, vec3(.35, .15, .06), fill(patty) * amt);
  c0 += vec3(1., .6, .2) * exp(-max(min(bun, patty), 0.) / (s * .12)) * .25 * amt;
  return c0;
}

vec3 thermometer(vec3 col, vec2 uv, vec2 c, float lvl, vec3 tc){
  float tube = sdBox(uv - c - vec2(0., .07), vec2(.012, .1)) - .008;
  float bulb = length(uv - c - vec2(0., -.04)) - .026;
  float glass = min(tube, bulb);
  col = mix(col, col * .4 + vec3(.06, .08, .12), fill(glass));
  col += vec3(.7) * stroke(glass, .002);
  float liq = min(sdBox(uv - c - vec2(0., -.03 + lvl * .09), vec2(.006, .005 + lvl * .09)), length(uv - c - vec2(0., -.04)) - .018);
  col = mix(col, tc * 1.3, fill(liq));
  return col;
}

vec3 body(vec3 col, vec2 uv, vec2 feet, float hgt, vec3 tint){
  return holoBody(col, uv, feet, hgt, tint, 1.);
}

vec3 sceneColor(vec2 uv, inout float expo){
  float u = clamp(t / D, 0., 1.);
  vec3 col = labBg(uv, G);
  vec2 feet = vec2(0., -.33);
  float hg = .54;

  if (S == 1 || S == 9){                // the subject in the scanner
    float z = S == 1 ? 1. - .06 * u : .94 + .06 * u;
    vec2 v = uv * z;
    col = labBg(v, G);
    col = body(col, v, feet, hg, HOLO);
    col = organ(col, v, feet, hg, vec2(0., .925), vec2(.045, .04), HOLO, .5);
    col = organ(col, v, feet, hg, vec2(.025, .69), vec2(.028, .03), HRED, .5 + .5 * pow(.5 + .5 * sin(G * 7.), 8.));
  } else if (S == 2){                   // adenosine piling up in the brain
    float H = 1.7;
    vec2 f = vec2(0., .03 - .925 * H);
    col = body(col, uv, f, H, HOLO);
    vec2 hc = f + vec2(0., .925) * H;
    float amt = .3 + .7 * ease(u);
    col = organ(col, uv, f, H, vec2(0., .93), vec2(.047, .042), HPUR, amt);
    // particles drifting in and gathering
    for (int i = 0; i < 26; i++){
      float fi = float(i);
      float a = fi * 2.399 + G * .4;
      float r0 = .25 + .12 * h11(fi * 3.1);
      float k = fract(h11(fi * 7.7) + t * .35);
      float rr = mix(r0, .02 + .05 * h11(fi), ease(k * 1.4)) ;
      vec2 pp = hc + rr * vec2(cos(a), sin(a) * .85);
      float dd = length(uv - pp);
      col += HPUR * (smoothstep(.007, .004, dd) * 1.2 + exp(-dd / .012) * .35) * smoothstep(0., .15, k) * (amt * .6 + .4);
    }
  } else if (S == 3){                   // reactions like after a drink: double vision, sway
    float sway = .012 * sin(G * 2.3);
    vec2 f = feet + vec2(sway, 0.);
    vec3 a = body(vec3(0.), uv, f + vec2(-.012, 0.), hg, vec3(1., .3, .3));
    vec3 b = body(vec3(0.), uv, f + vec2(.012, 0.), hg, vec3(.3, .9, 1.));
    col = col + (a + b) * .65;
    col = organ(col, uv, f, hg, vec2(0., .925), vec2(.045, .04), HORG, .6 + .3 * sin(G * 3.));
  } else if (S == 4){                   // 4 a.m.: body temperature near its lowest
    float k = ease(u * 1.3);
    vec3 tint = mix(HOLO, vec3(.35, .5, 1.), k);
    col = body(col, uv, feet, hg, tint);
    // frost sparkles
    for (int i = 0; i < 18; i++){
      float fi = float(i);
      vec2 pp = vec2(h11(fi * 5.3) - .5, h11(fi * 9.1) - .5) * vec2(.5, .8);
      pp.y += fract(G * .05 + h11(fi)) * .1;
      float tw = pow(.5 + .5 * sin(G * 4. + fi * 2.), 6.);
      float dd = length(uv - pp);
      col += vec3(.7, .85, 1.) * (exp(-dd / .004) * 1.5 + exp(-abs((uv - pp).x) / .0015) * exp(-abs((uv - pp).y) / .02) * .6) * tw * k;
    }
    col = thermometer(col, uv, vec2(.19, -.05), mix(.75, .15, k), mix(HORG, vec3(.3, .6, 1.), k));
  } else if (S == 5){                   // microsleeps: the eyelids drop for a moment
    float H = 1.5;
    vec2 f = vec2(0., .0 - .915 * H);
    col = body(col, uv, f, H, HOLO);
    col = organ(col, uv, f, H, vec2(-.023, .918), vec2(.014, .008), HOLO, 1.);
    col = organ(col, uv, f, H, vec2(.023, .918), vec2(.014, .008), HOLO, 1.);
    float c1 = smoothstep(P[0] - .12, P[0], t) * (1. - smoothstep(P[1], P[1] + .1, t));
    float c2 = smoothstep(P[2] - .1, P[2], t) * (1. - smoothstep(P[3], P[3] + .08, t));
    float cl = max(c1, c2);
    float open = 1. - cl;
    float g = open * (.75 - .2 * pow(uv.x / .3, 2.));
    float shut = clamp(step(.02 + g, uv.y) + step(uv.y, .02 - g), 0., 1.);
    col = mix(col, vec3(0.), shut);
    // glitch tear while closing
    if (cl > .05 && cl < .95){
      float row = floor(uv.y * 60.);
      col.r = col.r * (1. + .8 * step(.8, h11(row + floor(G * 30.))));
    }
  } else if (S == 6){                   // hungrier: stomach lights up, burgers float in
    float H = .9;
    vec2 f = vec2(0., -.22 - .6 * H);
    col = body(col, uv, f, H, HOLO);
    float pulse = .6 + .4 * pow(.5 + .5 * sin(G * 6.), 4.);
    col = organ(col, uv, f, H, vec2(.03, .58), vec2(.05, .035), HORG, pulse * ease(u * 3.));
    for (int i = 0; i < 3; i++){
      float fi = float(i);
      float a = fi * 2.1 + G * .7;
      vec2 c = vec2(0., .1) + vec2(.2 * cos(a), .1 * sin(a) + .03 * sin(G * 2. + fi));
      col = drawBurger(col, uv, c, .055, ease(u * 2.5 - fi * .3));
    }
  } else if (S == 7){                   // hour 24: like being legally drunk - red alert
    float sway = .02 * sin(G * 2.7);
    vec2 f = feet + vec2(sway, 0.);
    float alarm = .5 + .5 * step(.5, fract(G * 2.));
    vec3 a = body(vec3(0.), uv, f + vec2(-.018, 0.), hg, vec3(1., .25, .2));
    vec3 b = body(vec3(0.), uv, f + vec2(.018, 0.), hg, vec3(1., .5, .3));
    col = col * mix(vec3(1.), vec3(1.4, .5, .5), .5 * alarm) + (a + b) * .7;
    col += vec3(1., .1, .05) * .08 * alarm * smoothstep(.15, .5, length(uv * vec2(1.5, .9)));
  } else if (S == 8){                   // one good night of sleep: lying down, recharging
    vec2 c = vec2(.0, -.06);
    vec2 q = rot2(-1.5708) * (uv - c);           // body lying on its back
    float k = ease(u * 1.2);
    vec3 tint = mix(HRED, HGRN, k);
    col = holoBody(col, q + c, c + vec2(0., -.23), .46, tint, 0.);
    float bed = sdBox(uv - vec2(0., -.185), vec2(.29, .006));
    col += tint * (fill(bed) * .6 + exp(-max(bed, 0.) / .01) * .2);
  }
  return col;
}
