// Day 14 - What Happens If You Wake Up a Sleepwalker?   (night house, sleepwalker, hologram heart + brain)

const vec3 MOONC = vec3(.45, .62, 1.);
const vec3 HOLO = vec3(.25, .85, 1.);
const vec3 HRED = vec3(1., .22, .16);
const vec3 HGRN = vec3(.3, 1., .55);
const vec3 WARM = vec3(1., .72, .4);

// ---------------------------------------------------------------- a dark corridor at night (one-point perspective)
// light: 0 = moonlight only, 1 = the lights snap on
vec3 hallway(vec2 uv, float light, out float zHit){
  vec2 vp = vec2(0., .04);
  vec2 q = uv - vp;
  float Wx = .3, Hf = .34, Hc = .3, zEnd = 3.4;
  float zw = Wx / max(abs(q.x), 1e-4);
  float zf = q.y < 0. ? Hf / -q.y : 1e9;
  float zc = q.y > 0. ? Hc / q.y : 1e9;
  float z = min(zw, min(zf, zc));
  vec3 col;
  vec3 amb = mix(vec3(.012, .016, .03), vec3(.085, .07, .055), light);
  if (z > zEnd){                                     // end wall with a door
    z = zEnd;
    vec2 w = q * zEnd;                               // world coords on the end wall
    col = amb * 1.1;
    float door = sdBox(w - vec2(.06, -.08), vec2(.1, .26));
    col = mix(col, amb * .55 + vec3(.01, .008, .006), fill(door / zEnd));
    col += WARM * .5 * smoothstep(.012, 0., abs(w.y + .335)) * step(abs(w.x - .06), .1) * (1. - light);   // light under the door
    col += amb * stroke(door / zEnd, .0012) * 1.5;
  } else if (z == zw){                               // side walls
    float side = sign(q.x);
    vec2 w = vec2(z, q.y * z);                       // along, height
    col = amb * (1. - .1 * side);
    col *= .8 + .2 * step(.5, fract(w.x * 1.2));
    col += amb * .6 * smoothstep(.006, 0., abs(w.y + Hf - .06));                 // skirting board
    if (side < 0.){                                  // the window on the left wall
      float win = sdBox(w - vec2(1.55, .03), vec2(.32, .16));
      vec3 sky = MOONC * .5 + MOONC * .5 * smoothstep(.1, -.2, w.y);
      float bars = max(stroke(w.x - 1.55, .012), stroke(w.y - .03, .012));
      col = mix(col, mix(sky * (1. - bars * .9), amb * 2., light * .7), fill(win * .3));
    } else {                                         // picture frames on the right
      float fr = sdBox(vec2(mod(w.x, 1.1) - .55, w.y - .05), vec2(.16, .1));
      col += amb * 2. * stroke(fr * .3, .002);
    }
  } else if (z == zf){                               // floorboards
    vec2 w = vec2(q.x * z, z);
    col = amb * vec3(1., .85, .7) * 1.2;
    col *= .85 + .15 * step(.5, fract(w.x * 7.));
    // moonlight patch from the window
    vec2 m = vec2(w.x + .05 + (w.y - 1.8) * .25, w.y - 1.9);
    float patch = smoothstep(.02, -.02, sdBox(m, vec2(.12, .35)));
    float bars = max(stroke(m.x, .015), stroke(m.y, .02));
    col += MOONC * .35 * patch * (1. - bars) * (1. - light * .8);
  } else {                                           // ceiling
    col = amb * .7;
    vec2 w = vec2(q.x * z, z);
    col += WARM * light * 3. * smoothstep(.06, .0, length(w - vec2(0., 1.6)) - .05);
  }
  col *= exp(-(z - 1.) * .32);
  col += WARM * light * .15 * exp(-length(q) / .25);
  zHit = z;
  return col;
}

