import * as THREE from 'three';

/**
 * One lighting model for the whole night scene, injected into three's standard materials:
 *  - the "light field": a top-down map of floodlight irradiance over the whole circuit, so any object is lit by where it stands;
 *  - the nearest floodlight heads as real rectangles, so their reflections slide over the paint without any lag;
 *  - procedural asphalt that holds up from 30 cm to 300 m.
 */
export const LAMPS = 28;

/** Room for the 22 cars and the safety car. */
export const CARS = 23;

/** Rear lights whose reflection on the road is worked out. */
export const TAILS = 4;

/** Coloured light zones round the lap. */
export const GLOWS = 13;

export const shared = {
  uLightField: { value: null as THREE.Texture | null },
  /** min x, min z, 1 / width, 1 / depth */
  uLightRect: { value: new THREE.Vector4(0, 0, 1, 1) },
  /** xyz = lamp head, w = weight */
  uLampPos: { value: Array.from({ length: LAMPS }, () => new THREE.Vector4(0, -1000, 0, 0)) },
  /** xy = horizontal unit vector along the lamp bank, zw = horizontal unit vector the lamp faces */
  uLampDir: { value: Array.from({ length: LAMPS }, () => new THREE.Vector4(1, 0, 0, 1)) },
  uGrain: { value: null as THREE.Texture | null },
  /** World-space travel of the followed car during the shutter time, x and z: the road rushes past it by this much. */
  uRoadMotion: { value: new THREE.Vector2() },
  uTime: { value: 0 },
  /** 1 = normal night haze, 0 = none (map view from high above). */
  uHaze: { value: 1 },
  /** x = how much city colour lies on the road, y = how bright the fence under the lamps is next to the one opposite, z = fence brightness, w = shine of the road towards the horizon. Onboard cameras show more colour and darker fences than trackside ones. */
  uMood: { value: new THREE.Vector4(0.35, 0.45, 2.2, 1) },
  /** Seen from high up the road has no sheen left, and the helicopter's camera is set for the lit road, the brightest band in the picture. x = how far that goes (0 at the trackside), y = the light on the road it aims at. */
  uAerial: { value: new THREE.Vector2(0, 1.9) },
  /** How much brighter the boards opposite the lamps are than those below them. */
  uBoard: { value: 2.6 },
  /** Red lights at the back of the nearest cars, mirrored in the road: place and strength; heading in uTailDir. */
  uTail: { value: Array.from({ length: TAILS }, () => new THREE.Vector4(0, -1000, 0, 0)) },
  uTailDir: { value: Array.from({ length: TAILS }, () => new THREE.Vector2(0, 1)) },
  /** Coloured show light behind the fences: xyz = middle of a stand or fan zone, w = reach in metres. */
  uGlowPos: { value: Array.from({ length: GLOWS }, () => new THREE.Vector4(0, -1e4, 0, 1)) },
  uGlowCol: { value: Array.from({ length: GLOWS }, () => new THREE.Color(0, 0, 0)) },
  /** Opening of the lens and distance in focus, metres: thin wires out of focus melt into an even veil. */
  uLens: { value: new THREE.Vector2(0, 50) },
  uFlood: { value: new THREE.Color(1, 1, 1) },
  /** Luminous intensity of one lamp head, in units where the road's scene-linear radiance is albedo times light. Set from the lamp file. */
  uLampI: { value: 100 },
  /** Direction of the road, and the extra light on upright faces that look ahead and back along it. */
  uEnds: { value: new THREE.Vector4(0, 1, 0, 0) },
  /** Where every car stands: x, z, sin and cos of its yaw. */
  uCars: { value: Array.from({ length: CARS }, () => new THREE.Vector4(0, 1e5, 0, 1)) },
};

/** Seconds the shutter is open for the big picture; 0 = a frozen picture. */
export const film = { shutter: 0 };

/** Half size of a lamp head in metres. */
const HEAD = [0.21, 0.28];

/** Horizon colour shared by the sky, the haze and the far ground, so distance melts into the sky without a line. */
export const HAZE_GLSL = /* glsl */ `
vec3 horizonGlow(vec3 d) {
  float y = max(d.y, 0.0), around = 0.75 + 0.25 * sin(atan(d.z, d.x) * 2.0 + 0.7);
  // Broadcast footage: almost black overhead (sRGB 16 to 20), a faint warm-grey city glow close to the horizon.
  return mix(vec3(0.0085, 0.0085, 0.0095), vec3(0.0040, 0.0046, 0.0060), pow(y, 0.4)) + vec3(0.0100, 0.0082, 0.0072) * exp(-y * 9.0) * around;
}
uniform float uHaze;
vec3 haze(vec3 c, vec3 dir, float dist) { return mix(c, horizonGlow(vec3(dir.x, max(dir.y, 0.0), dir.z)), 1.0 - exp(-uHaze * max(0.0, dist - 60.0) / 4200.0)); }
`;

const COMMON_FRAG = /* glsl */ `
${HAZE_GLSL}
varying vec3 vWp;
uniform sampler2D uLightField;
uniform vec4 uLightRect;
uniform vec4 uLampPos[${LAMPS}];
uniform vec4 uLampDir[${LAMPS}];
uniform vec3 uFlood;
uniform float uLampI;
vec4 trackLightAt(vec3 p) {
  vec4 f = texture2D(uLightField, (p.xz - uLightRect.xy) * uLightRect.zw);
  float e = max(max(f.r, f.g), f.b);
  float ground = f.a / max(e, 1e-4);
  // Floodlights look down: nothing above the lamp heads is lit by them.
  float up = 1.0 - smoothstep(6.0, 15.0, p.y - ground);
  // Many lamps, bounced light and spill even the road out more than single cones would: lift the dim side, keep the average.
  return vec4(f.rgb * up * pow(max(e, 0.02), -0.6), ground);
}
`;

