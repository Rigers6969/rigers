// Day 13 - What If You Chased Midnight Around the World?   (posted on New Year's Eve)

const float DEC = -.4014;            // Sun's declination on 31 December (-23.0 deg)
const vec3 GOLD = vec3(1., .78, .3);

vec3 geo(float lat, float lon){ return vec3(cos(lat) * sin(lon), sin(lat), cos(lat) * cos(lon)); }
float wrapA(float a){ return mod(a + PI, TAU) - PI; }

// ---------------------------------------------------------------- fireworks
// one burst: centre c, age in seconds, radius R, colour, seed
vec3 burst(vec2 uv, vec2 c, float age, float R, vec3 hue, float seed){
  if (age < -.6 || age > 2.6) return vec3(0.);
  vec3 col = vec3(0.);
  if (age < 0.){                                    // the rocket climbing
    float k = 1. + age / .6;
    vec2 rp = c - vec2(0., .22 * (1. - k));
    float dx = abs(uv.x - rp.x); float dy = uv.y - rp.y;
    float tr = exp(-dx / (px * 1.6)) * smoothstep(-.09, 0., dy) * step(dy, 0.);
    col += vec3(1., .8, .5) * (tr * .5 + exp(-length(uv - rp) / (px * 4.)) * 2.);
    return col;
  }
  vec2 d = uv - c;
  d.y += .045 * age * age;                           // gravity pulls the sparks down
  float rad = R * (1. - exp(-age * 3.2));
  float a = atan(d.y, d.x);
  const float N = 34.;
  float k0 = floor(a / (TAU / N) + .5);
  float fade = exp(-age * 1.35);
  for (int j = -1; j <= 1; j++){
    float k = k0 + float(j);
    float ai = k * TAU / N + (h11(k * 1.7 + seed) - .5) * .08;
    vec2 dir = vec2(cos(ai), sin(ai));
    float ri = rad * (.82 + .3 * h11(k * 3.1 + seed * 7.));
    float L = R * .3 * exp(-age * 1.4) + .004;
    float al = dot(d, dir); float ac = dot(d, vec2(-dir.y, dir.x));
    float dd = length(vec2(max(0., max(ri - L - al, al - ri)), ac));
    float taper = sat((al - (ri - L)) / L);
    float tw = age > 1. ? step(.35, h11(floor(G * 24.) + k * 13. + seed)) : 1.;
    vec3 c2 = mix(hue, vec3(1., .95, .85), .35 * taper);
    col += c2 * (exp(-dd / (px * 2.2)) * 1.6 * (.3 + .7 * taper) + exp(-dd / (px * 9.)) * .25) * fade * tw;
  }
  col += mix(hue, vec3(1.), .6) * exp(-length(d) / (R * .35)) * exp(-age * 7.) * 1.5;   // the flash
  col += hue * exp(-length(d) / (R * 1.2)) * .12 * fade;                                  // smoke glow
  return col;
}

vec3 fireworkHue(float s){
  float k = h11(s * 5.3);
  return k < .2 ? vec3(1., .35, .2) : k < .4 ? vec3(1., .8, .25) : k < .6 ? vec3(.35, .75, 1.) : k < .8 ? vec3(.9, .4, 1.) : vec3(.4, 1., .55);
}

// a show of bursts above the horizon: `rate` bursts per second
vec3 show(vec2 uv, float tt, float rate, vec2 area, float y0){
  vec3 col = vec3(0.);
  float per = 1. / rate;
  float n0 = floor(tt / per);
  for (int i = -5; i <= 0; i++){
    float n = n0 + float(i);
    float born = n * per;
    vec2 c = vec2((h11(n * 2.3) - .5) * area.x, y0 + h11(n * 4.7) * area.y);
    col += burst(uv, c, tt - born - .6, .07 + .06 * h11(n * 9.1), fireworkHue(n), n);
  }
  return col;
}

// ---------------------------------------------------------------- beach at midnight
float palm(vec2 p, float lean){             // p: trunk base at origin, unit = tree height
  float d = 1e9;
  vec2 prev = vec2(0.);
  for (int i = 1; i <= 6; i++){
    float s = float(i) / 6.;
    vec2 q = vec2(lean * s * s, s * .82);
    d = min(d, sdCapsule(p, prev, q, .028 - .012 * s));
    prev = q;
  }
  vec2 top = prev;
  for (int i = 0; i < 7; i++){
    float a = -2.8 + float(i) * .93 + .15 * sin(G * 1.3 + float(i));
    vec2 dir = vec2(cos(a), sin(a) * .55 + .35);
    vec2 e = top + dir * .3;
    vec2 m = top + dir * .16 + vec2(0., .05);
    float f = min(sdCapsule(p, top, m, .02), sdCapsule(p, m, e - vec2(0., .07), .012));
    d = min(d, f);
  }
  return d;
}