// a sleepwalker seen from the front, standing on the corridor floor at depth zw
vec3 walker(vec3 col, vec2 uv, float zw, float light, float startle){
  vec2 vp = vec2(0., .04);
  float hg = .6 / zw;
  float bob = .012 * abs(sin(G * 3.6)) / zw;
  vec2 feet = vp + vec2(.012 * sin(G * 1.8) / zw, -.34 / zw + bob);
  vec2 q = (uv - feet) / hg;
  float d = humanFront(q) * hg;
  float dl = humanFront(q + vec2(.012, 0.)) * hg;   // sample to the left: rim light from the window
  vec3 body = mix(vec3(.012, .014, .025), vec3(.03, .025, .03), light);
  body += mix(vec3(.05, .06, .09), vec3(.08, .06, .05), light) * smoothstep(.3, 1., q.y) * .4;
  float rim = smoothstep(0., hg * .01, dl) * fill(d);
  col = mix(col, body, fill(d));
  col += MOONC * rim * .9 * (1. - light);
  // eyes wide open, catching the light
  for (int i = 0; i < 2; i++){
    vec2 e = vec2(i == 0 ? -.022 : .022, .925);
    float de = length((q - e) / vec2(1., .7)) * hg;
    col += mix(vec3(.75, .85, 1.), vec3(1.), light) * smoothstep(.0045 * hg / .3, .0, de) * (1.2 + startle * 2.);
  }
  return col;
}

// ---------------------------------------------------------------- ECG trace
float ecgShape(float x){           // x: 0..1 within one beat
  float p = .12 * exp(-pow((x - .18) / .03, 2.));
  float q = -.12 * exp(-pow((x - .3) / .008, 2.));
  float r = 1. * exp(-pow((x - .32) / .01, 2.));
  float s = -.25 * exp(-pow((x - .345) / .01, 2.));
  float tw = .25 * exp(-pow((x - .55) / .05, 2.));
  return p + q + r + s + tw;
}
vec3 ecg(vec3 col, vec2 uv, float y0, float amp, float bpm, vec3 c, float head){
  float span = .56;
  float x = uv.x + span * .5;
  if (x < 0. || x > span) return col;
  float beats = span / (60. / bpm) * .45;          // beats across the strip
  float ph = x / span * beats;
  float y = y0 + amp * ecgShape(fract(ph));
  float ph2 = (x + px * 2.) / span * beats;
  float y2 = y0 + amp * ecgShape(fract(ph2));
  float slope = (y2 - y) / (px * 2.);
  float d = abs(uv.y - y) / sqrt(1. + slope * slope);
  float hx = fract(head) * span;                  // sweep head
  float age = mod(hx - x, span) / span;
  float vis = exp(-age * 2.5);
  col += c * (smoothstep(.0035, .0, d) * 1.3 + exp(-d / .01) * .25) * vis;
  col += vec3(1.) * exp(-length(vec2(x - hx, uv.y - y)) / .008) * .8 * step(abs(x - hx), .02);
  return col;
}

// ---------------------------------------------------------------- hologram brain (side view, front = +x)
float brainSd(vec2 p){
  float cer = length((p - vec2(0., .06)) / vec2(.5, .34)) - 1.;
  cer *= .34;
  float temporal = (length((p - vec2(.05, -.12)) / vec2(.33, .15)) - 1.) * .15;
  float d = smin(cer, temporal, .06);
  d = max(d, -(p.y + .2 + .08 * p.x));
  float cbl = (length((p - vec2(-.33, -.2)) / vec2(.17, .1)) - 1.) * .1;
  d = min(d, cbl);
  d = min(d, sdCapsule(p, vec2(-.1, -.18), vec2(-.16, -.48), .055));
  return d;
}
// awake: 0..1 how much of the brain lights up "awake" (the back), the front stays asleep; dissolve: memory fading
vec3 brain(vec3 col, vec2 uv, vec2 c, float s, float awake, float dissolve){
  vec2 p = (uv - c) / s;
  float d = brainSd(p) * s;
  float inside = fill(d);
  float w = fbm3(p * 3. + 1.7);
  float gy = stroke(sin((w * 7. + p.x * 3. + p.y * 5.) * 5.), .22) * inside * smoothstep(-.18, -.1, p.y);
  float front = smoothstep(.0, .2, p.x);           // frontal area
  float wakeMask = (1. - front) * awake;
  vec3 tint = mix(vec3(.35, .4, 1.), vec3(1., .65, .2), wakeMask);
  float pulse = .75 + .25 * sin(G * 6. - p.x * 10.);
  float keep = 1.;
  if (dissolve > 0.){
    float cell = h21(floor(p * 40.));
    keep = step(dissolve * 1.1, cell);
    col += vec3(.6, .85, 1.) * smoothstep(.06, 0., abs(cell - dissolve * 1.1)) * inside * step(.01, dissolve) * 1.2;
  }
  col = mix(col, col * .5, inside * .6);
  col += tint * inside * (.12 + .1 * w) * keep;
  col += tint * gy * .45 * mix(.4, pulse * 1.4, wakeMask) * keep;
  col += mix(HOLO, tint, .6) * exp(-abs(d) / max(s * .006, px)) * 1.1;
  col += tint * exp(-max(d, 0.) / (s * .05)) * .12 * mix(1., keep, inside);
  return col;
}

