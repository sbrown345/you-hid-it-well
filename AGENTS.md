# Notes for agents working on You Hid It Well

You Hid It Well is a 3D story game for the fēnix 9 Pro, written in Monkey C. README.md explains how to build it, and docs/STORY.md is the story bible.

- Follow monkeyjump's `skills/monkeyjump/` when you build, debug, speed up or push it.
- The words and rules of the story live in `story/`. Change them there and run `bun run story`, which writes `source/baked/Story.mc`. Don't edit anything in `source/baked/` or `resources/<world>/` by hand.
- Before saying a change is done, run `bun run check`, `mj build .`, `bun tools/play.ts` for each world it touches, and `bun tools/saves.ts` if it touches saving or the order of the story. Then open the pictures in `out/play/` and `out/saves/`.
- `Story.read` must read saves from older versions of the game. A new value needs a fallback there.
- Timings from `mj` are predictions. Give the firmware, build and script with each one, and say the game hasn't run on the watch until it has.
- The story uses only the premise of the book it was inspired by. Don't quote or copy from the book, and don't use its author or clients as characters.
- Keep keys, local paths and Garmin's files out of the repo.
