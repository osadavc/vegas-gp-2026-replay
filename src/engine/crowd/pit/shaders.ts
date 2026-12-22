/** Crew members, loose wheels and tools. The body, clothes and light code is the crowd's own. */
import { COMMON, DRESS, LIGHT, SKIN } from '../shaders';

const FOG_VERT = /* glsl */ `
  #include <logdepthbuf_vertex>
  #include <fog_vertex>`;
const PARS_VERT = /* glsl */ `
#include <common>
#include <fog_pars_vertex>
#include <logdepthbuf_pars_vertex>`;

export const CREW_VERT = /* glsl */ `
${COMMON}
${SKIN}
${DRESS}
attribute vec4 iAt;    // position, heading
attribute vec4 iPose;  // two rows of the motion texture, blend, height
attribute vec4 iCloth; // suit, trim, legs, helmet (24-bit colours)
attribute vec4 iLook;  // style bits, parts, gloves (-1 = bare hands), leg marking + 4 x kit number + 128 for one-piece overalls
attribute vec4 iLit;   // share of the floodlight, colour from behind (3 x 8 bits, 64 = 1), heading of the light, turn of head and shoulders
uniform float uFlood2;
varying vec3 vColor, vAccent, vNormal2, vView, vHair, vEmit; varying vec4 vTint; varying vec4 vCell, vRest; varying vec3 vMisc; varying float vSoft; varying vec4 vSuit;
${PARS_VERT}
void main() {
  int region = int(aKind.x + .5), part = int(aKind.y + .5), parts = int(iLook.y + .5), style = int(iLook.x + .5);
  if (((parts >> part) & 1) == 0) { gl_Position = vec4(2., 2., 2., 1.); return; }
  float code = mod(iLook.w, 128.), mark = mod(code, 4.), kit = floor(code / 4.); bool whole = iLook.w > 127.5, team = kit < 10.5;
  Person who = Person(iAt.xyz, iAt.w, iPose.w, .1, fract(iPose.w * 41.7), 1., 0, ivec3(0), parts, 0, style, iCloth);
  vec3 p = position + aHeavy * (whole ? .02 + .22 * fract(iPose.w * 97.3) : .06 + .5 * fract(iPose.w * 97.3)), n = aNormal.xyz; if (whole && region == 1) { p.xz *= mix(.80, .95, smoothstep(.94, 1.12, p.y)); p.y = max(p.y, .955); } // overalls have no jacket hem
  if (part == 1 && (parts & ((1 << 5) | (1 << 6) | (1 << 13) | (1 << 16))) != 0) { vec3 h = uHead[0]; p = mix(p, h + (p - h) * .84, smoothstep(h.y + .01, h.y + .05, p.y)); } // hair under a hat
  skin(0, iPose.xyy, iPose.z, 0., iLit.w * .72, iLit.w * .28, p, n);
  p *= who.height; float localY = p.y; vec3 world = turnY(p, who.yaw) + who.pos; vec3 N = turnY(n, who.yaw);
  int b = int((aSkin.z >= aSkin.w ? aSkin.x : aSkin.y) + .5); bool helmet = ((parts >> 13) & 1) == 1;
  vec3 skinC = skinTone((style >> 6) & 7), hairC = hairTone((style >> 19) & 7); vColor = dress(who, region, skinC, hairC); vAccent = region == 14 ? hairC : rgb24(iCloth.y); vHair = hairC;
  if (region == 0 && (b == 8 || b == 12) && iLook.z >= 0.) vColor = rgb24(iLook.z);      // gloves
  if (helmet && (region == 14 || region == 0) && (b == 3 || b == 4)) vColor = vec3(.03); // fireproof hood
  if (region == 6) vColor = vec3(.022); if (region == 13) vColor = vec3(.03);
  bool leg = region == 4 || region == 5; vSuit = vec4(!leg ? 0. : mark > 1.5 ? 2. : mark > .5 ? 1.2 - abs(position.y - .29) * 4. : 0., position.y, leg ? aNormal.z : 0., region >= 1 && region <= 5 ? 1. + kit + (whole ? 32. : 0.) : 0.);
  int design = style & 7, face = (style >> 3) & 7, cell = int(aKind.z + .5); if (helmet && cell == 3) cell = 0;
  vCell = cell == 0 ? vec4(0.) : cell == 3 ? vec4((float(face) + aUv.x) / 8., aUv.y, 3., 0.) : vec4((float(design) + aUv.x) / 8., (cell == 1 ? 2. : 1.) / 3. + aUv.y / 3., float(cell), 0.);
  vRest = vec4(position, region == 8 && (part == 13 || part == 16) ? 15. : region == 9 && part == 13 ? 16. : float(region)); if (region == 9 && part == 13) vColor = vec3(.012, .013, .016);
  int tint = int(iLit.y + .5); vTint = vec4(vec3(float((tint >> 16) & 255), float((tint >> 8) & 255), float(tint & 255)) / 64., uFlood2 * iLit.x);
  vEmit = vec3(0.); vSoft = 0.; vMisc = vec3(aNormal.w, mix(.35, 1., smoothstep(.0, 1.1, localY)), iLit.z); vNormal2 = N; vView = cameraPosition - world;
  vec4 mvPosition = viewMatrix * vec4(world, 1.); gl_Position = projectionMatrix * mvPosition; ${FOG_VERT}
}`;