const ZONE_GLOW = /* glsl */ `
uniform vec4 uGlowPos[${GLOWS}]; uniform vec3 uGlowCol[${GLOWS}]; uniform vec4 uMood; uniform vec2 uAerial;
float aerial(float light) { return mix(1.0, clamp(uAerial.y / max(light, 0.05), 1.0, 8.0), uAerial.x); }
/** The same light where it falls on the road and the fence. */
vec3 zoneSpill(vec3 p) {
  vec3 c = vec3(0.0);
  for (int i = 0; i < ${GLOWS}; i++) { vec4 g = uGlowPos[i]; float r = length(p.xz - g.xz) / g.w; if (r < 1.0) { float k = 1.0 - r * r; c += uGlowCol[i] * k * k; } }
  return c * uMood.x;
}
/** Show light on scaffolding and stands: nothing at road level, full from fence height up. */
vec3 zoneGlow(vec3 p) {
  vec3 c = vec3(0.0);
  for (int i = 0; i < ${GLOWS}; i++) { vec4 g = uGlowPos[i]; vec3 d = p - g.xyz; float r = length(d.xz) / g.w; if (r < 1.0) c += uGlowCol[i] * (1.0 - r * r) * smoothstep(1.5, 6.0, d.y) * (1.0 - smoothstep(16.0, 34.0, d.y)); }
  return c;
}
`;

const LAMP_MIRROR = /* glsl */ `
uniform vec2 uRoadMotion;
// Reflection of the floodlight heads in smooth paint: each head is a small bright panel.
vec3 lampMirror(vec3 p, vec3 r, float rough) {
  float a = max(rough * rough, 0.0009);
  float sum = 0.0;
  for (int i = 0; i < ${LAMPS}; i++) {
    vec4 l = uLampPos[i];
    if (l.w <= 0.001) continue;
    vec3 d = l.xyz - p;
    float t = dot(d, r);
    if (t <= 0.0) continue;
    vec3 q = r * t - d;
    vec4 k = uLampDir[i];
    float facing = clamp(-(d.x * k.z + d.z * k.w) / length(d) * 1.6 + 0.35, 0.0, 1.0);
    vec2 e = vec2(abs(q.x * k.x + q.z * k.y), length(vec2(q.y, q.x * k.z + q.z * k.w)));
    // While the shutter is open the car drives past the lamp: the highlight is drawn out along the bank.
    vec2 h = vec2(${HEAD.map((v) => v.toFixed(2)).join(', ')}); float run = 0.5 * abs(dot(uRoadMotion, k.xy)), bright = h.x; h.x += run;
    vec2 blur = vec2(a * t * 1.3 + 0.06);
    vec2 box = clamp((h - e) / blur * 0.5 + 0.5, 0.0, 1.0);
    box = box * box * (3.0 - 2.0 * box);
    vec2 energy = vec2(bright, h.y) / (h + blur);
    sum += box.x * box.y * energy.x * energy.y * facing * l.w;
  }
  return uFlood * (sum * uLampI * ${(1 / (4 * HEAD[0] * HEAD[1])).toFixed(3)});
}
`;

/**
 * What a car sees of itself. The reflection probe holds the road and the city but no car, so without this a side panel mirrors bright asphalt
 * where the real one mirrors the car's own shadow, tyres and sidepods. Simple soft shapes in the car's frame (+Z ahead, +X left, y above the road),
 * sizes of a 2026 car: 3.4 m wheelbase, 1.9 m wide. Returns the share of the probe that is left along a ray; `soft` is the blur in metres per metre.
 */
const CAR_SEES_ITSELF = /* glsl */ `
uniform vec4 uCars[${CARS}];
uniform vec4 uEnds;
flat varying vec4 vCar;
vec3 toCar(vec3 v) { return vec3(v.x * vCar.w - v.z * vCar.z, v.y, v.x * vCar.z + v.z * vCar.w); }
float within(float v, float lo, float hi, float e) { return smoothstep(lo - e, lo + e, v) * (1.0 - smoothstep(hi - e, hi + e, v)); }
float groundInShadow(vec3 p, vec3 r, float soft) {
  if (r.y > -0.01) return 0.0;
  float t = max(p.y, 0.0) / -r.y; vec2 q = abs((p + r * t).xz - vec2(0.0, -0.1)) - vec2(0.80, 2.45);
  float away = length(max(q, 0.0)) + min(max(q.x, q.y), 0.0);
  return 1.0 - smoothstep(-0.25 - soft * t, 0.75 + soft * t, away);
}
float ownShade(vec3 p, vec3 r, float soft) {
  float left = 1.0 - 0.88 * groundInShadow(p, r, soft);
  // Tyres, as ellipsoids.
  vec3 k = vec3(2.0, 1.0, 1.0), rs = normalize(r * k);
  for (int i = 0; i < 4; i++) {
    vec3 d = (vec3(i < 2 ? 0.80 : 0.76, 0.35, i < 2 ? 1.70 : -1.70) * vec3((i & 1) == 0 ? 1.0 : -1.0, 1.0, 1.0) - p) * k; float b = dot(d, rs), far = length(d), e = 0.05 + soft * far;
    left *= 1.0 - 0.85 * (1.0 - smoothstep(0.38 - e, 0.38 + e, sqrt(max(0.0, far * far - b * b)))) * smoothstep(0.0, 0.2, b) * smoothstep(0.42, 0.6, far);
  }
  // Nose and body: where the ray crosses the car's middle.
  if (p.x * r.x < 0.0) { float t = -p.x / r.x, e = 0.06 + soft * t; vec3 q = p + r * t; left *= 1.0 - 0.85 * within(q.y, 0.06, q.z > 0.6 ? 0.58 : 0.85, e) * within(q.z, -2.3, 2.4, e + 0.1) * smoothstep(0.25, 0.5, abs(p.x)); }
  // Sidepods, seen from ahead.
  if (r.z < 0.0 && p.z > 0.5) { float t = (p.z - 0.45) / -r.z, e = 0.06 + soft * t; vec3 q = p + r * t; left *= 1.0 - 0.75 * within(q.y, 0.03, 0.66, e) * within(q.x, -0.76, 0.76, e) * smoothstep(0.5, 0.65, p.z); }
  return left;
}
`;

