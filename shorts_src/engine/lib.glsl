#version 330
// What If Lab Shorts engine - shared scene library.
// Each Short adds scenes.glsl with:  vec3 sceneColor(vec2 uv, inout float expo)
uniform vec2 R;        // resolution
uniform float t;       // shot-local time (s)
uniform float D;       // shot duration (s)
uniform float G;       // global time (s)
uniform float Z;       // camera zoom (punch-ins), 1 = none
uniform vec2 CAM;      // camera offset (shake)
uniform int S;         // scene number
uniform float P[8];    // per-shot event times / params
uniform float O[8];    // per-shot extra params (organs, amounts)
uniform sampler2D earthTex;
uniform sampler2D lightsTex;
uniform sampler2D cloudTex;
uniform sampler2D moonTex;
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

// ---------------------------------------------------------------- What If Lab engine additions

float sat(float x){ return clamp(x, 0., 1.); }
float sdBox(vec2 p, vec2 b){ vec2 d = abs(p) - b; return length(max(d, 0.)) + min(max(d.x, d.y), 0.); }
float sdSeg(vec2 p, vec2 a, vec2 b){ vec2 pa = p - a, ba = b - a; float h = clamp(dot(pa, ba) / dot(ba, ba), 0., 1.); return length(pa - ba * h); }
float smin(float a, float b, float k){ float h = clamp(.5 + .5 * (b - a) / k, 0., 1.); return mix(b, a, h) - k * h * (1. - h); }
float fill(float d){ return smoothstep(px, -px, d); }
float stroke(float d, float w){ return smoothstep(w + px, w - px, abs(d)); }

// Deep-space background (stars + nebula + optional Milky Way). p in sky units.
vec3 space(vec2 p, float mw){
  return vec3(.001, .002, .006) + nebula(p * 1.1 + 4.) + stars(p + vec2(5., 2.), 0., 0., .55, .85) + milky(p * .8 + vec2(1., .3), mw);
}

// Textured Moon (moonTex), lit from L.
vec3 moon(vec2 p, vec2 c, float r, float spin, vec3 L){
  vec2 d = (p - c) / r; float rr = dot(d, d);
  if (rr >= 1.) return vec3(0.);
  vec3 n = vec3(d, sqrt(1. - rr));
  vec3 nr = n; nr.xz = rot2(spin) * nr.xz;
  float lat = asin(clamp(nr.y, -1., 1.)); float lon = atan(nr.x, nr.z);
  vec3 alb = pow(texture(moonTex, vec2(lon / TAU + .5, .5 + lat / PI)).rgb, vec3(2.2));
  float ndl = max(dot(n, L), 0.);
  vec3 col = alb * (ndl * 2.1 + .015) * vec3(1., .98, .95);
  return col * smoothstep(1., 1. - 2. * px / r, sqrt(rr));
}
float moonMask(vec2 p, vec2 c, float r){ return smoothstep(r + px, r - px, length(p - c)); }

// Black hole: lensed background (bg = sky colour function index), accretion disk, photon ring.
// rs: Schwarzschild radius in screen units. incl: how much we see the disk from above (0 = edge-on).
vec3 bhDisk(float rd, float ang, float rin, float rout){
  if (rd < rin || rd > rout) return vec3(0.);
  float k = (rd - rin) / (rout - rin);
  float swirl = ang + 3.2 / max(rd / rin, .2) - G * 1.6 / pow(rd / rin, 1.5);
  float n = fbm(vec2(swirl * 3., rd / rin * 7.));
  float n2 = vnoise(vec2(swirl * 14., rd / rin * 30.));
  float b = pow(1. - k, 1.6) * (.55 + .9 * n + .25 * n2) * smoothstep(0., .06, k);
  vec3 hot = vec3(1., .93, .78), mid = vec3(1., .55, .18), cool = vec3(.75, .2, .05);
  vec3 c = k < .3 ? mix(hot, mid, k / .3) : mix(mid, cool, (k - .3) / .7);
  return c * b;
}

vec3 blackHole(vec2 p, vec2 c, float rs, float incl, vec2 skyOff, float diskAmt){
  vec2 d = p - c; float r = length(d);
  float rsh = 2.6 * rs;                 // shadow
  float thE = 3.2 * rs;                 // lensing strength
  vec3 col = vec3(0.);
  // lensed background
  if (r > rsh){
    vec2 src = d - thE * thE * d / (r * r);
    col = space(c + src + skyOff, .35);
    col *= smoothstep(rsh, rsh * 1.6, r) * .85 + .15;
  }
  // photon ring
  col += vec3(1., .85, .6) * (exp(-abs(r - rsh) / (px * 2.2)) * 1.6 + exp(-abs(r - rsh) / (rs * .25)) * .35) * diskAmt;
  float rin = 3. * rs, rout = 9.5 * rs;
  float si = max(incl, .06);
  // direct image of the disk (ellipse)
  vec2 q = vec2(d.x, d.y / si);
  float rd = length(q); float ang = atan(q.y, q.x);
  vec3 disk = bhDisk(rd, ang, rin, rout);
  float dop = 1. + .75 * (-d.x / max(rd, 1e-4));            // left side comes toward us
  disk *= dop * dop * 1.4;
  bool front = d.y < 0.;
  float behind = (!front && r < rsh) ? 0. : 1.;
  // lensed far side: wraps over the top of the shadow
  float up = sat(d.y / (r + 1e-5) + .25);
  float rl = rin + (r - rsh * 1.02) * 2.6;
  vec3 halo = bhDisk(rl, atan(d.y, d.x) * 2., rin, rout) * up * 1.15 * (1. + .5 * (-d.x / (r + 1e-5)));
  float lowArc = sat(-d.y / (r + 1e-5)) ;
  vec3 halo2 = bhDisk(rin + (r - rsh * 1.01) * 6.5, atan(d.y, d.x) * 3., rin, rout) * lowArc * .35;
  if (r > rsh) col += (halo + halo2) * diskAmt;
  col = mix(col, vec3(0.), smoothstep(rsh + px, rsh - px, r) * (front ? 1. : 1.));
  col += disk * behind * diskAmt;
  return col;
}

