/**
 * Clothes of the pit crews and of everybody who works beside the track. Seen in 2026 race footage: Ferrari, Red Bull, Mercedes, McLaren, Williams, Racing Bulls,
 * Haas, Audi and Alpine overalls, marshals (orange, white helmets), photographers (light blue bibs). Estimated from the team colours: Aston Martin and Cadillac;
 * estimated altogether: medics, recovery crews and security. The marks on back and chest are redrawn, simplified.
 */
import { CanvasTexture, SRGBColorSpace } from 'three';
import type { TeamId } from '../../../types';

export interface Kit { suit: string; trim: string; legs?: string; helmets: string[]; /** cell in the clothing atlas: 0 plain with zip, 2 side panels, 3 shoulders */ design: 0 | 2 | 3; /** 1 = band around the shin, 2 = stripe down the leg */ mark?: 1 | 2; jack?: { suit: string; helmet: string } }
export const KITS: Record<TeamId, Kit> = {
  ferrari: { suit: '#c8000c', trim: '#f2f2f2', helmets: ['#c8000c', '#c8000c', '#eceef0'], design: 0, mark: 2 },
  redbull: { suit: '#141c38', trim: '#1f45c8', helmets: ['#15171c'], design: 2, mark: 2 },
  mercedes: { suit: '#101214', trim: '#e8eaec', helmets: ['#101215'], design: 0, mark: 1, jack: { suit: '#00a08e', helmet: '#00a08e' } },
  mclaren: { suit: '#e87200', trim: '#17181c', legs: '#17181c', helmets: ['#e87200', '#17181c'], design: 2 },
  williams: { suit: '#0d1c44', trim: '#eceef2', helmets: ['#0d1c44'], design: 0 },
  racingbulls: { suit: '#e4e6ec', trim: '#1f3fc2', helmets: ['#e8eaf0'], design: 3 },
  haas: { suit: '#18181a', trim: '#eceef0', helmets: ['#18181a', '#eceef0'], design: 2, mark: 2 },
  audi: { suit: '#1a1b1e', trim: '#e00034', helmets: ['#d0102e', '#e8eaec'], design: 0 },
  alpine: { suit: '#10244a', trim: '#ff87bc', helmets: ['#8d5bd6', '#ff87bc'], design: 0 },
  astonmartin: { suit: '#004f48', trim: '#cedc00', helmets: ['#004f48'], design: 0 },
  cadillac: { suit: '#141518', trim: '#e6e7ea', helmets: ['#e6e7ea', '#141518'], design: 2 },
};

export const TEAMS = Object.keys(KITS) as TeamId[];
/** Row numbers of the marks after the teams. The shader knows 11, 14 and 15 as kits with reflective tape. */
export const STAFF_ROW = { marshal: 11, photographer: 12, official: 13, medical: 14, recovery: 15, security: 16, camera: 17, plain: 18 } as const;
export const PATCH_ROWS = 19;

