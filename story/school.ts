import type { Goes, Life, Line } from "./types";

const OUT: Goes = { to: [-39.9, 8.0, 90], as: "BACK UP" };
const FIRST: Goes = { to: [-50, -27.2, 180, "inside"], as: "THE FIRST FLOOR" };
const FIRST_BY_STAIRS: Goes = { to: [-50, -53.0, 0, "inside"], as: "THE FIRST FLOOR" };
const THIRD: Goes = { to: [50, -30.6, 180, "inside"], as: "THE THIRD FLOOR" };
const NINTH: Goes = { to: [0, 26.6, 0, "inside"], as: "THE NINTH FLOOR" };

const FOUND_IT: Line[] = [
  ["", "Behind the lamp oil, on a folded towel, like something he was ashamed of. A shell, the size of a fist."],
  ["", "It has three holes in it, and you hold it to your ear, because anybody would."],
];
const SANG_IT: Line[] = [
  ["", "NOTHING IS LOST."],
  ["teague", "...Sing that again?"],
  ["wren", "That's it. That's what I hum."],
  ["teague", "Yes. I thought it might be."],
];

export const school: Life = {
  id: "school",
  number: "THE FIRST LIFE",
  title: "The Drowning School",
  hours: ["MORNING", "LATE SUN", "DUSK", "NIGHT", "THE LAST HOUR"],
  hero: "sael",
  start: [-4.6, -32.5, 8],
  ways: {
    places: {
      quay: [-4.6, -32.5], lane: [-2.4, -23], gate: [0, -14.6], court: [0, -7], west: [-7.4, 5.4], east: [7.4, 6.6], temple: [0, 7.6],
      path: [-19, 7], quarry: [-33.4, 7], vault: [-41.4, 8], corner: [11.6, 8.4], causeway: [19.6, 10.4], head: [36.4, 24.6], tower: [40, 28],
      gap: [11, -9.6], orchard: [22.6, -12.4], fig: [34.2, -14.4], strand: [28.6, -21.4], market: [10, -33.6], bend: [20.6, -36.2], cove: [22.6, -27],
      planks: [-37.4, -1], landing: [-27.2, -29.8], yard: [-23, -31.6], nets: [-19.8, -34.6], jetty: [-10, -35.4], pier: [-10, -44],
    },
    joins: [
      ["quay", "lane"], ["lane", "gate"], ["gate", "court"], ["court", "west"], ["court", "east"], ["west", "temple"], ["east", "temple"], ["west", "path"], ["path", "quarry"], ["quarry", "vault"],
      ["east", "corner"], ["corner", "causeway"], ["causeway", "head"], ["head", "tower"], ["court", "gap"], ["gap", "orchard"], ["orchard", "fig"], ["orchard", "strand"], ["fig", "strand"],
      ["strand", "cove"], ["cove", "bend"], ["bend", "market"], ["market", "quay"], ["vault", "planks"], ["quarry", "planks"], ["planks", "landing"], ["landing", "yard"], ["yard", "nets"], ["nets", "quay"], ["quay", "jetty"], ["jetty", "pier"], ["jetty", "nets"],
    ],
  },
  inside: {
    id: "vault",
    start: FIRST.to,
    door: "door",
    levels: [
      { at: [-50, -40], stairs: "stairs1", out: "out", deep: 14, wet: [0, 0, 0, 0, 0] },
      { at: [50, -40], stairs: "stairs3", deep: 0, wet: [0, 0, 0, 0, 0] },
      { at: [0, 40], stairs: "stairs9", deep: 0.35, wet: [0.12, 0.2, 0.32, 0.5, 0.6] },
    ],
    ways: {
      places: {
        in: [-50, -27.2], nave: [-50, -33], west: [-55, -40], east: [-45, -40], back: [-50, -47.4], down: [-50, -53],
        oil: [50, -30.6], one: [44.4, -32.0], two: [44.4, -37.4], three: [55.6, -37.4], four: [55.6, -41.8], five: [44.4, -41.8], six: [44.4, -46.6], end: [54.4, -48.6],
        landing: [0, 26.6], south: [0, 34.0], left: [-6.0, 40], right: [6.0, 40], north: [0, 46.0], dais: [0, 51.6], pump: [-12.4, 40], wall: [13.4, 40],
      },
      joins: [
        ["in", "nave"], ["nave", "west"], ["nave", "east"], ["west", "back"], ["east", "back"], ["back", "down"],
        ["oil", "one"], ["one", "two"], ["two", "three"], ["three", "four"], ["four", "five"], ["five", "six"], ["six", "end"],
        ["landing", "south"], ["south", "left"], ["south", "right"], ["left", "north"], ["right", "north"], ["north", "dais"], ["left", "pump"], ["right", "wall"],
      ],
      stairs: [["down", "oil"], ["oil", "landing"]],
    },
  },
  feet: {
    picture: "school",
    say: [
      ["teague", "Look down. What's on your feet?"],
      ["wren", "Nothing. Wet stone. I'm barefoot. I'm... young. Twelve?"],
      ["teague", "What do they call you?"],
      ["sael", "Sael. I ring the bell. It's an island. It's the last day."],
      ["teague", "How do you know it's the last?"],
      ["sael", "I remember it."],
      ["teague", "Then you can go to any hour of it. Tap the sky, and close your eyes."],
      ["teague", "UP walks. Rest a finger on the left or the right to turn. START talks, or jumps."],
      ["teague", "Press it again in the air, and you'll fly. People do. Don't let it alarm you."],
    ],
  },
  people: [
    { id: "oan", model: "oan", face: "oan", name: "Mother Oan", at: { day: [0.2, 7.6, 180], gold: [2.6, 1.6, 215], dusk: [0.2, 7.6, 180], night: [-2.2, 7.8, 160], last: [0.2, 7.6, 180] } },
    { id: "dovic", model: "dovic", face: "dovic", name: "Dovic", at: { day: [-40.6, 11.0, 120], gold: [-37.6, 5.8, 120], dusk: [-40.6, 11.0, 150], night: [-13.4, 38.4, 60, "inside"] } },
    { id: "pim", model: "pim", face: "pim", name: "Pim", at: { day: [-2.2, -27.4, 200], gold: [23.6, -13.0, 280], dusk: [33.4, -14.6, 300] } },
    { id: "athren", model: "athren", face: "athren", name: "Warden Athren", at: { day: [-9.0, -36.8, 180], gold: [1.6, -35.4, 180], dusk: [-9.0, -36.8, 20], night: [1.6, -34.6, 340] } },
  ],
  places: [
    { id: "carving", label: "TOWER WALL", x: 40.4, y: 28.8, reach: 1.7 },
    { id: "door", label: "VAULT DOOR", x: -42.6, y: 8.0, reach: 1.7 },
    { id: "pool", label: "THE WELL", x: 0, y: 0, reach: 2.7 },
    { id: "fig", label: "FIG TREE", x: 36.2, y: -16.0, reach: 1.9 },
    { id: "waterway", label: "THE WATERWAY", x: -23.0, y: 10.0, reach: 2.2 },
    { id: "nets", label: "THE NETS", x: 6.8, y: -36.2, reach: 1.9 },
    { id: "out", label: "THE WAY OUT", x: -50, y: -24.2, reach: 1.9, inside: true },
    { id: "ledger", label: "THE LEDGER", x: -45.6, y: -31.0, reach: 1.9, inside: true },
    { id: "keeper", label: "THE FIRST KEEPER", x: -57.0, y: -40, reach: 2.2, inside: true },
    { id: "hole", label: "THE SHAFT", x: -50, y: -40, reach: 4.4, inside: true },
    { id: "secret", label: "SEALED SECRETS", x: -42.6, y: -40, reach: 2.0, inside: true },
    { id: "stairs1", label: "THE STAIRS", x: -50, y: -55.8, reach: 2.0, inside: true },
    { id: "stairs3", label: "THE STAIRS", x: 50, y: -27.9, reach: 2.0, inside: true },
    { id: "oil", label: "BEHIND THE LAMP OIL", x: 56.0, y: -48.6, reach: 1.9, inside: true, shows: { model: "shell", z: 0.9, after: "wet", until: "line" } },
    { id: "lamps", label: "LAMP OIL", x: 47.4, y: -39.6, reach: 2.4, inside: true },
    { id: "stairs9", label: "THE STAIRS", x: 0, y: 24.0, reach: 2.0, inside: true },
    { id: "plinth", label: "THE PLINTH", x: 0, y: 53.4, reach: 1.9, inside: true },
    { id: "wheel", label: "THE WHEEL", x: -13.6, y: 43.9, reach: 1.9, inside: true },
    { id: "hand", label: "SCRATCHES", x: 16.0, y: 40, reach: 2.2, inside: true },
  ],
  goals: [
    { needs: [], text: "FIND MOTHER OAN", at: "oan" },
    { needs: ["named"], text: "WHO CARRIED THE SONG?", at: "carving", hours: ["gold"] },
    { needs: ["ammu"], text: "TRY THE VAULT", at: "door" },
    { needs: ["listened"], text: "ASK THE LEDGER", at: "ledger" },
    { needs: ["read"], text: "NINTH FLOOR, THE PLINTH", at: "plinth" },
    { needs: ["gone"], text: "WHO HAS MOVED IT?", at: "dovic", hours: ["night"] },
    { needs: ["wet"], text: "THIRD FLOOR, LAMP OIL", at: "oil" },
    { needs: ["line"], text: "THE WARDEN, AT DUSK", at: "athren", hours: ["dusk"] },
    { needs: ["line", "burns"], text: "TELL MOTHER OAN", at: "oan" },
    { needs: ["ready"], text: "TAP THE SKY: LAST HOUR" },
  ],
  beats: [
    {
      at: "oan", gives: ["named"], without: ["named"],
      say: [
        ["oan", "That's Sael. Nobody else walks as if she's apologising to the floor."],
        ["sael", "You sent for me, Mother?"],
        ["oan", "The Song has three lines, and this School keeps the first. It's in the Vault, in a shell."],
        ["oan", "Tonight it has to be moved."],
        ["sael", "Why tonight?"],
        ["oan", "I've washed my hands nine times since breakfast. Something's coming."],
        ["oan", "The door opens for a name: whoever first carried the Song here. We made it a secret, to keep it safe."],
        ["sael", "What is it?"],
        ["oan", "It was a very good secret. I've forgotten it."],
        ["oan", "It was cut into the bell tower once. Then someone plastered it smooth, to be safer still."],
        ["oan", "I've had my hands all over that wall. Try it with eyes. When the light comes in low."],
      ],
    },
    {
      at: "oan", needs: ["line", "burns"], without: ["ready"], gives: ["ready"],
      say: [
        ["sael", "I have it, Mother. And the Warden's going to burn the boats."],
        ["oan", "Ah. That'll be what my hands knew."],
        ["oan", "Then hide the shell, Sael. Anywhere on the island. Don't tell me where."],
        ["sael", "Then how will anybody find it?"],
        ["oan", "You'll come back for it."],
        ["sael", "When?"],
        ["oan", "When you remember. Go on. And stand up straight. You've nothing to apologise for."],
        ["teague", "Go to the last hour, when you're ready. I'm right here."],
      ],
    },
    { at: "oan", needs: ["ready"], say: [["oan", "Anywhere on the island. In the last hour. And don't tell me, I'm hopeless with secrets. I only forget them."]] },
    { at: "oan", needs: ["line"], say: [["oan", "You have it? Then something's coming for it. Who keeps the boats, at dusk?"]] },
    { at: "oan", needs: ["ammu"], say: [["oan", "Ammu? Is that all? I'd expected something longer."]] },
    { at: "oan", hours: ["gold"], say: [["oan", "The sun's low. I can feel it on one side of my face. Is it on one side of the tower?"]] },
    { at: "oan", hours: ["night"], say: [["oan", "I don't sleep. At my age it's too much like practising."]] },
    { at: "oan", say: [["oan", "The tower wall, child. Low light. I'd go myself, but we'd be there all week."]] },

    {
      at: "carving", hours: ["gold"], needs: ["named"], without: ["ammu"], gives: ["ammu"],
      say: [
        ["", "The sun comes in sideways, and every old scratch in the plaster throws a shadow."],
        ["", "Four letters. A. M. M. U."],
        ["teague", "Is that a name?"],
        ["sael", "It's what the fisher children shout when they fall over."],
      ],
    },
    { at: "carving", needs: ["ammu"], say: [["", "AMMU. Now that you know, you can nearly see it in any light."]] },
    { at: "carving", hours: ["gold"], say: [["", "Scratches, all over it, each with its own small shadow. They might be letters. Whose?"]] },
    { at: "carving", say: [["", "White plaster, smooth as milk. In this light there's nothing on it at all."], ["teague", "Could it be another time of day?"]] },

    {
      at: "door", needs: ["ammu"], without: ["listened"], gives: ["listened"], goes: FIRST,
      say: [
        ["sael", "Ammu."],
        ["", "The door opens, the way a door does for someone who lives there."],
        ["", "Stairs, going down. Nine floors of dark, and somewhere at the bottom of it, water, breathing."],
        ["teague", "I'm right here. Hold the rail, if there's a rail."],
      ],
    },
    { at: "door", needs: ["line"], goes: FIRST, say: [["", "You left it open. It seems kinder."]] },
    { at: "door", needs: ["ammu"], goes: FIRST, say: [["sael", "Ammu."]] },
    { at: "door", say: [["", "It has no handle and no keyhole. It has an ear."], ["", "You try 'please'. It isn't 'please'."]] },

    {
      at: "dovic", hours: ["night"], needs: ["gone"], without: ["wet"], gives: ["wet"],
      say: [
        ["sael", "Dovic. The plinth's empty."],
        ["dovic", "Don't tell Mother Oan."],
        ["dovic", "It's been wet down here all week. It's salt, Sael. It's warm."],
        ["sael", "The sea's coming in?"],
        ["dovic", "The sea was always there. I dug down to it."],
        ["dovic", "So I moved the shell. Third floor, behind the lamp oil. That'll be all right, won't it?"],
      ],
    },
    { at: "dovic", hours: ["night"], needs: ["wet"], say: [["dovic", "Listen. There. It sounds like someone asleep."], ["", "He goes on pumping, quietly, so as not to wake it."]] },
    { at: "dovic", hours: ["night"], say: [["dovic", "Sael! Nobody's allowed down here. I'm not down here. I'm counting the buckets."], ["dovic", "Whatever you do, don't look at the plinth."]] },
    {
      at: "dovic", hours: ["day", "gold"], without: ["dug"], gives: ["dug"], aside: true,
      say: [
        ["dovic", "Nine floors, straight down! Deepest secret in the world, that is."],
        ["sael", "Why so deep?"],
        ["dovic", "Deeper is holier. We've had the whole middle of the island out."],
        ["sael", "What's holding the island up?"],
        ["dovic", "...Tradition."],
      ],
    },
    { at: "dovic", hours: ["dusk"], say: [["dovic", "Not now, Sael. I'm listening to the floor. Come back when the lamps are lit."]] },
    { at: "dovic", say: [["dovic", "Mind the edge. It's mostly edge."]] },

    {
      at: "athren", hours: ["dusk"], without: ["burns"], gives: ["burns"],
      say: [
        ["athren", "Four. Three. Two. One."],
        ["sael", "Why do you count them backwards?"],
        ["athren", "So I know when I've finished."],
        ["athren", "I had an island, Sael. North of here. It had a Song too, down a very deep hole."],
        ["athren", "One night there was a noise, and then I was in a boat, and there wasn't an island."],
        ["sael", "It'll happen here?"],
        ["athren", "Tonight, I think. And the Song mustn't leave this rock and sink the next one. So I'll burn the boats."],
        ["athren", "I'll give everyone a count of ten to get out of them. I'm not a monster."],
        ["", "He rubs his left wrist. There's an old burn, all the way round."],
      ],
    },
    { at: "athren", hours: ["dusk"], without: ["line"], say: [["athren", "You've gone quiet, Sael. People do, when I say it out loud."]] },
    { at: "athren", hours: ["dusk"], say: [["athren", "Don't tell me where you put it. Please. I'd have to do something about it."]] },
    { at: "athren", hours: ["night"], say: [["athren", "Go and stand with Mother Oan. It's a good night to stand near somebody."]] },
    { at: "athren", say: [["athren", "Ten. Nine. Eight. ...You've made me lose my place."], ["", "He starts again. From ten."]] },

    {
      at: "pim", needs: ["line"], without: ["asked"], gives: ["asked"], aside: true,
      say: [
        ["pim", "Is that it? What's in it? Is it the sea? Everybody says it's the sea."],
        ["sael", "It's a song. Part of one."],
        ["pim", "Teach me it."],
        ["", "Never outside the walls. That rule is older than the School."],
      ],
      choose: [
        {
          text: "TEACH HER", gives: ["taught"], tune: true,
          say: [
            ["pim", "It's short."],
            ["sael", "There's more. Nobody here has it."],
            ["pim", "I'll look after this bit till they come, then."],
            ["pim", "We're going out on Da's boat tonight. He says the sea smells wrong."],
          ],
        },
        { text: "IT'S A SECRET", say: [["pim", "Everything's a secret here. Da says that's what's the matter with it."]] },
      ],
    },
    { at: "pim", needs: ["taught"], say: [["pim", "Noth-ing is lost. See? I've still got it."]] },
    { at: "pim", needs: ["ammu"], say: [["pim", "Ammu? That's not a name. Everybody's got one."]] },
    { at: "pim", hours: ["dusk"], say: [["pim", "Ammu's calling me in. She does it with her whole chest."]] },
    { at: "pim", say: [["pim", "I'm not allowed past the well. I've been past it loads."]] },

    { at: "out", goes: OUT, say: [["", "This side of the door has no ear. It never occurred to anybody that someone might be listening from in here."]] },
    {
      at: "ledger", needs: ["listened"], without: ["read"], gives: ["read"],
      say: [
        ["", "One book, for ten thousand secrets. Somebody has ruled every line by hand."],
        ["", "'What the baker puts in it. Fourth floor. Very secret.'"],
        ["", "'Where the last ledger is. Sixth floor. Very secret.'"],
        ["", "'THE FIRST LINE OF THE SONG. Ninth floor, on the plinth. Do not write this down.'"],
      ],
    },
    { at: "ledger", needs: ["wet"], without: ["line"], say: [["", "You could write 'third floor'. You decide that somebody has written down enough."]] },
    { at: "ledger", say: [["", "'The first line of the Song. Ninth floor.' After it, in smaller writing: 'Please don't.'"]] },
    { at: "keeper", say: [["", "The First Keeper, in stone, with one finger on their lips. Nobody knows their name. That was a secret."], ["", "Somebody has hung a wet towel on the arm."]] },
    { at: "hole", say: [["", "You lean over the rail. A long way down there's a green light, and it's going up and down."], ["teague", "Up and down?"], ["wren", "Like a chest."]] },
    {
      at: "secret", without: ["pears"], gives: ["pears"], aside: true,
      say: [["", "Shells, stopped with wax, from floor to ceiling. Each one is somebody's. This one's a hundred years old."]],
      choose: [
        { text: "OPEN IT", say: [["", "'I was the one who ate the pears.'"], ["sael", "Is that all?"], ["", "It has been under guard for a century. It's a very small voice, and it does sound better for having said it."]] },
        { text: "LEAVE IT", say: [["", "You put your ear to the wax. It might be the sea. It might be somebody who has been waiting a long time to be asked."]] },
      ],
    },
    { at: "secret", say: [["", "'I don't like the soup.' 'I never learned the words.' 'It was me.' 'It was me.' 'It was me.'"]] },
    {
      at: "stairs1", say: [["", "Cut into the rock, round and round. The rail's warm from everybody else's hands."]],
      choose: [{ text: "THIRD FLOOR", goes: THIRD, say: [] }, { text: "NINTH FLOOR", goes: NINTH, say: [] }, { text: "STAY HERE", say: [] }],
    },
    {
      at: "stairs3", say: [["", "Somebody has carved a joke on the bottom step. You'd have to go right down to read the end of it."]],
      choose: [{ text: "NINTH FLOOR", goes: NINTH, say: [] }, { text: "FIRST FLOOR", goes: FIRST_BY_STAIRS, say: [] }, { text: "STAY HERE", say: [] }],
    },
    {
      at: "stairs9", needs: ["wet"], say: [["", "The water's on the second step now."]],
      choose: [{ text: "THIRD FLOOR", goes: THIRD, say: [] }, { text: "FIRST FLOOR", goes: FIRST_BY_STAIRS, say: [] }, { text: "STAY HERE", say: [] }],
    },
    {
      at: "stairs9", say: [["", "The end of the joke's under water."]],
      choose: [{ text: "THIRD FLOOR", goes: THIRD, say: [] }, { text: "FIRST FLOOR", goes: FIRST_BY_STAIRS, say: [] }, { text: "STAY HERE", say: [] }],
    },
    {
      at: "plinth", needs: ["read"], without: ["gone"], gives: ["gone"],
      say: [
        ["", "The deepest, holiest, most secret place in the world. There's nothing on it."],
        ["", "Only a ring in the dust, the size of a fist."],
        ["teague", "Has someone taken it?"],
        ["sael", "Someone's moved it. There's a bootprint. It's Dovic's. He'll be down here, when he thinks we're all asleep."],
      ],
    },
    { at: "plinth", needs: ["line"], say: [["", "It looks better without anything on it. It looks like a table."]] },
    { at: "plinth", needs: ["gone"], say: [["", "A ring in the dust, the size of a fist. And one boot, size enormous."]] },
    { at: "plinth", say: [["", "A plinth, with nothing on it. You'd need to know what ought to be there."]] },
    {
      at: "oil", needs: ["wet", "burns"], without: ["line"], gives: ["line"], say: FOUND_IT,
      learn: { then: [...SANG_IT, ["sael", "And tonight the Warden's going to burn the boats. Mother has to know."]] },
    },
    {
      at: "oil", needs: ["wet"], without: ["line"], gives: ["line"], say: FOUND_IT,
      learn: { then: [...SANG_IT, ["sael", "Mother says something's coming. The Warden might know what. He counts the boats in, at dusk."]] },
    },
    { at: "oil", needs: ["line"], say: [["", "A folded towel, with a dent in it."]] },
    { at: "oil", say: [["", "The very back, behind the last of the jars. If you'd something to hide from Mother Oan, you'd put it here."]] },
    { at: "lamps", needs: ["wet"], without: ["line"], say: [["", "Lamp oil, a wall of it. Behind it, Dovic said. All the way behind."]] },
    { at: "lamps", say: [["", "Enough oil to light every lamp on the island for a hundred years. They've been told not to waste it, so they sit in the dark."]] },
    { at: "wheel", needs: ["wet"], say: [["", "Bucket, up. Bucket, over. The sea goes up nine floors, along the waterway, and back into the sea."]] },
    { at: "wheel", say: [["", "It turns all day and all night, lifting something. The something's getting higher."]] },
    {
      at: "hand", without: ["older"], gives: ["older"], aside: true,
      say: [
        ["", "Low down, where a child would reach. A boat, done with a nail, and two people in it. One's tall. One's small."],
        ["", "Four letters over the tall one. AMMU."],
        ["teague", "Dovic's a tidy hand."],
        ["sael", "It isn't his. This is old stone. He dug nine floors down, and somebody had been here first."],
      ],
    },
    { at: "hand", say: [["", "The small one's mouth is open. You'd always thought shouting. It could be singing."]] },

    { at: "pool", hours: ["night"], say: [["", "There are stars in it. The water is higher than it was, and tastes of salt."]] },
    { at: "pool", say: [["", "Sweet water, on an island in the sea. Nobody here thinks that's strange. That's strange."]] },
    { at: "waterway", needs: ["wet"], say: [["", "It carries the sea back to the sea. All day, all night. Somebody down there has been bailing out an island."]] },
    { at: "waterway", say: [["", "Water runs along the top, day and night, out of the Vault and away to sea. Nobody has asked Dovic where it comes from."]] },
    { at: "nets", say: [["", "Nets, drying. Every hole has a neat knot beside it. Every knot has another hole."]] },
    { at: "fig", say: [["", "The oldest thing on the island. It has seen every one of these secrets walk past."]] },
  ],
  last: {
    ready: "ready",
    thing: "the shell",
    hides: [
      { id: "bell", label: "IN THE BELL", x: 43.0, y: 29.0, z: 6.4, say: "Inside the bell. Nobody ever looks up inside a bell." },
      { id: "well", label: "DOWN THE WELL", x: 0, y: 0, z: 0, say: "Down the well. It fell for longer than it should have." },
      { id: "fig", label: "UNDER THE FIG TREE", x: 36.2, y: -16.0, z: 0, say: "Under the fig tree, between two roots, like tucking someone in." },
    ],
    burner: { model: "athren", face: "athren", from: [-6.0, -36.0, 0], calls: ["Out of the boats, please. TEN.", "NINE.", "EIGHT.", "Leave the nets. SEVEN.", "SIX.", "FIVE. Is that everybody?", "FOUR.", "THREE.", "TWO.", "ONE. I'm so sorry."] },
    fires: [[-9.8, -38.6, 1.2], [2.6, -37.6, 1.2], [-3.4, -29.6, 1.1], [-1.4, -21.8, 1.2], [3.6, -11.2, 1.1], [-4.4, -6.0, 1.3], [6.6, -1.6, 1.1]],
  },
  echoes: [
    { x: -21.4, y: -34.0, z: 0.6, say: "The smell of rope. Somebody laughing behind a door." },
    { x: -10.0, y: -46.6, z: 0.6, say: "Being taught to swim by being dropped." },
    { x: 0, y: 11.4, z: 6.0, say: "Bread. The whole island, once a week, smelling of bread." },
    { x: 14.6, y: 3.0, z: 5.6, say: "Counting the domes, and getting it wrong, and nobody minding." },
    { x: 41.2, y: 32.2, z: 0.6, say: "The first boat home at night, and how you knew it by its lamp." },
    { x: 43.0, y: -15.4, z: 0.6, say: "Building an island out of sand, and digging down to see what held it up." },
    { x: -49.6, y: 8.6, z: 3.8, say: "Asking what was under the floor, and being told not to be tiresome." },
    { x: -32.2, y: -15.0, z: 0.6, say: "Running on the planks to hear them answer." },
    { x: -55.4, y: -47.5, z: 0.6, say: "Whispering something into a shell, and the wax still warm.", inside: true },
    { x: 57.0, y: -33.2, z: 0.6, say: "Being sent down for oil, and stopping to sit in the only bright place in the School.", inside: true },
    { x: -14.0, y: 36.6, z: 0.6, say: "Paddling. On the ninth floor. Not telling anyone.", inside: true },
  ],
  after: [
    { picture: "sea", say: [["", "The sea didn't come over the walls. It came up through the middle, where we'd dug."], ["wren", "It wasn't the Song that sank it. It was the hole we kept it in."]] },
    { picture: "sea", when: "taught", hum: [0], say: [["", "One boat got away before the count. There was somebody small standing up in it. She was singing."]] },
    { picture: "sea", when: "!taught", say: [["", "One boat got away before the count. There was somebody small standing up in it, waving."]] },
    { picture: "cuff", say: [
      ["teague", "You're all right. You're in my front room. There's tea."],
      ["wren", "He counted. The man with the boats. Backwards, from ten."],
      ["teague", "Did he? Well. Plenty of people do."],
      ["", "Teague pulled her left cuff down over her wrist."],
      ["wren", "Winifred, what did you do to your arm?"],
      ["teague", "Nothing. I was born with it. Biscuit?"],
      ["", "The cat looked up. She sometimes answers to Biscuit."],
      ["teague", "There are two more lines. Shall we go further on?"],
    ], count: true },
  ],
};