// Astronaut silhouette (person + helmet), feet at origin, unit = height. Returns distance.
float astronaut(vec2 p){
  float d = sdCapsule(p, vec2(-.05, .02), vec2(-.035, .44), .055);
  d = min(d, sdCapsule(p, vec2(.055, .02), vec2(.035, .44), .055));
  d = smin(d, sdBox(p - vec2(0., .61), vec2(.1, .16)) - .04, .03);
  d = min(d, sdCapsule(p, vec2(-.13, .74), vec2(-.2, .5), .045));
  d = min(d, sdCapsule(p, vec2(.13, .74), vec2(.21, .52), .045));
  d = min(d, length(p - vec2(0., .9)) - .1);
  d = min(d, sdBox(p - vec2(0., .64), vec2(.13, .12)) - .02);   // backpack bulk
  return d;
}

// Lit astronaut: white suit, gold visor, dark outline so it reads on bright backgrounds.
vec3 drawAstronaut(vec3 col, vec2 uv, vec2 feet, float hgt, float angle, vec2 stretch, vec3 light){
  vec2 q = rot2(-angle) * (uv - feet);
  q /= stretch;
  vec2 lp = q / hgt;
  float d = astronaut(lp) * hgt * min(stretch.x, stretch.y);
  float ow = max(hgt * .035, px * 2.2);
  float o = smoothstep(ow + px, ow - px, d);
  if (o <= 0.) return col;
  col = mix(col, vec3(.01, .012, .02), o * .85);
  float m = smoothstep(px * 1.5, -px * 1.5, d);
  float edge = sat(-d / (hgt * .05));
  vec3 suit = vec3(.86, .88, .92) * (.3 + .7 * edge) * (.62 + .38 * light);
  // chest panel with two little lights
  float panel = fill(sdBox(lp - vec2(0., .6), vec2(.065, .045)) - .01);
  suit = mix(suit, vec3(.18, .22, .3), panel * .9);
  suit += vec3(1., .2, .1) * fill(length(lp - vec2(-.03, .6)) - .014) * 1.5;
  suit += vec3(.2, 1., .5) * fill(length(lp - vec2(.025, .6)) - .014) * 1.5;
  // big gold visor with a highlight
  vec2 vq = (lp - vec2(.025, .905)) / vec2(.078, .06);
  float visor = smoothstep(.12, -.12, length(vq) - 1.) ;
  vec3 vc = mix(vec3(.55, .32, .08), vec3(1., .8, .35), sat(vq.y * .5 + .5)) * (.5 + .7 * light);
  vc += vec3(1.) * fill(length(lp - vec2(.0, .93)) - .018) * .8;
  suit = mix(suit, vc, visor);
  suit += light * .3 * smoothstep(-.1, .2, lp.x) * edge;
  return mix(col, suit, m);
}

// The lab: dark blue room with a perspective grid floor and a faint wall grid.
vec3 labBg(vec2 uv, float tt){
  vec3 col = mix(vec3(.006, .014, .03), vec3(.012, .03, .06), smoothstep(-.6, .4, uv.y));
  vec2 g = uv * 14.;
  float wall = max(stroke(fract(g.x) - .5, .012), stroke(fract(g.y) - .5, .012)) * .25;
  col += vec3(.1, .45, .75) * wall * .25 * smoothstep(-.3, .5, uv.y);
  if (uv.y < -.28){
    float z = .12 / (-.28 - uv.y + .02);
    vec2 f = vec2(uv.x * z * 3., z + tt * .4);
    float ln = max(stroke(fract(f.x) - .5, .02 * z), stroke(fract(f.y) - .5, .02 * z));
    col += vec3(.1, .55, .9) * ln * .5 * smoothstep(3., .3, z);
  }
  float scan = .5 + .5 * sin((uv.y - tt * .35) * 220.);
  col *= .92 + .08 * scan;
  return col;
}

