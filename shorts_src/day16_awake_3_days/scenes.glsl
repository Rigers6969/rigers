// Day 16 - one bedroom, seen by someone who has not slept for 3 days.

float seg(vec2 p, vec2 a, vec2 b){ vec2 q = p - a, e = b - a; return length(q - e * clamp(dot(q, e) / dot(e, e), 0., 1.)); }
float smn(float a, float b, float k){ float h = clamp(.5 + .5 * (b - a) / k, 0., 1.); return mix(b, a, h) - k * h * (1. - h); }

// coat + hat on a stand; alive 0 = coat, 1 = someone. p: 0 at the floor, about .5 tall
float coat(vec2 p, float alive){
  float breathe = 1. + .03 * sin(G * 2.2) * alive;
  float w = mix(.045, .092, smoothstep(.40, .06, p.y)) * breathe;
  w += .004 * sin(p.y * 70.) * (1. - alive);
  float d = max(abs(p.x) - w, max(p.y - .37, .06 - p.y));
  d = smn(d, seg(p, vec2(-.052, .345), vec2(.052, .345)) - .026, .03);
  float lift = .05 * alive;
  d = smn(d, seg(p, vec2(-.068, .34), vec2(-.098 - lift, .17 + lift * .6)) - .019, .015);
  d = smn(d, seg(p, vec2(.068, .34), vec2(.098 + lift, .17 + lift * .6)) - .019, .015);
  return d;
}
float hat(vec2 p){
  float brim = length((p - vec2(0., .432)) / vec2(1., .22)) - .072;
  float top = sdBox(p - vec2(0., .458), vec2(.036, .022)) - .012;
  return min(brim * .4, top);
}

// day: 0 night .. 1 daylight.  warp: how much the room moves.  alive: coat to person.  eyes: 0..1 open
vec3 room(vec2 uv, float day, float warp, float alive, float eyes, float step_){
  vec2 v = uv;
  v.x += warp * (.022 * sin(uv.y * 9. + G * 2.1) + .010 * sin(uv.y * 23. - G * 3.));
  v.y += warp * .014 * sin(uv.x * 14. + G * 1.7);
  float fl = -.27;
  vec3 night = vec3(.045, .06, .13), noon = vec3(.62, .52, .40);
  vec3 wall = mix(night, noon, day);
  float st = smoothstep(.35, .5, abs(fract(v.x * 14.) - .5));
  vec3 col = wall * (1. - .22 * st);
  col *= 1. - .10 * smoothstep(.46, .5, abs(fract(v.y * 9. + .5 * floor(v.x * 14.)) - .5));
  // floor boards
  if (v.y < fl){
    float z = 1. / (fl - v.y + .10);
    col = mix(vec3(.06, .045, .06), vec3(.42, .26, .15), day) * (.75 + .25 * smoothstep(.0, .08, abs(fract(v.x * z * 1.1) - .5)));
    col *= .7 + 1.6 * (fl - v.y);
  }
  col = mix(col, wall * .55, fill(sdBox(v - vec2(0., fl + .008), vec2(1., .009))));
  // window with moon or sun
  vec2 w = v - vec2(-.135, .085);
  float win = sdBox(w, vec2(.088, .115));
  vec3 sky = mix(vec3(.03, .07, .20) + vec3(.03, .05, .1) * (w.y + .1) * 3., vec3(.55, .80, 1.), day);
  float md = length(w - vec2(.03, .045));
  sky += mix(vec3(.75, .85, 1.), vec3(1., .85, .4), day) * (smoothstep(.024, .021, md) + .25 * exp(-md / .04));
  col = mix(col, sky, fill(win));
  col = mix(col, wall * 1.5 + .05, fill(min(abs(win) - .006, max(win, min(abs(w.x), abs(w.y)) - .0035))));
  // light the window throws
  col += mix(vec3(.10, .17, .34), vec3(.30, .24, .12), day) * exp(-length((v - vec2(.03, -.36)) / vec2(.20, .07)) * 1.6);
  // the stand and the coat, or whoever it is
  float s = 1.12 + .55 * step_;
  vec2 p = (v - vec2(.105 - .10 * step_, fl - .035 - .16 * step_)) / s;
  p.x += .012 * sin(G * 1.3) * alive * p.y * 4.;
  col *= 1. - .5 * exp(-length((p - vec2(0., .0)) / vec2(.12, .022)) * 1.2);
  float stand = min(seg(p, vec2(0., 0.), vec2(0., .43)) - .006, min(seg(p, vec2(0., .05), vec2(-.055, 0.)), seg(p, vec2(0., .05), vec2(.055, 0.))) - .005);
  stand = mix(stand, stand + .02, alive);
  col = mix(col, mix(vec3(.09, .06, .06), vec3(.36, .2, .1), day), fill(stand * s));
  float hd = length((p - vec2(0., .405)) / vec2(.82, 1.)) - .043 * smoothstep(.0, .35, alive);
  float c = coat(p, alive);
  vec3 cc = mix(mix(vec3(.10, .07, .10), vec3(.50, .20, .13), day), vec3(.012, .012, .022), alive * (1. - day));
  cc *= 1. + .35 * smoothstep(.02, .0, abs(p.x)) * (1. - alive);
  if (alive > .02) col = mix(col, vec3(.012, .012, .022), fill(hd * s));
  col = mix(col, cc, fill(c * s));
  float rim = min(c, alive > .02 ? hd : c);
  col += mix(vec3(.22, .38, .75), vec3(.35, .25, .1), day) * exp(-abs(rim) / .006) * smoothstep(.03, -.05, p.x) * .5 * step(-.012, rim) * step(rim, .004);
  col = mix(col, mix(vec3(.05, .04, .07), vec3(.25, .13, .08), day), fill(hat(p) * s));
  // buttons
  for (int i = 0; i < 3; i++) col = mix(col, cc * 2.2 + .03, fill((length(p - vec2(.012, .30 - .06 * float(i))) - .0045) * s) * (1. - alive * .8));
  // eyes
  float bl = eyes * (1. - smoothstep(.96, .985, fract(G * .37)));
  for (int i = 0; i < 2; i++){
    vec2 e = p - vec2(i == 0 ? -.0165 : .0165, .402);
    float ed = length(e / vec2(1., max(.05, .62 * bl))) - .0085;
    col = mix(col, vec3(1., .95, .75), fill(ed * s) * step(.03, eyes));
    col = mix(col, vec3(.02), fill((length(e - vec2(-.0015, 0.)) - .0032) * s) * step(.3, bl));
    col += vec3(1., .85, .5) * exp(-length(e) / .012) * .35 * bl;
  }
  return col;
}

