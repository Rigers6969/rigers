// Day 23 - What Happens If You Never Stop Hiccuping? (hologram diaphragm spasm + vocal cord snap)

const vec3 HOLO = vec3(.25, .85, 1.);
const vec3 HRED = vec3(1., .24, .18);
const vec3 HGRN = vec3(.3, 1., .55);
const vec3 HORG = vec3(1., .62, .18);

vec3 sceneColor(vec2 uv, inout float expo){
  float u = clamp(t / D, 0., 1.);
  vec3 col = labBg(uv, G);
  float H2 = 1.28;
  vec2 f2 = vec2(0., .06 - .74 * H2);
  float hic = pow(max(0., sin(G * 5.2)), 14.);

  if (S == 1 || S == 2){
    col = holoBody(col, uv, f2, H2, HOLO, 0.);
    // Diaphragm dome pulsing below lungs
    vec2 dia = f2 + vec2(0., (.61 - .018 * hic) * H2);
    float d = abs(length((uv - dia) * vec2(.65, 1.8)) - .075);
    col += mix(HOLO, HORG, hic) * exp(-d / .01) * (1. + 1.1 * hic);
    expo = 1.15;
  } else if (S == 3 || S == 4){
    col = holoBody(col, uv, f2, H2, mix(HOLO, HORG, .35), 0.);
    vec2 throat = f2 + vec2(0., .79 * H2);
    float snap = pow(max(0., sin(G * 6.5)), 12.);
    col += mix(HORG, HRED, snap) * exp(-length(uv - throat) / (.03 + .05 * snap)) * (1.1 + 1.2 * snap);
    float ring = abs(length(uv - throat) - (.03 + .14 * fract(G * 2.2)));
    col += HORG * exp(-ring / .008) * .9;
    expo = 1.16;
  } else if (S == 5){
    col = holoBody(col, uv, f2, H2, mix(HOLO, HGRN, .35), 0.);
    col = organ(col, uv, f2, H2, vec2(0., .61), vec2(.075, .022), HGRN, 1.0);
    expo = 1.15;
  } else if (S == 6 || S == 7){
    float intensity = S == 7 ? .75 : .4;
    col = holoBody(col, uv, f2, H2, mix(HOLO, HRED, intensity), 0.);
    vec2 dia = f2 + vec2(0., (.61 - .022 * hic) * H2);
    col += HRED * exp(-length(uv - dia) / .08) * (1. + .9 * hic);
    float r = fract(G * 2.5) * .26;
    col += HRED * exp(-abs(length(uv - dia) - r) / .008) * (1. - r * 3.2);
    expo = 1.16;
  } else {
    col = holoBody(col, uv, f2, H2, mix(HOLO, HGRN, .45), 0.);
    vec2 dia = f2 + vec2(0., .61 * H2);
    col += HGRN * exp(-length(uv - dia) / .08) * .9;
    expo = 1.18;
  }
  col *= mix(1., .32, smoothstep(.16, .28, uv.y));
  return col;
}
