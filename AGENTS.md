# Notes for agents working on You Hid It Well

You Hid It Well is a 3D story game for the fēnix 9 Pro, written in Monkey C. README.md explains how to build it, and docs/STORY.md is the story bible.

- Follow monkeyjump's `skills/monkeyjump/` when you build, debug, speed up or push it.
- The words and rules of the story live in `story/`. Change them there and run `bun run story`, which writes `source/baked/Story.mc`. Don't edit anything in `source/baked/` or `resources/<world>/` by hand.
- Before saying a change is done, run `bun run check`, `mj test .` (no page of words may stop in the middle of a sentence), `mj build .`, `bun tools/play.ts` for each world it touches, `bun tools/saves.ts` if it touches saving or the order of the story, and `bun tools/run.ts --life <life>` for each life whose walls, people or hours it moves. That one walks everywhere instead of being put there, and fails when one callback runs close to the 240,000 bytecodes the watch allows. Then open the pictures in `out/play/` and `out/saves/`.
- A world can be any size (`half` in its file in `art/worlds/`), but an app can hold only 2047 bitmaps (`find resources -name '*.png' | wc -l` counts them), and `Town` can hold only 63 squares of 63 things each at once. Something made of many faces needs a `Group` with a stand-in picture for when it is far off.
- Setting the hero's place in a script skips the painting the game does with its eyes shut. Call `view.play.walk.settle` and then `view.play.walk.repaint 500` a few times, as `tools/play.ts` does, or the picture shows far-off stand-ins close up. One long repaint runs into the watchdog.
- The cat follows a life's `ways` in `story/`. The Place Between has none, and there it heads straight to them. When you move something in a world, the walk tests in `bun run check` say which way is blocked.
- `out/<world>/raw` keeps every rendered picture, and `art/render.py` skips those that are there. Move the ones a change touches, with the floors its light or shadow falls on. Five Blender processes on a 100 metre world take about 20 GB of graphics memory, so run no other render beside them.
- `art/bake.py house` deletes what `art/sights.py house` made, so run that after it (about 6 minutes). After changing the pieces of a world run `art/faces.py` before `art/render.py`, or it photographs the old ones.
- `source/` isn't the only place the compiler looks: a stray `.mc` file in `out/` is compiled too.
- In the House's last hour the app uses about 700 of its 764 KB. Loading a JSON table takes about twice its size for a moment, so look for `[memory]` warnings in `out/run/house.log` after `bun tools/run.ts --life house`.
- A filled polygon costs the watch its whole area, on the screen or not. Cut it to the screen first, as `Under.land` does.
- `Story.read` must read saves from older versions of the game. A new value needs a fallback there.
- Timings from `mj` are predictions. Give the firmware, build and script with each one, and say the game hasn't run on the watch until it has.
- The story uses only the premise of the book it was inspired by. Don't quote or copy from the book, and don't use its author or clients as characters.
- Keep keys, local paths and Garmin's files out of the repo.
