// Maps Gone Wrong #20 - sea that turns into land (the countries are drawn by spec.py)
vec3 sceneColor(vec2 uv, inout float expo){
  vec3 c = mix(vec3(.05, .36, .66), vec3(.012, .11, .30), smoothstep(.05, .75, length(uv))); c *= .82 + .36 * fbm3(uv * 7. + vec2(G * .12, G * .05));
  vec2 p = uv * (4. + .3 * float(S)) + float(S) * 7.; float h = fbm(p * 1.6), hx = fbm((p + vec2(.03, -.03)) * 1.6); vec3 l = mix(vec3(.16, .36, .10), vec3(.62, .52, .24), smoothstep(.35, .62, h)); l = mix(l, vec3(.46, .32, .20), smoothstep(.58, .74, h)); l *= .95 + 5. * (h - hx); l *= .85 + .3 * vnoise(uv * 90.);
  float k = S == 1 ? smoothstep(.0, .5, t - P[0]) : 1.; expo *= mix(1., .80, k); return mix(c, max(l, 0.), k); }
