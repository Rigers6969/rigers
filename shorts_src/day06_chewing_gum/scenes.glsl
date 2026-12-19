// Day 6 - What Happens If You Swallow Chewing Gum?   (hologram body + the gum's trip through the gut)

const vec3 HOLO = vec3(.25, .85, 1.);
const vec3 GUT = vec3(1., .35, .6);
const vec3 GUM = vec3(.45, 1., .6);
const vec3 ACID = vec3(1., .85, .2);
const vec3 HRED = vec3(1., .2, .15);

// the digestive tract, body units (feet 0, head 1). mouth -> esophagus -> stomach -> small intestine -> colon -> exit
const int NP = 26;
const vec2 TP[26] = vec2[](
  vec2(0., .885), vec2(0., .80), vec2(.006, .70), vec2(.03, .675), vec2(.06, .66), vec2(.066, .632),
  vec2(.048, .608), vec2(.018, .606), vec2(-.004, .614), vec2(-.022, .596), vec2(.05, .556), vec2(-.05, .556),
  vec2(-.05, .536), vec2(.05, .536), vec2(.05, .516), vec2(-.05, .516), vec2(-.05, .496), vec2(.05, .496),
  vec2(.05, .476), vec2(-.06, .476), vec2(-.078, .462), vec2(-.082, .59), vec2(.082, .59), vec2(.082, .462),
  vec2(.02, .438), vec2(0., .42));

vec2 tractAt(float idx){
  idx = clamp(idx, 0., float(NP - 1) - .001);
  int i = int(floor(idx));
  return mix(TP[i], TP[i + 1], fract(idx));
}

// tube distance + arc position (for the squeezing waves)
vec2 tractDist(vec2 q){
  float best = 1e9, arc = 0., acc = 0.;
  for (int i = 0; i < NP - 1; i++){
    vec2 a = TP[i], b = TP[i + 1];
    vec2 pa = q - a, ba = b - a;
    float L = length(ba);
    float h = clamp(dot(pa, ba) / (L * L), 0., 1.);
    float d = length(pa - ba * h);
    if (d < best){ best = d; arc = acc + h * L; }
    acc += L;
  }
  return vec2(best, arc);
}

vec3 gut(vec3 col, vec2 uv, vec2 feet, float hg, float wave, float glow){
  vec2 q = (uv - feet) / hg;
  if (abs(q.x) > .15 || q.y < .38 || q.y > .95) return col;
  vec2 td = tractDist(q);
  float w = .0075;
  float sq = 1. + .35 * wave * pow(.5 + .5 * sin(td.y * 90. - G * 9.), 6.);   // peristalsis bulges
  float d = (td.x - w * sq) * hg;
  col = mix(col, GUT * .25, fill(d) * .8 * glow);
  col += GUT * exp(-abs(d) / max(hg * .0025, px)) * .9 * glow;
  col += GUT * exp(-max(d, 0.) / (hg * .012)) * .12 * glow;
  // stomach pouch
  float st = (length((q - vec2(.038, .635)) / vec2(.034, .028)) - 1.) * .028 * hg;
  col = mix(col, GUT * .18, fill(st) * glow);
  col += GUT * exp(-abs(st) / max(hg * .0025, px)) * glow;
  return col;
}

vec3 gumBlob(vec3 col, vec2 uv, vec2 c, float r, float wob){
  vec2 p = uv - c;
  float a = atan(p.y, p.x);
  float rr = r * (1. + .12 * wob * sin(a * 3. + G * 5.) + .06 * sin(a * 5. - G * 3.));
  float d = length(p) - rr;
  col += GUM * exp(-max(d, 0.) / (r * .9)) * .55;
  col = mix(col, GUM * (.8 + .5 * smoothstep(r, -r, p.x + p.y)), fill(d));
  col += vec3(1.) * fill(length(p - vec2(-.3, .35) * r) - r * .22) * .8;
  // tracker ring
  float ring = fract(G * 1.2);
  col += GUM * stroke(length(p) - r * (1.6 + 2.2 * ring), max(px * 1.2, .0016)) * (1. - ring) * .9;
  return col;
}

