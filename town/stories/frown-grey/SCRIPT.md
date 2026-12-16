# In This Town: Every Time You Frown, the Colour Drains Away

Format: "In This Town" short (original fiction, target 85-100 s at 1.35x pitched, vertical 1080x1920 from 720x1280 renders, 24 fps, one-word captions, a cut every 1.5-3 s).
Hero: Leo from town/engine/blocky.py (red hoodie, brown fringe, blue jeans), told in FIRST PERSON (no HERO_READY.md yet).
Status: daily afternoon short, 2026-12-16 (scheduled run, started 16:51, after the 4 pm slot). SCRIPT ONLY: render on hold because C: has 0.56 GB free (needs 1 GB).
Voice was NOT generated yet, so no ElevenLabs credits were spent.
Earlier rules: lies shrink, complaints rain, no thank-you hair, interrupt colour, bored animals, stuff walks, whistle snow,
shadow walks, hum plants, brag head, door gravity, five-more-minutes freeze, not-me copies, scared white hair, drawings alive,
sneeze teleport, joke stone. A frown draining the colour out of the world is not on the big channels' list.
(interrupt-colour turned the speaker one bright colour; here the whole world around you goes grey, then you do.)

Visual: colour drains outward from the frowner in a ring: grass, house, sky, then the person. Easy in Blender: lerp every
material's base colour toward its own luminance (grey) by a per-object "drain" value on a timeline. Grey is the danger;
full colour bursting back is the payoff.

Loophole: the town law defines a frown as "a mouth that curves down". Hang a person upside down and their frown curves UP.
Leo hangs his little sister Mia from the monkey bars by her knees. Her frown becomes a smile, and the colour floods back.

## Script (338 words)

In this town, every time you frown, the colour drains away.
You see, you frown, and everything around you goes grey. The grass. The houses. The sky. And if you're still grey when the sun goes down, you stay grey. Forever.
So nobody here frowns. Ever.
The dentist tells jokes the whole time. Even during the drilling.
Report cards only have smiley faces. Even the F's.
And Mr. Pickett? He frowned at a parking ticket once. Now he's grey, his car is grey, and so is his cat.
But my little sister Mia? Mia is the grumpiest kid in town.
When she was a baby, I used to pull funny faces for hours, just to keep her pink.
Then, on her sixth birthday, it rained. The party got cancelled.
Mia's bottom lip went out. Her eyebrows went down.
Uh oh.
Swoosh. The cake went grey.
Swoosh. The balloons. Pop, pop, pop. Grey.
The whole backyard went grey. Then Mia's shoes. Then her dress.
And the sun was already going down.
I pulled my funniest face. Nothing.
I told her my best joke. Nothing.
Mom tried. Dad tried. Even the dog tried.
Her arms went grey. Her hair went grey.
Ten minutes until sunset.
Mia looked at me. "I can't stop," she whispered. "I'm too sad."
Five minutes.
Then I read the town law sign one more time. "A frown is a mouth that curves down."
Down.
But what if down was up?
I grabbed Mia, ran to the playground, and hung her from the monkey bars. By her knees. Upside down.
Her frown... was a smile.
Swoosh! Pink came back to her cheeks.
Swoosh! Her hair. Her dress. The balloons. The sky.
Mia started giggling. Upside down. Then for real.
The sun went down, and she was the most colourful kid in town.
Now, whenever anybody in this town has a bad day...
we just flip them over.
Even Mr. Pickett.
He's purple now.

## Beats -> sets

| Beat | Time (s, est.) | Set | Shots |
|---|---|---|---|
| 1. Rule | 0-3 | street | kid frowns; grey ring spreads over grass and houses |
| 2. How it works + cost | 3-11 | street, sunset sky | grass/house/sky go grey; big sun dipping; grey man under a "FOREVER" sign |
| 3. "So nobody here..." x3 | 11-24 | dentist room, classroom, street | TOWN LAW: NO FROWNING sign; grinning dentist with drill; report card of smiley faces (F with a smile); grey Mr. Pickett, grey car, grey cat, parking ticket |
| 4. Hero's angle | 24-32 | bedroom | baby Mia in a crib, Leo pulling faces, Mia stays pink |
| 5. Escalation | 32-66 | backyard party (rain) | "HAPPY 6TH" banner; lip out; cake, balloons pop grey; backyard grey; Mia greys shoes->dress->arms->hair; sunset clock signs "10 MIN", "5 MIN"; Mom, Dad, dog try |
| 6. Loophole | 66-82 | street (law sign), playground | close-up of sign "A FROWN IS A MOUTH THAT CURVES DOWN"; Leo runs carrying Mia; hangs her by the knees from monkey bars; upside-down frown = smile; colour floods back in rings |
| 7. Full circle | 82-95 | playground, street | sunset with colourful Mia; townsfolk flipped upside down; Mr. Pickett hanging, now purple |

## To finish (next run, once C: has 1 GB+ free)
1. Voice: ElevenLabs Adam (pNInz6obpgDQGcFmaJgB), eleven_multilingual_v2, one take; tighten 0.35, 1.35x with pitch.
2. shots.py from sneeze-teleport (newest first-person template): per-object "drain" value lerping materials to grey;
   Mia = small girl (dress, bun, scale ~0.6); add dentist room, playground with monkey bars, backyard party (banner, table,
   cake, balloons) and a sunset sun to town/engine/sets.py. Upside-down hang = rotate Mia 180 deg about the bar, knees bent.
3. Render to C:/town-work/frown-grey, audio_cues.py, captions, assemble, QA, post.
