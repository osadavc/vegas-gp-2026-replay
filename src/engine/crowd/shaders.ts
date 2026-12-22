/** Shared GLSL. Everything about a person comes from textures, so an instance is just one number (its id). */
export const COMMON = /* glsl */ `
precision highp float; precision highp int; precision highp sampler2D;
uniform sampler2D uPeople, uAnim, uBlocks;
uniform float uTime, uAnimRows, uFemaleRow;
uniform vec3 uRest[40];        // 20 joints, male then female
uniform vec4 uClip[24];        // first row, frames, seconds, 1 = the whole upper body follows the cars
uniform vec2 uHeadY; uniform vec3 uHead[2];

struct Person { vec3 pos; float yaw, height, heavy, phase, mood; int calm; ivec3 acts; int parts, block, style; vec4 colors; };
Person readPerson(int id) {
  ivec2 t = ivec2((id * 4) & 1023, (id * 4) >> 10);
  vec4 a = texelFetch(uPeople, t, 0), b = texelFetch(uPeople, t + ivec2(1, 0), 0), c = texelFetch(uPeople, t + ivec2(2, 0), 0), d = texelFetch(uPeople, t + ivec2(3, 0), 0);
  int k = int(c.x + .5);
  return Person(a.xyz, a.w, b.x, b.y, b.z, b.w, k & 31, ivec3((k >> 5) & 31, (k >> 10) & 31, (k >> 15) & 31), int(c.y + .5), int(c.z + .5), int(c.w + .5), d);
}
/** Coloured light spilling onto these people from signs and lit walls, and w = how much of the track lighting reaches them. */
vec4 blockLight(Person p) { vec4 b = texelFetch(uBlocks, ivec2(p.block, 1), 0); float e = texelFetch(uBlocks, ivec2(p.block, 2), 0).x; return vec4(b.rgb, e * mix(1., .50, smoothstep(2., 12., p.pos.y - b.w))); }
/**
 * How far a person has melted into the mass, 0..1, by their size on screen (pixels per metre in a 1080-line picture, so a long lens counts).
 * In the 2026 footage a full stand is one soft dark texture: single faces and shirts only stand out close up. Row 2 of the block texture scales it: less on the brightly lit terraces, none for marshals and crews.
 */
uniform float uPpm;
float softness(Person p, vec3 world) { return texelFetch(uBlocks, ivec2(p.block, 2), 0).y * (1. - smoothstep(9., 85., uPpm / max(1., distance(cameraPosition, world)))); }
const vec3 MASS = vec3(.046, .041, .040); const float MELT = .55;
float hash1(float n) { return fract(sin(n * 78.233 + 1.7) * 43758.5453); }
/** Cloth colour: real fabric never reaches full white or full saturation, and black cloth still reflects a few per cent. */
vec3 rgb24(float v) { int c = int(v + .5); vec3 s = pow(vec3(float((c >> 16) & 255), float((c >> 8) & 255), float(c & 255)) / 255., vec3(2.2)); return mix(vec3(dot(s, vec3(.2126, .7152, .0722))), s, .88) * .72 + .022; }

/** What a person is doing: a calm pose, an excited action, the next action (they change now and then) and the blends between them. */
struct Doing { int calm, now, next; float excited, change; vec4 block; };
Doing doing(Person p) {
  Doing d; d.block = texelFetch(uBlocks, ivec2(p.block, 0), 0);
  float ripple = .07 * sin(uTime * (.5 + p.phase * .5) + p.phase * 47.);
  d.excited = smoothstep(p.mood - .10, p.mood + .10, d.block.x + ripple);
  float s = uTime / (6. + 7. * hash1(p.phase * 91.)) + p.phase * 23.; float k = floor(s);
  d.calm = p.calm; d.now = p.acts[int(hash1(p.phase + k * .137) * 2.999)]; d.next = p.acts[int(hash1(p.phase + (k + 1.) * .137) * 2.999)];
  d.change = d.now == d.next ? 0. : smoothstep(.92, 1., s - k);
  // A pass or a crash right in front of them: many get up and point at it.
  float h = hash1(p.phase * 37.3 + 2.), point = smoothstep(h, h + .2, texelFetch(uBlocks, ivec2(p.block, 2), 0).z * .62);
  if (point > 0. && ((p.style >> 13) & 31) == 0) { if (d.change > .5) d.now = d.next; d.next = 18; d.change = d.now == 18 ? 0. : point; d.excited = max(d.excited, point); } return d;
}
float clipU(int c, float phase) { float rate = .86 + .30 * hash1(phase * 13.7 + 3.); return fract(uTime * rate / uClip[c].z + phase * 7.31); }
/** Angle to turn towards the cars, already limited to what a neck can do. */
float lookYaw(Person p, vec4 block) {
  vec2 d = block.yz - p.pos.xz; float a = atan(d.x, d.y) - p.yaw; a = mod(a + 3.14159265, 6.2831853) - 3.14159265;
  a = clamp(a, -1.35, 1.35) * (.55 + .45 * hash1(p.phase * 5.1)); return a * block.w * (p.calm == 3 ? .3 : 1.);
}`;

