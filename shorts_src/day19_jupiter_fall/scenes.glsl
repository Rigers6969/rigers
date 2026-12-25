// Day 19 - What If You Fell Into Jupiter?  (gas giant bands, storm lightning, liquid metallic hydrogen)

const vec3 JUP1 = vec3(.88, .66, .42);
const vec3 JUP2 = vec3(.58, .28, .15);
const vec3 JUP3 = vec3(.95, .86, .72);
const vec3 METL = vec3(.45, .82, 1.0);
const vec3 HEAT = vec3(1.0, .42, .12);

vec3 jupiterBands(vec2 uv, float scroll, float dark){
  float w = fbm3(vec2(uv.x * 3.5 + scroll * .15, uv.y * 5.5 - scroll * .45));
  float b = sin((uv.y * 12. - scroll * .9 + w * 2.2));
  vec3 c = mix(JUP2, JUP1, smoothstep(-.7, .7, b));
  c = mix(c, JUP3, smoothstep(.45, .95, sin(uv.y * 22. + w * 3.)));
  return c * mix(1.0, .14, dark);
}

vec3 sceneColor(vec2 uv, inout float expo){
  float u = clamp(t / D, 0., 1.);
  vec3 col = vec3(.01, .012, .025);

  if (S == 1 || S == 2){
    // Jupiter disc looming below
    vec2 ctr = vec2(0., S == 1 ? -.28 + .1 * u : -.15 + .18 * u);
    float r = S == 1 ? .46 : .58;
    float d = length(uv - ctr);
    if (d < r){
      vec2 p = (uv - ctr) / r;
      col = jupiterBands(p * 1.4, G * .35, 0.);
      float sh = smoothstep(1.0, .15, length(p + vec2(.28, -.22)));
      col *= (.25 + .9 * sh);
    } else {
      col += JUP1 * exp(-(d - r) / .08) * .25;
    }
    expo = 1.25;
  } else if (S == 3){
    col = jupiterBands(uv * 1.6, G * 1.1, .2);
    col = mix(col, vec3(.65, .82, .95), .35);
    expo = 1.2;
  } else if (S == 4){
    col = jupiterBands(uv * 1.8, G * 1.7, .75);
    float bolt = smoothstep(.018, .0, abs(uv.x - .08 * sin(uv.y * 18. + G * 9.))) * step(.82, fract(G * 1.6));
    col += vec3(.75, .9, 1.) * bolt * 3.5;
    expo = 1.3;
  } else if (S == 5){
    col = jupiterBands(uv * 2.1, G * 2.1, .82);
    float ring = abs(length(uv) - (.28 - .14 * ease(u)));
    col += HEAT * (smoothstep(.008, .0, ring) * 1.3 + exp(-ring / .035) * .45);
    expo = 1.25;
  } else if (S == 6){
    float w = fbm3(uv * 5. + vec2(G * .5, -G * .9));
    col = mix(vec3(.06, .12, .22), METL, smoothstep(.2, .85, w));
    col += vec3(.8, .95, 1.) * pow(max(0., w), 3.) * .9;
    expo = 1.15;
  } else if (S == 7){
    float w = fbm3(uv * 4.5 + vec2(G * .4, -G * .6));
    col = mix(vec3(.25, .04, .02), HEAT, smoothstep(.15, .85, w));
    col += vec3(1., .92, .65) * pow(max(0., w), 2.5) * 1.1;
    expo = 1.1;
  } else {
    col = jupiterBands(uv * 1.5, G * .8, .35);
    col += HEAT * exp(-length(uv) / .35) * .35;
    expo = 1.25;
  }
  col *= mix(1., .32, smoothstep(.16, .28, uv.y));
  return col;
}
