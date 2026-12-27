// Runs the JavaScript model 90 times at each setting and prints the endings,
// to compare with the Python counts in results/meeting_share.json.
//   node try-it/check.js
const fs = require("fs");
const path = require("path");
const M = require("./model.js");

const WORLDS = 90;
const STEPS = 10000;
const rows = [];
for (let i = 0; i <= 20; i++) {
  const share = Math.round(5 * i) / 100;
  for (const [name, rule] of [["away from 50", "middle"], ["away from the other camp", "other"]]) {
    const count = { "one extreme": 0, "two extremes": 0, middle: 0, other: 0 };
    let inside = 0;
    for (let w = 0; w < WORLDS; w++) {
      // The seeds are arbitrary.
      const seed = 1000003 * (w + 1) + Math.round(share * 100) * 7919 + (rule === "middle" ? 1 : 2);
      const world = M.createWorld(rule, share, seed);
      for (let t = 0; t < STEPS; t++) world.step();
      count[world.ending()]++;
      inside += world.shareInside();
    }
    rows.push({ rule: name, paired_inside_own_camp: share, meetings_inside_own_camp: +(inside / WORLDS).toFixed(4), worlds: WORLDS, ...count });
    console.log(name.padEnd(26), "paired", share.toFixed(2), "meetings", ((100 * inside) / WORLDS).toFixed(1) + "%", JSON.stringify(count));
  }
}
fs.writeFileSync(path.join(__dirname, "..", "results", "meeting_share_js.json"), JSON.stringify(rows, null, 1));