export const SKIN = /* glsl */ `
attribute vec3 aHeavy; attribute vec4 aNormal; attribute vec2 aUv; attribute vec4 aKind; attribute vec4 aSkin;
const float HALF_X = .5 / 40.;
void bone(int b, float row, out vec4 q, out vec3 j) {
  float v = (row + .5) / uAnimRows; q = texture2D(uAnim, vec2(float(b * 2) / 40. + HALF_X, v)); j = texture2D(uAnim, vec2(float(b * 2 + 1) / 40. + HALF_X, v)).xyz;
}
void blend(inout vec4 q, inout vec3 j, vec4 q2, vec3 j2, float w) { q = mix(q, dot(q, q2) < 0. ? -q2 : q2, w); j = mix(j, j2, w); }
vec3 qrot(vec4 q, vec3 v) { vec3 t = 2. * cross(q.xyz, v); return v + q.w * t + cross(q.xyz, t); }
vec3 turnY(vec3 v, float a) { float c = cos(a), s = sin(a); return vec3(c * v.x + s * v.z, v.y, c * v.z - s * v.x); }

/** Rest pose -> posed, in the person's own frame. rows: calm, now, next. */
void skin(int sex, vec3 rows, float excited, float change, float headTurn, float bodyTurn, inout vec3 p, inout vec3 n) {
  vec3 outP = vec3(0.), outN = vec3(0.); float sum = aSkin.z + aSkin.w;
  for (int i = 0; i < 2; i++) {
    float w = (i == 0 ? aSkin.z : aSkin.w) / sum; if (w <= .002) continue;
    int b = int((i == 0 ? aSkin.x : aSkin.y) + .5); vec4 q = vec4(0., 0., 0., 1.); vec3 j = vec3(0.);
    if (excited < .999) bone(b, rows.x, q, j);
    if (excited > .001) {
      vec4 q2; vec3 j2; bone(b, rows.y, q2, j2);
      if (change > .001) { vec4 q3; vec3 j3; bone(b, rows.z, q3, j3); blend(q2, j2, q3, j3, change); }
      if (excited >= .999) { q = q2; j = j2; } else blend(q, j, q2, j2, excited);
    }
    q = normalize(q); vec3 v = qrot(q, p - uRest[sex * 20 + b]), m = qrot(q, n);
    bool head = b == 3 || b == 4, upper = b >= 1 && b <= 12 || b == 19;
    if (head) { float a = headTurn * (b == 4 ? 1. : .5); v = turnY(v, a); m = turnY(m, a); }
    v += j;
    if (upper) { float a = bodyTurn * (b == 1 ? .4 : 1.); vec3 axis = vec3(0., 0., mix(.12, -.17, step(j.y, .0))); v = turnY(v - axis, a) + axis; m = turnY(m, a); }
    outP += v * w; outN += m * w;
  }
  p = outP; n = normalize(outN);
}`;

/** Clothes and skin for a mesh vertex. */
export const DRESS = /* glsl */ `
vec3 skinTone(int i) { return i == 0 ? vec3(.54, .345, .26) : i == 1 ? vec3(.47, .285, .205) : i == 2 ? vec3(.40, .235, .16) : i == 3 ? vec3(.33, .185, .12) : i == 4 ? vec3(.25, .14, .088) : i == 5 ? vec3(.22, .12, .072) : i == 6 ? vec3(.13, .068, .042) : vec3(.075, .040, .027); }
vec3 hairTone(int i) { return i == 0 ? vec3(.010, .008, .007) : i == 1 ? vec3(.030, .017, .010) : i == 2 ? vec3(.075, .040, .020) : i == 3 ? vec3(.17, .095, .045) : i == 4 ? vec3(.42, .29, .14) : i == 5 ? vec3(.33, .33, .34) : i == 6 ? vec3(.27, .22, .17) : vec3(.23, .065, .022); }
vec3 dress(Person p, int region, vec3 skinC, vec3 hairC) {
  vec3 top = rgb24(p.colors.x), accent = rgb24(p.colors.y), legs = rgb24(p.colors.z), hat = rgb24(p.colors.w);
  bool sleeveAccent = ((p.style >> 9) & 1) == 1, tshirt = ((p.style >> 10) & 1) == 1, shorts = ((p.style >> 11) & 1) == 1; vec3 sleeve = sleeveAccent ? accent : top;
  if (region == 0 || region == 14) return skinC;
  if (region == 1) return top;
  if (region == 2) return sleeve;
  if (region == 3) return tshirt ? skinC : sleeve;
  if (region == 4) return legs;
  if (region == 5) return shorts ? skinC : legs;
  if (region == 6) { float h = hash1(p.phase * 31.); return h < .20 ? vec3(.50) : h < .80 ? vec3(.028) : h < .9 ? vec3(.16, .10, .06) : accent * .7; }
  if (region == 7) return hairC;
  if (region == 8) return hat;
  if (region == 9) return vec3(.018, .019, .022);
  if (region == 10) return vec3(.02);
  if (region == 11) return accent;
  if (region == 12) return vec3(.72);
  return mix(vec3(.03, .035, .045), accent, hash1(p.phase * 57.) * .35);
}`;

