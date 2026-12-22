import * as THREE from 'three';

/** Vector drawings for the two pictures seen on the Sphere in the 2026 race footage (stills race2026_tsn_extended 0462-0464 and 0520-0522), redrawn by eye. */

const texture = (c: HTMLCanvasElement) => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.flipY = false; t.wrapS = THREE.RepeatWrapping; t.anisotropy = 8; return t; };

/** Emoji in a racing helmet, unrolled round the head: x = longitude (-180 to 180, + = the viewer's right), y = latitude (90 at the top). The eyes are drawn live in the shader. */
export function helmetArt() {
  const W = 3072, H = 1536, k = W / 360, c = document.createElement('canvas'); c.width = W; c.height = H;
  const g = c.getContext('2d')!, X = (lon: number) => W / 2 + lon * k, Y = (lat: number) => H / 2 - lat * k;
  const poly = (pts: number[][], fill: string | CanvasGradient) => { g.beginPath(); pts.forEach(([a, b], i) => (i ? g.lineTo(X(a), Y(b)) : g.moveTo(X(a), Y(b)))); g.closePath(); g.fillStyle = fill; g.fill(); };
  const BLUE = '#35d3ea', DEEP = '#0c8fb4', WHITE = '#eceaf4', NAVY = '#1c2038';
  g.fillStyle = BLUE; g.fillRect(0, 0, W, H);
  // Thin stripes over the crown.
  for (const [a, b, col] of [[80, 77, DEEP], [74, 72.5, WHITE], [70, 68.5, DEEP]] as const) { g.fillStyle = col; g.fillRect(0, Y(a), W, (a - b) * k); }
  // Sweeping stripes on the sides and the back.
  for (const side of [-1, 1]) {
    for (let i = 0; i < 6; i++) { const a = 92 + i * 14; g.beginPath(); g.moveTo(X(side * a), Y(46)); g.bezierCurveTo(X(side * (a + 10)), Y(14), X(side * (a - 2)), Y(-18), X(side * (a - 44)), Y(-60)); g.strokeStyle = i % 3 === 1 ? WHITE : DEEP; g.lineWidth = (i % 3 === 1 ? 5 : 1.6) * k; g.stroke(); }
    poly([[side * 66, 40], [side * 78, 36], [side * 88, 12], [side * 80, 6], [side * 72, 20]], WHITE);
    poly([[side * 70, 40], [side * 76, 38], [side * 78, 30], [side * 73, 30]], NAVY);
  }
  // Dark panel with the F1 logo on the forehead.
  poly([[-52, 62], [38, 62], [30, 55], [-44, 45.5]], '#23303c');
  poly([[-46, 45], [31, 54.6], [31, 53.6], [-46, 43.6]], DEEP);
  g.save(); g.translate(X(-32), Y(60.2)); g.scale(10.5 * k, 11 * k); g.fillStyle = '#ff2414';
  for (const d of ['M0 1 L.95 .13 C1.08 .02 1.2 0 1.45 0 L3 0 L2.62 .36 L1.62 .36 C1.42 .36 1.34 .38 1.22 .5 L.72 1 Z', 'M.92 1 L1.3 .62 C1.4 .52 1.5 .48 1.68 .48 L2.5 .48 L2.16 .8 L1.68 .8 C1.55 .8 1.5 .82 1.42 .9 L1.32 1 Z', 'M2.3 1 L3.3 0 L4 0 L3 1 Z']) g.fill(new Path2D(d));
  g.restore();
  // Rim of the opening: soft grey rubber, then the yellow face with its shaded edge.
  const opening = (grow: number) => { g.beginPath(); g.roundRect(X(-64 - grow), Y(34), (128 + 2 * grow) * k, (34 + 40 + grow) * k, (26 + grow) * k); };
  const rim = g.createLinearGradient(0, Y(20), 0, Y(-54)); rim.addColorStop(0, '#15161c'); rim.addColorStop(0.55, '#6d6a7c'); rim.addColorStop(1, '#d9d6e2');
  opening(9); g.fillStyle = rim; g.fill(); opening(2.2); g.fillStyle = '#20212a'; g.fill();
  opening(0); g.fillStyle = '#f0ea0c'; g.fill(); g.save(); g.clip(); g.shadowColor = 'rgba(70,64,0,.9)'; g.shadowBlur = 9 * k; g.lineWidth = 3 * k; g.strokeStyle = '#6b6400'; opening(1.6); g.stroke(); g.restore();
  // White band with the race name.
  g.beginPath(); g.moveTo(X(-74), Y(40)); g.lineTo(X(74), Y(40)); g.bezierCurveTo(X(73), Y(30), X(68), Y(24.5), X(56), Y(24.5)); g.lineTo(X(-56), Y(24.5)); g.bezierCurveTo(X(-68), Y(24.5), X(-73), Y(30), X(-74), Y(40)); g.closePath(); g.fillStyle = WHITE; g.fill();
  g.fillStyle = NAVY; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `italic 900 ${9.6 * k}px "Arial Black", "Helvetica Neue", Arial, sans-serif`;
  const word = 'LAS VEGAS GRAND PRIX', fit = (112 * k) / g.measureText(word).width; g.save(); g.translate(X(0), Y(32)); g.scale(fit, 1); g.fillText(word, 0, 0); g.restore();
  return texture(c);
}