vec3 sceneColor(vec2 uv, inout float expo){
  float u = clamp(t / D, 0., 1.);
  vec3 col = labBg(uv, G);
  vec2 feet = vec2(0., -.33);
  float hg = .54;
  // torso close-up framing
  float H2 = 1.3;
  vec2 f2 = vec2(0., -.53 * H2 + .01);

  if (S == 1 || S == 8){                    // the gum at your lips
    col = holoBody(col, uv, feet, hg, HOLO, 1.);
    col = gut(col, uv, feet, hg, 0., .55);
    vec2 g = feet + tractAt(0.) * hg + vec2(0., .012 * sin(G * 3.));
    col = gumBlob(col, uv, g, .016, 1.);
  } else if (S == 2){                       // the 7-year myth: gum sits in the stomach
    col = holoBody(col, uv, f2, H2, HOLO, 0.);
    col = gut(col, uv, f2, H2, 0., 1.);
    vec2 g = f2 + vec2(.038, .632) * H2;
    col = gumBlob(col, uv, g, .022, .3);
    // dust / cobwebs of years
    float age = ease(u);
    col += vec3(.6, .6, .5) * .12 * age * fbm(uv * 40.) * exp(-length(uv - g) / .05);
  } else if (S == 3){                       // acid can't break the gum base down
    col = holoBody(col, uv, f2, H2, HOLO, 0.);
    col = gut(col, uv, f2, H2, 0., 1.);
    vec2 sc = f2 + vec2(.038, .632) * H2;
    // acid pool and bubbles
    vec2 sq = (uv - sc) / (vec2(.034, .028) * H2);
    float inS = smoothstep(1., .95, length(sq));
    col += ACID * .18 * inS * smoothstep(.2, -.6, sq.y) * (.8 + .2 * sin(uv.x * 200. + G * 4.));
    for (int i = 0; i < 14; i++){
      float fi = float(i);
      vec2 bp = sc + vec2((h11(fi) - .5) * .07, -.03 + fract(G * .4 + h11(fi * 3.)) * .05);
      col += ACID * stroke(length(uv - bp) - .004 - .003 * h11(fi * 7.), .0012) * .9;
    }
    col = gumBlob(col, uv, sc + vec2(0., .004 * sin(G * 2.)), .022, 1.);
  } else if (S == 4){                       // the gut just keeps pushing it along
    col = holoBody(col, uv, f2, H2, HOLO, 0.);
    col = gut(col, uv, f2, H2, 1., 1.);
    float idx = mix(6., 12.5, ease(u));
    col = gumBlob(col, uv, f2 + tractAt(idx) * H2, .022, 1.);
  } else if (S == 5){                       // through about 6 meters of small intestine
    col = holoBody(col, uv, f2, H2, HOLO, 0.);
    col = gut(col, uv, f2, H2, 1., 1.);
    float idx = mix(12.5, 19.6, u);
    col = gumBlob(col, uv, f2 + tractAt(idx) * H2, .021, 1.);
  } else if (S == 6){                       // and out the other end
    col = holoBody(col, uv, f2, H2, HOLO, 0.);
    col = gut(col, uv, f2, H2, 1., 1.);
    float idx = mix(19.6, 25.6, ease(u * 1.15));
    vec2 g = idx < 25. ? f2 + tractAt(idx) * H2 : f2 + (TP[25] - vec2(0., (idx - 25.) * .12)) * H2;
    col = gumBlob(col, uv, g, .021, 1.);
  } else if (S == 7){                       // lots at once: a rare blockage
    col = holoBody(col, uv, f2, H2, mix(HOLO, HRED, .6), 0.);
    col = gut(col, uv, f2, H2, 0., 1.);
    float alarm = .5 + .5 * step(.5, fract(G * 2.));
    for (int i = 0; i < 7; i++){
      float fi = float(i);
      float idx = 7.6 + fi * .23 + .05 * sin(G * 3. + fi);
      vec2 g = f2 + (tractAt(idx) + vec2((h11(fi) - .5) * .012, (h11(fi * 2.) - .5) * .01)) * H2;
      col = gumBlob(col, uv, g, .012 + .003 * h11(fi * 5.), .6);
    }
    vec2 bl = f2 + tractAt(8.6) * H2;
    col += HRED * exp(-length(uv - bl) / .05) * .5 * alarm;
    col += HRED * .06 * alarm * smoothstep(.2, .55, length(uv * vec2(1.5, .9)));
  }
  return col;
}
