// Day 17 - What Happens If You Hold In a Sneeze?  (hologram airway + pressure wave + heart rhythm)

const vec3 HOLO = vec3(.25, .85, 1.);
const vec3 HRED = vec3(1., .24, .18);
const vec3 HGRN = vec3(.3, 1., .55);
const vec3 HORG = vec3(1., .62, .18);

vec3 pressureRing(vec3 col, vec2 uv, vec2 c, float r, vec3 tint, float w){
  float d = abs(length(uv - c) - r);
  col += tint * (smoothstep(w, 0., d) * 1.1 + exp(-d / (w * 2.5)) * .35);
  return col;
}

vec3 sceneColor(vec2 uv, inout float expo){
  float u = clamp(t / D, 0., 1.);
  vec3 col = labBg(uv, G);
  float H2 = 1.28;
  vec2 f2 = vec2(0., .06 - .74 * H2);

  if (S == 1 || S == 2){
    col = holoBody(col, uv, f2, H2, HOLO, 0.);
    vec2 nose = f2 + vec2(.0, .86 * H2);
    float blast = S == 2 ? ease(u * 1.4) : .25 * sin(G * 4.);
    for (int i = 0; i < 6; i++){
      float ph = fract(G * 1.8 + float(i) / 6.);
      vec2 p = nose + vec2(.03 + ph * .35 * blast, -.02 + sin(float(i) * 2.1) * .06 * ph);
      col += HOLO * exp(-length(uv - p) / (.012 + .018 * ph)) * (1. - ph) * 1.4;
    }
    expo = 1.15;
  } else if (S == 3 || S == 4){
    float pwr = S == 3 ? ease(u) * .5 : .5 + .5 * ease(u * 1.2);
    vec3 tint = mix(HORG, HRED, pwr);
    col = holoBody(col, uv, f2, H2, mix(HOLO, tint, .55 * pwr), 0.);
    vec2 throat = f2 + vec2(0., .80 * H2);
    for (int i = 0; i < 4; i++){
      float r = fract(G * 1.5 + float(i) * .25) * (.18 + .12 * pwr);
      col = pressureRing(col, uv, throat, r, tint, .005);
    }
    col += tint * exp(-length(uv - throat) / .09) * (.7 + .6 * pwr);
    expo = 1.15;
  } else if (S == 5 || S == 6){
    col = holoBody(col, uv, f2, H2, mix(HOLO, HRED, .45), 0.);
    vec2 earL = f2 + vec2(-.075, .88 * H2);
    vec2 earR = f2 + vec2(.075, .88 * H2);
    float pulse = .5 + .5 * sin(G * 11.);
    col = pressureRing(col, uv, earL, .025 + .045 * fract(G * 2.), HRED, .0045);
    col = pressureRing(col, uv, earR, .025 + .045 * fract(G * 2.), HRED, .0045);
    col += HRED * exp(-length(uv - earL) / .045) * (1. + .5 * pulse);
    col += HRED * exp(-length(uv - earR) / .045) * (1. + .5 * pulse);
    expo = 1.15;
  } else if (S == 7){
    col = holoBody(col, uv, f2, H2, HOLO, 0.);
    float beat = pow(max(0., sin(G * 3.8)), 8.);
    col = organ(col, uv, f2, H2, vec2(.028, .7), vec2(.036, .044) * (1. + .16 * beat), HGRN, 1.1 + .6 * beat);
    expo = 1.15;
  } else {
    col = holoBody(col, uv, f2, H2, mix(HOLO, HGRN, .35), 0.);
    vec2 nose = f2 + vec2(.0, .86 * H2);
    col = pressureRing(col, uv, nose, .05 + .22 * u, HGRN, .005);
    expo = 1.18;
  }
  col *= mix(1., .32, smoothstep(.16, .28, uv.y));
  return col;
}
