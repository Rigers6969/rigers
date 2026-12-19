
void main(){
  px = 1. / (R.y * Z);
  vec2 fc = gl_FragCoord.xy;
  vec2 uv0 = (fc - .5 * R) / R.y;
  vec2 uv = uv0 / Z + CAM;
  float expo = 1.;
  vec3 col = sceneColor(uv, expo);
  col *= expo;
  col = aces(col);
  col = pow(col, vec3(1. / 2.2));
  col *= 1. - .3 * pow(length(uv0 * vec2(1.35, .95)), 2.2);
  col += (h21(fc + fract(G * 7.13) * 400.) - .5) * .02;
  frag = vec4(col, 1.);
}
