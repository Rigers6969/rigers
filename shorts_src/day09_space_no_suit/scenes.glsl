// Day 9 - What If You Went to Space Without a Suit?   (hologram body floating above Earth)

const vec3 HOLO = vec3(.25, .85, 1.);
const vec3 O2C = vec3(.3, .6, 1.);
const vec3 HRED = vec3(1., .2, .15);
const vec3 HGRN = vec3(.3, 1., .55);
const vec3 HORG = vec3(1., .55, .15);

// ---- lungs (body units: feet 0, head 1)
float lungSDF(vec2 p){
  vec2 a = vec2(abs(p.x), p.y);
  vec2 q = a - vec2(.064, .70);
  float rx = .052 * (1. - .42 * smoothstep(-.01, .095, q.y));
  float d = (length(q / vec2(rx, .097)) - 1.) * min(rx, .097);
  d = max(d, .611 + .018 * (1. - pow(a.x / .12, 2.)) - p.y);
  d = max(d, .013 - a.x);
  d = max(d, -(length(p - vec2(.026, .638)) - .034));
  return d;
}
vec3 lungs(vec3 col, vec2 uv, vec2 feet, float hg, vec3 c, float amt, float infl){
  vec2 p = (uv - feet) / hg;
  p = vec2(0., .70) + (p - vec2(0., .70)) / vec2(infl, mix(1., infl, .6));
  float d = lungSDF(p) * hg;
  float inside = fill(d);
  float rim = exp(-abs(d) / max(hg * .0028, px));
  float tex = fbm3(p * 70. + vec2(0., G * .3));
  col = mix(col, col * .45, inside * .55 * amt);
  col += c * inside * (.22 + .35 * tex) * amt;
  col += c * rim * 1.15 * amt;
  col += c * exp(-max(d, 0.) / (hg * .02)) * .14 * amt;
  return col;
}

// ---- space with Earth's curve at the bottom
vec3 orbit(vec2 uv, float spin){
  vec3 col = space(uv * .9 + vec2(2.3, 1.1), .35) * .85;
  vec2 ec = vec2(.05, -1.12);
  float r = .78;
  col = col * (1. - earthMask(uv, ec, r)) + earthT(uv, ec, r, spin + 2.2, normalize(vec3(-.7, .45, .35)), 1., .2, -.15) * .55;
  col += vec3(1., .85, .6) * exp(-length(uv - vec2(-.32, .46)) / .05) * .5;     // the Sun off to the side
  return col;
}

// floating body, rotated by ang around its middle, optional swelling (sw) in x
vec3 floatBody(vec3 col, vec2 uv, vec2 c, float hg, float ang, float sw, vec3 tint, float beam){
  vec2 q = rot2(ang) * (uv - c);
  q.x /= sw;
  return holoBody(col, q + c, c - vec2(0., hg * .5), hg, tint, beam);
}
float bodyD(vec2 uv, vec2 c, float hg, float ang, float sw){
  vec2 q = rot2(ang) * (uv - c);
  q.x /= sw;
  return humanFront(q / hg + vec2(0., .5)) * hg;
}

// vapour bubbles fizzing inside the body
vec3 bubbles(vec3 col, vec2 uv, vec2 c, float hg, float ang, float sw, float amt, float tt){
  float inside = fill(bodyD(uv, c, hg, ang, sw) + .004);
  if (inside <= 0.) return col;
  vec2 g = uv * 70.;
  vec2 id = floor(g); vec2 f = fract(g) - .5;
  float h = h21(id);
  float on = step(1. - amt * .7, h);
  float r = .18 + .2 * fract(h * 7.3 + tt * (.8 + h));
  float d = length(f + .15 * vec2(sin(tt * 3. + h * 20.), cos(tt * 2.3 + h * 9.)));
  col += vec3(.75, .95, 1.) * stroke(d - r, .05) * on * inside * .9;
  return col;
}

// thermal-camera palette
vec3 thermal(float k){
  k = clamp(k, 0., 1.);
  vec3 a = vec3(.05, .0, .25), b = vec3(.7, .0, .55), c = vec3(1., .35, .0), d = vec3(1., .9, .3), e = vec3(1.);
  return k < .25 ? mix(a, b, k / .25) : k < .5 ? mix(b, c, (k - .25) / .25) : k < .8 ? mix(c, d, (k - .5) / .3) : mix(d, e, (k - .8) / .2);
}

