"""Writes web/src/gear.json: the gear each exercise needs. Run from the repository root.

From words in the name, then the equipment models in the clip, then a hand-checked list.
An exercise that needs nothing (floor, mat, wall, towel) is left out.
"""
import json, re, struct

WORDS = {r'Dumbbell': 'dumbbell', r'Kettlebell': 'kettlebell', r'Barbell': 'barbell', r'EZ Bar': 'ez', r'Trap Bar': 'trapbar',
         r'\bBand(ed)?\b': 'band', r'Cable': 'cable', r'^Suspension': 'suspension', r'Smith': 'smith', r'Landmine': 'landmine',
         r'Stability Ball|Medicine Ball|Wall Ball': 'ball', r'Machine|Hammer Strength|^Lever\b|Selectorized': 'machine'}
MODELS = {r'^(goblet-|tray-|diamond-)?dumbbell': 'dumbbell', r'kettlebell|swing-bell': 'kettlebell', r'^(bar($|-)|cambered)': 'barbell', r'^ez$': 'ez',
          r'trapbar': 'trapbar', r'medball': 'ball', r'plate': 'plate', r'^gym-.*bench(-\d+)?$': 'bench'}

# Added to what the two rules above find. Names separated by "; ".
ADD = {
    'rack': 'Barbell Squat; Pause Squat; Front Squat; Barbell Banded Back Squat; Barbell Box Squats; Zercher Squat; Good Mornings; Barbell Rack Pull; '
            'Alternating Barbell Forward Lunges; Barbell Reverse Lunge; Barbell Walking Lunge; Barbell Split Squat; Barbell Bulgarian Split Squat; '
            'Barbell Step Up Knee Drive; Single-Leg Barbell Squat (Low Box); Barbell Bench Press; Wide-Grip Barbell Bench Press; '
            'Barbell Close Grip Bench Press; Reverse-Grip Barbell Bench Press; Barbell Incline Bench Press; Barbell High Incline Bench Press; '
            'Decline Barbell Bench Press; JM Press; Barbell Overhead Press; Seated Barbell Military Press; Behind-the-Neck Press; Bradford Press; Inverted Row',
    'bench': 'Barbell Bulgarian Split Squat; Bulgarian Split Squat; Dumbbell Bulgarian Split Squat; Dumbbell Goblet Bulgarian Split Squat; '
             'Kettlebell Assisted Bulgarian Split Squat; Smith Machine Bulgarian Split Squat; Dumbbell Leg Curl; Barbell Hip Thrust; B-Stance Hip Thrust; '
             'Single-Leg Hip Thrust; Dumbbell Single Leg Hip Thrust; Kettlebell Hip Thrust; Seated Calf Raise; Dumbbell Tibialis Raise; Bench Dips; '
             'Incline Push Up; Close Grip Incline Push-Up; Wide Incline Push-Up; Reverse Grip Incline Push-Up; Decline Crunch; Decline Sit-Up; '
             'Dumbbell Decline Crunch Behind Head; Bench Dragon Flag; Copenhagen Plank; Single Arm Incline Lateral Raise; Dumbbell Incline Front Raise; '
             'Dumbbell Laying Reverse Fly; Anti Gravity Press; Spider Curl; Dumbbell Single Arm Incline Bench Preacher Curl; '
             'Chest-Supported Dumbbell Row; Dumbbell Incline Row (Elbows In); Seal Row; Lying Cambered Barbell Row; '
             'Dumbbell Heels Elevated Hip Thrust; Dumbbell Figure Four Heels Elevated Hip Thrust; Neck Curl; Neck Extension; Prone Y T Raises; '
             'Thomas Test Hip Extension; Cable Bench Straight Leg Kickback; Cable Single Arm High Row Bench Supported; Dumbbell Single Arm Row; '
             'Kettlebell Single Arm Row',
    'box': 'Barbell Box Squats; Bodyweight Box Squat; Bodyweight Deficit Reverse Lunge; Front-Foot-Elevated Split Squat; Bodyweight Step-Up; '
           'Dumbbell Step-Up (Low); Dumbbell Step-Up High; Step-Up with Knee Drive; Barbell Step Up Knee Drive; Barbell Front Rack Step Up Knee Drive; '
           'Single-Leg Barbell Squat (Low Box); Single-Leg Step-Down; Deficit Deadlift; Deficit Barbell Romanian Deadlift; '
           'Deficit Dumbbell Romanian Deadlift; Single-Leg Dumbbell Romanian Deadlift (Deficit); Single-Leg Standing Calf Raise; '
           'Dumbbell Single Leg Calf Raise; Eccentric Calf Lowers; Bent Knee Soleus Raise; Bodyweight Donkey Calf Raise; '
           'Dumbbell Heels Elevated Hip Thrust; Dumbbell Figure Four Heels Elevated Hip Thrust; Dumbbell Feet Elevated Glute Bridge; '
           'Bodyweight Elevated Push Up; Decline Push Up; Incline Push-Up Depth Jump; Box Jump; Foot Assisted Pull-Up; '
           'Barbell Spinal Jefferson Curl; Bodyweight Spinal Jefferson Curl; Dumbbell Spinal Jefferson Curl; Kettlebell Spinal Jefferson Curl; 2-to-1 Landing',
    'machine': 'Belt Squat; Single-Leg Press; Calf Press; Reverse Hack Squat; Pendulum Squat / V-Squat; Seated Leg Curl; Lying Leg Curl; '
               'Back Extension; B-stance Back Extension; Dumbbell Back Extension; Reverse Hyperextension; Roman Chair 45 Degree Side Bend; '
               'Standing Calf Raise Machine Shrug; Reverse Pec Deck; Chest-Supported T-Bar Row; Seated Single Leg Curl',
    'cable': 'Hamstring Curl; Cable Single Leg Laying Leg Curl; Lat Pulldown; Wide-Grip Lat Pulldown; Narrow Pulldown; Neutral-Grip Lat Pulldown; '
             'Single-Arm Lat Pulldown; Straight-Arm Lat Pulldown; Reverse-Grip Tricep Pushdown; Machine Cable V Bar Push Downs; Bayesian Curl; '
             'Straight Bar Bench Mid Row',
    'landmine': 'Meadows Row',
    'band': 'Eccentric Nordic Assisted; Pallof Press',
    'barbell': 'Good Mornings; Zercher Squat; Z Press; Behind-the-Neck Press; Bradford Press; Cuban Press; Overhead Hold with Load; Pendlay Row; '
               'Yates Row; JM Press; Seal Row',
    'pullup': 'Pull Ups; Wide-Grip Pull-Up; Chin Ups; Neutral-Grip Pull-Up; Weighted Pull Ups; Band Assisted Pull-Up; Foot Assisted Pull-Up; '
              'L-Sit Pull-Up; Dead Hang; Scapular Pull-Up; Towel Hang; Muscle Up; Hanging Knee Raises; Hanging Leg Raise; Toes-to-Bar',
    'dips': 'Parallel Bar Dips; Parallel Bar Support Hold; Dip Bar Knee Raise; Weighted Parallel Bar Straight Leg Raise; L-Sit Hold Parallel Bars; '
            "Captain's Chair Knee Raise",
    'plate': 'Weighted Pull Ups',
    'kettlebell': 'Plyometric Kettlebell Push-Up',
    'cardio': 'Treadmill Run; Incline Treadmill Walk; Indoor Cycling (Spin Bike); Steady State Ride; Upright Stationary Bike; Cycling Warmup; '
              'Cycling Cooldown; Cycling Intervals; Cycling Sprint; Assault Bike; Elliptical; Arc Trainer; Stair Climber; VersaClimber; '
              'Steady-State Rowing Machine; Rowing Intervals; Rowing Sprint; Ski Erg',
    'pool': 'Freestyle Swim; Swim Sprint Intervals; Swim Pull Drill; Swim Kick Drill; Backstroke Swim; Breaststroke Swim; Butterfly Swim',
    'other': 'Towel Slide Leg Curl; Single-Leg Slider Leg Curl; Slider Adductor Slide; Body Saw; Wrist Roller; Jump Rope; Battle Ropes; '
             'Sled Push/Pull; Sled Pull; Thoracic Extension over Foam Roller',
}
# Cardio machines, and machines that are one of the other kinds of gear.
NOT_MACHINE = {'Steady-State Rowing Machine', 'Machine Cable V Bar Push Downs', 'Machine Seated Cable Row'}

