// Day 18 - What Actually Happens During a Brain Freeze?  (thermal head scan + nerve signal)

const vec3 HOLO = vec3(.25, .85, 1.);
const vec3 HICE = vec3(.62, .90, 1.);
const vec3 HRED = vec3(1., .24, .18);
const vec3 HGRN = vec3(.3, 1., .55);
const vec3 HYEL = vec3(1., .84, .2);

vec3 sceneColor(vec2 uv, inout float expo){
  float u = clamp(t / D, 0., 1.);
  vec3 col = labBg(uv, G);
  float H2 = 1.45;
  vec2 f2 = vec2(0., .06 - .84 * H2);
  vec2 palate = f2 + vec2(0., .84 * H2);
  vec2 forehead = f2 + vec2(0., .94 * H2);

  if (S == 1 || S == 2){
    col = holoBody(col, uv, f2, H2, mix(HOLO, HICE, S == 1 ? .5 : .1), 0.);
    vec3 glow = S == 1 ? HICE : HGRN;
    col += glow * exp(-length(uv - forehead) / .09) * (.7 + .3 * sin(G * 6.));
    expo = 1.15;
  } else if (S == 3){
    float k = ease(u * 1.4);
    col = holoBody(col, uv, f2, H2, mix(HOLO, HICE, .6 * k), 0.);
    float r = mix(.085, .022, k);
    col += HICE * exp(-abs(length(uv - palate) - r) / .008) * 1.4;
    col += HICE * exp(-length(uv - palate) / (.06 * (1. - .5 * k))) * 1.1;
    expo = 1.15;
  } else if (S == 4){
    float k = ease(u * 1.3);
    col = holoBody(col, uv, f2, H2, mix(HICE, HRED, k), 0.);
    float r = mix(.025, .14, k);
    col += HRED * exp(-abs(length(uv - palate) - r) / .009) * 1.6;
    col += HRED * exp(-length(uv - palate) / .08) * (1. + .6 * k);
    expo = 1.15;
  } else if (S == 5 || S == 6){
    col = holoBody(col, uv, f2, H2, mix(HOLO, HRED, .45), 0.);
    float sigY = mix(palate.y, forehead.y, fract(G * 2.2));
    vec2 sigP = vec2(palate.x + .018 * sin(sigY * 60.), sigY);
    col += HYEL * exp(-length(uv - sigP) / .022) * 2.0;
    col += HRED * exp(-length(uv - forehead) / .085) * (1. + .6 * sin(G * 14.));
    expo = 1.18;
  } else {
    float k = ease(u);
    col = holoBody(col, uv, f2, H2, mix(HOLO, HGRN, .45 * k), 0.);
    col += HGRN * exp(-length(uv - palate) / .085) * (1.1 + .3 * sin(G * 5.));
    expo = 1.18;
  }
  col *= mix(1., .32, smoothstep(.16, .28, uv.y));
  return col;
}
