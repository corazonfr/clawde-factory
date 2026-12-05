# SFX cue times (s) for "Interrupt Someone and You Change Colour", matching shots.py / voice/words.json
DUR = 58.6
GROW = [1.64, 8.64, 14.82, 15.08, 15.30, 20.24, 20.52, 20.72, 32.66, 56.53]   # each "bloop": a colour change
WHOOSH = [4.85, 10.6, 17.1, 25.3]                 # scene skips: breakfast, school, way home, Saturday night
SHRINK = [47.76, 48.36]                           # the glow fades, and fades
GASP = [33.0, 56.75]                              # the rainbow flash; the last bloop
CHEER = [52.94]
CLUNK = [24.85]                                   # the car stops
BELL = [10.6]                                     # school
MURMUR = [(25.3, 32.4), (38.3, 40.2), (42.5, 50.4)]  # park crowd; the groan
# fireworks: (t, dB vs voice peak). The sad one in the daylight, then the show from "Boom"
FIREWORK = [(36.95, -20)] + [(50.5 + i * 0.52, -9 if i == 0 else -13) for i in range(16)]