const LAMP_GLARE = /* glsl */ `
// Stretched glare of the floodlights on rough asphalt (GGX towards each lamp head).
vec3 lampGlare(vec3 p, vec3 n, vec3 v, float rough) {
  float a = rough * rough, a2 = a * a, nv = clamp(dot(n, v), 0.02, 1.0), sum = 0.0;
  for (int i = 0; i < ${LAMPS}; i++) {
    vec4 l = uLampPos[i];
    if (l.w <= 0.001) continue;
    vec3 d = l.xyz - p; float d2 = dot(d, d); vec3 L = d / sqrt(d2);
    float nl = dot(n, L); if (nl <= 0.0) continue;
    vec3 h = normalize(L + v);
    float nh = clamp(dot(n, h), 0.0, 1.0), q = nh * nh * (a2 - 1.0) + 1.0;
    float D = a2 / (3.14159 * q * q);
    float V = 0.5 / (nl * sqrt(nv * nv * (1.0 - a2) + a2) + nv * sqrt(nl * nl * (1.0 - a2) + a2));
    float F = 0.04 + 0.96 * pow(1.0 - clamp(dot(v, h), 0.0, 1.0), 5.0);
    sum += D * V * F * nl * l.w / (d2 + 12.0);
  }
  return uFlood * (sum * uLampI * 0.8);
}
`;

const TAIL_GLARE = /* glsl */ `
uniform vec4 uTail[${TAILS}]; uniform vec2 uTailDir[${TAILS}];
// The red light at the back of a car, drawn out towards the camera by the rough road (tsn_extended 560).
float tailRide = 0.0;
vec3 tailGlare(vec3 p, vec3 n, vec3 v, float rough) {
  float a = rough * rough, a2 = a * a, nv = clamp(dot(n, v), 0.02, 1.0), sum = 0.0, wash = 0.0;
  for (int i = 0; i < ${TAILS}; i++) {
    vec4 l = uTail[i]; if (l.w <= 0.001) continue; vec3 d = l.xyz - p; float d2 = dot(d, d); if (d2 > 900.0) continue; vec3 L = d / sqrt(d2); float nl = dot(n, L); if (nl <= 0.0) continue;
    float out_ = clamp(dot(L.xz, uTailDir[i]) * 1.2 + 0.25, 0.0, 1.0); vec3 h = normalize(L + v); float nh = clamp(dot(n, h), 0.0, 1.0), q = nh * nh * (a2 - 1.0) + 1.0;
    float V = 0.5 / (nl * sqrt(nv * nv * (1.0 - a2) + a2) + nv * sqrt(nl * nl * (1.0 - a2) + a2)), F = 0.04 + 0.96 * pow(1.0 - clamp(dot(v, h), 0.0, 1.0), 5.0);
    sum += a2 / (3.14159 * q * q) * V * F * nl * l.w * out_ / (d2 + 0.05); wash += nl * l.w * out_ / (d2 + 0.3);
  }
  return vec3(1.0, 0.035, 0.10) * (sum + wash * 0.05);
}
`;

const ROAD_PARS = /* glsl */ `
varying vec4 vRoad; varying float vS;
uniform sampler2D uGrain;
uniform vec2 uRoadMotion;
vec2 rot2(vec2 p, float c, float s) { return vec2(c * p.x - s * p.y, s * p.x + c * p.y); }
float h21(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
vec4 grainAt(vec2 uv, float scale) {
  // Smear the surface along the camera's travel, like a real shutter does.
  vec2 m = uRoadMotion * scale;
  float len = length(m);
  if (len < 0.004) return texture2D(uGrain, uv);
  vec4 c = vec4(0.0);
  for (int i = 0; i < 8; i++) c += texture2D(uGrain, uv + m * ((float(i) + 0.5) / 8.0 - 0.5));
  return c / 8.0;
}
`;

