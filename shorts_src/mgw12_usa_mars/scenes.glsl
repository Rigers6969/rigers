// Maps Gone Wrong #12 - Mars at the maps' scale: P[0] radius in px at the start, P[1] at the end; centre = screen (540, 860)
vec3 mars(vec2 uv, vec2 o, float r, float spin, vec3 l){
  vec2 p = (uv - o) / r; float d2 = min(dot(p, p), 1.); vec3 n = vec3(p, sqrt(1. - d2)); vec2 q = vec2(atan(n.x, n.z) + spin, asin(clamp(n.y, -1., 1.)));
  float a = fbm(q * 2.3 + 3.), b = fbm(q * 7. + a * 2.), f = fbm(q * 24.);
  vec3 c = mix(vec3(.42, .11, .035), vec3(.80, .30, .11), smoothstep(.3, .7, b)); c = mix(c, vec3(.15, .05, .035), smoothstep(.50, .64, a) * smoothstep(1.1, .5, abs(q.y)) * .85); c *= .78 + .45 * f;
  float cn = abs(q.y - .10 - .22 * (q.x - .35) + .03 * sin(q.x * 9.) + .08 * (b - .5)); c = mix(c, vec3(.18, .07, .05), smoothstep(.030, .006, cn) * smoothstep(.75, .55, abs(q.x - .35 - .0)));   // the giant canyon
  c = mix(c, vec3(.95, .96, 1.), smoothstep(1.22, 1.30, abs(q.y) + .10 * (b - .5)));
  float li = clamp(dot(n, l), 0., 1.); return c * (.08 + 1.15 * li) + vec3(.9, .45, .25) * pow(1. - n.z, 3.) * .12; }
vec3 sceneColor(vec2 uv, inout float expo){
  vec2 c0 = vec2(0., 100. / 1920.); float r = mix(P[0], P[1], ease(t / D)) / 1920.; vec3 l = normalize(vec3(-.35, .35, .87));
  vec3 c = space(uv * .8 + vec2(G * .003, 0.), .7) * 1.5; float d = length(uv - c0) - r;
  c += vec3(1., .50, .28) * (exp(-max(d, 0.) / .05) * .28 + exp(-max(d, 0.) / .012) * .25);
  return mix(c, mars(uv, c0, r, .3 + G * .012, l), moonMask(uv, c0, r));
}