// ---------------------------------------------------------------- open eyes in the dark
vec3 eyes(vec2 uv, float tt, float startle){
  vec3 col = vec3(.008, .01, .02);
  vec2 c = vec2(0., .0);
  // face: dim moonlit skin from the left
  float face = smoothstep(.55, .1, length((uv - c) / vec2(1.1, 1.)));
  col += vec3(.05, .055, .09) * face * (.5 + .5 * smoothstep(.3, -.3, uv.x));
  for (int i = 0; i < 2; i++){
    float sx = i == 0 ? -1. : 1.;
    vec2 e = c + vec2(.12 * sx, .03);
    vec2 q = uv - e;
    float open = mix(1., 1.35, startle);
    float R = .12, k = .085 / open;
    float al = max(length(q - vec2(0., -k)) - R, length(q - vec2(0., k)) - R);
    // brow + lid shadows
    float by = .085 - 2.2 * q.x * q.x;
    col += vec3(.04, .045, .07) * smoothstep(.012, .0, abs(q.y - by) - .004) * smoothstep(.1, .06, abs(q.x)) * .7;
    col *= 1. - .5 * smoothstep(.03, 0., al) * (1. - fill(al));
    if (al < .003){
      vec2 look = vec2(.004 * sin(tt * .3), 0.);
      float id = length(q - look);
      vec3 sclera = vec3(.5, .52, .6) * (.55 + .45 * smoothstep(.08, 0., abs(q.x)));
      sclera *= .6 + .4 * smoothstep(-.03, .02, -q.y + .0);
      vec3 ec = sclera;
      float pup = mix(.024, .012, startle);
      ec = mix(ec, vec3(.12, .22, .3) * (.6 + .6 * fbm3(vec2(atan(q.y, q.x) * 6., id * 60.))), smoothstep(.034 + px, .034 - px, id));
      ec = mix(ec, vec3(.0), smoothstep(pup + px, pup - px, id));
      ec += vec3(.9, .95, 1.) * smoothstep(.007, .002, length(q - look - vec2(-.012, .012))) * 1.2;   // glassy glint
      ec *= smoothstep(.0, -.02, al) * .7 + .3;                   // lid shadow at the edge
      col = mix(col, ec * .9, fill(al));
    }
  }
  col *= .25 + .9 * exp(-pow((uv.y - .03) / .085, 2.));      // a strip of moonlight across the eyes
  return col;
}