const ROAD_SURFACE = /* glsl */ `
  float roadDist = length(vViewPosition);
  vec4 gA = grainAt(vWp.xz * 1.62, 1.62);
  vec4 gB = grainAt(rot2(vWp.xz, 0.8, 0.6) * 0.71 + 0.37, 0.71);
  vec4 gC = texture2D(uGrain, rot2(vWp.xz, 0.6, -0.8) * 0.093);
  vec4 gD = texture2D(uGrain, vWp.xz * 0.0113 + 0.21);
  // Fades by size in the picture, not by distance: a long lens still sees the stones at 60 m.
  float nearFade = 1.0 - smoothstep(0.004, 0.045, fwidth(vRoad.x) + fwidth(vS) * 0.12);
  // Rubbered racing line: a broad, soft, slightly smoother band with streaks that run along the lap.
  float off = vRoad.x - vRoad.y;
  float streak = texture2D(uGrain, vec2(vRoad.x * 0.55, vS * 0.0065)).g * 0.6 + texture2D(uGrain, vec2(vRoad.x * 1.9 + 0.3, vS * 0.017)).g * 0.4;
  float line = exp(-off * off / 5.5);
  // The purpose-built part (last corner, main straight, pits, to turn 3) was laid in one go: smooth, darker and browner, no lanes, cracks or patches.
  // Everything else is public road. Colour measured on the straight in race2026_radio_rewind 520 s.
  float fresh = max(1.0 - smoothstep(500.0, 575.0, vS), smoothstep(5985.0, 6040.0, vS)), old = 1.0 - fresh;
  // Public road, not a race track: lanes laid at different times, seams between them, sealed cracks.
  float lane = vRoad.x / 3.66 + 0.5, laneId = floor(lane), seamD = abs(lane - floor(lane + 0.5)) * 3.66;
  float laneTone = 1.0 + (0.10 * old + 0.015) * (fract(sin(laneId * 12.99 + floor(vS / 210.0 + laneId * 0.37) * 4.1) * 437.5) - 0.5);
  float px = fwidth(vRoad.x) + 0.004;
  float seam = (1.0 - smoothstep(0.012, 0.014 + px, seamD)) * clamp(0.02 / px, 0.0, 1.0) * (0.25 + 0.75 * smoothstep(0.35, 0.65, texture2D(uGrain, vec2(laneId * 0.37, vS * 0.004)).g));
  float cn = (fract(lane + 0.27 * sin(laneId * 5.1)) - 0.5) * 3.66 + 1.5 * (texture2D(uGrain, vec2(laneId * 0.31, vS * 0.006)).g - 0.5) + 0.35 * (texture2D(uGrain, vec2(laneId * 0.17, vS * 0.041)).g - 0.5) + 0.10 * (gB.g - 0.5);
  float cw = length(vec2(dFdx(cn), dFdy(cn))) + 1e-4;
  float crack = (1.0 - smoothstep(0.010, 0.010 + cw * 1.4, abs(cn))) * clamp(0.018 / cw, 0.0, 1.0) * smoothstep(0.50, 0.62, texture2D(uGrain, vec2(laneId * 0.43 + 0.2, vS * 0.0047)).g) * (0.4 + 0.9 * gC.g);
  float rubber = clamp(vRoad.w * line * (0.55 + 0.9 * streak), 0.0, 1.0);
  rubber *= smoothstep(vRoad.z + 0.3, vRoad.z - 0.8, abs(vRoad.x));
  // What the footage shows on this street circuit: lane dashes painted over in black, trenches filled with newer asphalt, joints right across the road,
  // paired tyre bands into the braking zones and single skid marks that cross them.
  float lineId = floor(lane + 0.5), dashS = fract((vS + lineId * 3.1) / 12.2) * 12.2, ds = fwidth(vS) + 0.02;
  float blackout = (1.0 - smoothstep(0.24, 0.27 + px, seamD)) * smoothstep(0.0, 0.05 + ds, dashS) * (1.0 - smoothstep(2.5, 2.55 + ds, dashS)) * step(0.5, h21(vec2(lineId, floor(vS / 190.0)))) * clamp(0.5 / px, 0.0, 1.0);
  float dashId = floor((vS + lineId * 3.1) / 12.2); 
  // Only between lanes, never beside the edge line, only on the Strip, and most are worn away: a few faint ones here and there, not a row.
  blackout *= smoothstep(3900.0, 3990.0, vS) * (1.0 - smoothstep(5120.0, 5190.0, vS)) * smoothstep(2.2, 2.8, vRoad.z - abs(vRoad.x)) * step(0.62, h21(vec2(dashId, lineId + 11.0))) * (0.2 + 0.6 * h21(vec2(dashId, lineId + 23.0)));
  // Patches: uneven cells, start, length and width, rough edges, and whole stretches without any.
  float cellS = vS / 37.0 + 0.31 * sin(vS / 61.0 + laneId * 2.3), cid = floor(cellS); vec2 cellP = vec2(laneId, cid);
  float hp = h21(cellP + 3.0), h9 = h21(cellP + 9.0), plen = 1.2 + 24.0 * h9 * h9, uP = fract(cellS) * 37.0 - 1.0 - (34.0 - plen) * h21(cellP + 17.0);
  float wide = mix(0.45, 1.75, h21(cellP + 29.0)), midX = (h21(cellP + 41.0) - 0.5) * (3.5 - 2.0 * wide), rag = 0.10 * (gB.g - 0.5), ex = wide - abs((fract(lane) - 0.5) * 3.66 - midX) + rag;
  float inP = old * step(hp, 0.04 + 0.26 * smoothstep(0.42, 0.62, texture2D(uGrain, vec2(0.71, vS * 0.0011)).g)) * smoothstep(0.0, px, ex) * smoothstep(0.0, ds, uP + rag) * (1.0 - smoothstep(plen, plen + ds, uP + rag));
  float patchTone = mix(1.0, h21(cellP + 53.0) < 0.6 ? 0.78 + 0.14 * h9 : 1.10, inP);
  float jointId = floor(vS / 47.0 + 0.23 * sin(vS / 47.0)), joint = 1.0 + (0.12 * old + 0.02) * (h21(vec2(jointId, 5.0)) - 0.5);
  float braking = smoothstep(0.55, 0.85, vRoad.w), pair = exp(-pow(abs(off) - 0.80, 2.0) / 0.055), skid = 0.0;
  for (int j = 0; j < 3; j++) {
    float cs = vS / 58.0 + float(j) * 0.37, ci = floor(cs), us = fract(cs); vec2 hk = vec2(ci, float(j) * 7.0 + 1.0);
    float bend = (h21(hk + 2.0) - 0.5) * 5.0, x0 = vRoad.y + (h21(hk) - 0.5) * 7.0 + bend * (us - 0.5) + bend * 0.7 * us * us, dk = min(abs(vRoad.x - x0), abs(vRoad.x - x0 - 1.55));
    skid = max(skid, (1.0 - smoothstep(0.10, 0.19 + px, dk)) * smoothstep(0.02, 0.2, us) * smoothstep(0.98, 0.6, us) * step(0.45, h21(hk + 5.0)) * clamp(0.3 / px, 0.0, 1.0));
  }
  float marks = max(pair * (0.18 + 0.62 * braking) * (0.55 + 0.7 * streak), skid * (0.16 + 0.60 * braking) * (0.4 + 0.8 * gC.g) * (1.0 - 0.7 * fresh));
  // On the new surface the rubber lies in two broad soft bands with nothing sharp in them.
  float bands = (0.34 * exp(-pow(abs(off) - 0.95, 2.0) / 0.55) + 0.24 * line) * (0.7 + 0.6 * streak); marks = mix(marks, max(bands * (0.55 + 0.6 * braking), marks * 0.35), fresh);
  float mott = texture2D(uGrain, rot2(vWp.xz, 0.96, 0.28) * 0.33 + 0.11).g * 0.6 + texture2D(uGrain, vWp.xz * 0.127).g * 0.4;
  float speck = mix(gA.r, gB.r, 0.45);
  float stones = texture2D(uGrain, rot2(vWp.xz, 0.28, 0.96) * 0.47).r;
  float tone = (0.50 + 1.0 * mix(0.5, speck, 0.30 + 0.70 * nearFade)) * (0.88 + 0.24 * stones) * (1.0 + 0.60 * (mott - 0.5) * (1.0 - 0.72 * fresh)) * (0.95 + 0.10 * gC.g) * (0.94 + 0.12 * gD.g) * (0.95 + 0.10 * streak);
  tone *= laneTone * (0.90 + 0.20 * texture2D(uGrain, vec2(vRoad.x * 0.05 + 0.13, vS * 0.0021)).g) * (1.0 - 0.34 * seam * (old + 0.10)) * (1.0 - 0.42 * crack * old);
  tone *= patchTone * joint * (1.0 - 0.30 * blackout) * (1.0 - 0.52 * marks);
  diffuseColor.rgb = ROAD_BASE * tone * mix(1.0, 0.78, rubber) * mix(vec3(0.63, 0.605, 0.575), vec3(0.85, 0.79, 0.82), fresh);
  float roadRough = clamp(ROAD_ROUGH + 0.05 * (gC.g - 0.5) + 0.10 * (0.5 - speck) * nearFade - 0.15 * rubber - 0.12 * max(blackout, marks) + 0.10 * (mott - 0.5), 0.3, 1.0);
`;

