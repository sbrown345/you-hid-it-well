import { expect, test } from "bun:test";
import { readFileSync } from "node:fs";
import { LIVES } from "../story/index";
import { happens, route, states } from "../story/solve";
import { HOURS } from "../story/types";

const tabs = await import("../devtools.js" as string);

/** A JSON file as a DevTools tab gets it from the watch, where a Dictionary is a Map. */
const loaded = (v: unknown): unknown =>
  Array.isArray(v) ? v.map(loaded) : v && typeof v === "object" ? new Map(Object.entries(v).map(([k, x]) => [k, loaded(x)])) : v;

for (const [index, life] of LIVES.entries()) {
  const mLife = loaded(JSON.parse(readFileSync(new URL(`../resources/story/${life.id}.json`, import.meta.url), "utf8")));
  const rule = tabs.rules({ mLife, mId: life.id, mIndex: index });
  const full = (facts: Iterable<string>) => new Set([...facts].map((f) => (f.includes(":") ? f : `${life.id}:${f}`)));

  test(`the Story tab knows who has something new to say in ${life.id}`, () => {
    const spots = [...life.people, ...life.places];
    const wrong: string[] = [];
    for (const known of states(life)) for (const h of rule.hours as number[]) for (const [spot, { id }] of spots.entries()) {
      const hour = HOURS[h]!, person = life.people.find((p) => p.id === id);
      const beat = person && !person.at[hour] ? undefined : happens(life, id, hour, known);
      const gives = [...(beat?.gives ?? []), ...(beat?.choose ?? []).flatMap((c) => c.gives ?? [])];
      const what = !beat ? "" : gives.some((f) => !known.has(f)) ? "new" : "old";
      if (tabs.visit(rule, spot, h, full(known)) !== what) wrong.push(`${id} at ${hour} knowing ${[...known]}`);
    }
    expect(wrong).toEqual([]);
  });

  test(`the Story tab's shortest way through ${life.id} is as short as the solver's`, () => {
    const before = life.last ? [] : ["school:hid:bell", "house:hid:pond", "fell:hid:yew"];
    expect(tabs.route(rule, new Set(before))).toHaveLength(route(life).length);
  });
}
