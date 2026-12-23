/**
 * Leaves the game in every way there is and comes back, and jumps to every step of the story.
 *
 *     bun tools/saves.ts            # needs `mj build .` first; pictures go to out/saves
 */
import { mkdirSync, writeFileSync } from "node:fs";
import { chapters } from "../story/jumps";
import { school } from "../story/school";

const out = "out/saves";
mkdirSync(out, { recursive: true });

interface Part { name: string; story?: object; steps: string[] }
const shot = (name: string) => `shot ${out}/${name}.png`;
const inPlay = ["until view.play.walk != null 30s", "until view.play.mShut == 0 20s"];
const carryOn = ["wait 1s", "press enter", ...inPlay, "expect view.plates == null"];
const near = (what: string, value: number) => [`expect ${what} > ${value - 0.6}`, `expect ${what} < ${value + 0.6}`];
const at = (x: number, y: number) => [...near("view.play.walk.hero.x", x), ...near("view.play.walk.hero.y", y)];
const life = { stage: 1, hour: 1, finished: false, facts: ["school:named"], place: [5.0, -4.0, 1.2] };
const old = { story: { stage: 5, hour: 2, finished: false, facts: ["school:taught", "house:taught"] } };
const page = ["press enter", "wait 700ms"];

const parts: Part[] = [
  { name: "opening", steps: ["wait 1s", ...Array(10).fill(page).flat(), "expect view.story.page > 0", shot("opening-before"), "relaunch", "wait 1s", shot("opening-title"), "press enter", "wait 1s", "expect view.plates.mAt > 0", shot("opening-after")] },
  { name: "rest", story: life, steps: [...carryOn, ...at(5, -4), "expect view.play.world.shop.hour == 1", "hold up 900ms", "wait 2500ms", shot("rest-before"), "storage story", "expect storage /place/", "relaunch", "wait 1s", shot("rest-title"), "press enter", ...inPlay, "expect view.plates == null", "wait 500ms", shot("rest-after"), "expect view.play.walk.hero.x > 6"] },
  { name: "inside", story: { ...life, facts: ["school:ammu", "school:listened"], place: [-55, -40, 1.5], inside: true }, steps: [...carryOn, ...at(-55, -40), "expect view.play.mInside == true", "hold up 700ms", "wait 2500ms", shot("inside-before"), "relaunch", ...carryOn, "expect view.play.mInside == true", shot("inside-after"), "press back", "wait 300ms", "press back", "wait 500ms", "open", ...carryOn, "expect view.play.mInside == true"] },
  { name: "before-the-vault", story: { ...life, facts: ["school:ammu", "school:wet", "school:line"] }, steps: [...carryOn, "expect view.play.mInside == false", "hold up 700ms", "wait 2500ms", "expect storage /school:read/"] },
  { name: "back", story: life, steps: [...carryOn, "press back", "wait 300ms", shot("back"), "press back", "wait 500ms", "open", ...carryOn, ...at(5, -4)] },
  { name: "covered", story: life, steps: [...carryOn, "suspend 5s", "wait 300ms", "expect view.title == null", ...inPlay, ...at(5, -4), shot("covered")] },
  { name: "old-save", story: old.story, steps: ["wait 1s", "press enter", "wait 500ms", "expect view.plates != null", "expect view.story.stage == 5"] },
  { name: "start-again", story: old.story, steps: ["wait 1s", "press down", "wait 200ms", shot("start-again"), "press enter", "wait 1s", "press enter", "wait 1s", "relaunch", "expect view.story.stage == 5"] },
  {
    name: "last-hour", story: { stage: 1, hour: 3, finished: false, facts: ["school:ready", "school:line"], place: [5, -4, 0] },
    steps: [...carryOn, "tap 233 20", "wait 700ms", "press enter", "wait 300ms", "until view.play.mCount != null 20s", "until view.play.mShut == 0 20s", "wait 6s", "relaunch", "wait 1s", "press enter", "wait 500ms", "set view.pilot true", ...inPlay, "until view.plates == null 60s", "wait 1500ms", "expect view.play.mCount != null", shot("last-hour"), ...at(school.start[0], school.start[1])],
  },
  { name: "aside", story: life, steps: ["wait 1s", "hold up 1s", "wait 500ms", shot("menu"), "select Kept", "wait 1500ms", "expect view.story.stage == 8", "relaunch", "wait 1s", "hold up 1s", "wait 500ms", shot("menu-aside"), "select Back to my game", "wait 500ms", ...inPlay, "expect view.story.stage == 1", ...at(5, -4), "expect no storage /aside/"] },
  {
    name: "sound", story: life,
    steps: [
      "wait 1s", "expect view.mSound.on == false", shot("sound-off"), "press up", "wait 200ms", shot("sound-picked"), "press enter", "wait 300ms", "expect view.mSound.on == true", "expect view.play == null", shot("sound-on"), "relaunch", "wait 1s", "expect view.mSound.on == true",
      "tap 233 28", "wait 200ms", "expect view.mSound.on == false", "expect view.play == null", "press enter", ...inPlay, "press back", "wait 200ms", "press down", "wait 300ms", "expect view.mSound.on == true", shot("sound-play"), "tap 233 28", "wait 300ms", "expect view.mSound.on == false", ...at(5, -4), "expect view.play.world.shop.hour == 1", "wait 3s", "press down", "wait 200ms", "expect view.mSound.on == false",
    ],
  },
  { name: "sound-in-pictures", steps: ["wait 1s", "press enter", "wait 2500ms", "expect view.plates != null", "tap 233 28", "wait 200ms", "expect view.mSound.on == true", "expect view.plates.mAt == 0", shot("sound-pictures")] },
  // A look at the ending through the chapters must not cost the player their own game (found with a TLA+ model of the saves).
  { name: "jumped-to-the-end", story: life, steps: ["wait 1s", "hold up 1s", "wait 500ms", "select Given away", "wait 1s", "expect view.story.stage == 9", ...Array(45).fill(page).flat().slice(0, 90), "until view.story.stage == 1 5s", "expect no storage /aside/", "relaunch", ...carryOn, ...at(5, -4)] },
  { name: "no-room-after-start-again", story: life, steps: ["wait 1s", "press down", "wait 200ms", "press enter", "wait 1s", "expect view.story.stage == 0", "call view.noRoom", "wait 1500ms", "expect view.story.stage == 1", "hold up 1s", "wait 500ms", "select Kept", "wait 1s", "expect storage /aside=.*stage=>1/"] },
  { name: "sunrise-left", story: { stage: 7, hour: 0, finished: false, facts: ["between:asked", "between:sung"], place: [0, -12.98, 3.14] }, steps: [...carryOn, "press enter", "set view.pilot true", "until view.play.world.shop.hour == 2 60s", "relaunch", ...carryOn, "expect view.play.world.shop.hour == 0", ...at(0, -12.98)] },
];
for (const [i, chapter] of chapters().entries()) {
  for (const [j, jump] of chapter.jumps.entries()) {
    const name = `jump-${i}-${j}`;
    const steps = ["wait 1s", "hold up 1s", "wait 400ms", ...Array(i).fill("press down; wait 80ms"), "press enter", "wait 400ms"];
    if (chapter.jumps.length > 1) steps.push(...Array(j).fill("press down; wait 80ms"), "press enter", "wait 400ms");
    steps.push(`expect view.story.stage == ${i}`);
    if (jump.at) steps.push(...inPlay, ...at(jump.at[0], jump.at[1]), "wait 600ms", shot(name), "press enter", "wait 600ms", "expect view.play.mPanel != null");
    else if (chapter.jumps.length > 1) steps.push("set view.pilot true", ...inPlay, "until view.plates == null 60s", "wait 300ms", shot(name));
    else steps.push("wait 700ms", "expect view.plates != null", shot(name));
    parts.push({ name, steps });
  }
}

