/**
 * Plays the whole game in mj in one go, from the title to an ending: walks everywhere, reads everything once, teaches
 * the children, tells Crale the cure, and knows where to go. Says how long each part took on the watch.
 *
 *     bun tools/run.ts                       # needs `mj build .` first
 *     bun tools/run.ts --life fell           # one life with what is said after it; the first has the opening too
 *     bun tools/run.ts --life fell --film out/fell.mp4
 *
 * A film of the whole game in one piece would take mj more memory than most machines have, so only a life can be filmed.
 */
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { LIVES } from "../story/index";
import { happens, route } from "../story/solve";
import { heights, standing } from "../story/stand";
import { type Beat, type Goes, HOURS, type Hour, type Life } from "../story/types";

const args = process.argv.slice(2);
const flag = (name: string) => (args.includes(name) ? args[args.indexOf(name) + 1] : undefined);
const film = flag("--film"), only = flag("--life");
if (film && !only) throw new Error("--film needs --life");
const out = "out/run";
mkdirSync(out, { recursive: true });

/** What isn't needed to finish, but most players would do: after which fact, who to see and when, and what to choose. */
const DETOURS: Record<string, { after: string; at: string; hour: Hour; choice?: number }[]> = {
  school: [{ after: "line", at: "pim", hour: "day", choice: 0 }],
  house: [{ after: "line", at: "meret", hour: "day", choice: 0 }],
  fell: [{ after: "", at: "pell", hour: "day" }, { after: "line", at: "tamsin", hour: "night", choice: 0 }],
  between: [{ after: "asked", at: "sael", hour: "day" }, { after: "asked", at: "senbi", hour: "day" }, { after: "asked", at: "nan", hour: "day" }],
};
const HIDES: Record<string, string> = { school: "well", house: "pond", fell: "snowman" };
const GIVE_IT_AWAY = 1;
const MOST_CODE = 200_000;
const STEP = 0.5, BODY = 0.45, LOOK = 0.15, ROUND = 0.95;

type Spot = readonly [x: number, y: number];
const far = (a: Spot, b: Spot) => Math.hypot(a[0] - b[0], a[1] - b[1]);

/** The way on foot between two spots of a world, over ground that a body fits through. */
function walker(id: string) {
  const height = heights(id), GRID = 0.5;
  let people: Spot[] = [];
  const open = (a: Spot, b: Spot) => {
    const long = far(a, b), ux = (b[0] - a[0]) / (long || 1), uy = (b[1] - a[1]) / (long || 1);
    for (const p of people) {
      const d = Math.min(long, Math.max(0, (p[0] - a[0]) * ux + (p[1] - a[1]) * uy));
      if (far(p, [a[0] + ux * d, a[1] + uy * d]) < Math.min(ROUND, far(a, p))) return false;
    }
    return [-BODY, 0, BODY].every((side) => {
      let was = height(a[0] - uy * side, a[1] + ux * side);
      for (let k = 0, many = Math.ceil(long / LOOK); k <= many; k++) {
        const d = many ? (long * k) / many : 0;
        const now = height(a[0] + ux * d - uy * side, a[1] + uy * d + ux * side);
        if (Math.abs(now - was) > STEP) return false;
        was = now;
      }
      return true;
    });
  };
  return (a: Spot, b: Spot, round: Spot[]): Spot[] => {
    people = round;
    // Dijkstra's way over a grid that starts at `a`, in buckets of 0.1 m.
    const spot = (i: number, j: number): Spot => [a[0] + i * GRID, a[1] + j * GRID];
    const least = new Map<string, number>([["0,0", 0]]), from = new Map<string, [number, number]>();
    const buckets: [number, number][][] = [[[0, 0]]];
    let last: [number, number] | undefined;
    for (let k = 0; k < buckets.length && !last; k++) {
      for (const [i, j] of buckets[k] ?? []) {
        if (Math.round(least.get(`${i},${j}`)! * 10) !== k) continue;
        if (far(spot(i, j), b) < GRID * 1.5 && open(spot(i, j), b)) {
          last = [i, j];
          break;
        }
        for (const [di, dj] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]] as const) {
          const long = least.get(`${i},${j}`)! + Math.hypot(di, dj) * GRID, key = `${i + di},${j + dj}`;
          if (long >= (least.get(key) ?? Infinity) || !open(spot(i, j), spot(i + di, j + dj))) continue;
          least.set(key, long);
          from.set(key, [i, j]);
          (buckets[Math.round(long * 10)] ??= []).push([i + di, j + dj]);
        }
      }
    }
    if (!last) throw new Error(`${id}: no way from ${a} to ${b}`);
    const way: Spot[] = [b];
    for (let c: [number, number] | undefined = last; c; c = from.get(`${c[0]},${c[1]}`)) way.unshift(spot(c[0], c[1]));
    const short: Spot[] = [];
    for (let i = 0; i < way.length - 1; ) {
      let k = way.length - 1;
      while (k > i + 1 && !open(way[i]!, way[k]!)) k--;
      short.push(way[k]!);
      i = k;
    }
    return short;
  };
}

