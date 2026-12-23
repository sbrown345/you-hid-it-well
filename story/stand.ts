import { readFileSync } from "node:fs";

const FLOOR_HALF = 20, STEP = 0.25, ACROSS = 160, UNIT = 0.06, WALKED = 0.5;

/** Finds places to stand in a world, by the height map that art/bake.py made of it. */
export function standing(id: string) {
  const world = JSON.parse(readFileSync(new URL(`../resources/${id}/world.json`, import.meta.url), "utf8"));
  const ground = Buffer.from(world.ground, "base64");
  const height = (x: number, y: number) => {
    const i = Math.floor((x + FLOOR_HALF) / STEP), j = Math.floor((FLOOR_HALF - y) / STEP);
    return i < 0 || j < 0 || i >= ACROSS || j >= ACROSS ? 15 : ground[j * ACROSS + i]! * UNIT;
  };
  /** Somewhere to stand by a spot, on the side of the world's middle if there is room, and which way to look in radians. */
  return (x: number, y: number, reach: number, z = 0): [number, number, number] => {
    const home = Math.atan2(-x, -y);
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