vec3 sceneColor(vec2 uv, inout float expo){
  float u = clamp(t / D, 0., 1.);
  vec2 v = uv;
  vec3 col;
  if (S > 1 && S < 5) v = (uv + vec2(0., .075)) * 1.04;
  if (S == 1){                          // push in on the coat; it looks back
    float k = smoothstep(P[0] - .10, P[0] + .10, t);
    float z = 1. - .16 * ease(u) - .10 * k;
    v = (uv - vec2(.08, .05)) * z + vec2(.08, .05);
    col = room(v, 0., .18 + .25 * k, k, k, 0.);
  } else if (S == 2){                   // day one: slow, doubled
    float o = .011 + .012 * sin(G * 1.9);
    float day = .5 + .5 * cos(u * 5.);
    v.x += .012 * sin(G * 2.3);
    vec3 a = room(v + vec2(o, 0.), day, .06, 0., 0., 0.), b = room(v - vec2(o, 0.), day, .06, 0., 0., 0.);
    col = vec3(a.r, .5 * (a.g + b.g), b.b) * .55 + .45 * .5 * (a + b);
  } else if (S == 3){                   // day two: blackouts, and the coat is nearer each time
    float n = step(P[0] + .2, t) + step(P[2] + .15, t);
    col = room(v, .12, .15, .55 * step(.5, n), 0., .22 * n);
    float c1 = smoothstep(P[0] - .12, P[0], t) * (1. - smoothstep(P[1], P[1] + .1, t));
    float c2 = smoothstep(P[2] - .1, P[2], t) * (1. - smoothstep(P[3], P[3] + .08, t));
    float g = (1. - max(c1, c2)) * (.75 - 2.2 * uv.x * uv.x);
    float edge = min(uv.y + g, g - uv.y);
    col *= smoothstep(-.01, .05, edge);
  } else if (S == 4){                   // walls breathe, day and night race past
    float day = .5 + .5 * sin(t * 5.);
    v *= 1. + .05 * sin(G * 2.);
    v = rot2(.05 * sin(G * 1.3)) * v;
    col = room(v, day * .8, 1.5, .25, 0., 0.);
  } else if (S == 5){                   // day three: someone
    float k = smoothstep(P[0] - .15, P[0] + .12, t);
    v = (uv + vec2(0., .10 + .05 * k)) * (1.08 - .06 * u);
    col = room(v, 0., .55, 1., k, .25 * ease(u) + .35 * k);
    col *= .85 + .15 * sin(G * 11.) * k;
    col += vec3(.10, .0, .0) * k * smoothstep(.3, .7, length(uv * vec2(1.4, .9)));
  } else {                              // morning
    v = (uv - vec2(.08, .05)) * (.88 + .16 * ease(u)) + vec2(.08, .05 + .06);
    col = room(v, ease(u * 2.5 + .25), 0., 0., 0., 0.);
  }
  col = pow(max(col, 0.), vec3(1.35)) * .82;
  return col;
}
