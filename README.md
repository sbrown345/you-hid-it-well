<div align="center">

# You Hid It Well

<img src="assets/play.webp" width="330" alt="A barefoot girl walks up a lane of blue domes and goes down into a lamplit vault that is filling with water, an old scribe walks between painted sphinxes and out along a quay on the Nile at dusk, a healer crosses a snowy village and climbs to a ring of stones under an aurora, and the sun rises while two people count.">

A 3D story about three past lives, one lullaby and a cat, for the Garmin fēnix 9 Pro.

</div>

> This branch is a tech demo. The House of Life has a tower to climb and firelight, and its rooms are painted from a baked list of what shows from each spot. It averages about 8 frames a second in the way of sphinxes, by mj's prediction. The finished game is on `main`.

Wren Calder runs a lost property office. One Tuesday a box is handed in, and the four-thousand-year-old tag inside says **YOU HID IT WELL**, in Wren's own handwriting. So Wren lies down on a hypnotist's sofa and goes back to find out what it was, who it was hidden from, and whether it should have been hidden at all.

It takes at least 35 minutes, for somebody who reads everything once and always knows where to go next. The game saves itself as you play.

## Five places

| | |
| --- | --- |
| <img src="assets/school.webp" width="150" alt="A round vault door with a gold handle"> | **The Drowning School.** An island school with a song in its cellar: a harbour, a lane of blue domes, an orchard, a quarry, and a bell tower at the end of a causeway. |
| <img src="assets/vault.webp" width="150" alt="A flooded stone hall with lamps and a round well"> | **The Vault.** The cellar. Its door opens for a name that somebody plastered over. Take the stairs down past the sealed secrets and the lamp oil to the ninth floor, where the water comes in. |
| <img src="assets/house.webp" width="150" alt="A scribe walks out on a stone quay as the sun sets behind a pyramid"> | **The House of Life.** Ten thousand jars and one copy of everything, at the end of a way of sphinxes. There's a village, a market, barley, and a quay on the Nile. |
| <img src="assets/fell.webp" width="150" alt="Standing stones in the snow under an aurora"> | **The Countless Stones.** Nine by day. Count them again by moonlight. Below them are a village, a church and a frozen tarn. |
| <img src="assets/between.webp" width="150" alt="Two people on a rug at sunrise, among lamps"> | **The Place Between.** Where the counting stops. |

Each life is its last day, and you can go to any hour of it. You can't carry things from one hour to another, only what you know. The cat knows the way. It walks ahead of you to whoever you need next, if this is their hour, and waits when you fall behind. When it's out of sight, a small cat's head at the edge of the screen shows where it is.

When you know enough, the last hour opens and somebody counts down from ten. Hide the thing before nought, and remember where.

There are two endings. What you teach, tell and hide changes what people say at the end.

## Maps

The three places in the open air are each about 100 metres across.

| The Drowning School | The Vault |
| --- | --- |
| <img src="assets/map-school.webp" width="420" alt="The island from above: harbour to the south, the school round its well in the middle, the Vault and quarry to the west, an orchard to the east and the bell tower on its own islet"> | <img src="assets/map-vault.webp" width="420" alt="Three of the Vault's floors from above: one of shelves round a well, one of rows of oil jars, and one that is mostly water"> |
| **The House of Life** | **The Countless Stones** |
| <img src="assets/map-house.webp" width="420" alt="The House from above: the way of sphinxes leads north to the towers and the library, with the Nile and barley to the west and the village and market to the east"> | <img src="assets/map-fell.webp" width="420" alt="The snowy valley from above: a village to the south, a tarn to the east, and a path up to the ring of stones in the north"> |

## Controls

| | |
| --- | --- |
| Rest a finger on the ground | Walk and turn that way. Keep it still: a finger that slides slows the watch down to about 4 frames a second |
| UP | Walk while held. Tap to keep walking, and tap again to stop. You go faster after a couple of seconds straight on |
| DOWN | Step back |
| START, or tap yourself | Talk, look or hide. With nobody near it leaps, and in the air it flaps |
| Tap the sky | Close your eyes and pick another hour |
| Tap the speaker on the title or a picture | Turn the sound on or off. It starts off, and stays as you leave it |
| BACK, then DOWN or the speaker | The same while you walk about |
| BACK twice | Leave. Once is enough on the title and the pictures. While you pick an hour, BACK stays at the one it is |
| Hold UP on the title, or hold a finger there | Jump to any step of the story |

The touch screen has to be on: no button turns you round or changes the hour. Everything can be done by touch, but starting again and leaving take the buttons.

**It saves by itself**, whenever you learn something, change the hour or stand still for a moment. CARRY ON takes you back to where you stood. The last hour starts again from its beginning. A jump puts your own game aside, and **Back to my game** in the same menu brings it back.

The songs are played on START, UP and DOWN, or by tapping the three rings. The rings light up too, so they can be played with the sound off.

## Build and run it

