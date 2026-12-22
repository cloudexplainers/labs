const t0 = process.hrtime.bigint(); let longest = 0, start = 0;
for (let n = 1; n < 1_500_000; n++) { let x = n, steps = 0; while (x !== 1) { x = x % 2 === 0 ? x / 2 : 3 * x + 1; steps++; } if (steps > longest) { longest = steps; start = n; } }
console.log(`longest chain below 1.5 million: ${start} (${longest} steps) in ${(Number(process.hrtime.bigint() - t0) / 1e6).toFixed(1)} ms`);
