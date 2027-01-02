// Bundle the same 61-file project again and again in one process, and print how much memory the process holds.
const N = 1000, start = Date.now();
for (let i = 0; i <= N; i++) {
  if (i % 100 === 0) console.log(`${i} builds: ${Math.round(process.memoryUsage().rss / 1e6)} MB`);
  await Bun.build({ entrypoints: ["./proj/index.js"], minify: true, sourcemap: "external" });
}
console.error("seconds", (Date.now() - start) / 1000);