/** Night light for the crowd: dim sky, white floodlight from the track side, neon from behind. Kept cheap on purpose. */
export const LIGHT = /* glsl */ `
uniform vec3 uSky, uGround, uFlood; uniform float uNeon, uLevel; varying float vSoft;
/** The floodlights point at the road, so stands only get what spills over: tint.w is that share. tint.rgb is coloured light from behind and above. */
vec3 lightCrowd(vec3 albedo, vec3 n, vec3 v, float yaw, vec4 tint, float ao, float open) {
  vec3 front = vec3(sin(yaw), 0., cos(yaw));
  vec3 flood = normalize(front * .80 + vec3(front.z, 0., -front.x) * .32 + vec3(0., .52, 0.));
  float d = max(0., (dot(n, flood) + .10) / 1.10); d *= .45 + .55 * d; d = mix(d, .34, vSoft * .5); float o = mix(ao * open, .66, vSoft * .6);
  vec3 back = normalize(-front * .75 + vec3(0., .62, 0.)); float rim = max(0., dot(n, back)); float edge = pow(1. - max(0., dot(n, v)), 3.);
  // Away from the floodlights most of what is left is soft light bounced off the road and the sky, so ambient falls much more slowly.
  vec3 light = mix(uGround, uSky, n.y * .5 + .5) * o * 3.6 * pow(tint.w, .75) + uFlood * d * mix(.35, 1., o) * tint.w + tint.rgb * uNeon * ((rim * 1.1 + edge * .6 * (.3 + rim)) * mix(.4, 1., open) + .15 * o);
  return albedo * light * uLevel;
}
/** Highlights of the floodlights and of the lights behind, plus a bright band where a smooth surface mirrors the lamps along the track. strength = reflectance seen head-on. */
vec3 glossCrowd(vec3 n, vec3 v, float yaw, vec4 tint, float power, float strength) {
  vec3 front = vec3(sin(yaw), 0., cos(yaw)), flood = normalize(front * .80 + vec3(front.z, 0., -front.x) * .32 + vec3(0., .52, 0.)), back = normalize(-front * .75 + vec3(0., .62, 0.));
  float f = strength + (1. - strength) * pow(1. - max(0., dot(n, v)), 5.) * min(1., strength * 9.), k = (power + 2.) * .16; vec3 r = reflect(-v, n);
  float band = smoothstep(.10, .22, r.y) * smoothstep(.62, .34, r.y) * (.35 + .65 * max(0., dot(r, front))) * smoothstep(20., 60., power);
  return (uFlood * tint.w * (k * pow(max(0., dot(n, normalize(flood + v))), power) + band * 1.6) + tint.rgb * uNeon * k * .4 * pow(max(0., dot(n, normalize(back + v))), power)) * f * uLevel;
}`;

