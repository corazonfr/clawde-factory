# The Rocket That Couldn't Count That High

Cartoon 3D short (skill: `cartoon-3d-short`). Vertical 1080x1920 (final 1440x2560), target ~70 s.
Status: script written by the daily scheduled run (2026-11-30). The ElevenLabs voice take FAILED: account out of credits
(quota 34,800, 0 remaining, take needed 1,361). Generation YQ8l1WDU6sFCGrFLfvvY, flow 8uy3CFYr3P5ROI6DZ3Tn. Not retried.

## Facts and sources
| Fact used | Source |
|---|---|
| Ariane 5's first flight (501) launched from Kourou, French Guiana, on 4 June 1996 carrying the four Cluster science satellites | [Wikipedia: Ariane flight V88](https://en.wikipedia.org/wiki/Ariane_flight_V88), [ESA press release](https://www.esa.int/Newsroom/Press_Releases/Ariane_501_-_Presentation_of_Inquiry_Board_report) |
| Guidance was lost about 37 s after main-engine ignition (about 30 s after lift-off) | [Inquiry Board report](https://www.dcs.gla.ac.uk/~johnson/teaching/safety/reports/ariane5.html), [ESA press release](https://www.esa.int/Newsroom/Press_Releases/Ariane_501_-_Presentation_of_Inquiry_Board_report) |
| The crash came from a data conversion from 64-bit floating point to 16-bit signed integer; the value (horizontal bias, BH) was too large | [Inquiry Board report](https://www.dcs.gla.ac.uk/~johnson/teaching/safety/reports/ariane5.html) |
| A 16-bit signed integer holds at most 32,767 | standard two's-complement range ([Wikipedia: Integer (computer science)](https://en.wikipedia.org/wiki/Integer_(computer_science))) |
| Ariane 5's early trajectory had much higher horizontal velocity than Ariane 4's, making BH unexpectedly high | [Inquiry Board report](https://www.dcs.gla.ac.uk/~johnson/teaching/safety/reports/ariane5.html) |
| The backup inertial reference computer failed first (about 0.05 s earlier) with the same software, then the active one | [Inquiry Board report](https://www.dcs.gla.ac.uk/~johnson/teaching/safety/reports/ariane5.html) |
| The boosters' nozzles and then the Vulcain engine nozzle swivelled to full deflection; angle of attack >20 degrees; aerodynamic loads tore the boosters off, triggering self-destruction | [Inquiry Board report](https://www.dcs.gla.ac.uk/~johnson/teaching/safety/reports/ariane5.html) |
| The SRI was practically the same as Ariane 4's; the function was not tested under simulated Ariane 5 flight conditions | [Inquiry Board report](https://www.dcs.gla.ac.uk/~johnson/teaching/safety/reports/ariane5.html) |
| The alignment function "serves no purpose" after lift-off but ran ~40 s into flight, an Ariane 4 requirement | [Inquiry Board report](https://www.dcs.gla.ac.uk/~johnson/teaching/safety/reports/ariane5.html) |

Avoided on purpose: the cost figure (estimates differ), the breakup altitude (report gives both ~3700 m and ~4000 m),
debris area (two figures in the report), whether leaving conversions unprotected was deliberate (report is ambiguous),
names of individuals.

## Script (~237 words)
| Beat | Voice-over | Picture |
|---|---|---|
| Hook | Europe's brand-new rocket blew itself up less than a minute in, because one number was too big for its box. | Rocket rising; a digit card bursting out of a little box; WHITE FLASH |
| Setting | Kourou, French Guiana. 4 June. Ariane 5, four science satellites. | Jungle launch pad, rocket on pad, satellites in the nose |
| Escalation | Perfect lift-off; climbs faster and leans harder than Ariane 4; computer tries to store the sideways number; it doesn't fit; crash | Rocket climbing and pitching; old Ariane 4 ghost comparison; computer card with error face |
| Snap | Nozzles swing over, rocket turns sideways, boosters tear off, self-destruct | Rocket cartwheels; boosters peel; fireball |
| Deadpan double | Luckily a backup computer. Unluckily an exact copy that crashed first. | Twin computer cards, the second already dizzy |
| Explanation | Five-digit car mileage counter can't show 100,000; the box held ~32,000 | Kid in an old car watching the counter roll 99999 |
| Consequence | Code copied from Ariane 4, never tested on Ariane 5's path | Engineer copying a floppy from the old rocket to the new |
| Callback twist | The crashing part was only needed before lift-off; it was just left running | Computer card idling with a "before launch" pose after the debris rains |

## Voice-over (as sent to ElevenLabs)
In 1996, Europe's brand-new rocket blew itself up less than a minute into its first flight. Because one number was too big for its box.

Kourou, French Guiana. The fourth of June. Ariane 5, carrying four science satellites.

Lift-off was perfect. The new rocket climbed faster, and leaned over harder, than the old Ariane 4 ever had. Inside, a navigation computer tried to store a number tied to how fast it was moving sideways. The number didn't fit. The computer crashed.

With no idea which way was up, the rocket swung its nozzles all the way over, and turned sideways into the wind. The boosters began tearing off. Then it blew itself up.

Luckily, there was a backup computer. Unluckily, it was an exact copy, running the exact same code. It had crashed first.

Here's why. Picture an old car's mileage counter with five digits. Drive past ninety-nine thousand, nine hundred and ninety-nine miles, and it can't show a hundred thousand. The rocket's box held numbers up to about thirty-two thousand. Ariane 5 blew straight past it.

The code had been copied from Ariane 4, which never moved sideways fast enough to fill the box. And nobody had tested it on Ariane 5's flight path.

And the part of the program that crashed? It was only needed before lift-off. After launch, it served no purpose at all. It was just left running, because Ariane 4 needed it.
