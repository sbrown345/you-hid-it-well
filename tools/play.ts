/**
 * Plays a life by the shortest way through it, in mj, one step beside another, and takes pictures on the way.
 *
 *     bun tools/play.ts school            # needs `mj build .` first; pictures go to out/play/school
 *     bun tools/play.ts between --choice 1
 */
import { mkdirSync, writeFileSync } from "node:fs";
import { LIVES } from "../story/index";
import { route } from "../story/solve";
import { standing } from "../story/stand";
import { HOURS } from "../story/types";

const [id = "school", ...rest] = process.argv.slice(2);
const flag = (name: string, other: string) => (rest.includes(name) ? rest[rest.indexOf(name) + 1]! : other);
const index = LIVES.findIndex((l) => l.id === id);
const life = LIVES[index]!;
const choice = Number(flag("--choice", "0"));
const hide = Number(flag("--hide", "0"));
const out = `out/play/${id}`;
mkdirSync(out, { recursive: true });

const outside = standing(life), within = life.inside && standing(life, true);

const f = (n: number) => n.toFixed(3);
const stand = (at: [number, number, number]) => [
  `set view.play.walk.hero.x ${f(at[0])}`, `set view.play.walk.hero.y ${f(at[1])}`, `set view.play.walk.hero.facing ${f(Math.atan2(Math.sin(at[2]), Math.cos(at[2])))}`,
  "call view.play.walk.settle", ...Array<string>(8).fill("call view.play.walk.repaint 500"), "wait 900ms",
];
const quiet = ["until view.play.walk.held == false 60s"];
const shut = ["until view.play.mShut == 0 20s", "wait 500ms"];
const start = ["wait 800ms", "press enter", "wait 500ms", "set view.pilot true", "until view.play.walk != null 30s", "until view.plates == null 60s", "wait 200ms", ...shut];

const before = [
  ...(index > 0 ? ["school:taught", "school:hid:bell"] : []), ...(index > 1 ? ["house:taught", "house:hid:pond"] : []), ...(index > 2 ? ["fell:taught", "fell:cure", "fell:hid:yew"] : []),
];

// What is known at each point is all there is to a life, so every part of it can be played by itself, side by side.
interface Part {
  name: string;
  hour: number;
  facts: string[];
  steps: (shot: (name: string) => string) => string[];
  /** Where to start from, if it isn't the life's own start. */
  from?: [number, number, number];
  inside?: true;
}
const parts: Part[] = [];
const known = [...before];
const spots = [...life.people.map((p) => ({ id: p.id, person: p })), ...life.places.map((p) => ({ id: p.id, place: p }))];
const full = (facts: string[] = []) => facts.map((x) => `${id}:${x}`);

if (life.last) {
  parts.push({
    name: "hours", hour: 0, facts: [...known],
    steps: (shot) => [1, 2, 3].flatMap((h) => ["tap 233 20", "wait 800ms", ...(h === 1 ? ["press down", "wait 100ms", "press up", "wait 100ms", shot("choosing")] : []), "press enter", "wait 300ms", ...shut, "wait 1s", shot(HOURS[h]!)]),
  });
}
for (const step of route(life)) {
  const spot = spots.find((s) => s.id === step.at)! as { person?: (typeof life.people)[0]; place?: (typeof life.places)[0] };
  const [x, y, , where] = spot.person ? spot.person.at[step.hour]! : [spot.place!.x, spot.place!.y, 0, spot.place!.inside];
  const reach = spot.person ? 1.9 : spot.place!.reach;
  const ends = step.beat.choose?.some((c) => c.ends) ?? false;
  const at = (where ? within! : outside)(x, y, reach);
  parts.push({
    name: step.at, hour: life.last ? HOURS.indexOf(step.hour) : 0, facts: [...known], ...(where ? { from: at, inside: true } : {}),
    steps: (shot) => [
      ...stand(at), `set view.choice ${ends ? choice : step.choice}`, shot("by"), "press enter", "wait 1200ms", shot("says"),
      ...(step.beat.learn || step.beat.act ? [`until view.${step.beat.act?.do === "countUp" ? "play.mDawn" : "play.mPanel.mRings"} != null 40s`, "wait 1500ms", shot("tune")] : []),
      ...(ends ? ["until view.play == null 60s", "wait 2s", shot("ends")] : [...quiet, ...(step.beat.goes ? ["wait 600ms", shot("on-the-way"), "until view.play.mInside == true 30s", ...shut] : []), "wait 300ms", shot("then")]),
      ...[...full(step.beat.gives), ...full(step.beat.choose?.[step.choice]?.gives)].map((x) => `expect storage /${x}/`),
    ],
  });
  known.push(...full(step.beat.gives), ...full(step.beat.choose?.[step.choice]?.gives));
}
for (const [i, spot] of (life.last?.hides ?? []).entries()) {
  parts.push({
    name: `hide-${spot.id}`, hour: 3, facts: [...known],
    steps: (shot) => [
      "tap 233 20", "wait 700ms", "press enter", "wait 300ms", ...shut, "wait 1500ms", shot("last"), `wait ${8 + i * 9}s`, shot("fires"),
      ...stand(outside(spot.x, spot.y, 1.8, spot.z > 1 ? spot.z : 0)), ...(spot.z > 1 ? [`set view.play.walk.up true`, `set view.play.walk.flying true`, `set view.play.walk.hero.z ${f(spot.z + 0.4)}`, "wait 150ms"] : []), shot("hide"), "press enter", "wait 600ms", shot("hidden"),
      "until view.play == null 60s", "wait 1500ms", shot("after"), `expect storage /${id}:hid:${spot.id}/`,
    ],
  });
}

