// A life is one day that the player can visit in any order, so everything in it hangs on the hour and on what is known.

/** Hours of a life. `last` opens only once the life's `ready` fact is known. */
export const HOURS = ["day", "gold", "dusk", "night", "last"] as const;
export type Hour = (typeof HOURS)[number];

export type Face =
  | "wren" | "teague" | "cat" | "sael" | "oan" | "dovic" | "pim" | "athren" | "senbi" | "iput" | "hori" | "meret" | "setna"
  | "nan" | "wat" | "tamsin" | "pell" | "crale";

/** Who says it, and what. "" is the narrator. */
export type Line = [Face | "", string];

/** East, north, and which way it looks in degrees clockwise from north, in the life's own world or the one inside it. */
export type Stand = [x: number, y: number, looks: number, where?: "inside"];

/** The eyes shut, and open again somewhere else. `as` is written on the lids. */
export interface Goes {
  to: Stand;
  as: string;
}

export interface Person {
  id: string;
  /** The model it is drawn with. */
  model: string;
  face: Face;
  name: string;
  /** Where it is at each hour. It isn't there at an hour that is left out. */
  at: Partial<Record<Hour, Stand>>;
}

/** Something to look at. */
export interface Place {
  id: string;
  label: string;
  x: number;
  y: number;
  reach: number;
  inside?: true;
  /** A model that turns in the air here from when one fact is known until another is. */
  shows?: { model: string; z: number; after: string; until: string };
}

export interface Choice {
  text: string;
  gives?: string[];
  say: Line[];
  /** Plays the life's tune from memory before `say`. */
  tune?: boolean;
  goes?: Goes;
  /** Leads to an ending. */
  ends?: "keep" | "give";
}

/**
 * One thing that can happen when the player talks to a person or looks at a place. The first whose facts fit is the one
 * that does. A fact of another life is written "school:taught", and where its thing is hidden "school:hid:bell".
 */
export interface Beat {
  at: string;
  hours?: Hour[];
  needs?: string[];
  without?: string[];
  gives?: string[];
  say: Line[];
  /** Sings the whole song from memory, or counts up from one, before `then`. */
  act?: { do: "song" | "countUp"; then: Line[] };
  /** Teaches the life's line of the song after `say`, then goes on with `then`. */
  learn?: { then: Line[] };
  choose?: [Choice, Choice] | [Choice, Choice, Choice];
  goes?: Goes;
  /** The life can be finished without it. */
  aside?: boolean;
}

export interface Hide {
  id: string;
  label: string;
  /** Its luggage tag hangs here, or beside it if this is in something solid that nobody has to climb. */
  x: number;
  y: number;
  /** Height to reach, for one that has to be flown to. */
  z: number;
  /** What Wren says when the thing goes in. */
  say: string;
}

/** A picture with words under it. A `when` fact picks the page only if it is known, "!fact" only if it isn't. */
export interface Plate {
  picture: string;
  when?: string;
  say: Line[];
  /** The song's notes to play under the page, by line. */
  hum?: number[];
  /** Counts down from ten after the page. */
  count?: boolean;
}

export interface Echo {
  x: number;
  y: number;
  z: number;
  say: string;
  inside?: true;
}

export interface Ways {
  places: Record<string, [x: number, y: number]>;
  joins: [string, string][];
  /** Pairs that are only joined by going from one level to another. */
  stairs?: [string, string][];
}

/** A second world that one goes into from the first without leaving the life. */
export interface Inside {
  id: string;
  /** Where one is if nothing else says so. */
  start: Stand;
  /** The place in the outer world that leads in. */
  door: string;
  /** Parts of it that can't be walked between: their middles, the places that lead to the others and out, how far down the
   *  water is, and how much of it washes over the floor at each hour, from 0 to 1. */
  levels: { at: [x: number, y: number]; stairs: string; out?: string; deep: number; wet: [number, number, number, number, number] }[];
  ways: Ways;
}

export interface Goal {
  needs: string[];
  text: string;
  /** Who or what it means. None for the last hour, and in the Place Between, where the cat has said to remember. */
  at?: string;
  /** When there is something to be had there, if not at every hour that it is there. */
  hours?: Hour[];
}

export interface Life {
  id: string;
  number: string;
  title: string;
  /** Names of the five hours. */
  hours: [string, string, string, string, string];
  hero: Face;
  feet: Plate;
  people: Person[];
  places: Place[];
  beats: Beat[];
  /** What the player is after, by the facts that are known. The last that fits is shown, and the cat leads to it. */
  goals: Goal[];
  /** How it ends. The Place Between has no last hour. */
  last?: {
    /** Where the count stops, by index, and what is said there, if the player gave away the cure. */
    mercy?: { at: number; call: string };
    /** The fact that opens it. */
    ready: string;
    thing: string;
    hides: [Hide, Hide, Hide];
    burner: { model: string; face: Face; from: Stand; calls: string[] };
    /** Where fire stands in the way during the count: x, y, size. */
    fires: [number, number, number][];
  };
  echoes: Echo[];
  /** Something to land on: its model, and where. */
  animals?: [model: "sheep" | "goose", x: number, y: number][];
  start: Stand;
  /** How the cat gets about in a world that is too big or too broken up to cross in a straight line. The first is where one starts. */
  ways?: Ways;
  inside?: Inside;
  after: Plate[];
}

/** The song. One syllable to a note: 0 low, 1 middle, 2 high. */
export const SONG: { words: string; notes: [string, number][] }[] = [
  { words: "Nothing is lost", notes: [["noth", 1], ["ing", 2], ["is", 1], ["lost", 0]] },
  { words: "until it is kept", notes: [["un", 0], ["til", 1], ["it", 1], ["is", 2], ["kept", 1]] },
  { words: "so give it away", notes: [["so", 2], ["give", 2], ["it", 1], ["a", 0], ["way", 1]] },
];
