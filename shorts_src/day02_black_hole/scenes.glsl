// Day 2 - What If You Fell Into a Black Hole?

float arrowSd(vec2 p, vec2 a, vec2 b, float w){
  vec2 dir = normalize(b - a);
  vec2 n = vec2(-dir.y, dir.x);
  float headL = w * 3.2;
  vec2 hb = b - dir * headL;
  float shaft = sdCapsule(p, a, hb, w * .5);
  vec2 q = p - hb; float along = dot(q, dir); float across = abs(dot(q, n));
  float head = max(-along, max(along - headL, across - (headL - along) * .62));
  return min(shaft, head);
}

vec3 glowArrow(vec3 col, vec2 uv, vec2 a, vec2 b, float w, vec3 c, float amt){
  float d = arrowSd(uv, a, b, w);
  col += c * exp(-max(d, 0.) / (w * .9)) * .35 * amt;
  col = mix(col, c * 1.6, fill(d) * amt);
  return col;
}

// the torn-apart astronaut as a glowing stream spiralling into the disk (the classic picture)
vec3 stream(vec3 col, vec2 uv, vec2 c, float head, float fl){
  float best = 1e9; float bs = 0.;
  vec2 prev = c + vec2(.42, .0);
  for (int i = 1; i <= 36; i++){
    float s = float(i) / 36.;
    if (s > head + .03) break;
    float th = .35 + s * 5.2;
    float r = mix(.46, .155, pow(s, .8));
    vec2 pt = c + r * vec2(cos(th), sin(th) * fl);
    vec2 pa = uv - prev, ba = pt - prev;
    float hh = clamp(dot(pa, ba) / dot(ba, ba), 0., 1.);
    float dd = length(pa - ba * hh);
    if (dd < best){ best = dd; bs = (float(i) - 1. + hh) / 36.; }
    prev = pt;
  }
  float tail = smoothstep(head + .02, head - .06, bs) * smoothstep(0., .08, bs + .02);
  float w = mix(.011, .003, bs);
  vec3 cc = mix(vec3(.55, .9, 1.), vec3(1., .3, .55), sat(bs * 1.2));
  col = mix(col, vec3(0.), smoothstep(w * 2.2 + px, w * 2.2 - px, best) * tail * .8);   // dark edge
  col = mix(col, cc * 1.25, smoothstep(w + px, w - px, best) * tail);
  col += cc * exp(-best / (w * 3. + px * 2.)) * .5 * tail;
  return col;
}

// corner brackets (a camera viewfinder) around a point
vec3 brackets(vec3 col, vec2 uv, vec2 c, vec2 hs, vec3 bc, float amt, float th){
  vec2 q = abs(uv - c) - hs;
  float L = min(hs.x, hs.y) * .45;
  float dh = max(abs(q.y), max(-(q.x + L), q.x));
  float dv = max(abs(q.x), max(-(q.y + L), q.y));
  float d = min(dh, dv);
  col = mix(col, vec3(0.), smoothstep(th * 2.2, th * 1.2, d) * amt * .6);
  col = mix(col, bc, smoothstep(th + px, th - px, d) * amt);
  return col;
}