/** Things people use: folding chairs, TV cameras, marshals' flags. */
export const GEAR_VERT = /* glsl */ `
precision highp float; precision highp sampler2D;
attribute vec3 aNrm, aCol; attribute float aTool, aFrame, aGlow;
attribute vec4 iAt;    // position, heading
attribute vec4 iPose;  // as for the crew; row -1 = stands on the ground by itself
attribute vec4 iKind;  // thing, wave of the flag 0..1 (-1 = rolled up), colour, share of the floodlight
uniform sampler2D uAnim; uniform float uAnimRows, uFlood2, uLightYaw, uTime; uniform vec3 uGarage;
varying vec3 vNormal2, vView, vRest, vKind, vCol; varying vec4 vTint; varying float vSoft;
${PARS_VERT}
vec4 fetch(int b, float row) { return texture2D(uAnim, vec2((float(b) + .5) / 40., (row + .5) / uAnimRows)); }
vec3 qrot(vec4 q, vec3 v) { vec3 t = 2. * cross(q.xyz, v); return v + q.w * t + cross(q.xyz, t); }
void main() {
  if (abs(aTool - iKind.x) > .5) { gl_Position = vec4(2., 2., 2., 1.); return; }
  vec3 p = position, n = aNrm; int k = int(iKind.z + .5); vec3 own = pow(vec3(float((k >> 16) & 255), float((k >> 8) & 255), float(k & 255)) / 255., vec3(2.2)); vCol = aCol.x < 0. ? own * .8 + .01 : aCol;
  if (aFrame > 1.5) { // cloth: trails behind the pole
    float x = position.x, y = position.y; if (iKind.y < 0.) { p = vec3(x * .05, .34 + y * .60, .02 + x * .03); n = vec3(0., 0., 1.); }
    else {
      float s = clamp(cos(iKind.y * 6.2831853) * 1.6, -1., 1.), w = x * 6. - uTime * 17.; vec3 dir = normalize(vec3(-s, -.30 * (1. - abs(s)) - .08, -.45));
      p = vec3(0., .44 + y * .56, 0.) + dir * x * .74 + vec3(0., .02 * sin(w * .7 + y * 3.), .09 * x * sin(w + y * 1.6)); n = normalize(cross(dir + vec3(0., 0., .55 * cos(w + y * 1.6) * x), vec3(0., 1., 0.)));
    }
  }
  if (iPose.x >= 0. && aFrame > .5) { vec4 q = fetch(38, iPose.x), q2 = fetch(38, iPose.y); vec3 j = mix(fetch(39, iPose.x).xyz, fetch(39, iPose.y).xyz, iPose.z); q = normalize(mix(q, dot(q, q2) < 0. ? -q2 : q2, iPose.z)); p = qrot(q, p) + j; n = qrot(q, n); }
  p *= iPose.x >= 0. ? iPose.w : 1.; float cy = cos(iAt.w), sy = sin(iAt.w); vec3 world = vec3(cy * p.x + sy * p.z, p.y, cy * p.z - sy * p.x) + iAt.xyz;
  vNormal2 = vec3(cy * n.x + sy * n.z, n.y, cy * n.z - sy * n.x); vRest = position; vKind = vec3(aGlow, k == 0xf4f4f4 ? 1. : 0., 1.); vSoft = 0.; vTint = vec4(uGarage * .5, uFlood2 * iKind.w); vView = cameraPosition - world;
  vec4 mvPosition = viewMatrix * vec4(world, 1.); gl_Position = projectionMatrix * mvPosition; ${FOG_VERT}
}`;
const PROP_LIGHT = /* glsl */ `
precision highp float;
varying vec3 vNormal2, vView, vRest, vKind; varying vec4 vTint;
#include <common>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
${LIGHT}
uniform float uLightYaw;`;
const OUT = /* glsl */ `
  gl_FragColor = vec4(col, 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  #include <fog_fragment>`;

