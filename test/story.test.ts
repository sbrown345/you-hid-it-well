import { expect, test } from "bun:test";
import { give, keep, LIVES, opening } from "../story/index";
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
