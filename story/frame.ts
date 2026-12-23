import type { Plate } from "./types";

/** Before the first life. */
export const opening: Plate[] = [
  { picture: "p1", say: [
    ["", "Under platform four at Marrow Street Station, there was a lost property office."],
    ["", "Wren Calder ran it. For eleven years she'd given people back their umbrellas."],
  ] },
  { picture: "p2", say: [
    ["", "Then, one wet Tuesday, somebody handed in a box."],
    ["", "There was nothing in it but a tag. The museum said it was four thousand years old."],
    ["", "It said YOU HID IT WELL. And it was in Wren's own handwriting."],
    ["", "Wren had never hidden anything in her life. Not in this one, anyway."],
  ] },
  { picture: "p3", say: [
    ["", "So she went to see Winifred Teague, who used to mend radios."],
    ["", "Now Winifred helped people remember who they'd been before they were born."],
    ["teague", "Sorry about the cold. I don't keep matches in the house. Are you nervous?"],
    ["wren", "No."],
    ["teague", "You're humming."],
  ] },
  { picture: "p3", hum: [0], say: [
    ["wren", "Oh. I do that. It's only four notes. I don't know where I got them."],
    ["", "Teague wrote something down, and underlined it twice."],
    ["teague", "Then let's find out. The notes, and the tag. Lie back, and close your eyes."],
    ["teague", "I'll count down from ten. When I get to one, you'll be somebody else, a long time ago."],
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
    ["", "On Wednesday, Wren wedged the Lost Property door open and put a sign out."],
    ["", "FREE TO A GOOD HOME. By four o'clock only the owl was left, and it was holding the door."],
  ] },
  { picture: "tapes", say: [
    ["", "Teague posted the tapes back. All two hundred and thirteen, with a note."],
    ["", "It said: I believe this is yours. So does everybody else."],
  ] },
  { picture: "platform", hum: [0], say: [["", "And on platform four the chime went, as it did every eleven minutes."]] },
  { picture: "platform", hum: [0, 1, 2], say: [
    ["", "Four notes. Then, without thinking about it, everyone on the platform hummed the rest."],
    ["", "Nobody looked up. Wren did."],
  ] },
  { picture: "nine", say: [
    ["wren", "Is that you done, then? Nine?"],
    ["", "The cat had stopped talking, as cats do. She got into the box, turned round twice, and lay down on the tag."],
    ["", "She lived to be twenty-two. There were radiators."],
    ["", "THE END"],
  ] },
];
