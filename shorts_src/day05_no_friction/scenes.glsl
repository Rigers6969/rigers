// Day 5 - What If Friction Disappeared for 5 Seconds?   (night street simulation, neon outlines)

const vec3 NEON = vec3(.25, .85, 1.);
const vec3 HOT = vec3(1., .45, .15);
const float GY = -.12;                    // street level

// shade a shape: dark body + glowing rim
vec3 neon(vec3 col, float d, vec3 body, vec3 rimc, float amt){
  float w = max(px * 1.3, .0012);
  col = mix(col, body, fill(d) * amt);
  col += rimc * exp(-abs(d) / w) * .9 * amt;
  col += rimc * exp(-max(d, 0.) / .012) * .08 * amt;
  return col;
}

// side-view person facing right. p: feet level at y=0, unit = height. ph: walk phase, fall: 0..1
float walker(vec2 p, float ph, float fall){
  float k = fall;
  vec2 hip = vec2(0., .52);
  // falling backwards: rotate the body about the hip, drop the hip
  float rotB = 0.;
  float th1 = .42 * sin(ph) + .9 * k;             // front leg kicks forward & up when slipping
  float th2 = -.42 * sin(ph) + .3 * k;
  float kn1 = .55 * max(0., -cos(ph)) * (1. - k);
  float kn2 = .55 * max(0., cos(ph)) * (1. - k);
  vec2 up = vec2(-sin(rotB), cos(rotB));
  vec2 sh = hip + up * .28;
  vec2 hd = hip + up * .41;
  float d = sdCapsule(p, hip, sh, .065);
  d = min(d, length(p - hd) - .072);
  // legs
  for (int i = 0; i < 2; i++){
    float th = i == 0 ? th1 : th2; float kn = i == 0 ? kn1 : kn2;
    vec2 knee = hip + .25 * vec2(sin(th - rotB * 0.), -cos(th));
    vec2 foot = knee + .25 * vec2(sin(th - kn), -cos(th - kn));
    d = min(d, sdCapsule(p, hip, knee, .045));
    d = min(d, sdCapsule(p, knee, foot, .038));
    d = min(d, sdCapsule(p, foot, foot + vec2(.07, .0), .025));
  }
  // arms swing opposite, fly up when falling
  for (int i = 0; i < 2; i++){
    float a = (i == 0 ? -.45 : .45) * sin(ph) * (1. - k) + (i == 0 ? 2.2 : 1.6) * k;
    vec2 el = sh + .17 * vec2(sin(a - rotB), -cos(a - rotB));
    vec2 hn = el + .15 * vec2(sin(a - rotB + .4), -cos(a - rotB + .4));
    d = min(d, sdCapsule(p, sh, el, .032));
    d = min(d, sdCapsule(p, el, hn, .028));
  }
  return d;
}

vec3 street(vec2 uv, float scroll, float slick){
  vec3 col = city(vec2(fract((uv.x + scroll * .15) / .5625 + .5) * .5625 - .28125, uv.y * .85 + .08), .97, 0.) * .7;
  col = mix(col, vec3(.006, .01, .025), smoothstep(-.05, -.18, uv.y) * .6);
  if (uv.y < GY){
    float dz = GY - uv.y;
    vec3 g = mix(vec3(.03, .035, .05), vec3(.015, .02, .03), smoothstep(0., .25, dz));
    // paving lines rushing past
    float lines = stroke(fract(log(dz + .02) * 4.) - .5, .04) * .12;
    g += vec3(.4, .5, .7) * lines * (1. - slick);
    // slick: the ground turns to a perfect mirror of the city lights
    vec3 refl = city(vec2(fract((uv.x + scroll * .15) / .5625 + .5) * .5625 - .28125, (GY - dz) * -.85 + .08 + GY * 1.7), .97, 0.) * .45;
    g = mix(g, refl * .8 + vec3(.01, .03, .05), slick * .7);
    col = g;
  }
  float edge = exp(-abs(uv.y - GY) / .002);
  col += mix(HOT, NEON, slick) * edge * .9;
  return col;
}