export const MESH_VERT = /* glsl */ `
${COMMON}
${SKIN}
${DRESS}
attribute float aId;
varying vec3 vColor, vAccent, vNormal2, vView, vHair, vEmit; varying vec4 vTint; varying vec4 vCell, vRest; varying vec3 vMisc; varying float vSoft;
#include <common>
#include <fog_pars_vertex>
#include <logdepthbuf_pars_vertex>
void main() {
  int region = int(aKind.x + .5), part = int(aKind.y + .5); Person who = readPerson(int(aId + .5));
  if (((who.parts >> part) & 1) == 0) { gl_Position = vec4(2., 2., 2., 1.); return; }
  Doing d = doing(who); int sex = (who.style >> 18) & 1; float base = float(sex) * uFemaleRow;
  bool props = part == 8 || part == 11 || part == 10 || part == 9; // phone, cup, camera, foam hand only exist in the clips that hold them
  bool filming = d.now == 14 || d.now == 15, wantsPhone = who.calm == 3 && d.excited < .5 || filming && d.excited >= .5;
  if (props) { bool on = part == 8 ? wantsPhone : part == 11 ? who.calm == 8 && d.excited < .5 : part == 10 ? (d.excited < .5 ? who.calm == 20 : d.now == 20) : d.excited >= .5; if (!on) { gl_Position = vec4(2., 2., 2., 1.); return; } }
  vec3 rows = vec3(base + uClip[d.calm].x + clipU(d.calm, who.phase) * uClip[d.calm].y, base + uClip[d.now].x + clipU(d.now, who.phase) * uClip[d.now].y, base + uClip[d.next].x + clipU(d.next, who.phase) * uClip[d.next].y);
  vec3 p = position + aHeavy * who.heavy, n = aNormal.xyz;
  if (part >= 1 && part <= 4 && (who.parts & ((1 << 5) | (1 << 6) | (1 << 13))) != 0) { vec3 h = uHead[sex]; float k = smoothstep(h.y + .01, h.y + .05, p.y); p = mix(p, h + (p - h) * .84, k); } // hair under a hat
  float look = lookYaw(who, d.block); float follow = mix(uClip[d.calm].w, uClip[d.now].w, d.excited);
  skin(sex, rows, d.excited, d.change, look * mix(.72, .06, follow), look * mix(.30, .94, follow), p, n);
  p *= who.height; float localY = p.y; vec3 world = turnY(p, who.yaw) + who.pos; vec3 N = turnY(n, who.yaw);

  vec3 skinC = skinTone((who.style >> 6) & 7), hairC = hairTone((who.style >> 19) & 7);
  vColor = dress(who, region, skinC, hairC); vAccent = region == 14 ? hairC : rgb24(who.colors.y); vHair = hairC;
  int design = who.style & 7, face = (who.style >> 3) & 7, cell = int(aKind.z + .5);
  vCell = cell == 0 ? vec4(0.) : cell == 3 ? vec4((float(face) + aUv.x) / 8., aUv.y, 3., float(sex)) : vec4((float(design) + aUv.x) / 8., (cell == 1 ? 2. : 1.) / 3. + aUv.y / 3., float(cell), float((who.style >> 12) & 1));
  vRest = vec4(position, float(region));
  vEmit = region == 10 ? vec3(.55, .72, 1.) * (1.1 + .9 * hash1(who.phase * 3.3)) : vec3(0.);
  if (wantsPhone && (region == 0 || region == 14 || region == 1)) { float lit = max(0., aNormal.z) * smoothstep(.55, .0, abs(p.y / who.height - (d.excited < .5 ? 1.15 : 1.58))); vEmit += vColor * vec3(.30, .38, .52) * lit * (d.excited < .5 ? .5 : .28); }
  vSoft = softness(who, world); vColor = mix(vColor, MASS, vSoft * MELT); vAccent = mix(vAccent, MASS, vSoft * MELT);
  vMisc = vec3(aNormal.w, who.calm < 5 || d.block.x > .0 ? mix(.30, 1., smoothstep(.1, 1.25, localY)) : 1., who.yaw);
  vTint = blockLight(who); vNormal2 = N; vView = cameraPosition - world;
  vec4 mvPosition = viewMatrix * vec4(world, 1.); gl_Position = projectionMatrix * mvPosition;
  #include <logdepthbuf_vertex>
  #include <fog_vertex>
}`;

