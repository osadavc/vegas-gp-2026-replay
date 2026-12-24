import * as THREE from 'three';
import type { Quality } from '../core/quality';

const TRI = new THREE.BufferGeometry();
TRI.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3));
TRI.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 2, 0, 0, 2], 2));
const VERT = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }';
const pass = (fragmentShader: string, uniforms: Record<string, THREE.IUniform>, defines: Record<string, string | number> = {}) =>
  new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader, uniforms, defines, depthTest: false, depthWrite: false, blending: THREE.NoBlending, toneMapped: false });

const BLOOM_LEVELS = 6;
/** How many cars may smear across the picture at once. */
export const MOVERS = 5;
/** Distance and place of a pixel from the depth buffer. planes = the two depth terms of the projection, tanHalf = half the picture's size one metre away. */
const VIEW = /* glsl */ `
  uniform sampler2D tDepth; uniform vec2 planes; uniform vec2 tanHalf;
  float metres(float z) {
    #ifdef REVERSED
      return min(planes.y / (z + planes.x), 14000.0);
    #else
      return min(planes.y / (z * 2.0 - 1.0 + planes.x), 14000.0);
    #endif
  }
  vec3 point(vec2 uv, float far) { return vec3((uv * 2.0 - 1.0) * tanHalf, -1.0) * far; }`;

/** HDR scene -> corner shading, air and smoke -> lens and shutter -> bloom -> filmic grade -> edge smoothing and television signal. */
export class Pipeline {
  readonly scene: THREE.WebGLRenderTarget;
  private blurred: THREE.WebGLRenderTarget;
  private ldr: THREE.WebGLRenderTarget;
  private held: THREE.WebGLRenderTarget;
  private down: THREE.WebGLRenderTarget[] = [];
  private up: THREE.WebGLRenderTarget[] = [];
  private mesh = new THREE.Mesh(TRI);
  private stage = new THREE.Scene();
  private camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  private width = 1; private height = 1;
  private dissolve = 0;
  get dissolving() { return this.dissolve > 0; }
  exposure = 1;
  /** How far the camera opens up the shadows (0 on the car, more trackside). */
  shadows = 0;
  /** Camera white balance: trackside cameras are a little warm, the on-car ones neutral. */
  readonly white = new THREE.Color(1, 1, 1);
  visor = false;

  /** Half size: r = light that corners and gaps still get, g = distance along the view in metres. */
  private mShade = pass(/* glsl */ `
    ${VIEW}
    varying vec2 vUv; uniform vec2 size; uniform float on;
    vec3 at(ivec2 p) { p = clamp(p, ivec2(0), ivec2(size) - 1); return point((vec2(p) + 0.5) / size, metres(texelFetch(tDepth, p * 2, 0).r)); }
    float ign(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(0.06711056, 0.00583715)))); }
    void main() {
      ivec2 p = ivec2(gl_FragCoord.xy); vec3 c = at(p); float far = -c.z;
      gl_FragColor = vec4(1.0, far, 0.0, 1.0); if (on < 0.5 || far > 420.0) return;
      float reach = min(REACH / far / (2.0 * tanHalf.y) * size.y, 34.0); if (reach < 1.5) return;
      vec3 l = at(p - ivec2(1, 0)), r = at(p + ivec2(1, 0)), d = at(p - ivec2(0, 1)), u = at(p + ivec2(0, 1));
      vec3 dx = abs(l.z - c.z) < abs(r.z - c.z) ? c - l : r - c, dy = abs(d.z - c.z) < abs(u.z - c.z) ? c - d : u - c, n = normalize(cross(dx, dy));
      float turn = ign(gl_FragCoord.xy), start = fract(turn * 7.31), sum = 0.0;
      for (int i = 0; i < 4; i++) {
        float a = (float(i) + turn) * 0.7853982; vec2 e = vec2(cos(a), sin(a));
        for (int j = 0; j < 3; j++) {
          vec2 o = e * reach * (float(j) + 0.35 + 0.65 * start) / 3.0; 
          vec3 v = at(p + ivec2(o)) - c, w = at(p - ivec2(o)) - c; float a2 = dot(v, v), b2 = dot(w, w);
          sum += max(0.0, dot(v, n) * inversesqrt(a2 + 1e-5) - 0.10) * max(0.0, 1.0 - a2 / (REACH * REACH)) + max(0.0, dot(w, n) * inversesqrt(b2 + 1e-5) - 0.10) * max(0.0, 1.0 - b2 / (REACH * REACH));
        }
      }
      gl_FragColor.r = clamp(1.0 - sum / 24.0 * 2.3, 0.0, 1.0) * (1.0 - smoothstep(300.0, 420.0, far)) + smoothstep(300.0, 420.0, far);
    }`, { tDepth: { value: null }, tanHalf: { value: new THREE.Vector2() }, planes: { value: new THREE.Vector2() }, size: { value: new THREE.Vector2() }, on: { value: 1 } }, { REACH: 1.1 });

  /** Evens the grain of the shading out, without crossing the outlines of things. */
  private mSmooth = pass(/* glsl */ `
    uniform sampler2D t;
    void main() {
      ivec2 p = ivec2(gl_FragCoord.xy), top = textureSize(t, 0) - 1; vec2 c = texelFetch(t, p, 0).rg; float sum = 0.0, w = 0.0;
      for (int y = -1; y < 3; y++) for (int x = -1; x < 3; x++) { vec2 q = texelFetch(t, clamp(p + ivec2(x, y), ivec2(0), top), 0).rg; float k = max(0.0, 1.0 - abs(q.y - c.y) / (0.04 * c.y + 0.05)); sum += q.x * k; w += k; }
      gl_FragColor = vec4(w > 0.0 ? sum / w : c.x, c.y, 0.0, 1.0);
    }`, { t: { value: null } });

