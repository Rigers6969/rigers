// Day 7 - What If the Moon Disappeared?

const vec3 MOONL = normalize(vec3(-.35, .2, 1.));

vec3 skyNight(vec2 uv, float bright){
  float y = uv.y + .5;
  vec3 col = mix(vec3(.02, .035, .08), vec3(.003, .005, .015), smoothstep(.1, .9, y));
  col += vec3(.05, .08, .16) * bright * exp(-max(y - .3, 0.) / .5);        // moon-lit haze
  col += milky(uv * 1.1 + vec2(.3, .1), .5 * (1.25 - bright));
  col += stars(uv * 1.1, 0., 0., .45, 1.) * (1.35 - .6 * bright);
  return col;
}

// moon that dissolves into pixels as `gone` goes 0 -> 1
vec3 moonDissolve(vec3 col, vec2 uv, vec2 c, float r, float gone){
  vec3 m = moon(uv, c, r, .4, MOONL) * 1.25;
  float msk = moonMask(uv, c, r);
  float cell = h21(floor((uv - c) / r * 18.));
  float keep = step(gone * 1.08, cell);
  float edgeGlow = smoothstep(.06, 0., abs(cell - gone * 1.08)) * step(.01, gone) * step(gone, .99);
  float halo = exp(-max(length(uv - c) - r, 0.) / (r * .9)) * (1. - gone);
  col += vec3(.55, .62, .75) * halo * .3;
  col = mix(col, m, msk * keep);
  col += vec3(.6, .85, 1.) * edgeGlow * msk * 1.5;
  return col;
}

vec3 moonlitLand(vec2 uv, float gone, float zoom){
  vec2 v = uv * zoom;
  vec3 col = skyNight(v, 1. - gone);
  col = moonDissolve(col, v, vec2(.02, .17), .085, gone);
  col = landscape(col, v, .3, true, true);
  // moonlight on the ground fades
  col += vec3(.06, .08, .13) * (1. - gone) * smoothstep(.0, -.3, v.y) * .25;
  return col;
}

vec3 reef(vec2 uv, float light, float spawn, float tt){
  float y = uv.y;
  vec3 col = mix(vec3(.0, .015, .04), vec3(.02, .07, .14), smoothstep(-.5, .5, y));
  // moonbeams from above
  float beams = .5 + .5 * sin(uv.x * 22. + sin(uv.y * 3. + tt * .4) * 2. + tt * .2);
  col += vec3(.25, .45, .7) * pow(beams, 6.) * smoothstep(-.4, .5, y) * .18 * light;
  // the moon seen through the surface
  col += vec3(.7, .8, 1.) * exp(-length((uv - vec2(.05, .52)) * vec2(1., 2.)) / .06) * .6 * light;
  // reef: dark coral silhouettes with moonlit tops
  for (int l = 0; l < 3; l++){
    float fl = float(l);
    float base = -.1 - fl * .09;
    float x = uv.x * (1. + fl * .4) + fl * 3.7;
    float h = base + .07 * fbm3(vec2(x * 4., fl * 3.)) + .09 * pow(abs(sin(x * 18. + 3. * fbm3(vec2(x * 3., fl)))), 6.)
            + .05 * pow(abs(sin(x * 41. + fl)), 12.);
    float d = y - h;
    vec3 cc = (l == 0 ? vec3(.06, .025, .06) : l == 1 ? vec3(.045, .025, .03) : vec3(.012, .016, .025)) * (.6 + .4 * light);
    cc += vec3(.25, .45, .7) * exp(min(d, 0.) / .006) * .35 * light * (1. - fl * .3);
    col = mix(col, cc, smoothstep(px, -px, d));
  }
  // spawn: pink eggs rising together
  for (int i = 0; i < 60; i++){
    float fi = float(i);
    vec2 sp = vec2(h11(fi * 1.7) - .5, 0.) * vec2(.6, 1.);
    float rise = fract(h11(fi * 3.3) + tt * (.06 + .05 * h11(fi * 9.)));
    sp.y = -.25 + rise * .7;
    sp.x += .02 * sin(tt * 2. + fi);
    float dd = length(uv - sp);
    col += vec3(1., .45, .6) * (smoothstep(.006, .003, dd) + exp(-dd / .008) * .3) * spawn * smoothstep(0., .1, rise) * (1. - rise);
  }
  return col;
}