export const MESH_FRAG = /* glsl */ `
precision highp float;
uniform sampler2D uDetail, uFaces;
#ifdef OVERALLS
  uniform sampler2D uPatch; // marks on back and chest, one row per kit
  varying vec4 vSuit; // leg marking, height in the rest pose, faces forward, 1 + kit number (+ 32 for one-piece overalls)
#endif
varying vec3 vColor, vAccent, vNormal2, vView, vHair, vEmit; varying vec4 vTint; varying vec4 vCell, vRest; varying vec3 vMisc;
#include <common>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
${LIGHT}
#ifdef CLOSE
  float h31(vec3 p) { p = fract(p * .1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
  float vn(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(mix(h31(i), h31(i + vec3(1, 0, 0)), f.x), mix(h31(i + vec3(0, 1, 0)), h31(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(h31(i + vec3(0, 0, 1)), h31(i + vec3(1, 0, 1)), f.x), mix(h31(i + vec3(0, 1, 1)), h31(i + vec3(1, 1, 1)), f.x), f.y), f.z); }
  /** Bends the normal along a height given in metres. */
  vec3 bump(vec3 n, float h) { vec3 x = dFdx(-vView), y = dFdy(-vView), a = cross(y, n), b = cross(n, x); float d = dot(x, a); return normalize(abs(d) * n - sign(d) * (dFdx(h) * a + dFdy(h) * b)); }
#endif
void main() {
  #include <logdepthbuf_fragment>
  vec3 c = vColor; int cell = int(vCell.z + .5), region = int(vRest.w + .5); vec3 n = normalize(vNormal2), v = normalize(vView); float shine = 0., power = 14.;
  #ifdef DETAIL
  if (cell == 3) { // face
    vec2 q = vec2(vCell.x, clamp(vCell.y, .006, .994)); vec3 a = texture2D(uFaces, vec2(q.x, (3. - vCell.w + q.y) * .25)).rgb, b = texture2D(uFaces, vec2(q.x, (1. - vCell.w + q.y) * .25)).rgb;
    c *= a.r * 2.; c *= 1. - b.r * vec3(.10, .42, .38); c = mix(c, vHair * 1.2 + .004, a.g * .92); c = mix(c, vec3(.030, .018, .012), b.g); c = mix(c, vec3(.60, .58, .55), a.b); shine = .012 + .05 * b.b; power = 12. + 40. * b.b;
  } else if (cell > 0) {
    vec3 t = texture2D(uDetail, vCell.xy).rgb; vec2 q = vec2(fract(vCell.x * 8.), fract(vCell.y * 3.));
    #ifdef OVERALLS
      t.b = 0.; // the blank patches of the fan clothes; overalls carry their own marks instead
    #endif
    c = mix(c, vAccent, t.g); c = mix(c, vec3(.78), t.b * (1. - .8 * vSoft)); c *= t.r * 2.;
    if (cell == 1 && vCell.w > .5) { float x = abs(q.x - .5); float strap = step(.55, q.y) * step(q.y, .95) * step(abs(x - mix(.015, .105, (q.y - .55) / .40)), .016), badge = step(abs(q.y - .47), .065) * step(x, .062); c = mix(c, vAccent * .8 + .03, strap); c = mix(c, vec3(.75, .74, .70), badge); }
  }
  #endif
  #ifdef CLOSE
    if (region >= 1 && region <= 5) { vec3 r = vRest.xyz; float w = vn(r * vec3(9., 7., 9.)); float f = 1. - abs(2. * vn(r * vec3(13., 24., 13.) + w * 2.6) - 1.), g = 1. - abs(2. * vn(r * vec3(31., 47., 31.) + w * 5.) - 1.); n = bump(n, .0040 * f * f + .0011 * g * g); c *= .90 + .16 * f; shine = .010; }
    else if (region == 7) { vec3 r = vRest.xyz; float s = vn(vec3(r.x * 240., r.y * 34., r.z * 240.)); n = bump(n, .0016 * s); c *= .55 + .9 * s; shine = .030; power = 22.; }
    else if (region == 8) n = bump(n, .0006 * vn(vRest.xyz * 90.));
    else if (region == 6 && vRest.y < .022) c = mix(c, vec3(.30), .5); // sole
  #endif
  #ifdef OVERALLS
    if (vSuit.w > .5) {
      bool whole = vSuit.w > 32.5; int kit = int(mod(vSuit.w, 32.) - .5); float y = vRest.y, tape = 0.;
      if (vSuit.x > 1.5) { float cx = y > .49 ? mix(.144, .092, (y - .49) / .43) : mix(.182, .144, (y - .09) / .40), dz = abs(vRest.z + (y > .49 ? mix(.023, .0, (y - .49) / .43) : mix(.058, .023, (y - .09) / .40))); c = mix(c, vAccent, step(cx, abs(vRest.x)) * smoothstep(.031, .028, dz) * (1. - .8 * smoothstep(.0045, .003, abs(dz - .010)))); } // panel down the side of the leg
      else c = mix(c, vAccent, smoothstep(.93, .95, vSuit.x));
      if (whole) { c = mix(c, vec3(.022), smoothstep(.026, .021, abs(y - 1.03))); if (region == 4) c *= 1. - .25 * smoothstep(.10, .09, abs(y - .55)) * smoothstep(.2, .4, vSuit.z); } // belt, sewn-on knee patch
      if (kit == 11 || kit == 14 || kit == 15) { // reflective tape of marshals, medics and recovery crews
        if (region == 1) tape = max(max(smoothstep(.026, .022, abs(y - 1.10)), smoothstep(.026, .022, abs(y - 1.24))), smoothstep(.024, .020, abs(abs(vRest.x) - .105)) * step(1.24, y));
        else if (region == 2 || region == 3) tape = max(smoothstep(.024, .020, abs(y - 1.18)), smoothstep(.024, .020, abs(y - 1.02))); else tape = max(smoothstep(.026, .022, abs(y - .36)), smoothstep(.026, .022, abs(y - .22)));
      }
      if (cell == 1 || cell == 2) { // marks: large across the back, small ones on the chest
        vec2 q = vec2(fract(vCell.x * 8.), fract(vCell.y * 3.)), u = cell == 2 ? vec2((q.x - .5) / .62 + .5, (q.y - .64) / .20 + .5) : vec2((q.x - .5) / .80 + .5, (q.y - .61) / .258 + .5);
        if (u.x > 0. && u.x < 1. && u.y > 0. && u.y < 1.) { vec4 p = texture2D(uPatch, vec2((clamp(u.x, .01, .99) + (cell == 1 ? 1. : 0.)) * .5, 1. - (float(kit) + 1. - clamp(u.y, .02, .98)) / PATCH_ROWS)); c = mix(c, p.rgb * .8, p.a); tape *= 1. - p.a; }
      }
      c = mix(c, vec3(.74, .75, .72), tape); shine += .10 * tape;
    }
    if (region == 15) { c = mix(c, vAccent, smoothstep(.014, .012, abs(abs(vRest.x) - .032)) * step(1.62, vRest.y)); shine = .05; power = 46.; } else if (region == 16) { shine = .11; power = 110.; }
  #endif
  vec3 col = lightCrowd(c, n, v, vMisc.z, vTint, vMisc.x, vMisc.y) + vEmit * uLevel * (1. - .8 * vSoft);
  if (shine > 0.) col += glossCrowd(n, v, vMisc.z, vTint, power, shine) * vMisc.x * (1. - vSoft);
  gl_FragColor = vec4(col, 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  #include <fog_fragment>
}`;

