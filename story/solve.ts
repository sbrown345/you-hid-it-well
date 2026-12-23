import { type Beat, HOURS, type Hour, type Life } from "./types";

/** The beat that happens at a spot, at an hour, for someone who knows these things. */
export function happens(life: Life, at: string, hour: Hour, known: ReadonlySet<string>): Beat | undefined {
  return life.beats.find(
    (b) =>
      b.at === at && (b.hours ?? HOURS).includes(hour) && (b.needs ?? []).every((f) => known.has(f)) && !(b.without ?? []).some((f) => known.has(f)),
  );
}

/** Everywhere and every hour that a player can go before the last hour. */
export function visits(life: Life): [string, Hour][] {
  const free = life.last ? HOURS.slice(0, 4) : HOURS.slice(0, 1);
  return free.flatMap((hour): [string, Hour][] => [
    ...life.people.filter((p) => p.at[hour]).map((p): [string, Hour] => [p.id, hour]),
    ...life.places.map((p): [string, Hour] => [p.id, hour]),
  ]);
}

export const goal = (life: Life): string => life.last?.ready ?? "morning";

export interface Step {
  at: string;
  hour: Hour;
  beat: Beat;
  /** Which of the beat's choices is made. */
  choice: number;
}

/** The fewest beats, in order, that lead from knowing nothing to the end of a life. */
export const way = (life: Life): Beat[] => route(life).map((s) => s.beat);

/** The same with where and when each one happens. */
export function route(life: Life, before: string[] = hidden(life)): Step[] {
  const seen = new Set<string>();
  let ends: { known: Set<string>; done: Step[] }[] = [{ known: new Set(before), done: [] }];
  while (ends.length) {
    const next: typeof ends = [];
    for (const { known, done } of ends) {
      if (known.has(goal(life))) return done;
      for (const [at, hour] of visits(life)) {
        const beat = happens(life, at, hour, known);
        if (!beat) continue;
        for (const [i, choice] of (beat.choose ?? [undefined]).entries()) {
          const more = new Set([...known, ...(beat.gives ?? []), ...(choice?.gives ?? [])]);
          const key = [...more].sort().join();
          if (more.size === known.size || seen.has(key)) continue;
          seen.add(key);
          next.push({ known: more, done: [...done, { at, hour, beat, choice: i }] });
        }
      }
    }
    ends = next;
  }
  throw new Error(`${life.id} can't be finished`);
}

/** The Place Between asks where things were hidden, so it needs an answer for each. */
function hidden(life: Life): string[] {
  return life.last ? [] : ["school:hid:bell", "house:hid:pond", "fell:hid:yew"];
}

const name = (known: ReadonlySet<string>) => [...known].sort().join();

/** Every set of facts that a player can come to know before the last hour, and by name which ones lead to each. */
function explore(life: Life, before: string[]) {
  const from = new Map<string, string[]>();
  const states = [new Set(before)];
  const met = new Set([name(states[0]!)]);
  for (const known of states) {
    for (const [at, hour] of visits(life)) {
      const beat = happens(life, at, hour, known);
      if (!beat) continue;
      for (const choice of beat.choose ?? [undefined]) {
        const more = new Set([...known, ...(beat.gives ?? []), ...(choice?.gives ?? [])]);
        from.set(name(more), [...(from.get(name(more)) ?? []), name(known)]);
        if (met.has(name(more))) continue;
        met.add(name(more));
        states.push(more);
      }
    }
  }
  return { states, from };
}

export const states = (life: Life, before: string[] = hidden(life)): ReadonlySet<string>[] => explore(life, before).states;

/** Those from which the end of a life can no longer be reached. */
export function traps(life: Life, before: string[] = hidden(life)): string[][] {
  const { states, from } = explore(life, before);
  const good = new Set(states.filter((known) => known.has(goal(life))).map(name));
  for (const one of good) for (const earlier of from.get(one) ?? []) good.add(earlier);
  return states.filter((known) => !good.has(name(known))).map((known) => [...known]);
}
