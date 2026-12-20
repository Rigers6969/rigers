// Day 12 - What Happens If Lightning Hits a Plane?   (storm sky, airliner, current along the skin)

const vec3 BOLT = vec3(.75, .85, 1.);
const vec3 HGRN = vec3(.3, 1., .55);
const vec3 CYAN3 = vec3(.3, .85, 1.);
const vec3 YEL3 = vec3(1., .85, .2);

// stormy night sky with rain; fl = cloud flash amount
vec3 storm(vec2 uv, float fl, float drift){
  vec2 p = uv * 2.2 + vec2(drift, 0.);
  float n = fbm(p + vec2(0., G * .03));
  float n2 = fbm(p * 2.3 + 7. - vec2(G * .05, 0.));
  vec3 col = mix(vec3(.004, .006, .014), vec3(.03, .035, .055), smoothstep(.35, .85, n));
  col += vec3(.025, .03, .05) * smoothstep(.5, .9, n2) * .6;
  col += vec3(.45, .5, .8) * fl * (.15 + .7 * smoothstep(.4, .85, n));
  // rain streaks
  vec2 r = vec2(uv.x * 60. + uv.y * 8., uv.y * 4. + G * 9.);
  float rain = step(.93, h21(floor(r))) * smoothstep(.0, .5, fract(r.y)) * (1. - smoothstep(.5, 1., fract(r.y)));
  col += vec3(.35, .4, .5) * rain * .08;
  return col;
}

// jagged lightning bolt from a to b. returns glow colour
vec3 bolt(vec2 uv, vec2 a, vec2 b, float seed, float amt, float w){
  if (amt <= 0.) return vec3(0.);
  float best = 1e9;
  vec2 prev = a;
  vec2 dir = b - a; vec2 nrm = normalize(vec2(-dir.y, dir.x));
  for (int i = 1; i <= 14; i++){
    float s = float(i) / 14.;
    float off = i == 14 ? 0. : (h11(float(i) * 7.3 + seed * 13.1) - .5) * .12 * length(dir) * sin(s * PI) * 1.6;
    vec2 pt = a + dir * s + nrm * off;
    best = min(best, sdSeg(uv, prev, pt));
    // a side branch
    if (i == 5 || i == 9){
      vec2 bend = pt + (nrm * (h11(seed + float(i)) - .5) * .35 + normalize(dir) * .12) * length(dir) * .4;
      best = min(best, sdSeg(uv, pt, bend) + .002);
    }
    prev = pt;
  }
  vec3 c = vec3(1.) * smoothstep(w + px, w * .3, best) * 2.5 + BOLT * (exp(-best / (w * 3.)) * 1.2 + exp(-best / .06) * .35);
  return c * amt;
}

// airliner side view, facing right. p: centre at origin, unit = length
float planeSide(vec2 p){
  float body = sdCapsule(p, vec2(-.42, .0), vec2(.38, .0), .055);
  body = smin(body, length((p - vec2(.42, -.006)) / vec2(.09, .05)) - 1., .02);       // nose
  float tail = sdBox(rot2(-.5) * (p - vec2(-.4, .1)), vec2(.05, .09)) - .01;              // fin
  tail = max(tail, -p.y - .02);
  float tailcone = sdCapsule(p, vec2(-.5, .035), vec2(-.38, .0), .03);
  float wing = sdBox(rot2(.08) * (p - vec2(.0, -.045)), vec2(.16, .012)) - .006;
  float eng = sdCapsule(p, vec2(.04, -.085), vec2(.13, -.085), .025);
  float stab = sdBox(p - vec2(-.45, .04), vec2(.05, .006)) - .004;
  return min(min(min(body, tailcone), min(tail, wing)), min(eng, stab));
}
vec3 drawPlaneSide(vec3 col, vec2 uv, vec2 c, float s, float lit, vec3 glow){
  vec2 p = (uv - c) / s;
  float d = planeSide(p) * s;
  vec3 hull = mix(vec3(.08, .09, .11), vec3(.55, .58, .65), smoothstep(-.03, .05, p.y)) * (.45 + .55 * lit + .2);
  col = mix(col, hull, fill(d));
  // window line
  float win = step(abs(p.y - .012), .009) * step(.5, fract(p.x * 70.)) * step(-.36, p.x) * step(p.x, .33);
  col = mix(col, vec3(1., .85, .55) * .9, win * fill(d + .01 * s));
  col += glow * exp(-abs(d) / max(.0025 * s, px)) * 1.1;
  // blinking lights
  col += vec3(1., .2, .15) * exp(-length(p - vec2(-.5, .19)) / .012) * step(.85, fract(G * 1.1)) * 2.;
  return col;
}

