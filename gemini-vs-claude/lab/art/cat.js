// The cat and the moving-day room, drawn as pure functions of time: the lab's clips and the video's scenes share this file.
// Every part returns an SVG string. No randomness, no timers.
const INK = "#1d1a2b", FUR = "#8f9ab3", FUR2 = "#6d7893", CREAM = "#fbf4e6", PINK = "#ff9aa8", GOLD = "#ffd23f";
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const ease = (x) => { x = clamp(x); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const mix = (a, b, p) => a + (b - a) * p;
const seg = (t, a, b) => clamp((t - a) / (b - a));

/** A sitting cat, facing you. Origin: between its front paws, on the floor. About 230 wide, 330 tall at scale 1.
 *  look: [-1..1, -1..1] pupils; blink 0..1; tail: degrees; paw: {side: 1|-1, x, y} where one front paw reaches; mood: "ok"|"smug"|"wow"|"sad" */
function cat({ x = 0, y = 0, s = 1, look = [0, 0], blink = 0, tail = 0, paw = null, mood = "ok", tilt = 0, flip = 1, squash = 0, extra = "" } = {}) {
  const st = `stroke="${INK}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"`;
  const [lx, ly] = look, open = mood === "smug" ? 0.42 : mood === "wow" ? 1.12 : 1, eo = open * (1 - blink);
  const eye = (cx) => {
    if (eo < 0.12) return `<path d="M${cx - 22} -240 q22 14 44 0" fill="none" ${st}/>`;
    const ry = 25 * eo;
    return `<ellipse cx="${cx}" cy="-240" rx="23" ry="${ry}" fill="${GOLD}" ${st} stroke-width="6"/>` +
      `<ellipse cx="${cx + lx * 9}" cy="${-240 + ly * 7}" rx="${mood === "wow" ? 13 : 9}" ry="${Math.min(ry - 3, 19)}" fill="${INK}"/>` +
      `<circle cx="${cx + lx * 9 + 4}" cy="${-247 + ly * 7}" r="4" fill="#fff"/>` +
      (mood === "smug" ? `<path d="M${cx - 26} ${-240 - ry} h52" ${st}/>` : "");
  };
  const mouth = mood === "wow" ? `<ellipse cx="0" cy="-184" rx="11" ry="13" fill="#7a2f45" ${st} stroke-width="5"/>`
    : mood === "sad" ? `<path d="M-20 -180 q10 -12 20 0 q10 -12 20 0" fill="none" ${st} stroke-width="6"/>`
      : `<path d="M-24 -196 q12 16 24 2 q12 14 24 -2" fill="none" ${st} stroke-width="6"/>`;
  const leg = (side) => {
    const bx = side * 34;
    if (paw && paw.side === side) {
      const px = paw.x, py = paw.y;
      return `<path d="M${bx} -96 Q${mix(bx, px, 0.5)} ${Math.min(-96, py) - 14} ${px} ${py}" fill="none" stroke="${INK}" stroke-width="56" stroke-linecap="round"/>` +
        `<path d="M${bx} -96 Q${mix(bx, px, 0.5)} ${Math.min(-96, py) - 14} ${px} ${py}" fill="none" stroke="${FUR}" stroke-width="43" stroke-linecap="round"/>` +
        `<circle cx="${px}" cy="${py}" r="23" fill="${CREAM}"/><path d="M${px + side * 12} ${py - 9} q${side * 8} 9 0 18" fill="none" ${st} stroke-width="5"/>`;
    }
    return `<path d="M${bx - 24} -110 V-16 q0 16 24 16 q24 0 24 -16 V-110" fill="${FUR}" ${st}/>` +
      `<path d="M${bx - 24} -26 q0 26 24 26 q24 0 24 -26 q-24 -10 -48 0z" fill="${CREAM}" ${st}/><path d="M${bx - 7} -14 v9 M${bx + 8} -14 v9" ${st} stroke-width="5"/>`;
  };
  return `<g transform="translate(${x} ${y}) scale(${s * flip} ${s}) scale(${1 + squash * 0.12} ${1 - squash * 0.14})">` +
    `<g transform="rotate(${tail} 78 -24)"><path d="M70 -26 C150 -10 176 -70 150 -128 C140 -152 112 -146 116 -122" fill="none" stroke="${INK}" stroke-width="47" stroke-linecap="round"/>` +
    `<path d="M70 -26 C150 -10 176 -70 150 -128 C140 -152 112 -146 116 -122" fill="none" stroke="${FUR}" stroke-width="33" stroke-linecap="round"/><path d="M150 -128 C140 -152 112 -146 116 -122" fill="none" stroke="${CREAM}" stroke-width="33" stroke-linecap="round"/></g>` +
    `<path d="M0 -196 C74 -196 104 -96 100 -40 C98 -8 74 0 40 0 H-40 C-74 0 -98 -8 -100 -40 C-104 -96 -74 -196 0 -196z" fill="${FUR}" ${st}/>` +
    `<path d="M0 -170 C34 -170 44 -120 38 -84 C30 -60 -30 -60 -38 -84 C-44 -120 -34 -170 0 -170z" fill="${CREAM}"/>` +
    `<path d="M-94 -78 q18 4 28 14 M-98 -48 q18 2 26 12 M94 -78 q-18 4 -28 14" fill="none" stroke="${FUR2}" stroke-width="9" stroke-linecap="round"/>` +
    leg(-1) + leg(1) +
    `<g transform="rotate(${tilt} 0 -170)">` +
    `<path d="M-60 -166 q60 34 120 0 l-6 20 q-54 26 -108 0z" fill="#ff5d73" ${st} stroke-width="6"/><circle cx="0" cy="-134" r="13" fill="${GOLD}" ${st} stroke-width="5"/>` +
    `<path d="M-92 -262 L-98 -352 L-40 -314 Q0 -328 40 -314 L98 -352 L92 -262 C108 -214 66 -160 0 -160 C-66 -160 -108 -214 -92 -262z" fill="${FUR}" ${st}/>` +
    `<path d="M-84 -292 L-85 -327 L-58 -309z M84 -292 L85 -327 L58 -309z" fill="${PINK}"/>` +
    `<path d="M-14 -316 v24 M0 -320 v32 M14 -316 v24" stroke="${FUR2}" stroke-width="9" stroke-linecap="round"/>` +
    `<path d="M0 -218 C30 -222 50 -200 44 -182 C36 -164 -36 -164 -44 -182 C-50 -200 -30 -222 0 -218z" fill="${CREAM}"/>` +
    eye(-42) + eye(42) + `<path d="M-11 -211 h22 l-11 13z" fill="${PINK}" ${st} stroke-width="5"/>` + mouth +
    `<path d="M-62 -196 l-52 -9 M-62 -184 l-52 6 M62 -196 l52 -9 M62 -184 l52 6" stroke="${INK}" stroke-width="4" stroke-linecap="round"/>` +
    extra + `</g></g>`;
}

/** A key ring. Origin: its middle. */
function keys({ x = 0, y = 0, s = 1, rot = 0 } = {}) {
  const k = (r, c) => `<g transform="rotate(${r})"><path d="M-9 22 h18 v58 l12 7 -12 7 v10 l12 7 -12 7 -9 9 -9 -9z" fill="${c}" stroke="${INK}" stroke-width="6" stroke-linejoin="round"/><circle cx="0" cy="22" r="20" fill="${c}" stroke="${INK}" stroke-width="6"/><circle cx="0" cy="18" r="6" fill="${INK}"/></g>`;
  return `<g transform="translate(${x} ${y}) rotate(${rot}) scale(${s})"><circle r="24" fill="none" stroke="${INK}" stroke-width="15"/><circle r="24" fill="none" stroke="#dfe5ee" stroke-width="6"/>${k(28, "#ffd23f")}${k(-14, "#ffb020")}</g>`;
}

/** An open or shut cardboard box. Origin: middle of its base. 250 wide, 190 tall. shut 0..1 */
function box({ x = 0, y = 0, s = 1, shut = 0, tape = true, glow = null, inside = "" } = {}) {
  const st = `stroke="${INK}" stroke-width="7" stroke-linejoin="round"`, a = mix(-128, 0, ease(shut));
  const flap = (side) => { const r = (a * Math.PI) / 180, L = 122, fx = side * 122, ex = fx - side * Math.cos(r) * L, ey = -186 + Math.sin(r) * L * 0.62;
    return `<path d="M${fx} -186 L${ex} ${ey} L${ex + 0} ${ey + 20} L${fx} -160z" fill="#e9b878" ${st}/>`; };
  return `<g transform="translate(${x} ${y}) scale(${s})">` + (shut < 1 ? `<path d="M-122 -186 h244 v34 h-244z" fill="#8a5a33" ${st}/>` : "") + inside +
    `<path d="M-125 -164 H125 L118 0 H-118z" fill="#d79a5b" ${st}/><path d="M-125 -164 H125 L124 -138 H-124z" fill="#c4864a"/>` +
    (tape ? `<path d="M-24 -160 h48 v62 h-48z" fill="#f5dfb5" opacity="${shut}"/>` : "") +
    `<path d="M62 -58 v-34 m0 0 l-12 14 m12 -14 l12 14 M44 -44 h36" fill="none" stroke="#8a5a33" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>` +
    flap(-1) + flap(1) + (glow ? `<path d="M-137 -200 H137 L128 12 H-128z" fill="none" stroke="${glow}" stroke-width="14" stroke-linejoin="round"/>` : "") + `</g>`;
}

const SPOTS = [470, 960, 1450], FLOOR = 940, SHELF = 430;
/** The clip's plan. start: the box the keys fall in (0-2); swaps: [[a,b],...] places that trade; d: seconds a swap; decoy: the place the cat lands on. */
function plan(P) {
  const t0 = 2.75, end = t0 + P.swaps.length * P.d, jump = end + 0.1, len = jump + 0.75 + 1.1;
  let at = P.start; for (const [a, b] of P.swaps) at = at === a ? b : at === b ? a : at;
  return { t0, end, jump, len, answer: at };
}
/** One frame of the clip, as SVG inside a 1920x1080 canvas. */
function room(t, P) {
  const { t0, end, jump } = plan(P), cx = SPOTS[P.start] - 150;
  const boxes = [0, 1, 2].map((i) => ({ i, place: i, x: SPOTS[i], z: 0, lift: 0 }));
  P.swaps.forEach(([a, b], n) => {
    const p = seg(t, t0 + n * P.d, t0 + (n + 0.94) * P.d); if (p <= 0) return;
    const A = boxes.find((o) => o.place === a), B = boxes.find((o) => o.place === b), e = ease(p), arc = Math.sin(Math.PI * e);
    A.x = mix(SPOTS[a], SPOTS[b], e); B.x = mix(SPOTS[b], SPOTS[a], e); A.z = arc; B.z = -arc;
    if (p >= 1) { A.place = b; B.place = a; A.z = B.z = 0; }
  });
  const push = ease(seg(t, 0.55, 1.45)), fall = seg(t, 1.5, 1.95), kx = mix(cx + 92, SPOTS[P.start], push), shut = seg(t, 2.1, 2.5);
  const ky = fall > 0 ? mix(SHELF - 58, FLOOR - 120, fall * fall) : SHELF - 58;
  const keysNow = fall < 1 ? keys({ x: kx, y: ky, s: 0.8, rot: fall * 200 - 20 }) : "";
  const j = seg(t, jump, jump + 0.7), tx = SPOTS[P.decoy], land = seg(t, jump + 0.62, jump + 0.95);
  const catX = mix(cx, tx, ease(j)), catY = mix(SHELF, FLOOR - 186, j) - Math.sin(Math.PI * j) * 150;
  const paw = t < 1.75 && t > 0.3 ? { side: 1, x: mix(40, 128, push) + 14, y: -40 } : null;
  const c = cat({ x: catX, y: catY, s: 0.92, look: t < 0.5 ? [0, 0] : t < 1.5 ? [0, 0] : t < 2.2 ? [0.7, 1] : t < jump ? [Math.sin(t * 2.2) * 0.7, 0.8] : [0, 0], blink: Math.abs(t - 2.3) < 0.07 || Math.abs(t - end + 0.4) < 0.07 ? 1 : 0,
    tail: Math.sin(t * 3.1) * 9, paw, mood: t > 1.5 && (t < 2.1 || t > jump + 0.8) ? "smug" : "ok", squash: Math.sin(Math.PI * land) });
  const order = [...boxes].sort((a, b) => a.z - b.z);
  const art = order.map((o) => box({ x: o.x, y: FLOOR - 10 + o.z * 78, s: 1 + o.z * 0.14, shut, inside: "" })).join("");
  const behind = j <= 0 ? c : "", front = j > 0 ? c : "";
  return `<rect width="1920" height="1080" fill="#cfe3ef"/><path d="M0 ${FLOOR - 70} H1920 V1080 H0z" fill="#e8c9a0"/><path d="M0 ${FLOOR - 70} H1920" stroke="${INK}" stroke-width="7"/>` +
    `<path d="M0 ${FLOOR + 40} H1920 M300 ${FLOOR - 70} l-70 210 M900 ${FLOOR - 70} l-10 210 M1500 ${FLOOR - 70} l60 210" stroke="#d2ad7d" stroke-width="6"/>` +
    `<g transform="translate(-318 0) scale(0.98)"><rect x="790" y="110" width="230" height="190" rx="10" fill="#fff" stroke="${INK}" stroke-width="8"/><path d="M790 240 q60 -60 115 -8 q55 -44 115 8 v60 h-230z" fill="#8fc79a"/><circle cx="970" cy="154" r="22" fill="#ffd23f"/><rect x="790" y="110" width="230" height="190" rx="10" fill="none" stroke="${INK}" stroke-width="8"/></g>` +
    `<rect x="130" y="${SHELF}" width="1660" height="34" rx="8" fill="#b5764a" stroke="${INK}" stroke-width="7"/><path d="M250 ${SHELF + 34} v54 l54 -54 M1670 ${SHELF + 34} v54 l-54 -54" fill="none" stroke="${INK}" stroke-width="9" stroke-linejoin="round"/>` +
    behind + (fall < 0.75 ? art + keysNow : keysNow + art) + front;
}
if (typeof module !== "undefined") module.exports = { cat, keys, box, room, plan, clamp, ease, mix, seg, SPOTS, FLOOR, SHELF };