type Ink = [text: string, size: number, x: number, y: number, colour?: string, font?: string];
/** Marks per team: back, chest. Coordinates 0..1 in a field twice as wide as high; size is a share of its height. */
const MARKS: Record<TeamId, { back: Ink[]; chest: Ink[]; disc?: string }> = {
  ferrari: { disc: '#0b63c4', back: [['hp', .62, .5, .42, '#fff', 'italic 700'], ['SCUDERIA FERRARI', .13, .5, .90]], chest: [['hp', .16, .20, .30, '#fff', 'italic 700'], ['FERRARI', .11, .80, .30], ['SHELL', .10, .80, .50, '#ffd21f']] },
  redbull: { back: [['ORACLE', .30, .5, .28], ['Red Bull', .34, .5, .70, '#e2203a']], chest: [['ORACLE', .13, .80, .28], ['Red Bull', .17, .20, .30, '#e2203a']] },
  mercedes: { back: [['PETRONAS', .27, .5, .30, '#00c8b4'], ['MERCEDES', .20, .5, .72]], chest: [['PETRONAS', .12, .80, .28, '#00c8b4'], ['MERCEDES', .10, .20, .28]] },
  mclaren: { back: [['McLAREN', .30, .5, .30], ['mastercard', .22, .5, .72]], chest: [['McLAREN', .13, .80, .28], ['mastercard', .11, .20, .28]] },
  williams: { back: [['ATLASSIAN', .27, .5, .30], ['WILLIAMS', .24, .5, .72]], chest: [['ATLASSIAN', .11, .80, .28], ['WILLIAMS', .11, .20, .28]] },
  racingbulls: { back: [['VISA', .34, .5, .28, '#1a2a9c'], ['Cash App', .24, .5, .72, '#1a2a9c']], chest: [['VISA', .15, .80, .28, '#1a2a9c'], ['Cash App', .12, .20, .28, '#1a2a9c']] },
  haas: { back: [['TOYOTA', .28, .5, .28, '#e6002b'], ['HAAS', .30, .5, .72]], chest: [['HAAS', .16, .80, .28], ['TOYOTA', .11, .20, .28, '#e6002b']] },
  audi: { back: [['Revolut', .34, .5, .28], ['AUDI', .28, .5, .72, '#e00034']], chest: [['Revolut', .13, .80, .28], ['AUDI', .13, .20, .28, '#e00034']] },
  alpine: { back: [['BWT', .44, .5, .30, '#ff87bc'], ['ALPINE', .22, .5, .78]], chest: [['BWT', .17, .80, .28, '#ff87bc'], ['ALPINE', .12, .20, .28]] },
  astonmartin: { back: [['aramco', .32, .5, .28], ['ASTON MARTIN', .17, .5, .72]], chest: [['aramco', .14, .80, .28], ['ASTON MARTIN', .08, .20, .28]] },
  cadillac: { back: [['CADILLAC', .24, .5, .28], ['TWG', .32, .5, .70]], chest: [['CADILLAC', .11, .80, .28], ['TWG', .13, .20, .28]] },
};
const STAFF: Partial<Record<keyof typeof STAFF_ROW, { back: Ink[]; chest: Ink[] }>> = {
  marshal: { back: [['MARSHAL', .27, .5, .46, '#111']], chest: [['LVGP', .14, .82, .22, '#111']] },
  photographer: { back: [['PHOTO', .32, .5, .32], ['1076', .30, .5, .76]], chest: [['F1  PHOTO', .16, .5, .34], ['1076', .24, .5, .62]] },
  official: { back: [['FIA', .52, .5, .46]], chest: [['FIA', .20, .80, .28]] },
  medical: { back: [['MEDICAL', .27, .5, .46, '#c8102e']], chest: [['MEDICAL', .11, .80, .22, '#c8102e']] },
  recovery: { back: [['RECOVERY', .22, .5, .46, '#111']], chest: [['RECOVERY', .09, .82, .22, '#111']] },
  security: { back: [['SECURITY', .24, .5, .46, '#ffd21f']], chest: [['SECURITY', .10, .80, .28, '#ffd21f']] },
  camera: { back: [['TV', .40, .5, .46, '#b9bdc4']], chest: [] },
};
/** Marks on a clear ground, one row per kit: back on the left half, chest on the right. */
export function patchTexture() {
  const w = 256, h = 128, canvas = document.createElement('canvas'); canvas.width = w * 2; canvas.height = h * PATCH_ROWS; const g = canvas.getContext('2d')!; g.textAlign = 'center'; g.textBaseline = 'middle';
  const write = (row: number, half: number, inks: Ink[]) => { for (const [text, size, x, y, colour = '#fff', font = '800'] of inks) { g.fillStyle = colour; g.font = `${font} ${Math.round(size * h)}px "Helvetica Neue", Arial, sans-serif`; g.fillText(text, half * w + x * w, row * h + y * h, half ? w * .36 : w * .94); } };
  TEAMS.forEach((team, i) => {
    const m = MARKS[team]; if (m.disc) { g.fillStyle = '#fff'; g.beginPath(); g.arc(w / 2, h * (i + .40), h * .385, 0, 7); g.fill(); g.fillStyle = m.disc; g.beginPath(); g.arc(w / 2, h * (i + .40), h * .355, 0, 7); g.fill(); g.beginPath(); g.fillStyle = '#fff'; g.arc(w * 1.20, h * (i + .30), h * .13, 0, 7); g.fill(); g.fillStyle = m.disc; g.beginPath(); g.arc(w * 1.20, h * (i + .30), h * .115, 0, 7); g.fill(); }
    write(i, 0, m.back); write(i, 1, m.chest);
  });
  for (const [k, m] of Object.entries(STAFF)) { write(STAFF_ROW[k as keyof typeof STAFF_ROW], 0, m.back); write(STAFF_ROW[k as keyof typeof STAFF_ROW], 1, m.chest); }
  const texture = new CanvasTexture(canvas); texture.colorSpace = SRGBColorSpace; texture.anisotropy = 8; return texture;
}