vec3 sceneColor(vec2 uv, inout float expo){
  float u = clamp(t / D, 0., 1.);
  vec3 col = vec3(0.);

  if (S == 1 || S == 10){   // hook / loop: astronaut falling toward a glowing black hole
    float z = S == 1 ? 1. - .07 * u : .93 + .07 * u;
    vec2 v = uv * z;
    vec2 c = vec2(.03, .12);
    col = blackHole(v, c, .042, .2, vec2(G * .004, 0.), 1.);
    float a = .55 + .2 * sin(G * .7);
    col = drawAstronaut(col, v, vec2(-.12, -.08) + vec2(.01, .02) * sin(G * .5), .17, a, vec2(1.), vec3(.9));
    expo = 1.1;
  } else if (S == 2){       // a small black hole: you're still far away, drifting closer
    float z = 1.15 - .25 * ease(u);
    vec2 v = uv * z;
    vec2 c = vec2(.06, .15);
    col = blackHole(v, c, .022, .16, vec2(3.1 + G * .006, 1.), 1.);
    col = drawAstronaut(col, v, vec2(-.16, -.07) + vec2(.05, .04) * u, .19, .6 - .15 * u, vec2(1.), vec3(.85));
    expo = 1.15;
  } else if (S == 3){       // feet pulled harder than head
    vec2 v = uv;
    vec2 c = vec2(0., -.26);
    col = blackHole(v, c, .045, .22, vec2(7.3, 2.), 1.);
    float st = 1. + .2 * ease(u);
    vec2 feet = vec2(-.035, -.075 + .01 * u);
    float hg = .2;
    col = drawAstronaut(col, v, feet, hg, .04 * sin(G * 1.3), vec2(1. / sqrt(st), st), vec3(.85));
    float k = ease(u * 2.2);
    float hx = feet.x + .135;
    float top = feet.y + hg * st;
    col = glowArrow(col, v, vec2(hx, feet.y + .045), vec2(hx, feet.y - .075 - .03 * ease(u)), .02, vec3(1., .28, .18), k);
    col = glowArrow(col, v, vec2(hx, top - .005), vec2(hx, top - .045), .012, vec3(1., .85, .3), k);
    expo = 1.1;
  } else if (S == 4){       // stretching like spaghetti
    vec2 v = uv;
    vec2 c = vec2(0., -.27);
    col = blackHole(v, c, .045, .22, vec2(7.3, 2.1), 1.);
    float e = pow(ease(u), 1.2);
    float st = 1.2 + 1.1 * e;
    vec2 feet = vec2(-.035, -.085 - .055 * e);
    col = drawAstronaut(col, v, feet, .18, .05 * sin(G * 2.), vec2(1. / (st * st), st), mix(vec3(.9), vec3(1., .55, .35), e));
    col += vec3(1., .25, .1) * .3 * e * exp(-length(v - feet - vec2(0., .15)) / .22);
    expo = 1.1;
  } else if (S == 5){       // spaghettification: a glowing stream spiralling in
    vec2 v = uv * (1.05 - .12 * u);
    vec2 c = vec2(0., -.01);
    col = blackHole(v, c, .055, .3, vec2(1.3, 4.), .55);
    col = stream(col, v, c, .25 + .8 * ease(u), .42);
    expo = 1.1;
  } else if (S == 6){       // a GIANT black hole: start on a tiny astronaut, zoom out to see the size
    float e = ease(u);
    float z = .22 * pow(1.45 / .22, e);
    vec2 c = vec2(0., -.02);
    float rs = .1;
    vec2 ast = vec2(-.02, c.y + 2.6 * rs + .025);
    vec2 cam = mix(ast + vec2(.0, .035), vec2(0., .07), e);
    vec2 v = cam + uv * z;
    col = blackHole(v, c, rs, .16, vec2(5., 5.), 1.);
    col = drawAstronaut(col, v, ast + vec2(.003, .002) * sin(G * 1.7), .028, .25 * sin(G * .8), vec2(1.), vec3(.95));
    col = brackets(col, v, ast + vec2(0., .014), vec2(.03, .03) * (.6 + .4 * z / .22) * .55, vec3(.3, .85, 1.), 1. - e, .0035 * z);
    expo = 1.15;
  } else if (S == 7){       // crossing the edge of a giant one: nothing happens
    vec2 v = uv;
    vec2 c = vec2(0., -1.32);
    col = blackHole(v, c, .4, .1, vec2(2., 6.), .9);
    vec2 feet = vec2(.0, .06 - .4 * ease(u));
    col = drawAstronaut(col, v, feet, .17, .08 * sin(G * .9), vec2(1.), vec3(.9));
    expo = 1.1;
  } else if (S == 8){       // your friend's view: you slow down near the edge
    vec2 v = uv;
    vec2 c = vec2(0., -.17);
    float rs = .075;
    col = blackHole(v, c, rs, .14, vec2(9., 1.), 1.);
    float edgeY = c.y + 2.6 * rs + .006;
    float y = edgeY + .17 * exp(-t * 1.25);
    vec2 feet = vec2(-.02, y);
    vec3 before = col;
    vec3 a = drawAstronaut(col, v, feet, .075, .03 * sin(G), vec2(1.), vec3(.9));
    float red = .35 * ease(u);
    col = mix(before, a * mix(vec3(1.), vec3(1., .35, .2), red), step(.001, length(a - before)));
    col = brackets(col, v, feet + vec2(0., .04), vec2(.07, .065), vec3(.3, .85, 1.), .9, .0035);
    expo = 1.1;
  } else if (S == 9){       // turning red, frozen, fading
    vec2 v = uv * (1. - .1 * u);
    vec2 c = vec2(0., -.37);
    float rs = .11;
    col = blackHole(v, c, rs, .14, vec2(9., 1.), 1.);
    float edgeY = c.y + 2.6 * rs + .006;
    vec2 feet = vec2(-.02, edgeY + .006);
    vec3 before = col;
    vec3 a = drawAstronaut(col, v, feet, .13, 0., vec2(1.), vec3(.9));
    float red = ease(u * 1.6);
    vec3 tint = mix(vec3(1., .5, .35), vec3(1., .12, .05), red) * mix(1., .12, ease((u - .3) * 1.5));
    col = mix(before, a * tint, step(.001, length(a - before)));
    col += vec3(1., .1, .03) * .25 * (1. - ease((u - .4) * 1.6)) * exp(-length(v - feet - vec2(0., .07)) / .09);
    col = brackets(col, v, feet + vec2(0., .068), vec2(.09, .085), vec3(1., .3, .2), .9 * (.6 + .4 * step(.5, fract(G * 2.))), .0035);
    expo = 1.1;
  }
  return col;
}