const f = (n: number) => n.toFixed(2);
const awake = ["until view.play.mShut == 0 30s", "wait 700ms"];
const quiet = "until view.play.walk.held == false 240s";

function live(life: Life, before: string[]): { steps: string[]; known: string[] } {
  const steps: string[] = [], known = new Set(before);
  const outside = walker(life.id);
  const within = life.inside && walker(life.inside.id);
  const stands = standing(life), standsIn = life.inside && standing(life, true);
  let at: Spot = [life.start[0], life.start[1]], hour: Hour = "day", inside = false;

  const level = (p: Spot, deep: boolean) => {
    const all = life.inside?.levels ?? [];
    return deep ? all.reduce((a, b) => (far(p, b.at) < far(p, a.at) ? b : a)) : undefined;
  };
  const place = (id: string, h: Hour) => {
    const person = life.people.find((p) => p.id === id);
    const thing = life.places.find((p) => p.id === id);
    const spot = [...life.people, ...life.places].findIndex((p) => p.id === id);
    const [x, y, , deep] = person ? person.at[h]! : [thing!.x, thing!.y, 0, thing!.inside && "inside"];
    return { at: [x, y] as Spot, deep: Boolean(deep), reach: person ? 1.9 : thing!.reach, spot };
  };
  const who = (deep: boolean) => life.people.flatMap((p): Spot[] => (p.at[hour] && Boolean(p.at[hour]![3]) === deep ? [[p.at[hour]![0], p.at[hour]![1]]] : []));
  const walk = (to: Spot[], near = 0.3) => {
    for (const [i, p] of to.entries()) steps.push(`set view.toX ${f(p[0])}`, `set view.toY ${f(p[1])}`, `set view.near ${i === to.length - 1 ? near : 0.9}`, "set view.walking true", "until view.walking == false 60s", "expect view.walking == false");
    at = to.at(-1)!;
  };
  const turnTo = (h: Hour) => {
    if (h === hour) return;
    const many = life.last && known.has(life.last.ready) ? 5 : 4;
    const from = (HOURS.indexOf(hour) + 1) % many, up = (HOURS.indexOf(h) - from + many) % many;
    const presses = up > many / 2 ? Array(many - up).fill("press up") : Array(up).fill("press down");
    steps.push("tap 233 20", "until view.play.mPicking >= 0 5s", "wait 1s", ...presses.flatMap((p) => [p, "wait 500ms"]), "wait 300ms", "press enter", ...(h === "last" ? ["wait 500ms"] : []), ...awake, `expect view.play.world.shop.hour == ${HOURS.indexOf(h)}`);
    hour = h;
    if (h === "last") {
      at = [life.start[0], life.start[1]];
      inside = false;
    }
  };
  const took = (goes?: Goes) => {
    if (!goes) return;
    at = [goes.to[0], goes.to[1]];
    inside = Boolean(goes.to[3]);
    steps.push(`until view.play.mInside == ${inside} 60s`, "until view.play.walk != null 60s", `until view.play.walk.hero.x > ${goes.to[0] - 0.5} 60s`, `until view.play.walk.hero.x < ${goes.to[0] + 0.5} 60s`, ...awake);
  };
  const visit = (id: string, choice = 0) => {
    const to = place(id, hour);
    const beat = happens(life, id, hour, known)!;
    // A person or a wide thing may stand between: the nearest side that one can stand at.
    const [x, y] = (to.deep ? standsIn! : stands)(to.at[0], to.at[1], to.reach);
    const find = to.deep ? within! : outside;
    walk(find(at, [x, y], who(to.deep)));
    steps.push("wait 400ms", `expect view.play.mNear == ${to.spot}`, `set view.choice ${choice}`, "press enter", "wait 300ms");
    const picked = beat.choose?.[choice];
    for (const fact of [...(beat.gives ?? []), ...(picked?.gives ?? [])]) known.add(fact);
    if (picked?.ends) return;
    const goes = picked?.goes ?? beat.goes;
    if (goes) took(goes);
    else steps.push(quiet, "wait 500ms");
  };
  /** The doors and stairs to go through first to get to a spot. */
  const go = (id: string) => {
    for (let tries = 0; tries < 5; tries++) {
      const to = place(id, hour), here = level(at, inside), there = level(to.at, to.deep);
      if (here === there) return;
      if (!inside) visit(life.inside!.door);
      else if (!there) {
        if (here!.out) visit(here!.out);
        else stairs(life.inside!.levels.find((l) => l.out)!);
      } else stairs(there);
    }
    throw new Error(`no way to ${id}`);
  };
  const stairs = (to: { at: [number, number] }) => {
    const id = level(at, true)!.stairs, beat = happens(life, id, hour, known) as Beat;
    visit(id, beat.choose!.findIndex((c) => c.goes && level([c.goes.to[0], c.goes.to[1]], true)!.at === to.at));
  };
  const see = (s: { at: string; hour: Hour; choice?: number }) => {
    turnTo(s.hour);
    go(s.at);
    visit(s.at, s.choice);
  };

  steps.push(`until view.story.stage == ${1 + 2 * LIVES.indexOf(life)} 600s`, "until view.play != null 60s", "until view.play.walk != null 240s", "until view.plates == null 240s", ...awake, "wait 1s");
  const todo = (DETOURS[life.id] ?? []).slice();
  const detour = () => {
    for (let i = 0; i < todo.length; ) (todo[i]!.after === "" || known.has(todo[i]!.after) ? see(todo.splice(i, 1)[0]!) : i++);
  };
  detour();
  for (const step of route(life, before)) {
    if (!happens(life, step.at, step.hour, known)) throw new Error(`${life.id}: nothing at ${step.at}`);
    see(step);
    detour();
  }
  if (life.last) {
    turnTo("last");
    const hide = life.last.hides.find((h) => h.id === HIDES[life.id])!;
    const [x, y] = stands(hide.x, hide.y, 1.8);
    if (known.has("cure")) steps.push("until view.play.mCount.mSpared == true 100s", "wait 3s");
    walk(outside(at, [x, y], who(false)));
    steps.push("wait 400ms", "press enter", "until view.play == null 120s");
    known.add(`hid:${hide.id}`);
    steps.push(`until view.story.stage == ${3 + 2 * LIVES.indexOf(life)} 600s`);
  } else {
    see({ at: "cat", hour: "day", choice: GIVE_IT_AWAY });
    steps.push("until view.play == null 120s", "until view.title != null 400s", "wait 3s");
  }
  return { steps, known: [...known].map((k) => (k.includes(":") && !k.startsWith("hid:") ? k : `${life.id}:${k}`)) };
}

