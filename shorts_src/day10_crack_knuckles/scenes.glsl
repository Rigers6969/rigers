// Day 10 - What Happens If You Crack Your Knuckles Every Day?   (hologram hands, joint cutaway, MRI, X-ray)

const vec3 HOLO = vec3(.25, .85, 1.);
const vec3 HRED = vec3(1., .22, .15);
const vec3 HGRN = vec3(.3, 1., .55);
const vec3 HORG = vec3(1., .55, .15);
const vec3 FLUID = vec3(.2, .55, 1.);

// finger layout (back of the right hand, fingers up). unit = hand length, wrist at y = 0
vec2 fBase(int i){ return vec2(-.155 + .103 * float(i), .47 + (i == 1 ? .02 : i == 3 ? -.035 : 0.)); }
float fLen(int i){ return i == 0 ? .40 : i == 1 ? .45 : i == 2 ? .42 : .32; }
float fW(int i){ return i == 3 ? .037 : .043; }

// curl: 0 = straight, 1 = bent at the middle joints (a "crack" pose)
float handSDF(vec2 p, float curl){
  float d = sdBox(p - vec2(0., .27), vec2(.165, .17)) - .05;                  // palm
  d = smin(d, sdBox(p - vec2(0., .04), vec2(.12, .08)) - .03, .06);           // wrist
  for (int i = 0; i < 4; i++){
    vec2 b = fBase(i); float L = fLen(i); float w = fW(i);
    vec2 j1 = b + vec2(0., L * .45);
    vec2 j2 = j1 + vec2(0., L * .3) * (1. - .55 * curl);
    vec2 tip = j2 + vec2(0., L * .25) * (1. - .7 * curl);
    d = smin(d, sdCapsule(p, b - vec2(0., .05), j1, w), .03);
    d = min(d, sdCapsule(p, j1, j2, w * .93));
    d = min(d, sdCapsule(p, j2, tip, w * .85));
  }
  d = smin(d, sdCapsule(p, vec2(.17, .17), vec2(.27, .33), .05), .04);         // thumb
  d = min(d, sdCapsule(p, vec2(.27, .33), vec2(.33, .45), .043));
  return d;
}

vec3 holoHand(vec3 col, vec2 uv, vec2 wrist, float hl, float mirror, float curl, vec3 tint){
  vec2 q = (uv - wrist) / hl;
  q.x *= mirror;
  float d = handSDF(q, curl) * hl;
  float inside = fill(d);
  float rim = exp(-abs(d) / max(hl * .004, px * 1.2));
  float slices = stroke(fract(q.y * 40.) - .5, .06) * inside;
  float scan = .75 + .25 * sin(uv.y * 900. + G * 14.);
  col = col * (1. - inside * .55);
  col += tint * inside * (.1 + .08 * q.y) * scan;
  col += tint * slices * .14 * scan;
  col += tint * rim * 1.25;
  col += tint * exp(-max(d, 0.) / (hl * .03)) * .12;
  return col;
}

// glowing knuckle dots (MCP joints)
vec3 knuckles(vec3 col, vec2 uv, vec2 wrist, float hl, float mirror, vec3 c, float amt, float pulse){
  for (int i = 0; i < 4; i++){
    vec2 b = fBase(i); b.x *= mirror;
    vec2 k = wrist + b * hl;
    float d = length(uv - k);
    float r = hl * .035 * (1. + .35 * pulse);
    col += c * (fill(d - r) * .9 + exp(-d / (hl * .06)) * .5) * amt;
  }
  return col;
}

