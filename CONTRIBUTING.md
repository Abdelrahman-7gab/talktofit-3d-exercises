# Contributing

Fixes to a movement, a player or the documentation are welcome. For anything bigger, open an issue first.

## Report a movement

Open an issue with the name of the exercise, the body (male or female), the frame number from the player, and what is wrong. A screenshot helps.

## Change a player

The players read the same files and must show the same thing. If you change how a clip is read, change all three, and [docs/FORMAT.md](docs/FORMAT.md).

- `npm run check` must pass.
- The Swift and Android tests must pass, see the [README](README.md#how-it-works).
- Look at a few exercises yourself: `barbell-bench-press` has a bar and a bench, `alternating-hammer-curl` two dumbbells, `machine-leg-press` a machine with moving parts, `backstroke-swim` water.

## Add an exercise

The movements are code, see [motions/README.md](motions/README.md). Add a line to a file in `motions/sets`, build it, and send the new files in `data` too. Do not copy movements from videos, animations or motion capture that you may not share.

Start the title of a pull request with a type, for example `feat: add the Jefferson curl`.
