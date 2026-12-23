/**
 * Films the game in mj for the README: a few seconds of each place, one after another.
 *
 *     bun tools/film.ts          # needs `mj build .` first, and ffmpeg; writes assets/play.webp
 */
import { mkdirSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import { $ } from "bun";
import { LIVES } from "../story/index";

const FPS = 9, SECONDS = 2.8, WIDE = 360, QUALITY = 58;
const out = "out/film";
const mj = (process.env.MJ ?? "mj").split(" ");

interface Scene {
  life: string;
  hour: number;
  /** East, north and the way to look in degrees. */
  from: [number, number, number];
  facts?: string[];
  inside?: true;
  /** Seconds to walk before the part that is kept. */
  after?: number;
  /** What happens instead of walking. */
  steps?: string[];
}
const vault = ["school:named", "school:ammu", "school:listened", "school:read", "school:gone"];
const scenes: Scene[] = [
  { life: "school", hour: 0, from: [-4.6, -32.5, 0] },
  { life: "school", hour: 0, from: [-50, -29.5, 180], facts: vault, inside: true },
  { life: "school", hour: 3, from: [0, 25.5, 0], facts: vault, inside: true },
  { life: "house", hour: 1, from: [0, -39.6, 0] },
  { life: "house", hour: 2, from: [-20, 4, 270], after: 1.4 },
  { life: "house", hour: 3, from: [0, 19.4, 0] },
  { life: "fell", hour: 0, from: [0, -41, 0], after: 1.5 },
  { life: "fell", hour: 3, from: [0, 13, 0] },
  {
    life: "between", hour: 0, from: [0, -12.975, 180], facts: ["school:taught", "school:hid:bell", "house:taught", "house:hid:pond", "fell:taught", "fell:cure", "fell:hid:yew", ...["asked", "shell", "whistle", "bell", "sung"].map((x) => `between:${x}`)],
    steps: ["press enter", "until view.play.mDawn != null 40s", "wait 8s"],
  },
];

rmSync(out, { recursive: true, force: true });
mkdirSync(out, { recursive: true });
await Promise.all(scenes.map(async (s, i) => {
  const index = LIVES.findIndex((l) => l.id === s.life);
  const way = (((s.from[2] + 180) % 360) - 180) * (Math.PI / 180);
  const seed = `${out}/${i}.json`, film = `${out}/${i}.mp4`;
  writeFileSync(seed, JSON.stringify({ story: { stage: 1 + 2 * index, hour: s.hour, finished: false, facts: s.facts ?? [], place: [s.from[0], s.from[1], way], ...(s.inside ? { inside: true } : {}) } }));
  const steps = [
    "wait 800ms", "press enter", "wait 500ms", "set view.pilot true", "until view.play.walk != null 40s", "until view.plates == null 60s", "until view.play.mShut == 0 20s", "wait 2s",
    ...(s.steps ?? ["press up", `wait ${(s.after ?? 0.6) + SECONDS}s`]),
  ];
  await $`${mj} record . ${film} ${steps.join("; ")} --seed ${seed} --frames 2000 --fps ${FPS}`.quiet();
  await $`ffmpeg -v error -sseof -${SECONDS} -i ${film} -vf scale=${WIDE}:${WIDE}:flags=lanczos ${out}/${i}-%03d.png`;
}));
const frames = readdirSync(out).filter((f) => f.endsWith(".png")).sort();
await Promise.all(frames.map((f, i) => $`mv ${out}/${f} ${out}/all-${String(i).padStart(4, "0")}.png`));
await $`ffmpeg -v error -y -framerate ${FPS} -i ${out}/all-%04d.png -c:v libwebp_anim -loop 0 -quality ${QUALITY} -compression_level 6 assets/play.webp`;
console.log(`assets/play.webp: ${frames.length} frames, ${Math.round(Bun.file("assets/play.webp").size / 1024)} KB`);