// ---------------------------------------------------------------- stairs (side view)
vec3 stairs(vec2 uv, float tt, float walkX){
  vec3 col = mix(vec3(.01, .013, .025), vec3(.02, .025, .05), smoothstep(-.4, .4, uv.y));
  // window with the moon
  float win = sdBox(uv - vec2(-.12, .2), vec2(.09, .12));
  col = mix(col, MOONC * .35 + vec3(.0, .0, .05), fill(win));
  col += vec3(.9, .95, 1.) * smoothstep(.022, .018, length(uv - vec2(-.09, .24))) * .8;
  col = mix(col, vec3(.01), max(stroke(uv.x + .12, .005), stroke(uv.y - .2, .005)) * fill(win - .005));
  // stairs going down to the right from x0
  float x0 = .02, y0 = -.12, sw = .055, sh = .05;
  float n = floor((uv.x - x0) / sw) + 1.;
  float top = uv.x < x0 ? y0 : y0 - n * sh;
  float solid = smoothstep(px, -px, uv.y - top);
  vec3 wood = vec3(.04, .03, .03) * (.7 + .3 * fbm3(uv * vec2(40., 5.)));
  col = mix(col, wood, solid);
  // glowing red edges on every step (danger)
  float pulse = .6 + .4 * sin(tt * 6.);
  float edge = uv.x < x0 ? exp(-length(uv - vec2(x0, y0)) / .01) : exp(-abs(uv.y - top) / .004) * step(top - .002, uv.y + .01);
  if (uv.x >= x0) edge *= smoothstep(.0, .015, fract((uv.x - x0) / sw) * sw);
  col += HRED * edge * 1.2 * pulse * smoothstep(.0, .01, uv.y - top + .01);
  col += HRED * .06 * pulse * exp(-length(uv - vec2(.15, -.25)) / .25);
  // the sleepwalker on the landing, walking toward the edge
  vec2 feet = vec2(walkX, y0 + .002);
  float hgt = .26;
  vec2 q = (uv - feet) / hgt;
  q.y -= .01 * abs(sin(tt * 3.6));
  float d = person(q) * hgt;
  col = mix(col, vec3(.005, .006, .012), fill(d));
  col += MOONC * .5 * smoothstep(px * 4., 0., abs(d)) * step(uv.x, feet.x);
  return col;
}

// ---------------------------------------------------------------- bedroom: guide them back to bed
vec3 bedroom(vec2 uv, float k, float tt){
  vec3 col = mix(vec3(.012, .016, .035), vec3(.02, .028, .06), smoothstep(-.3, .4, uv.y));
  float flo = -.17;
  // window + moonbeam
  float win = sdBox(uv - vec2(.12, .2), vec2(.08, .11));
  col = mix(col, MOONC * .4, fill(win));
  col = mix(col, vec3(.01), max(stroke(uv.x - .12, .004), stroke(uv.y - .2, .004)) * fill(win));
  float beam = smoothstep(.1, .0, abs(uv.x - .12 + (uv.y - .2) * .6) - .05) * step(uv.y, .2);
  col += MOONC * .05 * beam;
  if (uv.y < flo) col = vec3(.02, .018, .02) + MOONC * .05 * beam;
  // bed on the right
  vec2 b = vec2(.17, flo);
  float frame = sdBox(uv - b - vec2(0., .055), vec2(.14, .03));
  float head = sdBox(uv - b - vec2(.13, .1), vec2(.012, .1));
  float mat = sdBox(uv - b - vec2(0., .095), vec2(.13, .018)) - .006;
  float pil = length((uv - b - vec2(.09, .125)) / vec2(.045, .018)) - 1.;
  float blanket = sdBox(uv - b - vec2(-.03, .108), vec2(.1, .01)) - .008;
  float legs = min(sdBox(uv - b - vec2(-.13, .012), vec2(.006, .014)), sdBox(uv - b - vec2(.13, .012), vec2(.006, .014)));
  col = mix(col, vec3(.05, .035, .03), fill(min(min(frame, head), legs)));
  col = mix(col, vec3(.16, .17, .22), fill(mat));
  col = mix(col, vec3(.25, .27, .33), fill(pil * .018));
  col = mix(col, vec3(.1, .18, .32) * (.8 + .2 * sin(uv.x * 80.)), fill(blanket));
  col += MOONC * .15 * beam * fill(min(mat, blanket));
  // the sleepwalker, gently guided by a helper
  float wx = mix(-.13, -.03, k);
  // green guide path
  float pathY = flo + .02;
  float pk = .5 + .5 * sin((uv.x * 40. - tt * 3.));
  float onPath = smoothstep(.004, .0, abs(uv.y - pathY)) * step(wx + .03, uv.x) * step(uv.x, .03) * step(.5, fract(uv.x * 40. - tt * 2.));
  col += HGRN * onPath * .9;
  col += HGRN * fill(max(abs(uv.y - pathY) - (.03 - uv.x) * .8, uv.x - .05) ) * step(.0, uv.x) * .9;
  float hgt = .25;
  vec2 q = (uv - vec2(wx, flo)) / hgt;
  q.y -= .008 * abs(sin(tt * 3.));
  float d = person(q) * hgt;
  vec2 q2 = (uv - vec2(wx - .07, flo)) / (hgt * 1.02);
  q2.y -= .008 * abs(sin(tt * 3. + 1.));
  float d2 = person(vec2(-q2.x, q2.y)) * hgt;
  d2 = min(d2, sdCapsule(uv, vec2(wx - .06, flo + .17), vec2(wx - .015, flo + .15), .008));   // the helper's hand on the arm
  col = mix(col, vec3(.006, .007, .014), fill(min(d, d2)));
  col += MOONC * .45 * smoothstep(px * 4., 0., abs(min(d, d2))) * step(.0, uv.x - wx + .02);
  col += HGRN * .5 * smoothstep(px * 4., 0., abs(d2));
  return col;
}

