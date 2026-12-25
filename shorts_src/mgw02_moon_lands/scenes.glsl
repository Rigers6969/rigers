// Maps Gone Wrong - the sea under the map (the land is drawn by spec.py)
vec3 sceneColor(vec2 uv, inout float expo){
  vec3 c = mix(vec3(.05, .36, .66), vec3(.012, .11, .30), smoothstep(.05, .75, length(uv)));
  float w = fbm3(uv * 7. + vec2(G * .12, G * .05)); c *= .82 + .36 * w;
  float r = abs(sin((uv.y * 60. + 3. * vnoise(uv * vec2(9., 14.) + G * .5)))); c += vec3(.10, .30, .42) * smoothstep(.985, 1., r) * smoothstep(.5, .75, vnoise(uv * 14. + G * .3)) * .6;
  vec2 g = abs(fract(uv * 6. + .5) - .5); c += vec3(.10, .22, .32) * smoothstep(.012, .0, min(g.x, g.y)) * .5;
  return c;
}