  /**
   * The air over the track, half size: light it adds (already multiplied by its thickness) and optical thickness in alpha; dust and smoke are drawn on top (render/smoke.ts).
   * Marched through the baked light field, so the air glows only where lamps shine.
   */
  private mMist = pass(/* glsl */ `
    varying vec2 vUv; uniform sampler2D tShade; uniform vec2 tanHalf; uniform mat4 toWorld; uniform sampler2D field; uniform vec4 rect; uniform float thick; uniform float glow; uniform float base; uniform float ground;
    void main() {
      vec3 view = vec3((vUv * 2.0 - 1.0) * tanHalf, -1.0) * texelFetch(tShade, ivec2(gl_FragCoord.xy), 0).g;
      float dist = min(length(view), 900.0); vec3 dir = normalize((toWorld * vec4(normalize(view), 0.0)).xyz), eye = toWorld[3].xyz;
      vec3 light = vec3(0.0); float through = 1.0, from = 0.0, sum = 0.0;
      for (int i = 0; i < STEPS; i++) {
        float u = float(i + 1) / float(STEPS), to = dist * u * u, mid = (from + to) * 0.5; vec3 p = eye + dir * mid;
        float high = p.y - ground, air = thick * exp(-max(high, 0.0) / 7.0) * (to - from), keep = exp(-air); vec4 f = texture2D(field, (p.xz - rect.xy) * rect.zw);
        light += through * (1.0 - keep) * (f.rgb * pow(max(max(max(f.r, f.g), f.b), 0.02), -0.6) * glow * vec3(0.96, 1.0, 1.10) + base * vec3(0.95, 1.0, 1.15)); through *= keep; sum += air; from = to;
      }
      gl_FragColor = vec4(light * (sum > 1e-4 ? sum / (1.0 - exp(-sum)) : 1.0), sum);
    }`, { tShade: { value: null }, tanHalf: { value: new THREE.Vector2() }, toWorld: { value: new THREE.Matrix4() }, field: { value: null }, rect: { value: new THREE.Vector4() }, thick: { value: 0 }, glow: { value: 0.12 }, base: { value: 0.0036 }, ground: { value: 0 } }, { STEPS: 8 });
  /** Drawn over the finished exposure: each streak is already the path during the shutter. */
  sparks: { scene: THREE.Scene; count: number; bind(depth: THREE.Texture, width: number, height: number, before: THREE.Matrix4, shutter: number, keep: number): void } | null = null;
  readonly exposed = { before: new THREE.Matrix4(), shutter: 0.01, keep: 0.5 };
  /** Set by the engine every frame: thickness per metre, glow of the lit air, light in unlit air, lens veil, height of the road. */
  readonly mist = { thick: 0, glow: 0.12, base: 0.0036, veil: 0, ground: 0, field: null as THREE.Texture | null, rect: new THREE.Vector4() };
  /** Drawn into the air after the mist: dust and smoke. */
  smoke: { scene: THREE.Scene; count: number; bind(depth: THREE.Texture, width: number, height: number): void } | null = null;
  private shade: THREE.WebGLRenderTarget; private even: THREE.WebGLRenderTarget; private air: THREE.WebGLRenderTarget; private misty: THREE.WebGLRenderTarget;

  /** Picture, shading and air put together. */
  private mMerge = pass(/* glsl */ `
    ${VIEW}
    varying vec2 vUv; uniform sampler2D tColor; uniform sampler2D tShade; uniform sampler2D tAir; uniform float ao; uniform float veil;
    void main() {
      vec4 c = texture2D(tColor, vUv); float far = metres(texture2D(tDepth, vUv).r);
      vec2 size = vec2(textureSize(tShade, 0)), h = vUv * size - 0.25; ivec2 b = ivec2(floor(h)), top = ivec2(size) - 1; vec2 f = h - vec2(b);
      vec4 air = vec4(0.0); float open = 0.0, sum = 0.0;
      for (int i = 0; i < 4; i++) {
        ivec2 o = ivec2(i & 1, i >> 1), q = clamp(b + o, ivec2(0), top); vec2 s = texelFetch(tShade, q, 0).rg;
        float w = (o.x == 1 ? f.x : 1.0 - f.x) * (o.y == 1 ? f.y : 1.0 - f.y) + 0.01; w /= 0.004 + abs(s.g - far) / far;
        air += texelFetch(tAir, q, 0) * w; open += s.r * w; sum += w;
      }
      air /= sum; open /= sum;
      // Lamps, screens and lit signs shine by themselves: corners do not darken them.
      open = mix(1.0, open, ao * (1.0 - smoothstep(0.7, 1.6, max(c.r, max(c.g, c.b)))));
      float keep = exp(-air.a);
      gl_FragColor = vec4(c.rgb * open * keep + air.rgb * (air.a > 1e-4 ? (1.0 - keep) / air.a : 1.0) + veil * vec3(0.95, 1.0, 1.12), c.a);
    }`, { tColor: { value: null }, tDepth: { value: null }, tShade: { value: null }, tAir: { value: null }, tanHalf: { value: new THREE.Vector2() }, planes: { value: new THREE.Vector2() }, ao: { value: 1 }, veil: { value: 0 } });

