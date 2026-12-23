/**
 * Turns the script into what the watch loads, and works out the shortest way through each life for the cat to hint at.
 *
 *     bun story/build.ts
 */
import { mkdirSync, writeFileSync } from "node:fs";
import { give, keep, LIVES, opening } from "./index";
import { chapters } from "./jumps";
import { way } from "./solve";
import { ways } from "./ways";
import { type Beat, type Goes, HOURS, type Life, type Plate, SONG, type Stand } from "./types";

const page = (p: Plate) => ({ picture: p.picture, say: p.say, when: p.when ?? "", hum: p.hum ?? [], count: p.count ?? false });

const hours = (b: Beat): number => HOURS.filter((h) => (b.hours ?? HOURS).includes(h)).map((h) => 1 << HOURS.indexOf(h)).reduce((a, bit) => a + bit, 0);

const stand = ([x, y, looks, where]: Stand) => [x, y, looks, where ? 1 : 0];
const goes = (g?: Goes) => (g ? { goes: [...stand(g.to), g.as] } : {});

function life(l: Life) {
  const spot = (id: string) => [...l.people, ...l.places].findIndex((p) => p.id === id);
  const beat = (b: Beat) => ({
    at: spot(b.at),
    hours: hours(b),
    needs: b.needs ?? [],
    without: b.without ?? [],
    gives: b.gives ?? [],
    say: b.say,
    ...(b.act ? { act: b.act.do, then: b.act.then } : {}),
    ...(b.learn ? { act: "learn", then: b.learn.then } : {}),
    ...(b.choose ? { choose: b.choose.map((c) => ({ text: c.text, gives: c.gives ?? [], say: c.say, tune: c.tune ?? false, ends: c.ends ?? "", ...goes(c.goes) })) } : {}),
    ...goes(b.goes),
  });
  return {
    id: l.id, number: l.number, title: l.title, hours: l.hours, hero: l.hero, start: l.start, feet: page(l.feet),
    people: l.people.map((p) => ({ model: p.model, face: p.face, name: p.name, at: HOURS.map((h) => (p.at[h] ? stand(p.at[h]) : null)) })),
    places: l.places.map((p) => [p.label, p.x, p.y, p.reach, p.inside ? 1 : 0, ...(p.shows ? [p.shows.model, p.shows.z, p.shows.after, p.shows.until] : [])]),
    beats: l.beats.map(beat),
    goals: l.goals,
    way: way(l).map((b) => [spot(b.at), hours(b), b.gives?.[0] ?? b.choose!.flatMap((c) => c.gives ?? [])[0]]),
    echoes: l.echoes.map((e) => [e.x, e.y, e.z, e.say, e.inside ? 1 : 0]),
    after: l.after.map(page),
    animals: l.animals ?? [],
    ways: l.ways && ways(l.ways),
    ...(l.inside
      ? {
        inside: {
          id: l.inside.id, start: stand(l.inside.start), door: spot(l.inside.door), ways: ways(l.inside.ways),
          levels: l.inside.levels.map((f) => ({ at: f.at, stairs: spot(f.stairs), ...(f.out ? { out: spot(f.out) } : {}), deep: f.deep, wet: f.wet })),
        },
      }
      : {}),
    ...(l.last
      ? { last: { ...l.last, hides: l.last.hides.map((h) => [h.id, h.label, h.x, h.y, h.z, h.say]) } }
      : {}),
  };
}

const folder = new URL("../resources/story/", import.meta.url).pathname;
mkdirSync(folder, { recursive: true });
const books: Record<string, unknown> = {
  frame: {
    opening: opening.map(page), keep: keep.map(page), give: give.map(page),
    song: SONG.map((s) => ({ words: s.words, notes: s.notes.map((n) => n[1]), parts: s.notes.map((n) => n[0]) })),
  },
};
for (const l of LIVES) books[l.id] = life(l);
const jumps = chapters();
books.jumps = jumps.map((c) => c.jumps.map((j) => [j.label, j.when, j.hour, j.gives, j.at]));
for (const [name, book] of Object.entries(books)) writeFileSync(`${folder}${name}.json`, JSON.stringify(book));
const names: Record<string, string> = { wren: "Wren", teague: "Teague", cat: "The cat", sael: "Sael", senbi: "Senbi", nan: "Nan" };
for (const l of LIVES) for (const p of l.people) names[p.face] ??= p.name;
const title = (s: string) => s[0]!.toUpperCase() + s.slice(1);
writeFileSync(
  `${folder}story.xml`,
  `<resources>\n${Object.keys(books).map((n) => `    <jsonData id="Story${title(n)}" filename="${n}.json"/>`).join("\n")}\n</resources>\n`,
);
console.log(Object.entries(books).map(([n, b]) => `${n} ${JSON.stringify(b).length}`).join(", "));
writeFileSync(
  new URL("../source/baked/Story.mc", import.meta.url).pathname,
  `// Written by story/build.ts.
import Toybox.Lang;

function names() as Dictionary<String, String> {
    return {
${Object.entries(names).map(([face, name]) => `        "${face}" => "${name}"`).join(",\n")}
    } as Dictionary<String, String>;
}

// By the story's stage.
function chapterNames() as Array<String> {
    return [${jumps.map((c) => `"${c.title}"`).join(", ")}] as Array<String>;
}

function lifeBook(life as String) as ResourceId {
${LIVES.slice(1).map((l) => `    if (life.equals("${l.id}")) { return Rez.JsonData.Story${title(l.id)}; }`).join("\n")}
    return Rez.JsonData.Story${title(LIVES[0]!.id)};
}
`,
);