// ---- the joint cutaway. gap: extra distance between bone ends, bub: bubble radius (joint units)
vec3 joint(vec3 col, vec2 uv, vec2 c, float s, float gap, float bub, float flash, bool mri){
  vec2 p = (uv - c) / s;
  float low = sdCapsule(p, vec2(0., -1.6), vec2(0., -.16), .2);                // metacarpal with a round head
  low = smin(low, length(p - vec2(0., -.2)) - .25, .05);
  float upY = .05 + gap;
  float up = sdBox(p - vec2(0., upY + .75), vec2(.2, .75)) - .04;
  up = max(up, -(length(p - vec2(0., upY - .2)) - .28));                       // concave cup
  float cap = sdBox(p - vec2(0., -.05 + gap * .5), vec2(.36, .42 + gap * .5)) - .1;
  float capW = abs(cap) - .025;
  vec2 bc = vec2(0., .09 + gap * .5);
  float bd = length(p - bc) - bub;
  float skin = sdCapsule(p, vec2(0., -2.), vec2(0., 2.), .62);
  if (mri){
    vec3 m = vec3(.05) + .04 * fbm3(p * 9. + G * .5);
    m = mix(m, vec3(.2) + .05 * fbm3(p * 5.), fill(skin * s));
    m = mix(m, vec3(.62), fill(cap * s) * .9);                                  // fluid / soft tissue bright
    m = mix(m, vec3(.3) + .1 * fbm3(p * 14.), fill(min(low, up) * s));        // bone marrow grey
    m = mix(m, vec3(.03), stroke(min(low, up) * s, .004));                       // cortex dark line
    m = mix(m, vec3(.005), fill(bd * s));                                        // the dark cavity
    m += vec3(.2, .8, 1.) * stroke(length(p - bc) - .2, .006 / s * s) * step(.001, bub) * (.5 + .5 * sin(G * 6.));
    return m;
  }
  col = mix(col, col * .5 + HOLO * .05, fill(skin * s));
  col += HOLO * exp(-abs(skin * s) / .003) * .9;
  col = mix(col, FLUID * .12, fill(cap * s));
  col += FLUID * (.12 + .12 * fbm3(p * 6. + G * .4)) * fill(cap * s);           // synovial fluid
  col = mix(col, vec3(.45, .4, .55), fill(capW * s));                           // capsule wall
  col += HOLO * exp(-abs(capW * s) / .004) * .5;
  float bmin = min(low, up);
  vec3 b1 = vec3(.62, .56, .46) * (.45 + .55 * smoothstep(-.3, .15, p.x)) * (.8 + .2 * fbm3(p * 20.));
  b1 *= .7 + .3 * smoothstep(0., -.08, bmin);
  col = mix(col, b1, fill(bmin * s));
  col += vec3(1., .9, .7) * exp(-abs(bmin) * s / .002) * .25;
  col = mix(col, vec3(.75, .92, 1.) * .45, fill(bd * s));                       // the gas bubble
  col += vec3(.9, 1., 1.) * stroke(bd * s, .0025) * 1.2;
  col += vec3(1.) * exp(-length(p - bc) / .35) * flash * 2.;
  return col;
}

// X-ray bones of a hand
vec3 xray(vec3 col, vec2 uv, vec2 wrist, float hl, vec3 hot, float hotAmt){
  vec2 q = (uv - wrist) / hl;
  float soft = handSDF(q, 0.) * hl;
  col = mix(col, vec3(.08, .12, .18), fill(soft) * .9);
  col += vec3(.2, .35, .5) * exp(-abs(soft) / .004) * .3;
  float bones = 1e9;
  for (int i = 0; i < 4; i++){
    vec2 b = fBase(i); float L = fLen(i);
    vec2 mc0 = vec2(b.x * .6, .12);
    bones = min(bones, sdCapsule(q, mc0, b - vec2(0., .02), .022));
    vec2 j1 = b + vec2(0., L * .45), j2 = j1 + vec2(0., L * .3), tip = j2 + vec2(0., L * .23);
    bones = min(bones, sdCapsule(q, b + vec2(0., .02), j1 - vec2(0., .012), .02));
    bones = min(bones, sdCapsule(q, j1 + vec2(0., .012), j2 - vec2(0., .01), .017));
    bones = min(bones, sdCapsule(q, j2 + vec2(0., .01), tip, .014));
    float k = length(q - b);
    col += hot * exp(-k / .03) * hotAmt;
  }
  bones = min(bones, sdCapsule(q, vec2(.12, .1), vec2(.25, .3), .026));
  bones = min(bones, sdCapsule(q, vec2(.265, .325), vec2(.32, .43), .022));
  bones = min(bones, sdBox(q - vec2(0., .06), vec2(.11, .05)) - .02);           // wrist bones
  float bd = bones * hl;
  col = mix(col, vec3(.85, .92, 1.) * (.7 + .3 * fbm3(q * 30.)), fill(bd) * .9);
  col += vec3(.6, .8, 1.) * exp(-max(bd, 0.) / .006) * .25;
  return col;
}

