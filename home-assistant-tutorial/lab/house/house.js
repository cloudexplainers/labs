// The practice house, drawn as one SVG. HOUSE.markup(p) gives the drawing (p: a prefix that keeps its ids apart) and
// HOUSE.draw(root, p, state) puts it in a state. Nothing here moves by itself: whoever calls draw() owns the clock.
const HOUSE = (() => {
  const UP = [190, 396], DOWN = [412, 622];
  const R = {   // x, width, floor, wall colour, floor colour, lamp position, how far its light reaches
    bedroom: { x: 190, w: 510, y: UP, wall: "#8ea6d8", floor: "#b98a5e", lamp: [492, 306], reach: 330 },
    bathroom: { x: 714, w: 376, y: UP, wall: "#8fd0c8", floor: "#dfe9ea", lamp: [890, 206], reach: 330 },
    living: { x: 190, w: 460, y: DOWN, wall: "#eab676", floor: "#a8764a", lamp: [350, 474], reach: 360 },
    kitchen: { x: 664, w: 426, y: DOWN, wall: "#b9d39a", floor: "#d9cdb8", lamp: [790, 474], reach: 340 },
  };
  const INK = "#1b2140";
  const stars = Array.from({ length: 46 }, (_, i) => [(i * 379 + 61) % 1280, (i * 173 + 23) % 300, 0.8 + ((i * 7) % 5) / 4]);
  const rr = (x, y, w, h, r, f, extra = "") => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${f}" ${extra}/>`;

  const window_ = (p, x, y, w, h) => `${rr(x - 6, y - 6, w + 12, h + 12, 6, "#fff7e8")}<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="#9fd4f5"/>
    <g class="${p}night"><rect x="${x}" y="${y}" width="${w}" height="${h}" fill="#1a2656"/><circle cx="${x + w * 0.68}" cy="${y + h * 0.36}" r="${h * 0.17}" fill="#fdf3cf"/></g>
    <path d="M${x + w / 2} ${y}v${h}M${x} ${y + h / 2}h${w}" stroke="#fff7e8" stroke-width="5"/>`;
  const curtain = (x, y, h, c) => `<path d="M${x} ${y}h30q-4 ${h / 2} -14 ${h}h-16z" fill="${c}"/>`;

  const bedroom = (p) => `${window_(p, 330, 226, 92, 74)}${curtain(306, 214, 106, "#e8748a")}<g transform="translate(752 0) scale(-1 1)">${curtain(306, 214, 106, "#e8748a")}</g>
    ${rr(296, 208, 160, 7, 3, "#6b4a34")}
    ${rr(214, 312, 14, 84, 5, "#7a5236")}${rr(222, 358, 214, 26, 6, "#8b5f40")}${rr(228, 384, 10, 12, 2, "#5f4029")}${rr(420, 384, 10, 12, 2, "#5f4029")}
    ${rr(226, 340, 208, 24, 9, "#fbf6ec")}${rr(230, 326, 56, 22, 10, "#ffffff")}
    ${rr(462, 350, 62, 46, 4, "#8b5f40")}${rr(468, 366, 50, 3, 1, "#5f4029")}<circle cx="493" cy="378" r="3" fill="#e9c98b"/>
    ${rr(489, 326, 6, 24, 2, "#6b7280")}<ellipse cx="492" cy="350" rx="13" ry="3" fill="#4b5563"/>
    ${rr(574, 236, 104, 160, 5, "#8b5f40")}<path d="M626 240v152" stroke="#5f4029" stroke-width="3"/><circle cx="618" cy="318" r="3.4" fill="#e9c98b"/><circle cx="634" cy="318" r="3.4" fill="#e9c98b"/>
    ${rr(540, 238, 0, 0, 0, "none")}`;
  const bathroom = () => `<path d="M714 300h376M714 330h376M714 360h376${Array.from({ length: 12 }, (_, i) => `M${745 + i * 31} 300v96`).join("")}" stroke="#ffffff" stroke-opacity=".45" stroke-width="2"/>
    ${rr(744, 244, 58, 66, 29, "#fff7e8")}${rr(750, 250, 46, 54, 23, "#d7f0f6")}<path d="M760 288l22-30" stroke="#fff" stroke-width="5" stroke-linecap="round"/>
    ${rr(738, 334, 70, 14, 6, "#ffffff")}${rr(764, 348, 18, 48, 5, "#eef3f4")}<path d="M766 334v-9q0-7 9-7" stroke="#94a3b8" stroke-width="5" fill="none" stroke-linecap="round"/>
    ${rr(918, 306, 30, 46, 6, "#ffffff")}${rr(914, 300, 38, 9, 4, "#eef3f4")}<path d="M880 346h56v10q-4 18-24 20v20h-24v-20q-10-8-8-30z" fill="#ffffff"/>${rr(876, 340, 58, 8, 4, "#e2e8f0")}
    <path d="M976 352h104v18q0 26-26 26h-52q-26 0-26-26z" fill="#ffffff"/>${rr(970, 346, 116, 10, 5, "#eef3f4")}
    <path d="M972 214h114" stroke="#94a3b8" stroke-width="5"/><path d="M1034 214h50v138h-50q8-30 0-60 8-40 0-78z" fill="#f6a5b4"/><path d="M1050 216v134M1068 216v134" stroke="#e8748a" stroke-width="3"/>`;
  const living = (p) => `${window_(p, 520, 452, 92, 70)}
    ${rr(352, 548, 196, 52, 16, "#4f7fae")}${rr(346, 562, 34, 48, 14, "#3f6c98")}${rr(520, 562, 34, 48, 14, "#3f6c98")}${rr(378, 580, 144, 26, 8, "#6397c8")}${rr(364, 608, 8, 14, 2, INK)}${rr(528, 608, 8, 14, 2, INK)}
    <path d="M604 622v-62" stroke="#5f4029" stroke-width="5"/><path d="M604 566q-34-4-36-40 30 2 36 34 4-40 34-46 2 38-34 52z" fill="#4f9d69"/><path d="M586 594h36l-5 28h-26z" fill="#d9694f"/>
    ${rr(232, 474, 64, 48, 4, "#fff7e8")}<path d="M238 516l16-22 12 14 10-10 14 18z" fill="#7fb3d5"/><circle cx="280" cy="488" r="6" fill="#f2b84b"/>`;
  const kitchen = () => `${rr(690, 542, 214, 80, 4, "#f4efe4")}${rr(684, 532, 326, 12, 4, "#7a5236")}<path d="M761 546v74M832 546v74" stroke="#cfc6b4" stroke-width="3"/>
    ${rr(744, 576, 10, 4, 2, "#94a3b8")}${rr(815, 576, 10, 4, 2, "#94a3b8")}${rr(884, 576, 10, 4, 2, "#94a3b8")}
    ${rr(690, 448, 60, 46, 4, "#f4efe4")}${rr(836, 448, 78, 46, 4, "#f4efe4")}<path d="M875 450v42" stroke="#cfc6b4" stroke-width="3"/>
    <path d="M706 532v-20h26v20z" fill="#d9694f"/><path d="M732 516q12 0 10 10h-10" fill="none" stroke="#d9694f" stroke-width="4"/>
    ${rr(1018, 456, 64, 166, 7, "#e8eef3")}<path d="M1018 520h64" stroke="#b8c4cf" stroke-width="3"/>${rr(1026, 488, 5, 22, 2, "#94a3b8")}${rr(1026, 530, 5, 34, 2, "#94a3b8")}`;
  const washer = (p) => `<g id="${p}washer">${rr(912, 545, 92, 77, 6, "#ffffff")}${rr(912, 545, 92, 15, 6, "#dbe4ea")}<circle cx="958" cy="591" r="25" fill="#94a3b8"/><circle cx="958" cy="591" r="20" fill="#274060"/>
    <g id="${p}drum"><path d="M941 591a17 17 0 0 1 28-13q-8 8-6 16-10 10-22-3z" fill="#f6a5b4"/><path d="M958 608a17 17 0 0 0 16-11q-9-3-16 2z" fill="#9fd4f5"/></g></g>`;

  // someone in striped pyjamas; the origin is the floor between the feet, facing right
  const limb = (id, x, y, w, h, f) => `<g id="${id}" transform="translate(${x} ${y})">${rr(-w / 2, -w / 2, w, h + w / 2, w / 2, f)}`;
  const person = (p) => `<g id="${p}person">
      ${limb(p + "arm2", 0, -88, 11, 25, "#5f86c4")}${limb(p + "fore2", 0, 23, 10, 22, "#5f86c4")}<circle cy="25" r="6" fill="#e8b48f"/></g></g>
      ${limb(p + "leg2", -4, -48, 15, 24, "#5f86c4")}${limb(p + "shin2", 0, 22, 13, 24, "#5f86c4")}<ellipse cx="5" cy="24" rx="11" ry="5.5" fill="#e8748a"/></g></g>
      ${limb(p + "leg1", 4, -48, 16, 24, "#7ba3e0")}${limb(p + "shin1", 0, 22, 14, 24, "#7ba3e0")}<ellipse cx="5" cy="24" rx="12" ry="6" fill="#f08a9e"/></g></g>
      ${rr(-20, -99, 40, 57, 15, "#7ba3e0")}<path d="M-19 -84h38M-20 -71h40M-20 -58h40" stroke="#dbe8ff" stroke-width="4"/>
      <g id="${p}head"><circle cx="1" cy="-117" r="20" fill="#f3c6a2"/><path d="M-19 -115q-6-26 20-26 24 0 21 18-14-8-24-4-4 14-10 18z" fill="#5b3a29"/><path d="M-8 -141l-4-8M2 -142l3-8" stroke="#5b3a29" stroke-width="5" stroke-linecap="round"/>
        <path id="${p}eye" d="M9 -118h7" stroke="${INK}" stroke-width="3" stroke-linecap="round"/><path d="M11 -107h6" stroke="#b5654a" stroke-width="2.6" stroke-linecap="round"/></g>
      ${limb(p + "arm1", 0, -88, 12, 25, "#8fb4ec")}${limb(p + "fore1", 0, 23, 11, 22, "#8fb4ec")}<circle cy="25" r="6.5" fill="#f3c6a2"/>
        <g id="${p}phone">${rr(-2, 22, 11, 19, 2, INK)}${rr(0, 24, 7, 15, 1, "#9fd4f5")}</g></g></g>
    </g>`;

  const room = (id) => { const r = R[id]; return `${rr(r.x, r.y[0], r.w, r.y[1] - r.y[0], 0, r.wall)}${rr(r.x, r.y[1] - 10, r.w, 10, 0, r.floor)}`; };
  const pendant = ([x, y], top) => `<path d="M${x} ${top}v${y - top - 12}" stroke="${INK}" stroke-width="3"/><path d="M${x - 24} ${y + 6}q2-22 24-22t24 22z" fill="#f4efe4" stroke="${INK}" stroke-width="2"/>`;
  const TAGS = [["bedroom_light", 540, 292, "Bedroom lamp"], ["bathroom_light", 890, 250, "Bathroom light"], ["bathroom_motion", 1010, 292, "Motion sensor"], ["living_light", 330, 524, "Living room light"],
    ["kitchen_light", 784, 512, "Kitchen light"], ["front_door", 252, 602, "Door sensor"], ["living_temp", 470, 452, "Thermometer"], ["plug", 1002, 512, "Washing machine plug"]];

  const markup = (p = "h") => `<defs>
      <linearGradient id="${p}day" x2="0" y2="1"><stop stop-color="#8fd0f7"/><stop offset="1" stop-color="#e4f5fb"/></linearGradient>
      <linearGradient id="${p}dark" x2="0" y2="1"><stop stop-color="#0a1030"/><stop offset="1" stop-color="#27356e"/></linearGradient>
      ${Object.entries(R).map(([id, r]) => `<radialGradient id="${p}g-${id}" gradientUnits="userSpaceOnUse" cx="${r.lamp[0]}" cy="${r.lamp[1]}" r="${r.reach}"><stop class="${p}warm-${id}" stop-color="#ffd489" stop-opacity=".62"/><stop offset=".45" class="${p}warm-${id}" stop-color="#ffd489" stop-opacity=".2"/><stop offset="1" stop-color="#ffd489" stop-opacity="0"/></radialGradient>
        <radialGradient id="${p}s-${id}" gradientUnits="userSpaceOnUse" cx="${r.lamp[0]}" cy="${r.lamp[1]}" r="${r.reach * 1.25}"><stop class="${p}s0-${id}" stop-color="#050920"/><stop class="${p}s1-${id}" offset="1" stop-color="#050920"/></radialGradient>
        <clipPath id="${p}c-${id}"><rect x="${r.x}" y="${r.y[0]}" width="${r.w}" height="${r.y[1] - r.y[0]}"/></clipPath>`).join("")}
    </defs>
    <rect x="-400" y="-300" width="2080" height="1320" fill="url(#${p}day)"/><circle class="${p}dayonly" cx="1160" cy="96" r="42" fill="#ffd54a"/>
    <g class="${p}night"><rect x="-400" y="-300" width="2080" height="1320" fill="url(#${p}dark)"/>${stars.map(([x, y, r]) => `<circle cx="${x}" cy="${y}" r="${r}" fill="#fff" opacity=".8"/>`).join("")}<circle cx="1160" cy="96" r="38" fill="#fdf3cf"/><circle cx="1176" cy="86" r="32" fill="#101944"/></g>
    <path d="M-400 640q300-110 640-40t640-20 800-10v460h-2080z" fill="#7fb77e"/><rect x="-400" y="630" width="2080" height="400" fill="#5e9a63"/>
    <g class="${p}night"><path d="M-400 640q300-110 640-40t640-20 800-10v460h-2080z" fill="#16264d"/><rect x="-400" y="630" width="2080" height="400" fill="#111d3f"/></g>
    <path d="M140 188L640 34l500 154z" fill="#c8553d"/><path d="M140 188L640 34l500 154" fill="none" stroke="#8f3a2a" stroke-width="12" stroke-linejoin="round"/>${rr(900, 52, 46, 80, 3, "#a5472f")}<path d="M1140 188L640 34" stroke="#8f3a2a" stroke-width="12"/>
    <circle cx="640" cy="124" r="25" fill="#fff7e8"/><circle cx="640" cy="124" r="18" fill="#ffd489"/><path d="M640 106v36M622 124h36" stroke="#fff7e8" stroke-width="4"/>
    <g class="${p}nightroof"><path d="M134 192L640 28l506 164z" fill="#0a1030"/></g>
    ${rr(172, 184, 936, 446, 4, "#f3e6d0")}
    ${Object.keys(R).map(room).join("")}
    ${rr(700, 236, 14, 160, 0, "#8ea6d8")}${rr(700, 386, 14, 10, 0, "#b98a5e")}${rr(650, 472, 14, 150, 0, "#d9b98a")}${rr(650, 612, 14, 10, 0, "#a8764a")}
    ${bedroom(p)}${bathroom()}${living(p)}${kitchen()}${washer(p)}
    ${pendant(R.living.lamp, 412)}${pendant(R.kitchen.lamp, 412)}${rr(866, 190, 48, 12, 5, "#f4efe4", `stroke="${INK}" stroke-width="2"`)}
    ${rr(1066, 214, 0, 0, 0, "none")}<g id="${p}pir">${rr(1064, 226, 22, 28, 6, "#ffffff", `stroke="${INK}" stroke-width="2"`)}<path d="M1067 243q8 9 16 0z" fill="#cbd5e1"/></g>
    ${rr(436, 474, 34, 22, 5, "#ffffff", `stroke="${INK}" stroke-width="2"`)}<text id="${p}temp" x="453" y="490" text-anchor="middle" font-size="13" font-weight="700" fill="${INK}" font-family="Inter, system-ui, sans-serif">20.5</text>
    ${rr(962, 502, 20, 24, 5, "#ffffff", `stroke="${INK}" stroke-width="2"`)}<path d="M972 526v18" stroke="${INK}" stroke-width="4"/>
    <g id="${p}door"></g>
    ${person(p)}
    <g id="${p}blanket"><path d="M284 340q12-16 40-15h84q28 0 28 16v24H284z" fill="#e8748a"/><path d="M284 340q12-16 40-15l-6 40h-34z" fill="#f6a5b4"/></g>
    <path d="M700 190h14v46h-14zM650 412h14v60h-14z" fill="#f3e6d0"/>${rr(190, 396, 900, 16, 0, "#f3e6d0")}
    ${Object.entries(R).map(([id, r]) => `<g clip-path="url(#${p}c-${id})"><rect id="${p}shade-${id}" x="${r.x}" y="${r.y[0]}" width="${r.w}" height="${r.y[1] - r.y[0]}" fill="url(#${p}s-${id})"/>
      <rect id="${p}glow-${id}" x="${r.x}" y="${r.y[0]}" width="${r.w}" height="${r.y[1] - r.y[0]}" fill="url(#${p}g-${id})" opacity="0"/></g>`).join("")}
    <path class="${p}passage" d="M700 236h14v160h-14zM650 472h14v150h-14z" fill="#050920"/>
    <g class="${p}nightwall"><path d="M172 184h936v6H172zM172 190h18v440h-18zM1090 190h18v440h-18zM190 396h900v16H190zM190 622h900v8H190zM700 190h14v46h-14zM650 412h14v60h-14z" fill="#0a1030"/></g>
    <path d="M474 326l8-32h20l8 32z" fill="#f4efe4" stroke-width="2" stroke="${INK}"/><path class="${p}nightwall" d="M474 326l8-32h20l8 32z" fill="#0a1030" stroke="${INK}" stroke-width="2"/>
    ${Object.entries(R).map(([id, r]) => id === "bedroom" ? `<path id="${p}bulb-${id}" d="M474 326l8-32h20l8 32z" fill="#ffe9a8" opacity="0"/>` : id === "bathroom" ? `<rect id="${p}bulb-${id}" x="868" y="192" width="44" height="10" rx="4" fill="#fff3c4" opacity="0"/>` : `<g id="${p}bulb-${id}" opacity="0"><path d="M${r.lamp[0] - 24} ${r.lamp[1] + 6}q2-22 24-22t24 22z" fill="#ffe9a8"/><circle cx="${r.lamp[0]}" cy="${r.lamp[1] + 8}" r="9" fill="#fff8dc"/></g>`).join("")}
    ${rr(500, 334, 40, 17, 4, "#10142b")}<text id="${p}clock" x="520" y="347" text-anchor="middle" font-size="13" font-weight="800" fill="#ff6b5e" font-family="'JetBrains Mono', ui-monospace, monospace">3:07</text>
    <circle id="${p}led" cx="1075" cy="234" r="3.6" fill="#ef4444" opacity="0"/><g id="${p}rays" opacity="0" fill="none" stroke="#ff7a6b" stroke-width="4" stroke-linecap="round"><path d="M1054 232q-9 9-6 21"/><path d="M1040 226q-15 15-10 35"/><path d="M1026 220q-21 21-14 49"/></g>
    <circle id="${p}plugled" cx="972" cy="511" r="3.4" fill="#22c55e" opacity="0"/>
    <g id="${p}watts" opacity="0">${rr(988, 498, 98, 30, 15, "#10142b")}<text x="1037" y="519" text-anchor="middle" font-size="18" font-weight="800" fill="#86efac" font-family="Inter, system-ui, sans-serif"></text></g>
    <g id="${p}tags">${TAGS.map(([id, x, y, t]) => { const w = t.length * 8.9 + 24; const cx = Math.min(1086 - w / 2, Math.max(196 + w / 2, x)); return `<g class="${p}tag" id="${p}tag-${id}">${rr(cx - w / 2, y - 15, w, 30, 15, "#ffffff", `stroke="${INK}" stroke-width="2.5"`)}<text x="${cx}" y="${y + 6}" text-anchor="middle" font-size="16.5" font-weight="700" fill="${INK}" font-family="Inter, system-ui, sans-serif">${t}</text></g>`; }).join("")}</g>`;

  const mix = (a, b, t) => a + (b - a) * t;
  const warm = (k) => { const t = Math.min(1, Math.max(0, (k - 2200) / 4300)); return `rgb(255 ${Math.round(mix(196, 244, t))} ${Math.round(mix(112, 232, t))})`; };
  const POSE = {   // angles: leg1, shin1, leg2, shin2, arm1, fore1, arm2, fore2; lift: how far the hips drop
    stand: { a: [0, 0, 0, 0, 0, 0, 0, 0], lift: 0 },
    walk: (s) => ({ a: [28 * Math.sin(s), 14 * Math.max(0, -Math.sin(s + 0.6)) * 2, -28 * Math.sin(s), 14 * Math.max(0, Math.sin(s + 0.6)) * 2, -24 * Math.sin(s), -14, 24 * Math.sin(s), -14], lift: -Math.abs(Math.sin(s)) * 3 }),
    grope: (s) => ({ ...POSE.walk(s * 0.8), a: [...POSE.walk(s * 0.8).a.slice(0, 4), -86 + 9 * Math.sin(s * 1.7), 6, -74 - 9 * Math.sin(s * 1.3), 4] }),
    sit: { a: [-86, 86, -82, 82, -42, -62, -30, -70], lift: 21 },
    wave: (s) => ({ a: [-86, 86, -82, 82, -150 + 26 * Math.sin(s), -14 + 18 * Math.sin(s), -208 - 26 * Math.sin(s), 14 - 18 * Math.sin(s)], lift: 21 }),
    wavestand: (s) => ({ a: [0, 0, 0, 0, -150 + 26 * Math.sin(s), -14, -208 - 26 * Math.sin(s), 14], lift: 0 }),
  };
  const draw = (root, p, st) => {
    const $ = (id) => root.querySelector("#" + p + id), all = (c) => root.querySelectorAll("." + p + c);
    const night = st.night ?? 1;
    all("night").forEach((e) => e.setAttribute("opacity", night));
    all("dayonly").forEach((e) => e.setAttribute("opacity", 1 - night));
    all("nightwall").forEach((e) => e.setAttribute("opacity", 0.55 * night));
    all("passage").forEach((e) => e.setAttribute("opacity", 0.72 * night));
    all("nightroof").forEach((e) => e.setAttribute("opacity", 0.5 * night));
    for (const id of Object.keys(R)) {
      const b = Math.max(0, Math.min(1, st.b?.[id] ?? 0)), lit = b ? 0.34 + 0.66 * Math.pow(b, 0.7) : 0, c = warm(st.k?.[id] ?? 2700);
      all("s0-" + id).forEach((e) => e.setAttribute("stop-opacity", 0.8 * night * (1 - lit)));
      all("s1-" + id).forEach((e) => e.setAttribute("stop-opacity", 0.8 * night * (1 - lit * mix(0.35, 0.9, b))));
      all("warm-" + id).forEach((e) => e.setAttribute("stop-color", c));
      $("glow-" + id).setAttribute("opacity", lit * mix(0.45, 1, night));
      $("bulb-" + id).setAttribute("opacity", Math.min(1, b * 2.4));
    }
    // the person
    const pose = st.pose ?? "stand", s = st.step ?? 0, P = typeof POSE[pose] === "function" ? POSE[pose](s) : POSE[pose] ?? POSE.stand;
    const floor = st.down ? DOWN[1] - 10 : UP[1] - 10, dir = st.dir ?? 1, x = st.px ?? 310;
    const seat = st.down ? 14 : 0;
    $("person").setAttribute("transform", pose === "lie" ? `translate(388 349) rotate(-90) scale(1 1)` : `translate(${x} ${floor + P.lift - seat * (P.lift ? 1 : 0)}) scale(${dir} 1)`);
    const at = { leg1: [4, -48], shin1: [0, 22], leg2: [-4, -48], shin2: [0, 22], arm1: [0, -88], fore1: [0, 23], arm2: [0, -88], fore2: [0, 23] };
    Object.keys(at).forEach((k, i) => $(k).setAttribute("transform", `translate(${at[k][0]} ${at[k][1]}) rotate(${P.a[i]})`));
    $("phone").setAttribute("opacity", pose === "sit" ? 1 : 0);
    $("eye").setAttribute("d", pose === "wave" || pose === "wavestand" || st.awake ? "M12 -121v5" : "M9 -118h7");
    $("blanket").setAttribute("transform", pose === "lie" ? "" : "translate(0 13) translate(360 365) scale(1 .62) translate(-360 -365)");
    // the things
    $("led").setAttribute("opacity", st.motion ? 1 : 0);
    $("rays").setAttribute("opacity", st.rays ?? (st.motion ? 0.9 : 0));
    const w = st.watts ?? 1, on = w > 2.5 || st.washing;
    $("washer").setAttribute("transform", w > 300 && w < 1000 ? `translate(${2 * Math.sin((st.t ?? 0) * 60)} ${Math.abs(1.4 * Math.sin((st.t ?? 0) * 47))})` : "");
    $("drum").setAttribute("transform", `rotate(${st.drum ?? 0} 958 591)`);
    $("plugled").setAttribute("opacity", 1);
    $("watts").setAttribute("opacity", on || st.showWatts ? 1 : 0);
    $("watts").querySelector("text").textContent = Math.round(w).toLocaleString("en-US") + " W";
    $("temp").textContent = (st.temp ?? 20.5).toFixed(1);
    $("clock").textContent = st.clock ?? (night > 0.5 ? "3:07" : "11:20");
    const o = st.door ?? 0;
    $("door").innerHTML = `${rr(172, 502, 18, 118, 2, o > 0.05 ? "#ffd489" : "#8f3a2a")}<path d="M190 502l${58 * o} ${10 * o}v${108}l-${58 * o} ${-0}z" fill="#c8553d" stroke="${INK}" stroke-width="2"/>${rr(191, 512, 6, 18, 2, "#ffffff", `stroke="${INK}" stroke-width="1.5"`)}`;
    all("tag").forEach((e, i) => { const v = Array.isArray(st.tags) ? st.tags[i] ?? 0 : st.tags ?? 0; e.setAttribute("opacity", v); });
  };
  return { markup, draw, R, TAGS, UP, DOWN };
})();