// a metal vacuum chamber seen through its round door
vec3 chamber(vec2 uv, float alarm, float ok){
  vec3 col = mix(vec3(.025, .028, .034), vec3(.06, .065, .075), smoothstep(-.5, .5, uv.y));
  // riveted panels
  vec2 g = uv * vec2(6., 9.);
  col *= .85 + .15 * max(stroke(fract(g.x) - .5, .02), stroke(fract(g.y) - .5, .02));
  // round porthole frame
  vec2 c = vec2(0., .02);
  float r = length(uv - c);
  float ring = abs(r - .25) - .028;
  vec3 inside = vec3(.015, .02, .03) + vec3(.06, .07, .09) * smoothstep(.25, 0., r);
  col = mix(col, inside, smoothstep(.25 + px, .25 - px, r));
  col = mix(col, vec3(.28, .3, .34) * (.7 + .3 * smoothstep(-.2, .2, uv.y - c.y)), fill(ring));
  for (int i = 0; i < 12; i++){
    float a = float(i) / 12. * TAU;
    col = mix(col, vec3(.55, .57, .6), fill(length(uv - c - .25 * vec2(cos(a), sin(a))) - .008));
  }
  // warning / ok light above the door
  vec3 lc = mix(HRED, HGRN, ok);
  float on = mix(.35 + .65 * step(.5, fract(G * 2.5)), 1., ok) * max(alarm, ok);
  vec2 lp = vec2(0., .345);
  col = mix(col, lc * (.3 + 1.2 * on), fill(sdBox(uv - lp, vec2(.05, .016)) - .006));
  col += lc * exp(-length((uv - lp) * vec2(.6, 1.)) / .05) * .35 * on;
  col += lc * .015 * on;
  return col;
}

// a pressure dial: needle from full (k=1) to zero (k=0)
vec3 dial(vec3 col, vec2 uv, vec2 c, float r, float k, vec3 nc){
  float d = length(uv - c);
  col = mix(col, vec3(.02), fill(d - r));
  col = mix(col, vec3(.7), stroke(d - r, .004));
  for (int i = 0; i <= 8; i++){
    float a = mix(3.6, -.46, float(i) / 8.);
    vec2 dir = vec2(cos(a), sin(a));
    col = mix(col, vec3(.8), fill(sdCapsule(uv, c + dir * r * .78, c + dir * r * .92, .0025)));
  }
  float a = mix(3.6, -.46, k);
  col = mix(col, nc, fill(sdCapsule(uv, c, c + vec2(cos(a), sin(a)) * r * .8, .004)));
  col = mix(col, vec3(.8), fill(d - r * .08));
  return col;
}

// glowing hatch of a spaceship
vec3 hatch(vec3 col, vec2 uv, vec2 c, float open){
  float hull = uv.x - (c.x - .02) + .02 * sin(uv.y * 8.);
  col = mix(col, vec3(.07, .075, .09) * (.6 + .4 * smoothstep(-.4, .4, uv.y)) + .02 * fbm3(uv * 40.), smoothstep(px, -px, -hull));
  float door = sdBox(uv - c, vec2(.06, .11)) - .02;
  vec3 light = vec3(1., .9, .65) * (1.2 + .3 * fbm3(uv * 20. + G));
  col = mix(col, light * open + vec3(.02) * (1. - open), fill(door));
  col += vec3(1., .85, .55) * exp(-max(door, 0.) / .05) * .5 * open;
  col = mix(col, HGRN, stroke(door, .004) * .9);
  return col;
}

