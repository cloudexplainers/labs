#!/bin/bash
# Builds the lab's small app in $1: tip-split, a page that splits a restaurant bill between friends.
# It ships with one real bug (each share is rounded on its own, so the shares can miss the bill by a cent)
# and six tests, two of which fail because of it. Fixed dates and a neutral author: every run starts the same.
#   make_repo.sh DIR                 the plain repo
#   make_repo.sh DIR agents          + AGENTS.md holding one project rule (keep CHANGELOG.md up to date)
#   make_repo.sh DIR claude          + CLAUDE.md holding the same rule
#   make_repo.sh DIR import          + AGENTS.md holding the rule, and a CLAUDE.md of one line that imports it
#   make_repo.sh DIR split           + AGENTS.md holding the rule, and a CLAUDE.md about something else (no import)
set -euo pipefail
R=$1
RULES=${2:-none}
rm -rf "$R" && mkdir -p "$R" && cd "$R"
git init -q -b main
export GIT_AUTHOR_NAME=Dev GIT_AUTHOR_EMAIL=dev@example.com GIT_COMMITTER_NAME=Dev GIT_COMMITTER_EMAIL=dev@example.com
commit() { git add -A; GIT_AUTHOR_DATE="$1" GIT_COMMITTER_DATE="$1" git commit -qm "$2"; }
mkdir -p test

cat > split.js <<'EOF'
// tip-split: works out what each friend pays. All amounts are dollars.

function round2(amount) {
  return Math.round(amount * 100) / 100;
}

function tipAmount(bill, tipPercent) {
  return round2((bill * tipPercent) / 100);
}

function totalWithTip(bill, tipPercent) {
  return round2(bill + tipAmount(bill, tipPercent));
}

// One amount per person.
function splitBill(bill, tipPercent, people) {
  const total = totalWithTip(bill, tipPercent);
  const share = round2(total / people);
  return Array(people).fill(share);
}

if (typeof module !== "undefined") {
  module.exports = { tipAmount, totalWithTip, splitBill };
}
EOF

cat > index.html <<'EOF'
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <title>tip-split</title>
    <link rel="stylesheet" href="style.css" />
  </head>
  <body>
    <main>
      <h1>Split the bill</h1>
      <label>Bill <input id="bill" type="number" value="100" step="0.01" /></label>
      <label>Tip % <input id="tip" type="number" value="0" /></label>
      <label>People <input id="people" type="number" value="3" min="1" /></label>
      <h2>Each person pays</h2>
      <ul id="shares"></ul>
      <p id="collected"></p>
    </main>
    <script src="split.js"></script>
    <script src="page.js"></script>
  </body>
</html>
EOF

cat > style.css <<'EOF'
body {
  font-family: system-ui, sans-serif;
  background: #f6f5f1;
  color: #1d1d1f;
}

main {
  max-width: 26rem;
  margin: 4rem auto;
  padding: 2rem;
  background: #ffffff;
  border-radius: 12px;
}

label {
  display: block;
  margin: 0.75rem 0;
}

input {
  float: right;
  width: 7rem;
}
EOF

cat > page.js <<'EOF'
// Wires the form to split.js and redraws on every change.
const money = (amount) => "$" + amount.toFixed(2);

function draw() {
  const bill = Number(document.getElementById("bill").value);
  const tip = Number(document.getElementById("tip").value);
  const people = Number(document.getElementById("people").value);
  const shares = splitBill(bill, tip, people);
  document.getElementById("shares").innerHTML = shares.map((s) => "<li>" + money(s) + "</li>").join("");
  const collected = shares.reduce((sum, s) => sum + s, 0);
  document.getElementById("collected").textContent =
    "Collected " + money(collected) + " of " + money(totalWithTip(bill, tip));
}

document.querySelectorAll("input").forEach((input) => input.addEventListener("input", draw));
draw();
EOF

printf '{\n  "name": "tip-split",\n  "private": true,\n  "scripts": {\n    "test": "node --test"\n  }\n}\n' > package.json
printf '# tip-split\n\nA small page that splits a restaurant bill between friends.\n\n- Open `index.html` in a browser to use it.\n- Run the tests with `npm test`.\n' > README.md
commit 2026-11-03T10:00:00 "first version: split a bill between friends"

cat > test/split.test.js <<'EOF'
const test = require("node:test");
const assert = require("node:assert");
const { tipAmount, totalWithTip, splitBill } = require("../split.js");

// Adds a list of dollar amounts up in whole cents, so the check itself has no rounding.
const cents = (amounts) => amounts.reduce((sum, a) => sum + Math.round(a * 100), 0);

test("tip on $50 at 20% is $10", () => {
  assert.strictEqual(tipAmount(50, 20), 10);
});

test("$50 plus a 20% tip is $60", () => {
  assert.strictEqual(totalWithTip(50, 20), 60);
});

test("$60 between 4 people is $15 each", () => {
  assert.deepStrictEqual(splitBill(50, 20, 4), [15, 15, 15, 15]);
});

test("one person pays the whole bill", () => {
  assert.deepStrictEqual(splitBill(80, 10, 1), [88]);
});

test("$100 between 3 people adds up to $100", () => {
  assert.strictEqual(cents(splitBill(100, 0, 3)), 10000);
});

test("$47.50 plus 18% between 4 people adds up to $56.05", () => {
  assert.strictEqual(cents(splitBill(47.5, 18, 4)), 5605);
});
EOF
commit 2026-11-05T09:30:00 "add tests for tips and splits"

if [ "$RULES" != none ]; then
  printf '# Changelog\n\n- First version: split a bill between friends.\n- Added tests for tips and splits.\n' > CHANGELOG.md
  RULE='# Project rules\n\n- After every code change, add one line to CHANGELOG.md that says what changed.\n'
  if [ "$RULES" = agents ] || [ "$RULES" = import ] || [ "$RULES" = split ]; then printf "$RULE" > AGENTS.md; fi
  if [ "$RULES" = split ]; then printf '# Notes for Claude\n\n- Keep answers short.\n' > CLAUDE.md; fi
  if [ "$RULES" = claude ]; then printf "$RULE" > CLAUDE.md; fi
  if [ "$RULES" = import ]; then printf '@AGENTS.md\n' > CLAUDE.md; fi
  commit 2026-11-06T11:00:00 "add a changelog and the project rule"
fi