vec3 beach(vec2 uv, float tt, float rate){
  float hor = -.1;
  vec3 col = mix(vec3(.06, .03, .12), vec3(.005, .008, .03), smoothstep(hor, .5, uv.y));
  col += vec3(.25, .08, .2) * exp(-(uv.y - hor) / .08) * .35;
  col += stars(uv * 1.2 + vec2(2., 1.), 0., 0., .4, .7) * smoothstep(hor, hor + .2, uv.y);
  vec3 fw = show(uv, tt, rate, vec2(.5, .22), .1);
  col += fw;
  if (uv.y < hor){                                   // the sea mirrors the show
    float dz = hor - uv.y;
    vec2 m = vec2(uv.x + .006 * sin(uv.y * 300. + tt * 3.) * (1. + dz * 8.), hor + dz * 1.15 + .02);
    vec3 refl = show(m, tt, rate, vec2(.5, .22), .1);
    col = vec3(.004, .008, .02) + refl * .45 * exp(-dz * 4.);
    col += vec3(.1, .12, .2) * pow(.5 + .5 * sin(uv.y * 900. / (dz + .05) * .05 + tt), 12.) * .05;
  }
  // a dark island with palms and people watching
  float land = -.2 + .03 * sin(uv.x * 7.) + .015 * fbm3(vec2(uv.x * 10., 2.));
  float aa = px * 1.5;
  vec3 sil = vec3(.004, .004, .01);
  col = mix(col, sil, smoothstep(aa, -aa, uv.y - land));
  col = mix(col, sil, smoothstep(aa, -aa, palm((uv - vec2(-.24, land - .01)) / .3, .18) * .3));
  col = mix(col, sil, smoothstep(aa, -aa, palm((uv - vec2(.26, land - .01)) / .25, -.2) * .25));
  for (int i = 0; i < 5; i++){
    float fi = float(i);
    vec2 f = vec2(-.12 + fi * .06 + .01 * h11(fi), land - .005);
    float hgt = .085 + .015 * h11(fi * 3.);
    float d = person((uv - f) / hgt) * hgt;
    col = mix(col, sil, smoothstep(aa, -aa, d));
  }
  return col;
}

// ---------------------------------------------------------------- the globe
// view centred on (lat0, lon0); sun at noon over sunLon; midLon = midnight meridian; gold = show the new-year side
vec3 globe(vec2 p, vec2 c, float r, float lat0, float lon0, float midLon, float gold, float lineAmt){
  vec2 d = (p - c) / r; float rr = dot(d, d);
  vec3 col = vec3(0.);
  float edge = sqrt(rr);
  vec3 sunG = geo(DEC, midLon + PI);
  if (rr < 1.){
    vec3 n = vec3(d, sqrt(1. - rr));
    // undo the view rotation: Rx(lat0) then Ry(-lon0)
    float cy = cos(lat0), sy = sin(lat0);
    vec3 a = vec3(n.x, n.y * cy + n.z * sy, -n.y * sy + n.z * cy);
    float cl = cos(lon0), sl = sin(lon0);
    vec3 g = vec3(a.x * cl + a.z * sl, a.y, -a.x * sl + a.z * cl);
    float lat = asin(clamp(g.y, -1., 1.)); float lon = atan(g.x, g.z);
    vec2 tuv = vec2(lon / TAU + .5, .5 + lat / PI);
    vec3 day = pow(texture(earthTex, tuv).rgb, vec3(2.2));
    float cld = texture(cloudTex, tuv + vec2(G * .003, 0.)).r;
    float ndl = dot(g, sunG);
    float dayAmt = smoothstep(-.06, .12, ndl);
    vec3 lit = mix(day, vec3(1.), cld * .7) * max(ndl, 0.) * 1.9;
    vec3 night = pow(texture(lightsTex, tuv).rgb, vec3(2.2)) * vec3(1., .72, .4) * 3.2 * (1. - cld * .6) * (1. - dayAmt);
    col = lit + night + vec3(.006, .009, .02);
    // the midnight meridian + new-year side (east of it, up to the date line)
    float dl = wrapA(lon - midLon);
    float ang = abs(dl) * cos(lat);
    float on = lineAmt * (.3 + .7 * smoothstep(1., .5, edge));
    col += GOLD * (exp(-ang / .006) * 1.6 + exp(-ang / .05) * .25) * on;
    col += GOLD * .012 * gold * step(0., dl) * (1. - dayAmt);
    // sparkles along the midnight line: celebrations
    vec2 cell = floor(vec2(lon, lat) * 30.);
    vec3 hh = h32(cell + 3.);
    float near = exp(-abs(dl) / .12);
    float flick = step(.82, fract(hh.x + G * (1.5 + hh.y)));
    vec2 fc = (vec2(lon, lat) * 30. - cell - .5);
    col += mix(GOLD, vec3(1., .5, .8), hh.z) * smoothstep(.35, .0, length(fc)) * flick * near * lineAmt * 2. * step(.4, hh.z);
    float fres = pow(1. - n.z, 2.5);
    col += vec3(.3, .55, 1.) * fres * (.12 + 1.2 * max(dot(n, vec3(0., 0., 1.)) * .0 + max(ndl + .25, 0.), 0.)) * .8;
    col *= smoothstep(1., 1. - 2. * px / r, edge);
  }
  col += vec3(.3, .58, 1.) * exp(-max(edge - 1., 0.) * r / .012) * .5 * step(1., edge);
  return col;
}

