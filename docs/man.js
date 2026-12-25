// The man, the marker he is drawn with, and nothing else. The same shapes as figures/style.py.
const INK = "#000", LIME = "#C0F904", SKY = "#26ACFE", NAVY = "#1E1F55", PEE = "#F2BE0A";
const LOOKS = { worried: [1, 1, "o"], happy: [-.2, -.2, "smile"], smug: [-1.1, .5, "smirk"], scared: [1.5, 1.5, "wave"], flat: [0, 0, "flat"], sad: [1.4, 1.4, "frown"], yell: [-1.2, -1.2, "yell"], relief: [.4, .4, "smile", true] };

// A marker that never goes the same way twice. boil changes a few times a second, so the lines seem alive.
function Marker(g) {
  const m = { g, boil: 0, amp: .95 };
  const wob = (x, y) => { const b = m.boil * 2.1; return [x + m.amp * (Math.sin(x * .11 + y * .07 + b) + .6 * Math.sin(y * .31 - x * .05 + b * 2)), y + m.amp * (Math.sin(y * .12 - x * .06 + b * 1.7) + .6 * Math.sin(x * .29 + y * .04 - b))]; };
  m.path = (pts, close = true) => {                             // long straight lines get extra points to wobble
    const T = g.getTransform(), d = window.devicePixelRatio || 1, s = Math.hypot(T.a, T.b) / Math.min(3, d) || 1, n = pts.length; g.beginPath();
    for (let i = 0; i < n + (close ? 0 : -1); i++) {
      const [x, y] = pts[i], [X, Y] = pts[(i + 1) % n], c = Math.max(1, Math.min(60, Math.round(Math.hypot(X - x, Y - y) * s / 9)));
      for (let j = 0; j < c; j++) { const u = x + (X - x) * j / c, v = y + (Y - y) * j / c, [a, b] = wob(u * s, v * s); g.lineTo(a / s, b / s); }
    }
    if (close) g.closePath(); else { const [a, b] = wob(pts[n - 1][0] * s, pts[n - 1][1] * s); g.lineTo(a / s, b / s); }
  };
  m.paint = (fill, lw, ink = INK) => { g.lineJoin = g.lineCap = "round"; if (fill) { g.fillStyle = fill; g.fill(); } if (lw) { g.strokeStyle = ink; g.lineWidth = lw; g.stroke(); } };
  m.shape = (pts, fill, lw, ink) => { m.path(pts); m.paint(fill, lw, ink); };
  m.line = (pts, lw, ink) => { m.path(pts, false); m.paint(null, lw, ink); };
  m.dot = (x, y, r, fill, lw, ry = r) => m.shape(Array.from({ length: 28 }, (_, i) => [x + r * Math.cos(i * Math.PI / 14), y + ry * Math.sin(i * Math.PI / 14)]), fill, lw);
  m.drop = (x, y, r, lw) => m.shape([[0, -2.1], [.13, -1.8], [.5, -1.05], [.9, -.3], [1, .2], [.72, .78], [0, 1.05], [-.72, .78], [-1, .2], [-.9, -.3], [-.5, -1.05], [-.13, -1.8]].map(([a, b]) => [x + a * r, y + b * r]), PEE, lw);
  return m;
}
// A curve through every point.
function curve(p, n = 7) {
  const q = i => p[Math.min(Math.max(i, 0), p.length - 1)], out = [];
  for (let i = 0; i < p.length - 1; i++) for (let j = 0; j < n; j++) { const t = j / n, [a, b, c, d] = [q(i - 1), q(i), q(i + 1), q(i + 2)]; out.push([0, 1].map(k => .5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3))); }
  return out.push(p[p.length - 1]), out;
}
const MAN = {
  body: [...curve([[-60, 640], [-30, 530], [45, 468], [110, 446], [170, 436]]), ...curve([[310, 436], [370, 446], [440, 470], [520, 530], [550, 640]])],
  head: [...curve([[74, 190], [75, 262], [82, 330], [104, 390], [150, 450], [232, 482], [312, 456], [358, 392], [382, 335], [402, 278], [406, 190]]), [300, 205], [180, 200]],
  hat: [...curve([[62, 232], [60, 190], [73, 145], [64, 98], [45, 72]]), ...curve([[45, 72], [75, 44], [145, 24], [207, 15]]), ...curve([[207, 15], [214, 52], [236, 90], [258, 96], [284, 88], [308, 54], [335, 25]]), ...curve([[335, 25], [392, 34], [440, 58], [458, 82]]), ...curve([[458, 82], [448, 128], [430, 166], [420, 208], [412, 250]]), [335, 225], [195, 198], [110, 215]],
  rims: [curve([[45, 72], [90, 75], [150, 57], [190, 38], [207, 15]]), curve([[335, 25], [346, 48], [392, 72], [425, 82], [458, 82]])],
  folds: [[[255, 97], [253, 130], [236, 160], [229, 192]], [[85, 152], [108, 128], [160, 104]], [[92, 169], [146, 141]], [[274, 112], [261, 143]], [[358, 104], [378, 104], [396, 128], [415, 152]], [[402, 104], [415, 114], [424, 129]]].map(f => curve(f)),
  band: [...curve([[60, 226], [110, 205], [195, 187], [258, 194], [335, 217], [412, 247]]), ...curve([[406, 284], [340, 259], [270, 232], [228, 223], [172, 224], [112, 238], [70, 264], [58, 252]])],
};
// Chin at (x, y), 500 k wide. gear is what he brought with him.
function drawMan(m, x, y, k, { look = "worried", wet = 0, gaze = [0, 0], turn = 0, skin = SKY, blink = false, gear = null } = {}) {
  const g = m.g, [L, R, mouth, shut] = LOOKS[look], lw = Math.max(2.6, 6.2 * k ** .5) / k, [gx, gy] = gaze; g.save(); g.translate(x, y); g.rotate(turn);
  g.save(); g.scale(k, k); g.translate(-235, -480);
  if (gear === "helicopter") m.line([[262, 96], [262, -22]], lw * 2.4);
  m.shape(MAN.body, gear === "rusher" ? "#fff" : gear === "gentleman" ? NAVY : skin, lw); m.dot(66, 311, 24, skin, lw, 33); m.dot(400, 320, 24, skin, lw, 33); m.shape(MAN.head, skin, lw);
  m.line([[125, 268 + 9 * L], [211, 266 - 9 * L]], 11); m.line([[260, 280 - 12 * R], [350, 280 + 13 * R]], 11);
  for (const [X, Y] of [[167, 342], [298, 346]]) if (blink || shut) m.line(curve([[X - 22, Y + 4], [X, Y + 14], [X + 22, Y + 4]]), 9); else { m.dot(X + gx * 9, Y + gy * 9, 21, INK, 0, 37); m.dot(X + gx * 17, Y - 16 + gy * 17, 5.5, "#fff", 0); }
  m.dot(230 + gx * 7, 380 + gy * 5, 22, skin, lw * .95, 18);
  const X = 231 + gx * 6, Y = 426 + gy * 4, line = p => m.line(curve(p.map(([a, b]) => [X + a, Y + b])), 9);
  if (mouth === "o") m.dot(X, Y, 16, INK, 0, 14);
  if (mouth === "smile") line([[-34, -10], [-14, 6], [14, 6], [34, -10]]);
  if (mouth === "smirk") line([[-22, 5], [6, 5], [34, -12]]);
  if (mouth === "flat") line([[-24, 0], [24, 0]]);
  if (mouth === "frown") line([[-28, 10], [-10, -4], [10, -4], [28, 10]]);
  if (mouth === "wave") line([[-34, 4], [-20, -6], [-6, 6], [8, -6], [22, 6], [34, -4]]);
  if (mouth === "yell") m.shape([[-34, -12], [0, -20], [34, -12], [24, 20], [-24, 20]].map(([a, b]) => [X + a, Y + b]), INK, 0);
  m.shape(MAN.hat, "#fff", lw); MAN.rims.forEach(p => m.line(p, lw * .8)); MAN.folds.forEach(p => m.line(p, lw * .7));
  if (wet) for (const [a, b, r] of [[.45, -.75, .85], [-.75, .25, .8], [.5, 1.05, .6], [0, 0, .95]]) m.dot(332 + a * 17 * wet, 152 + b * 17 * wet, r * 17 * wet, PEE, 0);
  m.shape(MAN.band, NAVY, lw);
  const spun = (x, y, a, f) => { g.save(); g.translate(x, y); g.rotate(a); f(); g.restore(); }, box = (x, y, w, h, c, l = lw) => m.shape([[x, y], [x + w, y], [x + w, y + h], [x, y + h]], c, l), fist = (x, y) => { m.dot(x, y, 44, skin, lw, 40); for (const i of [-1, 0, 1]) m.line([[x + 7, y + i * 18], [x + 32, y + i * 18]], lw * .7); }, RED = "#D9281C";
  if (gear === "rusher") { m.shape([[168, 452], [235, 520], [300, 452], [330, 470], [290, 556], [235, 524], [180, 556], [140, 470]], "#fff", lw); m.shape([[214, 508], [256, 508], [252, 536], [262, 640], [208, 640], [218, 536]], RED, lw); }
  if (gear === "helicopter") { const w = 30 + 90 * Math.abs(Math.cos(performance.now() / 45)); m.dot(262 - w, -24, w, "#fff", lw, 17); m.dot(262 + w, -24, w, "#fff", lw, 17); m.dot(262, -26, 17, PEE, lw); }
  if (gear === "scroller") { spun(70, 436, -.12, () => { box(-56, -84, 112, 176, INK); box(-43, -68, 86, 138, "#8FD8FF", 0); m.dot(0, 0, 26, "#fff", lw * .8); m.shape([[-8, -13], [-8, 13], [14, 0]], INK, 0); }); fist(18, 474); }
  if (gear === "skimmer") { spun(424, 420, .14, () => { box(-86, -92, 172, 200, "#fff"); for (let i = 0; i < 7; i++) m.line([[-66, -62 + i * 25], [62 - i % 2 * 30, -62 + i * 25]], lw * .9, i < 2 ? INK : "#CFCFCF"); }); fist(500, 452); }
  if (gear === "plumber") { spun(420, 404, .42, () => { box(-19, -30, 38, 170, RED); m.shape([[-46, -40], [-52, -96], [-30, -126], [-16, -122], [-16, -84], [20, -84], [20, -122], [36, -124], [54, -92], [46, -40], [20, -22], [-20, -22]], "#D6DAE4", lw); }); fist(402, 462); }
  if (gear === "perfectionist") { for (const [X, Y] of [[167, 342], [298, 346]]) m.dot(X, Y, 56, null, lw * 1.5); m.line([[222, 336], [243, 337]], lw * 1.5); m.line([[112, 334], [84, 318]], lw * 1.5); m.line([[354, 340], [384, 328]], lw * 1.5); }
  if (gear === "gentleman") {
    m.shape(curve([[231, 398], [258, 392], [290, 404], [318, 388], [330, 368], [326, 402], [296, 424], [256, 418], [231, 408], [206, 418], [166, 424], [136, 402], [132, 368], [144, 388], [172, 404], [204, 392], [231, 398]]), INK, 0);
    m.path(Array.from({ length: 28 }, (_, i) => [298 + 52 * Math.cos(i * Math.PI / 14), 346 + 52 * Math.sin(i * Math.PI / 14)])); m.paint(null, lw * 1.3, "#FFE27A");
    m.shape([[232, 510], [164, 476], [164, 544]], RED, lw); m.shape([[238, 510], [306, 476], [306, 544]], RED, lw); m.dot(235, 510, 18, RED, lw);
    spun(262, 88, -.16, () => { box(-62, -112, 124, 116, INK); box(-62, -36, 124, 26, RED, 0); box(-104, -8, 208, 24, INK); });
  }
  g.restore();
  g.restore();
}
