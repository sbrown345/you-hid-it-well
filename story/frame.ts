import type { Plate } from "./types";

/** Before the first life. */
export const opening: Plate[] = [
  { picture: "p1", say: [["", "Marrow Street Station. Lost Property."], ["", "Wren Calder has been giving people back their umbrellas for eleven years."]] },
  { picture: "p2", say: [["", "On Tuesday somebody handed in a box. There was only a tag in it. It was four thousand years old."], ["", "It was in Wren's handwriting."]] },
  { picture: "p3", say: [
    ["", "Ambrose Teague used to mend radios. Now he hypnotises people, and tapes it."],
    ["", "It was a cold room. There wasn't a match in the house."],
    ["teague", "What do you do when you're nervous?"],
    ["wren", "I hum."],
    ["teague", "Hum what?"],
  ] },
  { picture: "p3", hum: [0], say: [
    ["wren", "That. Four notes. I don't know where I got it."],
    ["", "He wrote something down, and underlined it twice."],
    ["teague", "Lie back. I'll count down from ten, and when I get to one you'll be somewhere else."],
    ["wren", "What about your cat?"],
    ["teague", "I haven't got a cat. She came in with you."],
  ], count: true },
];

export const keep: Plate[] = [
  { picture: "keep", say: [["", "So Wren put a tag on it, and hid it."], ["", "She hid it very well."]], count: true },
  { picture: "between", say: [["", "Look down. What's on your feet?"], ["cat", "Wellingtons. Shall we try that again?"]] },
];

export const give: Plate[] = [
  { picture: "match", say: [
    ["", "Teague knelt at the grate for a long time with next door's matches."],
    ["teague", "It's only small, isn't it? To start with."],
    ["wren", "Was she called Ellen? In this one?"],
    ["teague", "I never had one, in this one. I had two hundred and thirteen of you."],
  ] },
  { picture: "free", say: [
    ["", "On Wednesday, Marrow Street Lost Property wedged its door open and put a sign out."],
    ["", "FREE TO A GOOD HOME. By four o'clock there was nothing left but the owl, and the owl was holding the door."],
  ] },
  { picture: "tapes", say: [
    ["", "He posted the tapes back. All two hundred and thirteen, with a note."],
    ["", "It said: I believe this is yours. So does everybody else."],
  ] },
  { picture: "platform", hum: [0], say: [["", "And on platform four, as it had every eleven minutes for as long as anybody could remember, the chime went."]] },
  { picture: "platform", hum: [0, 1, 2], say: [
    ["", "Four notes. Then, because nobody was thinking about it, everyone on the platform hummed the rest."],
    ["", "Nobody looked up. Wren did."],
  ] },
  { picture: "nine", say: [
    ["wren", "Is that you done, then? Nine?"],
    ["", "The cat had stopped talking, as cats do. She got into the box, turned round twice, and lay down on the tag."],
    ["", "She lived to be twenty-two. There were radiators."],
  ] },
];
