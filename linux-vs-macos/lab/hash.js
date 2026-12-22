// CONTROL: scramble the same 8 GB of data with SHA-256. No files, no new programs, one core.
const { createHash } = require("crypto");
const block = Buffer.alloc(64 * 1024, 7), h = createHash("sha256"), t0 = process.hrtime.bigint();
for (let i = 0; i < 131072; i++) h.update(block);
console.log(`${h.digest("hex").slice(0, 16)} in ${(Number(process.hrtime.bigint() - t0) / 1e6).toFixed(1)} ms`);
