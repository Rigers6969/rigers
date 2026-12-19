// Day 3 - What If Earth Had No Tilt?   (posted on the December solstice)

const float TILT = .4084;            // 23.4 degrees
const vec3 SUNL = vec3(-1., 0., 0.); // sunlight from the left: the day/night line is the middle

vec3 sunGlowLeft(vec2 uv){
  vec2 s = vec2(-.62, .02);
  float d = length(uv - s);
  return vec3(1., .72, .4) * (exp(-d / .18) * .5 + exp(-d / .5) * .12);
}

vec3 globe(vec2 uv, vec2 c, float r, float spin, float roll, float pitch, float axisAmt){
  vec3 col = space(uv * .9 + vec2(2., 1.), .35) * .8 + sunGlowLeft(uv);
  col = col * (1. - earthMask(uv, c, r)) + earthT(uv, c, r, spin, SUNL, 1., roll, pitch);
  col = axisLine(col, uv, c, r, roll, vec3(1., .85, .2), axisAmt);
  return col;
}

// small Earth seen from above for the orbit pictures
vec3 orbitScene(vec2 uv, vec2 sun, float th, float ecc, float tilted){
  vec3 col = space(uv * .9 + vec2(7., 3.), .2) * .7;
  col += sunDisk(uv, sun, .045, 1.);
  float R0 = .205;
  vec2 oc = sun + vec2(ecc, 0.);
  // dotted orbit
  vec2 q = uv - oc;
  float ang = atan(q.y, q.x);
  float ring = smoothstep(.0022 + px, .0022 - px, abs(length(q) - R0)) * (.35 + .65 * step(.5, fract(ang / TAU * 90.)));
  col += vec3(.55, .7, 1.) * ring * .55;
  vec2 e = oc + R0 * vec2(cos(th), sin(th));
  vec3 L = normalize(vec3(sun - e, .12));
  col = col * (1. - earthMask(uv, e, .03)) + earthT(uv, e, .03, G * 2., L, .6, TILT * tilted, .5);
  return col;
}

// 24-hour ring: daylight share f (0..1), noon at the top
vec3 dayRing(vec2 uv, vec2 c, float rad, float f, float tt){
  vec3 col = vec3(.004, .007, .016) + space(uv + vec2(1., 5.), 0.) * .5;
  vec2 q = uv - c;
  float a = atan(q.x, q.y);                 // 0 at the top, +- PI at the bottom
  float dl = length(q);
  // inside: the city at dusk
  float inside = smoothstep(rad - .03 + px, rad - .03 - px, dl);
  if (inside > 0.){
    vec3 ct = city((uv - c) * 1.25 + vec2(0., -.05), .55, 0.);
    col = mix(col, ct, inside);
  }
  float w = .028;
  float band = smoothstep(w + px, w - px, abs(dl - rad));
  float day = step(abs(a), f * PI);
  vec3 dc = mix(vec3(1., .62, .1), vec3(1., .9, .35), .5 + .5 * cos(a * 2.));
  vec3 nc = vec3(.08, .12, .3);
  col = mix(col, mix(nc, dc * 1.4, day), band);
  col += dc * exp(-abs(dl - rad) / .02) * .25 * day;
  // hour ticks
  float hk = fract(a / TAU * 24. + .5);
  float tick = smoothstep(.06, .0, abs(hk - .5) - .0) * step(abs(dl - rad - w - .018), .012);
  col = mix(col, vec3(.85), tick * .6);
  // the sun riding the daylight arc
  float sa = f * PI * (2. * fract(tt * .35) - 1.);
  vec2 sp = c + rad * vec2(sin(sa), cos(sa));
  col += vec3(1., .85, .5) * (smoothstep(.026, .02, length(uv - sp)) * 2.5 + exp(-length(uv - sp) / .03) * .8);
  return col;
}

