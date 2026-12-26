// Day 24 - What Happens If You Never Sleep? (hologram brain fatigue + glymphatic wash)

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
    vec3 tint = S == 2 ? mix(HOLO, HORG, ease(u)) : HOLO;
    col = organ(col, uv, f2, H2, vec2(0., .89), vec2(.064, .054), tint, 1.15);
    expo = 1.15;
  } else if (S == 3 || S == 4){
    float flicker = S == 3 ? step(.15, fract(G * 3.1)) : 1.;
    vec3 tint = S == 4 ? HRED : HORG;
    col = holoBody(col, uv, f2, H2, mix(HOLO, tint, .45) * (.55 + .45 * flicker), 0.);
    col = organ(col, uv, f2, H2, vec2(0., .89), vec2(.066, .056), tint, 1.25 * flicker);
    expo = 1.15;
  } else if (S == 5){
    vec2 wuv = uv + vec2(sin(uv.y * 18. + G * 7.) * .012, 0.);
    col = holoBody(col, wuv, f2, H2, mix(HOLO, HRED, .65), 0.);
    col = organ(col, wuv, f2, H2, vec2(0., .89), vec2(.072, .060), HRED, 1.45);
    expo = 1.14;
  } else if (S == 6){
    // Glymphatic blue-green wave washing brain clean
    col = holoBody(col, uv, f2, H2, mix(HOLO, HGRN, .35), 0.);
    col = organ(col, uv, f2, H2, vec2(0., .89), vec2(.068, .056), HOLO, 1.35);
    float waveY = f2.y + (.95 - .14 * fract(G * .9)) * H2;
    col += HOLO * exp(-abs(uv.y - waveY) / .022) * smoothstep(.18, .0, abs(uv.x)) * 1.4;
    expo = 1.18;
  } else {
    col = holoBody(col, uv, f2, H2, mix(HOLO, HGRN, S == 8 ? .4 : .15), 0.);
    col = organ(col, uv, f2, H2, vec2(0., .89), vec2(.064, .054), S == 8 ? HGRN : HORG, 1.2);
    expo = 1.16;
  }
  col *= mix(1., .32, smoothstep(.16, .28, uv.y));
  return col;
}