// ---------------------------------------------------------------- distant people: cards that show a baked picture of the same meshes
export const CELL = { w: 64, h: 112, cols: 32, width: 1.5, height: 2.62, centre: 1.18, yaws: 5, pitches: [8, 40] as const };
/** Baked frames per clip: [frames, repeats of the action inside one loop]. */
export const BAKED: Record<string, [number, number]> = { sitClap: [2, 5], clap: [2, 6], clapHigh: [2, 4], cheer: [2, 3], pump: [2, 3], jump: [3, 2], flag: [3, 1], wave: [2, 3] };

export const BAKE_VERT = /* glsl */ `
${COMMON}
${SKIN}
attribute vec4 aShot;   // clip row, camera azimuth, camera elevation, cell
attribute float aShow;  // parts to draw
uniform vec2 uGrid; uniform int uSex;
varying vec3 vN; varying float vRegion;
void main() {
  int part = int(aKind.y + .5); if (((int(aShow + .5) >> part) & 1) == 0) { gl_Position = vec4(2., 2., 2., 1.); return; }
  vec3 p = position + aHeavy * .25, n = aNormal.xyz;
  if (part == 1 || part == 2) { vec3 h = uHead[uSex]; p = mix(p, h + (p - h) * .84, smoothstep(h.y + .01, h.y + .05, p.y)); }
  skin(uSex, vec3(aShot.x), 0., 0., 0., 0., p, n);
  float a = aShot.y, e = aShot.z; vec3 right = vec3(cos(a), 0., -sin(a)), cam = vec3(sin(a) * cos(e), sin(e), cos(a) * cos(e)), up = cross(cam, right);
  vec3 q = p - vec3(0., ${CELL.centre.toFixed(3)}, 0.); vec2 s = vec2(dot(q, right) / ${(CELL.width / 2).toFixed(4)}, dot(q, up) / ${(CELL.height / 2).toFixed(4)});
  vec2 cell = vec2(mod(aShot.w, uGrid.x), floor(aShot.w / uGrid.x));
  #ifdef USE_REVERSED_DEPTH_BUFFER
    float z = .5 + dot(q, cam) / 8.;
  #else
    float z = -dot(q, cam) / 4.;
  #endif
  gl_Position = vec4((cell + .5 + clamp(s, -.985, .985) * .5) / uGrid * 2. - 1., z, 1.);
  vN = vec3(dot(n, right), dot(n, up), dot(n, cam)); vRegion = aKind.x;
}`;
export const BAKE_FRAG = /* glsl */ `
precision highp float;
layout(location = 0) out vec4 oMask; layout(location = 1) out vec4 oShape;
varying vec3 vN; varying float vRegion;
void main() {
  int r = int(vRegion + .5); vec3 n = normalize(vN);
  oMask = vec4(r == 0 || r == 14 ? 1. : 0., r >= 1 && r <= 3 ? 1. : 0., r == 4 || r == 5 ? 1. : 0., 1.);
  oShape = vec4(n.xy * .5 + .5, r == 8 ? 1. : 0., r == 10 ? 1. : 0.);
}`;

