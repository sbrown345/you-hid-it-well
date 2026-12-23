import { existsSync, readFileSync } from "node:fs";
import type { Life } from "./types";

const CHUNK = 20, STEP = 0.25, ACROSS = 80, UNIT = 0.06, WALKED = 0.5, OUTSIDE = 15;

/** The height of the ground anywhere in a world, by the maps that art/bake.py made of it. */
export function heights(id: string) {
  const read = (name: string) => JSON.parse(readFileSync(new URL(`../resources/${id}/${name}.json`, import.meta.url), "utf8"));
  const { half } = read("world") as { half: number };
  const chunks = new Map<string, Buffer | null>();
  return (x: number, y: number) => {
    const east = x + half, south = half - y;
    if (east < 0 || south < 0 || east >= 2 * half || south >= 2 * half) return OUTSIDE;
    const i = Math.floor(east / CHUNK), j = Math.floor(south / CHUNK), name = `ground${i}x${j}`;
    if (!chunks.has(name)) {
      chunks.set(name, existsSync(new URL(`../resources/${id}/${name}.json`, import.meta.url)) ? Buffer.from(read(name).ground, "base64") : null);
    }
    const ground = chunks.get(name);
    return ground ? ground[Math.floor((south - j * CHUNK) / STEP) * ACROSS + Math.floor((east - i * CHUNK) / STEP)]! * UNIT : OUTSIDE;
  };
}

/** Finds places to stand in a life's world, or in the one inside it. */
export function standing(life: Life, inside = false) {
  const height = heights(inside ? life.inside!.id : life.id);
  const middles = inside ? life.inside!.levels.map((l) => l.at) : [[0, 0] as const];
  /** Somewhere to stand by a spot, on the side of the middle if there is room, and which way to look in radians. */
  return (x: number, y: number, reach: number, z = 0): [number, number, number] => {
    const [mx, my] = middles.reduce((a, b) => (Math.hypot(b[0] - x, b[1] - y) < Math.hypot(a[0] - x, a[1] - y) ? b : a));
    const home = Math.atan2(mx - x, my - y);
    for (const far of [0.75, 0.9, 0.5, 1.2, 1.5]) {
      for (const turn of [0, 0.5, -0.5, 1, -1, 1.6, -1.6, 2.2, -2.2, 3.1]) {
        const at = [x + Math.sin(home + turn) * reach * far, y + Math.cos(home + turn) * reach * far] as const;
        if (Math.abs(height(...at) - z) < WALKED) return [...at, home + turn + Math.PI];
      }
    }
    // At the top of something thin there is only the air beside it.
    if (z > 1) return [x - 1, y, Math.PI / 2];
    throw new Error(`nowhere to stand by ${x}, ${y}`);
  };
}