// airliner top view, nose up. p: unit = length
float planeTop(vec2 p){
  float body = sdCapsule(p, vec2(0., -.45), vec2(0., .42), .045);
  vec2 a = vec2(abs(p.x), p.y);
  float wing = sdSeg(a, vec2(.0, .05), vec2(.36, -.12)) - .035 * (1. - a.x * 1.6);
  float stab = sdSeg(a, vec2(.0, -.38), vec2(.13, -.45)) - .02;
  float eng = sdCapsule(a, vec2(.13, .02), vec2(.13, -.07), .022);
  return min(min(body, wing), min(stab, eng));
}

vec3 cabin(vec2 uv, float fl){
  vec3 col = mix(vec3(.015, .016, .02), vec3(.05, .05, .06), smoothstep(-.5, .3, uv.y));
  for (int i = -1; i <= 1; i++){
    vec2 wc = vec2(float(i) * .17, .02);
    float frame = sdBox(uv - wc, vec2(.045, .075)) - .03;
    float glass = sdBox(uv - wc, vec2(.035, .062)) - .025;
    col = mix(col, vec3(.3, .3, .32), fill(frame));
    vec3 outside = storm(uv * 2. + vec2(G * .2, 0.), fl, 3.) + vec3(.8, .85, 1.) * fl * 1.5;
    col = mix(col, outside, fill(glass));
    col += vec3(.7, .8, 1.) * fl * exp(-max(glass, 0.) / .04) * .5;
  }
  // seat backs
  for (int i = -1; i <= 1; i++){
    float sb = sdBox(uv - vec2(float(i) * .19 + .02, -.38), vec2(.065, .12)) - .03;
    col = mix(col, vec3(.03, .045, .1) * (.8 + .6 * fl), fill(sb));
    col += vec3(.3, .4, .7) * exp(-abs(sb) / .003) * .15;
  }
  col += vec3(.6, .7, 1.) * fl * .15;
  return col;
}