const steps = ["wait 3s", "press enter", "wait 300ms", "set view.pilot true", "set view.reading true"];
let known: string[] = [];
// A film is worth hearing.
const seed: { sound: true; story?: object } = { sound: true };
for (const [i, life] of LIVES.entries()) {
  const lived = live(life, known);
  if (!only || only === life.id) steps.push(...lived.steps);
  if (only === life.id) {
    if (i > 0) seed.story = { stage: 1 + 2 * i, hour: 0, finished: false, facts: known };
  }
  known = lived.known;
}
const seedFile = `${out}/${only ?? "all"}.json`;
writeFileSync(seedFile, JSON.stringify(seed));
const mj = (process.env.MJ ?? "mj").split(" ");
const log = `${out}/${only ?? "all"}.log`, line = `${out}/${only ?? "all"}.jsonl`;
const command = film ? ["record", ".", film, steps.join("; "), "--frames", "200000", "--fps", "20"] : ["run", ".", steps.join("; ")];
const run = Bun.spawn([...mj, ...command, "--seed", seedFile, "--timeline", line], { stdout: "pipe", stderr: "pipe" });
const text = (await Promise.all([new Response(run.stdout).text(), new Response(run.stderr).text()])).join("");
writeFileSync(log, `${steps.join("\n")}\n\n${text}`);
const code = await run.exited;

// Each stage of the story starts at the first log line that names it.
const starts: [stage: number, ms: number][] = [];
let end = 0;
for (const [, ms, now] of text.matchAll(/^\[\s*([\d.]+) ms\].*#F.* stage=(\d+)/gm)) {
  end = Number(ms);
  if (starts.at(-1)?.[0] !== Number(now)) starts.push([Number(now), end]);
}
const names = ["Opening", ...LIVES.flatMap((l) => [l.title, `After ${l.title}`])];
const clock = (ms: number) => `${Math.floor(ms / 60000)}:${String(Math.floor(ms / 1000) % 60).padStart(2, "0")}`;
for (const [i, [now, from]] of starts.entries()) console.log(`${clock(from).padStart(6)}  ${names[now] ?? "Ending"}: ${clock((starts[i + 1]?.[1] ?? end) - from)}`);
// The watch stops an app whose one callback runs more than 240,000 bytecodes.
const calls = readFileSync(line, "utf8").split("\n").filter((l) => l.includes('"ops"')).map((l) => JSON.parse(l) as { t: number; label: string; ops: number });
const most = calls.reduce((a, b) => (b.ops > a.ops ? b : a));
console.log(`the longest callback ran ${most.ops} bytecodes, at ${clock(most.t)}`);
const wrong = text.split("\n").filter((l) => /matched":false|Error|failed|no memory/.test(l));
if (most.ops > MOST_CODE) wrong.push(`more than ${MOST_CODE} bytecodes in one callback`);
console.log(code || wrong.length ? `stopped at ${clock(end)}: ${wrong.join(" | ").slice(0, 600)}. See ${log}` : `played to the end in ${clock(end)}`);
process.exit(code || wrong.length ? 1 : 0);
