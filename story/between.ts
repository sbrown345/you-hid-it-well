import type { Beat, Life, Place } from "./types";

/** The nine places where something could have been hidden, set down again on three pieces of the lives they came from. */
const SPOTS: { life: string; hide: string; label: string; x: number; y: number; reach: number; cold: string }[] = [
  { life: "school", hide: "bell", label: "THE BELL", x: -13.6, y: 3.4, reach: 1.9, cold: "The bell. It's empty, and a bit offended." },
  { life: "school", hide: "well", label: "THE WELL", x: -11.4, y: 0.2, reach: 2.7, cold: "The well. Stars, all the way down. No shell." },
  { life: "school", hide: "fig", label: "THE FIG TREE", x: -14.2, y: -2.8, reach: 1.9, cold: "The fig tree. Roots, and a snail who'd like to be left out of it." },
  { life: "house", hide: "pond", label: "THE GOOSE POND", x: 11.6, y: 3.2, reach: 1.9, cold: "The goose pond. A goose looks at you. It knows something. It isn't this." },
  { life: "house", hide: "paws", label: "THE SPHINX", x: 14.2, y: 0.2, reach: 2.0, cold: "The sphinx. Sand between the paws, and nothing in the sand." },
  { life: "house", hide: "palm", label: "THE DATE PALM", x: 11.6, y: -3.2, reach: 1.9, cold: "The date palm. Dates." },
  { life: "fell", hide: "yew", label: "THE YEW", x: -3.4, y: 13.8, reach: 1.9, cold: "The yew. One crow's nest. One crow, asking for rent." },
  { life: "fell", hide: "step", label: "THE DOORSTEP", x: 0, y: 14.8, reach: 1.8, cold: "Your own doorstep. Forty years of other people's mud." },
  { life: "fell", hide: "snowman", label: "THE SNOWMAN", x: 3.4, y: 13.6, reach: 1.8, cold: "The snowman. You ask him. He's very discreet." },
];

const FOUND: Record<string, Beat["say"]> = {
  "school:bell": [["", "Inside the bell, where nobody looks up. A shell, the size of a fist."]],
  "school:well": [["", "You reach into the well, past the stars. Somebody's hand puts a shell in yours."]],
  "school:fig": [["", "Between two roots, tucked in. A shell, the size of a fist."]],
  "house:pond": [["", "A goose comes up with it. She has never told anybody. The clay whistle."]],
  "house:paws": [["", "Between the paws, where a cat would put it. The clay whistle."]],
  "house:palm": [["", "At the very top, in among the dates. The clay whistle."]],
  "fell:yew": [["", "In the crow's nest. The crow has polished it. The little bell."]],
  "fell:step": [["", "Under the step, where nobody looked down. The little bell."]],
  "fell:snowman": [["", "Under the hat. He's kept it frozen for you. The little bell."]],
};

const THINGS: Record<string, string> = { school: "shell", house: "whistle", fell: "bell" };

const places: Place[] = SPOTS.map((s) => ({ id: `${s.life}-${s.hide}`, label: s.label, x: s.x, y: s.y, reach: s.reach }));

const looks: Beat[] = SPOTS.flatMap((s): Beat[] => {
  const at = `${s.life}-${s.hide}`;
  const thing = THINGS[s.life]!;
  return [
    {
      at, needs: ["asked", `${s.life}:hid:${s.hide}`], without: [thing], gives: [thing],
      say: [...FOUND[`${s.life}:${s.hide}`]!, ["", "There's a luggage tag on it, in your handwriting: YOU HID IT WELL."]],
    },
    { at, needs: [thing, `${s.life}:hid:${s.hide}`], say: [["", "You've been here. You're nearly sure you've been here before that, too."]] },
    { at, needs: ["asked"], say: [["", s.cold]] },
    { at, say: [["", `${s.cold.split(".")[0]}. It looks at you as if you ought to remember something.`], ["cat", "Over here first, please."]] },
  ];
});