vec3 sceneColor(vec2 uv, inout float expo){
  float u = clamp(t / D, 0., 1.);
  vec3 col = vec3(0.);
  float zh;

  if (S == 1 || S == 10){                  // a sleepwalker coming down the dark corridor
    float z = S == 1 ? 1. - .05 * u : .95 + .05 * u;
    vec2 v = uv * z;
    col = hallway(v, 0., zh);
    col = walker(col, v, S == 1 ? 2.4 - .5 * u : 1.9 - .3 * u, 0., 0.);
    expo = 1.6;
  } else if (S == 2 || S == 3){            // the old warning: a heart attack?  -> myth
    bool myth = S == 3;
    float k = myth ? ease(u * 3.) : 0.;
    vec3 tint = mix(HRED, HGRN, k);
    col = labBg(uv, G);
    float H2 = 1.25;
    vec2 f2 = vec2(0., .06 - .69 * H2);
    col = holoBody(col, uv, f2, H2, mix(mix(HOLO, HRED, .55), HOLO, k), 0.);
    float bpm = mix(150., 65., k);
    float beat = pow(max(0., sin(G * bpm / 60. * PI)), 8.);
    col = organ(col, uv, f2, H2, vec2(.028, .7), vec2(.034, .04) * (1. + .12 * beat), tint, .9 + .6 * beat);
    col = ecg(col, uv, -.06, .09, bpm, tint, G * .6);
    col += HRED * .07 * (1. - k) * step(.5, fract(G * 2.)) * smoothstep(.15, .55, length(uv * vec2(1.5, .9)));
    col *= mix(1., .32, smoothstep(.15, .27, uv.y));
    expo = 1.1;
  } else if (S == 4){                      // half asleep, half awake
    col = labBg(uv, G);
    col = brain(col, uv, vec2(0., .0), .42, ease((t - .3) / 1.2), 0.);
    col *= mix(1., .35, smoothstep(.17, .28, uv.y));
    expo = 1.15;
  } else if (S == 5){                      // eyes open, nobody home
    col = eyes(uv * (1.08 - .08 * u), G, 0.);
    expo = 1.5;
  } else if (S == 6){                      // shake or shout: the lights snap on, they wake confused
    float on = step(.25, t);
    vec2 v = uv * (1. - .04 * u);
    col = hallway(v, on, zh);
    col = walker(col, v, 1.45, on, on * exp(-(t - .25) * 2.));
    col += HRED * .12 * on * (.5 + .5 * sin(G * 14.)) * smoothstep(.2, .6, length(uv * vec2(1.4, .9)));
    expo = mix(1.6, 1.1, on);
  } else if (S == 7){                      // they won't remember a thing
    col = labBg(uv, G);
    col = brain(col, uv, vec2(0., .0), .42, 1., ease((t - .2) / (D * .7)));
    col *= mix(1., .35, smoothstep(.17, .28, uv.y));
    expo = 1.15;
  } else if (S == 8){                      // the real danger: stairs
    float wx = -.16 + .12 * ease(u);
    col = stairs(uv * .95, G, wx);
    expo = 1.4;
  } else if (S == 9){                      // gently guide them back to bed
    col = bedroom(uv, ease(u), G);
    expo = 1.45;
  }
  return col;
}
