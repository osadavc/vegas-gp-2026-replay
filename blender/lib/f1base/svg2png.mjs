// node svg2png.mjs jobs.json   [{svg, png, width, height}]  (librsvg through sharp; text uses installed fonts)
import sharp from 'sharp'; import fs from 'node:fs';
sharp.concurrency(2); sharp.cache(false); for (const j of JSON.parse(fs.readFileSync(process.argv[2]))) await sharp(fs.readFileSync(j.svg), { limitInputPixels: false, unlimited: true }).resize(j.width, j.height, { fit: 'fill' }).png({ compressionLevel: 1 }).toFile(j.png);