export const FAR_VERT = /* glsl */ `
${COMMON}
${DRESS}
attribute float aId;
uniform vec4 uPose[24];   // first baked frame, frames, repeats
uniform vec2 uGrid; uniform float uPoses;
varying vec2 vUv2; varying vec3 vSkinC, vTop, vLegs, vHatC, vHairC, vRight, vUp2, vCam; varying vec4 vInfo, vTint; varying float vSoft;
#include <common>
#include <fog_pars_vertex>
#include <logdepthbuf_pars_vertex>
void main() {
  Person who = readPerson(int(aId + .5)); Doing d = doing(who); int c = d.excited > .5 ? (d.change > .5 ? d.next : d.now) : d.calm; vec4 pose = uPose[c];
  float frame = pose.x + min(pose.y - 1., floor(fract(clipU(c, who.phase) * pose.z) * pose.y));
  float yaw = who.yaw + lookYaw(who, d.block) * .42; vec3 to = cameraPosition - (who.pos + vec3(0., 1.1, 0.)); float flat2 = length(to.xz), el = atan(to.y, flat2);
  float az = atan(to.x, to.z) - yaw; az = mod(az + 3.14159265, 6.2831853) - 3.14159265; float side = az < 0. ? -1. : 1.; float bin = floor(abs(az) / 3.14159265 * 4. + .5);
  float high = step(.42, el); float sex = float((who.style >> 18) & 1); float cell = (sex * uPoses + frame) * 10. + high * 5. + bin;
  vec2 corner = position.xy; vUv2 = (vec2(mod(cell, uGrid.x), floor(cell / uGrid.x)) + .5 + vec2(corner.x * side, corner.y) * .97) / uGrid;
  vec3 h = vec3(to.x, 0., to.z) / max(flat2, .001); float e = high > .5 ? ${(40 * Math.PI / 180).toFixed(4)} : ${(8 * Math.PI / 180).toFixed(4)};
  vRight = vec3(h.z, 0., -h.x); vCam = h * cos(e) + vec3(0., sin(e), 0.); vUp2 = cross(vCam, vRight);
  vec3 world = who.pos + vec3(0., ${CELL.centre.toFixed(3)} * who.height, 0.) + (vRight * corner.x * ${(CELL.width * .97).toFixed(4)} * (1. + .16 * who.heavy) + vUp2 * corner.y * ${(CELL.height * .97).toFixed(4)}) * who.height;
  vSkinC = skinTone((who.style >> 6) & 7); vHairC = hairTone((who.style >> 19) & 7); vTop = dress(who, 1, vSkinC, vHairC); vLegs = dress(who, 4, vSkinC, vHairC);
  int design = who.style & 7; if (design == 2 || design == 3 || design == 7) vTop = mix(vTop, rgb24(who.colors.y), .22);
  vHatC = (who.parts & ((1 << 5) | (1 << 6) | (1 << 13))) != 0 ? rgb24(who.colors.w) : vHairC;
  vSoft = softness(who, world); float k = vSoft * MELT; vSkinC = mix(vSkinC, MASS, k); vTop = mix(vTop, MASS, k); vLegs = mix(vLegs, MASS, k); vHatC = mix(vHatC, MASS, k); vHairC = mix(vHairC, MASS, k);
  vTint = blockLight(who); vInfo = vec4(side, who.yaw, corner.y * ${CELL.height.toFixed(2)} + ${CELL.centre.toFixed(2)}, 1.2 + hash1(who.phase * 3.3));
  vec4 mvPosition = viewMatrix * vec4(world, 1.); gl_Position = projectionMatrix * mvPosition;
  #include <logdepthbuf_vertex>
  #include <fog_vertex>
}`;
export const FAR_FRAG = /* glsl */ `
precision highp float;
uniform sampler2D uMask, uShape;
varying vec2 vUv2; varying vec3 vSkinC, vTop, vLegs, vHatC, vHairC, vRight, vUp2, vCam; varying vec4 vInfo, vTint;
#include <common>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
${LIGHT}
void main() {
  vec4 m = texture2D(uMask, vUv2); vec2 px = fwidth(vUv2) * vec2(textureSize(uMask, 0)); float lod = log2(max(1., max(px.x, px.y)));
  float a = m.a * (1. + .22 * lod); if (a < .5) discard;
  #include <logdepthbuf_fragment>
  vec4 s = texture2D(uShape, vUv2) / max(m.a, .05); vec3 w = m.rgb / max(m.a, .05); float hat = min(s.z, 1.); float rest = max(0., 1. - w.r - w.g - w.b - hat);
  vec3 c = vSkinC * w.r + vTop * w.g + vLegs * w.b + vHatC * hat + vHairC * rest;
  vec2 q = clamp(s.xy * 2. - 1., -1., 1.); q.x *= vInfo.x; vec3 n = normalize(vRight * q.x + vUp2 * q.y + vCam * sqrt(max(.04, 1. - dot(q, q))));
  vec3 col = lightCrowd(c, n, vCam, vInfo.y, vTint, .85, mix(.30, 1., smoothstep(.1, 1.25, vInfo.z))) + vec3(.55, .72, 1.) * s.w * vInfo.w * uLevel * (1. - .88 * vSoft);
  gl_FragColor = vec4(col, 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  #include <fog_fragment>
}`;