vec3 eclipse(vec2 uv, float moonGone){
  vec3 col = vec3(.002, .004, .01) + stars(uv, 0., 0., .3, .5) * .5 * (1. - moonGone);
  vec2 c = vec2(0., .04);
  float r = .1;
  // corona while the Moon covers the Sun
  float d = length(uv - c);
  float a = atan(uv.y - c.y, uv.x - c.x);
  float streams = .6 + .4 * fbm3(vec2(a * 3., d * 4. - G * .05));
  col += vec3(.85, .9, 1.) * exp(-max(d - r, 0.) / (r * .55 * streams)) * .9 * (1. - moonGone);
  col += sunDisk(uv, c, r * .99, 1.) * moonGone;
  float mm = smoothstep(r * 1.005 + px, r * 1.005 - px, length(uv - c - vec2(.004, .002)));
  col = mix(col, vec3(0.), mm * (1. - moonGone));
  // the diamond ring flash at the edge
  col += vec3(1., .95, .85) * exp(-length(uv - c - r * vec2(.75, .66)) / .012) * 1.5 * (1. - moonGone);
  return col;
}

vec3 sceneColor(vec2 uv, inout float expo){
  float u = clamp(t / D, 0., 1.);
  vec3 col = vec3(0.);

  if (S == 1 || S == 8){                  // a full moon over the hills
    float z = S == 1 ? 1. - .05 * u : .95 + .05 * u;
    col = moonlitLand(uv, 0., z);
    expo = 1.1;
  } else if (S == 2){                     // 1.3 s: you'd still see it
    vec3 sp = space(uv * .9 + vec2(4., 2.), .3) * .8;
    col = sp;
    vec2 ec = vec2(-.1, -.2), mc = vec2(.13, .2);
    col = col * (1. - earthMask(uv, ec, .1)) + earthT(uv, ec, .1, G * .2, normalize(vec3(-1., .3, .5)), 1., .41, .3);
    float vanish = P[0];
    float gone = smoothstep(vanish, vanish + .25, t);
    col = moonDissolve(col, uv, mc, .03, gone);
    // the last light still on its way
    float s = clamp((t - vanish) / 1.28, 0., 1.);
    if (t > vanish && s < 1.) col += pulse(uv, mc, ec + normalize(mc - ec) * .1, s, vec3(.75, .85, 1.));
    expo = 1.1;
  } else if (S == 3){                     // darkness
    float gone = 1.;
    col = moonlitLand(uv, gone, 1.);
    expo = mix(1.1, .55, ease(u * 2.));
  } else if (S == 4){                     // tides shrink to less than half
    col = space(uv * .9 + vec2(9., 3.), .2) * .7;
    vec2 ec = vec2(0., -.02);
    float r = .1;
    float k = ease((t - .3) / 1.4);
    float bulge = mix(.55, .25, k);
    vec2 q = uv - ec;
    float e = length(q / vec2(r * (1. + bulge), r * (1. + bulge * .12)));
    float water = smoothstep(1.02, .98, e) * (1. - earthMask(uv, ec, r));
    col = mix(col, vec3(.1, .35, .9), water * .75);
    col += vec3(.3, .6, 1.) * stroke(e - 1., .012) * .8;
    col = col * (1. - earthMask(uv, ec, r)) + earthT(uv, ec, r, G * .3, normalize(vec3(-1., 0., .6)), 1., 0., 1.4);
    // the Moon on the right fades out, the Sun's glow on the left stays
    col = moonDissolve(col, uv, vec2(.21, -.02), .025, smoothstep(.2, .5, t));
    col += vec3(1., .7, .4) * exp(-length(uv - vec2(-.5, -.02)) / .15) * .4;
    expo = 1.1;
  } else if (S == 5){                     // corals that spawn by moonlight
    float light = 1. - ease((t - D * .45) / (D * .4));
    col = reef(uv, light, light, G);
    expo = 1.15;
  } else if (S == 6){                     // no more solar eclipses
    float gone = smoothstep(.35, .9, t);
    col = eclipse(uv, gone);
    expo = 1.05;
  } else if (S == 7){                     // the tilt starts to wobble
    vec2 c = vec2(0., -.02);
    float r = .17;
    float roll = .41 + .22 * sin(t * 3.) * ease(u * 2.);
    col = space(uv * .9 + vec2(2., 1.), .35) * .8;
    col += vec3(1., .72, .4) * exp(-length(uv - vec2(-.62, .02)) / .18) * .5;
    col = col * (1. - earthMask(uv, c, r)) + earthT(uv, c, r, G * .35, vec3(-1., 0., 0.), 1., roll, .3);
    col = axisLine(col, uv, c, r, roll, vec3(1., .85, .2), 1.);
    expo = 1.05;
  }
  return col;
}
