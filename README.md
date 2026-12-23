<div align="center">

# You Hid It Well

<img src="assets/play.webp" width="330" alt="A barefoot girl walks through a white temple by the sea, the same temple floods at the last hour, a scribe walks to a painted Egyptian library, a healer stands among snowy stones under an aurora, and a sunrise comes up as two people count.">

A 3D story about three past lives, one lullaby and a cat, for the Garmin fēnix 9 Pro.

</div>

Wren Calder runs a lost property office. One Tuesday a box is handed in, and the four-thousand-year-old tag inside says **YOU HID IT WELL**, in Wren's own handwriting. So Wren lies down on a hypnotist's sofa and goes back to find out what it was, who it was hidden from, and whether it should have been hidden at all.

## Four places

| | |
| --- | --- |
| <img src="assets/school.webp" width="150" alt="A round vault door with a gold handle"> | **The Drowning School.** An island school with a song in its cellar. The door opens for a name that somebody plastered over. |
| <img src="assets/house.webp" width="150" alt="A scribe talks to a librarian in front of shelves of jars"> | **The House of Life.** Ten thousand jars and one copy of everything. |
| <img src="assets/fell.webp" width="150" alt="Standing stones in the snow under an aurora"> | **The Countless Stones.** Nine by day. Count them again by moonlight. |
| <img src="assets/between.webp" width="150" alt="Two people on a rug at sunrise, among lamps"> | **The Place Between.** Where the counting stops. |

Each life is its last day, and you can go to any hour of it. You can't carry things from one hour to another, only what you know. When you know enough, the last hour opens and somebody counts down from ten. Hide the thing before nought, and remember where.

There are two endings. What you teach, tell and hide changes what people say at the end.

## Controls

| | |
| --- | --- |
| Drag on the ground | Walk and turn |
| UP | Walk while held. Tap to keep walking, and tap again to stop |
| DOWN | Step back |
| START, or tap yourself | Talk, look or hide. With nobody near it leaps, and in the air it flaps |
| Tap the sky | Close your eyes and pick another hour |
| BACK twice | Leave |
| Hold UP on the title, or hold a finger there | Jump to any step of the story |

**It saves by itself**, whenever you learn something, change the hour or stand still for a moment. CARRY ON takes you back to where you stood. The last hour starts again from its beginning. A jump puts your own game aside, and **Back to my game** in the same menu brings it back.

The songs are played on START, UP and DOWN, or by tapping the three rings.

## Build and run it

You need the Connect IQ SDK and [monkeyjump](https://github.com/sbrown345/monkeyjump), which builds it and plays it without a watch.

```sh
mj build .                                       # debug build, bin/Hid.prg
mj build . --release                             # release build, bin/release/Hid.prg
mj web . out/you-hid-it-well.html --release      # one web page that plays the game
bun install && bun run check                     # types, and that nothing you do can lock you out
bun tools/play.ts school                         # plays every step of a life: school, house, fell or between
bun tools/saves.ts                               # leaves in every way, comes back, and jumps to every step
```

`mj` needs a version from 21 December 2026 or later. Earlier ones misread wide JPEGs. `mj web` needs one that can store a Float on a page (23 December 2026), or the page crashes when the game saves.

**It hasn't run on a watch yet.** `mj` predicts 10 to 16 frames a second while walking in the three lives, 7 to 10 in the Place Between, and 5 or 6 for the ten seconds or so of the sunrise (debug build, timings from firmware 8.26). Pictures take at most 6.7 of the 8 MB the watch has for graphics.

## How it works

The watch has no 3D API. Every wall is a bitmap cut into triangles and sheared into place. The floor is drawn in strips, and people and trees are pictures that face you.

- **Light.** Blender renders each world once for its paint and once for each of five hours of light. The watch multiplies a small sheet of light into the paint, so a whole afternoon costs one extra small picture.
- **The last hours.** The sea comes up over the island, jars burn, and snow falls through torchlight. Fires, lamps, rays, bolts and the aurora are added to the picture as light.
- **Sunrise.** While Wren counts up, the sky, floor and walls are relit three times as you watch.
- **People.** Each one is modelled in Blender, rendered from every side, and coloured by a palette that changes with the hour.
- **The story** is typed data in [`story/`](story). A test walks through everything a player could come to know in each life, and checks that the end can still be reached.

[docs/STORY.md](docs/STORY.md) is the whole story. It gives away everything.

To change the art, edit a world in `art/worlds/`, render it with `art/render.py` and pack it with `art/bake.py`. Each script's first lines say how to run it. Portraits and story pictures were made with OpenAI's Codex from the brief in `art/images/BRIEF.md`.

## Where it comes from

The idea grew out of the premise of Dolores Cannon's *The Search for Hidden, Sacred Knowledge*: that many of us once lived as keepers of a secret teaching, and lost it. The people, places, song and ending here are new, and nothing is quoted from the book. The game isn't affiliated with or endorsed by the author's estate or publisher.

## Licence

[MIT](LICENSE)
