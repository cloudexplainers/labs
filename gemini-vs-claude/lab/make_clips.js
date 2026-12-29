// Draws the "where did my keys go?" clips. Four speeds, three clips each, so luck (1 in 3) can be told from seeing.
//   node make_clips.js <out dir> [1080|2160] [only]
const { chromium } = require("playwright"), { spawnSync } = require("child_process"), fs = require("fs"), path = require("path");
const { room, plan } = require("./art/cat.js");
const L = [0, 1], M = [1, 2], O = [0, 2];
const CLIPS = {
  still_a: { start: 0, swaps: [], d: 1, decoy: 2 }, still_b: { start: 1, swaps: [], d: 1, decoy: 0 }, still_c: { start: 2, swaps: [], d: 1, decoy: 1 },
  slow_a: { start: 1, swaps: [L, O, M], d: 1.4, decoy: 1 }, slow_b: { start: 0, swaps: [O, M, L], d: 1.4, decoy: 2 }, slow_c: { start: 2, swaps: [M, O, M], d: 1.4, decoy: 0 },
  quick_a: { start: 1, swaps: [O, L, M, O], d: 0.75, decoy: 1 }, quick_b: { start: 2, swaps: [L, M, O, L], d: 0.75, decoy: 2 }, quick_c: { start: 2, swaps: [L, O, M, L], d: 0.75, decoy: 1 },
  fast_a: { start: 1, swaps: [M, O, L, O, M, L, O], d: 0.4, decoy: 2 }, fast_b: { start: 2, swaps: [O, L, M, L, O, M, L], d: 0.4, decoy: 0 }, fast_c: { start: 0, swaps: [L, M, O, M, L, O, M], d: 0.4, decoy: 2 },
};
module.exports = { CLIPS };
if (require.main === module) (async () => {
  const [out, res = "1080", only] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch(), k = +res / 1080, pg = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: k });
  await pg.setContent('<body style="margin:0"><svg id="s" width="1920" height="1080"></svg>');
  const info = {};
  for (const [n, P] of Object.entries(CLIPS)) {
    const p = plan(P), N = Math.round(p.len * 30); info[n] = { seconds: +(N / 30).toFixed(2), answer: ["left", "middle", "right"][p.answer], cat_ends_on: ["left", "middle", "right"][P.decoy], swaps: P.swaps.length, swap_seconds: P.d };
    if (only && !n.startsWith(only)) continue;
    const d = path.join(out, "f_" + n); fs.mkdirSync(d, { recursive: true });
    for (let i = 0; i < N; i++) { await pg.evaluate((h) => { document.getElementById("s").innerHTML = h; }, room(i / 30, P)); await pg.screenshot({ path: `${d}/${String(i).padStart(4, "0")}.jpg`, type: "jpeg", quality: 95 }); }
    spawnSync("ffmpeg", ["-y", "-loglevel", "error", "-framerate", "30", "-i", `${d}/%04d.jpg`, "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", path.join(out, n + ".mp4")], { stdio: "inherit" });
    fs.rmSync(d, { recursive: true }); console.log(n, info[n]);
  }
  fs.writeFileSync(path.join(out, "clips_info.json"), JSON.stringify(info, null, 1)); await b.close();
})();
