// Day 11 - What If Earth Stopped Spinning for 5 Seconds?

const vec3 YEL3 = vec3(1., .85, .2);
const vec3 HRED = vec3(1., .22, .15);
const vec3 HGRN = vec3(.3, 1., .55);
const vec3 CYAN3 = vec3(.3, .85, 1.);
const float GY = -.31;                    // street level in the city shots

// Earth with a glowing equator and a marker riding on it (marker at longitude mk, relative to the texture)
vec3 earthEq(vec2 p, vec2 c, float r, float spin, vec3 L, float pitch, float eqAmt, float mk){
  vec3 col = earthT(p, c, r, spin, L, 1., 0., pitch);
  vec2 d = (p - c) / r; float rr = dot(d, d);
  if (rr < 1.){
    vec3 n = vec3(d, sqrt(1. - rr));
    vec3 nr = n;
    nr.yz = rot2(-pitch) * nr.yz;
    nr.xz = rot2(spin) * nr.xz;
    float lat = asin(clamp(nr.y, -1., 1.)); float lon = atan(nr.x, nr.z);
    float w = max(.012, 1.5 * px / r / max(n.z, .2));
    col += YEL3 * smoothstep(w, w * .3, abs(lat)) * eqAmt * (.5 + .5 * n.z) * 1.4;
    float dl = abs(mod(lon - mk + PI, TAU) - PI);
    float m = length(vec2(dl * cos(lat), lat));
    col += HRED * (smoothstep(.07, .04, m) * 3. + exp(-m / .08) * .6) * eqAmt * step(0., n.z);
  }
  return col;
}

// little runner/person silhouette (feet at origin, unit = height), flying: rotate around the middle
vec3 dude(vec3 col, vec2 uv, vec2 feet, float h, float ang, vec3 c){
  vec2 mid = feet + vec2(0., h * .5);
  vec2 q = rot2(ang) * (uv - mid) + vec2(0., h * .5);
  float d = person(q / h) * h;
  col = mix(col, c, fill(d));
  col += CYAN3 * exp(-abs(d) / .002) * .5;
  return col;
}

// speed streaks moving right (east). amt: 0..1
vec3 streaks(vec3 col, vec2 uv, float amt, float tt, vec3 sc, float yLo, float yHi){
  if (amt <= 0.) return col;
  for (int i = 0; i < 26; i++){
    float fi = float(i);
    float y = mix(yLo, yHi, h11(fi * 3.7));
    float len = .08 + .2 * h11(fi * 1.9);
    float x = -.45 + fract(h11(fi * 5.3) + tt * (1.5 + 1.5 * h11(fi))) * 1.2;
    float d = sdCapsule(uv, vec2(x - len, y), vec2(x, y), .0015 + .002 * h11(fi * 9.));
    col += sc * exp(-max(d, 0.) / .002) * amt * (.4 + .6 * h11(fi * 7.)) * smoothstep(x - len, x, uv.x);
  }
  return col;
}

vec3 street(vec2 uv, float shakeT){
  vec3 col = city(uv * vec2(1., .9) + vec2(0., .05), 0., shakeT);
  if (uv.y < GY){
    col = mix(vec3(.06, .065, .08), vec3(.03, .035, .045), smoothstep(GY, -.5, uv.y));
    col = mix(col, vec3(.9, .8, .4), stroke(uv.y - (GY - .07), .002) * step(.5, fract(uv.x * 8.)));
  }
  col = mix(col, vec3(.15, .15, .18), stroke(uv.y - GY, .0025));
  return col;
}

// a car silhouette (side), c = bottom centre
vec3 car(vec3 col, vec2 uv, vec2 c, float s, float ang, vec3 paint){
  vec2 q = rot2(ang) * (uv - c - vec2(0., s * .3)) / s;
  float body = sdBox(q - vec2(0., -.05), vec2(.95, .2)) - .08;
  body = min(body, sdBox(q - vec2(-.1, .25), vec2(.5, .16)) - .08);
  float wh = min(length(q - vec2(-.55, -.3)) - .2, length(q - vec2(.55, -.3)) - .2);
  col = mix(col, paint * (.6 + .4 * smoothstep(-.3, .3, q.y)), fill(body * s));
  col = mix(col, vec3(.15, .25, .35), fill((sdBox(q - vec2(-.1, .25), vec2(.42, .1)) - .04) * s));
  col = mix(col, vec3(.02), fill(wh * s));
  return col;
}