// ---------------------------------------------------------------- flags
export const FLAG_VERT = /* glsl */ `
${COMMON}
attribute float aId; attribute float aPole;
varying vec2 vUv2; varying vec3 vNormal2; varying vec4 vTint; varying float vPole, vYaw, vSoft;
#include <common>
#include <fog_pars_vertex>
#include <logdepthbuf_pars_vertex>
vec4 fetch(int b, float row) { return texture2D(uAnim, vec2((float(b) + .5) / 40., (row + .5) / uAnimRows)); }
vec3 qrot(vec4 q, vec3 v) { vec3 t = 2. * cross(q.xyz, v); return v + q.w * t + cross(q.xyz, t); }
void main() {
  Person who = readPerson(int(aId + .5)); Doing d = doing(who); float up = smoothstep(.30, .85, d.excited); if (up < .02) { gl_Position = vec4(2., 2., 2., 1.); return; }
  float base = float((who.style >> 18) & 1) * uFemaleRow, u = clipU(16, who.phase), row = base + uClip[16].x + u * uClip[16].y;
  vec4 q = normalize(fetch(38, row)); vec3 j = fetch(39, row).xyz; float size = (.85 + .7 * pow(hash1(who.phase * 19.), 3.)) * mix(.25, 1., up);
  float swing = cos(u * 6.2831853), s = clamp(swing * 1.5, -1., 1.); vec3 p, n;
  if (aPole > .5) { p = vec3(position.x, -.12 + position.y * (1.32 * size + .12), position.z); n = vec3(0., 0., 1.); }
  else {
    float x = position.x, y = position.y; vec3 dir = normalize(vec3(-s, -.55 * (1. - abs(s)) - .12, .35)); float w = x * 7.5 - uTime * (9. + 2. * hash1(who.phase)) + who.phase * 40.;
    p = (vec3(0., .74 + y * .56, 0.) + dir * x * .88 + vec3(0., .02 * sin(w * .7 + y * 3.), .11 * x * sin(w + y * 1.4)) - vec3(0., .10 * x * x * (1. - abs(s)), 0.)) * size;
    n = normalize(cross(dir + vec3(0., 0., .82 * cos(w + y * 1.4) * x), vec3(0., 1., 0.)));
  }
  p = qrot(q, p) + j; n = qrot(q, n); float yaw = who.yaw, c = cos(yaw), sn = sin(yaw); p *= who.height;
  vec3 world = vec3(c * p.x + sn * p.z, p.y, c * p.z - sn * p.x) + who.pos; vNormal2 = vec3(c * n.x + sn * n.z, n.y, c * n.z - sn * n.x);
  int f = (who.style >> 13) & 31; vUv2 = (vec2(float(f & 7), 3. - float(f >> 3)) + clamp(vec2(position.x, position.y), .01, .99)) / vec2(8., 4.); vPole = aPole; vYaw = who.yaw;
  vTint = blockLight(who); vSoft = softness(who, world); vec4 mvPosition = viewMatrix * vec4(world, 1.); gl_Position = projectionMatrix * mvPosition;
  #include <logdepthbuf_vertex>
  #include <fog_vertex>
}`;
export const FLAG_FRAG = /* glsl */ `
precision highp float;
uniform sampler2D uFlags;
varying vec2 vUv2; varying vec3 vNormal2; varying vec4 vTint; varying float vPole, vYaw;
#include <common>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
${LIGHT}
void main() {
  #include <logdepthbuf_fragment>
  vec3 c = vPole > .5 ? vec3(.35) : texture2D(uFlags, vUv2).rgb * (1. - .5 * vSoft); vec3 n = normalize(vNormal2); if (!gl_FrontFacing) n = -n;
  vec3 col = lightCrowd(c, n, n, vYaw, vTint, 1., 1.) * .75 + lightCrowd(c, -n, -n, vYaw, vTint, 1., 1.) * .35; // some light comes through the cloth
  gl_FragColor = vec4(col, 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  #include <fog_fragment>
}`;

// ---------------------------------------------------------------- phone torches and camera flashes
export const SPARK_VERT = /* glsl */ `
${COMMON}
attribute float aId; uniform vec2 uViewport;
varying vec2 vQ; varying vec3 vGlow;
#include <common>
#include <logdepthbuf_pars_vertex>
void main() {
  Person who = readPerson(int(aId + .5)); Doing d = doing(who); int c = d.excited > .5 ? (d.change > .5 ? d.next : d.now) : d.calm; bool filming = (c == 14 || c == 15) && d.excited > .5;
  float slot = floor(uTime * 9. + who.phase * 9.), flash = step(1. - .0005 * d.block.x, hash1(fract(slot * .01731) * 61. + who.phase * 17.)); float torch = filming && hash1(who.phase * 71.) < .55 ? 1. : 0.;
  float power = torch * .55 + flash * 9.; if (power <= 0.) { gl_Position = vec4(2., 2., 2., 1.); return; }
  float row = float((who.style >> 18) & 1) * uFemaleRow + uClip[c].x + clipU(c, who.phase) * uClip[c].y; vec3 j = filming || c == 20 ? texture2D(uAnim, vec2(39.5 / 40., (row + .5) / uAnimRows)).xyz + vec3(.03, .03, .04) : vec3(.02, 1.56, .22);
  j *= who.height; float yaw = who.yaw, cs = cos(yaw), sn = sin(yaw); vec3 world = vec3(cs * j.x + sn * j.z, j.y, cs * j.z - sn * j.x) + who.pos;
  vec3 to = normalize(cameraPosition - world); float facing = smoothstep(-.05, .75, dot(to, vec3(sn, 0., cs)));
  gl_Position = projectionMatrix * viewMatrix * vec4(world, 1.); float r = flash > .5 ? .22 : .055; float px = r * projectionMatrix[1][1] * uViewport.y * .5 / gl_Position.w; float drawn = max(px, 1.15);
  gl_Position.xy += position.xy * 2. * drawn / uViewport * gl_Position.w; vQ = position.xy; vGlow = (flash > .5 ? vec3(.92, .96, 1.) : vec3(1., .95, .86)) * power * facing * max(.10, (px / drawn) * (px / drawn));
  #include <logdepthbuf_vertex>
}`;
export const SPARK_FRAG = /* glsl */ `
precision highp float;
uniform float uLevel; varying vec2 vQ; varying vec3 vGlow;
#include <common>
#include <logdepthbuf_pars_fragment>
void main() {
  #include <logdepthbuf_fragment>
  float r = length(vQ); if (r > 1.) discard; float g = pow(1. - r, 2.2) * 1.6 + smoothstep(.32, .10, r) * 2.; gl_FragColor = vec4(vGlow * g * uLevel, 0.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