// ---- top-down road and car
float carTop(vec2 p){                 // car pointing +y, length ~.24
  float body = sdBox(p, vec2(.05, .11)) - .02;
  return body;
}
vec3 drawCarTop(vec3 col, vec2 uv, vec2 c, float ang, float brake){
  vec2 p = rot2(-ang) * (uv - c);
  float d = carTop(p);
  col = mix(col, col * .3, exp(-max(d, 0.) / .02) * .6);                     // shadow
  vec3 paint = vec3(.85, .12, .1);
  col = mix(col, paint * (.55 + .45 * smoothstep(-.06, .06, p.x)), fill(d));
  float glass = sdBox(p - vec2(0., .035), vec2(.04, .03)) - .008;
  col = mix(col, vec3(.05, .08, .12), fill(glass));
  float rear = sdBox(p - vec2(0., -.07), vec2(.038, .018)) - .006;
  col = mix(col, vec3(.06, .08, .1), fill(rear));
  col += vec3(1., .95, .7) * (exp(-length(p - vec2(-.035, .13)) / .008) + exp(-length(p - vec2(.035, .13)) / .008)) * 1.5;
  col += vec3(1., .1, .05) * (exp(-length(p - vec2(-.04, -.128)) / (.006 + .006 * brake)) + exp(-length(p - vec2(.04, -.128)) / (.006 + .006 * brake))) * (1. + 2. * brake);
  col += NEON * exp(-abs(d) / .0015) * .5;
  return col;
}
vec3 roadTop(vec2 uv, vec2 rc, float R){
  vec3 col = vec3(.02, .05, .03) + vec3(.02, .06, .02) * fbm3(uv * 30.);        // grass
  float r = length(uv - rc);
  float road = abs(r - R) - .075;
  col = mix(col, vec3(.05, .055, .065) + .02 * fbm3(uv * 80.), fill(road));
  float a = atan(uv.y - rc.y, uv.x - rc.x);
  float dash = stroke(r - R, .004) * step(.5, fract(a * R * 12.));
  col = mix(col, vec3(1., .85, .3), dash);
  col = mix(col, vec3(.9), stroke(abs(r - R) - .072, .0025));
  return col;
}

// ---- wood + nails (cutaway)
vec3 wood(vec2 p, float seed){
  float g = fbm(vec2(p.x * 6. + seed, p.y * 70. + fbm3(p * 8.) * 3.));
  return mix(vec3(.32, .17, .07), vec3(.62, .38, .18), g) * .9;
}

// ---- yarn: three twisted strands, untwisting with u (0..1)
vec3 yarn(vec3 col, vec2 uv, float un){
  float k = mix(38., 9., un);
  float A = mix(.022, .09, un);
  for (int i = 0; i < 3; i++){
    float fi = float(i);
    vec3 sc = i == 0 ? vec3(.9, .15, .12) : i == 1 ? vec3(.95, .9, .85) : vec3(.85, .12, .1);
    float drift = (fi - 1.) * .07 * un * un;
    for (int s = 0; s < 2; s++){      // draw back half first, then front
      float ph = uv.x * k + fi * 2.094 + G * .3;
      float y = A * cos(ph) + drift;
      float front = sin(ph);
      if ((s == 0 && front > 0.) || (s == 1 && front <= 0.)) continue;
      float w = .026 * (1. - .25 * un);
      float d = abs(uv.y - y) - w;
      float fib = .7 + .3 * sin((uv.x * 260. + (uv.y - y) * 900.) + fi * 3.);
      vec3 c = sc * fib * (s == 0 ? .45 : 1.) * (.6 + .4 * smoothstep(w, -w, abs(uv.y - y) - w * .2));
      col = mix(col, c, fill(d));
      col = mix(col, col * .5, stroke(d, .002));
      // stray fibres popping out as it frays
      float fr = step(.75, h11(floor(uv.x * 90.) + fi * 13.)) * un;
      float fl = abs(uv.y - y - (fract(uv.x * 90.) - .5) * .06 * fr) - .0015;
      col = mix(col, sc * .9, fill(fl) * fr * step(abs(uv.y - y), w + .03 * un));
    }
  }
  return col;
}