export const between: Life = {
  id: "between",
  number: "",
  title: "The Place Between",
  hours: ["", "", "", "", ""],
  hero: "wren",
  start: [0, -5.2, 0],
  feet: {
    picture: "between",
    say: [
      ["", "Nobody asks, so you ask yourself. Look down. What's on your feet?"],
      ["wren", "Wellingtons. Mine. And under them a paving stone, and under that, nothing at all."],
      ["cat", "Finally."],
      ["wren", "Did you just..."],
      ["cat", "Four thousand years. Come over here, please. I don't shout."],
    ],
  },
  people: [
    { id: "cat", model: "cat", face: "cat", name: "The Cat", at: { day: [0, -2.4, 180] } },
    { id: "sael", model: "sael", face: "sael", name: "Sael", at: { day: [-6.6, 1.6, 100] } },
    { id: "senbi", model: "senbi", face: "senbi", name: "Senbi", at: { day: [7.4, 0.6, 260] } },
    { id: "nan", model: "nan", face: "nan", name: "Nan", at: { day: [0.4, 7.6, 180] } },
    { id: "teague", model: "teague", face: "teague", name: "Winifred Teague", at: { day: [0, -14.4, 0] } },
  ],
  places: [...places, { id: "tree", label: "THE LAMP TREE", x: 0, y: 1.6, reach: 1.9 }],
  goals: [
    { needs: [], text: "TALK TO THE CAT" },
    { needs: ["asked"], text: "WHERE DID YOU HIDE THEM?" },
    { needs: ["shell", "whistle", "bell"], text: "SING IT AT THE TREE" },
    { needs: ["sung"], text: "GO TO WINIFRED" },
    { needs: ["morning"], text: "TALK TO THE CAT" },
  ],
  beats: [
    {
      at: "cat", needs: ["morning"],
      say: [
        ["cat", "There are two ways home. There usually are."],
        ["cat", "One way, you keep it. It'll be safe with you, and nobody will burn anything over it, for a while."],
        ["cat", "The other way, you don't."],
        ["wren", "Which one do you..."],
        ["cat", "I've had eight lives of the first one. This is my ninth. I'd like it to have radiators."],
      ],
      choose: [
        { text: "KEEP IT", ends: "keep", say: [["wren", "It's safer with me."], ["cat", "Yes. You always say that."]] },
        { text: "GIVE IT AWAY", ends: "give", say: [["wren", "It's lost property. It's not mine."], ["cat", "There she is."]] },
      ],
    },
    { at: "cat", needs: ["sung"], say: [["cat", "She's down at the end, where the lamps are out. Be kind. Nobody's ever counted her anywhere."]] },
    { at: "cat", needs: ["shell", "whistle", "bell"], say: [["cat", "That's all three. Take them to the tree and do the whole thing, start to finish. Nobody ever has."]] },
    {
      at: "cat", without: ["asked"], gives: ["asked"],
      say: [
        ["cat", "Tax. Her Excellency. Trouble. Biscuit. I answered to food."],
        ["wren", "That was you? Every time?"],
        ["cat", "I get nine. You just keep coming back, I don't know what your arrangement is."],
        ["cat", "Three times you've been given something to look after. Three times you've hidden it."],
        ["cat", "And I've sat next to it, and you've never once come back."],
        ["cat", "So go and get them. A shell, a whistle and a bell."],
        ["wren", "Where are they?"],
        ["cat", "You hid them. You're the only one who knows."],
        ["cat", "You did it well, too. I've been meaning to say."],
      ],
    },
    { at: "cat", say: [["cat", "The island's to the west, Egypt's to the east and the snow's to the north. If you get stuck, look for where I'm sitting."]] },

    ...looks,

    { at: "sael", needs: ["sung"], say: [["sael", "I stood up straight. Did you see? Right at the end."]] },
    { at: "sael", needs: ["school:taught"], say: [["sael", "Pim got off the island. She had eleven grandchildren. All of them could sing it."]] },
    { at: "sael", say: [["sael", "I should have taught Pim. I thought there'd be time. She hummed what she'd heard through the wall."]] },
    { at: "senbi", needs: ["sung"], say: [["senbi", "'It's implied.' Oh, Iput. It really wasn't."]] },
    { at: "senbi", needs: ["house:taught"], say: [["senbi", "Meret taught the geese. Then she taught the river. My knees, by the way, are magnificent again."]] },
    { at: "senbi", say: [["senbi", "I never told Meret. But Hori did sixty whistles by the Thursday. Thank goodness for crooks."]] },
    { at: "nan", needs: ["sung"], say: [["nan", "So it was bedtime all along. I'll be having words with my mother."]] },
    { at: "nan", needs: ["fell:cure", "fell:taught"], say: [["nan", "He planted willows, after. All down the lane, for anybody."], ["nan", "And Tamsin sings under them. Vicar's lass, and she does the end better than me."]] },
    { at: "nan", needs: ["fell:taught"], say: [["nan", "Tamsin had it off me in one go. She'd had it off her mam already. I felt a right lemon."]] },
    { at: "nan", needs: ["fell:cure"], say: [["nan", "He planted willows, after. All down the lane, for anybody. I'd have liked to see that."]] },
    { at: "nan", say: [["nan", "Willow bark. It would have cost me nothing. That's the only one I think about."]] },

    {
      at: "tree", needs: ["shell", "whistle", "bell"], without: ["sung"], gives: ["sung"],
      say: [
        ["", "A shell, a whistle and a bell. They haven't been in one place since the woman who made it up."],
        ["wren", "From the beginning, then."],
      ],
      act: {
        do: "song",
        then: [
          ["", "NOTHING IS LOST UNTIL IT IS KEPT. SO GIVE IT AWAY."],
          ["senbi", "Oh, no."],
          ["nan", "We read it wrong."],
          ["sael", "We knew there were three lines. We never once thought to sing them together."],
          ["wren", "It isn't a secret at all. It's an instruction. It's telling us not to do... all of this."],
          ["cat", "It's a lullaby. A woman made it up for a baby who wouldn't go to sleep."],
          ["wren", "Ammu."],
          ["cat", "That's not her name. That's what the baby called her."],
          ["cat", "And you lot put it in a vault."],
          ["wren", "But I hum it. Two hundred people hum it. If we hid it, how does everybody..."],
          ["cat", "Children. You can't keep anything from children. It's been going round since the island. It was never lost for a minute."],
          ["cat", "Now. There's a woman at the end of the path who has just remembered being three men."],
        ],
      },
    },
    { at: "tree", needs: ["sung"], say: [["", "Every lamp on it is humming, very quietly, slightly out of time."]] },
    { at: "tree", say: [["", "A tree with lamps in it. There are more of them than you can count. Wat would have a go."]] },

    {
      at: "teague", needs: ["sung"], without: ["morning"], gives: ["morning"],
      say: [
        ["teague", "It was me. The boats. The jars. The wood."],
        ["teague", "I gave them a count. Every time. I thought that made it decent."],
        ["wren", "I know. I was there."],
        ["teague", "Forty years I've sat in that room, bringing people back. I never knew why I couldn't stop."],
        ["wren", "I think you did, a bit."],
        ["", "All round her are the lamps she put out. She's lined them up. She's been trying to count them."],
        ["teague", "I can't get us home, Wren. I only know how to count down."],
        ["wren", "A man I used to know said that if you count down, you run out."],
        ["wren", "Come on. We'll do it the other way."],
      ],
      act: {
        do: "countUp",
        then: [
          ["", "It's morning, as far as you can see in every direction, including down."],
          ["teague", "Is that all there is to it?"],
          ["wren", "That's all it ever was."],
          ["teague", "I should like a fire, when we get in. I've never had one."],
        ],
      },
    },
    { at: "teague", needs: ["morning"], say: [["teague", "Dick. That's ten, is it? I like yours better than mine."]] },
    { at: "teague", say: [["", "She's sitting among dead lamps with her sleeves rolled up. She doesn't look round. You haven't got anything to say to her yet."]] },
  ],
  echoes: [],
  after: [],
};