export const GEAR_FRAG = /* glsl */ `
${PROP_LIGHT}
varying vec3 vCol;
void main() {
  #include <logdepthbuf_fragment>
  vec3 n = normalize(vNormal2), v = normalize(vView), c = vCol; if (!gl_FrontFacing) n = -n;
  if (vKind.x > 1.5 && vKind.y > .5) { vec2 q = vRest.xy * vec2(8., 6.), w = fwidth(q) + .001, e = clamp((abs(fract(q * .5) - .5) - .25) / w * 2., -.5, .5); c = mix(vec3(.02), c, .5 + 2. * e.x * e.y); } // chequered
  vec3 col = lightCrowd(c, n, v, uLightYaw, vTint, 1., 1.); if (vKind.x > 1.5) col += lightCrowd(c, -n, v, uLightYaw, vTint, 1., 1.) * .4; else if (vKind.x > .5) col = vec3(2.4, .04, .02); ${OUT}
}`;

export const WHEEL_VERT = /* glsl */ `
precision highp float;
attribute vec3 aNrm; attribute float aPart;
attribute vec4 iAt;   // position, heading
attribute vec4 iKind; // tilt (1 = flat on the ground), radius, width, compound
uniform float uFlood2; uniform vec3 uGarage;
varying vec3 vNormal2, vView, vRest, vKind; varying vec4 vTint; varying float vSoft;
${PARS_VERT}
void main() {
  float a = iKind.x * 1.5707963, c = cos(a), s = sin(a); vec3 p = position * vec3(iKind.y, iKind.y, iKind.z), n = normalize(aNrm / vec3(iKind.y, iKind.y, iKind.z));
  p = vec3(p.x, c * p.y - s * p.z, s * p.y + c * p.z); n = vec3(n.x, c * n.y - s * n.z, s * n.y + c * n.z); float cy = cos(iAt.w), sy = sin(iAt.w);
  vec3 world = vec3(cy * p.x + sy * p.z, p.y, cy * p.z - sy * p.x) + iAt.xyz; vNormal2 = vec3(cy * n.x + sy * n.z, n.y, cy * n.z - sy * n.x); vRest = position; vKind = vec3(aPart, iKind.w, p.y); vSoft = 0.; vTint = vec4(uGarage, uFlood2); vView = cameraPosition - world;
  vec4 mvPosition = viewMatrix * vec4(world, 1.); gl_Position = projectionMatrix * mvPosition; ${FOG_VERT}
}`;
export const WHEEL_FRAG = /* glsl */ `
${PROP_LIGHT}
uniform vec3 uCompound[5];
void main() {
  #include <logdepthbuf_fragment>
  float r = length(vRest.xy), a = atan(vRest.y, vRest.x); int part = int(vKind.x + .5); vec3 c = vec3(.013); float px = fwidth(r) + .002;
  if (part == 0 && vRest.z < -.35) { // outer sidewall: two coloured arcs with the maker's lettering between them
    float side = abs(sin(a)), arc = smoothstep(.36, .39, side), ring = smoothstep(.835 - px, .835, r) * (1. - smoothstep(.885, .885 + px, r));
    float letters = (1. - arc) * step(.30, fract(a * 9.)) * smoothstep(.76 - px, .76, r) * (1. - smoothstep(.875, .875 + px, r)) * step(side, .31);
    c = mix(c, uCompound[int(vKind.y + .5)], max(ring * arc, letters) * .92);
  } else if (part == 1) { float spoke = smoothstep(.42, .5, abs(fract(a * 1.5915494) - .5)); c = mix(vec3(.030), vec3(.012), spoke * smoothstep(.2, .3, r) * (1. - smoothstep(.55, .6, r))); if (r < .10) c = vec3(.30, .30, .32); else if (r > .62) c = vec3(.10); }
  else if (part == 2) c = vec3(.010);
  vec3 n = normalize(vNormal2); if (!gl_FrontFacing) n = -n; vec3 v = normalize(vView); vec3 col = lightCrowd(c, n, v, uLightYaw, vTint, 1., 1.) + vec3(.006) * pow(1. - max(0., dot(n, v)), 4.); ${OUT}
}`;

