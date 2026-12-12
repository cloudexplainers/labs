import { bundle } from "@remotion/bundler";
import { renderMedia, selectComposition } from "@remotion/renderer";
import { readFileSync } from "node:fs";
import path from "node:path";

const rows = JSON.parse(readFileSync("rows.json", "utf8"));
const serveUrl = await bundle({
  entryPoint: path.resolve("src/index.ts") });
for (const row of rows) {
  const composition = await selectComposition({
    serveUrl, id: "Chart", inputProps: row });
  await renderMedia({ composition, serveUrl, codec: "h264",
    inputProps: row, outputLocation: `out/${row.suite}.mp4` });
  console.log(`rendered out/${row.suite}.mp4`);
}