  /** Things much nearer than the car in focus (the top of a wall, a post, a fence beside the lens) spread over their neighbours. Quarter size, two steps. */
  private mNear = pass(/* glsl */ `
    ${VIEW}
    varying vec2 vUv; uniform sampler2D t; uniform vec2 px; uniform float lens; uniform float focus;
    void main() {
      vec3 c = vec3(0.0); float w = 0.0, r = 0.0;
      for (int i = 0; i < 4; i++) { vec2 uv = vUv + (vec2(i & 1, i >> 1) - 0.5) * px * 2.0; float far = metres(texture2D(tDepth, uv).r), k = min(lens * max(0.0, 1.0 / far - 1.0 / focus), MOST), on = smoothstep(0.002, 0.004, k); c += min(texture2D(t, uv).rgb, vec3(12.0)) * on; w += on; r += k * on; }
      gl_FragColor = vec4(c / max(w, 1e-3), r / 4.0);
    }`, { t: { value: null }, tDepth: { value: null }, tanHalf: { value: new THREE.Vector2() }, planes: { value: new THREE.Vector2() }, px: { value: new THREE.Vector2() }, lens: { value: 0 }, focus: { value: 50 } }, { MOST: 0.055 });
  private mSpread = pass(/* glsl */ `
    varying vec2 vUv; uniform sampler2D t; uniform float aspect;
    float ign(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(0.06711056, 0.00583715)))); }
    void main() {
      vec4 sum = vec4(0.0), own = texture2D(t, vUv); float turn = ign(gl_FragCoord.xy) * 6.2831853, reach = own.a;
      // First look how far the blur of anything nearby gets, then spend all samples inside that circle.
      for (int i = 0; i < 16; i++) { float r = sqrt((float(i) + 0.5) / 16.0) * MOST, a = float(i) * 2.3999632 + turn, s = texture2D(t, vUv + vec2(cos(a) / aspect, sin(a)) * r).a; if (s > r - 0.004) reach = max(reach, s); }
      if (reach < 0.0015) { gl_FragColor = vec4(0.0); return; }
      for (int i = 0; i < 28; i++) {
        float r = sqrt((float(i) + 0.5) / 28.0) * reach, a = float(i) * 2.3999632 + turn; vec4 s = texture2D(t, vUv + vec2(cos(a) / aspect, sin(a)) * r);
        float k = smoothstep(r - 0.004, r + 0.002, s.a) * step(0.0015, s.a) * min(reach * reach / max(s.a * s.a, 1e-6), 8.0); sum += vec4(s.rgb, 1.0) * k;
      }
      sum /= 28.0; gl_FragColor = sum / max(1.0, sum.a);
    }`, { t: { value: null }, aspect: { value: 1.6 } }, { MOST: 0.055 });
  private near: THREE.WebGLRenderTarget[] = [];

  /**
   * The lens and the shutter: streaks along the camera's own movement, softness in front of and behind the car in focus, and the smear of cars that cross the picture.
   * Alpha of the picture: 0 rides with a car, 1 stands still; in between are the cars' shadows on the road.
   */
  private mLens = pass(/* glsl */ `
    ${VIEW}
    varying vec2 vUv; uniform sampler2D tColor; uniform sampler2D tShade; uniform sampler2D tNear; uniform float near; uniform mat4 toPrev; uniform float moving; uniform vec2 maxVel; uniform float lens; uniform float focus; uniform float aspect; uniform float most; uniform vec2 px; uniform float samples;
    uniform int cars; uniform vec4 carBox[CARS]; uniform vec4 carRun[CARS];
    float ign(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(0.06711056, 0.00583715)))); }
    vec4 pixel(vec2 uv) { ivec2 s = textureSize(tColor, 0); return texelFetch(tColor, clamp(ivec2(uv * vec2(s)), ivec2(0), s - 1), 0); }
    vec2 velocity(vec3 view) {
      vec4 p = toPrev * vec4(view, 1.0); if (p.w <= 0.0) return vec2(0.0);
      vec2 d = vUv - (p.xy / p.w * 0.5 + 0.5); float k = length(d / maxVel); return k > 1.0 ? d / k : d;
    }
    void main() {
      vec4 c = texture2D(tColor, vUv); float far = metres(texture2D(tDepth, vUv).r), still = smoothstep(0.15, 0.8, c.a), j = ign(gl_FragCoord.xy);
      vec2 v = moving > 0.5 && still > 0.01 ? velocity(point(vUv, far)) : vec2(0.0);
      float soft = min(lens * abs(1.0 / far - 1.0 / focus), most); soft = max(0.0, soft - 0.35 * px.y);
      float run = length(v / px), wide = soft / px.y; vec3 o = c.rgb;
      if (run > 0.6 || wide > 0.4) {
        // Along the streak and over the lens opening at once: every step takes its own place on the disc.
        int n = int(clamp(max(run / 2.6, wide * 2.2), 5.0, samples)); vec3 sum = c.rgb; float w = 1.0, turn = j * 6.2831853;
        for (int i = 0; i < n; i++) {
          float u = (float(i) + j) / float(n), a = float(i) * 2.3999632 + turn, r = soft * sqrt((float(i) + 0.5) / float(n));
          // Whole pixels only: a blend of two would let a thousandth of a brake light slip into the road.
          vec4 q = pixel(vUv + v * (u - 0.5) + vec2(cos(a) / aspect, sin(a)) * r);
          // What stands still never picks up a car, or cars would grow halos. Edge pixels that share a car's lamp count as car. One tiny bright pixel must not turn into a comb of dots.
          float k = still > 0.0 ? step(0.97, q.a) : 1.0; sum += min(q.rgb, vec3(24.0)) * k; w += k;
        }
        o = sum / w; if (run <= 0.6) still = 1.0;
        o = mix(c.rgb, o, wide > 0.4 ? max(still, smoothstep(0.4, 1.2, wide)) : still);
      }
      for (int m = 0; m < cars; m++) {
        vec4 b = carBox[m], r = carRun[m]; vec2 e = abs(vUv - b.xy) - b.zw - abs(r.xy) * 0.5; if (max(e.x, e.y) > 0.0) continue;
        vec3 mid = point(b.xy, r.z), car = vec3(0.0), rest = vec3(0.0); float in_ = 0.0, out_ = 0.0; int n = int(clamp(length(r.xy / px) / 2.2, 5.0, 28.0));
        for (int i = 0; i < n; i++) {
          vec2 uv = vUv + r.xy * ((float(i) + j) / float(n) - 0.5); vec4 q = pixel(uv); float d = texture2D(tShade, uv).g;
          float k = (1.0 - smoothstep(0.3, 0.6, q.a)) * (1.0 - smoothstep(3.1, 3.6, distance(point(uv, d), mid))); car += min(q.rgb, vec3(12.0)) * k; in_ += k; rest += q.rgb * (1.0 - k); out_ += 1.0 - k;
        }
        if (in_ < 0.01) continue;
        bool own = c.a < 0.5 && distance(point(vUv, far), mid) < 3.4; vec3 back = own ? (out_ > 0.01 ? rest / out_ : car / in_) : o; o = mix(back, car / in_, in_ / float(n));
      }
      if (near > 0.5) { vec2 q = px * 3.0; vec4 b = (texture2D(tNear, vUv + q) + texture2D(tNear, vUv - q) + texture2D(tNear, vUv + vec2(q.x, -q.y)) + texture2D(tNear, vUv + vec2(-q.x, q.y))) * 0.25; o = o * (1.0 - b.a) + b.rgb; }
      gl_FragColor = vec4(o, 1.0);
    }`, { tColor: { value: null }, tDepth: { value: null }, tShade: { value: null }, tNear: { value: null }, near: { value: 0 }, tanHalf: { value: new THREE.Vector2() }, planes: { value: new THREE.Vector2() }, toPrev: { value: new THREE.Matrix4() }, moving: { value: 0 }, maxVel: { value: new THREE.Vector2(0.13, 0.2) }, lens: { value: 0 }, focus: { value: 50 }, aspect: { value: 1.6 }, most: { value: 0.012 }, px: { value: new THREE.Vector2() }, samples: { value: 28 },
    cars: { value: 0 }, carBox: { value: Array.from({ length: MOVERS }, () => new THREE.Vector4()) }, carRun: { value: Array.from({ length: MOVERS }, () => new THREE.Vector4()) } }, { CARS: MOVERS });
  /** The lens in use: width of its opening and distance in focus in metres, both set every frame. An opening of 0 is a small sensor with everything sharp. */
  readonly lens = { opening: 0, focus: 50 };
  /** Cars that cross the picture: middle and half size on screen (0 to 1), travel during the shutter, distance. */
  readonly movers: { x: number; y: number; w: number; h: number; dx: number; dy: number; far: number }[] = [];
  /** What the camera and the transmission do to the picture. */
  readonly look = { grain: 1, soft: 0.3, detail: 0.3, halo: 0.05, fringe: 0, bloom: 0.17 };
  /** Switched off one after the other by the engine when frames are late. */
  readonly spend = { ao: true, focus: true, samples: 28, smoke: true };