vec3 sceneColor(vec2 uv, inout float expo){
  float u = clamp(t / D, 0., 1.);
  vec3 col = labBg(uv, G);
  float hl = .5;
  vec2 wr = vec2(-.02, -.3);

  if (S == 1 || S == 10){                 // a hand cracking its knuckles
    float z = S == 1 ? 1. - .06 * u : .94 + .06 * u;
    vec2 v = uv * z;
    col = labBg(v, G);
    float pulse = pow(max(0., sin(G * 2.2)), 16.);
    col = holoHand(col, v, wr, hl, 1., .25 * pulse, HOLO);
    col = knuckles(col, v, wr, hl, 1., mix(HOLO, vec3(1., .85, .3), pulse), .6 + .6 * pulse, pulse);
  } else if (S == 2){                     // the pop: a gas bubble forms in the joint fluid
    float tp = P[0];
    float pre = clamp(t / max(tp, .1), 0., 1.);
    float post = clamp((t - tp) / .15, 0., 1.);
    float gap = .02 + .05 * ease(pre) + .08 * post;
    float bub = .12 * post * (1. + .03 * sin(G * 3.));
    float flash = exp(-max(t - tp, 0.) / .08) * step(tp, t);
    col = joint(col, uv, vec2(0., -.03), .27, gap, bub, flash, false);
    expo = 1.1;
  } else if (S == 3){                     // filmed in an MRI
    float gap = .1;
    float bub = .12 * ease((t - .5) / .25);
    col = joint(col, uv, vec2(0., -.03), .27, gap, bub, 0., true);
    col *= .85 + .15 * sin(uv.y * 700.);
    // MRI frame corners
    col = mix(col, vec3(.6), stroke(sdBox(uv - vec2(0., -.03), vec2(.2, .2)), .0015) * .6);
    expo = 1.;
  } else if (S == 4){                     // the bubble dissolves: about 20 minutes to reload
    float k = ease(u);
    col = joint(col, uv, vec2(0., -.03), .27, .1 - .08 * k, .12 * (1. - k), 0., false);
    expo = 1.1;
  } else if (S == 5 || S == 6 || S == 7){ // two hands: left cracked for decades, right never
    float pulse = S == 6 ? pow(max(0., sin(G * 4.)), 12.) : 0.;
    vec3 lc = S == 7 ? HGRN : mix(HOLO, HORG, S == 6 ? .85 : .0);
    vec3 rc = S == 7 ? HGRN : HOLO;
    float h2 = .3;
    col = holoHand(col, uv, vec2(-.125, -.2), h2, -1., .2 * pulse, lc);
    col = holoHand(col, uv, vec2(.125, -.2), h2, 1., 0., rc);
    if (S == 6) col = knuckles(col, uv, vec2(-.125, -.2), h2, -1., HORG, .5 + .8 * pulse, pulse);
  } else if (S == 8){                     // bigger studies: X-rays, no arthritis link
    col = mix(vec3(.01, .015, .03), vec3(.02, .04, .07), smoothstep(-.5, .5, uv.y));
    col = xray(col, uv, wr + vec2(-.02, .0), hl, HGRN, .35 + .2 * sin(G * 3.));
    // scanner line
    float sy = mix(.3, -.35, fract(t * .5));
    col += vec3(.4, .9, 1.) * exp(-abs(uv.y - sy) / .004) * .6;
  } else if (S == 9){                     // pain or swelling: see a doctor
    col = holoHand(col, uv, wr, hl, 1., 0., mix(HOLO, HRED, .35));
    vec2 k = wr + fBase(1) * hl;
    float pr = .5 + .5 * sin(G * 5.);
    col += HRED * (exp(-length(uv - k) / .035) * (.8 + .6 * pr) + exp(-length(uv - k) / .1) * .3);
  }
  col *= mix(1., S == 8 ? .6 : .4, smoothstep(.18, .3, uv.y));
  return col;
}