vec3 sceneColor(vec2 uv, inout float expo){
  float u = clamp(t / D, 0., 1.);
  vec3 col = vec3(0.);

  if (S == 1 || S == 9){                  // a plane in a thunderstorm, hit on the nose
    float z = S == 1 ? 1. - .06 * u : .94 + .06 * u;
    vec2 v = uv * z;
    float hit = S == 1 ? P[0] : 99.;
    float fl = exp(-max(t - hit, 0.) / .15) * step(hit, t) + .5 * step(.93, fract(G * .37)) ;
    col = storm(v, fl * .7, G * .05);
    vec2 pc = vec2(0., -.02 + .006 * sin(G * 1.3));
    float on = step(hit, t) * step(t, hit + .45);
    col = drawPlaneSide(col, v, pc, .5, .4 + fl * 1.5, mix(vec3(.2, .3, .4), BOLT, on));
    col += bolt(v, vec2(.12, .5), pc + vec2(.21, .0), 3., on * (.8 + .2 * step(.5, fract(G * 15.))), .004);
    col += bolt(v, pc + vec2(-.25, .07), vec2(-.2, -.5), 7., on * step(hit + .05, t), .003);
    expo = 1.1;
  } else if (S == 2){                     // flight hours tick up: about 1 strike per 1,000 hours
    float hit = P[0];
    float fl = exp(-max(t - hit, 0.) / .15) * step(hit, t);
    col = storm(uv, fl * .7, G * .2);
    vec2 pc = vec2(.0, -.02);
    float on = step(hit, t) * step(t, hit + .5);
    col = drawPlaneSide(col, uv, pc, .38, .35 + fl * 1.5, mix(vec3(.2, .3, .4), BOLT, on));
    col += bolt(uv, vec2(-.06, .5), pc + vec2(.04, .03), 11., on, .004);
    // clouds rushing past
    col += vec3(.12, .13, .16) * smoothstep(.55, .8, fbm3(uv * vec2(3., 6.) + vec2(G * 1.5, 0.))) * .5;
    expo = 1.1;
  } else if (S == 3){                     // the plane triggers it: leaders grow from nose and tail
    col = storm(uv, .15 + .1 * sin(G * 8.), G * .05);
    vec2 pc = vec2(0., -.02);
    float k = ease(u * 1.5);
    // charged cloud glow
    col += vec3(.35, .25, .7) * (.3 + .2 * sin(G * 6.)) * smoothstep(.6, .9, fbm3(uv * 3. + G * .2)) * .5;
    col = drawPlaneSide(col, uv, pc, .5, .5, mix(vec3(.2, .3, .4), BOLT, k));
    col += bolt(uv, pc + vec2(.22, .0), pc + vec2(.22, .0) + vec2(.05, .45) * k, 2., k * .9, .003);
    col += bolt(uv, pc + vec2(-.25, .07), pc + vec2(-.25, .07) + vec2(-.04, -.45) * k, 5., k * .9, .003);
    // sparks at the extremities
    col += BOLT * exp(-length(uv - pc - vec2(.22, .0)) / .02) * (1. + sin(G * 30.)) * k;
    col += BOLT * exp(-length(uv - pc - vec2(-.25, .07)) / .02) * (1. + sin(G * 27.)) * k;
    expo = 1.1;
  } else if (S == 4){                     // the bolt: about 5x hotter than the Sun's surface
    float fl = .6 + .4 * step(.5, fract(G * 12.));
    col = storm(uv, fl * .5, 1.);
    col += bolt(uv, vec2(-.05, .55), vec2(.04, -.55), floor(G * 3.), 1.3, .008);
    col += bolt(uv, vec2(.02, .3), vec2(.25, -.1), 4. + floor(G * 3.), .7, .004);
    col += vec3(1., .95, .9) * exp(-abs(uv.x - .0) / .05) * .25 * fl;
    col *= mix(1., .25, smoothstep(.14, .3, uv.y));
    expo = 1.05;
  } else if (S == 5 || S == 6){           // top view: current runs along the outer skin, exits at the tail
    col = storm(uv * 1.4, .1, 5.) * .8;
    vec2 pc = vec2(0., -.09);
    float s = .5;
    vec2 p = (uv - pc) / s;
    float d = planeTop(p) * s;
    vec3 hull = vec3(.16, .17, .2) * (.6 + .4 * smoothstep(-.05, .05, p.x));
    col = mix(col, hull, fill(d));
    // the skin lights up behind the current front (nose -> tail)
    float front = S == 5 ? mix(.45, -.1, ease(u)) : mix(-.1, -.5, ease(u * 2.));
    float lit = smoothstep(front - .02, front + .02, p.y);
    col += BOLT * exp(-abs(d) / .0025) * lit * 1.3;
    col += BOLT * fill(d) * lit * .07 * (.6 + .4 * sin(p.y * 80. - G * 30.));
    col += vec3(.4, .45, .55) * exp(-abs(d) / .002) * .4;
    col += vec3(1.) * exp(-length(vec2(p.x * 3., p.y - front)) / .02) * 1.2 * step(-.48, front);
    // entry bolt at the nose
    col += bolt(uv, pc + vec2(.0, .43 * s), vec2(-.1, .55), 9., S == 5 ? (.6 + .4 * step(.5, fract(G * 13.))) : .2, .004);
    if (S == 6){
      float ex = smoothstep(.35, .5, u);
      col += bolt(uv, pc + vec2(.0, -.47 * s), vec2(.12, -.55), 17., ex * (.7 + .3 * step(.5, fract(G * 13.))), .004);
      col += BOLT * exp(-length(uv - pc - vec2(0., -.47 * s)) / .03) * 1.5 * ex;
    }
    expo = 1.05;
  } else if (S == 7){                     // inside: a flash and a bang
    float fl = exp(-max(t - P[0], 0.) / .2) * step(P[0], t);
    col = cabin(uv, fl);
    expo = 1.1;
  } else if (S == 8){                     // built and tested for it
    col = storm(uv, .1, G * .05) * .9;
    vec2 pc = vec2(0., -.02);
    float scan = fract(t * .6) * 1.2 - .6;
    col = drawPlaneSide(col, uv, pc, .5, .7, HGRN * .8);
    vec2 p = (uv - pc) / .5;
    float d = planeSide(p) * .5;
    col += HGRN * exp(-abs(uv.x - scan * .5) / .004) * smoothstep(.12, 0., abs(uv.y - pc.y)) * .8;
    col += HGRN * fill(d) * exp(-abs(uv.x - scan * .5) / .03) * .5;
    // lab grid behind
    col += vec3(.1, .45, .75) * .06 * max(stroke(fract(uv.x * 14.) - .5, .015), stroke(fract(uv.y * 14.) - .5, .015));
    expo = 1.1;
  }
  col *= mix(1., .4, smoothstep(.16, .3, uv.y));
  return col;
}
