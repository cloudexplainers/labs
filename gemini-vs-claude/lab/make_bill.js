// Draws the vet's bill as a slightly crooked, creased paper receipt: bill.png. The lines come from policy.py's BILL.
const { chromium } = require("playwright");
const B = [["Exam fee", "68.00"], ["X-ray, 2 views", "214.00"], ["Overnight care", "180.00"], ["Pain medicine", "42.50"], ["Cone", "18.00"]];
(async () => { const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1100, height: 1400 } });
  await p.setContent(`<body style="margin:0;background:#8a6a4c;height:1400px;display:grid;place-items:center"><div style="transform:rotate(-3.2deg) skewY(.6deg);width:760px;padding:60px 64px;background:linear-gradient(176deg,#fffdf6 0 31%,#efe9da 31.4%,#fffdf6 33% 66%,#ece5d3 66.5%,#fdfaf1 68%);box-shadow:0 20px 40px #0006;font:32px/1.7 'DejaVu Sans Mono',monospace;color:#2a2733">
  <div style="text-align:center;font-weight:700;font-size:44px">MAPLE STREET VET</div><div style="text-align:center;font-size:26px">Dec 14, 2026 &nbsp; Patient: cat, grey</div><hr style="border:0;border-top:3px dashed #888;margin:26px 0">
  ${B.map(([n, a]) => `<div style="display:flex;justify-content:space-between"><span>${n}</span><span>${a}</span></div>`).join("")}<hr style="border:0;border-top:3px dashed #888;margin:26px 0">
  <div style="display:flex;justify-content:space-between;font-weight:700;font-size:40px"><span>TOTAL</span><span>$522.50</span></div><div style="font-size:26px;margin-top:20px">Paid by card. Thank you!<br>Found: 1 hair tie (pink)</div></div>`);
  await p.screenshot({ path: process.argv[2] || "bill.png" }); await b.close(); })();
