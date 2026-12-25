/**
 * Times walks through the House of Life in mj, side by side: every frame of eight seconds' walking, in watch time.
 *
 *     bun tools/walks.ts                             # needs `mj build . --release` first
 *     bun tools/walks.ts --prg bin/Hid.prg --only avenue --shots out/walks/after
 */
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";

const args = process.argv.slice(2);
const flag = (name: string, other: string) => (args.includes(name) ? args[args.indexOf(name) + 1]! : other);
const prg = flag("--prg", "bin/release/Hid.prg"), only = flag("--only", ""), shots = flag("--shots", ""), save = flag("--save", "");
const mj = (process.env.MJ ?? "mj").split(" ");
const EAST = Math.PI / 2;

/** East, north, the way to walk in radians, and the hour. */
const WALKS: Record<string, [x: number, y: number, way: number, hour: number]> = {
  avenue: [0, -39.6, 0, 0], court: [0, -16, 0, 0], library: [0, 14, 0, 0], shelves: [9.8, 19.6, 0, 1], village: [10.5, -2.6, EAST, 0],
  market: [27, -2.6, EAST, 1], yard: [22.6, -2.6, 0, 0], quay: [-14.5, 5.2, -EAST - 0.1, 1], back: [0, -5, Math.PI, 2], night: [0, -39.6, 0, 3], last: [0, -39.6, 0, 4],
};

const out = "out/walks";
mkdirSync(shots || out, { recursive: true });
type Row = { walk: string; frames: number; p50: number; mean: number; p95: number; worst: number; pool: number; memory: number };
async function time([walk, [x, y, way, hour]]: (typeof todo)[0]): Promise<Row> {
  const seed = `${out}/${walk}.json`, line = `${out}/${walk}.jsonl`;
  writeFileSync(seed, JSON.stringify({ story: { stage: 3, hour, finished: false, facts: ["school:taught", "school:hid:bell"], place: [x, y, way] } }));
  const shot = (k: number) => (shots ? [`shot ${shots}/${walk}-${k}.png`] : []);
  // The jars of the last hour take a while to burn.
  const steps = ["wait 800ms", "press enter", "wait 14s", ...(hour === 4 ? ["wait 24s"] : []), "expect view.play.mShut == 0", ...shot(0), "press up", "wait 2s", ...shot(1), "wait 3s", ...shot(2), "wait 3s", ...shot(3), "perf"];
  const run = Bun.spawn([...mj, "run", prg, steps.join("; "), "--seed", seed, "--timeline", line], { stdout: "pipe", stderr: "pipe" });
  const text = (await Promise.all([new Response(run.stdout).text(), new Response(run.stderr).text()])).join("");
  writeFileSync(`${out}/${walk}.log`, text);
  if (await run.exited) throw new Error(`${walk}: ${text.split("\n").filter((l) => l.startsWith("mj:")).join(" ") || "mj failed"}`);
  const n = (re: RegExp) => Number(re.exec(text)?.[1] ?? NaN);
  const all = readFileSync(line, "utf8").split("\n").filter(Boolean).map((l) => JSON.parse(l) as { t: number; kind: string; label?: string; us: number });
  const since = all.findLast((e) => e.label === "onKeyPressed")!.t;
  const ms = all.filter((e) => e.kind === "frame" && e.t > since).map((e) => e.us / 1000).sort((a, b) => a - b);
  const at = (part: number) => Math.round(ms[Math.min(ms.length - 1, Math.floor(ms.length * part))]! * 10) / 10;
  return { walk, frames: ms.length, p50: at(0.5), mean: Math.round(ms.reduce((a, b) => a + b, 0) / ms.length * 10) / 10, p95: at(0.95), worst: at(1), pool: n(/graphics pool peak ([\d.]+)/), memory: n(/memory ~(\d+) KB/) };
}
const todo = Object.entries(WALKS).filter(([name]) => name.includes(only));
const rows: Row[] = [], queue = [...todo];
await Promise.all(Array.from({ length: 6 }, async () => { for (let one = queue.shift(); one; one = queue.shift()) rows.push(await time(one)); }));
rows.sort((a, b) => Object.keys(WALKS).indexOf(a.walk) - Object.keys(WALKS).indexOf(b.walk));
console.table(rows);
if (save) writeFileSync(save, JSON.stringify(rows, null, 1));
