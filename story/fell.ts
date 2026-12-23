import type { Life } from "./types";

export const fell: Life = {
  id: "fell",
  number: "THE THIRD LIFE",
  title: "The Countless Stones",
  hours: ["MORNING", "LATE SUN", "DUSK", "MOONRISE", "THE LAST HOUR"],
  hero: "nan",
  start: [1.0, -4.0, 0],
  feet: {
    picture: "fell",
    say: [
      ["teague", "Look down. What's on your feet?"],
      ["nan", "Boots. A dead man's. He left me them, don't look like that."],
      ["teague", "What's your name?"],
      ["nan", "Nan Arkle. I do babies, mostly. And fevers. And teeth, if they ask nicely."],
      ["teague", "And what do people call you?"],
      ["nan", "To my face?"],
      ["nan", "It's snowing. The third line's in the stones, up on the fell. And there's a man coming."],
    ],
  },
  people: [
    { id: "wat", model: "wat", face: "wat", name: "Wat Fell", at: { day: [-10.4, 1.6, 100], gold: [-10.4, 1.6, 100], dusk: [-9.6, 2.6, 130], night: [-3.4, -1.6, 200] } },
    { id: "tamsin", model: "tamsin", face: "tamsin", name: "Tamsin", at: { day: [6.6, -8.6, 300], gold: [6.6, -8.6, 300], night: [6.8, 5.4, 270] } },
    { id: "pell", model: "pell", face: "pell", name: "Reverend Pell", at: { day: [-6.6, -6.4, 70], gold: [-6.6, -6.4, 70], dusk: [-6.6, -6.4, 70] } },
    { id: "crale", model: "crale", face: "crale", name: "Josias Crale", at: { dusk: [3.4, -6.2, 290], night: [3.4, -6.2, 290] } },
  ],
  places: [
    { id: "stones", label: "COUNT THE STONES", x: 0, y: 6, reach: 2.6 },
    { id: "tenth", label: "THE TENTH STONE", x: 0, y: 11.6, reach: 2.0 },
    { id: "brazier", label: "BRAZIER", x: 0.4, y: -7.4, reach: 1.5 },
    { id: "snowman", label: "SNOWMAN", x: 4.6, y: -11.4, reach: 1.7 },
  ],
  goals: [
    { needs: [], text: "COUNT THE STONES" },
    { needs: ["nine"], text: "WHO COUNTS THEM BEST?" },
    { needs: ["ten"], text: "COUNT AGAIN BY MOONLIGHT" },
    { needs: ["line"], text: "WHO IS THE MAN?" },
    { needs: ["line", "ellen"], text: "FIND WAT AT MOONRISE" },
    { needs: ["ready"], text: "TAP THE SKY: LAST HOUR" },
  ],
  beats: [
    {
      at: "stones", without: ["nine"], gives: ["nine"],
      say: [
        ["", "They call them the Countless Stones. Nobody gets the same number twice."],
        ["nan", "Nine."],
        ["nan", "I've got nine every time for forty years. I've never liked to say."],
        ["teague", "Is there anybody who gets a different number?"],
      ],
    },
    { at: "stones", hours: ["night"], needs: ["ten"], say: [["nan", "...eight, nine. Ten."], ["nan", "Well, there you are. North side. As if you'd been there the whole time."]] },
    { at: "stones", hours: ["night"], say: [["nan", "Nine. ...Is it nine? I've gone and lost my place. That moon."]] },
    { at: "stones", say: [["nan", "Nine. There's a gap on the north side, like a missing tooth."]] },

    {
      at: "wat", needs: ["line", "ellen"], hours: ["night"], without: ["ready", "up"], gives: ["ready", "up"],
      say: [
        ["wat", "Yan. Tan. Tethera. Methera. Pimp. Get in, tha daft beggars."],
        ["wat", "They're coming up the lane with torches, lass. Whole village. Half of 'em tha delivered."],
        ["nan", "He's counting down, the man in front. Do you never count down?"],
        ["wat", "Why'd you count down? You'd run out."],
        ["wat", "Whatever tha's got there, put it somewhere. I'd say run, but tha won't."],
        ["nan", "In these boots?"],
      ],
    },
    {
      at: "wat", needs: ["line", "ellen"], hours: ["night"], without: ["ready"], gives: ["ready"],
      say: [
        ["wat", "They're coming up the lane with torches, lass. Whole village. Half of 'em tha delivered."],
        ["nan", "I know. I told them all to breathe, and look what they do with it."],
        ["wat", "Whatever tha's got there, put it somewhere. I'd say run, but tha won't."],
        ["nan", "In these boots?"],
      ],
    },
    {
      at: "wat", without: ["up"], gives: ["up"], aside: true,
      say: [
        ["wat", "Yan. Tan. Tethera. Methera. Pimp."],
        ["nan", "Morning, Wat. All there?"],
        ["wat", "Aye. Sethera, lethera, hovera, dovera, dick. That's ten, and I'm out of sheep."],
        ["nan", "Do you never count down?"],
        ["wat", "Why'd you count down? You'd run out."],
      ],
    },
    { at: "wat", needs: ["nine"], without: ["ten"], say: [["wat", "Nine stones. My da always said ten. But my da only went up there at night, and he drank."], ["wat", "Ask the vicar's lass. She's never in bed."]] },
    { at: "wat", hours: ["night"], say: [["wat", "Sheep won't settle. There's summat coming up the lane that's cold, and it's not the snow."]] },
    { at: "wat", say: [["wat", "Tha can jump on 'em if tha likes. They don't mind. They're mostly air."]] },

    {
      at: "tamsin", hours: ["night"], without: ["ten"], gives: ["ten"],
      say: [
        ["tamsin", "You didn't see me."],
        ["nan", "I never do. What are you counting?"],
        ["tamsin", "The stones. There's ten. I told Papa, and he said count again, so I counted again, and there were ten."],
        ["tamsin", "The extra one's only there when the moon is. It's shy."],
      ],
    },
    {
      at: "tamsin", needs: ["line"], without: ["asked"], gives: ["asked"], aside: true,
      say: [
        ["tamsin", "What's that you've got? Is it magic? Papa says you haven't got any, but he says it very fast."],
        ["nan", "It's a tune."],
        ["tamsin", "Do it."],
        ["", "You don't teach outside the trade. Your mother said so, and hers did. Nobody's ever said why."],
      ],
      choose: [
        {
          text: "TEACH HER", gives: ["taught"], tune: true,
          say: [
            ["tamsin", "That's Mam's!"],
            ["nan", "It's what?"],
            ["tamsin", "That's the one Mam does, for the baby. She does it faster."],
            ["nan", "...And where did she get it?"],
            ["tamsin", "Off her mam. Everybody's mam does it. Didn't yours?"],
          ],
        },
        { text: "IT'S A SECRET", say: [["tamsin", "It didn't sound like one. It sounded like bedtime."]] },
      ],
    },
    { at: "tamsin", needs: ["taught"], say: [["tamsin", "So give it a-way. You do the end wrong. It's all right. I'll show you."]] },
    { at: "tamsin", hours: ["night"], say: [["tamsin", "Ten. Told you. Go and look, I'm not allowed."]] },
    { at: "tamsin", say: [["tamsin", "I'm not allowed to talk to you. This is my snowman. He's called Bishop."], ["tamsin", "Come and find me when the moon's up. I'll be asleep. I won't, though."]] },

    {
      at: "tenth", hours: ["night"], needs: ["ten"], without: ["line", "heard"],
      gives: ["heard"],
      say: [
        ["", "It wasn't here this morning. It has the look of someone who has been waiting to be asked."],
        ["", "There's frost all over it. Under the frost, carved very small, is an ear."],
        ["nan", "It wants a word. I don't know it. Nobody ever told me any word."],
        ["teague", "Wren. Do you?"],
      ],
    },
    {
      at: "tenth", hours: ["night"], needs: ["heard"], without: ["line", "spoke"],
      say: [["", "The ear waits."]],
      choose: [
        { text: "PLEASE", say: [["", "Nothing. It's heard that one."]] },
        { text: "AMMU", gives: ["spoke"], say: [["nan", "Ammu."], ["", "The frost goes off it all at once, like a breath."]] },
        { text: "OPEN", say: [["", "Nothing. It isn't a door. It's more of a listener."]] },
      ],
    },
    {
      at: "tenth", hours: ["night"], needs: ["spoke"], without: ["line"], gives: ["line"],
      say: [
        ["", "There's a hollow in the stone, and a bell in the hollow, no bigger than a thimble."],
        ["", "It has three dents in it. Each one rings a different note."],
      ],
      learn: {
        then: [
          ["", "SO GIVE IT AWAY."],
          ["nan", "Is that it? Three lives, for that?"],
          ["teague", "What does it mean?"],
          ["wren", "I don't know yet. I've got all the bits. I've not looked at them together."],
        ],
      },
    },
    { at: "tenth", hours: ["night"], needs: ["line"], say: [["", "Just a stone now. It looks relieved."]] },
    { at: "tenth", hours: ["night"], say: [["", "You could have sworn there wasn't one here. You look at it. It looks away."]] },
    { at: "tenth", say: [["", "A gap in the ring. The snow hasn't settled in it."]] },

    {
      at: "crale", hours: ["dusk", "night"], without: ["ellen"], gives: ["ellen"],
      say: [
        ["crale", "You'll forgive me if I don't come nearer the fire. I never have been easy with it."],
        ["nan", "You've brought enough wood."],
        ["crale", "Three. Two. One. Ten bundles. I like to know when I've finished."],
        ["nan", "Who was it?"],
        ["", "He takes a while."],
        ["crale", "Ellen. She was nine. It was a fever."],
        ["crale", "There was a woman like you at Thornby who had a cure for it. She wouldn't tell me what was in it."],
        ["crale", "It's a secret, she said. It's always been a secret. She was proud of it."],
        ["crale", "So I burned her. And then I found I couldn't stop."],
      ],
      choose: [
        {
          text: "TELL HIM THE CURE", gives: ["cure"],
          say: [
            ["nan", "Willow bark. Boil it. Put honey in, or she'll not take it."],
            ["crale", "And what else?"],
            ["nan", "That's all it is. That's all it ever was."],
            ["", "He rubs his wrist, where the burn is."],
            ["crale", "...There's a willow by our door."],
          ],
        },
        { text: "SAY NOTHING", say: [["crale", "No. She wouldn't, either."]] },
      ],
    },
    { at: "crale", needs: ["cure"], say: [["crale", "Willow. ...I used to sit her under it."]] },
    { at: "crale", say: [["crale", "Tonight, mistress. I'll count, so that people can stand back."]] },

    {
      at: "pell", without: ["letter"], gives: ["letter"], aside: true,
      say: [
        ["pell", "Mistress Arkle! I've, ah. I've written a letter. I wish I hadn't."],
        ["nan", "Who to?"],
        ["pell", "There's a man who finds... who finds people out. You saved Margaret's life. And the baby's."],
        ["pell", "And I asked you how, and you said it was a secret. And I was so frightened."],
        ["nan", "It was hot water and swearing, vicar. I was being polite about the swearing."],
      ],
    },
    { at: "pell", hours: ["dusk"], say: [["pell", "He's here. He's very courteous. He asked where we keep the wood."]] },
    { at: "pell", say: [["pell", "I could write another letter. I could write it now. It would take four days."]] },

    { at: "brazier", hours: ["dusk", "night"], say: [["", "The only warm thing for five miles, and there's a man standing as far from it as he can."]] },
    { at: "brazier", say: [["", "Cold ashes. You add a stick, out of habit. Someone'll be glad of it."]] },
    { at: "snowman", say: [["", "He has a turnip nose, a real hat, and an air of quiet authority. This must be Bishop."]] },
  ],
  last: {
    ready: "ready",
    thing: "the bell",
    hides: [
      { id: "yew", label: "TOP OF THE YEW", x: -9.4, y: 9.6, z: 4.6, say: "In the top of the yew, in an old crow's nest. The crow can have the rent." },
      { id: "step", label: "UNDER THE DOORSTEP", x: 8.6, y: 1.4, z: 0, say: "Under my own doorstep. Everyone's been over it. Nobody's looked down." },
      { id: "snowman", label: "IN THE SNOWMAN", x: 4.6, y: -11.4, z: 0, say: "In the snowman. I know. I know. But look at him." },
    ],
    mercy: { at: 8, call: "...Willow. HIDE THE BELL." },
    burner: { model: "crale", face: "crale", from: [2.4, -9.0, 330], calls: ["Stand back, good people. TEN.", "NINE.", "EIGHT.", "SEVEN.", "SIX.", "FIVE.", "FOUR.", "THREE.", "TWO.", "ONE."] },
    fires: [[-2.6, -3.2, 1.2], [4.2, -1.8, 1.2], [-5.4, 0.6, 1.1], [6.4, -5.4, 1.1], [-3.8, -9.6, 1.2], [5.2, 8.6, 1.1], [-6.0, 7.0, 1.0]],
  },
  animals: [["sheep", -12.6, 3.4], ["sheep", -11.8, -0.4], ["sheep", -8.4, 0.2], ["sheep", -13.4, 1.4], ["sheep", -7.6, 3.2]],
  echoes: [
    { x: 13.2, y: -4.0, z: 0.6, say: "The first cry. Every time. You never get used to the first cry." },
    { x: -13.4, y: -11.4, z: 0.6, say: "Your mother's hands, showing you how, and not telling you why." },
    { x: 0, y: 6, z: 5.0, say: "The fell from above, and one lit window, and knowing whose." },
    { x: -11.6, y: -4.6, z: 9.4, say: "Church bells, in snow. As if somebody had put a coat on them." },
    { x: 11.6, y: 1.6, z: 5.4, say: "Nine babies in one winter, and every one of them furious." },
  ],
  after: [
    { picture: "snow", when: "cure", say: [["", "He got to three."], ["", "Then he put his torch down in the snow, and said, 'Willow', and walked home."], ["", "It was eleven miles. He never burned anybody again. Nobody knew what to do, so they went to bed."]] },
    { picture: "fire", when: "!cure", say: [["", "He got to one."], ["nan", "It was all right. It was quick, and it was snowing. I was thinking about willow bark."], ["nan", "I was thinking, I should have told him. It wasn't even mine."]] },
    { picture: "snow", when: "taught", hum: [2], say: [["", "Down the lane, Tamsin was singing the baby to sleep. She did the end the way you showed her. Slower."]] },
    { picture: "reel", say: [
      ["teague", "All right, Wren. Come away from there. I'll count you further down. Ten. Nine."],
      ["teague", "Eight. Seven. Six."],
      ["teague", "Five. Did she say willow bark?"],
      ["teague", "Four. There was a willow by our door. I used to sit her under it. Ellen."],
      ["teague", "No. I haven't got a... I never had a..."],
      ["teague", "Three."],
      ["", "The tape goes round."],
      ["wren", "Ambrose?"],
      ["", "Nobody is counting."],
    ] },
  ],
};
