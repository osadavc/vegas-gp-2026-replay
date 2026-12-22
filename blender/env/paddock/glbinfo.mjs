// node glbinfo.mjs file.glb : nodes, materials, world boxes
import { NodeIO, getBounds } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import { MeshoptDecoder } from 'meshoptimizer';
await MeshoptDecoder.ready; const d = await new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder }).read(process.argv[2]);
for (const n of d.getRoot().listNodes()) { const b = getBounds(n); console.log(n.getName(), n.getMesh()?.listPrimitives().map((p) => p.getMaterial().getName() + ':' + p.getIndices().getCount() / 3).join(' '), b.min.map((v) => v.toFixed(1)).join(','), b.max.map((v) => v.toFixed(1)).join(',')); }
