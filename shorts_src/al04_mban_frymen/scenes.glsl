// Day 21 - What Happens If You Hold Your Breath? (hologram lungs + heart + spleen + brain)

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
    float swell = 1. + .08 * sin(G * 2.5);
    col = organ(col, uv, f2, H2, vec2(-.055, .69), vec2(.045, .075) * swell, HGRN, 1.0);
    col = organ(col, uv, f2, H2, vec2(.055, .69), vec2(.045, .075) * swell, HGRN, 1.0);
    expo = 1.15;
  } else if (S == 3){
    vec3 tint = mix(HOLO, HORG, ease(u));
    col = holoBody(col, uv, f2, H2, tint, 0.);
    col = organ(col, uv, f2, H2, vec2(-.055, .69), vec2(.046, .078), HORG, 1.2);
    col = organ(col, uv, f2, H2, vec2(.055, .69), vec2(.046, .078), HORG, 1.2);
    expo = 1.15;
  } else if (S == 4){
    col = holoBody(col, uv, f2, H2, HOLO, 0.);
    float slowBeat = pow(max(0., sin(G * 2.1)), 10.);
    col = organ(col, uv, f2, H2, vec2(.022, .70), vec2(.038, .046) * (1. + .22 * slowBeat), HOLO, 1.2 + .8 * slowBeat);
    expo = 1.16;
  } else if (S == 5){
    col = holoBody(col, uv, f2, H2, mix(HOLO, HORG, .3), 0.);
    float sq = 1. - .18 * ease(u);
    col = organ(col, uv, f2, H2, vec2(.072, .57), vec2(.032, .042) * sq, HRED, 1.4);
    for (int i = 0; i < 8; i++){
      float ph = fract(G * 1.4 + float(i) / 8.);
      vec2 p = f2 + vec2(.072 * (1. - ph), (.57 + .28 * ph) * H2);
      col += HRED * exp(-length(uv - p) / .012) * 1.3;
    }
    expo = 1.16;
  } else if (S == 6){
    col = holoBody(col, uv, f2, H2, mix(HOLO, HRED, .45), 0.);
    float pulse = .5 + .5 * sin(G * 8.);
    col = organ(col, uv, f2, H2, vec2(0., .89), vec2(.062, .052), HRED, 1.1 + .6 * pulse);
    expo = 1.15;
  } else {
    col = holoBody(col, uv, f2, H2, mix(HOLO, HGRN, .4), 0.);
    float expand = 1. + .16 * ease(u);
    col = organ(col, uv, f2, H2, vec2(-.055, .69), vec2(.045, .075) * expand, HGRN, 1.3);
    col = organ(col, uv, f2, H2, vec2(.055, .69), vec2(.045, .075) * expand, HGRN, 1.3);
    expo = 1.18;
  }
  col *= mix(1., .32, smoothstep(.16, .28, uv.y));
  return col;
}