  private mDown = pass(/* glsl */ `
    varying vec2 vUv; uniform sampler2D t; uniform vec2 px; uniform float first;
    vec3 s(vec2 o) { return min(texture2D(t, vUv + o * px).rgb, vec3(64.0)); }
    float k(vec3 c) { return first > 0.5 ? 1.0 / (1.0 + max(c.r, max(c.g, c.b))) : 1.0; }
    void main() {
      vec3 a = s(vec2(-1., -1.)), b = s(vec2(1., -1.)), c = s(vec2(-1., 1.)), d = s(vec2(1., 1.));
      vec3 e = s(vec2(-2., -2.)), f = s(vec2(0., -2.)), g = s(vec2(2., -2.)), h = s(vec2(-2., 0.)), i = s(vec2(0.)), j = s(vec2(2., 0.)), l = s(vec2(-2., 2.)), m = s(vec2(0., 2.)), n = s(vec2(2., 2.));
      vec3 g0 = (a + b + c + d) * .25, g1 = (e + f + h + i) * .25, g2 = (f + g + i + j) * .25, g3 = (h + i + l + m) * .25, g4 = (i + j + m + n) * .25;
      float w0 = .5 * k(g0), w1 = .125 * k(g1), w2 = .125 * k(g2), w3 = .125 * k(g3), w4 = .125 * k(g4);
      vec3 o = (g0 * w0 + g1 * w1 + g2 * w2 + g3 * w3 + g4 * w4) / (w0 + w1 + w2 + w3 + w4);
      if (first > 0.5) { float q = max(o.r, max(o.g, o.b)); float soft = clamp(q - 0.9, 0.0, 1.2); o *= max(q - 1.5, soft * soft / 4.8) / max(q, 1e-4); }
      gl_FragColor = vec4(o, 1.0);
    }`, { t: { value: null }, px: { value: new THREE.Vector2() }, first: { value: 0 } });

  private mUp = pass(/* glsl */ `
    varying vec2 vUv; uniform sampler2D t; uniform sampler2D base; uniform vec2 px; uniform float mixIn;
    void main() {
      vec3 o = texture2D(t, vUv).rgb * 4.0;
      o += (texture2D(t, vUv + vec2(px.x, 0.)).rgb + texture2D(t, vUv - vec2(px.x, 0.)).rgb + texture2D(t, vUv + vec2(0., px.y)).rgb + texture2D(t, vUv - vec2(0., px.y)).rgb) * 2.0;
      o += texture2D(t, vUv + px).rgb + texture2D(t, vUv - px).rgb + texture2D(t, vUv + vec2(px.x, -px.y)).rgb + texture2D(t, vUv + vec2(-px.x, px.y)).rgb;
      gl_FragColor = vec4(mix(texture2D(base, vUv).rgb, o / 16.0, mixIn), 1.0);
    }`, { t: { value: null }, base: { value: null }, px: { value: new THREE.Vector2() }, mixIn: { value: 0.6 } });

