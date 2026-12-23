import type { Ways } from "./types";

/** The places that ways join, and for each the next one to go to on the shortest way to every other. */
export function ways(all: Ways): { places: [number, number][]; next: number[][] } {
  const names = Object.keys(all.places), places = Object.values(all.places);
  const long = places.map((_, i) => places.map((_, j) => (i === j ? 0 : Infinity)));
  const next = places.map(() => places.map((_, j) => j));
  for (const [a, b] of [...all.joins, ...(all.stairs ?? [])]) {
    const i = names.indexOf(a), j = names.indexOf(b);
    if (i < 0 || j < 0) throw new Error(`no such place: ${a} or ${b}`);
    long[i]![j] = long[j]![i] = Math.hypot(places[i]![0] - places[j]![0], places[i]![1] - places[j]![1]);
  }
  for (const k of names.keys()) for (const i of names.keys()) for (const j of names.keys()) {
    const by = long[i]![k]! + long[k]![j]!;
    if (by >= long[i]![j]!) continue;
    long[i]![j] = by;
    next[i]![j] = next[i]![k]!;
  }
  if (long.flat().includes(Infinity)) throw new Error(`some ways don't meet: ${names}`);
  return { places, next };
}