const ROAD_NORMAL = /* glsl */ `
  {
    vec2 b = (gA.ba - 0.5) * 0.5 + (gB.ba - 0.5) * 0.45;
    vec2 w = (gC.ba - 0.5) * 0.05;
    vec3 nW = normalize(vec3(b.x * 0.75 * nearFade * (1.0 - 0.45 * rubber) + w.x, 1.0, b.y * 0.75 * nearFade * (1.0 - 0.45 * rubber) + w.y));
    vec3 upV = normalize((viewMatrix * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
    vec3 xV = normalize((viewMatrix * vec4(1.0, 0.0, 0.0, 0.0)).xyz);
    vec3 zV = normalize((viewMatrix * vec4(0.0, 0.0, 1.0, 0.0)).xyz);
    normal = normalize(normal + (xV * nW.x + zV * nW.z + upV * (nW.y - 1.0)));
  }
`;

export interface PatchOptions {
  /** Adds sharp reflections of the floodlight heads (paint, glass, wheels). */
  lamps?: boolean;
  /** Sponsor boards: the floodlights hang on one side and face the other, so the boards opposite them blaze and those below them stay dark. */
  board?: boolean;
  /** Wire mesh: melts into an even veil before its wires get finer than the pixels, or it sparkles whenever the camera pans. */
  fence?: boolean;
  /** Wires per metre of texture when the fence is modelled mesh with its own bulges (glTF extras `wires` on the material); 0 = flat sheet. */
  wires?: number;
  /** The fence's vertex colour carries two things (glTF extras `lamp`): red = lamp light on that side, 0.17 dark to 1 lit; green and blue = the panel's own shade. */
  lamp?: number;
  /** Scaffolding and stands behind the fence take the coloured show light. */
  glow?: number;
  /** Procedural asphalt; geometry needs an `aRoad` attribute. */
  road?: 'track' | 'pit' | 'runoff';
  /** Marks pixels that move with a car, so motion blur leaves them sharp; also darkens the underbody. */
  car?: boolean;
  /** Extra fragment code run after the emissive colour is known. */
  emissive?: string;
  emissivePars?: string;
  /** Tyre walls: share of a full turn made while the shutter is open; the lettering smears round the wheel by that much. */
  turn?: { value: number };
  uniforms?: Record<string, THREE.IUniform>;
  key?: string;
}

const patched = new WeakSet<THREE.Material>();
const LIGHTS = (() => {
  const chunk = THREE.ShaderChunk.lights_fragment_begin, at = chunk.indexOf('DirectionalLight directionalLight;');
  const call = 'RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );';
  const tail = chunk.slice(at)
    .replace('getDirectionalLightInfo( directionalLight, directLight );', 'getDirectionalLightInfo( directionalLight, directLight );\n directLight.color *= fieldLight.rgb; carShade.z = directLight.color.g;')
    .replace(call, `carShade.x += carShade.z; carShade.y += directLight.color.g;\n ${call}`);
  return 'vec3 carShade = vec3(1e-5, 1e-5, 0.0);\n' + chunk.slice(0, at) + tail;
})();