  private mGrade = pass(/* glsl */ `
    varying vec2 vUv; uniform sampler2D tColor; uniform sampler2D tBloom; uniform sampler2D tHalo; uniform float halo; uniform float fringe; uniform float exposure; uniform float bloom; uniform float visor; uniform float aspect; uniform vec3 white; uniform float shadows; uniform float solid;
    // Fixed scale (docs/CONTRACTS.md, "Light reference"): asphalt 0.20 shows as about 125 of 255, sky 0.005 as about 22, LED boards 1.5 to 3 as 215 to 240.
    // Long soft shoulder and open shadows, like the broadcast cameras; a blend of per-channel and hue-preserving mapping keeps neon coloured.
    vec3 curve(vec3 x) { return clamp(x * (1.0 + x / 30.0) / (1.0 + x), 0.0, 1.0); }
    vec3 film(vec3 c) {
      c *= 1.27;
      float p = max(c.r, max(c.g, c.b));
      vec3 per = curve(c);
      float q = curve(vec3(p)).x;
      vec3 hue = c / max(p, 1e-4) * q;
      hue = mix(hue, vec3(q), smoothstep(1.2, 14.0, p) * 0.75);
      return mix(per, hue, 0.45);
    }
    void main() {
      vec3 c = texture2D(tColor, vUv).rgb;
      // Small wide lenses split colours a little towards the corners.
      if (fringe > 0.0) { vec2 q = vUv - 0.5, k = q * dot(q, q) * fringe; c.r = texture2D(tColor, vUv - k).r; c.b = texture2D(tColor, vUv + k).b; }
      c = max(c, vec3(0.0));
      // Light that scatters inside the lens: a wide soft veil, and a tight warm ring round lamps and screens.
      c += texture2D(tBloom, vUv).rgb * bloom + texture2D(tHalo, vUv).rgb * halo * vec3(1.0, 0.62, 0.42);
      if (visor > 0.5) {
        // Real helmet camera: a small lens behind the visor. Soft picture, light smeared down the tear-offs, padding out of focus at the edge.
        vec2 q = vUv - 0.5; float edge = dot(q, q);
        vec2 b = vec2(0.0011, 0.0011 * aspect) * (0.7 + edge * 5.0);
        c = (c * 2.0 + texture2D(tColor, vUv + b).rgb + texture2D(tColor, vUv - b).rgb + texture2D(tColor, vUv + vec2(b.x, -b.y)).rgb + texture2D(tColor, vUv + vec2(-b.x, b.y)).rgb) / 6.0;
        vec3 glow = texture2D(tBloom, vec2(vUv.x, vUv.y * 0.5 + 0.35)).rgb;
        float x = vUv.x - 0.838 - 0.018 * sin(vUv.y * 5.0 + 0.6);
        float smear = exp(-x * x * 1500.0) * (0.72 + 0.28 * sin(vUv.y * 21.0 + sin(vUv.y * 9.0) * 2.0)) + 0.30 * exp(-pow(vUv.x - 0.30 - vUv.y * 0.12, 2.0) * 60.0) * (1.0 - vUv.y);
        c = c * (1.0 - 0.35 * smear) + (vec3(0.060, 0.064, 0.060) + min(glow, vec3(2.0)) * 0.10) * smear + vec3(0.0055, 0.0060, 0.0058);
        float pad = smoothstep(0.30, 0.0, length((vUv - vec2(-0.02, -0.08)) * vec2(1.0, 0.95)) - 0.0), lid = smoothstep(0.86, 1.02, vUv.y + 0.16 * q.x * q.x + 0.05 * q.x);
        c = mix(c, vec3(0.030, 0.029, 0.028), pad * 0.85); c = mix(c, vec3(0.006), lid * 0.9);
      }
      c *= white;
      c = film(c * exposure);
      float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
      c = mix(vec3(l), c, 1.12);
      vec2 e = vUv - 0.5; c *= 1.0 - dot(e, e) * 0.08;
      c = mix(c * 12.92, 1.055 * pow(max(c, vec3(0.0)), vec3(1.0 / 2.4)) - 0.055, step(0.0031308, c));
      // Broadcast cameras open up the shadows: matched to the race video, where our 12/23/38/59/92 of 255 stand at 38/53/72/95/114 and the road stays put.
      float y = dot(c, vec3(0.299, 0.587, 0.114)), up = shadows * sqrt(max(y, 0.0)) * smoothstep(0.50, 0.0, y);
      c = mix(c + up, c * (1.0 + up / max(y, 0.02)), 0.55);
      gl_FragColor = vec4(c, solid > 0.5 ? 1.0 : dot(c, vec3(0.299, 0.587, 0.114)));
    }`, { tColor: { value: null }, tBloom: { value: null }, tHalo: { value: null }, halo: { value: 0 }, fringe: { value: 0 }, exposure: { value: 1 }, bloom: { value: 0.16 }, visor: { value: 0 }, white: { value: new THREE.Color(1, 1, 1) }, shadows: { value: 0 }, solid: { value: 0 }, aspect: { value: 1.6 } });