vec3 sceneColor(vec2 uv, inout float expo){
  float u = clamp(t / D, 0., 1.);
  vec3 col = vec3(0.);
  vec3 L = normalize(vec3(-.7, .35, .6));

  if (S == 1 || S == 9 || S == 10){       // Earth spinning in space
    float z = S == 1 ? 1. - .06 * u : S == 10 ? .94 + .06 * u : 1.;
    vec2 v = uv * z;
    col = space(v * .9 + vec2(3., 1.), .35) * .8;
    vec2 c = vec2(0., -.02);
    float r = .2;
    float sp = G * .6;
    col = col * (1. - earthMask(v, c, r)) + earthT(v, c, r, sp, L, 1., .41, .25);
    col = axisLine(col, v, c, r, .41, vec3(1., .85, .2), .8);
    expo = 1.05;
  } else if (S == 2){                     // the equator: 1,670 km/h
    col = space(uv * .9 + vec2(5., 2.), .3) * .8;
    vec2 c = vec2(0., -.02);
    float r = .25;
    float sp = G * .5;
    col = col * (1. - earthMask(uv, c, r)) + earthEq(uv, c, r, sp, L, .2, ease(u * 3.), 0.);
    expo = 1.05;
  } else if (S == 3){                     // you move with it: faster than sound
    col = space(uv * .9 + vec2(G * .25, 1.), .4) * .7;
    col = streaks(col, uv, .6, G * .4, vec3(.6, .8, 1.), -.05, .45);
    vec2 c = vec2(0., -.86);
    float r = .8;
    col = col * (1. - earthMask(uv, c, r)) + earthT(uv, c, r, G * .35 + 3.6, normalize(vec3(-.4, .7, .6)), 1., 0., .15) * .75;
    col = dude(col, uv, vec2(0., -.06 + .002), .07, 0., vec3(.01));
    col = mix(col, YEL3, stroke(length(uv - vec2(0., -.025)) - .055, .0025) * (.6 + .4 * sin(G * 6.)));
    expo = 1.05;
  } else if (S == 4){                     // the planet stops, you don't
    float ts = .25;
    float k = max(t - ts, 0.);
    col = street(uv, k);
    vec2 f = vec2(-.1 + k * .2, GY + .002 + .1 * min(k, 1.));
    col = streaks(col, uv, smoothstep(ts, ts + .15, t) * .8, G * .5, vec3(1.), GY + .02, .15);
    col = dude(col, uv, f, .16, -min(k * 1.5, 1.3), vec3(.02, .02, .03));
    expo = 1.;
  } else if (S == 5){                     // everything keeps flying east, even the ocean
    col = street(uv, t + .4);
    float k = t + .5;
    // the ocean surging in from the west (left)
    float front = -.6 + k * .28;
    float h = GY + .2 * smoothstep(front - .3, front, uv.x) * (1. - smoothstep(front, front + .02, uv.x)) + .02 * sin(uv.x * 40. + G * 8.);
    float water = smoothstep(px, -px, uv.y - h) * step(uv.x, front + .02);
    vec3 wc = mix(vec3(.02, .12, .25), vec3(.15, .45, .7), smoothstep(h - .15, h, uv.y)) * (.8 + .3 * fbm3(vec2(uv.x * 20. - G * 6., uv.y * 30.)));
    wc = mix(wc, vec3(.9, .97, 1.), smoothstep(h - .012, h - .002, uv.y) * (.6 + .4 * fbm3(uv * 80. + G * 5.)));
    col = mix(col, wc, water);
    col = car(col, uv, vec2(-.05 + k * .22, GY + .05 + .1 * k * k), .07, -k * 1.5, vec3(.85, .12, .1));
    col = car(col, uv, vec2(.12 + k * .18, GY + .02 + .05 * k), .05, -k * 2.1, vec3(.15, .4, .9));
    col = dude(col, uv, vec2(.02 + k * .3, GY + .2 + .05 * sin(k * 3.)), .1, -2.2 - k, vec3(.02));
    col = streaks(col, uv, .9, G * .55, vec3(1.), GY, .2);
    expo = 1.;
  } else if (S == 6){                     // the air: faster than any hurricane
    col = street(uv, .5 + t * .7);
    col = mix(col, vec3(.45, .38, .3), .35 + .15 * fbm3(vec2(uv.x * 3. - G * 4., uv.y * 6.)));
    col = streaks(col, uv, 1., G * .8, vec3(1., .95, .85), GY, .45);
    col = streaks(col, uv + vec2(.3, .07), 1., G * .7 + 3., vec3(1., .95, .85), GY, .45);
    // debris
    for (int i = 0; i < 20; i++){
      float fi = float(i);
      vec2 p = vec2(-.4 + fract(h11(fi * 2.3) + G * (.9 + h11(fi))) * .9, mix(GY, .3, h11(fi * 6.1)));
      vec2 q = rot2(G * 10. + fi) * (uv - p);
      col = mix(col, vec3(.08), fill(sdBox(q, vec2(.008, .004) * (1. + 2. * h11(fi * 4.)))));
    }
    expo = 1.;
  } else if (S == 7){                     // the damage hits at once: dust storm around the equator
    col = space(uv * .9 + vec2(8., 4.), .3) * .8;
    vec2 c = vec2(0., -.02);
    float r = .22;
    vec3 e = earthT(uv, c, r, 1.3, L, .6, 0., .2);
    vec2 d = (uv - c) / r;
    float rr = dot(d, d);
    float k = ease(u * 1.5);
    if (rr < 1.){
      vec3 n = vec3(d, sqrt(1. - rr));
      vec3 nr = n; nr.yz = rot2(-.2) * nr.yz;
      float lat = asin(clamp(nr.y, -1., 1.));
      float band = exp(-pow(lat / .6, 2.));
      float dust = (.5 + .5 * fbm3(vec2(atan(nr.x, nr.z) * 3. - G * 2., lat * 6.))) * band * k;
      e = mix(e, vec3(.5, .38, .28) * (.3 + .9 * max(dot(n, L), 0.)), clamp(dust * 1.2, 0., .9));
    }
    col = col * (1. - earthMask(uv, c, r)) + e;
    col += vec3(.6, .45, .3) * exp(-max(length(uv - c) - r, 0.) / .02) * .25 * k;
    expo = 1.05;
  } else if (S == 8){                     // at the North Pole you'd just stop turning on the spot
    col = space(uv * .9 + vec2(2., 7.), .2) * .8;
    vec2 c = vec2(0., -.04);
    float r = .25;
    float stop = ease(u * 1.6);
    float sp = (1. - stop) * t * .9 + .4;
    col = col * (1. - earthMask(uv, c, r)) + earthT(uv, c, r, sp, normalize(vec3(-.3, .3, .9)), 1., 0., 1.4);
    // the person at the pole, turning on the spot
    vec2 pole = c + r * vec2(0., sin(PI * .5 - 1.4)) * 1.;
    pole = c + vec2(0., r * cos(1.4));
    float a = -sp;
    vec2 q = rot2(a) * (uv - pole);
    col = mix(col, vec3(.02), fill(length(q) - .011));
    col = mix(col, YEL3, fill(sdCapsule(q, vec2(0.), vec2(.028, 0.), .0035)));
    col += HGRN * stroke(length(uv - pole) - .04, .002) * (.6 + .4 * sin(G * 5.));
    expo = 1.05;
  }
  if (S >= 4 && S <= 6) col *= mix(1., .22, smoothstep(.08, .24, uv.y));
  return col;
}