exercises = json.load(open('data/catalog.json'))
names = {e['name'] for e in exercises}
added = {}
for key, text in ADD.items():
    for name in text.split('; '):
        assert name in names, f'no exercise called {name!r}'
        added.setdefault(name, set()).add(key)

out = {}
for e in exercises:
    name = e['name']
    need = {key for word, key in WORDS.items() if re.search(word, name)} | added.get(name, set())
    with open(f"data/clips/{e['id']}-male.bin", 'rb') as f:
        start = struct.unpack('<4sI', f.read(8))[1]
        head = json.loads(f.read(start - 8))
    models = [head.get('prop'), head.get('stationary'), *head.get('rigid', []), *(p[0] for p in head.get('pieces', []))]
    need |= {key for model in models if model for pattern, key in MODELS.items() if re.search(pattern, model)}
    if 'Smith' in name or name in NOT_MACHINE: need.discard('machine')
    # The seated stretches are drawn on a bench, but any chair does.
    if name.startswith('Seated ') and e['set'] == 'q_mobility': need.discard('bench')
    # A landmine is one end of a barbell.
    if 'landmine' in need: need.add('barbell')
    if 'ez' in need or 'trapbar' in need: need.discard('barbell')
    if need: out[e['id']] = sorted(need)
with open('web/src/gear.json', 'w') as f:
    json.dump(out, f, separators=(',', ':'), sort_keys=True)
    f.write('\n')