  /** FXAA 3.11 style edge walk on top of MSAA: catches bright neon edges that MSAA cannot resolve in HDR. */
  private mFinal = pass(/* glsl */ `
    varying vec2 vUv; uniform sampler2D t; uniform sampler2D tOld; uniform vec2 px; uniform float old; uniform float soft; uniform float detail; uniform float grain; uniform float seed;
    float L(vec2 p) { return texture2D(t, p).a; }
    vec3 fxaa(vec2 p) {
      vec4 m = texture2D(t, p); float lm = m.a;
      float n = L(p + vec2(0., px.y)), s = L(p - vec2(0., px.y)), e = L(p + vec2(px.x, 0.)), w = L(p - vec2(px.x, 0.));
      float hi = max(lm, max(max(n, s), max(e, w))), lo = min(lm, min(min(n, s), min(e, w))), r = hi - lo;
      if (r < max(0.045, hi * 0.11)) {
        return m.rgb;
      }
      float ne = L(p + px), sw = L(p - px), nw = L(p + vec2(-px.x, px.y)), se = L(p + vec2(px.x, -px.y));
      float eh = abs(nw + sw - 2. * w) + 2. * abs(n + s - 2. * lm) + abs(ne + se - 2. * e);
      float ev = abs(nw + ne - 2. * n) + 2. * abs(w + e - 2. * lm) + abs(sw + se - 2. * s);
      bool hz = eh >= ev;
      float l1 = hz ? s : w, l2 = hz ? n : e, g1 = abs(l1 - lm), g2 = abs(l2 - lm);
      float st = hz ? px.y : px.x; bool first = g1 >= g2; if (first) st = -st;
      float la = 0.5 * ((first ? l1 : l2) + lm), gs = 0.25 * max(g1, g2);
      vec2 q = p + (hz ? vec2(0., st * .5) : vec2(st * .5, 0.)), o = hz ? vec2(px.x, 0.) : vec2(0., px.y);
      vec2 a = q - o, b = q + o; float da = L(a) - la, db = L(b) - la; bool ra = abs(da) >= gs, rb = abs(db) >= gs;
      for (int i = 0; i < 7; i++) { if (ra && rb) break; float k = 1. + float(i) * .5; if (!ra) { a -= o * k; da = L(a) - la; ra = abs(da) >= gs; } if (!rb) { b += o * k; db = L(b) - la; rb = abs(db) >= gs; } }
      float xa = hz ? p.x - a.x : p.y - a.y, xb = hz ? b.x - p.x : b.y - p.y, len = xa + xb;
      bool near = xa < xb; bool ok = ((near ? da : db) < 0.) != (lm < la);
      float off = ok ? 0.5 - min(xa, xb) / len : 0.;
      float sub = clamp(abs((2. * (n + s + e + w) + ne + nw + se + sw) / 12. - lm) / r, 0., 1.); sub = smoothstep(0., 1., sub); sub = sub * sub * 0.55;
      off = max(off, sub);
      return texture2D(t, p + (hz ? vec2(0., off * st) : vec2(off * st, 0.))).rgb;
    }
    uniform float scale; uniform vec4 heat[3]; uniform float now; uniform float aspect; float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233)) + seed) * 43758.5453); }
    // Hot air over an exhaust bends the picture behind it by a pixel or two. x, y, size, strength of the nearest three.
    vec2 shimmer(vec2 p) {
      vec2 o = vec2(0.0);
      for (int i = 0; i < 3; i++) if (heat[i].w > 0.0) {
        vec2 d = (p - heat[i].xy) * vec2(aspect, 1.0) / heat[i].z; float k = exp(-dot(d, d) * 1.4) * heat[i].w; if (k < 0.03) continue;
        o += k * vec2(sin(d.y * 17.0 - now * 31.0 + sin(d.x * 9.0 + now * 13.0) * 1.7), sin(d.x * 13.0 + d.y * 7.0 - now * 23.0) * 0.6);
      }
      return o * px * scale * 1.5;
    }
    void main() {
      vec2 at = vUv + shimmer(vUv); vec3 c = fxaa(at);
      // A television picture: the lens is a little soft, the camera draws its outlines back in, and colour is carried at half the sharpness of brightness.
      vec2 e = px * 0.8 * scale, g = px * 2.1 * scale;
      vec3 a = (texture2D(t, at + e).rgb + texture2D(t, at - e).rgb + texture2D(t, at + vec2(e.x, -e.y)).rgb + texture2D(t, at + vec2(-e.x, e.y)).rgb) * 0.25;
      vec3 b = (texture2D(t, at + vec2(g.x, 0.0)).rgb + texture2D(t, at - vec2(g.x, 0.0)).rgb + texture2D(t, at + vec2(0.0, g.y)).rgb + texture2D(t, at - vec2(0.0, g.y)).rgb) * 0.25;
      const vec3 Y = vec3(0.299, 0.587, 0.114); c = mix(c, a, soft); float yc = dot(c, Y), yb = dot(b, Y);
      c = vec3(yc) + mix(c - yc, b - yb, min(1.0, soft * 1.4)) + clamp((yc - yb) * detail, -0.07, 0.07);
      // Sensor grain: strongest in the darker middle tones, a little in the colours, none in white or black.
      vec2 s = floor(gl_FragCoord.xy / scale); vec3 r = vec3(hash(s), hash(s + 17.0), hash(s + 41.0)); vec3 r2 = vec3(hash(floor(s * 0.5) + 7.0));
      c += grain * (mix(vec3(r.x), r, 0.35) * 0.65 + r2 * 0.35 - 0.5) * (2.0 + 9.0 * sqrt(max(yc, 0.0)) * (1.0 - yc)) / 255.0;
      if (old > 0.001) c = mix(c, texture2D(tOld, vUv).rgb, old);
      gl_FragColor = vec4(c, 1.0);
    }`, { t: { value: null }, tOld: { value: null }, px: { value: new THREE.Vector2() }, old: { value: 0 }, soft: { value: 0 }, detail: { value: 0 }, grain: { value: 1 }, seed: { value: 0 }, scale: { value: 1 }, heat: { value: null }, now: { value: 0 }, aspect: { value: 1 } });
  /** Hot exhausts in the picture: x, y, size (in picture heights), strength. */
  readonly heat = [new THREE.Vector4(), new THREE.Vector4(), new THREE.Vector4()]; now = 0;


  private mCopy = pass('varying vec2 vUv; uniform sampler2D t; void main(){ gl_FragColor = texture2D(t, vUv); }', { t: { value: null } });