const mj = (process.env.MJ ?? "mj").split(" ");
const only = process.argv[2] ?? "";
const todo = parts.filter((p) => p.name.includes(only));
const failed: string[] = [];
async function play(part: Part) {
  const seed = `${out}/${part.name}.json`;
  writeFileSync(seed, JSON.stringify(part.story ? { story: part.story } : {}));
  const run = Bun.spawn([...mj, "run", ".", part.steps.join("; "), "--seed", seed], { stdout: "pipe", stderr: "pipe" });
  const text = (await Promise.all([new Response(run.stdout).text(), new Response(run.stderr).text()])).join("");
  writeFileSync(`${out}/${part.name}.log`, text);
  const wrong = text.split("\n").filter((l) => /matched":false|Error|failed|no memory/.test(l) && !(part.name.startsWith("no-room") && l.includes("#E no memory")));
  if ((await run.exited) !== 0 || wrong.length) failed.push(`${part.name}: ${wrong.join(" | ").slice(0, 400) || text.slice(-400)}`);
}
const queue = [...todo];
await Promise.all(Array.from({ length: 8 }, async () => { for (let p = queue.shift(); p; p = queue.shift()) await play(p); }));
console.log(failed.length ? failed.join("\n") : `${todo.length} ways to leave, come back and jump, nothing wrong. Pictures are in ${out}`);
process.exit(failed.length ? 1 : 0);
