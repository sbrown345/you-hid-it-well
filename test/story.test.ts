import { expect, test } from "bun:test";
import { give, keep, LIVES, opening } from "../story/index";
import { heights } from "../story/stand";
import { HOURS } from "../story/types";
import { happens, traps, visits, way } from "../story/solve";

for (const life of LIVES) {
  test(`${life.id} can be finished`, () => {
    expect(way(life).length).toBeGreaterThan(2);
  });

  test(`${life.id} can be finished from anywhere in it`, () => {
    expect(traps(life)).toEqual([]);
  });

  test(`${life.id} always has something to say`, () => {
    const facts = new Set<string>();
    for (const beat of [undefined, ...way(life)]) {
      for (const f of [...(beat?.gives ?? []), ...(beat?.choose ?? []).flatMap((c) => c.gives ?? [])]) facts.add(f);
      for (const [at, hour] of visits(life)) expect(happens(life, at, hour, facts), `${at} at ${hour} knowing ${[...facts]}`).toBeDefined();
    }
  });

  test(`${life.id} only speaks of people and places that it has`, () => {
    const spots = new Set([...life.people, ...life.places].map((s) => s.id));
    for (const beat of life.beats) expect(spots).toContain(beat.at);
  });

  test(`${life.id} keeps people out of each other's way`, () => {
    for (const hour of ["day", "gold", "dusk", "night", "last"] as const) {
      const there = life.people.flatMap((p) => (p.at[hour] ? [p.at[hour]] : []));
      for (const [i, a] of there.entries()) for (const b of there.slice(i + 1)) expect(Math.hypot(a[0] - b[0], a[1] - b[1])).toBeGreaterThan(1.2);
    }
  });

  // In the Place Between one flies.
  if (life.last) test(`${life.id} can be walked to every place in it`, () => {
    const STEP = 0.25, UP = 0.5, height = heights(life.id);
    const cell = (x: number, y: number) => `${Math.round(x / STEP)},${Math.round(y / STEP)}`;
    const been = new Map([[cell(life.start[0], life.start[1]), 0]]);
    const todo: [number, number][] = [[Math.round(life.start[0] / STEP) * STEP, Math.round(life.start[1] / STEP) * STEP]];
    for (let at = todo.pop(); at; at = todo.pop()) {
      const from = height(...at);
      for (const [dx, dy] of [[STEP, 0], [-STEP, 0], [0, STEP], [0, -STEP]] as const) {
        const x = at[0] + dx, y = at[1] + dy;
        if (been.has(cell(x, y)) || height(x, y) > from + UP) continue;
        been.set(cell(x, y), 0);
        todo.push([x, y]);
      }
    }
    const near = (x: number, y: number, reach: number) => {
      for (let dx = -reach; dx <= reach; dx += STEP) for (let dy = -reach; dy <= reach; dy += STEP) if (Math.hypot(dx, dy) < reach && been.has(cell(x + dx, y + dy))) return true;
      return false;
    };
    for (const p of life.people) for (const h of HOURS) if (p.at[h]) expect(near(p.at[h][0], p.at[h][1], 1), `${p.id} at ${h}`).toBe(true);
    for (const p of life.places) expect(near(p.x, p.y, p.reach - 0.3), p.id).toBe(true);
    for (const e of life.echoes) if (e.z < 1) expect(near(e.x, e.y, 0.7), e.say).toBe(true);
    for (const h of life.last?.hides ?? []) expect(near(h.x, h.y, h.z > 1 ? 4 : 2.6), h.id).toBe(true);
    for (const [name, [x, y]] of Object.entries(life.ways?.places ?? {})) expect(near(x, y, 0.4), name).toBe(true);
    for (const [a, b] of life.ways?.joins ?? []) {
      const [ax, ay] = life.ways!.places[a]!, [bx, by] = life.ways!.places[b]!, n = Math.ceil(Math.hypot(bx - ax, by - ay) / STEP);
      for (let k = 0; k <= n; k++) expect(height(ax + ((bx - ax) * k) / n, ay + ((by - ay) * k) / n), `from ${a} to ${b}, ${k} of ${n}`).toBeLessThan(UP);
    }
  });
}

test("what there is to do fits along the rim", () => {
  for (const { text } of LIVES.flatMap((l) => l.goals)) expect(text.length, text).toBeLessThanOrEqual(25);
});

test("what is said fits on the watch", () => {
  const plates = [...opening, ...keep, ...give, ...LIVES.flatMap((l) => [l.feet, ...l.after])];
  const beats = LIVES.flatMap((l) => l.beats);
  const lines = [...plates.flatMap((p) => p.say), ...beats.flatMap((b) => [...b.say, ...(b.act?.then ?? []), ...(b.learn?.then ?? []), ...(b.choose ?? []).flatMap((c) => c.say)])];
  for (const [, text] of lines) expect(text.length, text).toBeLessThanOrEqual(132);
});