export function patchMaterial(material: THREE.Material, options: PatchOptions = {}) {
  if (patched.has(material) || !(material as THREE.MeshStandardMaterial).isMeshStandardMaterial) return material;
  patched.add(material);
  const m = material as THREE.MeshPhysicalMaterial;
  // The alpha channel tells the shutter blur what rides with the car (0) and what stands still (1): see-through car parts must not raise it.
  if (options.car && m.transparent) { m.blending = THREE.CustomBlending; m.blendSrc = THREE.SrcAlphaFactor; m.blendDst = THREE.OneMinusSrcAlphaFactor; m.blendSrcAlpha = THREE.ZeroFactor; m.blendDstAlpha = THREE.OneFactor; }
  const previous = m.onBeforeCompile.bind(m);
  m.onBeforeCompile = (shader, renderer) => {
    previous(shader, renderer);
    Object.assign(shader.uniforms, shared, options.uniforms);
    const road = options.road;
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', `#include <common>\nvarying vec3 vWp;\n${road ? 'attribute vec4 aRoad; attribute float aS; varying vec4 vRoad; varying float vS;' : ''}${options.car ? `uniform vec4 uCars[${CARS}]; flat varying vec4 vCar;` : ''}`)
      .replace('#include <project_vertex>', /* glsl */ `#include <project_vertex>
        {
          vec4 wpE = vec4(transformed, 1.0);
          #ifdef USE_BATCHING
            wpE = batchingMatrix * wpE;
          #endif
          #ifdef USE_INSTANCING
            wpE = instanceMatrix * wpE;
          #endif
          vWp = (modelMatrix * wpE).xyz;
          ${road ? 'vRoad = aRoad; vS = aS;' : ''}
          ${options.car ? /* glsl */ `// The car this part belongs to: the origin of every part lies inside its own car.
          vec2 homeE = modelMatrix[3].xz; float bestE = 1e12; vCar = uCars[0];
          for (int i = 0; i < ${CARS}; i++) { vec4 c = uCars[i]; vec2 d = homeE - c.xy; vec2 l = vec2(d.x * c.w - d.y * c.z, d.x * c.z + d.y * c.w); float m = l.x * l.x + l.y * l.y * 0.13; if (m < bestE) { bestE = m; vCar = c; } }` : ''}
        }`);
    let f = shader.fragmentShader.replace('#include <common>', `#include <common>\n${COMMON_FRAG}\n${options.lamps ? LAMP_MIRROR : ''}\n${options.car ? CAR_SEES_ITSELF : ''}\n${road ? LAMP_GLARE + TAIL_GLARE + ROAD_PARS : ''}\n${options.emissivePars ?? ''}`);
    f = f.replace('#include <lights_fragment_begin>', `vec4 fieldLight = trackLightAt(vWp);\n${LIGHTS}`);
    let after = '';
    if (options.lamps) {
      after += /* glsl */ `
        {
          vec3 viewW = normalize(cameraPosition - vWp);
          vec3 nW = transformDirectionByInverseViewMatrix(geometryNormal, viewMatrix);
          radiance += lampMirror(vWp, reflect(-viewW, nW), material.roughness);
          #ifdef USE_CLEARCOAT
            vec3 cW = transformDirectionByInverseViewMatrix(geometryClearcoatNormal, viewMatrix);
            clearcoatRadiance += lampMirror(vWp, reflect(-viewW, cW), material.clearcoatRoughness);
          #endif
        }`;
    }
    if (options.car) {
      after += /* glsl */ `
        {
          vec3 nW = transformDirectionByInverseViewMatrix(geometryNormal, viewMatrix);
          float high = smoothstep(0.02, 0.55, vWp.y - fieldLight.a);
          float occ = mix(1.0, mix(0.12, 1.0, high), clamp(0.55 - nW.y * 0.9, 0.0, 1.0));
          vec3 eyeC = toCar(normalize(vWp - cameraPosition)), nC = toCar(nW), pC = toCar(vec3(vWp.x - vCar.x, vWp.y - fieldLight.a, vWp.z - vCar.y));
          irradiance *= occ * (1.0 - 0.6 * groundInShadow(pC, normalize(nC - vec3(0.0, 0.6, 0.0)), 0.4) * clamp(0.6 - nC.y, 0.0, 1.0));
          float ends = dot(nW.xz, uEnds.xy); irradiance += fieldLight.rgb * (max(ends, 0.0) * uEnds.z + max(-ends, 0.0) * uEnds.w) * mix(0.35, 1.0, high);
          radiance *= ownShade(pC, reflect(eyeC, nC), 0.08 + 0.7 * material.roughness * material.roughness);
          #ifdef USE_CLEARCOAT
            clearcoatRadiance *= ownShade(pC, reflect(eyeC, toCar(transformDirectionByInverseViewMatrix(geometryClearcoatNormal, viewMatrix))), 0.08);
          #endif
        }`;
    }
    f = f.replace('#include <lights_fragment_maps>', `#include <lights_fragment_maps>\n${after}`);
    if (road) {
      const base = road === 'track' ? 'vec3(0.128, 0.127, 0.124)' : road === 'pit' ? 'vec3(0.165, 0.163, 0.158)' : 'vec3(0.140, 0.139, 0.135)';
      f = `#define ROAD_BASE ${base}\n#define ROAD_ROUGH ${road === 'track' ? '0.70' : '0.80'}\n` + f;
      f = f.replace('#include <map_fragment>', `#include <map_fragment>\n${ROAD_SURFACE}`)
        .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = roadRough;')
        .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n${ROAD_NORMAL}`)
        .replace('#include <lights_fragment_end>', /* glsl */ `#include <lights_fragment_end>
          {
            vec3 viewW = normalize(cameraPosition - vWp);
            vec3 nW = transformDirectionByInverseViewMatrix(normal, viewMatrix);
            // Close lamps one by one; the rest of the string as a soft gloss that grows towards the horizon, streaked by the polished wheel tracks.
            vec3 tail = tailGlare(vWp, normalize(mix(nW, vec3(0.0, 1.0, 0.0), 0.5)), viewW, 0.42); tailRide = smoothstep(0.004, 0.05, tail.r);
            float open = aerial(fieldLight.g); reflectedLight.directDiffuse *= open; reflectedLight.indirectDiffuse *= open;
            float graze = pow(1.0 - clamp(viewW.y, 0.0, 1.0), 6.0);
            reflectedLight.directSpecular = lampGlare(vWp, nW, viewW, roadRough) * clamp(fieldLight.r, 0.0, 1.0) * 0.18 * (0.55 + 0.9 * streak + 0.7 * marks) + uFlood * fieldLight.rgb * graze * 0.014 * uMood.w * (0.5 + 0.9 * streak + 0.8 * marks) + tail;
          }`);
    }
    if (options.board) f = f.replace('#include <lights_fragment_end>', /* glsl */ `#include <lights_fragment_end>
          {
            // Which way the nearest lamp head faces. Onboard footage, linear: boards opposite the lamps are three to eight times ours without this, boards below them equal.
            vec2 faces = vec2(0.0); float nearest = 1e9;
            for (int i = 0; i < ${LAMPS}; i++) { vec4 l = uLampPos[i]; if (l.w <= 0.001) continue; vec2 d = l.xz - vWp.xz; float d2 = dot(d, d); if (d2 < nearest) { nearest = d2; faces = uLampDir[i].zw; } }
            float opposite = smoothstep(0.25, 0.85, -dot(transformDirectionByInverseViewMatrix(normal, viewMatrix).xz, faces));
            float gain = 1.0 + uBoard * opposite;
            reflectedLight.directDiffuse *= gain; reflectedLight.indirectDiffuse *= gain;
          }`).replace('#include <common>', 'uniform float uBoard;\n#include <common>');
    if (options.fence) f = f.replace('#include <common>', '#include <common>\nuniform vec2 uLens;').replace('#include <map_fragment>', /* glsl */ `#include <map_fragment>
          {
            // Wires per pixel (20 a metre). Three pixels a wire is the finest a moving picture can show steadily.
            vec2 wires = fwidth(vMapUv) * ${(options.wires || 20).toFixed(1)}; float fine = max(smoothstep(0.10, 0.30, max(wires.x, wires.y)), smoothstep(0.003, 0.014, uLens.x * abs(1.0 - length(vWp - cameraPosition) / uLens.y)));
            diffuseColor.a = mix(diffuseColor.a, textureLod(map, vMapUv, 9.0).a * opacity, fine);
            // Seen along its length a mesh closes up: that is why the fences on television are solid silver walls and only open where the camera faces them.
            ${options.wires ? 'float facing = max(abs(dot(normalize(vNormal), normalize(vViewPosition))), 0.05);' : 'vec3 plane = normalize(cross(dFdx(vWp), dFdy(vWp))); float facing = max(abs(dot(plane, normalize(cameraPosition - vWp))), 0.05);'}
            diffuseColor.a = 1.0 - pow(1.0 - clamp(diffuseColor.a, 0.0, 0.98), mix(1.0, pow(1.0 / facing, 0.8), fine)); diffuseColor.a *= mix(1.0, 0.93, fine);
          }`).replace('#include <color_fragment>', /* glsl */ `
          #if defined( USE_COLOR ) || defined( USE_COLOR_ALPHA )
            // Round wires catch the lamps from every side, so the fence under the lamps is only somewhat darker than the one opposite.
            diffuseColor.rgb *= ${options.lamp ? 'vColor.g * mix(vColor.r, mix(0.67, 0.30, smoothstep(0.2, 0.9, vColor.r)), smoothstep(0.03, 0.6, uMood.y))' : 'mix(vColor.rgb, vec3(1.0), uMood.y)'} * uMood.z * mix(1.0, 2.0, uAerial.x) * vec3(0.93, 1.0, 1.09)${options.wires ? '' : ' * (0.84 + 0.16 * sin(vMapUv.x * 1.9 + 1.3 * sin(vMapUv.y * 2.3 + vMapUv.x * 0.37)) + 0.10 * sin(vMapUv.x * 5.3 - vMapUv.y * 3.1))'};
          #endif`);
if (options.glow || options.fence || road) {
      const light = options.glow ? `zoneGlow(vWp) * ${options.glow.toFixed(2)}` : options.fence ? options.lamp ? 'zoneSpill(vWp) * mix(0.32, 0.12, smoothstep(0.03, 0.6, uMood.y))' : 'zoneSpill(vWp) * 0.32' : road === 'pit' ? 'vec3(0.0)' : 'zoneSpill(vWp)';
      f = f.replace('#include <common>', `#include <common>\n${ZONE_GLOW}`).replace('#include <opaque_fragment>', `outgoingLight += diffuseColor.rgb * ${light};\n#include <opaque_fragment>`);
    }
    if (options.turn) {
      shader.uniforms.uTurn = options.turn;
      f = f.replace('#include <common>', '#include <common>\nuniform float uTurn;').replace('#include <map_fragment>', /* glsl */ `
        #ifdef USE_MAP
          if (uTurn < 0.004) { diffuseColor *= texture2D(map, vMapUv); } else {
            vec4 smear = vec4(0.0); float jit = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))); vec2 gx = dFdx(vMapUv), gy = dFdy(vMapUv); gx.x += uTurn / 14.0;
            for (int i = 0; i < 14; i++) smear += textureGrad(map, vMapUv + vec2(((float(i) + jit) / 14.0 - 0.5) * uTurn, 0.0), gx, gy);
            diffuseColor *= smear / 14.0; }
        #endif`);
    }
    if (options.emissive) f = f.replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>\n${options.emissive}`);
    f = f.replace('#include <opaque_fragment>', '{ vec3 eye = vWp - cameraPosition; float far = length(eye); outgoingLight = haze(outgoingLight, eye / far, far); }\n#include <opaque_fragment>');
    if (options.car) f = f.replace('#include <opaque_fragment>', '#include <opaque_fragment>\n#ifdef OPAQUE\n gl_FragColor.a = 0.0;\n#endif');
    // The only shadows on the road are the cars' own. They travel with the car, so the shutter blur must not smear them away.
    if (road) f = f.replace('#include <opaque_fragment>', '#include <opaque_fragment>\n#ifdef OPAQUE\n gl_FragColor.a = min(1.0 - smoothstep(0.03, 0.45, 1.0 - carShade.y / carShade.x), 1.0 - tailRide);\n#endif');
    shader.fragmentShader = f;
  };
  const key = `vegas|${options.lamps ? 1 : 0}|${options.road ?? ''}|${options.car ? 1 : 0}|${options.board ? 1 : 0}|${options.fence ? 1 : 0}-${options.wires ?? 0}-${options.lamp ?? 0}-${options.glow ?? 0}|${options.turn ? 1 : 0}|${options.key ?? ''}`;
  const previousKey = m.customProgramCacheKey.bind(m);
  m.customProgramCacheKey = () => previousKey() + key;
  m.needsUpdate = true;
  return material;
}

/**
 * City surfaces with their night light already baked in (unlit). They only need distance haze, at half strength because the bake has some,
 * and the facade trick: the map's alpha says where the lit windows are, and those ignore the wall shading in the vertex colours.
 */
export function patchUnlit(m: THREE.MeshBasicMaterial) {
  if (patched.has(m)) return; patched.add(m);
  const facade = m.name.startsWith('M_Fac') && !!m.map;
  m.onBeforeCompile = (shader) => {
    shader.uniforms.uHaze = shared.uHaze;
    shader.vertexShader = shader.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWp;').replace('#include <project_vertex>', `#include <project_vertex>
      { vec4 w = vec4(transformed, 1.0);
        #ifdef USE_INSTANCING
          w = instanceMatrix * w;
        #endif
        vWp = (modelMatrix * w).xyz; }`);
    let f = shader.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vWp;\n${HAZE_GLSL}`)
      .replace('#include <opaque_fragment>', '{ vec3 eye = vWp - cameraPosition; float far = length(eye); outgoingLight = haze(outgoingLight, eye / far, far * 0.5); }\n#include <opaque_fragment>');
    if (facade) f = f.replace('#include <color_fragment>', `
      #if defined( USE_COLOR ) || defined( USE_COLOR_ALPHA )
        diffuseColor.rgb *= mix(vColor.rgb, vec3(1.0), diffuseColor.a);
      #endif
      diffuseColor.a = 1.0;`);
    shader.fragmentShader = f;
  };
  m.customProgramCacheKey = () => `vegas-unlit|${facade ? 1 : 0}`;
}

