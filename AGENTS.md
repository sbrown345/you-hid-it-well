# Notes for agents working on You Hid It Well

You Hid It Well is a 3D story game for the fēnix 9 Pro, written in Monkey C. README.md explains how to build it, and docs/STORY.md is the story bible.

- Follow monkeyjump's `skills/monkeyjump/` when you build, debug, speed up or push it.
- The words and rules of the story live in `story/`. Change them there and run `bun run story`, which writes `source/baked/Story.mc`. Don't edit anything in `source/baked/` or `resources/<world>/` by hand.
- Before saying a change is done, run `bun run check`, `mj build .`, `bun tools/play.ts` for each world it touches, and `bun tools/saves.ts` if it touches saving or the order of the story. Then open the pictures in `out/play/` and `out/saves/`.
- A world can be any size (`half` in its file in `art/worlds/`), but an app can hold only 2047 bitmaps, and `Town` can hold only 63 squares of 63 things each at once. Something made of many faces needs a `Group` with a stand-in picture for when it is far off.
- Setting the hero's place in a script skips the painting the game does with its eyes shut. Call `view.play.walk.settle` and then `view.play.walk.repaint 4000`, as `tools/play.ts` does, or the picture shows far-off stand-ins close up.
- The cat follows a life's `ways` in `story/`. Only the School has them. In a small world without them it heads straight there.
- `Story.read` must read saves from older versions of the game. A new value needs a fallback there.
- Timings from `mj` are predictions. Give the firmware, build and script with each one, and say the game hasn't run on the watch until it has.
- The story uses only the premise of the book it was inspired by. Don't quote or copy from the book, and don't use its author or clients as characters.
- Keep keys, local paths and Garmin's files out of the repo.