vec3 sceneColor(vec2 uv, inout float expo){
  float u = clamp(t / D, 0., 1.);
  vec3 col = vec3(0.);
  vec2 c = vec2(0., -.02);
  float hg = .46;

  if (S == 1 || S == 10){                 // floating above Earth with no suit
    float z = S == 1 ? 1. - .07 * u : .93 + .07 * u;
    vec2 v = uv * z;
    col = orbit(v, G * .03);
    vec2 cc = c + vec2(0., .015 * sin(G * .9));
    float an = .12 * sin(G * .5);
    col = floatBody(col, v, cc, hg, an, 1., HOLO, 1.);
    col = lungs(col, rot2(an) * (v - cc) + cc, cc - vec2(0., hg * .5), hg, O2C, 1., 1.);
    expo = 1.1;
  } else if (S == 2){                     // held air expands: breathe out
    float H2 = 1.25;
    vec2 f2 = vec2(0., .02 - .69 * H2);
    col = space(uv * .9 + vec2(4.1, 2.3), .2) * .7;
    float k = ease(u * 1.3);
    float infl = 1. + .28 * k + .015 * sin(G * 20.) * k;
    vec3 lc = mix(O2C, HRED, k);
    col = holoBody(col, uv, f2, H2, mix(HOLO, HRED, .4 * k), 0.);
    col = lungs(col, uv, f2, H2, lc, 1., infl);
    // breath blowing out of the mouth
    float out_ = ease((u - .55) / .3);
    for (int i = 0; i < 18; i++){
      float fi = float(i);
      float s = fract(h11(fi * 3.1) + G * .9);
      vec2 p = vec2(0., f2.y + .9 * H2) + vec2((h11(fi) - .5) * .12 * s, .25 * s);
      col += vec3(.7, .9, 1.) * exp(-length(uv - p) / .01) * out_ * (1. - s) * .9;
    }
    if (S == 2) col *= mix(1., .35, smoothstep(.17, .28, uv.y));
    expo = 1.1;
  } else if (S == 3){                     // you don't explode: the skin holds
    col = orbit(uv, G * .03);
    float sw = 1. + .04 * sin(G * 3.);
    col = floatBody(col, uv, c, hg, .05, sw, mix(HOLO, HGRN, ease(u * 2.)), 0.);
    float d = bodyD(uv, c, hg, .05, sw);
    col += HGRN * exp(-abs(d) / .004) * (.6 + .4 * sin(G * 6.)) * ease(u * 2.);
    expo = 1.1;
  } else if (S == 4){                     // swelling: water turning to vapour
    col = orbit(uv, G * .03);
    float sw = 1. + .13 * ease(u);
    col = floatBody(col, uv, c, hg, .05, sw, mix(HOLO, HORG, .6 * ease(u)), 0.);
    col = bubbles(col, uv, c, hg, .05, sw, .25 + .75 * ease(u), G);
    expo = 1.1;
  } else if (S == 5){                     // thermal camera: still warm
    col = space(uv * .9 + vec2(2.3, 1.1), 0.) * .5;
    col = mix(col, vec3(.004, .0, .03) + thermal(.02 + .04 * fbm3(uv * 6. + G * .2)) * .25, .9);
    float sw = 1.1;
    float d = bodyD(uv, c, hg, .05, sw);
    float core = smoothstep(.0, -.06, d);
    vec3 body = thermal(.55 + .38 * core + .04 * sin(uv.y * 40. + G * 2.));
    col = mix(col, body, fill(d));
    col += thermal(.6) * exp(-max(d, 0.) / .012) * .25;
    // faint scan lines + crosshair
    col *= .9 + .1 * sin(uv.y * 600.);
    expo = 1.;
  } else if (S == 6){                     // no oxygen: tunnel vision, blackout
    col = orbit(uv, G * .03);
    float k = ease(u);
    col = floatBody(col, uv, c, hg, .05 + .2 * k, 1.1, mix(HOLO, vec3(.45, .5, .6), k), 0.);
    float r = length(uv * vec2(1.5, 1.));
    float edge = mix(1.2, .05, ease((u - .25) / .75));
    col *= smoothstep(edge, edge - .3, r);
    col = mix(col, col * vec3(.6, .65, .9), k);
    expo = 1.1;
  } else if (S == 7 || S == 8){           // 1966: the vacuum chamber
    float ok = S == 8 ? ease(t / .5) : 0.;
    col = chamber(uv, 1., ok);
    float wob = S == 7 ? .03 * sin(G * 9.) * ease(u) : 0.;
    vec3 before = col;
    float inside = smoothstep(.25 + px, .25 - px, length(uv - vec2(0., .02)));
    vec3 a = drawAstronaut(col, uv, vec2(.0, -.18), .38, wob - (S == 7 ? .08 * ease(u) : 0.), vec2(1.), vec3(.8));
    col = mix(col, a, inside);
    // little vapour fizz at the helmet
    if (S == 7) for (int i = 0; i < 10; i++){
      float fi = float(i);
      float s = fract(h11(fi * 5.1) + G * .7);
      vec2 p = vec2(.012, .165) + vec2((h11(fi * 2.) - .5) * .05, .07 * s);
      col += vec3(.8, .95, 1.) * stroke(length(uv - p) - .004 * (1. + s), .0012) * (1. - s) * ease(u * 3.) * inside;
    }
    col = dial(col, uv, vec2(.19, -.32), .06, S == 7 ? 1. - ease(u * 1.4) : ease(t / .8), S == 7 ? HRED : HGRN);
    expo = 1.15;
  } else if (S == 9){                     // get back inside in time
    col = orbit(uv * .85 + vec2(0., .02), G * .03);
    vec2 hc = vec2(.17, -.02);
    col = hatch(col, uv, hc, 1.);
    float k = ease(u * 1.1);
    vec2 bc = mix(vec2(-.12, .06), vec2(.12, -.0), k);
    col = floatBody(col, uv, bc, .34 * (1. - .25 * k), .5 * (1. - k) + .1, 1.05, mix(HOLO, HGRN, k), 0.);
    expo = 1.1;
  }
  return col;
}
