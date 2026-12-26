// Day 22 - What Happens If You Drink Ocean Water? (hologram kidneys + shrinking cell osmosis)

const vec3 HOLO = vec3(.25, .85, 1.);
const vec3 HRED = vec3(1., .24, .18);
const vec3 HGRN = vec3(.3, 1., .55);
const vec3 HORG = vec3(1., .62, .18);

vec3 sceneColor(vec2 uv, inout float expo){
  float u = clamp(t / D, 0., 1.);
  vec3 col = labBg(uv, G);
  float H2 = 1.28;
  vec2 f2 = vec2(0., .06 - .74 * H2);

  if (S == 1 || S == 2){
    col = holoBody(col, uv, f2, H2, HOLO, 0.);
    for (int i = 0; i < 10; i++){
      float ph = fract(G * 1.1 + float(i) / 10.);
      vec2 p = vec2(sin(float(i) * 3.7) * .28, .25 - ph * .65);
      col += mix(HOLO, HORG, S == 2 ? .7 : .1) * exp(-length(uv - p) / .013) * 1.2;
    }
    expo = 1.15;
  } else if (S == 3 || S == 4){
    // Close-up glowing cell shrinking as water exits
    float shrink = S == 3 ? 1. - .15 * ease(u) : .85 - .32 * ease(u);
    vec2 c = vec2(0., -.08);
    float r = .21 * shrink;
    float d = length(uv - c);
    vec3 tint = mix(HOLO, HRED, S == 4 ? ease(u) : .35);
    col += tint * (smoothstep(r, r * .85, d) * .45 + exp(-abs(d - r) / .012) * 1.1);
    for (int i = 0; i < 8; i++){
      float a = float(i) * .785 + G * .4;
      float ph = fract(G * 1.3 + float(i) * .125);
      vec2 p = c + vec2(cos(a), sin(a)) * (r + ph * .22);
      col += HOLO * exp(-length(uv - p) / .014) * (1. - ph) * 1.5;
    }
    expo = 1.16;
  } else if (S == 5 || S == 6){
    col = holoBody(col, uv, f2, H2, mix(HOLO, HORG, .45), 0.);
    float pulse = .5 + .5 * sin(G * 9.);
    col = organ(col, uv, f2, H2, vec2(-.052, .53), vec2(.028, .042), HRED, 1.1 + .6 * pulse);
    col = organ(col, uv, f2, H2, vec2(.052, .53), vec2(.028, .042), HRED, 1.1 + .6 * pulse);
    expo = 1.15;
  } else if (S == 7){
    col = holoBody(col, uv, f2, H2, mix(HOLO, HRED, .65), 0.);
    expo = 1.14;
  } else {
    col = holoBody(col, uv, f2, H2, mix(HOLO, HGRN, .45), 0.);
    vec2 c = vec2(0., -.08);
    float d = abs(length(uv - c) - (.08 + .18 * fract(G * .8)));
    col += HGRN * exp(-d / .012) * 1.1;
    expo = 1.18;
  }
  col *= mix(1., .32, smoothstep(.16, .28, uv.y));
  return col;
}