/** One wasp seen from above, head up, in four steps of its walk (2 x 2 sheet) on transparent ground. */
export function waspArt() {
  const S = 256, c = document.createElement('canvas'); c.width = c.height = S * 2; const g = c.getContext('2d')!;
  g.lineCap = 'round'; g.lineJoin = 'round';
  for (let f = 0; f < 4; f++) {
    g.save(); g.translate((f % 2) * S + S / 2, Math.floor(f / 2) * S + S / 2); g.scale(S / 200, S / 200);
    const step = Math.sin((f / 4) * Math.PI * 2) * 9;
    g.strokeStyle = '#86885a'; g.lineWidth = 2.8;
    for (const s of [-1, 1]) [[-34, -62, -34], [-20, -8, -4], [-6, 46, 34]].forEach(([y, reach, foot], i) => {
      const sw = (i % 2 ? -1 : 1) * s * step; g.beginPath(); g.moveTo(s * 9, y); g.lineTo(s * 34, (y + reach) / 2 + sw * 0.5); g.lineTo(s * (i === 1 ? 62 : 50), reach + sw + foot * 0.12); g.stroke();
    });
    g.lineWidth = 2.6; g.strokeStyle = '#77794c'; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(s * 5, -66); g.quadraticCurveTo(s * 10, -82, s * 24, -92 + step * 0.3); g.stroke(); }
    // Abdomen with black bands.
    g.fillStyle = '#e8d820'; g.beginPath(); g.ellipse(0, 34, 19, 42, 0, 0, 7); g.fill(); g.save(); g.clip(); g.fillStyle = '#0b0b08';
    for (const y of [4, 21, 38, 54]) { g.beginPath(); g.moveTo(-24, y - 4); g.quadraticCurveTo(-8, y + 4, 0, y + 9); g.quadraticCurveTo(8, y + 4, 24, y - 4); g.lineTo(24, y + 3); g.quadraticCurveTo(0, y + 12, -24, y + 3); g.fill(); g.beginPath(); g.arc(-10, y + 11, 2.4, 0, 7); g.arc(10, y + 11, 2.4, 0, 7); g.fill(); }
    g.beginPath(); g.moveTo(-6, 72); g.lineTo(6, 72); g.lineTo(0, 84); g.fill(); g.restore();
    // Thorax and head.
    g.fillStyle = '#26261c'; g.beginPath(); g.ellipse(0, -28, 16, 22, 0, 0, 7); g.fill(); g.fillStyle = '#c9bd22'; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(s * 10, -40, 4, 7, s * 0.5, 0, 7); g.fill(); } g.fillRect(-7, -14, 14, 4);
    g.fillStyle = '#8f8c50'; g.beginPath(); g.ellipse(0, -58, 13, 10, 0, 0, 7); g.fill(); g.fillStyle = '#15150f'; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(s * 9, -59, 4, 7, 0, 0, 7); g.fill(); }
    // Folded smoky wings.
    for (const s of [-1, 1]) { g.fillStyle = 'rgba(104,96,92,.78)'; g.beginPath(); g.moveTo(s * 8, -30); g.bezierCurveTo(s * 34, -10, s * 40, 44, s * 28, 78); g.bezierCurveTo(s * 18, 66, s * 14, 10, s * 8, -30); g.fill(); g.strokeStyle = 'rgba(190,180,170,.5)'; g.lineWidth = 1.2; g.stroke(); }
    g.restore();
  }
  const t = texture(c); t.wrapS = THREE.ClampToEdgeWrapping; return t;
}
