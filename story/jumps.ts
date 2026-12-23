import { LIVES } from "./index";
import { route } from "./solve";
import { standing } from "./stand";
import { HOURS, type Life } from "./types";

/** Somewhere to start from: the hour, what was learned since the step before, and where to stand (null for the life's own start). */
export interface Jump {
  label: string;
  when: string;
  hour: number;
  gives: string[];
  at: [x: number, y: number, looks: number, inside: 0 | 1] | null;
}

/** The chapters in the order of the story's stages (source/Story.mc), so a chapter's index is its stage. */
export interface Chapter {
  title: string;
  jumps: Jump[];
}

/** The light that the Place Between is left in by the sunrise. */
const DAWN = 4;

const spoken = (s: string) => s[0]!.toUpperCase() + s.slice(1).toLowerCase();
const round = (n: number) => Math.round(n * 100) / 100;

function steps(life: Life, before: string[]): { jumps: Jump[]; left: string[] } {
  const outside = standing(life), inside = life.inside && standing(life, true);
  const jumps: Jump[] = [{ label: "The beginning", when: "", hour: 0, gives: before, at: null }];
  let learned: string[] = [];
  const known = new Set<string>();
  const learn = (facts: string[] = []) => facts.map((f) => `${life.id}:${f}`).filter((f) => !known.has(f)).forEach((f) => (known.add(f), learned.push(f)));
  const take = () => { const all = learned; learned = []; return all; };
  for (const { at, hour, beat, choice } of route(life)) {
    const person = life.people.find((p) => p.id === at), place = life.places.find((p) => p.id === at);
    const [x, y, , where] = person ? person.at[hour]! : [place!.x, place!.y, 0, place!.inside];
    const [east, north, looks] = (where ? inside! : outside)(x, y, person ? 1.9 : place!.reach);
    const h = life.last ? HOURS.indexOf(hour) : 0;
    jumps.push({
      label: person?.name ?? spoken(place!.label), when: life.last ? spoken(life.hours[h]!) : "", hour: h, gives: take(),
      at: [round(east), round(north), round(Math.atan2(Math.sin(looks), Math.cos(looks))), where ? 1 : 0],
    });
    learn(beat.gives);
    learn(beat.choose?.[choice]?.gives);
  }
  if (!life.last) {
    const cat = life.people.find((p) => p.id === "cat")!.at.day!;
    const [east, north, looks] = outside(cat[0], cat[1], 1.9);
    jumps.push({ label: "The two doors", when: "", hour: DAWN, gives: take(), at: [round(east), round(north), round(looks), 0] });
    return { jumps, left: [] };
  }
  // As if everything kind was done on the way, so that what comes after has it all to show.
  learn(life.beats.filter((b) => b.aside).flatMap((b) => [...(b.gives ?? []), ...(b.choose?.[0].gives ?? [])]));
  jumps.push({ label: "The last hour", when: "", hour: HOURS.indexOf("last"), gives: take(), at: null });
  learn([`hid:${life.last.hides[0].id}`]);
  return { jumps, left: take() };
}

const only = (title: string, gives: string[] = []): Chapter => ({ title, jumps: [{ label: title, when: "", hour: 0, gives, at: null }] });

export function chapters(): Chapter[] {
  const out = [only("Marrow Street")];
  let before: string[] = [];
  for (const [i, life] of LIVES.entries()) {
    const { jumps, left } = steps(life, before);
    out.push({ title: life.title, jumps });
    before = left;
    if (life.last) {
      out.push(only(`Tape ${["two", "three", "four"][i]}`, before));
      before = [];
    }
  }
  return [...out, only("Kept"), only("Given away")];
}
