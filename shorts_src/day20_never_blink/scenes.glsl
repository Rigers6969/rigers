// Day 20 - What Happens If You Stop Blinking? (hologram head + animated iris/cornea tear film)

const vec3 HOLO = vec3(.25, .85, 1.);
const vec3 HRED = vec3(1., .24, .18);
const vec3 HGRN = vec3(.3, 1., .55);
const vec3 HORG = vec3(1., .62, .18);

vec3 eyeGlow(vec3 col, vec2 uv, vec2 c, float r, vec3 tint, float dry){
  float d = length(uv - c);
  float iris = smoothstep(r, r * .86, d) * smoothstep(r * .32, r * .44, d);
  float ring = exp(-abs(d - r) / .008);
  float pupil = smoothstep(r * .36, r * .28, d);
  col += tint * (iris * .95 + ring * .85);
  col *= (1. - pupil * .85);
  if (dry > .05){
    float ang = atan(uv.y - c.y, uv.x - c.x);
    float crack = smoothstep(.85, 1., abs(sin(ang * 9. + d * 40.))) * smoothstep(r * 1.1, r * .3, d);
    col += HRED * crack * dry * 1.1;
  }
  return col;
}

vec3 sceneColor(vec2 uv, inout float expo){
  float u = clamp(t / D, 0., 1.);
  vec3 col = labBg(uv, G);
  float H2 = 1.32;
  vec2 f2 = vec2(0., .06 - .74 * H2);
  vec2 eyeL = f2 + vec2(-.042, .885 * H2);
  vec2 eyeR = f2 + vec2(.042, .885 * H2);

  if (S == 1 || S == 2){
    col = holoBody(col, uv, f2, H2, HOLO, 0.);
    float blink = S == 2 ? smoothstep(.85, 1., sin(G * 3.8)) : 0.;
    float s = mix(1., .15, blink);
    col = eyeGlow(col, uv, eyeL, .022 * s, HOLO, 0.);
    col = eyeGlow(col, uv, eyeR, .022 * s, HOLO, 0.);
    expo = 1.15;
  } else if (S == 3 || S == 4){
    float dry = S == 3 ? ease(u) * .45 : .45 + .55 * ease(u);
    vec3 tint = mix(HOLO, HORG, dry);
    col = holoBody(col, uv, f2, H2, tint, 0.);
    col = eyeGlow(col, uv, vec2(0., -.08), .19, mix(HORG, HRED, dry), dry);
    expo = 1.16;
  } else if (S == 5){
    col = holoBody(col, uv, f2, H2, HOLO, 0.);
    col = eyeGlow(col, uv, vec2(0., -.08), .19, HOLO, 0.);
    for (int i = 0; i < 6; i++){
      float ph = fract(G * 1.4 + float(i) / 6.);
      vec2 drop = vec2((float(i) - 2.5) * .055, -.14 - ph * .28);
      col += HOLO * exp(-length(uv - drop) / .016) * (1. - ph) * 1.4;
    }
    expo = 1.18;
  } else if (S == 6){
    col = holoBody(col, uv, f2, H2, mix(HOLO, HGRN, .45), 0.);
    col = eyeGlow(col, uv, vec2(0., -.08), .19, HGRN, 0.);
    for (int i = 0; i < 8; i++){
      float a = G * 1.2 + float(i) * .785;
      vec2 p = vec2(0., -.08) + vec2(cos(a), sin(a)) * (.24 - .05 * sin(G * 3. + float(i)));
      col += HGRN * exp(-length(uv - p) / .014) * 1.2;
    }
    expo = 1.16;
  } else if (S == 7){
    col = holoBody(col, uv, f2, H2, mix(HOLO, HRED, .6), 0.);
    col = eyeGlow(col, uv, vec2(0., -.08), .20, HRED, 1.0);
    expo = 1.14;
  } else {
    col = holoBody(col, uv, f2, H2, HOLO, 0.);
    col = eyeGlow(col, uv, vec2(0., -.08), .19, mix(HOLO, vec3(1., .84, .1), .4 + .4 * sin(G * 5.)), 0.);
    expo = 1.18;
  }
  col *= mix(1., .32, smoothstep(.16, .28, uv.y));
  return col;
}
