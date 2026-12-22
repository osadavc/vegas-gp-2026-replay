/**
 * three.js sends every uniform array again for every material, though lamps, cars and light zones are the same for all of them in a frame: about 2 ms of processor time.
 * The graphics card remembers uniforms per program, so an upload with the same numbers as last time is skipped.
 */
export function skipRepeatedArrays(gl: WebGL2RenderingContext) {
  const last = new WeakMap<WebGLUniformLocation, Float32Array>();
  const same = (loc: WebGLUniformLocation, data: Float32List) => {
    const n = data.length, old = last.get(loc);
    if (!old || old.length !== n) { last.set(loc, Float32Array.from(data)); return false; }
    for (let i = 0; i < n; i++) if (old[i] !== data[i]) { old.set(data); return false; }
    return true;
  };
  const vec4 = gl.uniform4fv.bind(gl), vec3 = gl.uniform3fv.bind(gl), mat4 = gl.uniformMatrix4fv.bind(gl);
  gl.uniform4fv = ((loc: WebGLUniformLocation | null, data: Float32List, ...rest: number[]) => { if (loc && data.length > 4 && !rest.length && same(loc, data)) return; (vec4 as (...a: unknown[]) => void)(loc, data, ...rest); }) as typeof gl.uniform4fv;
  gl.uniform3fv = ((loc: WebGLUniformLocation | null, data: Float32List, ...rest: number[]) => { if (loc && data.length > 3 && !rest.length && same(loc, data)) return; (vec3 as (...a: unknown[]) => void)(loc, data, ...rest); }) as typeof gl.uniform3fv;
  gl.uniformMatrix4fv = ((loc: WebGLUniformLocation | null, flip: boolean, data: Float32List, ...rest: number[]) => { if (loc && data.length > 16 && !rest.length && same(loc, data)) return; (mat4 as (...a: unknown[]) => void)(loc, flip, data, ...rest); }) as typeof gl.uniformMatrix4fv;
}
