import { expect, test } from "bun:test";
import { readFileSync } from "node:fs";
import { give, keep, LIVES, opening } from "../story/index";
import { heights } from "../story/stand";
import { type Echo, type Hide, HOURS, type Place, type Stand, type Ways } from "../story/types";
import { happens, states, traps, visits, way } from "../story/solve";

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

  if (life.last) test(`${life.id} always asks for something that can be had`, () => {
    for (const known of states(life)) {
      const goal = life.goals.findLast((g) => g.needs.every((f) => known.has(f)))!;
      if (!goal.at) {
        expect(known).toContain(life.last!.ready);
        continue;
      }
      const person = life.people.find((p) => p.id === goal.at);
      const when = (goal.hours ?? HOURS).filter((h) => h !== "last" && (!person || person.at[h]));
      expect(when.length).toBeGreaterThan(0);
      for (const hour of when) {
        const beat = happens(life, goal.at, hour, known);
        const gives = [...(beat?.gives ?? []), ...(beat?.choose ?? []).flatMap((c) => c.gives ?? [])];
        expect(gives.some((f) => !known.has(f)), `${goal.text} at ${hour} knowing ${[...known]}`).toBe(true);
      }
    }
  });

  test(`${life.id} only speaks of people and places that it has`, () => {
    const spots = new Set([...life.people, ...life.places].map((s) => s.id));
    for (const beat of life.beats) expect(spots).toContain(beat.at);
  });

  test(`${life.id} keeps people out of each other's way`, () => {
    for (const hour of ["day", "gold", "dusk", "night", "last"] as const) {
      const there = life.people.flatMap((p) => (p.at[hour] ? [p.at[hour]] : []));
      for (const [i, a] of there.entries()) for (const b of there.slice(i + 1)) if (a[3] === b[3]) expect(Math.hypot(a[0] - b[0], a[1] - b[1])).toBeGreaterThan(1.2);
    }
  });

  test(`${life.id} has ground under everybody, and light for them in every world they are in`, () => {
    const outside = heights(life.id), inside = life.inside && heights(life.inside.id);
    for (const p of life.people) {
      const { light } = JSON.parse(readFileSync(new URL(`../resources/cast/${p.model}.json`, import.meta.url), "utf8")) as { light: Record<string, string> };
      for (const at of Object.values(p.at)) {
        expect(Object.keys(light), p.id).toContain(at[3] ? life.inside!.id : life.id);
        // Those who stand in the middle of a solid thing are on top of it. Off the edge of the world it is 15.
        expect((at[3] ? inside! : outside)(at[0], at[1]), `${p.id} at ${at}`).toBeLessThan(15);
      }
    }
  });

  // In the Place Between one flies.
  if (life.last) test(`${life.id} can be walked to every place in it`, () => {
    walkable(heights(life.id), life.start, life.ways, {
      people: life.people.flatMap((p) => HOURS.flatMap((h) => (p.at[h] && !p.at[h][3] ? [[`${p.id} at ${h}`, p.at[h][0], p.at[h][1], 1] as const] : []))),
      places: life.places.filter((p) => !p.inside), echoes: life.echoes.filter((e) => !e.inside), hides: life.last?.hides ?? [],
    });
  });
  const inner = life.inside;
  if (inner) test(`${inner.id} can be walked to every place in it, a level at a time`, () => {
    const height = heights(inner.id);
    const level = (x: number, y: number) => inner.levels.reduce((a, b) => (Math.hypot(b.at[0] - x, b.at[1] - y) < Math.hypot(a.at[0] - x, a.at[1] - y) ? b : a));
    const goes = life.beats.flatMap((b) => [b.goes, ...(b.choose ?? []).map((c) => c.goes)]).flatMap((g) => (g ? [g.to] : []));
    for (const g of goes) if (!g[3]) expect(heights(life.id)(g[0], g[1])).toBeLessThan(0.5);
    for (const one of inner.levels) {
      const here = (x: number, y: number) => level(x, y) === one;
      const into = goes.filter((g) => g[3] && here(g[0], g[1]));
      expect(into.length).toBeGreaterThan(0);
      for (const start of into) {
        walkable(height, start, {
          places: Object.fromEntries(Object.entries(inner.ways.places).filter(([, at]) => here(...at))),
          joins: inner.ways.joins.filter(([a]) => here(...inner.ways.places[a]!)),
        }, {
          people: life.people.flatMap((p) => HOURS.flatMap((h) => (p.at[h]?.[3] && here(p.at[h][0], p.at[h][1]) ? [[`${p.id} at ${h}`, p.at[h][0], p.at[h][1], 1] as const] : []))),
          places: life.places.filter((p) => p.inside && here(p.x, p.y)), echoes: life.echoes.filter((e) => e.inside && here(e.x, e.y)), hides: [],
        });
      }
    }
  });
}

type Spots = { people: (readonly [string, number, number, number])[]; places: Place[]; echoes: Echo[]; hides: readonly Hide[] };

function walkable(height: (x: number, y: number) => number, start: Stand, ways: Ways | undefined, spots: Spots) {
  const STEP = 0.25, UP = 0.5;
  const cell = (x: number, y: number) => `${Math.round(x / STEP)},${Math.round(y / STEP)}`;
  const been = new Map([[cell(start[0], start[1]), 0]]);
  const todo: [number, number][] = [[Math.round(start[0] / STEP) * STEP, Math.round(start[1] / STEP) * STEP]];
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
  for (const [name, x, y, reach] of spots.people) expect(near(x, y, reach), name).toBe(true);
  for (const p of spots.places) expect(near(p.x, p.y, p.reach - 0.3), p.id).toBe(true);
  for (const e of spots.echoes) if (e.z < 1) expect(near(e.x, e.y, 0.7), e.say).toBe(true);
  for (const h of spots.hides) expect(near(h.x, h.y, h.z > 1 ? 4 : 2.6), h.id).toBe(true);
  for (const [name, [x, y]] of Object.entries(ways?.places ?? {})) expect(near(x, y, 0.4), name).toBe(true);
  for (const [a, b] of ways?.joins ?? []) {
    const [ax, ay] = ways!.places[a]!, [bx, by] = ways!.places[b]!, n = Math.ceil(Math.hypot(bx - ax, by - ay) / STEP);
    for (let k = 0; k <= n; k++) expect(height(ax + ((bx - ax) * k) / n, ay + ((by - ay) * k) / n), `from ${a} to ${b}, ${k} of ${n}`).toBeLessThan(UP);
  }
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
