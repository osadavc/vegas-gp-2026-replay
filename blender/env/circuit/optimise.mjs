// Quantise, compress and convert textures: node optimise.mjs in.glb out.glb
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import { prune, weld, reorder, quantize, meshopt, textureCompress } from '@gltf-transform/functions'; import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer'; import { statSync } from 'node:fs'; import sharp from 'sharp';
sharp.concurrency(2); await MeshoptEncoder.ready; await MeshoptDecoder.ready;
const [, , a, b] = process.argv, io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
const d = await io.read(a), q = { quantizePosition: 16, quantizeNormal: 8, quantizeTexcoord: 16, quantizeColor: 16 };
await d.transform(textureCompress({ encoder: sharp, targetFormat: 'webp', quality: 88, effort: 60 }), weld(), prune({ keepLeaves: true, keepAttributes: true, keepExtras: true }), reorder({ encoder: MeshoptEncoder, target: 'size' }), quantize({ ...q, quantizationVolume: 'mesh' }), meshopt({ encoder: MeshoptEncoder, level: 'medium', ...q }));
await io.write(b, d); let t = 0, n = 0; for (const m of d.getRoot().listMeshes()) for (const p of m.listPrimitives()) { t += p.getIndices().getCount() / 3; n++; }
console.log(b.split('/').pop(), t, 'tris', n, 'draws', (statSync(b).size / 1e6).toFixed(2), 'MB');