// screen position of (lat, lon) on that globe (z < 0: hidden)
vec3 onGlobe(float lat, float lon, vec2 c, float r, float lat0, float lon0){
  vec3 g = geo(lat, lon);
  float cl = cos(lon0), sl = sin(lon0);
  vec3 a = vec3(g.x * cl - g.z * sl, g.y, g.x * sl + g.z * cl);
  float cy = cos(lat0), sy = sin(lat0);
  vec3 v = vec3(a.x, a.y * cy - a.z * sy, a.y * sy + a.z * cy);
  return vec3(c + r * v.xy, v.z);
}

vec3 marker(vec3 col, vec2 uv, vec3 m, vec3 mc, float amt){
  if (m.z < .05 || amt <= 0.) return col;
  float d = length(uv - m.xy);
  float ring = fract(G * .9);
  col += mc * stroke(d - (.012 + ring * .05), .0028) * (1. - ring) * 1.5 * amt;
  col = mix(col, vec3(0.), smoothstep(.0145, .011, d) * amt);
  col = mix(col, mc * 1.4, smoothstep(.01 + px, .01 - px, d) * amt);
  col += mc * exp(-d / .03) * .4 * amt;
  return col;
}

// ---------------------------------------------------------------- flat map
vec3 flatMap(vec2 uv, vec2 ctr, float scale, float midLon, float lineAmt){
  float lon = ctr.x + uv.x * scale;
  float lat = ctr.y + uv.y * scale;
  if (abs(lat) > PI * .5) return vec3(0.);
  vec2 tuv = vec2(lon / TAU + .5, .5 + lat / PI);
  vec3 day = pow(texture(earthTex, tuv).rgb, vec3(2.2));
  float cld = texture(cloudTex, tuv + vec2(G * .003, 0.)).r;
  vec3 g = geo(lat, lon);
  float ndl = dot(g, geo(DEC, midLon + PI));
  float dayAmt = smoothstep(-.06, .12, ndl);
  vec3 lit = mix(day, vec3(1.), cld * .5) * (.25 + .9 * max(ndl, 0.)) * 1.5;
  vec3 night = day * .12 + pow(texture(lightsTex, tuv).rgb, vec3(2.2)) * vec3(1., .72, .4) * 3. * (1. - dayAmt);
  vec3 col = mix(night, lit, dayAmt) + vec3(.006, .016, .035) * (1. - dayAmt);
  // lat/lon grid
  float gx = abs(fract(lon / (PI / 12.)) - .5) * (PI / 12.) / scale;
  float gy = abs(fract(lat / (PI / 12.)) - .5) * (PI / 12.) / scale;
  float grid = max(smoothstep(px * 1.2, 0., abs(gx - (PI / 24.) / scale)), smoothstep(px * 1.2, 0., abs(gy - (PI / 24.) / scale)));
  col += vec3(.3, .5, .8) * grid * .08;
  // midnight band
  float dl = wrapA(lon - midLon) / scale;
  col += GOLD * (exp(-abs(dl) / (px * 2.)) * 1.5 + exp(-abs(dl) / .02) * .3) * lineAmt;
  return col;
}