export const TOOL_VERT = /* glsl */ `
precision highp float; precision highp sampler2D;
attribute vec3 aNrm, aCol; attribute float aTool, aFrame, aGlow;
attribute vec4 iAt;    // position, heading
attribute vec4 iPose;  // as for the crew; the light has a fixed place and uses row -1
attribute vec4 iKind;  // tool, lift, red, green
uniform sampler2D uAnim; uniform float uAnimRows, uFlood2; uniform vec3 uGarage;
varying vec3 vNormal2, vView, vRest, vKind, vCol; varying vec4 vTint; varying float vSoft;
${PARS_VERT}
vec4 fetch(int b, float row) { return texture2D(uAnim, vec2((float(b) + .5) / 40., (row + .5) / uAnimRows)); }
vec3 qrot(vec4 q, vec3 v) { vec3 t = 2. * cross(q.xyz, v); return v + q.w * t + cross(q.xyz, t); }
void main() {
  if (abs(aTool - iKind.x) > .5) { gl_Position = vec4(2., 2., 2., 1.); return; }
  vec3 p = position, n = aNrm;
  if (iPose.x >= 0. && aFrame > .5 && aFrame < 1.5) {
    vec4 q = fetch(38, iPose.x), q2 = fetch(38, iPose.y); vec3 j = mix(fetch(39, iPose.x).xyz, fetch(39, iPose.y).xyz, iPose.z); q = normalize(mix(q, dot(q, q2) < 0. ? -q2 : q2, iPose.z));
    p = (aTool > .5 ? p : qrot(q, p)) + j; if (aTool < .5) { n = qrot(q, n); p.y = max(p.y, .02); }
  }
  if (aFrame > 1.5) p.y += iKind.y * .11;
  p *= iPose.x >= 0. ? iPose.w : 1.; float cy = cos(iAt.w), sy = sin(iAt.w); vec3 world = vec3(cy * p.x + sy * p.z, p.y, cy * p.z - sy * p.x) + iAt.xyz;
  vNormal2 = vec3(cy * n.x + sy * n.z, n.y, cy * n.z - sy * n.x); vRest = position; vCol = aCol; vKind = vec3(aGlow, iKind.z, iKind.w); vSoft = 0.; vTint = vec4(uGarage, uFlood2); vView = cameraPosition - world;
  vec4 mvPosition = viewMatrix * vec4(world, 1.); gl_Position = projectionMatrix * mvPosition; ${FOG_VERT}
}`;
export const TOOL_FRAG = /* glsl */ `
${PROP_LIGHT}
varying vec3 vCol;
void main() {
  #include <logdepthbuf_fragment>
  vec3 n = normalize(vNormal2), v = normalize(vView); vec3 col = lightCrowd(vCol, n, v, uLightYaw, vTint, 1., 1.); int lamp = int(vKind.x + .5);
  if (lamp == 1) col += vec3(3.2, .05, .03) * vKind.y; if (lamp == 2) col += vec3(.05, 2.8, .35) * vKind.z; ${OUT}
}`;

/** Soft dark patch under each person and wheel, so that they stand on the ground. Multiplies the picture; alpha stays untouched. */
export const SHADE_VERT = /* glsl */ `
precision highp float;
attribute vec4 iAt; attribute vec4 iKind; // position, heading | half length, half width, strength, -
varying vec2 vQ; varying float vK;
${PARS_VERT}
void main() {
  vec2 q = position.xy * iKind.xy; float cy = cos(iAt.w), sy = sin(iAt.w); vec3 world = vec3(cy * q.x + sy * q.y, .018, cy * q.y - sy * q.x) + iAt.xyz; vQ = position.xy; vK = iKind.z;
  vec4 mvPosition = viewMatrix * vec4(world, 1.); gl_Position = projectionMatrix * mvPosition; ${FOG_VERT}
}`;
export const SHADE_FRAG = /* glsl */ `
precision highp float; varying vec2 vQ; varying float vK;
#include <common>
#include <logdepthbuf_pars_fragment>
void main() {
  #include <logdepthbuf_fragment>
  float d = max(0., 1. - dot(vQ, vQ)); gl_FragColor = vec4(vec3(1. - vK * d * d), 1.);
}`;
