// Eight kinds of men. The game and figures/men.py read this same file.
const TYPES = [
  {"id": "rusher", "name": "The Rusher", "line": ["I'M LATE!"], "move": "0 SECONDS", "sky": "#FF6A3D", "emoji": "🏃",
   "say": "Done. Going. Bye."},
  {"id": "shaker", "name": "The Shaker", "line": ["I SHOOK IT", "8 TIMES"], "move": "8 SHAKES", "sky": "#C0F904", "emoji": "👋",
   "say": "Eight. That is the correct number, right?"},
  {"id": "helicopter", "name": "The Helicopter", "line": ["TAKE OFF!"], "move": "100 SHAKES", "sky": "#3F5BFF", "emoji": "🚁",
   "say": "More shaking. Obviously."},
  {"id": "scroller", "name": "The Scroller", "line": ["ONE MORE."], "move": "1 MINUTE WAIT", "sky": "#1E1F55", "emoji": "📱",
   "say": "Gravity will handle it. Look, a dog."},
  {"id": "skimmer", "name": "The Skimmer", "line": ["YEAH, GOT IT."], "move": "SWEEPS, BADLY", "sky": "#FF9BD8", "emoji": "📄",
   "say": "I read the first half of the instructions."},
  {"id": "plumber", "name": "The Plumber", "line": ["IT'S A U-BEND."], "move": "2 SWEEPS", "sky": "#F2BE0A", "emoji": "🔧",
   "say": "Three fingers back. Slide. Repeat."},
  {"id": "perfectionist", "name": "The Perfectionist", "line": ["AND AGAIN."], "move": "5 SWEEPS", "sky": "#FFFFFF", "emoji": "🔍",
   "say": "Twice is for amateurs."},
  {"id": "gentleman", "name": "The Gentleman", "line": ["AFTER YOU."], "move": "ONE DEEP BOW", "sky": "#9B7BFF", "emoji": "🎩",
   "say": "One bows. One does not explain."}
];
if (typeof module !== "undefined") module.exports = { TYPES };
