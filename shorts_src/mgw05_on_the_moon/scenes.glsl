// Maps Gone Wrong #5 - the Moon at the maps' scale: P[0] radius in px at the start, P[1] at the end; centre = screen (540, 860)
vec3 sceneColor(vec2 uv, inout float expo){
  vec2 c0 = vec2(0., 100. / 1920.); float r = mix(P[0], P[1], ease(t / D)) / 1920.; vec3 l = normalize(vec3(-.35, .35, .87));
  vec3 c = space(uv * .8 + vec2(G * .003, 0.), .7) * 1.5; float d = length(uv - c0) - r;
  c += vec3(.55, .65, .95) * (exp(-max(d, 0.) / .05) * .28 + exp(-max(d, 0.) / .012) * .25);
  return mix(c, moon(uv, c0, r, .3 + G * .012, l) * 1.55, moonMask(uv, c0, r));
}