You need the Connect IQ SDK and [monkeyjump](https://github.com/sbrown345/monkeyjump), which builds it and plays it without a watch. The `bun` commands need [Bun](https://bun.sh), and `tools/film.ts` needs [ffmpeg](https://ffmpeg.org) too.

```sh
mj build .                                       # debug build, bin/Hid.prg
mj build . --release                             # release build, bin/release/Hid.prg
mj web . out/you-hid-it-well.html --release      # one web page that plays the game
mj web . out/debug.html --debug                  # the same with the debug panels below
bun install && bun run check                     # types, and that nothing you do can lock you out
mj test .                                        # every line of the story fits its page
bun tools/play.ts school                         # plays every step of a life: school, house, fell or between
bun tools/run.ts                                 # plays the whole game in one go, walking and reading
bun tools/saves.ts                               # leaves in every way, comes back, and jumps to every step
bun tools/walks.ts                               # times eleven walks through the House of Life in the release build
bun tools/film.ts                                # films the picture at the top of this page
```

`mj` needs a version from 23 December 2026 or later. Earlier ones crash while the game opens, and their web pages crash when it saves.

**It first ran on a watch on 23 December 2026** (firmware 8.26). The ground close by went black or turned to sea there, which `mj` doesn't show. That has been worked round, but not tried on the watch yet. `mj` predicts these speeds while walking (debug build, timings from firmware 8.26):

| | Frames a second |
| --- | --- |
| The Drowning School | 8 |
| The Vault | 11 on the first floor, 15 on the third, 6.5 on the flooded ninth |
| The House of Life (release build) | 8 on the way of the sphinxes, 9.5 to 12 elsewhere, 7 at night and 6 in the last hour |
| The Countless Stones | 7.5 to 9 |
| The Place Between | 8, and 5 or 6 for the ten seconds or so of the sunrise |

It uses at most about 700 of the 764 KB an app gets, and its pictures 6.4 of the 8 MB the watch has for graphics. A place takes 6 to 8 seconds to open. The app is 57 MB, so pushing it over USB takes a while.

### Debug panels

In the page made with `--debug`, press **DevTools**. The first three tabs are the game's own ([`devtools.js`](devtools.js)) and follow it as you play. They give the story away.

- **World** is the whole place from above: you, the cat and where it leads, who has something new to say, the echoes, and what is loaded and drawn. In the last hour it shows the hiding places, the fires and the burner.
- **Story** shows who has something to say at which hour, the shortest way to the end from here, and what is known so far.
- **Ground** shows the three maps of the floor, which of their squares are still to be painted, and how strips of them become the picture.

<img src="assets/devtools.webp" width="560" alt="The World panel in the last hour of the Countless Stones, with the hiding places, the burner and the view from the camera">

To get somewhere quickly, hold UP on the title and pick a part.

## How it works

Everything you walk past is modelled in Blender by Python code, in [`art/worlds/`](art/worlds), and rendered into flat pictures with their light. These are Blender's own renders:

| | |
| --- | --- |
| <img src="assets/blender-school.webp" width="420" alt="The island school in Blender, seen from over the harbour"> | <img src="assets/blender-vault.webp" width="420" alt="Rows of oil jars under hanging lamps in Blender"> |
| <img src="assets/blender-house.webp" width="420" alt="The House of Life in Blender, with its court, obelisk, towers and library"> | <img src="assets/blender-fell.webp" width="420" alt="The snowy village in Blender, with the stones on the hill behind it"> |

The watch has no 3D API. Every wall is a bitmap cut into triangles and sheared into place. The floor is drawn in strips, and people and trees are pictures that face you. Here is the way of the sphinxes in Blender, and as the watch draws it:

| Blender | The watch, in `mj` |
| --- | --- |
| <img src="assets/blender-avenue.webp" width="480" alt="A paved way between painted sphinxes in Blender"> | <img src="assets/watch-avenue.webp" width="317" alt="The same way in the game, with the scribe walking up it"> |

- **Streaming.** A world is cut into 20 metre squares. The watch holds the squares within 40 metres of you and fetches the next ones a small step each frame, so a world can be any size. Light comes and goes in pages the same way. The floor is kept at three sizes: sharp underfoot, coarser out to about 17 metres, and one small map of everything beyond.
- **Far buildings.** A temple 27 metres away is one picture. The real one takes its place once all of it is painted.
- **What is seen from where.** For the House of Life, [`art/sights.py`](art/sights.py) works out beforehand what shows from every spot, in the order to paint it, so the watch needn't search or sort.
- **Firelight.** At dusk, at night and in the last hour the House's light is baked brighter than it is, and a tint takes that back wherever no fire is near. So a fire brightens and warms the walls, things and people round it, and they flicker with it. At night the scribe carries a lamp.
- **Going inside.** The Vault is a world of its own. Its door closes your eyes, lets go of the island and opens the cellar, and the stairs move you between its floors.
- **Light.** Blender renders each world once for its paint and once for each of five hours of light. The watch multiplies a small sheet of light into the paint, so a whole afternoon costs one extra small picture.
- **The last hours.** The sea comes up over the island, jars burn, and snow falls through torchlight. Fires, lamps, rays, bolts and the aurora are added to the picture as light.
- **Sunrise.** While Wren counts up, the sky, floor and walls are relit three times as you watch.
- **People.** Each one is modelled in Blender, rendered from every side, and coloured by a palette that changes with the hour.
- **The story** is typed data in [`story/`](story). A test walks through everything a player could come to know in each life, and checks that the end can still be reached. Another walks the ground to every person and hiding place.

[docs/STORY.md](docs/STORY.md) is the whole story. It gives away everything.

To change the art, edit a world in `art/worlds/`, render it with `art/render.py` and pack it with `art/bake.py`, and for the House of Life run `art/sights.py` after that. Each script's first lines say how to run it. `art/maps.py` makes the maps above. Portraits and story pictures were made with OpenAI's Codex from the brief in `art/images/BRIEF.md`. Every sound, the lullaby included, is synthesised by [`art/sound.py`](art/sound.py).

## Where it comes from

The idea grew out of the premise of Dolores Cannon's *The Search for Hidden, Sacred Knowledge*: that many of us once lived as keepers of a secret teaching, and lost it. The people, places, song and ending here are new, and nothing is quoted from the book. The game isn't affiliated with or endorsed by the author's estate or publisher.

## Licence

[MIT](LICENSE)