// Earth with its axis leaning in the picture plane by `roll` (radians, + = north pole to the right).
vec3 earthT(vec2 p, vec2 c, float r, float spin, vec3 L, float lightsAmt, float roll, float pitch){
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
    vec2 tuv = vec2(lon / TAU + .5, .5 + lat / PI);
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

// Earth's axis: a line through the poles sticking out of the globe (dashed inside, solid outside).
vec3 axisLine(vec3 col, vec2 p, vec2 c, float r, float roll, vec3 lc, float amt){
  vec2 dir = vec2(sin(roll), cos(roll));
  vec2 q = p - c;
  float along = dot(q, dir), across = abs(dot(q, vec2(-dir.y, dir.x)));
  float L = r * 1.42;
  float on = smoothstep(L + px, L - px, abs(along));
  float w = max(r * .018, px * 1.4);
  float line = smoothstep(w + px, w - px, across) * on;
  float inside = step(length(q), r);
  float dash = mix(1., step(.45, fract(along / (r * .12))) * .55, inside);
  col = mix(col, vec3(0.), smoothstep(w * 2.6, w * 1.3, across) * on * (1. - inside) * amt * .6);
  col = mix(col, lc, line * dash * amt);
  // little pole caps
  float cap = smoothstep(w * 2.4 + px, w * 2.4 - px, length(q - dir * L)) + smoothstep(w * 2.4 + px, w * 2.4 - px, length(q + dir * L));
  col = mix(col, lc, cap * amt);
  return col;
}

// thin arc (ring segment) from angle a0 to a1 (radians, 0 = +x, counter-clockwise)
float arcMask(vec2 p, vec2 c, float rad, float a0, float a1, float w){
  vec2 q = p - c;
  float a = atan(q.y, q.x);
  float lo = min(a0, a1), hi = max(a0, a1);
  float inA = step(lo, a) * step(a, hi);
  return smoothstep(w + px, w - px, abs(length(q) - rad)) * inA;
}

// ---------------------------------------------------------------- hologram human (front view)
// p: feet at (0,0), head top at y = 1 (unit = body height)
float humanFront(vec2 p){
  vec2 a = vec2(abs(p.x), p.y);                       // mirror: one side does both
  float head = length((p - vec2(0., .915)) / vec2(.062, .078)) - 1.;
  head *= .062;
  float neck = sdCapsule(p, vec2(0., .80), vec2(0., .86), .027);
  float chest = sdBox(p - vec2(0., .69), vec2(.105, .095)) - .035;
  float waist = sdBox(p - vec2(0., .545), vec2(.082, .06)) - .02;
  float hips = sdBox(p - vec2(0., .47), vec2(.098, .035)) - .02;
  float torso = smin(smin(chest, waist, .05), hips, .04);
  float upperArm = sdCapsule(a, vec2(.138, .765), vec2(.17, .6), .032);
  float foreArm = sdCapsule(a, vec2(.17, .6), vec2(.188, .445), .026);
  float hand = length((a - vec2(.192, .405)) / vec2(.024, .038)) - 1.; hand *= .024;
  float thigh = sdCapsule(a, vec2(.056, .44), vec2(.062, .25), .047);
  float shin = sdCapsule(a, vec2(.062, .25), vec2(.062, .05), .035);
  float foot = sdBox(a - vec2(.072, .018), vec2(.03, .014)) - .008;
  float d = smin(head, neck, .02);
  d = smin(d, torso, .03);
  d = smin(d, min(upperArm, foreArm), .025);
  d = min(d, hand);
  d = smin(d, min(thigh, shin), .02);
  d = min(d, foot);
  return d;
}

// see-through body: glowing outline, faint fill, slice lines, scanlines and a moving scan beam
vec3 holoBody(vec3 col, vec2 uv, vec2 feet, float hgt, vec3 tint, float beam){
  vec2 q = (uv - feet) / hgt;
  float d = humanFront(q) * hgt;
  float inside = fill(d);
  float rim = exp(-abs(d) / max(hgt * .004, px * 1.2));
  float halo = exp(-max(d, 0.) / (hgt * .03));
  float slices = stroke(fract(q.y * 46.) - .5, .06) * inside;
  float scan = .75 + .25 * sin(uv.y * 900. + G * 14.);
  float by = fract(G * .35) * 1.3 - .15;               // beam height in body units
  float bm = exp(-abs(q.y - by) / .02) * beam;
  col = col * (1. - inside * .55);
  col += tint * inside * (.10 + .08 * smoothstep(0., 1., q.y)) * scan;
  col += tint * slices * .16 * scan;
  col += tint * rim * 1.25;
  col += tint * halo * .12;
  col += tint * bm * (inside * .8 + rim * 1.2);
  return col;
}

// glow of one organ: center/radius in body units
vec3 organ(vec3 col, vec2 uv, vec2 feet, float hgt, vec2 c, vec2 rad, vec3 oc, float amt){
  if (amt <= 0.) return col;
  vec2 q = ((uv - feet) / hgt - c) / rad;
  float e = length(q);
  float body = smoothstep(1.05, .9, e);
  col += oc * body * .55 * amt * (.75 + .25 * sin(e * 14. - G * 6.));
  col += oc * exp(-max(e - 1., 0.) * 2.5) * .35 * amt;
  col += oc * stroke(e - 1., .045) * .9 * amt;
  return col;
}
