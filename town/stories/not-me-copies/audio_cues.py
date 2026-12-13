# SFX cue times (s) for "Say It Wasn't Me and Another You Appears", matching shots.py / voice/words.json
import math
DUR = 57.6
# every copy popping in; then the copies popping away (a quick cascade as the crowd empties); then Mom
POP = [(1.95, -7), (7.28, -6), (14.2, -6), (14.57, -6), (20.26, -6), (20.57, -6), (20.88, -5),
       (43.58, -6)] + [(45.04 + 0.95 * (k / 26) ** 0.85, -11 - (k % 3)) for k in range(26)] + [(56.3, -4)]
GLASS = [(18.3, -5)]                                       # the window
SLAM = [(33.95, -3)]                                       # the statue hits the ground
CLUNK = [5.95, 17.2, 34.45, 35.3, 35.75, 36.1, 48.2]       # juice glass, the kick, the head bouncing and rolling, glued on
PUFF = [34.0]                                              # dust
SHRINK = []
GROW = []
GASP = [34.15]                                             # the town sees the statue
CHEER = [46.5]                                             # only one Gus left
BELL = [8.6]                                               # school
WHOOSH = [4.95, 16.35, 25.25, 30.2, 33.35, 47.45, 50.35]   # scene changes, the hundred flooding in, the fall
MURMUR = [(25.3, 29.6), (30.4, 33.2), (37.8, 39.4)]        # the town; a hundred Guses
