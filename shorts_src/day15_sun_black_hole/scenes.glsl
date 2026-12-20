// Day 15 - What If the Sun Turned Into a Black Hole?   (no glowing disk: a bare, dark black hole)

const vec3 SUNC = vec3(1., .72, .4);
const vec3 ICE = vec3(.75, .88, 1.);

// Earth, same as the shared earthT but with north at the top
vec3 earthF(vec2 p, vec2 c, float r, float spin, vec3 L, float lightsAmt, float roll, float pitch){
  vec2 d = (p - c) / r; float rr = dot(d, d);
  vec3 col = vec3(0.);
  float edge = sqrt(rr);
  if (rr < 1.){
    vec3 n = vec3(d, sqrt(1. - rr));
    vec3 nr = n;
    nr.xy = rot2(roll) * nr.xy;
    nr.yz = rot2(-pitch) * nr.yz;
    nr.xz = rot2(spin) * nr.xz;
    float lat = asin(clamp(nr.y, -1., 1.)); float lon = atan(nr.x, nr.z);
    vec2 tuv = vec2(lon / TAU + .5, .5 + lat / PI);   // north up (the shared earthT maps it mirrored)
    vec3 day = pow(texture(earthTex, tuv).rgb, vec3(2.2));
    float cl = texture(cloudTex, tuv + vec2(G * .003, 0.)).r;
    float ndl = dot(n, L);
    float dayAmt = smoothstep(-.06, .12, ndl);
    vec3 lit = mix(day, vec3(1.), cl * .75) * max(ndl, 0.) * 1.9;
    vec3 night = pow(texture(lightsTex, tuv).rgb, vec3(2.2)) * vec3(1., .72, .4) * 2.6 * (1. - cl * .7) * (1. - dayAmt) * lightsAmt;
    float fres = pow(1. - n.z, 2.5);
    vec3 atm = vec3(.3, .55, 1.) * fres * (.15 + 1.3 * max(ndl + .25, 0.));
    col = lit + night + atm + vec3(.004, .006, .012);
    col *= smoothstep(1., 1. - 2. * px / r, edge);
  }
  vec2 dn = normalize(d + 1e-5);
  float sideLit = max(dot(vec3(dn, 0.), L) + .35, 0.);
  col += vec3(.3, .58, 1.) * exp(-max(edge - 1., 0.) * r / .012) * sideLit * .9 * step(1., edge);
  return col;
}


// a bare black hole: bent starlight, a black shadow and a thin blue-white photon ring. No accretion disk.
vec3 bareBH(vec2 p, vec2 c, float rs, vec2 sky){
  vec2 d = p - c; float r = length(d);
  float rsh = 2.6 * rs, thE = 3.4 * rs;
  vec3 col = vec3(0.);
  if (r > rsh){
    vec2 src = d - thE * thE * d / (r * r);
    col = space(c + src + sky, .4);
    col *= .25 + .75 * smoothstep(rsh, rsh * 1.7, r);
  }
  col += vec3(.75, .85, 1.) * (exp(-abs(r - rsh) / (px * 1.6)) * 1.2 + exp(-abs(r - rsh) / (rs * .5)) * .18);
  col = mix(col, vec3(0.), smoothstep(rsh + px, rsh - px, r));
  return col;
}

// a sphere lit from direction L with an ice cap growing (freeze 0..1)
vec3 frozenEarth(vec2 p, vec2 c, float r, float spin, vec3 L, float lightAmt, float freeze, float cityAmt){
  vec3 col = earthF(p, c, r, spin, L, cityAmt, .41, .3) * lightAmt;
  vec2 d = (p - c) / r; float rr = dot(d, d);
  if (rr < 1. && freeze > 0.){
    vec3 n = vec3(d, sqrt(1. - rr));
    float lat = abs(asin(n.y * cos(.3) + n.z * sin(.3)));
    float nz = fbm(d * 5. + 3.) * .35;
    float ice = smoothstep(.04, -.04, (1. - lat / 1.57) - freeze * 1.25 + nz);
    float ndl = max(dot(n, normalize(vec3(-.5, .4, .8))), 0.);
    vec3 ic = ICE * (.06 + .32 * ndl) * (.8 + .3 * fbm3(d * 30.));
    col = mix(col, ic, ice * smoothstep(1., .985, sqrt(rr)));
    col += ICE * pow(1. - n.z, 3.) * .25 * freeze;
  }
  return col;
}