  constructor(private renderer: THREE.WebGLRenderer, private quality: Quality) {
    const depth = new THREE.DepthTexture(4, 4, THREE.FloatType);
    depth.format = THREE.DepthFormat;
    this.scene = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: quality.msaa, depthTexture: depth, depthBuffer: true, generateMipmaps: false });
    const hdr = { type: THREE.HalfFloatType, depthBuffer: false, generateMipmaps: false } as const;
    this.blurred = new THREE.WebGLRenderTarget(4, 4, hdr);
    this.misty = new THREE.WebGLRenderTarget(4, 4, hdr); this.air = new THREE.WebGLRenderTarget(4, 4, hdr);
    const flat = { ...hdr, format: THREE.RGFormat, magFilter: THREE.NearestFilter, minFilter: THREE.NearestFilter } as const; this.shade = new THREE.WebGLRenderTarget(4, 4, flat); this.even = new THREE.WebGLRenderTarget(4, 4, flat);
    this.near = [new THREE.WebGLRenderTarget(4, 4, hdr), new THREE.WebGLRenderTarget(4, 4, hdr)];
    this.ldr = new THREE.WebGLRenderTarget(4, 4, { depthBuffer: false, generateMipmaps: false });
    this.held = new THREE.WebGLRenderTarget(4, 4, { depthBuffer: false, generateMipmaps: false });
    for (let i = 0; i < BLOOM_LEVELS; i++) { this.down.push(new THREE.WebGLRenderTarget(4, 4, hdr)); if (i < BLOOM_LEVELS - 1) this.up.push(new THREE.WebGLRenderTarget(4, 4, hdr)); }
    if (renderer.state.buffers.depth.getReversed()) for (const m of [this.mShade, this.mMerge, this.mNear, this.mLens]) m.defines.REVERSED = 1;
    this.mesh.frustumCulled = false;
    this.stage.add(this.mesh);
  }

  resize(width: number, height: number) {
    width = Math.max(8, Math.round(width)); height = Math.max(8, Math.round(height));
    if (width === this.width && height === this.height) return;
    this.width = width; this.height = height;
    this.scene.setSize(width, height); this.blurred.setSize(width, height); this.misty.setSize(width, height); this.ldr.setSize(width, height); this.held.setSize(width, height);
    const hw = width >> 1, hh = height >> 1; for (const t of [this.shade, this.even, this.air]) t.setSize(hw, hh); for (const t of this.near) t.setSize(width >> 2, height >> 2);
    let w = width, h = height;
    for (let i = 0; i < BLOOM_LEVELS; i++) { w = Math.max(2, w >> 1); h = Math.max(2, h >> 1); this.down[i].setSize(w, h); this.up[i]?.setSize(w, h); }
  }

  /** Keep the current picture and melt it into the next shot. */
  hold() { this.draw(this.mCopy, this.held, { t: this.ldr.texture }); this.dissolve = 1; }

  private draw(material: THREE.ShaderMaterial, target: THREE.WebGLRenderTarget | null, values: Record<string, unknown>) {
    for (const k in values) material.uniforms[k].value = values[k];
    this.mesh.material = material;
    this.renderer.setRenderTarget(target);
    this.renderer.render(this.stage, this.camera);
  }

  /** Builds every shader of the picture before it is needed: a pass that first appears with a cut to television would otherwise stop that frame. */
  async warm() {
    const r = this.renderer, old = r.getRenderTarget(), all = Object.values(this).filter((x): x is THREE.ShaderMaterial => x instanceof THREE.ShaderMaterial), work: Promise<unknown>[] = [];
    const build = (list: THREE.ShaderMaterial[], target: THREE.WebGLRenderTarget | null) => { const s = new THREE.Scene(); for (const m of list) { const q = new THREE.Mesh(TRI, m); q.frustumCulled = false; s.add(q); } r.setRenderTarget(target); work.push(r.compileAsync(s, this.camera)); };
    build(all, this.misty); build([this.mGrade, this.mFinal, this.mCopy], null);
    for (const extra of [this.smoke, this.sparks]) if (extra) { r.setRenderTarget(this.misty); work.push(r.compileAsync(extra.scene, this.camera)); }
    r.setRenderTarget(old);
    await Promise.race([Promise.all(work), new Promise((ok) => setTimeout(ok, 8000))]);
  }

  private tanHalf = new THREE.Vector2(); private planes = new THREE.Vector2(); private half = new THREE.Vector2(); private px = new THREE.Vector2();
  private none = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1);
  /** Grades a small picture in a corner of the page's own drawing surface, copies it out, and leaves that surface to be painted over by the main picture. */
  small(target: THREE.WebGLRenderTarget, white: THREE.Color, out: HTMLCanvasElement) {
    const r = this.renderer, page = r.domElement, w = Math.min(target.width, page.width), h = Math.min(target.height, page.height), pr = r.getPixelRatio(), old = r.getViewport(new THREE.Vector4());
    if (!this.none.version) this.none.needsUpdate = true;
    r.setRenderTarget(null); r.setViewport(0, 0, w / pr, h / pr);
    this.draw(this.mGrade, null, { tColor: target.texture, tBloom: this.none, tHalo: this.none, fringe: 0, exposure: this.exposure, white, shadows: 0.03, visor: 0, solid: 1, aspect: w / h });
    r.setViewport(old);
    if (out.width !== w || out.height !== h) { out.width = w; out.height = h; }
    out.getContext('2d', { alpha: false })?.drawImage(page, 0, page.height - h, w, h, 0, 0, w, h);
  }

  private mFeed = pass(`varying vec2 vUv; uniform sampler2D t; uniform float gain; void main() { gl_FragColor = vec4(min(texture2D(t, vec2(vUv.x, 1.0 - vUv.y)).rgb * gain, vec3(1.0)), 1.0); }`, { t: { value: null }, gain: { value: 1 } });
  /** The race picture for the big screens round the track: a copy, because the small view also sees those screens. Upside down, as pictures in model files are. */
  readonly live = new THREE.WebGLRenderTarget(320, 150, { type: THREE.HalfFloatType, depthBuffer: false });
  feed(from: THREE.WebGLRenderTarget) { this.draw(this.mFeed, this.live, { t: from.texture, gain: this.exposure }); }

  /** `toPrev` maps current view space to clip space one shutter time earlier; null switches the streaks off. */
  finish(camera: THREE.PerspectiveCamera, toPrev: THREE.Matrix4 | null, dt: number, seed = 0) {
    const r = this.renderer, e = camera.projectionMatrix.elements, depth = this.scene.depthTexture, m = this.mist, half = Math.tan((camera.fov * Math.PI) / 360);
    this.tanHalf.set(half * camera.aspect, half); this.planes.set(e[10], e[14]); const view = { tDepth: depth, tanHalf: this.tanHalf, planes: this.planes };
    const ao = this.spend.ao && m.thick > 0;
    this.half.set(this.shade.width, this.shade.height);
    this.draw(this.mShade, ao ? this.even : this.shade, { ...view, size: this.half, on: ao ? 1 : 0 });
    if (ao) this.draw(this.mSmooth, this.shade, { t: this.even.texture });
    this.draw(this.mMist, this.air, { tShade: this.shade.texture, tanHalf: this.tanHalf, toWorld: camera.matrixWorld, field: m.field, rect: m.rect, thick: m.thick, glow: m.glow, base: m.base, ground: m.ground });
    if (this.smoke && this.smoke.count > 0 && this.spend.smoke && m.thick > 0) { const clear = r.autoClear; r.autoClear = false; this.smoke.bind(this.shade.texture, this.shade.width, this.shade.height); r.setRenderTarget(this.air); r.render(this.smoke.scene, camera); r.autoClear = clear; }
    this.draw(this.mMerge, this.misty, { ...view, tColor: this.scene.texture, tShade: this.shade.texture, tAir: this.air.texture, ao: ao ? 1 : 0, veil: m.veil });
    let source = this.misty.texture;
    const blur = this.quality.motionBlur, opening = blur && this.spend.focus ? this.lens.opening : 0, moving = !!toPrev && blur, lens = (0.5 * opening) / (2 * half), size = this.px.set(1 / this.width, 1 / this.height);
    if (moving || opening > 0) {
      const close = lens / 1.5 > 0.004;
      if (close) { this.draw(this.mNear, this.near[0], { ...view, t: source, px: size, lens, focus: this.lens.focus }); this.draw(this.mSpread, this.near[1], { t: this.near[0].texture, aspect: camera.aspect }); }
      const u = this.mLens.uniforms, list = moving ? this.movers : []; u.cars.value = Math.min(MOVERS, list.length);
      for (let i = 0; i < u.cars.value; i++) { const c = list[i]; (u.carBox.value[i] as THREE.Vector4).set(c.x, c.y, c.w, c.h); (u.carRun.value[i] as THREE.Vector4).set(c.dx, c.dy, c.far, 0); }
      this.draw(this.mLens, this.blurred, { ...view, tColor: source, tShade: this.shade.texture, tNear: this.near[1].texture, near: close ? 1 : 0, ...(toPrev ? { toPrev } : {}), moving: moving ? 1 : 0, lens, focus: this.lens.focus, aspect: camera.aspect, px: size, samples: this.spend.samples });
      source = this.blurred.texture;
    }
    if (this.sparks && this.sparks.count > 0 && m.thick > 0) {
      const clear = r.autoClear, into = source === this.blurred.texture ? this.blurred : this.misty; r.autoClear = false; this.sparks.bind(this.shade.texture, this.width, this.height, this.exposed.before, this.exposed.shutter, this.exposed.keep);
      r.setRenderTarget(into); r.render(this.sparks.scene, camera); r.autoClear = clear;
    }
    const px = this.mDown.uniforms.px.value as THREE.Vector2;
    for (let i = 0; i < BLOOM_LEVELS; i++) {
      const from = i === 0 ? null : this.down[i - 1];
      px.set(1 / (from?.width ?? this.width), 1 / (from?.height ?? this.height));
      this.draw(this.mDown, this.down[i], { t: from?.texture ?? source, first: i === 0 ? 1 : 0 });
    }
    let last = this.down[BLOOM_LEVELS - 1];
    for (let i = BLOOM_LEVELS - 2; i >= 0; i--) {
      (this.mUp.uniforms.px.value as THREE.Vector2).set(1 / last.width, 1 / last.height);
      this.draw(this.mUp, this.up[i], { t: last.texture, base: this.down[i].texture, mixIn: 0.62 });
      last = this.up[i];
    }
    this.draw(this.mGrade, this.ldr, { tColor: source, tBloom: last.texture, tHalo: this.down[1].texture, halo: this.look.halo, bloom: this.look.bloom, fringe: this.look.fringe, exposure: this.exposure, white: this.white, shadows: this.shadows, solid: 0, visor: this.visor ? 1 : 0, aspect: this.width / this.height });
    this.dissolve = Math.max(0, this.dissolve - dt / 0.32);
    (this.mFinal.uniforms.px.value as THREE.Vector2).set(1 / this.width, 1 / this.height);
    const u = this.dissolve;
    this.draw(this.mFinal, null, { t: this.ldr.texture, tOld: this.held.texture, old: u * u * (3 - 2 * u), soft: this.look.soft, detail: this.look.detail, grain: this.look.grain, seed, heat: this.heat, now: this.now % 100, aspect: this.width / this.height, scale: Math.max(1, this.height / 900) });
  }
}
