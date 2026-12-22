// CONTROL: pure arithmetic, no files, no new programs. Counts the primes below 10 million, one core.
const N = 10_000_000, t0 = process.hrtime.bigint();
const sieve = new Uint8Array(N);
let primes = 0;
for (let round = 0; round < 8; round++) {
  sieve.fill(0); primes = 0;
  for (let i = 2; i < N; i++) {
    if (sieve[i]) continue;
    primes++;
    for (let j = i * i; j < N; j += i) sieve[j] = 1;
  }
}
const ms = Number(process.hrtime.bigint() - t0) / 1e6;
console.log(`${primes.toLocaleString("en-US")} primes in ${ms.toFixed(1)} ms`);
