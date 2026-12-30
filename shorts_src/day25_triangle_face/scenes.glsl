// Day 25 - Never Pop a Pimple Inside This Triangle (3D hologram face + glowing red Danger Triangle + brain vein)

const vec3 HOLO = vec3(.25, .85, 1.);
const vec3 HRED = vec3(1., .22, .18);
const vec3 HGRN = vec3(.3, 1., .55);
const vec3 HORG = vec3(1., .62, .18);

float sdTri(vec2 p, vec2 a, vec2 b, vec2 c){
  vec2 e0 = b - a, e1 = c - b, e2 = a - c;
  vec2 v0 = p - a, v1 = p - b, v2 = p - c;
  vec2 pq0 = v0 - e0 * clamp(dot(v0, e0) / dot(e0, e0), 0., 1.);
  vec2 pq1 = v1 - e1 * clamp(dot(v1, e1) / dot(e1, e1), 0., 1.);
  vec2 pq2 = v2 - e2 * clamp(dot(v2, e2) / dot(e2, e2), 0., 1.);
  float s = sign(e0.x * e2.y - e0.y * e2.x);
  vec2 d = min(min(vec2(dot(pq0, pq0), s * (v0.x * e0.y - v0.y * e0.x)),
                   vec2(dot(pq1, pq1), s * (v1.x * e1.y - v1.y * e1.x))),
                   vec2(dot(pq2, pq2), s * (v2.x * e2.y - v2.y * e2.x)));
  return -sqrt(d.x) * sign(d.y);
}

vec3 sceneColor(vec2 uv, inout float expo){
  float u = clamp(t / D, 0., 1.);
  vec3 col = labBg(uv, G);
  float H2 = 1.48;
  vec2 f2 = vec2(0., .06 - .79 * H2);
  vec2 topNose = f2 + vec2(0., .905 * H2);
  vec2 mouthL  = f2 + vec2(-.062, .835 * H2);
  vec2 mouthR  = f2 + vec2(.062, .835 * H2);
  float tri = sdTri(uv, topNose, mouthL, mouthR);
  float pulse = .5 + .5 * sin(G * 9.);

  if (S == 1 || S == 2){
    col = holoBody(col, uv, f2, H2, HOLO, 0.);
    col += HRED * (exp(-abs(tri) / .006) * (1.2 + .5 * pulse) + smoothstep(.005, -.005, tri) * .28);
    expo = 1.16;
  } else if (S == 3 || S == 4){
    col = holoBody(col, uv, f2, H2, mix(HOLO, HRED, .35), 0.);
    col += HRED * exp(-abs(tri) / .006) * 1.1;
    // Glowing upward vein path from nose into brain
    vec2 brainC = f2 + vec2(0., .945 * H2);
    float vein = sdCapsule(uv, f2 + vec2(0., .85 * H2), brainC, .006);
    col += HRED * exp(-max(vein, 0.) / .012) * 1.4;
    for (int i = 0; i < 6; i++){
      float ph = fract(G * 1.6 + float(i) / 6.);
      vec2 p = mix(f2 + vec2(0., .84 * H2), brainC, ph);
      col += HORG * exp(-length(uv - p) / .012) * 1.5;
    }
    col = organ(col, uv, f2, H2, vec2(0., .935), vec2(.068, .052), HRED, 1.0 + .6 * pulse);
    expo = 1.16;
  } else if (S == 5 || S == 6){
    col = holoBody(col, uv, f2, H2, mix(HOLO, HRED, .6), 0.);
    vec2 spot = f2 + vec2(0., .865 * H2);
    for (int i = 0; i < 4; i++){
      float r = fract(G * 1.8 + float(i) * .25) * .16;
      col += HRED * exp(-abs(length(uv - spot) - r) / .006) * (1. - r * 5.) * 1.3;
    }
    col = organ(col, uv, f2, H2, vec2(0., .935), vec2(.072, .056), HRED, 1.3 + .6 * pulse);
    expo = 1.15;
  } else {
    col = holoBody(col, uv, f2, H2, mix(HOLO, HGRN, .4), 0.);
    col += HGRN * exp(-abs(tri) / .006) * 1.1;
    expo = 1.18;
  }
  col *= mix(1., .32, smoothstep(.16, .28, uv.y));
  return col;
}