/** Tiling stone-and-binder texture: r = stone brightness, g = soft clouds, ba = slope. */
export function makeGrainTexture(anisotropy: number, size = 512) {
  const rng = mulberry(7);
  const cells = 72, cell = size / cells;
  const px = new Float32Array(cells * cells), py = new Float32Array(cells * cells), pr = new Float32Array(cells * cells), pb = new Float32Array(cells * cells);
  for (let i = 0; i < cells * cells; i++) { px[i] = rng(); py[i] = rng(); pr[i] = 0.42 + rng() * 0.5; pb[i] = rng(); }
  const height = new Float32Array(size * size), tone = new Float32Array(size * size);
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
    const cx = Math.floor(x / cell), cy = Math.floor(y / cell);
    let h = 0, b = 0.28;
    for (let a = -1; a <= 1; a++) for (let c = -1; c <= 1; c++) {
      const ix = (cx + a + cells) % cells, iy = (cy + c + cells) % cells, i = iy * cells + ix;
      const dx = (cx + a + px[i]) - x / cell, dy = (cy + c + py[i]) - y / cell;
      const q = 1 - Math.sqrt(dx * dx * (1 + pb[i] * 0.7) + dy * dy * (1.7 - pb[i] * 0.7)) / pr[i];
      if (q > h) { h = q; b = 0.36 + pb[i] * 0.5; }
    }
    const i = y * size + x;
    height[i] = Math.min(1, h * 1.8); tone[i] = h > 0.12 ? b : 0.28;
  }
  const cloud = fbm(size, rng);
  const data = new Uint8Array(size * size * 4);
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
    const i = y * size + x, l = height[y * size + ((x + size - 1) % size)], r = height[y * size + ((x + 1) % size)];
    const u = height[((y + size - 1) % size) * size + x], d = height[((y + 1) % size) * size + x];
    data[i * 4] = Math.min(255, (tone[i] * 0.88 + rng() * 0.14) * 255);
    data[i * 4 + 1] = cloud[i] * 255;
    data[i * 4 + 2] = Math.max(0, Math.min(255, (0.5 + (l - r) * 0.42) * 255));
    data[i * 4 + 3] = Math.max(0, Math.min(255, (0.5 + (u - d) * 0.42) * 255));
  }
  const texture = new THREE.DataTexture(data, size, size, THREE.RGBAFormat);
  texture.wrapS = texture.wrapT = THREE.RepeatWrapping;
  texture.magFilter = THREE.LinearFilter; texture.minFilter = THREE.LinearMipmapLinearFilter;
  texture.generateMipmaps = true; texture.anisotropy = anisotropy; texture.needsUpdate = true;
  return texture;
}

function fbm(size: number, rng: () => number) {
  const out = new Float32Array(size * size);
  let amp = 0.5, total = 0;
  for (let f = 4; f <= 64; f *= 2) {
    const grid = Float32Array.from({ length: f * f }, rng);
    for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
      const gx = (x / size) * f, gy = (y / size) * f, ix = Math.floor(gx), iy = Math.floor(gy);
      let u = gx - ix, v = gy - iy; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v);
      const a = grid[(iy % f) * f + (ix % f)], b = grid[(iy % f) * f + ((ix + 1) % f)], c = grid[((iy + 1) % f) * f + (ix % f)], d = grid[((iy + 1) % f) * f + ((ix + 1) % f)];
      out[y * size + x] += amp * (a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v);
    }
    total += amp; amp *= 0.55;
  }
  let lo = 1, hi = 0;
  for (let i = 0; i < out.length; i++) { out[i] /= total; lo = Math.min(lo, out[i]); hi = Math.max(hi, out[i]); }
  for (let i = 0; i < out.length; i++) out[i] = (out[i] - lo) / (hi - lo);
  return out;
}

export function mulberry(seed: number) {
  let a = seed;
  return () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
