#version 330
// What If Lab - "What if every star disappeared for 5 seconds?" scene shader.
uniform vec2 R;        // resolution
uniform float t;       // scene-local time (s)
uniform float D;       // scene duration (s)
uniform float G;       // global time (s)
uniform int S;         // scene number (1..12)
uniform float P[8];    // per-scene event times / params
uniform sampler2D earthTex;
uniform sampler2D lightsTex;
uniform sampler2D cloudTex;
out vec4 frag;

#define PI 3.14159265359
#define TAU 6.28318530718

float px;

float h21(vec2 p){ vec3 p3 = fract(vec3(p.xyx) * .1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }
vec3 h32(vec2 p){ vec3 p3 = fract(vec3(p.xyx) * vec3(.1031, .1030, .0973)); p3 += dot(p3, p3.yxz + 33.33); return fract((p3.xxy + p3.yzz) * p3.zyx); }
float h11(float p){ p = fract(p * .1031); p *= p + 33.33; p *= p + p; return fract(p); }

float vnoise(vec2 p){
  vec2 i = floor(p), f = fract(p); vec2 u = f * f * (3. - 2. * f);
  return mix(mix(h21(i), h21(i + vec2(1, 0)), u.x), mix(h21(i + vec2(0, 1)), h21(i + vec2(1, 1)), u.x), u.y);
}
const mat2 M2 = mat2(1.6, 1.2, -1.2, 1.6);
float fbm(vec2 p){ float a = .5, s = 0.; for (int i = 0; i < 6; i++){ s += a * vnoise(p); p = M2 * p; a *= .5; } return s; }
float fbm3(vec2 p){ float a = .5, s = 0.; for (int i = 0; i < 3; i++){ s += a * vnoise(p); p = M2 * p; a *= .5; } return s; }

mat2 rot2(float a){ float c = cos(a), s = sin(a); return mat2(c, s, -s, c); }
float ease(float x){ x = clamp(x, 0., 1.); return x * x * (3. - 2. * x); }
float easeOut(float x){ x = clamp(x, 0., 1.); return 1. - pow(1. - x, 3.); }

vec3 starColor(float k){
  vec3 a = vec3(.62, .72, 1.), b = vec3(1., .97, .92), c = vec3(1., .82, .58), d = vec3(1., .62, .42);
  return k < .33 ? mix(a, b, k / .33) : k < .75 ? mix(b, c, (k - .33) / .42) : mix(c, d, (k - .75) / .25);
}

// Star field. kill: fraction of stars gone. duty: share of stars "blinked off" at any moment.
vec3 stars(vec2 p, float kill, float duty, float density, float bright){
  vec3 col = vec3(0.);
  for (int L = 0; L < 4; L++){
    float sc = L == 0 ? 7. : L == 1 ? 18. : L == 2 ? 40. : 85.;
    vec2 q = p * sc + float(L) * 37.17;
    vec2 c0 = floor(q);
    int RR = L == 0 ? 1 : 0;
    for (int j = -RR; j <= RR; j++) for (int i = -RR; i <= RR; i++){
      vec2 cc = c0 + vec2(i, j);
      vec3 r = h32(cc + float(L) * 11.3);
      vec3 r2 = h32(cc * 1.731 + float(L) * 5.1 + 3.7);
      if (L == 3 && r2.x > density) continue;
      if (r2.y < kill) continue;
      if (duty > 0.) {
        float ph = fract(G * (.35 + .5 * r.z) + r2.y * 17.3 + r.x * 5.);
        if (ph < duty) continue;
      }
      vec2 sp = cc + .15 + .7 * r.xy;
      vec2 dd = (q - sp) / sc;
      float dist = length(dd);
      float b, sig;
      if (L == 0){ b = .8 + 3.2 * pow(r.z, 3.); sig = 1.5; }
      else if (L == 1){ b = .35 + 1.1 * pow(r.z, 3.); sig = 1.15; }
      else if (L == 2){ b = .16 + .5 * pow(r.z, 3.); sig = .95; }
      else { b = .07 + .22 * r.z; sig = .8; }
      b *= (.8 + .2 * sin(G * (2. + 6. * r2.z) + r.x * 50.)) * bright;
      float s = sig * px;
      vec3 c3 = starColor(r2.z);
      col += c3 * b * exp(-dist * dist / (2. * s * s));
      if (L <= 1) col += c3 * b * exp(-dist / (px * (L == 0 ? 7. : 4.))) * .11;
      if (L == 0 && r.z > .8){
        float s1 = exp(-abs(dd.x) / (px * .8)) * exp(-abs(dd.y) / (px * 30.));
        float s2 = exp(-abs(dd.y) / (px * .8)) * exp(-abs(dd.x) / (px * 30.));
        col += c3 * b * (s1 + s2) * .3;
      }
    }
  }
  return col;
}

vec3 milky(vec2 p, float amt){
  if (amt <= 0.) return vec3(0.);
  vec2 dir = normalize(vec2(.5, 1.));
  float across = dot(p, vec2(-dir.y, dir.x)) - .05;
  float along = dot(p, dir);
  float w = .15 + .05 * fbm3(vec2(along * 2., 3.));
  float band = exp(-pow(across / w, 2.));
  if (band < .002) return vec3(0.);
  float n = fbm(p * 3.2 + vec2(0, 1.7));
  float n2 = fbm3(p * 9. + 11.);
  float dust = smoothstep(.42, .72, fbm(p * 4.5 + 23.)) * exp(-pow(across / (w * .5), 2.));
  vec3 core = vec3(1., .76, .52), outer = vec3(.42, .5, .95);
  vec3 c = mix(outer, core, exp(-pow(across / (w * .55), 2.)));
  float glow = band * (.3 + .7 * n) * (.6 + .5 * n2) * (1. - .85 * dust);
  vec3 col = c * glow * .42;
  col += vec3(.6, .22, .65) * .07 * smoothstep(.55, .9, fbm3(p * 2. + 5.)) * band;
  col += vec3(.2, .5, .7) * .05 * smoothstep(.6, .9, fbm3(p * 2.6 + 9.)) * band;
  return col * amt;
}

vec3 nebula(vec2 p){
  float a = smoothstep(.45, .95, fbm(p * 1.4 + 2.));
  float b = smoothstep(.5, .95, fbm(p * 2.1 + 17.));
  return vec3(.22, .06, .32) * a * .35 + vec3(.03, .14, .28) * b * .3;
}

float sdCapsule(vec2 p, vec2 a, vec2 b, float r){ vec2 pa = p - a, ba = b - a; float h = clamp(dot(pa, ba) / dot(ba, ba), 0., 1.); return length(pa - ba * h) - r; }

float person(vec2 p){ // p: feet at origin, unit = person height
  float d = sdCapsule(p, vec2(-.045, .0), vec2(-.03, .46), .042);
  d = min(d, sdCapsule(p, vec2(.05, .0), vec2(.03, .46), .042));
  d = min(d, sdCapsule(p, vec2(0., .5), vec2(-.005, .76), .085));
  d = min(d, sdCapsule(p, vec2(-.07, .74), vec2(-.11, .47), .034));
  d = min(d, sdCapsule(p, vec2(.07, .74), vec2(.105, .48), .034));
  d = min(d, sdCapsule(p, vec2(-.004, .8), vec2(-.015, .86), .035));
  d = min(d, length(p - vec2(-.03, .91)) - .068);
  return d;
}

float landH(float x, float hor){ // near hills
  return hor + .022 * sin(x * 4. + 1.) + .045 * fbm3(vec2(x * 5. + 3., 1.));
}

// Mountains, hills, pine trees and (optionally) a person, composited over a sky colour.
vec3 landscape(vec3 col, vec2 uv, float hor, bool withPerson, bool trees){
  float y = uv.y + .5;
  float x = uv.x;
  float yfar = hor + .07 + .11 * fbm3(vec2(x * 2.6 + 10., 0.));
  col += vec3(.05, .07, .11) * exp(-max(y - yfar, 0.) / .09) * .9;
  col += vec3(.09, .045, .015) * exp(-max(y - yfar, 0.) / .025) * .8;
  float aa = px * 1.5;
  col = mix(col, vec3(.012, .016, .03) + vec3(.02, .025, .04) * smoothstep(yfar - .1, yfar, y), smoothstep(aa, -aa, y - yfar));
  float bump = withPerson ? .055 * exp(-pow((x - .07) / .1, 2.)) : 0.;
  float yn = landH(x, hor) + bump;
  if (trees){
    float cw = .03; float ci = floor(x / cw); float cx = (ci + .5) * cw;
    if (h11(ci * 3.7 + 1.) > .45 && (!withPerson || abs(cx - .07) > .09)){
      float base = landH(cx, hor) + (withPerson ? .055 * exp(-pow((cx - .07) / .1, 2.)) : 0.);
      float hgt = .03 + .05 * h11(ci * 9.1);
      float rel = (y - base) / hgt;
      float halfw = .011 * (1. - rel) * (.8 + .4 * abs(sin(rel * 26.)));
      if (rel > -.2 && rel < 1. && abs(x - cx) < halfw) yn = max(yn, y + px);
    }
  }
  col = mix(col, vec3(.003, .004, .008), smoothstep(aa, -aa, y - yn));
  if (withPerson){
    float feet = landH(.07, hor) + .055 - .004;
    float hgt = .14;
    float d = person((uv - vec2(.07, feet - .5)) / hgt) * hgt;
    col = mix(col, vec3(.002, .002, .005), smoothstep(aa, -aa, d));
  }
  return col;
}

// Night sky over a landscape. uv: centered height units. cam: sky offset. hor: horizon height above bottom.
vec3 nightScene(vec2 uv, vec2 cam, float zoom, float kill, float duty, float mw, float hor, bool withPerson, bool trees){
  vec2 p = uv * zoom + cam;
  float y = uv.y + .5;
  vec3 col = mix(vec3(.012, .018, .04), vec3(.002, .003, .009), smoothstep(.1, .9, y));
  col += milky(p, mw);
  col += stars(p, kill, duty, .3 + .7 * exp(-pow(dot(p, normalize(vec2(-1., .5))) / .2, 2.)), 1.);
  return landscape(col, uv, hor, withPerson, trees);
}

vec3 sunDisk(vec2 p, vec2 c, float r, float on){
  vec2 d = p - c; float dist = length(d);
  vec3 col = vec3(0.);
  vec2 sp = d / r;
  float mu = sqrt(max(0., 1. - dot(sp, sp)));
  float limb = .3 + .7 * pow(mu, .55);
  float g = fbm(sp * 16. + vec2(G * .04, 0.));
  float g2 = vnoise(sp * 70. + G * .25);
  vec3 base = mix(vec3(1., .3, .04), vec3(1., .78, .42), limb);
  float cells = smoothstep(.35, .75, vnoise(sp * 38. + G * .08));
  vec3 disk = base * limb * (.62 + .55 * g + .18 * g2 + .12 * cells) * 1.55;
  float inside = smoothstep(r + px, r - px, dist);
  col += disk * inside;
  float a = atan(d.y, d.x);
  float out_ = max(dist - r, 0.);
  float rays = .55 + .45 * fbm3(vec2(a * 4., G * .15));
  // prominences
  float prom = smoothstep(.62, .82, fbm(vec2(a * 9., out_ / r * 6. - G * .1))) * exp(-out_ / (r * .07));
  col += vec3(1., .25, .08) * prom * 2.5 * (1. - inside);
  col += vec3(1., .5, .18) * exp(-out_ / (r * .16)) * rays * .9 * (1. - inside);
  col += vec3(1., .62, .35) * exp(-out_ / (r * 1.2)) * .2;
  return col * on;
}

vec3 earth(vec2 p, vec2 c, float r, float spin, vec3 L, float lightsAmt, float tilt){
  vec2 d = (p - c) / r; float rr = dot(d, d);
  vec3 col = vec3(0.);
  float edge = sqrt(rr);
  if (rr < 1.){
    vec3 n = vec3(d, sqrt(1. - rr));
    vec3 nr = n;
    nr.yz = rot2(tilt) * nr.yz;
    nr.xz = rot2(spin) * nr.xz;
    float lat = asin(clamp(nr.y, -1., 1.)); float lon = atan(nr.x, nr.z);
    vec2 tuv = vec2(lon / TAU + .5, .5 + lat / PI);
    vec3 day = pow(texture(earthTex, tuv).rgb, vec3(2.2));
    float cl = texture(cloudTex, tuv + vec2(G * .003, 0.)).r;
    float ndl = dot(n, L);
    float dayAmt = smoothstep(-.08, .2, ndl);
    vec3 lit = mix(day, vec3(1.), cl * .8) * max(ndl, 0.) * 1.9;
    vec3 night = pow(texture(lightsTex, tuv).rgb, vec3(2.2)) * vec3(1., .72, .4) * 2.6 * (1. - cl * .7) * (1. - dayAmt) * lightsAmt;
    float fres = pow(1. - n.z, 2.5);
    vec3 atm = vec3(.3, .55, 1.) * fres * (.15 + 1.3 * max(ndl + .25, 0.));
    col = lit + night + atm;
    col *= smoothstep(1., 1. - 2. * px / r, edge);
  }
  // atmosphere halo outside the disk
  vec2 dn = normalize(d + 1e-5);
  float sideLit = max(dot(vec3(dn, 0.), L) + .35, 0.);
  col += vec3(.3, .58, 1.) * exp(-max(edge - 1., 0.) * r / .012) * sideLit * .9 * step(1., edge);
  return col;
}

float earthMask(vec2 p, vec2 c, float r){ return smoothstep(r + px, r - px, length(p - c)); }

vec3 pulse(vec2 uv, vec2 a, vec2 b, float s, vec3 tint){ // glowing light pulse from a to b at progress s
  vec3 col = vec3(0.);
  vec2 ab = b - a; float len = length(ab); vec2 dir = ab / len;
  vec2 rel = uv - a; float along = dot(rel, dir); float across = dot(rel, vec2(-dir.y, dir.x));
  // faint path
  float path = exp(-pow(across / (px * 1.2), 2.)) * step(0., along) * step(along, len);
  float dots = .5 + .5 * step(.5, fract(along / .012));
  col += tint * path * .05 * dots;
  float head = s * len;
  float dh = along - head;
  float trail = exp(-pow(across / (px * 2.5), 2.)) * smoothstep(-.35, 0., dh) * step(dh, 0.) * step(0., along);
  col += tint * trail * 1.4;
  float g = length(vec2(dh, across));
  col += tint * (exp(-g / (px * 6.)) * 3. + exp(-g / (px * 40.)) * .5);
  return col;
}

vec3 brightStar(vec2 uv, vec2 c, float b, vec3 tint, float size){
  vec2 d = uv - c; float dist = length(d);
  vec3 col = tint * b * (exp(-dist * dist / (2. * pow(px * 3. * size, 2.))) * 2. + exp(-dist / (px * 14. * size)) * .6 + exp(-dist / (px * 70. * size)) * .12);
  float s1 = exp(-abs(d.x) / (px * 1.2 * size)) * exp(-abs(d.y) / (px * 90. * size));
  float s2 = exp(-abs(d.y) / (px * 1.2 * size)) * exp(-abs(d.x) / (px * 90. * size));
  col += tint * b * (s1 + s2) * .55;
  return col;
}

vec3 trails(vec2 uv, vec2 c, float arc){
  vec2 d = uv - c; float r = length(d); float a = atan(d.y, d.x);
  vec3 col = vec3(0.);
  float w = .0032;
  float k = floor(r / w);
  for (int dk = -1; dk <= 1; dk++){
    float kk = k + float(dk);
    for (int m = 0; m < 2; m++){
      vec3 h = h32(vec2(kk, 7.7 + float(m) * 13.1));
      if (h.x > .62) continue;
      float rr = (kk + .5 + (h.y - .5) * .7) * w;
      float a0 = h.z * TAU;
      float da = mod(a - a0, TAU);
      float on = smoothstep(0., .015, da) * (1. - smoothstep(arc - .01, arc, da));
      vec3 h2 = h32(vec2(kk, 3.3 + float(m) * 5.7));
      float bright = (.3 + .7 * da / arc) * (.12 + 1.6 * pow(h2.x, 3.));
      float prof = exp(-pow((r - rr) / (px * 1.05), 2.));
      col += starColor(h2.y) * on * bright * prof;
    }
  }
  return col;
}

vec3 city(vec2 uv, float dark, float shakeT){
  float asp = R.x / R.y;
  vec2 q = uv + vec2(asp * .5, .5);         // 0..asp, 0..1
  if (shakeT > 0. && shakeT < .6){ float a = (1. - shakeT / .6) * .006; q += a * vec2(sin(shakeT * 90.), cos(shakeT * 77.)); }
  float y = q.y;
  vec3 dayTop = vec3(.03, .16, .55), dayHor = vec3(.45, .66, .92);
  vec3 sky = mix(dayHor, dayTop, smoothstep(.25, 1., y));
  vec2 sunP = vec2(asp * .68, .86);
  float sd = length(q - sunP);
  sky += vec3(1., .95, .8) * (smoothstep(.03, .026, sd) * 6. + exp(-sd / .05) * 1.2 + exp(-sd / .25) * .35);
  vec3 night = vec3(.003, .004, .009) + vec3(.05, .03, .018) * exp(-y / .25) + stars(uv * 1.1 + vec2(3., 1.), 0., 0., .4, .35);
  vec3 col = mix(sky, night, dark);
  float aa = px * 1.2;
  for (int layer = 0; layer < 2; layer++){
    float fl = float(layer);
    float bw = layer == 0 ? .055 : .085;
    float xs = q.x / bw + fl * 17.3;
    float bi = floor(xs); float bx = fract(xs);
    float hb = (layer == 0 ? .42 : .26) + (layer == 0 ? .22 : .2) * h11(bi * 3.1 + fl * 9.);
    if (h11(bi * 7.7 + fl) > .82) hb += .12;
    float gapL = .06, gapR = .94;
    bool inB = y < hb && bx > gapL && bx < gapR;
    float edgeA = smoothstep(hb + aa, hb - aa, y) * smoothstep(gapL - .02, gapL + .02, bx) * smoothstep(gapR + .02, gapR - .02, bx);
    if (edgeA > 0.){
      vec3 bDay = layer == 0 ? vec3(.24, .31, .43) : vec3(.035, .045, .07);
      bDay *= (bx < .5 ? 1.15 : .75) * (.75 + .25 * smoothstep(0., hb, y));
      // windows
      float cols = 5., rows = 46.;
      vec2 wc = vec2(floor((bx - gapL) / (gapR - gapL) * cols), floor(y * rows));
      vec2 wf = vec2(fract((bx - gapL) / (gapR - gapL) * cols), fract(y * rows));
      float win = step(.22, wf.x) * step(wf.x, .78) * step(.25, wf.y) * step(wf.y, .75) * step(y, hb - .01);
      float lit = step(h21(wc + bi * 13.7 + fl * 3.1), .3);
      vec3 wDay = mix(bDay, dayHor * (layer == 0 ? .9 : .45), layer == 0 ? .45 : .3);
      vec3 bc = mix(bDay, wDay, win);
      vec3 bNight = (layer == 0 ? vec3(.012, .014, .024) : vec3(.005, .006, .01)) + vec3(.03, .02, .012) * exp(-y / .12)
                    + win * lit * vec3(1., .74, .4) * (layer == 0 ? .45 : 1.);
      col = mix(col, mix(bc, bNight, dark), edgeA);
    }
  }
  return col;
}

vec3 aces(vec3 x){ return clamp((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0., 1.); }

void main(){
  px = 1. / R.y;
  vec2 fc = gl_FragCoord.xy;
  vec2 uv = (fc - .5 * R) / R.y;
  float u = clamp(t / D, 0., 1.);
  vec3 col = vec3(0.);
  float expo = 1.;

  if (S == 1){            // hook: stars over mountains, then they all vanish
    float k = ease((t - P[0]) / P[1]);
    col = nightScene(uv, vec2(.02, .1 + .05 * u), 1. - .03 * u, k, 0., 1. - k, .2 - .05 * u, false, true);
  } else if (S == 12){    // loop back to the hook's first frame
    col = nightScene(uv, vec2(.02, .04 + .06 * u), 1.03 - .03 * u, 0., 0., 1., .26 - .06 * u, false, true);
  } else if (S == 2){     // you look up: every star is still there
    float z = 1. - .08 * ease(u);
    vec2 v = uv * z + vec2(.0, .02);
    col = nightScene(v, vec2(-.1, .2), 1., 0., 0., 1., .14, true, true);
    float mt = (t - P[0]) / .55;   // shooting star
    if (mt > 0. && mt < 1.){
      vec2 a = vec2(-.2, .38), b = vec2(.12, .24);
      vec2 hd = mix(a, b, mt); vec2 dir = normalize(b - a);
      vec2 rel = v - hd; float al = dot(rel, dir), ac = dot(rel, vec2(-dir.y, dir.x));
      float tr = exp(-pow(ac / (px * 1.6), 2.)) * smoothstep(-.12, 0., al) * step(al, 0.);
      col += vec3(.8, .9, 1.) * (tr * 1.8 + exp(-length(rel) / (px * 4.)) * 2.) * sin(mt * PI);
    }
  } else if (S == 3){     // starlight takes years to reach you
    float z = 1. - .05 * u;
    vec2 v = uv * z;
    col = vec3(.002, .003, .008) + nebula(v * 1.2 + 4.) + stars(v + vec2(5., 2.), 0., 0., .6, .8) + milky(v * .8 + vec2(1., .3), .5);
    vec2 sA = vec2(-.1, .17), eB = vec2(.08, -.24);
    col += brightStar(v, sA, 2.5, vec3(.75, .85, 1.), 1.6);
    col *= 1. - earthMask(v, eB, .075);
    col += earth(v, eB, .075, G * .25, normalize(vec3(-.4, .9, .5)), .4, .35);
    col += pulse(v, sA, eB + normalize(sA - eB) * .08, ease(u * 1.08), vec3(.7, .85, 1.));
  } else if (S == 4){     // Alpha Centauri blinks out
    float z = mix(1., .38, ease(u));
    vec2 tgt = vec2(0., .14);
    vec2 v = (uv - tgt) * z;
    col = vec3(.002, .003, .008) + nebula(v * 2. + 7.) + stars(v + vec2(9.3, 4.1), 0., 0., .7, .9) + milky(v + vec2(-.1, .15), .6);
    float on = (t < P[0] || t > P[0] + P[1]) ? 1. : 0.;
    float flash = exp(-max(t - P[0], 0.) * 18.) * step(P[0], t) * step(t, P[0] + .3);
    col += (brightStar(v, vec2(-.0035, .001), 2.2, vec3(1., .93, .78), 1.3) + brightStar(v, vec2(.004, -.0015), 1.2, vec3(1., .78, .55), 1.)) * on;
    col += vec3(1., .9, .8) * flash * exp(-length(v) / (px * 30.)) * 2.;
  } else if (S == 5){     // Polaris star trails
    vec2 c = vec2(.0, .14);
    float arc = .35 + 1.35 * ease(u);
    col = mix(vec3(.01, .016, .04), vec3(.002, .003, .01), smoothstep(-.4, .5, uv.y));
    col += trails(uv, c, arc) * 1.1;
    float on = (t < P[0] || t > P[0] + P[1]) ? 1. : 0.;
    col += brightStar(uv, c, 2.2, vec3(1., .96, .88), 1.2) * on;
    col = landscape(col, uv, .12, false, true);
  } else if (S == 6){     // thousands of years: the sky keeps blinking
    float duty = .08 + .3 * ease(u);
    col = nightScene(uv, vec2(.15 + .06 * u, .12), 1.05, 0., duty, 1., .18, false, true);
  } else if (S == 7){     // the closest star of all: sunrise over Earth's limb
    vec2 ec = vec2(.0, -1.02); float er = .9;
    float rise = ease(u * 1.1);
    vec2 sc = vec2(.07, -.16 + .2 * rise);
    vec3 L = normalize(vec3(sc - ec, -2.6));
    col = vec3(.001, .002, .005) + stars(uv + vec2(2., 7.), 0., 0., .5, .7) + nebula(uv + 3.) * .6;
    vec3 sunc = sunDisk(uv, sc, .035, 1.) * 1.6;
    float occl = smoothstep(er - px, er + px, length(uv - ec));
    col += sunc * occl;
    col *= 1. - earthMask(uv, ec, er);
    col += earth(uv, ec, er, -.2 + G * .004, L, 1.4, 1.05);
    float limbD = abs(length(uv - ec) - er);
    float nearSun = exp(-length(uv - vec2(sc.x, ec.y + er)) / .25);
    col += vec3(1., .6, .3) * exp(-limbD / (px * 3.)) * nearSun * 2. * rise;
    col += vec3(1., .8, .55) * exp(-length(uv - sc) / .09) * .8 * smoothstep(-.12, .02, sc.y - (ec.y + er - .02));
    expo = .9;
  } else if (S == 8){     // the Sun, 8 min 20 s later: it blinks out
    float z = 1. - .07 * u;
    vec2 v = uv * z;
    float on = t < P[0] ? 1. : 0.;
    float flash = step(P[0], t) * exp(-(t - P[0]) * 22.);
    col = vec3(.001, .002, .005) + stars(v + vec2(1., 3.), 0., 0., .5, .8);
    col += sunDisk(v, vec2(0., .14), .15, on);
    col += vec3(1., .85, .6) * flash * 1.5 * exp(-length(v - vec2(0., .14)) / .025);
    expo = .7;
  } else if (S == 9){     // noon: the sky goes black
    float dark = step(P[0], t);
    col = city(uv, dark, t - P[0]);
  } else if (S == 10){    // five seconds later: it's back
    float back = step(P[0], t);
    float flash = back * exp(-(t - P[0]) * 9.);
    col = city(uv, 1. - back, -1.) + vec3(1., .95, .85) * flash * 1.;
  } else if (S == 11){    // the Sun you see is already 8 minutes old
    float z = 1. - .04 * u;
    vec2 v = uv * z;
    vec2 sc = vec2(0., .39), ec = vec2(0., -.25);
    col = vec3(.001, .002, .005) + stars(v + vec2(4., 8.), 0., 0., .5, .7);
    col += sunDisk(v, sc, .12, 1.);
    col *= 1. - earthMask(v, ec, .085);
    col += earth(v, ec, .085, G * .2, normalize(vec3(0., 1., .35)), .5, .4);
    col += pulse(v, sc - vec2(0., .15), ec + vec2(0., .1), ease(u * 1.1), vec3(1., .85, .55));
    expo = .85;
  }

  col *= expo;
  col = aces(col);
  col = pow(col, vec3(1. / 2.2));
  col *= 1. - .32 * pow(length(uv * vec2(1.35, .95)), 2.2);
  col += (h21(fc + fract(G * 7.13) * 400.) - .5) * .022;
  frag = vec4(col, 1.);
}