float planeSd(vec2 p){                     // top view, nose along +x, unit ~ plane length
  float d = sdCapsule(p, vec2(-.5, 0.), vec2(.5, 0.), .06);
  vec2 q = vec2(p.x, abs(p.y));
  float wing = max(max(-q.x - .08 + q.y * .55, q.x - .14 + q.y * .25), q.y - .5);
  wing = max(wing, -q.y);
  float tail = max(max(-q.x - .5 + q.y * .3, q.x + .32 + q.y * .25), q.y - .2);
  return min(d, min(wing, tail));
}

vec3 plane(vec3 col, vec2 uv, vec2 c, float size, float ang, float amt){
  vec2 q = rot2(ang) * (uv - c) / size;
  float d = planeSd(q) * size;
  col = mix(col, vec3(0.), smoothstep(px * 4. + size * .06, 0., d) * .7 * amt);
  col = mix(col, vec3(.95, .97, 1.), smoothstep(px, -px, d) * amt);
  return col;
}

vec3 dashedV(vec3 col, vec2 uv, float x, vec3 lc, float amt){
  float on = step(.5, fract(uv.y * 28.));
  col = mix(col, lc, smoothstep(px * 1.8, px * .4, abs(uv.x - x)) * on * amt);
  col += lc * exp(-abs(uv.x - x) / .01) * .12 * amt;
  return col;
}


// stylised Samoan islands at night (not to scale): Savai'i + Upolu (Samoa), Tutuila (American Samoa)
const vec2 APIA = vec2(-.17, .06), PAGO = vec2(.15, -.07);
float island(vec2 p, vec2 c, vec2 rad, float a, float seed){
  vec2 q = rot2(a) * (p - c) / rad;
  float d = length(q) - 1. + .35 * (fbm3(q * 2.2 + seed) - .5);
  return d * min(rad.x, rad.y);
}
vec3 islandsMap(vec2 uv){
  vec3 col = mix(vec3(.004, .02, .05), vec3(.01, .05, .1), smoothstep(-.5, .5, uv.y));
  float w = fbm3(uv * 18. + vec2(G * .05, 0.));
  col += vec3(.05, .12, .2) * pow(w, 3.) * .5;
  float d = min(island(uv, vec2(-.25, .13), vec2(.1, .05), .2, 1.), island(uv, APIA + vec2(-.01, -.005), vec2(.09, .035), .1, 7.));
  d = min(d, island(uv, PAGO + vec2(.015, .01), vec2(.06, .018), -.1, 3.));
  float landm = smoothstep(px, -px, d);
  vec3 land = vec3(.02, .05, .025) + vec3(.03, .07, .03) * fbm3(uv * 40.);
  col = mix(col, land, landm);
  col += vec3(.3, .7, .9) * exp(-abs(d) / .004) * .25;                    // surf
  // town lights
  vec2 cell = floor(uv * 160.);
  vec3 hh = h32(cell);
  float town = exp(-length(uv - APIA) / .03) + exp(-length(uv - PAGO) / .025);
  col += vec3(1., .75, .4) * step(.6, hh.x) * smoothstep(.3, 0., length(fract(uv * 160.) - .5)) * landm * sat(town * 1.5) * 1.5;
  return col;
}

