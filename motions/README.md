# How the movements are made

One line of code describes one exercise: a few key poses, their timing, what the hands hold and which muscles work. The rest is calculated.

- `sets/*.py`: the exercises, grouped by movement.
- `flow.py`: turns key poses into motion. It keeps the balance over the feet, the hands on the bar, the feet on the floor, and hands and weights out of the body.
- `gear.py`, `shapes.py`: draw cables, bands, weights and simple benches around the finished movement.
- `gym.py`, `gym/`: put a machine from gym3d in place and move its parts along.
- `mistakes.py`: two or three common mistakes for every exercise, made from the correct form.
- `inside.py`: measures how deep a body goes into itself. The build eases a mistake back until the legs, trunk and arms no longer pass through each other, and prints `INTO` when that is not enough.
- `muscles.py`: the muscle areas on the skin.
- `names.txt`: the list of exercise names.

You need Python 3.10 or newer and numpy. Run everything from the top folder.

```bash
python3 motions/build.py barbell-squat   # make the clips of one or more exercises
python3 motions/build.py set:a_squat     # or of one file, or of all without a name
python3 motions/check.py barbell-squat   # body in equipment, hands in the body, floor, sliding feet
python3 motions/check.py wrong           # mistakes that push the body into equipment
python3 motions/hold.py                  # hands that let go of what they hold
python3 motions/files.py                 # every clip has its equipment files
```

`see.py` makes sheets of pictures. It needs Google Chrome on a Mac and the page on port 5310: `npm run dev -- --port 5310`.

`bodies.py` prepared the bodies in `data/rigs` once, from the original models. You do not need it to change a movement.

The machines come from [gym3d](https://github.com/devteamdrew/gym3d). `GYM3D=<checkout> node tools/gym3d/export.mjs [piece]` exports them again.