vec3 polar(vec2 uv, float sx){
  float hor = -.03;
  float y = uv.y - hor;
  vec3 sky = mix(vec3(.9, .38, .14), vec3(.32, .16, .3), smoothstep(0., .08, y));
  sky = mix(sky, vec3(.012, .025, .08), smoothstep(.06, .38, y));
  vec2 sun = vec2(sx, hor + .006);
  float sd = length(uv - sun);
  sky += vec3(1., .55, .25) * (exp(-sd / .04) * 1.1 + exp(-sd / .2) * .3);
  sky += vec3(1., .85, .6) * smoothstep(.036 + px, .036 - px, sd) * 3.;
  sky += stars(uv * 1.3, 0., 0., .25, .5) * smoothstep(.15, .4, y);
  vec3 col = sky;
  if (y < 0.){
    float dz = -y;
    vec2 g = vec2(uv.x / (dz + .02), 1. / (dz + .02));
    float tex = fbm(g * vec2(.15, .35));
    vec3 ice = mix(vec3(.05, .08, .16), vec3(.16, .2, .32), tex) * (.45 + .4 * smoothstep(0., .4, dz));
    ice += vec3(1., .5, .2) * exp(-abs(uv.x - sx) / (.012 + dz * .35)) * exp(-dz / .25) * .9;
    ice = mix(ice, vec3(.9, .45, .25), exp(-dz / .012) * .5);
    col = ice;
  }
  // a person in a parka, watching the sun, with a long shadow away from it
  float hgt = .11;
  vec2 feet = vec2(-.1, -.2);
  vec2 sq = uv - feet;
  float away = -sign(sx - feet.x + 1e-4);
  vec2 shq = vec2(sq.x * away, sq.y);
  float shadow = smoothstep(.012, .0, abs(shq.y + shq.x * .06)) * step(0., shq.x) * step(shq.x, .3) * (1. - shq.x / .3);
  col *= 1. - .55 * shadow;
  float d = person(sq / hgt) * hgt;
  col = mix(col, vec3(.01, .012, .02), smoothstep(px * 1.5, -px * 1.5, d));
  col += vec3(1., .5, .2) * .5 * smoothstep(px * 3., -px, d + .002) * (1. - smoothstep(-.004, -.001, d)) * 0.;
  return col;
}

vec3 sceneColor(vec2 uv, inout float expo){
  float u = clamp(t / D, 0., 1.);
  vec3 col = vec3(0.);
  vec2 c = vec2(0., -.03);

  if (S == 1 || S == 10){         // tilted Earth spinning (hook / loop)
    float spin = S == 1 ? .2 + G * .35 : mix(-.5, -2.45, ease((t - P[0]) / 1.4) * step(0., P[0]));
    if (S == 10 && P[0] <= 0.) spin = -.5 + t * .2;
    float r = S == 1 ? .19 * (1. + .04 * u) : .19 * (1.04 - .04 * u);
    col = globe(uv, c, r, spin, TILT, .3, 1.);
    expo = 1.05;
  } else if (S == 2){             // the lean: 23.4 degrees
    float r = .18;
    c = vec2(0., -.05);
    col = globe(uv, c, r, .9 + G * .3, TILT, .3, 1.);
    // upright reference line + the angle arc
    vec2 top = c + vec2(0., r * 1.42 * cos(.3));
    float ref = smoothstep(.003 + px, .003 - px, abs(uv.x - c.x)) * step(c.y + r * .2, uv.y) * step(uv.y, top.y + .02)
              * step(.5, fract(uv.y * 60.));
    col = mix(col, vec3(1.), ref * .8);
    float k = ease(u * 2.);
    float am = arcMask(uv, c, r * 1.25, PI * .5 - TILT * k, PI * .5, .0045);
    col = mix(col, vec3(1., .85, .2) * 1.3, am);
    expo = 1.05;
  } else if (S == 3){             // closest to the Sun in January
    vec2 sun = vec2(0., -.03);
    float th = mix(0., PI, ease(u * 1.15));
    col = orbitScene(uv, sun, th, .022, 1.);
    expo = 1.1;
  } else if (S == 4){             // stand it up straight
    float k = ease((t - .25) / 1.3);
    float roll = TILT * (1. - k) - .04 * sin(k * PI) ;
    col = globe(uv, c, .19, 1.6 + G * .35, roll, .3, 1.);
    expo = 1.05;
  } else if (S == 5){             // 12 h day, 12 h night, everywhere
    col = globe(uv, c, .19, G * 1.4, 0., .3, 1.);
    float term = smoothstep(.0025 + px, .0025 - px, abs(uv.x - c.x)) * step(length(uv - c), .19);
    col += vec3(1., .9, .5) * term * .9 * ease(u * 3.);
    expo = 1.05;
  } else if (S == 6 || S == 7){   // New York's daylight ring: 9 h 15 m -> 12 h
    float f = 9.25 / 24.;
    if (S == 7) f = mix(9.25 / 24., .5, ease((t - .15) / .9));
    col = dayRing(uv, vec2(0., -.03), .18, f, G);
    expo = 1.05;
  } else if (S == 8){             // at the poles the Sun just slides along the horizon
    col = polar(uv, mix(-.2, .2, u));
    expo = 1.05;
  } else if (S == 9){             // no seasons: a year flies by and nothing changes
    vec2 sun = vec2(0., -.03);
    col = orbitScene(uv, sun, PI + u * TAU, .0, 0.);
    expo = 1.1;
  }
  return col;
}
