// Quantise and compress the raw city files: node optimise.mjs in.glb out.glb
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import { dedup, prune, weld, reorder, quantize, meshopt } from '@gltf-transform/functions'; import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer'; import { statSync } from 'node:fs';
await MeshoptEncoder.ready; await MeshoptDecoder.ready;
const [, , a, b] = process.argv, io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
const d = await io.read(a);
await d.transform(weld(), prune({ keepLeaves: true, keepAttributes: true, keepExtras: true }), reorder({ encoder: MeshoptEncoder, target: 'size' }), quantize({ quantizePosition: 16, quantizeNormal: 8, quantizeTexcoord: 14, quantizeColor: 16, quantizationVolume: 'mesh' }), meshopt({ encoder: MeshoptEncoder, level: 'medium', quantizePosition: 16, quantizeTexcoord: 14, quantizeColor: 16, quantizeNormal: 8 }));
await io.write(b, d); let t = 0, n = 0; for (const m of d.getRoot().listMeshes()) for (const p of m.listPrimitives()) { t += p.getIndices().getCount() / 3; n++; }
console.log(b.split('/').pop(), t, 'tris', n, 'prims', (statSync(b).size / 1e6).toFixed(2), 'MB');
