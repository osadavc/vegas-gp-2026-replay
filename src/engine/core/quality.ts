export type Tier = 'low' | 'medium' | 'high' | 'ultra';
export interface Quality {
  tier: Tier;
  /** Upper bound for device pixel ratio of the 3D picture. */
  maxDpr: number;
  msaa: number;
  shadow: number;
  probeSize: number;
  probeFacesPerFrame: number;
  /** How many full-detail cars may be shown at once. */
  heroCars: number;
  anisotropy: number;
  mirrors: number;
  motionBlur: boolean;
  /** Where the ladder of costly effects starts, see EASE: 0 = everything on. */
  ease: number;
}

const TIERS: Record<Tier, Quality> = {
  low: { tier: 'low', maxDpr: 1, msaa: 0, shadow: 1024, probeSize: 128, probeFacesPerFrame: 1, heroCars: 1, anisotropy: 4, mirrors: 0, motionBlur: false, ease: 3 },
  medium: { tier: 'medium', maxDpr: 1.25, msaa: 4, shadow: 1024, probeSize: 128, probeFacesPerFrame: 1, heroCars: 2, anisotropy: 8, mirrors: 256, motionBlur: true, ease: 1 },
  high: { tier: 'high', maxDpr: 1.5, msaa: 4, shadow: 2048, probeSize: 256, probeFacesPerFrame: 1, heroCars: 3, anisotropy: 16, mirrors: 384, motionBlur: true, ease: 0 },
  ultra: { tier: 'ultra', maxDpr: 2, msaa: 4, shadow: 4096, probeSize: 256, probeFacesPerFrame: 2, heroCars: 5, anisotropy: 16, mirrors: 512, motionBlur: true, ease: 0 },
};

/** What gives way first when frames are late, before the picture itself gets smaller: blur steps, small picture rate (every n-th frame), corner shading and focus, mirrors, dust. */
export const EASE = [
  { samples: 18, probe: 2, small: 2, ao: true, focus: true, mirrors: 1, smoke: true },
  { samples: 14, probe: 2, small: 3, ao: true, focus: true, mirrors: 1, smoke: true },
  { samples: 12, probe: 3, small: 4, ao: false, focus: false, mirrors: 2, smoke: true },
  { samples: 9, probe: 4, small: 6, ao: false, focus: false, mirrors: 3, smoke: false },
];

export function pickQuality(rendererName: string): { quality: Quality; forced: boolean } {
  const asked = new URLSearchParams(location.search).get('quality') as Tier | null;
  if (asked && TIERS[asked]) return { quality: TIERS[asked], forced: true };
  const g = rendererName.toLowerCase();
  let tier: Tier = 'medium';
  if (/swiftshader|llvmpipe|software|basic render/.test(g)) tier = 'low';
  else if (/apple m\d+ (pro|max|ultra)|rtx|radeon (rx|pro)|geforce/.test(g)) tier = 'high';
  else if (/apple m[2-9]/.test(g)) tier = 'high';
  else if (/intel|mali|adreno|apple gpu/.test(g)) tier = 'low';
  return { quality: TIERS[tier], forced: false };
}
