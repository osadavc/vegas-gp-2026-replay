/** The small second picture inside the running order. The interface puts its canvas here; the 3D engine draws into it. */
export const smallPicture = { canvas: null as HTMLCanvasElement | null, width: 0, invalidate: null as (() => void) | null };

/** Whose onboard camera the big picture shows right now (index of the driver), or null for any outside view. Written by the engine every frame. */
export const bigPicture: { onboard: number | null } = { onboard: null };