// gravity grid: lines pulled toward the centre. soft = radius of the body (the pull stops growing inside it)
vec3 gravityGrid(vec3 col, vec2 uv, vec2 c, float rad, float soft, float depth, vec3 gc){
  vec2 q = uv - c;
  float r = length(q);
  if (r > rad) return col;
  float pull = depth / max(r, soft) * (r < soft ? r / soft : 1.);
  vec2 g = q * (1. + pull * 1.6);
  vec2 f = abs(fract(g * 38.) - .5) / 38.;
  float w = .0016 * (1. + pull);
  float line = max(smoothstep(w + px, w - px, f.x), smoothstep(w + px, w - px, f.y));
  float fade = smoothstep(rad, rad * .7, r);
  col += gc * line * .6 * fade * (.6 + .8 * pull);
  col += gc * stroke(r - rad * .985, .0015) * .5;
  return col;
}

vec3 sceneColor(vec2 uv, inout float expo){
  float u = clamp(t / D, 0., 1.);
  vec3 col = vec3(0.);
  vec2 c = vec2(0., -.02);

  if (S == 1){                              // the Sun, with a black spot starting to grow in its heart
    vec2 v = uv * (1. - .05 * u);
    col = space(v * .9 + vec2(4., 1.), .3) * .6;
    col += sunDisk(v, c, .2, 1.);
    float k = ease(u * 1.2);
    col *= 1. - smoothstep(.03 * k + px, .03 * k - px, length(v - c));
    col += vec3(1., .5, .2) * stroke(length(v - c) - .03 * k, .004) * k;
    expo = .38;
  } else if (S == 2){                       // squeeze it: 1.4 million km -> about 6 km
    float k = ease(u * 1.35);
    float r = .2 * pow(1. - k, 2.2);
    col = space(uv * .9 + vec2(4., 1.), .3) * .6;
    if (r > .002) col += sunDisk(uv, c, r, 1. + 2. * k);
    float bh = smoothstep(.72, .85, u);
    if (bh > 0.) col = mix(col, bareBH(uv, c, .016 * bh + .001, vec2(4., 1.)), bh);
    col += vec3(1., .9, .7) * exp(-length(uv - c) / .03) * exp(-pow((u - .76) / .04, 2.)) * 3.;
    expo = mix(.38, 1., smoothstep(.5, .8, u));
  } else if (S == 3){                       // Earth keeps orbiting - the orbit doesn't change
    col = bareBH(uv, c, .012, vec2(7., 2.));
    float R0 = .2;
    vec2 q = uv - c;
    float ang = atan(q.y, q.x);
    float ring = smoothstep(.0022 + px, .0022 - px, abs(length(q) - R0)) * (.35 + .65 * step(.5, fract(ang / TAU * 90.)));
    col += vec3(.55, .7, 1.) * ring * .7;
    col += SUNC * stroke(length(q) - .2 * .25, .0015) * .35 * step(.5, fract(ang / TAU * 40.));   // where the Sun's edge was (not to scale)
    float th = .25 + u * 1.2;
    vec2 e = c + R0 * vec2(cos(th), sin(th));
    vec3 L = normalize(vec3(c - e, .15));
    col = col * (1. - earthMask(uv, e, .035)) + earthF(uv, e, .035, G * 2., L, 1., .41, .3) * .9;
    expo = 1.1;
  } else if (S == 4){                       // gravity: same mass, same distance -> same pull
    col = space(uv * .9 + vec2(2., 6.), .2) * .5;
    vec2 a = vec2(-.135, .03), b = vec2(.135, .03);
    float rad = .125;
    col = gravityGrid(col, uv, a, rad, .035, .01, vec3(1., .7, .35));
    col = gravityGrid(col, uv, b, rad, .004, .01, vec3(.55, .8, 1.));
    col += sunDisk(uv, a, .03, 1.);
    col = mix(col, vec3(0.), smoothstep(.009, .007, length(uv - b)));
    col += vec3(.75, .85, 1.) * stroke(length(uv - b) - .009, .0012);
    // Earth at the same distance from both
    float th = G * .5;
    for (int i = 0; i < 2; i++){
      vec2 cc = i == 0 ? a : b;
      vec2 e = cc + .1 * vec2(cos(th + 1.), sin(th + 1.));
      col += vec3(.3, .6, 1.) * (smoothstep(.009, .007, length(uv - e)) * 1.2 + exp(-length(uv - e) / .015) * .3);
      col += vec3(.55, .7, 1.) * smoothstep(.0015 + px, .0015 - px, abs(length(uv - cc) - .1)) * .35 * step(.5, fract(atan(uv.y - cc.y, uv.x - cc.x) / TAU * 60.));
    }
    expo = 1.1;
  } else if (S == 5){                       // the last sunlight is still on its way
    col = space(uv * .9 + vec2(5., 3.), .3) * .5;
    vec2 bh = vec2(-.24, .1), ec = vec2(.1, -.04);
    col += bareBH(uv, bh, .01, vec2(5., 3.)) * step(length(uv - bh), .08) ;
    float front = mix(-.2, ec.x - .14, u);
    // light still flowing toward Earth to the right of the front
    float lit = smoothstep(front - .01, front + .01, uv.x);
    float ray = exp(-abs(uv.y - mix(bh.y, ec.y, (uv.x - bh.x) / (ec.x - bh.x))) / .09);
    col += SUNC * .12 * lit * ray * step(uv.x, ec.x);
    col += vec3(1., .85, .6) * exp(-abs(uv.x - front) / .004) * ray * .9;
    vec3 L = vec3(-1., .15, .25);
    col = col * (1. - earthMask(uv, ec, .14)) + earthF(uv, ec, .14, G * .3, normalize(L), 1., .41, .3);
    expo = 1.1;
  } else if (S == 6){                       // then darkness
    float k = ease(t / .5);
    vec2 ec = vec2(.0, -.03);
    col = space(uv * .9 + vec2(5., 3.), .3) * (.5 + .4 * k);
    vec3 lit = earthF(uv, ec, .17, G * .3, normalize(vec3(-1., .15, .25)), 1., .41, .3);
    vec3 dark = earthF(uv, ec, .17, G * .3, vec3(0., 0., -1.), 1., .41, .3);
    col = col * (1. - earthMask(uv, ec, .17)) + mix(lit, dark, k);
    expo = mix(1.1, 1.5, k);
  } else if (S == 7){                       // the big freeze
    vec2 ec = vec2(.0, -.03);
    col = space(uv * .9 + vec2(8., 3.), .3) * .8;
    float fr = ease(u * 1.1);
    vec3 e = frozenEarth(uv, ec, .17, G * .3, vec3(0., 0., -1.), 1., fr, 1. - fr);
    col = col * (1. - earthMask(uv, ec, .17)) + e;
    // frost creeping in from the frame edges
    float fe = smoothstep(.75 - .25 * fr, .95, length(uv * vec2(1.6, 1.)) + .08 * fbm(uv * 12.));
    col = mix(col, ICE * .35 * (.7 + .3 * fbm3(uv * 60.)), fe * fr);
    expo = 1.4;
  } else if (S == 8){                       // the Sun is far too light: it would need about 20x the mass
    col = space(uv * .9 + vec2(3., 9.), .4) * .6;
    vec2 a = vec2(-.17, .02), b = vec2(.08, .0);
    float k = ease(u * 1.6);
    col += sunDisk(uv, a, .03, 1.);
    // a massive blue star
    float rb = .05 + .1 * k;
    float db = length(uv - b);
    vec2 sp = (uv - b) / rb;
    float mu = sqrt(max(0., 1. - dot(sp, sp)));
    vec3 bs = mix(vec3(.25, .4, 1.), vec3(.75, .85, 1.), mu) * (.7 + .5 * fbm(sp * 6. + G * .1)) * .75;
    col = mix(col, bs, smoothstep(rb + px, rb - px, db));
    col += vec3(.3, .5, 1.) * exp(-max(db - rb, 0.) / (rb * .25)) * .45 * step(rb, db);
    expo = 1.;
  } else if (S == 9){                       // which is scarier? split: black hole | frozen Earth
    float split = .0;
    if (uv.x < split){
      col = bareBH(uv, vec2(-.14, .0), .022, vec2(2., 1.));
    } else {
      col = space(uv * .9 + vec2(8., 3.), .3) * .8;
      vec2 ec = vec2(.14, .0);
      col = col * (1. - earthMask(uv, ec, .1)) + frozenEarth(uv, ec, .1, G * .3, vec3(0., 0., -1.), 1., 1., 0.);
    }
    col += vec3(1.) * smoothstep(.0025, .0, abs(uv.x - split)) * .6 * smoothstep(.2, .16, uv.y);
    expo = 1.3;
  }
  return col;
}