vec3 sceneColor(vec2 uv, inout float expo){
  float u = clamp(t / D, 0., 1.);
  vec3 col = vec3(0.);
  vec2 c = vec2(0., -.03);

  if (S == 1 || S == 10){                  // midnight fireworks on a Pacific beach
    float z = S == 1 ? 1. - .05 * u : .95 + .05 * u;
    col = beach(uv * z, G + 3., S == 1 ? 2.2 : 3.);
    expo = 1.15;
  } else if (S == 2){                      // the midnight line sweeps west for 26 hours
    float mid = PI - u * TAU * 26. / 24. * .55;     // illustration: about half of the sweep in this shot
    float lon0 = mid + .9;
    col = space(uv * .9 + vec2(3., 1.), .3) * .7;
    float r = .2;
    col = col * (1. - earthMask(uv, c, r)) + globe(uv, c, r, .25, lon0, mid, 1., 1.);
    expo = 1.1;
  } else if (S == 3){                      // first: Christmas Island (Kiritimati), Kiribati
    float lat = radians(1.87), lon = radians(-157.4);
    float lon0 = lon + .25 - .15 * u;
    float r = .22;
    col = space(uv * .9 + vec2(6., 2.), .2) * .7;
    float mid = lon + .01;
    col = col * (1. - earthMask(uv, c, r)) + globe(uv, c, r, .15, lon0, mid, 1., 1.);
    col = marker(col, uv, onGlobe(lat, lon, c, r, .15, lon0), GOLD, 1.);
    vec3 m = onGlobe(lat, lon, c, r, .15, lon0);
    col += burst(uv, m.xy + vec2(0., .07), mod(t, 1.4) - .3, .05, vec3(1., .6, .3), floor(t / 1.4)) * .9;
    expo = 1.1;
  } else if (S == 4){                      // last: Baker Island, nobody there
    float lat = radians(.19), lon = radians(-176.48);
    float lon0 = lon - .3 + .15 * u;
    float r = .22;
    col = space(uv * .9 + vec2(1., 7.), .2) * .7;
    float mid = lon + .01;
    col = col * (1. - earthMask(uv, c, r)) + globe(uv, c, r, .15, lon0, mid, 1., 1.);
    col = marker(col, uv, onGlobe(lat, lon, c, r, .15, lon0), vec3(1., .4, .3), 1.);
    expo = 1.1;
  } else if (S == 5 || S == 6 || S == 7){  // the race: a jet flying west vs. midnight (P: plane x0,x1, midnight x0,x1)
    float sc = 2.6;                         // radians across one screen height
    vec2 ctr = vec2(radians(10.), radians(12.));
    float pl = mix(P[0], P[1], u), md = mix(P[2], P[3], u);
    float midLon = ctr.x + md * sc;
    col = flatMap(uv, ctr, sc, midLon, 1.);
    vec2 pp = vec2(pl, .02 * sin(G * 1.3) * 0.);
    float tr = smoothstep(.004, .0, abs(uv.y - pp.y)) * step(pp.x, uv.x) * exp(-(uv.x - pp.x) / .12);
    col += vec3(.9) * tr * .45;
    col = plane(col, uv, pp, .075, PI, 1.);
    expo = 1.1;
  } else if (S == 8){                      // the trick: fly east across the date line
    float sc = 1.1;
    vec2 ctr = vec2(PI, radians(-10.));
    float midLon = radians(171.);           // just after midnight in Samoa
    col = flatMap(uv, ctr, sc, midLon, 1.);
    col += mix(vec3(.09, .06, .01), vec3(.0, .05, .03), step(0., uv.x)) * .9;   // new year (west) | old year (east)
    col = dashedV(col, uv, 0., vec3(1., 1., 1.), 1.);
    float k = ease((t - .3) / 1.4);
    vec2 a = vec2(-.12, -.06), b = vec2(.14, -.06);
    vec2 pp = mix(a, b, k);
    float path = smoothstep(.003, .0, abs(uv.y - a.y)) * step(a.x, uv.x) * step(uv.x, pp.x) * step(.5, fract(uv.x * 60.));
    col += vec3(.4, 1., .55) * path * 1.2;
    col = plane(col, uv, pp, .06, 0., 1.);
    expo = 1.1;
  } else if (S == 9){                      // Samoa -> American Samoa: a short hop back into yesterday
    col = islandsMap(uv);
    vec2 apia = APIA, pago = PAGO;
    col = dashedV(col, uv, -.02, vec3(1.), .85);
    float k = ease((t - .25) / 1.5);
    vec2 pp = mix(apia, pago, k) + vec2(0., .06 * sin(PI * k));
    vec2 dir = normalize(pago - apia + vec2(0., .19 * cos(PI * k)));
    float path = smoothstep(.003, .0, abs(uv.y - (mix(apia.y, pago.y, (uv.x - apia.x) / (pago.x - apia.x)) + .06 * sin(PI * sat((uv.x - apia.x) / (pago.x - apia.x))))))
               * step(apia.x, uv.x) * step(uv.x, pp.x) * step(.5, fract(uv.x * 70.));
    col += vec3(.4, 1., .55) * path;
    col = marker(col, uv, vec3(apia, 1.), GOLD, 1.);
    col = marker(col, uv, vec3(pago, 1.), vec3(.4, 1., .55), 1.);
    col = plane(col, uv, pp, .055, -atan(dir.y, dir.x), step(.01, k) * step(k, .99));
    expo = 1.15;
  }
  return col;
}