const asking = life.beats.find((b) => b.choose && b.aside);
if (asking) {
  const at = life.people.find((p) => p.id === asking.at)!.at.day!;
  const facts = [...known.filter((x) => !x.startsWith(`${id}:`)), ...full(asking.needs)];
  // Whoever leaves while a question is on the screen is asked again.
  parts.push({
    name: "left-asking", hour: 0, facts,
    steps: (shot) => [
      ...stand(outside(at[0], at[1], 1.9)), "press enter", "until view.play.mPanel.picked == 0 40s", "set view.pilot false", "wait 500ms", "press back", "wait 300ms", shot("back"),
      "relaunch", `expect storage /^(?!.*${id}:${asking.gives![0]}\\b)/`,
    ],
  });
  // A finger picks an answer, where no zone for walking may swallow it.
  parts.push({
    name: "touch", hour: 0, facts,
    steps: (shot) => [
      ...stand(outside(at[0], at[1], 1.9)), "press enter", "until view.play.mPanel.picked == 0 40s", "set view.pilot false", "wait 700ms", shot("asked"),
      "tap 233 390", "wait 900ms", shot("tapped"), "set view.pilot true", ...quiet, `expect storage /${id}:${asking.gives![0]}/`,
    ],
  });
}
// Every door and stair, and the last hour chosen from inside.
for (const [i, b] of life.beats.entries()) {
  const place = life.places.find((p) => p.id === b.at);
  for (const [k, goes] of (b.choose?.map((c) => c.goes) ?? [b.goes]).entries()) {
    if (!goes || !place?.inside || b.needs) continue;
    const from = within!(place.x, place.y, place.reach);
    parts.push({
      name: `go-${b.at}-${k}`, hour: i % 4, facts: [...known], from, inside: true,
      steps: (shot) => [
        ...stand(from), `set view.choice ${k}`, "press enter", "wait 1s", shot("asked"), `until view.play.mInside == ${Boolean(goes.to[3])} 60s`, `until view.play.walk.hero.x > ${goes.to[0] - 0.5} 60s`, `until view.play.walk.hero.x < ${goes.to[0] + 0.5} 60s`, ...shut, "wait 800ms", shot("there"),
        `expect view.play.walk.hero.y > ${goes.to[1] - 0.5}`, `expect view.play.walk.hero.y < ${goes.to[1] + 0.5}`, `expect ${goes.to[3] ? "" : "no "}storage /inside/`,
      ],
    });
  }
}
if (life.inside) {
  parts.push({
    name: "last-from-inside", hour: 3, facts: [...known], from: [life.inside.start[0], life.inside.start[1], (life.inside.start[2] * Math.PI) / 180], inside: true,
    steps: (shot) => ["tap 233 20", "wait 700ms", "press enter", "until view.play.mInside == false 30s", "until view.play.mCount != null 30s", ...shut, "wait 1s", shot("out"), `expect view.play.walk.hero.x < ${life.start[0] + 1}`, "expect view.plates == null", "expect no storage /inside/"],
  });
}
if (life.last?.mercy) {
  parts.push({
    name: "mercy", hour: 3, facts: [...new Set([...known, `${id}:cure`])],
    steps: (shot) => ["tap 233 20", "wait 700ms", "press enter", "wait 300ms", ...shut, "until view.play.mCount.mSpared == true 100s", "wait 300ms", shot("spared"), "wait 12s", shot("later"), "expect view.play.mCount.mAt == 8"],
  });
}

const mj = (process.env.MJ ?? "mj").split(" ");
const only = flag("--only", "");
const todo = parts.map((p, i) => ({ ...p, tag: `${String(i + 1).padStart(2, "0")}-${p.name}` })).filter((p) => p.tag.includes(only));
const failed: string[] = [];
async function play(part: (typeof todo)[0]) {
  const seed = `${out}/${part.tag}.json`;
  writeFileSync(seed, JSON.stringify({ story: { stage: 1 + 2 * index, hour: part.hour, finished: false, facts: part.facts, ...(part.from ? { place: part.from } : {}), ...(part.inside ? { inside: true } : {}) } }));
  const steps = [...start, ...part.steps((name) => `shot ${out}/${part.tag}-${name}.png`)];
  const run = Bun.spawn([...mj, "run", ".", steps.join("; "), "--seed", seed], { stdout: "pipe", stderr: "pipe" });
  const text = (await Promise.all([new Response(run.stdout).text(), new Response(run.stderr).text()])).join("");
  writeFileSync(`${out}/${part.tag}.log`, text);
  const wrong = text.split("\n").filter((l) => /matched":false|Error|failed|no memory/.test(l));
  if ((await run.exited) !== 0 || wrong.length) failed.push(`${part.tag}: ${wrong.join(" | ").slice(0, 600)}`);
}
const queue = [...todo];
await Promise.all(Array.from({ length: 8 }, async () => { for (let p = queue.shift(); p; p = queue.shift()) await play(p); }));
console.log(failed.length ? failed.join("\n") : `${id}: ${todo.length} parts played, nothing wrong. Pictures are in ${out}`);
process.exit(failed.length ? 1 : 0);
