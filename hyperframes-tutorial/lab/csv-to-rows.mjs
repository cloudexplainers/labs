// Turn services.csv into rows.json: one object per row, numbers as numbers.
import { readFileSync, writeFileSync } from "node:fs";
const [header, ...lines] = readFileSync("services.csv", "utf8").trim().split("\n");
const keys = header.split(",");
const rows = lines.map((line) =>
  Object.fromEntries(line.split(",").map((v, i) => [keys[i], isNaN(v) ? v : Number(v)])));
writeFileSync("rows.json", JSON.stringify(rows, null, 2));
console.log(rows.length + " rows written to rows.json");