vec3 sceneColor(vec2 uv, inout float expo){
  float u = clamp(t / D, 0., 1.);
  vec3 col = vec3(0.);

  if (S == 1 || S == 7){                     // walking down the street (hook / loop)
    float scroll = G * .25;
    float slick = S == 1 ? smoothstep(.55, .95, u) : 0.;
    col = street(uv, scroll, slick);
    float hg = .3;
    float d = walker((uv - vec2(-.02, GY)) / hg, G * 6., 0.) * hg;
    col = neon(col, d, vec3(.01, .015, .03), NEON, 1.);
    expo = 1.1;
  } else if (S == 2){                        // second 1: anyone walking slips and falls
    float k = ease((t - .25) / .9);
    col = street(uv, G * .25 - .2 * k, 1.);
    float hg = .3;
    float fa = 1.48 * k * k;                               // tips over backwards
    vec2 piv = vec2(-.02 + .09 * k, GY + .02 * k);
    vec2 q = rot2(-fa) * (uv - piv);
    float d = walker(q / hg, 1.3, ease(k * 1.6)) * hg;
    col = neon(col, d, vec3(.01, .015, .03), NEON, 1.);
    // impact ring
    float imp = (t - 1.15) / .4;
    if (imp > 0. && imp < 1.) col += NEON * stroke(length((uv - vec2(-.12, GY)) * vec2(1., 3.)) - imp * .15, .004) * (1. - imp);
    expo = 1.1;
  } else if (S == 3){                        // second 2: cars keep sliding straight, no steering
    vec2 rc = vec2(.26, -.14);
    float R = .26;
    vec2 v = uv * 1.05;
    col = roadTop(v, rc, R);
    vec2 car = vec2(0., mix(-.4, .1, u));
    col = drawCarTop(col, v, car, 0., 1.);
    // the steering arrow it can't follow
    vec2 a0 = car + vec2(0., .16);
    float arrow = sdSeg(v, a0, a0 + vec2(.06, .07));
    col += vec3(1., .85, .2) * stroke(arrow, .004) * .9 * step(.5, fract(G * 3.));
    expo = 1.;
  } else if (S == 4){                        // second 3: nails & screws slide out of the wood
    col = vec3(.01, .014, .025) + vec3(.02, .03, .05) * (1. - length(uv));
    float k = ease((t - .25) / 1.2);
    float drop = .085 * k * k + .25 * smoothstep(.75, 1., k) * smoothstep(.75, 1., k);
    // upper beam (fixed)
    float top = sdBox(uv - vec2(0., .1), vec2(.27, .05));
    col = mix(col, wood(uv, 1.), fill(top));
    // lower board, hanging on the nails, sliding down
    vec2 lb = vec2(0., -.01 - drop);
    float low = sdBox(uv - lb, vec2(.23, .045));
    col = mix(col, wood(uv - lb, 7.), fill(low));
    col = mix(col, col * .4, stroke(low, .002) + stroke(top, .002));
    for (int i = 0; i < 3; i++){
      float x = -.15 + .15 * float(i);
      vec2 head = vec2(x, lb.y - .055);
      float shaft = sdBox(uv - vec2(x, head.y + .07), vec2(.0045, .07));
      float hd = sdBox(uv - head, vec2(.016, .005));
      float nail = min(shaft, hd);
      vec3 steel = vec3(.62, .66, .72) * (.7 + .3 * smoothstep(-.005, .005, uv.x - x));
      if (i == 1){                            // a screw: threads that turn as it backs out
        float th = stroke(fract((uv.y - head.y) * 90. + G * 6.) - .5, .18) * step(abs(uv.x - x), .009) * step(head.y + .01, uv.y) * step(uv.y, head.y + .14);
        nail = min(nail, sdBox(uv - vec2(x, head.y + .07), vec2(.009, .07)) + (1. - th) * .01);
      }
      col = mix(col, steel, fill(nail) * .95);
    }
    // the gap growing between the boards
    col += HOT * exp(-abs(uv.y - (.05 + lb.y + .045) * .5 - .025) / .004) * .0;
    expo = 1.05;
  } else if (S == 5){                        // second 4: knots untie, threads unravel
    col = vec3(.008, .01, .02) + NEON * .02 * stroke(fract(uv.y * 14.) - .5, .02);
    float un = ease((t - .2) / (D - .3));
    vec2 v = rot2(.25) * uv;
    col = yarn(col, v, un);
    expo = 1.1;
  } else if (S == 6){                        // second 5: friction is back - screech to a stop
    vec2 rc = vec2(.42, -.05);
    float R = .42;
    vec2 v = uv * 1.05 + vec2(0., .02);
    col = roadTop(v, rc, R);
    float k = 1. - pow(1. - clamp(t / 1.6, 0., 1.), 2.);   // decelerating
    vec2 car = vec2(.05 * k, mix(-.3, .1, k));
    float ang = -.5 * k;
    // skid marks behind the wheels
    for (int i = 0; i < 2; i++){
      float x = i == 0 ? -.045 : .045;
      vec2 a = vec2(x, -.3), b = car + rot2(ang) * vec2(x, -.09);
      float sk = sdSeg(v, a, b);
      col = mix(col, vec3(.005), smoothstep(.009, .004, sk) * .85 * step(v.y, b.y));
    }
    col = drawCarTop(col, v, car, ang, 1.);
    // tyre smoke
    for (int i = 0; i < 10; i++){
      float fi = float(i);
      vec2 sp = car + rot2(ang) * vec2((h11(fi) - .5) * .12, -.11) + vec2(0., -fi * .02 * k) + .03 * vec2(sin(fi * 3. + G), cos(fi + G));
      col = mix(col, vec3(.7, .72, .75), .25 * exp(-length(v - sp) / (.02 + .01 * fi * k)) * (1. - k * .6));
    }
    expo = 1.;
  }
  return col;
}
